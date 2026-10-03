from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from backend.encryption import decrypt_prompt, decrypt_file
from backend.document_extractor import extract_text
from detection.output import analyze_prompt


app = FastAPI()


# =====================================================
# CORS
# =====================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================================
# File Data Model
# =====================================================

class FileData(BaseModel):
    filename: str
    mime_type: str
    size: Optional[int] = None

    encrypted_key: str
    iv: str
    encrypted_file: str


# =====================================================
# Analyze Request
# =====================================================

class AnalyzeRequest(BaseModel):

    type: str

    # Prompt encryption
    encrypted_key: Optional[str] = None
    iv: Optional[str] = None
    encrypted_prompt: Optional[str] = None

    # File encryption
    filename: Optional[str] = None
    mime_type: Optional[str] = None
    size: Optional[int] = None
    encrypted_file: Optional[str] = None

    # Prompt + File
    file: Optional[FileData] = None


# =====================================================
# Home
# =====================================================

@app.get("/")
def home():

    return {
        "message": "Sensitive Prompt Detection Backend is running"
    }


# =====================================================
# Analyze
# =====================================================

@app.post("/analyze")
def analyze(request: AnalyzeRequest):

    # =================================================
    # 1. PROMPT ONLY
    # =================================================

    if request.type == "prompt":

        if not request.encrypted_key:
            return {
                "status": "error",
                "message": "Missing encrypted_key"
            }

        if not request.iv:
            return {
                "status": "error",
                "message": "Missing iv"
            }

        if not request.encrypted_prompt:
            return {
                "status": "error",
                "message": "Missing encrypted_prompt"
            }

        decrypted_prompt = decrypt_prompt(
            request.encrypted_key,
            request.iv,
            request.encrypted_prompt
        )

        detection_result = analyze_prompt(
            decrypted_prompt
        )

        return {
            "status": "success",
            "type": "prompt",
            "classification": (
                "suspicious"
                if detection_result["status"] == "Detected"
                else "normal"
            ),
            "detection": detection_result
        }


    # =================================================
    # 2. FILE ONLY
    # =================================================

    if request.type == "file":

        if not request.encrypted_key:
            return {
                "status": "error",
                "message": "Missing encrypted_key"
            }

        if not request.iv:
            return {
                "status": "error",
                "message": "Missing iv"
            }

        if not request.encrypted_file:
            return {
                "status": "error",
                "message": "Missing encrypted_file"
            }

        if not request.filename:
            return {
                "status": "error",
                "message": "Missing filename"
            }

        if not request.mime_type:
            return {
                "status": "error",
                "message": "Missing mime_type"
            }

        # ---------------------------------------------
        # Decrypt File
        # ---------------------------------------------

        decrypted_file = decrypt_file(
            request.encrypted_key,
            request.iv,
            request.encrypted_file
        )

        # ---------------------------------------------
        # Extract Text
        # ---------------------------------------------

        try:

            extracted_text = extract_text(
                decrypted_file,
                request.mime_type
            )

        except ValueError as error:

            return {
                "status": "error",
                "type": "file",
                "filename": request.filename,
                "message": str(error)
            }

        # ---------------------------------------------
        # Detect Sensitive Information
        # ---------------------------------------------

        detection_result = analyze_prompt(
            extracted_text
        )

        return {
            "status": "success",
            "type": "file",
            "filename": request.filename,
            "mime_type": request.mime_type,
            "file_size": len(decrypted_file),
            "extracted_text_length": len(extracted_text),
            "classification": (
                "suspicious"
                if detection_result["status"] == "Detected"
                else "normal"
            ),
            "detection": detection_result
        }


    # =================================================
    # 3. PROMPT + FILE
    # =================================================

    if request.type == "prompt_with_file":

        if not request.encrypted_key:
            return {
                "status": "error",
                "message": "Missing prompt encrypted_key"
            }

        if not request.iv:
            return {
                "status": "error",
                "message": "Missing prompt iv"
            }

        if not request.encrypted_prompt:
            return {
                "status": "error",
                "message": "Missing encrypted_prompt"
            }

        if not request.file:
            return {
                "status": "error",
                "message": "Missing file"
            }

        # ---------------------------------------------
        # Decrypt Prompt
        # ---------------------------------------------

        decrypted_prompt = decrypt_prompt(
            request.encrypted_key,
            request.iv,
            request.encrypted_prompt
        )

        # ---------------------------------------------
        # Decrypt File
        # ---------------------------------------------

        decrypted_file = decrypt_file(
            request.file.encrypted_key,
            request.file.iv,
            request.file.encrypted_file
        )

        # ---------------------------------------------
        # Extract File Text
        # ---------------------------------------------

        try:

            extracted_text = extract_text(
                decrypted_file,
                request.file.mime_type
            )

        except ValueError as error:

            return {
                "status": "error",
                "type": "prompt_with_file",
                "filename": request.file.filename,
                "message": str(error)
            }

        # ---------------------------------------------
        # Combine Prompt + Document Text
        # ---------------------------------------------

        combined_text = (
            decrypted_prompt
            + "\n"
            + extracted_text
        )

        # ---------------------------------------------
        # Detect Sensitive Information
        # ---------------------------------------------

        detection_result = analyze_prompt(
            combined_text
        )

        return {
            "status": "success",
            "type": "prompt_with_file",
            "filename": request.file.filename,
            "mime_type": request.file.mime_type,
            "file_size": len(decrypted_file),
            "extracted_text_length": len(extracted_text),
            "classification": (
                "suspicious"
                if detection_result["status"] == "Detected"
                else "normal"
            ),
            "detection": detection_result
        }


    # =================================================
    # Unsupported Type
    # =================================================

    return {
        "status": "error",
        "message": f"Unsupported request type: {request.type}"
    }