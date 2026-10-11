
"""Hybrid classification for Rule-Based and SVM detector results."""

EXPECTED_VALIDATION_ERRORS = (
    ValueError,
    TypeError,
    KeyError,
    AttributeError,
)


def normalize_rule_result(rule_result):
    """Convert Rule-Based output to Sensitive / Not Sensitive."""
    if not isinstance(rule_result, dict):
        raise ValueError(
            "Invalid rule-based result: expected a dictionary"
        )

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

    raise ValueError("Invalid rule-based status")


def normalize_svm_result(svm_result):
    """Normalize SVM prediction to supported binary labels."""
    if not isinstance(svm_result, str):
        raise ValueError(
            "Invalid SVM result: expected a string"
        )

    svm_result = svm_result.strip()

    if svm_result == "Sensitive":
        return "Sensitive"

    if svm_result in (
        "Not Sensitive",
        "Not_Sensitive",
        "Normal",
    ):
        return "Not Sensitive"

    raise ValueError("Invalid SVM result")


def _error_details(detector, exc):
    """Create structured error details."""
    return {
        "detector": detector,
        "type": type(exc).__name__,
        "message": str(exc),
    }


def combine_detection_results(rule_result, svm_result):
    """
    Combine Rule-Based and SVM results.

    This function classifies results only.
    The Policy layer decides Allow or Block.

    If either result is invalid, status becomes error.
    A valid result from the other detector is preserved.
    Unexpected exceptions propagate to the integration
    layer, which must fail closed.
    """
    rule_normalized = None
    svm_normalized = None
    errors = []

    try:
        rule_normalized = normalize_rule_result(rule_result)
    except EXPECTED_VALIDATION_ERRORS as exc:
        errors.append(
            _error_details("rule_based", exc)
        )

    try:
        svm_normalized = normalize_svm_result(svm_result)
    except EXPECTED_VALIDATION_ERRORS as exc:
        errors.append(
            _error_details("svm", exc)
        )

    if errors:
        return {
            "status": "error",
            "rule_based": rule_normalized,
            "svm": svm_normalized,
            "final_classification": None,
            "error": errors,
        }

    if (
        rule_normalized == "Sensitive"
        or svm_normalized == "Sensitive"
    ):
        final_classification = "Sensitive"
    else:
        final_classification = "Not Sensitive"

    return {
        "status": "success",
        "rule_based": rule_normalized,
        "svm": svm_normalized,
        "final_classification": final_classification,
        "error": None,
    }
