import base64
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


# Path to the backend private key
PRIVATE_KEY_PATH = (
    Path(__file__).resolve().parent
    / "keys"
    / "private_key.pem"
)


# Load the RSA private key
with open(PRIVATE_KEY_PATH, "rb") as key_file:
    private_key = serialization.load_pem_private_key(
        key_file.read(),
        password=None
    )


def decrypt_prompt(
    encrypted_key: str,
    iv: str,
    encrypted_prompt: str
) -> str:

    # Convert Base64 strings back to bytes
    encrypted_aes_key = base64.b64decode(encrypted_key)
    iv_bytes = base64.b64decode(iv)
    ciphertext = base64.b64decode(encrypted_prompt)

    # Decrypt AES key using RSA-OAEP
    aes_key = private_key.decrypt(
        encrypted_aes_key,
        padding.OAEP(
            mgf=padding.MGF1(
                algorithm=hashes.SHA256()
            ),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    # Decrypt prompt using AES-GCM
    decrypted_prompt = AESGCM(aes_key).decrypt(
        iv_bytes,
        ciphertext,
        None
    )

    return decrypted_prompt.decode("utf-8")

def decrypt_file(
    encrypted_key: str,
    iv: str,
    encrypted_file: str
) -> bytes:

    encrypted_aes_key = base64.b64decode(encrypted_key)
    iv_bytes = base64.b64decode(iv)
    ciphertext = base64.b64decode(encrypted_file)

    aes_key = private_key.decrypt(
        encrypted_aes_key,
        padding.OAEP(
            mgf=padding.MGF1(
                algorithm=hashes.SHA256()
            ),
            algorithm=hashes.SHA256(),
            label=None
        )
    )

    decrypted_file = AESGCM(aes_key).decrypt(
        iv_bytes,
        ciphertext,
        None
    )

    return decrypted_file
