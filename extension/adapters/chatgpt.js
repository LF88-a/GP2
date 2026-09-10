const chatgptAdapter = {
    name: "ChatGPT",

    matches() {
        return (
            window.location.hostname === "chatgpt.com" ||
            window.location.hostname === "chat.openai.com"
        );
    },

    getPromptInput() {
        return document.querySelector(
            'textarea, [contenteditable="true"]'
        );
    },

    getPromptText() {
        const input = this.getPromptInput();

        if (!input) return "";

        return (
            input.value ||
            input.innerText ||
            input.textContent ||
            ""
        ).trim();
    }
};