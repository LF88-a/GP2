console.log("Shadow Prompt Detector: Extension is active!");
const adapter = chatgptAdapter;

console.log("Active site adapter:", adapter.name);
let latestPrompt = "";

function getText(element) {
    if (!element) return "";

    return (
        element.value ||
        element.innerText ||
        element.textContent ||
        ""
    ).trim();
}

function updatePrompt(element) {
    const text = getText(element);

    if (text) {
        latestPrompt = text;
    }
}

// Detect typing
document.addEventListener("input", function (event) {
    updatePrompt(event.target);
}, true);


// Detect Enter
document.addEventListener("keydown", function (event) {

    if (event.key === "Enter" && !event.shiftKey) {

        const text = getText(event.target) || latestPrompt;

        if (text) {
            console.log("Prompt captured:", text);
        }
    }

}, true);


// Detect mouse click / send
document.addEventListener("click", function (event) {

    const text = latestPrompt;

    if (text) {
        console.log("Prompt captured:", text);
    }

}, true);


// Detect form submission
document.addEventListener("submit", function () {

    if (latestPrompt) {
        console.log("Prompt captured:", latestPrompt);
    }

}, true);


console.log("Prompt capture is ready!");