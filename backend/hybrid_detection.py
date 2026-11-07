"""Hybrid Detection Engine: Rule-Based + SVM."""

from datetime import datetime
import json
from pathlib import Path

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


# Central Activity Log
LOG_FILE = (
    Path(__file__).resolve().parent.parent
    / "detection"
    / "logs.json"
)


def save_activity_log(result, user_id="unknown"):
    """Save one complete log for each analysis."""

    rule_based = result.get("rule_based")

    log = {
        "timestamp": datetime.now().isoformat(),
        "user_id": user_id,
        "activity": "Prompt Analysis",
        "rule_based": rule_based,
        "rule_based_details": result.get(
            "rule_based_details",
            rule_based if isinstance(rule_based, dict) else None
        ),
        "svm": result.get("svm"),
        "final_classification": result.get(
            "final_classification"
        ),
        "decision": result.get("decision", "Block"),
        "status": result.get("status", "error"),
    }

    if result.get("error") is not None:
        log["error"] = result["error"]

    try:
        LOG_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        existing_logs = []

        if LOG_FILE.exists():
            with open(
                LOG_FILE, "r", encoding="utf-8"
            ) as file:
                existing_logs = json.load(file)

            if not isinstance(existing_logs, list):
                raise ValueError("Invalid log file format")

        existing_logs.append(log)

        with open(
            LOG_FILE, "w", encoding="utf-8"
        ) as file:
            json.dump(
                existing_logs,
                file,
                indent=4
            )

    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print("Logging error:", str(exc))


def run_rule_based(text):
    """Run all Rule-Based checks on the input text."""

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

    detected = [
        name for name, found in checks.items()
        if found
    ]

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

    if result in (
        "not sensitive",
        "not_sensitive",
        "normal",
    ):
        return "Not Sensitive"

    raise ValueError("Invalid SVM label")


def combine_detection_results(rule_result, svm_result):
    """Combine both detectors using conservative OR logic."""

    try:
        rule_classification = normalize_rule_result(
            rule_result
        )

        svm_classification = normalize_svm_result(
            svm_result
        )

    except (
        ValueError,
        TypeError,
        KeyError,
        AttributeError
    ) as exc:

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

    try:
        decision = map_risk_to_action(
            final_classification
        )

    except (
        ValueError,
        KeyError,
        TypeError,
        OSError
    ) as exc:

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
    Run Rule-Based and SVM detection.
    Save one complete activity log per analysis.
    Fail safely with Block if a detector fails.
    """

    result = {
        "status": "error",
        "rule_based": None,
        "svm": None,
        "final_classification": None,
        "decision": "Block",
        "error": [],
    }

    rule_details = None
    svm_result = None
    errors = []

    try:

        if not isinstance(text, str):
            errors.append({
                "detector": "input",
                "type": "ValueError",
                "message": "Input text must be a string",
            })

        else:

            # Rule-Based Detection
            try:
                rule_details = run_rule_based(text)

            except Exception as exc:
                errors.append({
                    "detector": "rule_based",
                    "type": type(exc).__name__,
                    "message": str(exc),
                })

            # SVM Detection
            try:
                if vectorizer is None or model is None:
                    vectorizer, model = load_saved_model()

                svm_result = predict_text(
                    text,
                    vectorizer,
                    model
                )

            except Exception as exc:
                errors.append({
                    "detector": "svm",
                    "type": type(exc).__name__,
                    "message": "SVM prediction failed",
                })

            # Combine Detection Results
            if errors:

                result = {
                    "status": "error",
                    "rule_based": rule_details,
                    "svm": svm_result,
                    "final_classification": None,
                    "decision": "Block",
                    "error": errors,
                }

                if rule_details is not None:
                    result["rule_based_details"] = rule_details

            else:

                result = combine_detection_results(
                    rule_details,
                    svm_result
                )

                result["rule_based_details"] = rule_details

                # Preserve the existing error-list structure
                if result["status"] == "error":
                    error_detail = result.get("error")

                    if isinstance(error_detail, dict):
                        result["error"] = [{
                            "detector": "hybrid",
                            **error_detail,
                        }]

    except Exception as exc:

        result = {
            "status": "error",
            "rule_based": rule_details,
            "svm": svm_result,
            "final_classification": None,
            "decision": "Block",
            "error": [{
                "detector": "hybrid",
                "type": type(exc).__name__,
                "message": str(exc),
            }],
        }

        if rule_details is not None:
            result["rule_based_details"] = rule_details

    finally:

        # Save exactly one log per analysis
        save_activity_log(result)

    return result