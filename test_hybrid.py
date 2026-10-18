import base64
import os
import requests
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
# Load public key
with open("backend/keys/public_key.pem", "rb") as key_file:
    public_key = serialization.load_pem_public_key(
        key_file.read()
    )
# Prompt to test
prompt = "What is a firewall?"
# Generate random AES key
aes_key = AESGCM.generate_key(bit_length=256)
# Generate random IV
iv = os.urandom(12)
# Encrypt prompt using AES-GCM
ciphertext = AESGCM(aes_key).encrypt(
    iv,
    prompt.encode("utf-8"),
    None,
)
# Encrypt AES key using RSA-OAEP
encrypted_key = public_key.encrypt(
    aes_key,
    padding.OAEP(
        mgf=padding.MGF1(
            algorithm=hashes.SHA256()
        ),
        algorithm=hashes.SHA256(),
        label=None,
    ),
)
# Prepare JSON payload
payload = {
    "type": "prompt",
    "encrypted_key": base64.b64encode(
        encrypted_key
    ).decode("utf-8"),
    "iv": base64.b64encode(
        iv
    ).decode("utf-8"),
    "encrypted_prompt": base64.b64encode(
        ciphertext
    ).decode("utf-8"),
}
# Send request to FastAPI
try:
    response = requests.post(
        "http://127.0.0.1:8000/analyze",
        json=payload,
        timeout=10,
    )
    print("Status code:", response.status_code)
    print("Response:", response.json())
except requests.exceptions.ConnectionError:
    print(
        "Connection error: Start the FastAPI backend first."
    )
except requests.exceptions.Timeout:
    print("Request timed out.")
except requests.exceptions.RequestException as error:
    print("Request failed:", error)
except ValueError:
    print("The server returned a response that is not valid JSON.")