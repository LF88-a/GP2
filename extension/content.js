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

if (text !== approvedPrompt) {
    sanitizedPromptReady = false;
    approvedPrompt = null;
}

if (text) {
    latestPrompt = text;
}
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
let approvedPrompt = null;
let approvedFiles = [];
function attachmentsMatch() {
    return selectedFiles.length === approvedFiles.length &&
        selectedFiles.every((file, index) =>
            file === approvedFiles[index]
        );
}
async function analyzeAndSanitize(input) {
    if (promptAnalysisInProgress) return;

    sanitizedPromptReady = false;
    approvedPrompt = null;
    const originalText = (
        input.value ??
        input.innerText ??
        input.textContent ??
        ""
    ).trim();

        if (!originalText && selectedFiles.length === 0) return;

   const filesToAnalyze = [...selectedFiles];
        promptAnalysisInProgress = true;

    try {
        let result;

        if (originalText && filesToAnalyze.length > 0) {
    const encryptedPrompt =
        await encryptPromptForBackend(originalText);

    if (!encryptedPrompt) {
        throw new Error("Prompt encryption failed");
    }

    for (const file of filesToAnalyze) {
        const encryptedFile =
            await encryptFileForBackend(file);

        if (!encryptedFile) {
            throw new Error("File encryption failed");
        }

        result = await sendToBackend({
            type: "prompt_with_file",
            encrypted_key: encryptedPrompt.encrypted_key,
            iv: encryptedPrompt.iv,
            encrypted_prompt: encryptedPrompt.encrypted_prompt,
            file: encryptedFile
        });

        if (!result || result.status !== "success") {
            throw new Error("Combined analysis failed");
        }

        if (result.decision === "Block") {
            alert("Sensitive information detected. Your message was blocked.");
            return;
        }

        if (result.decision !== "Allow") {
            throw new Error("Invalid security decision");
        }
    }
} else if (!originalText && selectedFiles.length > 0) {

            for (const file of filesToAnalyze) {
                const encryptedFile =
                    await encryptFileForBackend(file);

                if (!encryptedFile) {
                    throw new Error("File encryption failed");
                }

                result = await sendToBackend({
                    type: "file",
                    ...encryptedFile
                });

               if (!result || result.status !== "success") {
    throw new Error("File analysis failed");
}

if (result.decision === "Block") {
    alert("Sensitive information detected. Your file was blocked.");
    return;
}

if (result.decision !== "Allow") {
    throw new Error("Invalid security decision");
}

            }
        } else {
            const encryptedPrompt =
                await encryptPromptForBackend(originalText);

            if (!encryptedPrompt) {
                throw new Error("Prompt encryption failed");
            }

            result = await sendToBackend({
                type: "prompt",
                encrypted_key: encryptedPrompt.encrypted_key,
                iv: encryptedPrompt.iv,
                encrypted_prompt: encryptedPrompt.encrypted_prompt
            });
        }

        if (!result || result.status !== "success") {
            throw new Error("Backend analysis failed");
        }

            const decision = result.decision;

        if (decision === "Block") {
            sanitizedPromptReady = false;
            alert("Sensitive information detected. Your message was blocked.");
            return;
        }

        if (decision !== "Allow") {
            throw new Error("Invalid security decision");
        }

        latestPrompt = originalText;
        approvedPrompt = originalText;
        approvedFiles = [...filesToAnalyze];
        sanitizedPromptReady = true;

        console.log("Safe prompt approved. Click Send again to submit.");

    } catch (error) {
        sanitizedPromptReady = false;

        console.error("Prompt blocked: analysis failed.", error);

        alert("Prompt blocked: Security analysis failed. Your text was kept. Please try again.");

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
        const currentText = getText(input);

if (
    sanitizedPromptReady &&
    approvedPrompt !== null &&
    currentText === approvedPrompt &&
    attachmentsMatch()
) {
    sanitizedPromptReady = false;
    approvedPrompt = null;
    approvedFiles = [];
    return;
}

        event.preventDefault();
        event.stopImmediatePropagation();

       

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

       
        // Allow sending only after sanitization succeeds.
const currentText = getText(input);

if (
    sanitizedPromptReady &&
    approvedPrompt !== null &&
currentText === approvedPrompt &&
attachmentsMatch()

) {
    sanitizedPromptReady = false;
    approvedPrompt = null;
    approvedFiles = [];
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