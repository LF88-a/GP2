from detection.output import analyze_prompt


def test_active_email_policy():
    result = analyze_prompt("My email is test@gmail.com")

    assert result["status"] == "Detected"
    assert len(result["detections"]) == 1
    assert result["detections"][0]["rule_id"] == "R001"
    assert result["detections"][0]["category"] == "Email"


def test_active_id_policy():
    result = analyze_prompt("My ID is 1234567890")

    assert result["status"] == "Detected"
    assert len(result["detections"]) == 1
    assert result["detections"][0]["rule_id"] == "R003"
    assert result["detections"][0]["category"] == "ID"


def test_normal_prompt():
    result = analyze_prompt("What is the weather today?")

    assert result["status"] == "Normal"
    assert result["detections"] == []


def test_multiple_active_policies():
    result = analyze_prompt(
        "My email is test@gmail.com and my ID is 1234567890"
    )

    assert result["status"] == "Detected"

    rule_ids = [detection["rule_id"] for detection in result["detections"]]

    assert "R001" in rule_ids
    assert "R003" in rule_ids