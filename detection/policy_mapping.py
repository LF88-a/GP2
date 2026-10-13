import json
from pathlib import Path


POLICY_ACTIONS_FILE = Path(__file__).parent / "policy_actions.json"

# Backward compatibility for older SVM labels.
SVM_SENSITIVE = {"sensitive", "high risk"}
SVM_NOT_SENSITIVE = {"not sensitive", "normal"}

# Fail-safe action.
FALLBACK_ACTION = "Block"


def load_policy_actions():
    """Load classification-to-action policy mapping."""
    with open(POLICY_ACTIONS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def map_risk_to_action(risk_level):
    """Map a valid classification to its policy action."""
    if not isinstance(risk_level, str):
        raise ValueError("Classification must be a string")

    classification = risk_level.strip().lower()
    policy_actions = load_policy_actions()

    for label, policy in policy_actions.items():
        if label.strip().lower() == classification:
            action = policy.get("action")

            if action not in ("Allow", "Block"):
                raise ValueError("Invalid policy action")

            return action

    raise ValueError("Invalid classification")


def get_policy_action(classification):
    """Return the classification and its policy action."""
    return {
        "classification": classification,
        "action": map_risk_to_action(classification)
    }


def _rule_flagged(rule_result):
    """
    Return:
        True  - sensitive data detected
        False - valid non-sensitive result
        None  - invalid result
    """
    if not isinstance(rule_result, dict):
        return None

    status = rule_result.get("status")

    if status in ("Detected", "Sensitive"):
        return True

    if status in (
        "Not Detected",
        "Not_Detected",
        "Not Sensitive",
        "Not_Sensitive",
        "Normal",
    ):
        return False

    return None


def _svm_flagged(svm_label):
    """
    Return:
        True  - SVM predicts Sensitive
        False - SVM predicts Not Sensitive
        None  - invalid result
    """
    if not isinstance(svm_label, str):
        return None

    label = svm_label.strip().lower()

    if label in SVM_SENSITIVE:
        return True

    if label in SVM_NOT_SENSITIVE:
        return False

    return None


def decide(rule_result, svm_label):
    """
    Legacy interface for separate Rule-Based and SVM results.
    Any invalid detector result leads to Block.
    """
    rule_hit = _rule_flagged(rule_result)
    svm_hit = _svm_flagged(svm_label)

    if rule_hit is None or svm_hit is None:
        if rule_hit is True or svm_hit is True:
            classification = "Sensitive"
        else:
            classification = "Unknown"

        if rule_hit is True and svm_hit is True:
            source = "both"
        elif rule_hit is True:
            source = "rule_based"
        elif svm_hit is True:
            source = "svm"
        else:
            source = "none"

        reasons = []

        if rule_hit is None:
            reasons.append("Rule-Based failed or returned invalid data")

        if svm_hit is None:
            reasons.append("SVM failed or returned invalid data")

        return {
            "classification": classification,
            "action": FALLBACK_ACTION,
            "source": source,
            "reason": "; ".join(reasons)
        }

    if rule_hit or svm_hit:
        classification = "Sensitive"

        if rule_hit and svm_hit:
            source = "both"
        elif rule_hit:
            source = "rule_based"
        else:
            source = "svm"
    else:
        classification = "Not Sensitive"
        source = "both_agree"

    result = get_policy_action(classification)
    result["source"] = source
    result["reason"] = "Both detectors returned valid results"

    return result


def decide_from_hybrid(hybrid_result):
    """
    Convert the Hybrid Detection output into a policy decision.

    Expected input:
        {
            "status": "success",
            "final_classification": "Sensitive" or "Not Sensitive",
            "error": None
        }

    Any error or invalid result leads to Block.
    """
    if not isinstance(hybrid_result, dict):
        return {
            "classification": "Unknown",
            "action": FALLBACK_ACTION,
            "source": "none",
            "reason": "Invalid hybrid result"
        }

    if hybrid_result.get("status") != "success":
        return {
            "classification": "Unknown",
            "action": FALLBACK_ACTION,
            "source": "hybrid",
            "reason": (
                f"Hybrid detection failed: "
                f"{hybrid_result.get('error')}"
            )
        }

    classification = hybrid_result.get("final_classification")

    if classification not in ("Sensitive", "Not Sensitive"):
        return {
            "classification": "Unknown",
            "action": FALLBACK_ACTION,
            "source": "hybrid",
            "reason": "Invalid hybrid classification"
        }

    try:
        result = get_policy_action(classification)
    except (ValueError, KeyError, TypeError, OSError):
        return {
            "classification": classification,
            "action": FALLBACK_ACTION,
            "source": "hybrid",
            "reason": "Policy mapping failed"
        }

    result["source"] = "hybrid"
    result["reason"] = "Hybrid detection completed successfully"

    return result