const BACKEND_URL = "http://127.0.0.1:8000/analyze";

let userIdPromise;

function getUserId() {
    if (!userIdPromise) {
        userIdPromise = (async () => {
            const { user_id } = await chrome.storage.local.get("user_id");

            if (user_id) {
                return user_id;
            }

            const newId = crypto.randomUUID();
            await chrome.storage.local.set({ user_id: newId });

            return newId;
        })();
    }

    return userIdPromise;
}
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message.type !== "ANALYZE_PROMPT") {
        return;
    }

        getUserId()
        .then((userId) => fetch(BACKEND_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                ...message.payload,
                user_id: userId
            })
        }))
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