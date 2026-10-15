console.log("Shadow Prompt Detector: Extension is active!");
console.log("CONTENT SCRIPT RUNTIME:", typeof chrome.runtime);
console.log("SEND MESSAGE:", typeof chrome.runtime.sendMessage);
const adapter = chatgptAdapter;

console.log("Active site adapter:", adapter.name);

let latestPrompt = "";

let selectedFiles = [];


// =====================================================
// Backend
// =====================================================

const BACKEND_URL = "http://127.0.0.1:8000/analyze";


// =====================================================
// Get text from input
// =====================================================

function getText(element) {

    if (!element) return "";

    // Do NOT treat file inputs as prompts
    if (
        element instanceof HTMLInputElement &&
        element.type === "file"
    ) {
        return "";
    }

    return (
        element.value ||
        element.innerText ||
        element.textContent ||
        ""
    ).trim();
}


// =====================================================
// Update latest prompt
// =====================================================

function updatePrompt(element) {

    // Ignore file inputs
    if (
        element instanceof HTMLInputElement &&
        element.type === "file"
    ) {
        return;
    }

    const text = getText(element);

    if (text) {
        latestPrompt = text;
    }
}


// =====================================================
// Encrypt Prompt
// =====================================================

async function encryptPromptForBackend(prompt) {

    try {

        const encryptedPayload =
            await encryptPrompt(prompt);

        console.log(
            "Prompt encrypted successfully!"
        );

        return encryptedPayload;

    } catch (error) {

        console.error(
            "Prompt encryption failed:",
            error
        );

        return null;
    }
}


// =====================================================
// Encrypt File
// =====================================================

async function encryptFileForBackend(file) {

    try {

        const encryptedPayload =
            await encryptFile(file);

        console.log(
            "File encrypted successfully:",
            file.name
        );

        return encryptedPayload;

    } catch (error) {

        console.error(
            "File encryption failed:",
            error
        );

        return null;
    }
}


// =====================================================
// Send Data to Backend
// =====================================================

async function sendToBackend(payload) {
    return new Promise((resolve, reject) => {
        chrome.runtime.sendMessage(
            {
                type: "ANALYZE_PROMPT",
                payload: payload
            },
            (response) => {
                if (chrome.runtime.lastError) {
                    reject(new Error(chrome.runtime.lastError.message));
                    return;
                }

                if (!response || !response.success) {
                    reject(
                        new Error(
                            response?.error || "Backend request failed"
                        )
                    );
                    return;
                }

                console.log("Backend result:", response.result);
                resolve(response.result);
            }
        );
    });
}


// =====================================================
// Process Prompt
// =====================================================

async function processPrompt(prompt) {

    if (!prompt) return;


    // -------------------------------------------------
    // Take a snapshot of selected files
    // -------------------------------------------------

    const filesToProcess =
        [...selectedFiles];


    // Clear immediately
    // so the next prompt does not reuse old files.
    selectedFiles = [];


    console.log(
        "Prompt captured:",
        prompt
    );


    console.log(
        "Files attached to this prompt:",
        filesToProcess.map(
            file => file.name
        )
    );


    // =================================================
    // Encrypt Prompt
    // =================================================

    const encryptedPrompt =
        await encryptPromptForBackend(prompt);


    if (!encryptedPrompt) {

        console.warn(
            "Prompt was not sent because encryption failed."
        );

        return;
    }


    // =================================================
    // Prompt Only
    // =================================================

    if (filesToProcess.length === 0) {

        const payload = {

            type: "prompt",

            encrypted_key:
                encryptedPrompt.encrypted_key,

            iv:
                encryptedPrompt.iv,

            encrypted_prompt:
                encryptedPrompt.encrypted_prompt
        };


        console.log(
            "Sending Prompt Only"
        );


        // -------------------------------------------------
        // IMPORTANT:
        // Do NOT wait for Backend response.
        // Analysis runs in background.
        // -------------------------------------------------

        sendToBackend(payload)
            .then(result => {

                if (result) {

                    console.log(
                        "Prompt analysis completed.",
                        result
                    );
                }

            })
            .catch(error => {

                console.error(
                    "Background prompt analysis failed:",
                    error
                );

            });


        return;
    }


    // =================================================
    // Prompt + File
    // =================================================

    for (const file of filesToProcess) {

        const encryptedFile =
            await encryptFileForBackend(file);


        if (!encryptedFile) {

            console.warn(
                "File was not sent because encryption failed:",
                file.name
            );

            continue;
        }


        const payload = {

            type: "prompt_with_file",

            encrypted_key:
                encryptedPrompt.encrypted_key,

            iv:
                encryptedPrompt.iv,

            encrypted_prompt:
                encryptedPrompt.encrypted_prompt,

            file: {

                filename:
                    encryptedFile.filename,

                mime_type:
                    encryptedFile.mime_type,

                size:
                    encryptedFile.size,

                encrypted_key:
                    encryptedFile.encrypted_key,

                iv:
                    encryptedFile.iv,

                encrypted_file:
                    encryptedFile.encrypted_file
            }
        };


        console.log(
            "Sending Prompt + File:",
            file.name
        );


        console.log(
            "Payload type:",
            payload.type
        );


        // -------------------------------------------------
        // IMPORTANT:
        // Do NOT wait for Backend response.
        // Analysis runs in background.
        // -------------------------------------------------

        sendToBackend(payload)
            .then(result => {

                if (result) {

                    console.log(
                        "Prompt + File analysis completed.",
                        result
                    );
                }

            })
            .catch(error => {

                console.error(
                    "Background prompt + file analysis failed:",
                    error
                );

            });
    }
}


