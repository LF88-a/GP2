import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv

load_dotenv()

JWT_SECRET = os.getenv("ADMIN_JWT_SECRET")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH")

JWT_ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 30

password_hash = PasswordHash.recommended()
bearer_scheme = HTTPBearer(auto_error=False)


def admin_login(username: str, password: str) -> dict:
    if not JWT_SECRET or not ADMIN_USERNAME or not ADMIN_PASSWORD_HASH:
        raise HTTPException(
            status_code=503,
            detail="Admin authentication is not configured",
        )

    username_ok = secrets.compare_digest(username, ADMIN_USERNAME)

    try:
        password_ok = password_hash.verify(
            password,
            ADMIN_PASSWORD_HASH,
        )
    except Exception:
        password_ok = False

    if not username_ok or not password_ok:
        raise HTTPException(
            status_code=401,
            detail="Invalid admin credentials",
        )

    now = datetime.now(timezone.utc)
    token = jwt.encode(
        {
            "sub": ADMIN_USERNAME,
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

    if (
        payload.get("role") != "admin"
        or payload.get("sub") != ADMIN_USERNAME
    ):
        raise HTTPException(
            status_code=403,
            detail="Admin access required",
        )

    return payload