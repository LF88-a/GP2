// crypto.js
// Hybrid Encryption: AES-GCM + RSA-OAEP

// Backend Public Key فقط.
// لا تضع Private Key داخل Extension.

const BACKEND_PUBLIC_KEY = `-----BEGIN PUBLIC KEY-----
MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAnZGh5Pf+2LnpUcA8rJ9I
hfdSi10ba1kF2MG54oAWBFZ/gkKqP29MDpoHffVkdEGBU07HvIOebkYDAS0Vq7ip
psH3rR3Fbg8Jm0mVUvTZHbJ2d42L7mqMpW0RpO2JvcHZfKpy6sr9YoXGBugha0gZ
vcQOEq6TBxFaeRR9lYecJzRg8LH3kv7ac0WuB3jxmyDAa64fAU/aZDzC+yTwAKXe
RGlC4fN4kcXt9IZ+2JkGhUD+TQO/GlS9JgeXde/aQRPYnZ+gX1ko7tpesjFiRyMj
a0BqAgL0qHhuvQGDe7FJs1Ux+2ko8Z0XIBw74hHX5M1Q+d4UI5DNFcxpBtTE3LW4
iwIDAQAB
-----END PUBLIC KEY-----`;


// =====================================================
// ArrayBuffer → Base64
// =====================================================

function arrayBufferToBase64(buffer) {

    const bytes = new Uint8Array(buffer);

    let binary = "";

    for (const byte of bytes) {
        binary += String.fromCharCode(byte);
    }

    return btoa(binary);
}


// =====================================================
// PEM → ArrayBuffer
// =====================================================

function pemToArrayBuffer(pem) {

    const base64 = pem
        .replace("-----BEGIN PUBLIC KEY-----", "")
        .replace("-----END PUBLIC KEY-----", "")
        .replace(/\s/g, "");

    const binary = atob(base64);

    const bytes = new Uint8Array(
        binary.length
    );

    for (let i = 0; i < binary.length; i++) {
        bytes[i] = binary.charCodeAt(i);
    }

    return bytes.buffer;
}


// =====================================================
// Import Backend Public Key
// =====================================================

async function importBackendPublicKey() {

    const keyData =
        pemToArrayBuffer(
            BACKEND_PUBLIC_KEY
        );

    return await crypto.subtle.importKey(
        "spki",
        keyData,
        {
            name: "RSA-OAEP",
            hash: "SHA-256"
        },
        false,
        ["encrypt"]
    );
}


// =====================================================
// Generate AES Key
// =====================================================

async function generateAESKey() {

    return await crypto.subtle.generateKey(
        {
            name: "AES-GCM",
            length: 256
        },
        true,
        ["encrypt", "decrypt"]
    );
}


// =====================================================
// Encrypt Prompt
// =====================================================

async function encryptPrompt(message) {

    const aesKey =
        await generateAESKey();


    // Random IV
    const iv =
        crypto.getRandomValues(
            new Uint8Array(12)
        );


    // Convert prompt to bytes
    const messageBytes =
        new TextEncoder().encode(message);


    // AES-GCM encryption
    const encryptedPrompt =
        await crypto.subtle.encrypt(
            {
                name: "AES-GCM",
                iv: iv
            },
            aesKey,
            messageBytes
        );


    // Export AES key
    const rawAesKey =
        await crypto.subtle.exportKey(
            "raw",
            aesKey
        );


    // Import RSA Public Key
    const publicKey =
        await importBackendPublicKey();


    // Encrypt AES key using RSA-OAEP
    const encryptedKey =
        await crypto.subtle.encrypt(
            {
                name: "RSA-OAEP"
            },
            publicKey,
            rawAesKey
        );


    return {

        encrypted_key:
            arrayBufferToBase64(
                encryptedKey
            ),

        iv:
            arrayBufferToBase64(
                iv
            ),

        encrypted_prompt:
            arrayBufferToBase64(
                encryptedPrompt
            )
    };
}


// =====================================================
// Encrypt File
// =====================================================

async function encryptFile(file) {

    if (!file) {
        throw new Error(
            "No file provided."
        );
    }


    // Read the COMPLETE file
    const fileBuffer =
        await file.arrayBuffer();


    if (fileBuffer.byteLength === 0) {
        throw new Error(
            "The selected file is empty."
        );
    }


    // Generate AES key
    const aesKey =
        await generateAESKey();


    // Generate random IV
    const iv =
        crypto.getRandomValues(
            new Uint8Array(12)
        );


    // Encrypt COMPLETE file
    const encryptedFile =
        await crypto.subtle.encrypt(
            {
                name: "AES-GCM",
                iv: iv
            },
            aesKey,
            fileBuffer
        );


    // Export AES key
    const rawAesKey =
        await crypto.subtle.exportKey(
            "raw",
            aesKey
        );


    // Import Backend Public Key
    const publicKey =
        await importBackendPublicKey();


    // Encrypt AES key using RSA-OAEP
    const encryptedKey =
        await crypto.subtle.encrypt(
            {
                name: "RSA-OAEP"
            },
            publicKey,
            rawAesKey
        );


    // File payload
    return {

        type: "file",

        filename:
            file.name,

        mime_type:
            file.type ||
            "application/octet-stream",

        size:
            file.size,

        encrypted_key:
            arrayBufferToBase64(
                encryptedKey
            ),

        iv:
            arrayBufferToBase64(
                iv
            ),

        encrypted_file:
            arrayBufferToBase64(
                encryptedFile
            )
    };
}


console.log(
    "Hybrid crypto module loaded!"
);

console.log(
    "AES-GCM + RSA-OAEP encryption ready!"
);

console.log(
    "Prompt + File encryption ready!"
);