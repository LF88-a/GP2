
console.log("Shadow Prompt Detector: Extension is active!");

const adapter = chatgptAdapter;
const BACKEND_URL = "http://127.0.0.1:8000/analyze";

let latestPrompt = "";
let pendingFiles = [];
let analysisInProgress = false;
let replayButton = null;
let bypassNextSubmit = false;

// =====================================================
// User notification
// =====================================================

function notifyUser(message, type = "info") {
    let toast = document.getElementById(
        "shadow-prompt-detector-toast"
    );

    if (!toast) {
        toast = document.createElement("div");
        toast.id = "shadow-prompt-detector-toast";

        Object.assign(toast.style, {
            position: "fixed",
            top: "20px",
            right: "20px",
            zIndex: "2147483647",
            padding: "12px 18px",
            borderRadius: "8px",
            background: "#222",
            color: "#fff",
            fontSize: "14px",
            maxWidth: "340px",
            boxShadow: "0 3px 12px rgba(0,0,0,.25)"
        });

        document.documentElement.appendChild(toast);
    }

    toast.textContent = message;
    toast.style.background =
        type === "success" ? "#176b3a" :
        type === "error" ? "#a32020" : "#333";
    toast.style.display = "block";
}

// =====================================================
// Prompt helpers
// =====================================================

function getText(element) {
    if (!element) return "";

    return (
        element.value ||
        element.innerText ||
        element.textContent ||
        ""
    ).trim();
}

function isPromptEditor(element) {
    return element instanceof HTMLElement &&
        element.matches(
            "textarea, [contenteditable='true']"
        );
}

function getCurrentPrompt() {
    const input = adapter.getPromptInput();
    return getText(input) || latestPrompt;
}

function getSendButton(source) {
    const selectors = [
        'button[data-testid="send-button"]',
        'button[aria-label="Send prompt"]',
        'button[aria-label="Send message"]',
        'form button[type="submit"]'
    ];

    const form = source?.closest?.("form");

    if (form) {
        for (const selector of selectors) {
            const button = form.querySelector(selector);
            if (button && !button.disabled) return button;
        }
    }

    for (const selector of selectors) {
        const button = document.querySelector(selector);
        if (button && !button.disabled) return button;
    }

    return null;
}

function isSendButton(button) {
    if (!(button instanceof HTMLButtonElement)) return false;

    return button.matches(
        'button[data-testid="send-button"], ' +
        'button[aria-label="Send prompt"], ' +
        'button[aria-label="Send message"]'
    );
}

// =====================================================
// Encryption
// =====================================================

async function encryptPromptForBackend(prompt) {
    const encrypted = await encryptPrompt(prompt);

    return {
        type: "prompt",
        ...encrypted
    };
}

async function encryptFileForBackend(file) {
    const encrypted = await encryptFile(file);

    return {
        filename: file.name,
        mime_type: file.type || "application/octet-stream",
        size: file.size,
        encrypted_key: encrypted.encrypted_key,
        iv: encrypted.iv,
        encrypted_file: encrypted.encrypted_content
    };
}

// =====================================================
// Backend request
// =====================================================

async function sendToBackend(payload) {
    console.log("Sending analysis request to backend.");

    const response = await fetch(BACKEND_URL, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(payload)
    });

    const responseText = await response.text();
    let result;

    try {
        result = JSON.parse(responseText);
    } catch {
        console.error("Backend returned invalid JSON:", responseText);
        throw new Error("Backend response is not valid JSON.");
    }

    console.log("Backend HTTP status:", response.status);
    console.log("Backend response:", result);

    if (!response.ok) {
        throw new Error(`Backend returned HTTP ${response.status}`);
    }

    return result;
}

// =====================================================
// Analyze prompt and attached file
// =====================================================

async function analyzeSubmission(prompt, files) {
    if (!prompt && files.length === 0) {
        throw new Error("No prompt or file to analyze.");
    }

    if (files.length > 1) {
        throw new Error("Multiple attachments are not supported.");
    }

    if (prompt && files.length === 1) {
        const encryptedPrompt = await encryptPromptForBackend(prompt);
        const encryptedFile = await encryptFileForBackend(files[0]);

        return await sendToBackend({
            type: "prompt_with_file",
            encrypted_key: encryptedPrompt.encrypted_key,
            iv: encryptedPrompt.iv,
            encrypted_prompt: encryptedPrompt.encrypted_prompt,
            file: encryptedFile
        });
    }

    if (prompt) {
        const payload = await encryptPromptForBackend(prompt);
        return await sendToBackend(payload);
    }

    const encryptedFile = await encryptFileForBackend(files[0]);

    return await sendToBackend({
        type: "file",
        ...encryptedFile
    });
}

// =====================================================
// Enforce security policy
// =====================================================

