import re


def extract_behavioral_features(text):
    if not isinstance(text, str):
        raise ValueError("Input must be a string")

    text_lower = text.lower()

    # Basic text features
    text_length = len(text)
    word_count = len(text.split())

    # Sensitive-data detection features
    email_detected = bool(
        re.search(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', text)
    )

    phone_detected = bool(
        re.search(r'05\d{8}', text)
    )

    id_detected = bool(
        re.search(r'\d{10}', text)
    )

    password_detected = any(
        keyword in text_lower
        for keyword in ["password", "pwd", "passwd"]
    )

    sensitive_keywords = [
        "confidential",
        "internal",
        "secret",
        "financial",
        "customer",
        "employee",
        "database",
        "source code"
    ]

    sensitive_keyword_detected = any(
        keyword in text_lower
        for keyword in sensitive_keywords
    )

    proximity_detected = False

    sensitive_pairs = [
        ("internal", "report"),
        ("internal", "document"),
        ("customer", "database"),
        ("customer", "records"),
        ("customer", "information"),
        ("employee", "salary"),
        ("employee", "records"),
        ("employee", "information"),
        ("financial", "report"),
        ("financial", "statement"),
        ("admin", "credentials"),
        ("admin", "password"),
        ("source", "code"),
        ("private", "information"),
        ("confidential", "document"),
        ("bank", "account"),
        ("credit", "card"),
        ("security", "policy")
    ]

    words = text_lower.split()

    for first_keyword, second_keyword in sensitive_pairs:
        if first_keyword in words and second_keyword in words:
            first_position = words.index(first_keyword)
            second_position = words.index(second_keyword)

            if abs(first_position - second_position) <= 3:
                proximity_detected = True
                break

    return [
        text_length,
        word_count,
        int(email_detected),
        int(phone_detected),
        int(id_detected),
        int(password_detected),
        int(sensitive_keyword_detected),
        int(proximity_detected)
    ]
def handle_missing_features(features):
    if not isinstance(features, list):
        raise ValueError("Features must be a list")

    # Expected number of behavioral features
    expected_features = 8

    # Fill missing features with 0
    if len(features) < expected_features:
        features = features + [0] * (expected_features - len(features))

    # Reject extra features
    if len(features) > expected_features:
        raise ValueError("Too many features")

    return features