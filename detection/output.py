from detection.rules import (
    detect_email,
    detect_phone,
    detect_id,
    detect_password,
    detect_sensitive_keywords,
    detect_proximity
)

from detection.policy import get_policy


RULES = [
    {
        "rule_id": "R001",
        "category": "Email",
        "pattern_condition": "Email address detected",
        "detector": detect_email
    },
    {
        "rule_id": "R002",
        "category": "Phone",
        "pattern_condition": "Phone number starting with 05 detected",
        "detector": detect_phone
    },
    {
        "rule_id": "R003",
        "category": "ID",
        "pattern_condition": "10-digit ID number detected",
        "detector": detect_id
    },
    {
        "rule_id": "R004",
        "category": "Password",
        "pattern_condition": "Password-related keyword detected",
        "detector": detect_password
    },
    {
        "rule_id": "R005",
        "category": "Sensitive Keyword",
        "pattern_condition": "Sensitive keyword detected",
        "detector": detect_sensitive_keywords
    },
    {
        "rule_id": "R006",
        "category": "Proximity",
        "pattern_condition": "Related sensitive keywords detected within close proximity",
        "detector": detect_proximity
    }
]


def analyze_prompt(text):
    detections = []

    for rule in RULES:

        if rule["detector"](text):

            policy = get_policy(rule["rule_id"])

            if policy is None:
                continue

            if policy["status"] != "Active":
                continue

            detections.append({
                "rule_id": rule["rule_id"],
                "category": rule["category"],
                "pattern_condition": rule["pattern_condition"],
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