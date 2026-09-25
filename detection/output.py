from detection.rules import (
    detect_email,
    detect_phone,
    detect_id,
    detect_password,
    detect_sensitive_keywords
)


RULES = [
    {
        "rule_id": "R001",
        "category": "Email",
        "pattern_condition": "Email address detected",
        "severity": "Medium",
        "detector": detect_email
    },
    {
        "rule_id": "R002",
        "category": "Phone",
        "pattern_condition": "Phone number starting with 05 detected",
        "severity": "Medium",
        "detector": detect_phone
    },
    {
        "rule_id": "R003",
        "category": "ID",
        "pattern_condition": "10-digit ID number detected",
        "severity": "High",
        "detector": detect_id
    },
    {
        "rule_id": "R004",
        "category": "Password",
        "pattern_condition": "Password-related keyword detected",
        "severity": "High",
        "detector": detect_password
    },
    {
        "rule_id": "R005",
        "category": "Sensitive Keyword",
        "pattern_condition": "Sensitive keyword detected",
        "severity": "High",
        "detector": detect_sensitive_keywords
    }
]


def analyze_prompt(text):
    detections = []

    for rule in RULES:

        if rule["detector"](text):

            detections.append({
                "rule_id": rule["rule_id"],
                "category": rule["category"],
                "pattern_condition": rule["pattern_condition"],
                "severity": rule["severity"],
                "status": "Detected"
            })

    if detections:

        return {
            "status": "Detected",
            "detections": detections
        }

    return {
        "status": "Normal",
        "detections": []
    }