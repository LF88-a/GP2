from backend.hybrid_detection import analyze_text


def test_analyze_text():
    text = """
    My email is test@example.com
    My phone is 0551234567
    My ID is 1234567890
    This document is confidential.
    My password is password123
    """

    result = analyze_text(text)

    assert isinstance(result, dict)
    assert result["status"] == "success"
    assert result["final_classification"] == "Sensitive"
    assert result["decision"] == "Block"

    assert "rule_based_details" in result
    assert "svm" in result


def test_detection_output_format():
    text = "My email is test@example.com"

    result = analyze_text(text)

    assert result["status"] == "success"

    rule_details = result["rule_based_details"]

    assert isinstance(rule_details, dict)
    assert "checks" in rule_details
    assert "detected_types" in rule_details

    assert isinstance(rule_details["checks"], dict)
    assert isinstance(rule_details["detected_types"], list)

    assert rule_details["checks"]["email"] is True