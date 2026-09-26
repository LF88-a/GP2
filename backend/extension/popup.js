const FERNET_KEY = "WlnazMZ2NYc2lKvReeCVgd9_zQWrYSV9p2S6CJpy-Rk=";

function base64UrlEncode(bytes) {
    let binary = "";
    for (const byte of bytes) {
        binary += String.fromCharCode(byte);
    }

    return btoa(binary)
        .replace(/\+/g, "-")
        .replace(/\//g, "_")
        .replace(/=+$/, "");
}

function combineArrays(...arrays) {
    const totalLength = arrays.reduce((sum, arr) => sum + arr.length, 0);
    const result = new Uint8Array(totalLength);

    let offset = 0;

    for (const arr of arrays) {
        result.set(arr, offset);
        offset += arr.length;
    }

    return result;
}

function base64ToBytes(base64) {
    base64 = base64
        .replace(/-/g, "+")
        .replace(/_/g, "/");

    while (base64.length % 4) {
        base64 += "=";
    }

    const binary = atob(base64);
    const bytes = new Uint8Array(binary.length);

    for (let i = 0; i < binary.length; i++) {
        bytes[i] = binary.charCodeAt(i);
    }

    return bytes;
}

async function encryptWithFernet(message) {
    const key = base64ToBytes(FERNET_KEY);

    // Fernet key = 32 bytes
    // First 16 bytes = HMAC key
    // Last 16 bytes = AES key
    const signingKey = key.slice(0, 16);
    const encryptionKey = key.slice(16, 32);

    // Convert message to bytes
    const encoder = new TextEncoder();
    const plaintext = encoder.encode(message);

    // PKCS7 padding
    const blockSize = 16;
    const paddingLength = blockSize - (plaintext.length % blockSize);
    const padded = new Uint8Array(plaintext.length + paddingLength);
    padded.set(plaintext);

    for (let i = plaintext.length; i < padded.length; i++) {
        padded[i] = paddingLength;
    }

    // Generate random IV
    const iv = crypto.getRandomValues(new Uint8Array(16));

    // AES-CBC encryption
    const aesKey = await crypto.subtle.importKey(
        "raw",
        encryptionKey,
        { name: "AES-CBC" },
        false,
        ["encrypt"]
    );

    const ciphertextBuffer = await crypto.subtle.encrypt(
        {
            name: "AES-CBC",
            iv: iv
        },
        aesKey,
        padded
    );

    const ciphertext = new Uint8Array(ciphertextBuffer);

    // Fernet timestamp: 8 bytes, big-endian
    const timestamp = Math.floor(Date.now() / 1000);
    const timestampBytes = new Uint8Array(8);

    const timestampView = new DataView(timestampBytes.buffer);
    timestampView.setUint32(0, Math.floor(timestamp / 4294967296));
    timestampView.setUint32(4, timestamp >>> 0);

    // Fernet version
    const version = new Uint8Array([0x80]);

    // Data to authenticate
    const dataToSign = combineArrays(
        version,
        timestampBytes,
        iv,
        ciphertext
    );

    // HMAC-SHA256
    const hmacKey = await crypto.subtle.importKey(
        "raw",
        signingKey,
        {
            name: "HMAC",
            hash: "SHA-256"
        },
        false,
        ["sign"]
    );

    const signatureBuffer = await crypto.subtle.sign(
        "HMAC",
        hmacKey,
        dataToSign
    );

    const signature = new Uint8Array(signatureBuffer);

    // Final Fernet token
    const token = combineArrays(
        dataToSign,
        signature
    );

    return base64UrlEncode(token);
}
     

    document.getElementById("analyze").addEventListener("click", async () => {
    const prompt = document.getElementById("prompt").value;
    const result = document.getElementById("result");

    if (!prompt.trim()) {
        result.textContent = "Please enter a prompt.";
        return;
    }

    if (FERNET_KEY === "PUT_YOUR_FERNET_KEY_HERE") {
        result.textContent = "Fernet key is not configured.";
        return;
    }

    result.textContent = "Analyzing...";

    try {

        // Encrypt prompt before sending
        const encryptedData = await encryptPrompt(prompt);
console.log("Encrypted:", encryptedData);
        // Send encrypted prompt to Backend
        const response = await fetch(
            "http://127.0.0.1:8000/analyze",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify(encryptedData) 
                })
    
        

        const text = await response.text();
 console.log("Backend response:", response.status, text);
result.textContent =
    `Status: ${response.status} - ${text}`;

        

    } catch (error) {

        console.error(error);

        result.textContent =
            `Connection error: ${error.message}`;
    }
});