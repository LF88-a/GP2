from detection.output import analyze_prompt


def test_analyze_prompt():
    prompt = """
    My email is test@example.com
    My phone is 0551234567
    My ID is 1234567890
    This document is confidential.
    My password is password123
    """

    result = analyze_prompt(prompt)

    assert isinstance(result, dict)
    assert "detections" in result
    assert isinstance(result["detections"], list)


def test_detection_output_format():
    prompt = "My email is test@example.com"

    result = analyze_prompt(prompt)

    required_fields = [
        "rule_id",
        "category",
        "pattern_condition",
        "status"
    ]

    for detection in result["detections"]:
        for field in required_fields:
            assert field in detection