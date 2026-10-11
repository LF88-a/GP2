
from backend.hybrid_detection import combine_detection_results


def test_both_not_sensitive():
    rule_result = {
        "status": "Not Detected",
        "detections": []
    }

    result = combine_detection_results(
        rule_result,
        "Not Sensitive"
    )

    assert result["final_classification"] == "Not Sensitive"
    print("PASS: Both Not Sensitive")


def test_rule_based_sensitive_only():
    rule_result = {
        "status": "Detected",
        "detections": [{"category": "Email"}]
    }

    result = combine_detection_results(
        rule_result,
        "Not Sensitive"
    )

    assert result["final_classification"] == "Sensitive"
    print("PASS: Rule-Based Sensitive Only")


def test_svm_sensitive_only():
    rule_result = {
        "status": "Not Detected",
        "detections": []
    }

    result = combine_detection_results(
        rule_result,
        "Sensitive"
    )

    assert result["final_classification"] == "Sensitive"
    print("PASS: SVM Sensitive Only")


def test_both_sensitive():
    rule_result = {
        "status": "Detected",
        "detections": []
    }

    result = combine_detection_results(
        rule_result,
        "Sensitive"
    )

    assert result["final_classification"] == "Sensitive"
    print("PASS: Both Sensitive")


def test_conflicting_results():
    rule_result = {
        "status": "Not Detected",
        "detections": []
    }

    result = combine_detection_results(
        rule_result,
        "Sensitive"
    )

    assert result["rule_based"] == "Not Sensitive"
    assert result["svm"] == "Sensitive"
    assert result["final_classification"] == "Sensitive"

    print("PASS: Conflicting Results")


if __name__ == "__main__":
    test_both_not_sensitive()
    test_rule_based_sensitive_only()
    test_svm_sensitive_only()
    test_both_sensitive()
    test_conflicting_results()

    print("\nAll hybrid detection tests passed!")
