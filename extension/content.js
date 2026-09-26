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

    try {

        const response = await fetch(
            BACKEND_URL,
            {
                type: "ANALYZE_PROMPT",
                payload: encryptedPayload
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

<<<<<<< Updated upstream
                body: JSON.stringify(payload)
            }
        );


        if (!response.ok) {

            throw new Error(
                `Backend returned HTTP ${response.status}`
            );
        }


        const result =
            await response.json();


        console.log(
            "Backend response:",
            result
        );


        console.log(
            "Classification:",
            result.classification
        );


        return result;

    } catch (error) {

        console.error(
            "Backend request failed:",
            error
        );

        return null;
    }
=======
                console.log("Classification:", response.result.classification);
                resolve(response.result);
            }
        );
    });
>>>>>>> Stashed changes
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

document.addEventListener(
    "keydown",
    function (event) {

        if (
            event.key === "Enter" &&
            !event.shiftKey
        ) {

            const text =
                getText(event.target) ||
                latestPrompt;


            if (text) {

                console.log(
                    "Send detected. Starting background analysis..."
                );


                // IMPORTANT:
                // Do NOT await this function.
                // ChatGPT can continue sending the message.
                processPrompt(text)
                    .catch(error => {

                        console.error(
                            "Prompt processing failed:",
                            error
                        );

                    });
            }
        }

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