"""Compatibility layer for the hybrid detector."""

from detection.rules import (
    detect_email,
    detect_phone,
    detect_id,
    detect_password,
    detect_sensitive_keywords,
    detect_proximity,
)

__all__ = [
    "detect_email",
    "detect_phone",
    "detect_id",
    "detect_password",
    "detect_sensitive_keywords",
    "detect_proximity",
]