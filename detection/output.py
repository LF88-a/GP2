
from detection.preprocessing import normalize_text
from detection.sanitization import sanitize_prompt
from detection.rules import (
    detect_email,
    detect_phone,
    detect_id,
    detect_password,
    detect_sensitive_keywords,
    detect_proximity
)

from detection.policy import get_policy

import json
from backend.behavioral_model import train_behavioral_model, predict_behavioral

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
with open("datasets/prompt_dataset.json", "r") as file:
    behavioral_dataset = json.load(file)

behavioral_model = train_behavioral_model(behavioral_dataset)

def analyze_prompt(text):
    text = normalize_text(text)
    detections = []

    # Rule-based detection
    try:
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
                    "source": "rule_based",
                    "status": "Detected"
                })

    except Exception as e:
        print(f"Rule-based detection failed: {e}")

    # Behavioral model detection
    try:
        behavioral_result = predict_behavioral(
            behavioral_model,
            text
        )

        if behavioral_result == "sensitive":
            detections.append({
                "rule_id": "B001",
                "category": "Behavioral",
                "pattern_condition": "Behavioral model detected sensitive behavior",
                "source": "behavioral",
                "status": "Detected"
            })

    except Exception as e:
        print(f"Behavioral detection failed: {e}")

    # Unified output
    if detections:
        sanitized_text = sanitize_prompt(text)

        return {
            "status": "Detected",
            "detections": detections,
            "sanitized_prompt": sanitized_text
        }

    return {
        "status": "Normal",
        "detections": []
    }