// =====================================================
// Process File Only
// =====================================================

async function processFile(file) {

    if (!file) return;


    console.log(
        "File captured:",
        file.name
    );


    console.log(
        "File type:",
        file.type
    );


    console.log(
        "File size:",
        file.size
    );


    const encryptedFile =
        await encryptFileForBackend(file);


    if (!encryptedFile) {

        console.warn(
            "File was not sent because encryption failed."
        );

        return;
    }


    const payload = {

        type: "file",

        ...encryptedFile
    };


    console.log(
        "Sending encrypted file to Backend:",
        file.name
    );


    // Background analysis
    sendToBackend(payload)
        .then(result => {

            if (result) {

                console.log(
                    "File analysis completed.",
                    result
                );
            }

        })
        .catch(error => {

            console.error(
                "Background file analysis failed:",
                error
            );

        });
}


// =====================================================
// Detect Typing
// =====================================================

document.addEventListener(
    "input",
    function (event) {

        updatePrompt(event.target);

    },
    true
);


// =====================================================
// Detect Enter / Send
// =====================================================


 // =====================================================
 // Detect Enter / Send
 // =====================================================

let promptAnalysisInProgress = false;
let sanitizedPromptReady = false;

async function analyzeAndSanitize(input) {
    if (promptAnalysisInProgress) return;

    sanitizedPromptReady = false;

    const originalText = (
        input.value ??
        input.innerText ??
        input.textContent ??
        ""
    ).trim();

    if (!originalText) return;

    promptAnalysisInProgress = true;

    try {
        const encryptedPrompt =
            await encryptPromptForBackend(originalText);

        if (!encryptedPrompt) {
            throw new Error("Prompt encryption failed");
        }

        const result = await sendToBackend({
            type: "prompt",
            encrypted_key: encryptedPrompt.encrypted_key,
            iv: encryptedPrompt.iv,
            encrypted_prompt: encryptedPrompt.encrypted_prompt
        });

        if (!result || result.status !== "success") {
            throw new Error("Backend analysis failed");
        }

        const sanitized =
            result.sanitized_prompt ??
            result.detection?.sanitized_prompt;

        if (typeof sanitized !== "string") {
            throw new Error("No sanitized prompt returned");
        }

        if (
            input instanceof HTMLTextAreaElement ||
            input instanceof HTMLInputElement
        ) {
            const prototype =
                input instanceof HTMLTextAreaElement
                    ? HTMLTextAreaElement.prototype
                    : HTMLInputElement.prototype;

            const setter =
                Object.getOwnPropertyDescriptor(
                    prototype,
                    "value"
                )?.set;

            if (!setter) {
                throw new Error("Could not update prompt input");
            }

            setter.call(input, sanitized);
        } else if (input.isContentEditable) {
            input.replaceChildren(
                document.createTextNode(sanitized)
            );
        } else {
            throw new Error("Unsupported prompt input");
        }

        input.dispatchEvent(
            new Event("input", { bubbles: true })
        );

        latestPrompt = sanitized;
        sanitizedPromptReady = true;

        console.log(
            "Sanitized prompt ready. Review it before sending."
        );

    } catch (error) {
        sanitizedPromptReady = false;

        // Keep the original text in the input.
        console.error(
            "Prompt blocked: analysis failed.",
            error
        );

        alert(
            "Prompt blocked: Security analysis failed. Your text was kept. Please try again."
        );

    } finally {
        promptAnalysisInProgress = false;
    }
}



