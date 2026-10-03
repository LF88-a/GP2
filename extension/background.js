const BACKEND_URL = "http://127.0.0.1:8000/analyze";

chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message.type !== "ANALYZE_PROMPT") {
        return;
    }

    fetch(BACKEND_URL, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(message.payload)
    })
        .then(async (response) => {
            if (!response.ok) {
                throw new Error(`Backend returned HTTP ${response.status}`);
            }

            return await response.json();
        })
        .then((result) => {
            sendResponse({
                success: true,
                result: result
            });
        })
        .catch((error) => {
            sendResponse({
                success: false,
                error: error.message
            });
        });

    return true;
});