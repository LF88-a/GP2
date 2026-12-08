console.log("Shadow Prompt Detector: Extension is active!");

const adapter = chatgptAdapter;
const BACKEND_URL = "http://127.0.0.1:8000/analyze";

let latestPrompt = "";
let pendingFiles = [];
let analysisInProgress = false;
let replayButton = null;
let bypassNextSubmit = false;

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
        blockedFileNames = [...new Set(names)];

        console.warn(
            "Attachment removal is required before retrying:",
            blockedFileNames
        );
    }
}

// Find whether a button is associated with a blocked file.
// ChatGPT's attachment remove button may have no useful label.
function getBlockedAttachmentContainer(button) {
    if (!(button instanceof HTMLButtonElement)) return null;

    let current = button;

    for (let level = 0; current && level < 7; level++) {
        const text = current.textContent || "";

        const containsBlockedName = blockedFileNames.some(name =>
            name && text.includes(name)
        );

        if (containsBlockedName) {
            return current;
        }

        current = current.parentElement;
    }

    return null;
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
        /remove|delete|discard|close|إزالة|حذف|مسح|إغلاق/.test(label);

    // Best case: the button explicitly identifies itself as removal.
    if (looksLikeRemove) {
        return true;
    }

    // Fallback: the button belongs to the attachment container
    // that contains the exact blocked filename.
    return Boolean(getBlockedAttachmentContainer(button));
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

    const encryptedFile =
        encrypted.encrypted_file ??
        encrypted.encrypted_content ??
        encrypted.ciphertext;

    if (!encryptedFile) {
        throw new Error(
            "File encryption did not return encrypted content."
        );
    }

    return {
        filename: file.name,
        mime_type: file.type || "application/octet-stream",
        size: file.size,
        encrypted_key: encrypted.encrypted_key,
        iv: encrypted.iv,
        encrypted_file: encryptedFile
    };
}

// =====================================================
// Backend request
// =====================================================

async function sendToBackend(payload) {
    console.log("Sending analysis request:", {
        type: payload.type,
        topLevelKeys: Object.keys(payload),
        filename: payload.filename || payload.file?.filename || null,
        mime_type: payload.mime_type || payload.file?.mime_type || null,
        fileKeys: payload.file ? Object.keys(payload.file) : []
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

    if (response.status === 422) {
        console.error(
            "422 validation details:",
            JSON.stringify(result?.detail ?? result, null, 2)
        );

        console.error(
            "422 request structure:",
            JSON.stringify({
                type: payload.type,
                topLevelKeys: Object.keys(payload),
                fileKeys: payload.file ? Object.keys(payload.file) : [],
                filename: payload.filename || payload.file?.filename || null,
                mime_type: payload.mime_type || payload.file?.mime_type || null
            }, null, 2)
        );
    }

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

    if (cleanPrompt) {
        const payload =
            await encryptPromptForBackend(cleanPrompt);

        return sendToBackend(payload);
    }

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
            "Your message is being scanned. Please wait.",
            "info"
        );
        return;
    }

    if (attachmentResetRequired) {
        notifyUser(
            "Please remove the blocked attachment from the conversation before trying again.",
            "error"
        );
        return;
    }

    analysisInProgress = true;

    const filesForThisAttempt = Array.from(files || []);
    const promptForThisAttempt = String(prompt || "").trim();

    try {
        notifyUser(
            "Scanning your message before sending...",
            "info"
        );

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

        // Fail closed if analysis did not succeed.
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
                "Analysis failed. Sending was blocked for your protection.",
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
                    ? "Sending blocked by security policy."
                    : "Sending blocked because the security result is unsafe or unclear.",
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
                "Unable to find the Send button.",
                "error"
            );
            return;
        }

        notifyUser(
            "Your message passed the security check. Sending now.",
            "success"
        );

        replayButton = button;
        bypassNextSubmit = true;

        button.click();

        clearPendingFiles("submission allowed");
        latestPrompt = "";

        setTimeout(() => {
            bypassNextSubmit = false;
            replayButton = null;
        }, 1000);

    } catch (error) {
        console.error("Policy enforcement failed:", error);

        lockAfterFileBlock(
            filesForThisAttempt,
            "analysis or connection failed"
        );

        notifyUser(
            "Analysis or connection failed. Sending was blocked for your protection.",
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
// Track attachment removal — improved
// =====================================================

document.addEventListener("click", event => {
    const target = event.target;

    if (!(target instanceof Element)) return;

    const button = target.closest("button");

    if (!button) return;

    if (attachmentResetRequired) {
        const attachmentContainer =
            getBlockedAttachmentContainer(button);

        // Reset only when the clicked button belongs to the
        // blocked file's container and appears to remove it.
        if (
            attachmentContainer &&
            isAttachmentRemoveControl(button)
        ) {
            setTimeout(() => {
                // Check the old container after ChatGPT updates the UI.
                // If it still contains the blocked filename, keep the lock.
                const oldContainerText =
                    attachmentContainer.isConnected
                        ? attachmentContainer.textContent || ""
                        : "";

                const blockedNameStillInOldContainer =
                    blockedFileNames.some(name =>
                        name && oldContainerText.includes(name)
                    );

                if (!blockedNameStillInOldContainer) {
                    resetAttachmentLock(
                        "blocked attachment removal detected"
                    );

                    notifyUser(
                        "Attachment removed. You can try again.",
                        "success"
                    );
                } else {
                    console.log(
                        "Blocked attachment is still present; lock remains active."
                    );
                }
            }, 300);

            return;
        }
    } else if (isAttachmentRemoveControl(button)) {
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

    if (attachmentResetRequired) {
        notifyUser(
            "Please remove the blocked attachment before selecting another file.",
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
            "Please remove the blocked attachment before adding another file.",
            "error"
        );
        return;
    }

    setPendingFiles(droppedFiles, "composer drop");
}, true);

console.log(
    "Shadow Prompt Detector: Policy enforcement initialized."
);
