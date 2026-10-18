
console.log("Shadow Prompt Detector: Extension is active!");

const adapter = chatgptAdapter;
const BACKEND_URL = "http://127.0.0.1:8000/analyze";

let latestPrompt = "";
let pendingFiles = [];
let analysisInProgress = false;
let replayButton = null;
let bypassNextSubmit = false;

// After a blocked file attempt, require its removal before retrying.
// This prevents clearing our tracking state from accidentally bypassing
// a file that is still attached in ChatGPT.
let attachmentResetRequired = false;
let blockedFileNames = [];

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
            width: "340px",
            maxWidth: "calc(100vw - 32px)",
            padding: "16px",
            borderRadius: "14px",
            background: "#0f1b33",
            color: "#f8fafc",
            border: "1px solid #334b70",
            fontFamily: "Arial, sans-serif",
            fontSize: "14px",
            lineHeight: "1.6",
            boxShadow: "0 10px 35px rgba(0,0,0,0.35)",
            display: "none",
            boxSizing: "border-box"
        });

        document.documentElement.appendChild(toast);
    }

    const styles = {
        info: {
            icon: "🛡️",
            title: "Shadow Prompt Detector",
            color: "#60a5fa",
            border: "#2563a6"
        },
        success: {
            icon: "🛡️",
            title: "Message Allowed",
            color: "#4ade80",
            border: "#16805d"
        },
        error: {
            icon: "🛡️",
            title: "Security Alert",
            color: "#fb7185",
            border: "#be334b"
        }
    };

    const current = styles[type] || styles.info;

    toast.style.borderColor = current.border;
    toast.replaceChildren();

    const header = document.createElement("div");

    Object.assign(header.style, {
        display: "flex",
        alignItems: "center",
        gap: "10px",
        marginBottom: "8px"
    });

    const icon = document.createElement("span");
    icon.textContent = current.icon;

    Object.assign(icon.style, {
        display: "inline-flex",
        alignItems: "center",
        justifyContent: "center",
        width: "30px",
        height: "30px",
        flexShrink: "0",
        borderRadius: "50%",
        background: "#1b2b48",
        color: current.color,
        fontSize: "20px",
        fontWeight: "bold"
    });

    const title = document.createElement("strong");
    title.textContent = current.title;
    title.style.color = current.color;

    const close = document.createElement("button");
    close.type = "button";
    close.textContent = "×";
    close.setAttribute("aria-label", "Close notification");

    Object.assign(close.style, {
        marginLeft: "auto",
        background: "transparent",
        color: "#cbd5e1",
        border: "none",
        fontSize: "22px",
        cursor: "pointer"
    });

    close.addEventListener("click", () => {
        toast.style.display = "none";
    });

    header.append(icon, title, close);

    const body = document.createElement("div");
    body.textContent = message;
    body.style.color = "#dbeafe";

    toast.append(header, body);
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
        element.matches("textarea, [contenteditable='true']");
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
// Attachment state
// =====================================================

function setPendingFiles(files, source = "unknown") {
    pendingFiles = Array.from(files || []);

    console.log("Current tracked files:", {
        source,
        files: pendingFiles.map(file => file.name)
    });
}

function clearPendingFiles(reason) {
    pendingFiles = [];

    console.log("Cleared tracked files:", reason);
}

function resetAttachmentLock(reason) {
    attachmentResetRequired = false;
    blockedFileNames = [];
    clearPendingFiles(reason);

    console.log("Attachment reset confirmed:", reason);
}

function lockAfterFileBlock(files, reason) {
    const names = Array.from(files || [])
        .map(file => file?.name)
        .filter(Boolean);

    clearPendingFiles(reason);

    if (names.length > 0) {
        attachmentResetRequired = true;
        blockedFileNames = names;

        console.warn(
            "Attachment removal is required before retrying:",
            blockedFileNames
        );
    }
}

