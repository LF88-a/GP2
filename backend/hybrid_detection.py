RISK_LEVELS = {
    "Normal": 0,
    "Sensitive": 1,
    "High-Risk": 2
}


def normalize_rule_result(rule_result):
    """
    Convert Rule-Based output to a standardized risk level.
    """

    if rule_result["status"] == "Detected":
        return "Sensitive"

    return "Normal"


def normalize_behavioral_result(behavioral_result):
    """
    Convert Behavioral output to a standardized risk level.
    """

    if behavioral_result in ["Normal", "Sensitive", "High-Risk"]:
        return behavioral_result

    raise ValueError("Invalid behavioral result")


def combine_detection_results(rule_result, behavioral_result):
    """
    Combine Rule-Based and Behavioral detection results.
    The highest risk level is selected.
    """

    rule_risk = normalize_rule_result(rule_result)
    behavioral_risk = normalize_behavioral_result(behavioral_result)

    if RISK_LEVELS[rule_risk] >= RISK_LEVELS[behavioral_risk]:
        final_risk = rule_risk
    else:
        final_risk = behavioral_risk

    return {
        "rule_based": rule_risk,
        "behavioral": behavioral_risk,
        "final_risk": final_risk
    }