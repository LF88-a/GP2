from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from backend.encryption import decrypt_prompt, decrypt_file
from backend.document_extractor import extract_text
from backend.hybrid_detection import analyze_text
from backend.activity_store import initialize_activity_store, log_activity, get_activity_logs
from fastapi import Depends
from backend.admin_auth import admin_login, require_admin, register_admin
from backend.reports import generate_activity_report
from fastapi.responses import FileResponse
from pathlib import Path

app = FastAPI()

initialize_activity_store()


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
    user_id: Optional[str] = None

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
# Standard Error Response
# =====================================================

def safe_error_response(message="Analysis failed", request_type=None, user_id=None):
    response = {
        "status": "error",
        "message": message,
        "classification": "Unknown",
        "decision": "Block",
    }

    if request_type is not None:
        response["type"] = request_type
    try:
        log_activity(
            event_type=request_type or "unknown",
            classification="Unknown",
            action="Block",
            user_id=user_id,
        )
    except Exception:
        print("Activity logging failed")

    return response


# ====================================================
# Standard Detection Response
# =====================================================

def build_detection_response(
    detection_result,
    request_type,
    user_id=None,
    **extra_fields
):
    """Build a consistent response from Hybrid Detection."""

    response = {
        "status": detection_result.get("status", "error"),
        "type": request_type,
        "classification": (
            detection_result.get("final_classification")
            or "Unknown"
        ),
        "decision": detection_result.get("decision", "Block"),
        "detection": detection_result,
    }

    # Never allow an error result to be treated as Allow.
    if response["status"] != "success":
        response["decision"] = "Block"

    response.update(extra_fields)

    try:

       save_analysis_activity(
           {**detection_result, "decision": response["decision"]},
           request_type,
           user_id=user_id
        )

    except Exception:
        print("Activity logging failed")

    return response

def save_analysis_activity(detection_result, request_type, user_id=None):
    log_activity(
        event_type=request_type,
        classification=detection_result.get("final_classification") or "Unknown",
        action=detection_result.get("decision", "Block"),
        user_id=user_id,
    )

# =====================================================
# Home
# =====================================================
@app.get("/admin/login")
def admin_login_page():
    return FileResponse(
        Path(__file__).resolve().parent / "login.html"
    )


@app.get("/admin/admin_registration.html")
def admin_registration_page():
    return FileResponse(
        Path(__file__).resolve().parent / "admin_registration.html"
    )


@app.get("/admin/login.html")
def admin_login_html():
    return admin_login_page()

@app.get("/")
def home():
    return {
        "message": "Sensitive Prompt Detection Backend is running"
    }
class AdminLoginRequest(BaseModel):
    username: str
    password: str


class AdminRegistrationRequest(BaseModel):
    username: str
    password: str
    full_name: str
    email: str
    confirm_password: str


@app.post("/admin/login")
def login_admin(request: AdminLoginRequest):
    return admin_login(request.username, request.password)


@app.post("/admin/register", status_code=201)
def create_admin(
    request: AdminRegistrationRequest,
):
    return register_admin(
        username=request.username,
        password=request.password,
        full_name=request.full_name,
        email=request.email,
        confirm_password=request.confirm_password,
    )

@app.get("/admin/verify")
def verify_admin(admin=Depends(require_admin)):
    return {"status": "authorized"}
@app.get("/admin/reports")
def get_admin_reports(admin=Depends(require_admin)):
    return generate_activity_report()
@app.get("/dashboard")
def dashboard_page():
    return FileResponse(
        Path(__file__).resolve().parent / "dashboard.html"
    )
@app.get("/admin/dashboard")
def get_admin_dashboard(
    limit: int = 100,
    admin=Depends(require_admin),
):
    return {
        "activity_logs": get_activity_logs(limit=limit)
    }

# =====================================================
# Analyze
# =====================================================

