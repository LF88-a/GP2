from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.encryption import encrypt_prompt, decrypt_prompt

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PromptRequest(BaseModel):
    encrypted_prompt: str


def detect_prompt(prompt: str):
    sensitive_keywords = [
        "password",
        "credit card",
        "ssn",
        "national id",
        "phone number",
        "email",
        "bank account"
    ]

    prompt_lower = prompt.lower()

    for keyword in sensitive_keywords:
        if keyword in prompt_lower:
            return "suspicious"

    return "normal"


@app.get("/")
def home():
    return {
        "message": "Sensitive Prompt Detection Backend is running"
    }


@app.post("/analyze")
def analyze_prompt(request: PromptRequest):

    # Decrypt the prompt received from the browser
    decrypted_prompt = decrypt_prompt(
        request.encrypted_prompt.encode()
    )

    # Temporary detection
    classification = detect_prompt(decrypted_prompt)

    return {
        "status": "success",
        "classification": classification
    }