console.log("Shadow Prompt Detector: Extension is active!");

const adapter = chatgptAdapter;

console.log("Active site adapter:", adapter.name);

let latestPrompt = "";


// =====================================================
// Backend
// =====================================================

const BACKEND_URL = "http://127.0.0.1:8000/analyze";


// =====================================================
// Get text from input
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


// =====================================================
// Update latest prompt
// =====================================================

function updatePrompt(element) {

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

        return {
            type: "prompt",
            ...encryptedPayload
        };

    } catch (error) {

        console.error(
            "Encryption failed:",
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
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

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


        if (result.classification) {

            console.log(
                "Classification:",
                result.classification
            );
        }


        return result;

    } catch (error) {

        console.error(
            "Backend request failed:",
            error
        );

        return null;
    }
}


// =====================================================
// Process Prompt
// =====================================================

async function processPrompt(prompt) {

    if (!prompt) return;


    console.log(
        "Prompt captured:",
        prompt
    );


    const encryptedPayload =
        await encryptPromptForBackend(prompt);


    if (!encryptedPayload) {

        console.warn(
            "Prompt was not sent because encryption failed."
        );

        return;
    }


    const result =
        await sendToBackend(
            encryptedPayload
        );


    if (result) {

        console.log(
            "Prompt analysis completed."
        );
    }
}


// =====================================================
// Process File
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


    const encryptedPayload =
        await encryptFileForBackend(file);


    if (!encryptedPayload) {

        console.warn(
            "File was not sent because encryption failed."
        );

        return;
    }


    console.log(
        "Encrypted file payload ready:",
        encryptedPayload
    );


    const result =
        await sendToBackend(
            encryptedPayload
        );


    if (result) {

        console.log(
            "File analysis completed."
        );
    }
}


// =====================================================
// Detect typing
// =====================================================

document.addEventListener(
    "input",
    function (event) {

        const target = event.target;

        // Ignore file inputs
        if (
            target instanceof HTMLInputElement &&
            target.type === "file"
        ) {
            return;
        }

        updatePrompt(target);

    },
    true
);

// =====================================================
// Detect Enter / Send
// =====================================================

document.addEventListener(
    "keydown",
    function (event) {

        const target = event.target;

        // Ignore file inputs
        if (
            target instanceof HTMLInputElement &&
            target.type === "file"
        ) {
            return;
        }

        if (
            event.key === "Enter" &&
            !event.shiftKey
        ) {

            const text =
                getText(target) ||
                latestPrompt;

            if (text) {

                processPrompt(text);

            }
        }

    },
    true
);


// =====================================================
// Detect mouse click / Send button
// =====================================================

document.addEventListener(
    "click",
    function (event) {

        const target = event.target;


        // Detect file input
        if (
            target instanceof HTMLInputElement &&
            target.type === "file"
        ) {

            return;
        }


        const text = latestPrompt;


        if (text) {

            processPrompt(text);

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

            const files = target.files;


            if (!files || files.length === 0) {
                return;
            }


            for (const file of files) {

                processFile(file);

            }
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

            processFile(file);

        }

    },
    true
);


// =====================================================
// Detect form submission
// =====================================================

document.addEventListener(
    "submit",
    function () {

        if (latestPrompt) {

            processPrompt(
                latestPrompt
            );

        }

    },
    true
);


console.log(
    "Prompt and file capture are ready!"
);