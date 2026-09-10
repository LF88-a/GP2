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

        // encryptPrompt() موجودة في crypto.js
        const encryptedPayload =
            await encryptPrompt(prompt);

        console.log(
            "Prompt encrypted successfully!"
        );

        return encryptedPayload;

    } catch (error) {

        console.error(
            "Encryption failed:",
            error
        );

        return null;
    }
}


// =====================================================
// Send encrypted Prompt to Backend
// =====================================================

async function sendToBackend(encryptedPayload) {

    try {

        const response = await fetch(
            BACKEND_URL,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(
                    encryptedPayload
                )
            }
        );


        if (!response.ok) {

            throw new Error(
                `Backend returned HTTP ${response.status}`
            );
        }


        const result = await response.json();


        // Print classification only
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
}


// =====================================================
// Process Prompt
// =====================================================

async function processPrompt(prompt) {

    if (!prompt) return;


    // 1. Capture Prompt

    console.log(
        "Prompt captured:",
        prompt
    );


    // 2. Encrypt Prompt

    const encryptedPayload =
        await encryptPromptForBackend(prompt);


    if (!encryptedPayload) {

        console.warn(
            "Prompt was not sent because encryption failed."
        );

        return;
    }


    // 3. Send encrypted payload to Backend

    const result =
        await sendToBackend(
            encryptedPayload
        );


    // 4. No blocking for now

    if (result) {

        console.log(
            "Prompt analysis completed."
        );
    }
}


// =====================================================
// Detect typing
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

        const text = latestPrompt;


        if (text) {

            processPrompt(text);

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
    "Prompt capture is ready!"
);