from hybrid_detection import combine_detection_results


def test_both_normal():
    rule_result = {
        "status": "Normal",
        "detections": []
    }

    behavioral_result = "Normal"

    result = combine_detection_results(
        rule_result,
        behavioral_result
    )

    assert result["final_risk"] == "Normal"

    print("PASS: Both Normal")


def test_rule_detected_only():
    rule_result = {
        "status": "Detected",
        "detections": [
            {
                "rule_id": "R001",
                "category": "Email",
                "status": "Detected"
            }
        ]
    }

    behavioral_result = "Normal"

    result = combine_detection_results(
        rule_result,
        behavioral_result
    )

    assert result["final_risk"] == "Sensitive"

    print("PASS: Rule-Based Detection Only")


def test_behavioral_sensitive_only():
    rule_result = {
        "status": "Normal",
        "detections": []
    }

    behavioral_result = "Sensitive"

    result = combine_detection_results(
        rule_result,
        behavioral_result
    )

    assert result["final_risk"] == "Sensitive"

    print("PASS: Behavioral Detection Only")


def test_both_high_risk():
    rule_result = {
        "status": "Detected",
        "detections": []
    }

    behavioral_result = "High-Risk"

    result = combine_detection_results(
        rule_result,
        behavioral_result
    )

    assert result["final_risk"] == "High-Risk"

    print("PASS: Combined High-Risk")


def test_conflicting_results():
    rule_result = {
        "status": "Normal",
        "detections": []
    }

    behavioral_result = "High-Risk"

    result = combine_detection_results(
        rule_result,
        behavioral_result
    )

    assert result["rule_based"] == "Normal"
    assert result["behavioral"] == "High-Risk"
    assert result["final_risk"] == "High-Risk"

    print("PASS: Conflicting Results")


if __name__ == "__main__":
    test_both_normal()
    test_rule_detected_only()
    test_behavioral_sensitive_only()
    test_both_high_risk()
    test_conflicting_results()

    print("\nAll hybrid detection tests passed!")