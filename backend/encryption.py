import os
from cryptography.fernet import Fernet
from dotenv import load_dotenv

load_dotenv()

key = os.getenv("ENCRYPTION_KEY")

if not key:
    raise ValueError("ENCRYPTION_KEY is not set in .env")

cipher = Fernet(key.encode())

def encrypt_prompt(prompt: str) -> bytes:
    return cipher.encrypt(prompt.encode())

def decrypt_prompt(encrypted_prompt: bytes) -> str:
    return cipher.decrypt(encrypted_prompt).decode()