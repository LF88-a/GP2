import re


def detect_email(text):
    pattern = r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
    return bool(re.search(pattern, text))


def detect_phone(text):
    pattern = r'05\d{8}'
    return bool(re.search(pattern, text))


def detect_id(text):
    pattern = r'\d{10}'
    return bool(re.search(pattern, text))


def detect_password(text):
    keywords = ["password", "pwd", "passwd"]

    text = text.lower()

    for keyword in keywords:
        if keyword in text:
            return True

    return False


def detect_sensitive_keywords(text):
    keywords = [
        "confidential",
        "internal",
        "secret",
        "financial",
        "customer",
        "employee",
        "database",
        "source code"
    ]

    text = text.lower()

    for keyword in keywords:
        if keyword in text:
            return True

    return False


# Test

sample = """
My email is sara@gmail.com
My employee ID is 1234567890
This is a confidential company document
"""

print("Email:", detect_email(sample))
print("Phone:", detect_phone(sample))
print("ID:", detect_id(sample))
print("Password:", detect_password(sample))
print("Sensitive Keywords:", detect_sensitive_keywords(sample))