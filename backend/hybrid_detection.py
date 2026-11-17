"""Hybrid Detection Engine: Rule-Based + SVM."""

from .rules import (
    detect_email,
    detect_phone,
    detect_id,
    detect_password,
    detect_sensitive_keywords,
    detect_proximity,
)
from .behavioral_model import load_saved_model, predict_text
from detection.policy_mapping import map_risk_to_action


def run_rule_based(text):
    """Run all Rule-Based checks on the same input text."""
    if not isinstance(text, str):
        raise ValueError("Input text must be a string")

    checks = {
        "email": detect_email(text),
        "phone": detect_phone(text),
        "id": detect_id(text),
        "password": detect_password(text),
        "sensitive_keywords": detect_sensitive_keywords(text),
        "proximity": detect_proximity(text.lower()),
    }

    detected = [name for name, found in checks.items() if found]

    return {
        "status": "Detected" if detected else "Not Detected",
        "checks": checks,
        "detected_types": detected,
    }


def normalize_rule_result(rule_result):
    """Normalize Rule-Based output to binary classification."""
    if not isinstance(rule_result, dict):
        raise ValueError("Invalid Rule-Based result")

    status = rule_result.get("status")

    if status in ("Detected", "Sensitive"):
        return "Sensitive"

    if status in (
        "Not Detected",
        "Not_Detected",
        "Not Sensitive",
        "Not_Sensitive",
        "Normal",
    ):
        return "Not Sensitive"

    raise ValueError("Invalid Rule-Based status")


def normalize_svm_result(svm_result):
    """Normalize SVM output to binary classification."""
    if not isinstance(svm_result, str):
        raise ValueError("Invalid SVM result")

    result = svm_result.strip().lower()

    if result == "sensitive":
        return "Sensitive"

    if result in ("not sensitive", "not_sensitive", "normal"):
        return "Not Sensitive"

    raise ValueError("Invalid SVM label")


def combine_detection_results(rule_result, svm_result):
    """
    Combine Rule-Based and SVM results.
    Apply configured policy actions within Hybrid Detection.
    Invalid results fail safely with Block.
    """
    try:
        rule_classification = normalize_rule_result(rule_result)
        svm_classification = normalize_svm_result(svm_result)

    except (ValueError, TypeError, KeyError, AttributeError) as exc:
        return {
            "status": "error",
            "rule_based": None,
            "svm": None,
            "final_classification": None,
            "decision": "Block",
            "error": {
                "type": type(exc).__name__,
                "message": str(exc),
            },
        }

    sensitive = (
        rule_classification == "Sensitive"
        or svm_classification == "Sensitive"
    )

    final_classification = (
        "Sensitive" if sensitive else "Not Sensitive"
    )

    # Read the configured action from policy_actions.json.
    try:
        decision = map_risk_to_action(final_classification)

    except (ValueError, KeyError, TypeError, OSError) as exc:
        return {
            "status": "error",
            "rule_based": rule_classification,
            "svm": svm_classification,
            "final_classification": final_classification,
            "decision": "Block",
            "error": {
                "type": type(exc).__name__,
                "message": "Policy mapping failed",
            },
        }

    return {
        "status": "success",
        "rule_based": rule_classification,
        "svm": svm_classification,
        "final_classification": final_classification,
        "decision": decision,
        "error": None,
    }


def analyze_text(text, vectorizer=None, model=None):
    """
    Run both detectors on the same text, then combine their results.
    Any detector failure returns an error and a Block decision.
    """
    if not isinstance(text, str):
        return {
            "status": "error",
            "rule_based": None,
            "svm": None,
            "final_classification": None,
            "decision": "Block",
            "error": {
                "type": "ValueError",
                "message": "Input text must be a string",
            },
        }

    rule_details = None
    svm_result = None
    errors = []

    try:
        rule_details = run_rule_based(text)
    except (ValueError, TypeError, KeyError, AttributeError) as exc:
        errors.append({
            "detector": "rule_based",
            "type": type(exc).__name__,
            "message": str(exc),
        })

    try:
        if vectorizer is None or model is None:
            vectorizer, model = load_saved_model()

        svm_result = predict_text(text, vectorizer, model)

    except Exception as exc:
        errors.append({
            "detector": "svm",
            "type": type(exc).__name__,
            "message": str(exc),
        })

    if errors:
        return {
            "status": "error",
            "rule_based": rule_details,
            "svm": svm_result,
            "final_classification": None,
            "decision": "Block",
            "error": errors,
        }

    result = combine_detection_results(rule_details, svm_result)

    # Preserve detailed Rule-Based results.
    result["rule_based_details"] = rule_details

    return result