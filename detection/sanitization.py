
import re


def sanitize_prompt(text):
    """Replace sensitive information with safe placeholders."""
    sanitized_text = text

    # Email
    sanitized_text = re.sub(
        r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',
        '[EMAIL]',
        sanitized_text
    )

    # Saudi phone number
    sanitized_text = re.sub(
        r'05\d{8}',
        '[PHONE]',
        sanitized_text
    )

    # 10-digit national ID
    sanitized_text = re.sub(
        r'\b\d{10}\b',
        '[NATIONAL_ID]',
        sanitized_text
    )

    # Password
    sanitized_text = re.sub(
        r'(?i)\b(password|passwd|pwd)\b\s*(?:is\s*)?[:=]?\s*\S+',
        r'\1 [PASSWORD]',
        sanitized_text
    )

    return sanitized_text