// Intercept Enter and prepare sanitized text first.
document.addEventListener(
    "keydown",
    function (event) {
        if (
            event.key !== "Enter" ||
            event.shiftKey ||
            event.isComposing
        ) {
            return;
        }

        const input = event.target.closest(
            'textarea, [contenteditable="true"]'
        );

        if (!input) return;

        event.preventDefault();
        event.stopImmediatePropagation();

        if (selectedFiles.length > 0) {
            console.warn(
                "Prompt blocked: attachments are not supported in this test."
            );
            return;
        }

        sanitizedPromptReady = false;
        analyzeAndSanitize(input);
    },
    true
);


// Intercept the ChatGPT send button and sanitize before allowing send.
document.addEventListener(
    "click",
    function (event) {
        const button = event.target.closest(
            'button, [role="button"]'
        );

        if (!button) return;

        const label = (
            button.getAttribute("aria-label") || ""
        ).toLowerCase();

        const testId = (
            button.getAttribute("data-testid") || ""
        ).toLowerCase();

        const title = (
            button.getAttribute("title") || ""
        ).toLowerCase();

        const input = document.querySelector(
            'textarea, [contenteditable="true"]'
        );

        if (!input) return;

        const form = input.closest("form");

        const isSendButton =
            label.includes("send") ||
            testId.includes("send-button") ||
            title.includes("send") ||
            (
                button.tagName === "BUTTON" &&
                button.type === "submit" &&
                form !== null &&
                button.closest("form") === form
            );

        if (!isSendButton) return;

        // Block sending when attachments are unsupported.
        if (selectedFiles.length > 0) {
            event.preventDefault();
            event.stopImmediatePropagation();

            console.warn(
                "Prompt blocked: attachments are not supported."
            );
            return;
        }

        // Allow sending only after sanitization succeeds.
        if (sanitizedPromptReady) {
            sanitizedPromptReady = false;
            return;
        }

        // Stop the send action until analysis finishes.
        event.preventDefault();
        event.stopImmediatePropagation();

        if (promptAnalysisInProgress) return;

        analyzeAndSanitize(input);
    },
    true
);



// =====================================================
// Detect File Selection
// =====================================================

document.addEventListener(
    "change",
    function (event) {

        const target = event.target;


        if (
            target instanceof HTMLInputElement &&
            target.type === "file"
        ) {

            const files =
                target.files;


            if (!files || files.length === 0) {
                return;
            }


            for (const file of files) {

                console.log(
                    "File selected:",
                    file.name
                );


                console.log(
                    "File type:",
                    file.type
                );


                console.log(
                    "File size:",
                    file.size
                );


                // Save file.
                // Do NOT send it yet.
                selectedFiles.push(file);
            }


            console.log(
                "Selected files:",
                selectedFiles.map(
                    file => file.name
                )
            );
        }

    },
    true
);


// =====================================================
// Detect Drag & Drop Files
// =====================================================

document.addEventListener(
    "drop",
    function (event) {

        const files =
            event.dataTransfer?.files;


        if (!files || files.length === 0) {
            return;
        }


        for (const file of files) {

            console.log(
                "Dropped file:",
                file.name
            );


            console.log(
                "File type:",
                file.type
            );


            console.log(
                "File size:",
                file.size
            );


            // Save file.
            // Do NOT send it yet.
            selectedFiles.push(file);
        }


        console.log(
            "Selected files:",
            selectedFiles.map(
                file => file.name
            )
        );
    },
    true
);


// =====================================================
// IMPORTANT:
// No "submit" listener here.
//
// We removed it because it could cause the same
// prompt to be processed twice:
// keydown + submit.
// =====================================================


console.log(
    "Prompt and File capture are ready!"
);