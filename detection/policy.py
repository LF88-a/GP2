import json
from pathlib import Path

from detection.rules import (
    detect_email,
    detect_phone,
    detect_id,
    detect_password,
    detect_sensitive_keywords,
    detect_proximity
)


POLICY_FILE = Path(__file__).parent / "policies.json"


def load_policies():
    with open(POLICY_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def get_policy(rule_id):
    policies = load_policies()

    for policy in policies:
        if policy["rule_id"] == rule_id:
            return policy

    return None


RULE_DETECTORS = {
    "R001": detect_email,
    "R002": detect_phone,
    "R003": detect_id,
    "R004": detect_password,
    "R005": detect_sensitive_keywords,
    "R006": detect_proximity
}


def apply_policy(rule_id, text):
    policy = get_policy(rule_id)

    if policy is None:
        return None

    if policy["status"] != "Active":
        return None

    detector = RULE_DETECTORS.get(rule_id)

    if detector is None:
        return None

    if detector(text):
        return policy

    return None