@app.post("/analyze")
def analyze(request: AnalyzeRequest):

    try:
        # =============================================
        # 1. PROMPT ONLY
        # =============================================

        if request.type == "prompt":

            if not request.encrypted_key:
                return safe_error_response(
                    "Missing encrypted_key", "prompt",
                    user_id=request.user_id,
                )

            if not request.iv:
                return safe_error_response(
                    "Missing iv", "prompt",
                    user_id=request.user_id,
                )

            if not request.encrypted_prompt:
                return safe_error_response(
                    "Missing encrypted_prompt", "prompt",
                    user_id=request.user_id,
                )

            decrypted_prompt = decrypt_prompt(
                request.encrypted_key,
                request.iv,
                request.encrypted_prompt,
            )

            detection_result = analyze_text(decrypted_prompt)

            return build_detection_response(
                detection_result,
                "prompt",
                user_id=request.user_id,
            )

        # =============================================
        # 2. FILE ONLY
        # =============================================

        if request.type == "file":

            if not request.encrypted_key:
                return safe_error_response(
                    "Missing encrypted_key", "file",
                    user_id=request.user_id,
                )

            if not request.iv:
                return safe_error_response(
                    "Missing iv", "file",
                    user_id=request.user_id,
                )

            if not request.encrypted_file:
                return safe_error_response(
                    "Missing encrypted_file", "file",
                    user_id=request.user_id,
                )

            if not request.filename:
                return safe_error_response(
                    "Missing filename", "file",
                    user_id=request.user_id,
                )

            if not request.mime_type:
                return safe_error_response(
                    "Missing mime_type", "file",
                    user_id=request.user_id,
                )

            decrypted_file = decrypt_file(
                request.encrypted_key,
                request.iv,
                request.encrypted_file,
            )

            extracted_text = extract_text(
                decrypted_file,
                request.mime_type,
            )

            detection_result = analyze_text(extracted_text)

            return build_detection_response(
                detection_result,
                "file",
                filename=request.filename,
                mime_type=request.mime_type,
                file_size=len(decrypted_file),
                extracted_text_length=len(extracted_text),
                user_id=request.user_id,
            )

        # =============================================
        # 3. PROMPT + FILE
        # =============================================

        if request.type == "prompt_with_file":

            if not request.encrypted_key:
                return safe_error_response(
                    "Missing prompt encrypted_key",
                    "prompt_with_file",
                    user_id=request.user_id,
                )

            if not request.iv:
                return safe_error_response(
                    "Missing prompt iv",
                    "prompt_with_file",
                    user_id=request.user_id,
                )

            if not request.encrypted_prompt:
                return safe_error_response(
                    "Missing encrypted_prompt",
                    "prompt_with_file",
                    user_id=request.user_id,
                )

            if not request.file:
                return safe_error_response(
                    "Missing file", "prompt_with_file",
                    user_id=request.user_id,
                )

            if not request.file.encrypted_key:
                return safe_error_response(
                    "Missing file encrypted_key",
                    "prompt_with_file",
                    user_id=request.user_id,
                )

            if not request.file.iv:
                return safe_error_response(
                    "Missing file iv", "prompt_with_file",
                    user_id=request.user_id,
                )

            if not request.file.encrypted_file:
                return safe_error_response(
                    "Missing file encrypted_file",
                    "prompt_with_file",
                    user_id=request.user_id,
                )

            decrypted_prompt = decrypt_prompt(
                request.encrypted_key,
                request.iv,
                request.encrypted_prompt,
            )

            decrypted_file = decrypt_file(
                request.file.encrypted_key,
                request.file.iv,
                request.file.encrypted_file,
            )

            extracted_text = extract_text(
                decrypted_file,
                request.file.mime_type,
            )

            combined_text = (
                decrypted_prompt + "\n" + extracted_text
            )

            detection_result = analyze_text(combined_text)

            return build_detection_response(
                detection_result,
                "prompt_with_file",
                filename=request.file.filename,
                mime_type=request.file.mime_type,
                file_size=len(decrypted_file),
                extracted_text_length=len(extracted_text),
                user_id=request.user_id,
            )

        # =============================================
        # UNSUPPORTED TYPE
        # =============================================

        return safe_error_response(
            f"Unsupported request type: {request.type}",
            request.type,
            user_id=request.user_id,
        )

    except Exception as e:
        print("ANALYZE ERROR:", repr(e))

        # Fail closed: never allow sending data if analysis fails.
        return safe_error_response(
            "Unable to analyze the request safely",
            request.type,
            user_id=request.user_id,
        )