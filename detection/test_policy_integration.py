from backend.hybrid_detection import analyze_text
from detection.policy_mapping import decide_from_hybrid


def test_active_email_policy():
    hybrid_result = analyze_text("My email is test@gmail.com")
    result = decide_from_hybrid(hybrid_result)

    assert result["classification"] == "Sensitive"
    assert result["action"] == "Block"
    assert result["source"] == "hybrid"


def test_active_id_policy():
    hybrid_result = analyze_text("My ID is 1234567890")
    result = decide_from_hybrid(hybrid_result)

    assert result["classification"] == "Sensitive"
    assert result["action"] == "Block"
    assert result["source"] == "hybrid"


def test_normal_prompt():
    hybrid_result = analyze_text("What is the weather today?")
    result = decide_from_hybrid(hybrid_result)

    assert result["classification"] == "Not Sensitive"
    assert result["action"] == "Allow"
    assert result["source"] == "hybrid"


def test_multiple_active_policies():
    text = "My email is test@gmail.com and my ID is 1234567890"

    hybrid_result = analyze_text(text)
    result = decide_from_hybrid(hybrid_result)

    assert result["classification"] == "Sensitive"
    assert result["action"] == "Block"
    assert result["source"] == "hybrid"