function isAttachmentRemoveControl(button) {
    if (!(button instanceof HTMLButtonElement)) return false;

    const label = [
        button.getAttribute("aria-label"),
        button.getAttribute("title"),
        button.getAttribute("data-testid")
    ]
        .filter(Boolean)
        .join(" ")
        .toLowerCase();

    const looksLikeRemove =
        /remove|delete|discard/.test(label);

    const identifiesAttachment =
        /file|attachment|image|document|upload/.test(label) ||
        /remove-attachment/.test(label);

    if (looksLikeRemove && identifiesAttachment) {
        return true;
    }

    // Some interfaces use a generic remove button near the filename.
    if (attachmentResetRequired && looksLikeRemove) {
        const container = button.parentElement?.parentElement;
        const containerText = container?.textContent || "";

        return blockedFileNames.some(name =>
            containerText.includes(name)
        );
    }

    return false;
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
    console.log("Sending analysis request:", {
        type: payload.type,
        filename: payload.filename || payload.file?.filename || null
    });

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
// Analyze current submission
// =====================================================

async function analyzeSubmission(prompt, files) {
    const cleanPrompt = String(prompt || "").trim();
    const currentFiles = Array.from(files || []);

    if (!cleanPrompt && currentFiles.length === 0) {
        throw new Error("No prompt or file to analyze.");
    }

    if (currentFiles.length > 1) {
        throw new Error("Multiple attachments are not supported.");
    }

    // Prompt + current file
    if (cleanPrompt && currentFiles.length === 1) {
        const encryptedPrompt =
            await encryptPromptForBackend(cleanPrompt);

        const encryptedFile =
            await encryptFileForBackend(currentFiles[0]);

        return sendToBackend({
            type: "prompt_with_file",
            encrypted_key: encryptedPrompt.encrypted_key,
            iv: encryptedPrompt.iv,
            encrypted_prompt: encryptedPrompt.encrypted_prompt,
            file: encryptedFile
        });
    }

    // Prompt only
    if (cleanPrompt) {
        const payload =
            await encryptPromptForBackend(cleanPrompt);

        return sendToBackend(payload);
    }

    // File only
    const encryptedFile =
        await encryptFileForBackend(currentFiles[0]);

    return sendToBackend({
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

    // Do not let an unverified attachment bypass the scanner.
    if (attachmentResetRequired) {
        notifyUser(
            "تم منع المحاولة السابقة. أزيلي الملف المرفق المحظور من المحادثة أولًا، ثم أرسلي رسالتك.",
            "error"
        );
        return;
    }

    analysisInProgress = true;

    // Freeze the files for this analysis attempt.
    const filesForThisAttempt = Array.from(files || []);
    const promptForThisAttempt = String(prompt || "").trim();

    try {
        notifyUser("جاري فحص الرسالة قبل الإرسال...", "info");

        const result = await analyzeSubmission(
            promptForThisAttempt,
            filesForThisAttempt
        );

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

        // Fail closed on every unsuccessful analysis.
        if (status !== "success") {
            console.warn(
                "Submission blocked: analysis was unsuccessful.",
                result
            );

            lockAfterFileBlock(
                filesForThisAttempt,
                "analysis returned an unsuccessful status"
            );

            notifyUser(
                "فشل التحليل. تم منع الإرسال احتياطيًا.",
                "error"
            );
            return;
        }

        let isAllowed = false;

        if (decision === "allow") {
            isAllowed = true;
        } else if (
            decision === "block" ||
            decision === "warn"
        ) {
            isAllowed = false;
        } else if (!decision) {
            isAllowed = [
                "normal",
                "notsensitive"
            ].includes(classification);
        }

        if (!isAllowed) {
            console.warn("Submission blocked by policy.", {
                status,
                decision,
                classification,
                result
            });

            lockAfterFileBlock(
                filesForThisAttempt,
                "submission blocked by policy"
            );

            notifyUser(
                decision === "block" || decision === "warn"
                    ? "تم منع الإرسال بسبب سياسة الأمان."
                    : "تم منع الإرسال لأن نتيجة الفحص ليست آمنة أو أن قرار الباك إند غير واضح.",
                "error"
            );
            return;
        }

        if (
            !button ||
            !button.isConnected ||
            button.disabled
        ) {
            lockAfterFileBlock(
                filesForThisAttempt,
                "send button unavailable"
            );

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

        // The current submission has been approved. Clear its local state.
        clearPendingFiles("submission allowed");
        latestPrompt = "";

        // Keep the replay bypass brief.
        setTimeout(() => {
            bypassNextSubmit = false;
            replayButton = null;
        }, 1000);

    } catch (error) {
        console.error("Policy enforcement failed:", error);

        // If a file was involved, require removal before another attempt.
        lockAfterFileBlock(
            filesForThisAttempt,
            "analysis or connection failed"
        );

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
// Track attachment removal
// =====================================================

document.addEventListener("click", event => {
    const target = event.target;

    if (!(target instanceof Element)) return;

    const button = target.closest("button");

    if (!button || !isAttachmentRemoveControl(button)) {
        return;
    }

    // A removal action is only accepted when it identifies the blocked
    // attachment, or when the UI exposes an explicit attachment-removal control.
    if (attachmentResetRequired) {
        resetAttachmentLock("attachment remove control clicked");
    } else {
        clearPendingFiles("attachment remove control clicked");
    }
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

    void enforcePolicy(
        prompt,
        [...pendingFiles],
        button
    );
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

    const selectedFiles = Array.from(target.files || []);

    // Do not silently unlock a blocked attachment just because another
    // file picker was used. First remove the blocked attachment in the UI.
    if (attachmentResetRequired) {
        notifyUser(
            "أزيلي المرفق المحظور من المحادثة قبل اختيار ملف آخر.",
            "error"
        );
        return;
    }

    setPendingFiles(selectedFiles, "file input change");
}, true);

// =====================================================
// Track dragged-and-dropped files
// =====================================================

document.addEventListener("drop", event => {
    const target = event.target;

    if (!(target instanceof Element)) return;

    const isComposerArea = Boolean(
        target.closest("form") ||
        target.closest('[data-testid*="composer"]') ||
        target.closest('[contenteditable="true"]') ||
        target.closest("textarea")
    );

    if (!isComposerArea) return;

    const droppedFiles = Array.from(
        event.dataTransfer?.files || []
    );

    if (droppedFiles.length === 0) return;

    if (attachmentResetRequired) {
        notifyUser(
            "أزيلي المرفق المحظور من المحادثة قبل إضافة ملف آخر.",
            "error"
        );
        return;
    }

    setPendingFiles(droppedFiles, "composer drop");
}, true);

console.log(
    "Shadow Prompt Detector: Policy enforcement initialized."
);