async function enforcePolicy(prompt, files, button) {
    if (analysisInProgress) {
        notifyUser(
            "جاري فحص الرسالة، انتظري حتى ينتهي التحليل.",
            "info"
        );
        return;
    }

    analysisInProgress = true;

    try {
        notifyUser("جاري فحص الرسالة قبل الإرسال...", "info");

        const result = await analyzeSubmission(prompt, files);

        console.log("Full analysis result:", result);

        const status = String(result?.status ?? "")
            .trim()
            .toLowerCase();

        const decision = String(
            result?.decision ??
            result?.policy_decision ??
            result?.detection?.decision ??
            ""
        )
            .trim()
            .toLowerCase()
            .replace(/[\s_-]+/g, "");

        const classification = String(
            result?.final_classification ??
            result?.classification ??
            result?.detection?.final_classification ??
            result?.detection?.classification ??
            ""
        )
            .trim()
            .toLowerCase()
            .replace(/[\s_-]+/g, "");

        // Block if the backend analysis failed.
        if (status !== "success") {
            console.warn(
                "Submission blocked: analysis was unsuccessful.",
                result
            );

            notifyUser(
                "فشل التحليل. تم منع الإرسال احتياطيًا.",
                "error"
            );
            return;
        }

        // Explicit backend decisions take priority.
        // Unknown decisions and sensitive classifications fail closed.
        let isAllowed = false;

        if (decision === "allow") {
            isAllowed = true;
        } else if (
            decision === "block" ||
            decision === "warn"
        ) {
            isAllowed = false;
        } else if (!decision) {
            const safeClassifications = [
                "normal",
                "notsensitive"
            ];

            isAllowed = safeClassifications.includes(classification);
        }

        if (!isAllowed) {
            console.warn("Submission blocked by policy.", {
                status,
                decision,
                classification,
                result
            });

            notifyUser(
                decision === "block" || decision === "warn"
                    ? "تم منع الإرسال بسبب سياسة الأمان."
                    : "تم منع الإرسال لأن نتيجة الفحص ليست آمنة أو أن قرار الباك إند غير واضح.",
                "error"
            );
            return;
        }

        // Ensure the send button is still available.
        if (
            !button ||
            !button.isConnected ||
            button.disabled
        ) {
            console.warn("Send button unavailable.");

            notifyUser(
                "تعذر العثور على زر الإرسال.",
                "error"
            );
            return;
        }

        notifyUser(
            "اجتازت الرسالة الفحص، جارٍ السماح بالإرسال.",
            "success"
        );

        replayButton = button;
        bypassNextSubmit = true;

        button.click();

        setTimeout(() => {
            bypassNextSubmit = false;
            replayButton = null;
        }, 1000);

        pendingFiles = [];
        latestPrompt = "";

    } catch (error) {
        console.error("Policy enforcement failed:", error);

        notifyUser(
            "فشل التحليل أو الاتصال. تم منع الإرسال احتياطيًا.",
            "error"
        );
    } finally {
        analysisInProgress = false;
    }
}

// =====================================================
// Capture typing
// =====================================================

document.addEventListener("input", event => {
    if (!isPromptEditor(event.target)) return;

    latestPrompt = getText(event.target);
}, true);

// =====================================================
// Intercept Enter
// =====================================================

document.addEventListener("keydown", event => {
    if (
        event.key !== "Enter" ||
        event.shiftKey ||
        event.isComposing ||
        !isPromptEditor(event.target)
    ) {
        return;
    }

    event.preventDefault();
    event.stopImmediatePropagation();

    const prompt = getText(event.target) || latestPrompt;
    const button = getSendButton(event.target);

    void enforcePolicy(prompt, [...pendingFiles], button);
}, true);

// =====================================================
// Intercept Send button clicks
// =====================================================

document.addEventListener("click", event => {
    const target = event.target;

    if (!(target instanceof Element)) return;

    const button = target.closest("button");

    if (!button || !isSendButton(button)) return;

    if (replayButton === button) {
        replayButton = null;
        return;
    }

    event.preventDefault();
    event.stopImmediatePropagation();

    void enforcePolicy(
        getCurrentPrompt(),
        [...pendingFiles],
        button
    );
}, true);

// =====================================================
// Intercept form submissions
// =====================================================

document.addEventListener("submit", event => {
    if (bypassNextSubmit) return;

    const form = event.target;

    if (!(form instanceof HTMLFormElement)) return;

    const editor = form.querySelector(
        "textarea, [contenteditable='true']"
    );

    if (!editor) return;

    event.preventDefault();
    event.stopImmediatePropagation();

    const prompt = getText(editor) || latestPrompt;
    const button = getSendButton(editor);

    void enforcePolicy(prompt, [...pendingFiles], button);
}, true);

// =====================================================
// Track selected files
// =====================================================

document.addEventListener("change", event => {
    const target = event.target;

    if (
        !(target instanceof HTMLInputElement) ||
        target.type !== "file"
    ) {
        return;
    }

    pendingFiles = Array.from(target.files || []);

    console.log(
        "Selected files:",
        pendingFiles.map(file => file.name)
    );
}, true);

// =====================================================
// Track dragged-and-dropped files
// =====================================================

document.addEventListener("drop", event => {
    const files = Array.from(
        event.dataTransfer?.files || []
    );

    if (files.length === 0) return;

    pendingFiles = files;

    console.log(
        "Dropped files:",
        pendingFiles.map(file => file.name)
    );
}, true);

console.log(
    "Shadow Prompt Detector: Policy enforcement initialized."
);
