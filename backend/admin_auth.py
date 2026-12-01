import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
import sqlite3
from backend.activity_store import get_connection

load_dotenv()

JWT_SECRET = os.getenv("ADMIN_JWT_SECRET")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH")

JWT_ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 30

password_hash = PasswordHash.recommended()
bearer_scheme = HTTPBearer(auto_error=False)


def admin_login(username: str, password: str) -> dict:

    if not JWT_SECRET:
        raise HTTPException(
            status_code=503,
            detail="Admin authentication is not configured",
        )

    legacy_ok = False

    if ADMIN_USERNAME and ADMIN_PASSWORD_HASH:
        username_ok = secrets.compare_digest(username, ADMIN_USERNAME)

        try:
            password_ok = password_hash.verify(password, ADMIN_PASSWORD_HASH)
        except Exception:
            password_ok = False

        legacy_ok = username_ok and password_ok

    with get_connection() as connection:
        account = connection.execute(
            "SELECT password_hash FROM admin_accounts WHERE username = ?",
            (username,),
        ).fetchone()

    database_ok = False

    if account:
        try:
            database_ok = password_hash.verify(
                password, account["password_hash"]
            )
        except Exception:
            database_ok = False

    if not legacy_ok and not database_ok:
        raise HTTPException(
            status_code=401,
            detail="Invalid admin credentials",
        )
    
    now = datetime.now(timezone.utc)
    token = jwt.encode(
        {
            "sub": username,
            "role": "admin",
            "iat": now,
            "exp": now + timedelta(minutes=TOKEN_EXPIRE_MINUTES),
        },
        JWT_SECRET,
        algorithm=JWT_ALGORITHM,
        
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": TOKEN_EXPIRE_MINUTES * 60,
    }


def require_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
) -> dict:
    if not JWT_SECRET:
        raise HTTPException(
            status_code=503,
            detail="Admin authentication is not configured",
        )

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Admin token required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = jwt.decode(
            credentials.credentials,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM],
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )


    username = payload.get("sub")

    if payload.get("role") != "admin" or not isinstance(username, str):
        raise HTTPException(
            status_code=403,
            detail="Admin access required",
        )

    legacy_admin = bool(ADMIN_USERNAME) and secrets.compare_digest(
        username, ADMIN_USERNAME
    )

    with get_connection() as connection:
        account = connection.execute(
            "SELECT 1 FROM admin_accounts WHERE username = ?",
            (username,),
        ).fetchone()

    if not legacy_admin and account is None:
        raise HTTPException(
            status_code=403,
            detail="Admin access required",
        )

    return payload

def register_admin(
    username: str,
    password: str,
    full_name: str,
    email: str,
    confirm_password: str,
) -> dict:

    username = username.strip()
    full_name = full_name.strip()
    email = email.strip().lower()

    if not username or not full_name or not email:
        raise HTTPException(
            status_code=400,
            detail="All fields are required",
        )

    if email.count("@") != 1 or not all(email.split("@")):
        raise HTTPException(
            status_code=400,
            detail="Invalid email address",
        )

    if len(password) < 12:
        raise HTTPException(
            status_code=400,
            detail="Password must be at least 12 characters",
        )

    if password != confirm_password:
        raise HTTPException(
            status_code=400,
            detail="Passwords do not match",
        )

    if username == ADMIN_USERNAME:
        raise HTTPException(
            status_code=409,
            detail="Admin username already exists",
        )

    hashed_password = password_hash.hash(password)

    try:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO admin_accounts (
                    username,
                    password_hash,
                    created_at,
                    full_name,
                    email
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    username,
                    hashed_password,
                    datetime.now(timezone.utc).isoformat(),
                    full_name,
                    email,
                ),
            )

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Admin username or email already exists",
        )

    return {"message": "Admin registered successfully"}
