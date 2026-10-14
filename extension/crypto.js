// crypto.js
// Hybrid Encryption: AES-GCM + RSA-OAEP

// ضع هنا الـ Backend Public Key فقط.
// لا تضع Private Key أو أي Secret Key داخل الـ Extension.
const BACKEND_PUBLIC_KEY = `-----BEGIN PUBLIC KEY-----
MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAnZGh5Pf+2LnpUcA8rJ9I
hfdSi10ba1kF2MG54oAWBFZ/gkKqP29MDpoHffVkdEGBU07HvIOebkYDAS0Vq7ip
psH3rR3Fbg8Jm0mVUvTZHbJ2d42L7mqMpW0RpO2JvcHZfKpy6sr9YoXGBugha0gZ
vcQOEq6TBxFaeRR9lYecJzRg8LH3kv7ac0WuB3jxmyDAa64fAU/aZDzC+yTwAKXe
RGlC4fN4kcXt9IZ+2JkGhUD+TQO/GlS9JgeXde/aQRPYnZ+gX1ko7tpesjFiRyMj
a0BqAgL0qHhuvQGDe7FJs1Ux+2ko8Z0XIBw74hHX5M1Q+d4UI5DNFcxpBtTE3LW4
iwIDAQAB
-----END PUBLIC KEY-----`;


function arrayBufferToBase64(buffer) {
    const bytes = new Uint8Array(buffer);
    let binary = "";

    for (const byte of bytes) {
        binary += String.fromCharCode(byte);
    }

    return btoa(binary);
}


function pemToArrayBuffer(pem) {
    const base64 = pem
        .replace("-----BEGIN PUBLIC KEY-----", "")
        .replace("-----END PUBLIC KEY-----", "")
        .replace(/\s/g, "");

    const binary = atob(base64);
    const bytes = new Uint8Array(binary.length);

    for (let i = 0; i < binary.length; i++) {
        bytes[i] = binary.charCodeAt(i);
    }

    return bytes.buffer;
}


async function importBackendPublicKey() {
    const keyData = pemToArrayBuffer(BACKEND_PUBLIC_KEY);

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


async function encryptPrompt(message) {

    // 1. إنشاء AES key جديد وعشوائي لكل Prompt
    const aesKey = await crypto.subtle.generateKey(
        {
            name: "AES-GCM",
            length: 256
        },
        true,
        ["encrypt", "decrypt"]
    );


    // 2. إنشاء IV عشوائي جديد
    const iv = crypto.getRandomValues(
        new Uint8Array(12)
    );


    // 3. تحويل الـ Prompt إلى Bytes
    const messageBytes = new TextEncoder().encode(message);


    // 4. تشفير الـ Prompt باستخدام AES-GCM
    const encryptedPrompt = await crypto.subtle.encrypt(
        {
            name: "AES-GCM",
            iv: iv
        },
        aesKey,
        messageBytes
    );


    // 5. تصدير AES key
    const rawAesKey = await crypto.subtle.exportKey(
        "raw",
        aesKey
    );


    // 6. استيراد Backend Public Key
    const publicKey = await importBackendPublicKey();


    // 7. تشفير AES key باستخدام RSA-OAEP
    const encryptedKey = await crypto.subtle.encrypt(
        {
            name: "RSA-OAEP"
        },
        publicKey,
        rawAesKey
    );


    // 8. تجهيز الـ Payload
    return {
        encrypted_key: arrayBufferToBase64(encryptedKey),
        iv: arrayBufferToBase64(iv),
        encrypted_prompt: arrayBufferToBase64(encryptedPrompt)
    };
}
// =====================================================
// Encrypt File
// =====================================================

async function encryptFile(file) {

    // 1. Read file as bytes
    const fileBuffer = await file.arrayBuffer();

    // 2. Generate AES key
    const aesKey = await crypto.subtle.generateKey(
        {
            name: "AES-GCM",
            length: 256
        },
        true,
        ["encrypt", "decrypt"]
    );

    // 3. Generate random IV
    const iv = crypto.getRandomValues(
        new Uint8Array(12)
    );

    // 4. Encrypt file
    const encryptedFile =
        await crypto.subtle.encrypt(
            {
                name: "AES-GCM",
                iv: iv
            },
            aesKey,
            fileBuffer
        );

    // 5. Export AES key
    const rawAesKey =
        await crypto.subtle.exportKey(
            "raw",
            aesKey
        );

    // 6. Import Backend Public Key
    const publicKey =
        await importBackendPublicKey();

    // 7. Encrypt AES key with RSA-OAEP
    const encryptedKey =
        await crypto.subtle.encrypt(
            {
                name: "RSA-OAEP"
            },
            publicKey,
            rawAesKey
        );

    // 8. Prepare file payload
    return {
    type: "file",

    file_name: file.name,

    file_type:
        file.type || "application/octet-stream",

    size: file.size,

    encrypted_key:
        arrayBufferToBase64(encryptedKey),

    iv:
        arrayBufferToBase64(iv),

    encrypted_content:
        arrayBufferToBase64(encryptedFile)
};
}
console.log("Hybrid crypto module loaded!");
console.log("AES-GCM + RSA-OAEP encryption ready!");