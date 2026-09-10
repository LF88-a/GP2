import base64
import requests

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import os


# Load public key
with open("backend/keys/public_key.pem", "rb") as key_file:
    public_key = serialization.load_pem_public_key(
        key_file.read()
    )


# Prompt to test
prompt = "My password is 123456"


# Generate random AES key
aes_key = AESGCM.generate_key(bit_length=256)

# Generate random IV
iv = os.urandom(12)

# Encrypt prompt using AES-GCM
ciphertext = AESGCM(aes_key).encrypt(
    iv,
    prompt.encode("utf-8"),
    None
)


# Encrypt AES key using RSA-OAEP
encrypted_key = public_key.encrypt(
    aes_key,
    padding.OAEP(
        mgf=padding.MGF1(
            algorithm=hashes.SHA256()
        ),
        algorithm=hashes.SHA256(),
        label=None
    )
)


# Prepare JSON payload
payload = {
    "encrypted_key": base64.b64encode(encrypted_key).decode(),
    "iv": base64.b64encode(iv).decode(),
    "encrypted_prompt": base64.b64encode(ciphertext).decode()
}


# Send to FastAPI
response = requests.post(
    "http://127.0.0.1:8000/analyze",
    json=payload
)


print("Status code:", response.status_code)
print("Response:", response.json())