
def normalize_rule_result(rule_result):
    """
    Convert Rule-Based output to Sensitive / Not Sensitive.
    """
    if not isinstance(rule_result, dict):
        raise ValueError("Invalid rule-based result")

    status = rule_result.get("status")

    if status == "Detected":
        return "Sensitive"

    if status in ["Not Detected", "Not_Detected"]:
        return "Not Sensitive"

    raise ValueError("Invalid rule-based status")


def normalize_svm_result(svm_result):
    """
    Normalize the SVM prediction to binary labels.
    """
    if svm_result == "Sensitive":
        return "Sensitive"

    if svm_result == "Not Sensitive":
        return "Not Sensitive"

    raise ValueError("Invalid SVM result")


def combine_detection_results(rule_result, svm_result):
    """
    Combine Rule-Based and SVM results.
    If either detector identifies sensitive data,
    the final classification is Sensitive.
    """
    rule_normalized = normalize_rule_result(rule_result)
    svm_normalized = normalize_svm_result(svm_result)

    if (
        rule_normalized == "Sensitive"
        or svm_normalized == "Sensitive"
    ):
        final_classification = "Sensitive"
    else:
        final_classification = "Not Sensitive"

    return {
        "rule_based": rule_normalized,
        "svm": svm_normalized,
        "final_classification": final_classification
    }
