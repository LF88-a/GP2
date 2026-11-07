from backend.hybrid_detection import combine_detection_results
from detection.policy_mapping import decide_from_hybrid


def test_sensitive_hybrid_result_is_blocked():
    hybrid = combine_detection_results(
        {"status": "Detected"},
        "Not Sensitive",
    )

    decision = decide_from_hybrid(hybrid)

    assert hybrid["final_classification"] == "Sensitive"
    assert decision["action"] == "Block"


def test_not_sensitive_hybrid_result_is_allowed():
    hybrid = combine_detection_results(
        {"status": "Not Detected"},
        "Not Sensitive",
    )

    decision = decide_from_hybrid(hybrid)

    assert hybrid["final_classification"] == "Not Sensitive"
    assert decision["action"] == "Allow"


def test_hybrid_error_is_blocked():
    hybrid = combine_detection_results(
        {"status": "Invalid"},
        "Not Sensitive",
    )

    decision = decide_from_hybrid(hybrid)

    assert hybrid["status"] == "error"
    assert decision["action"] == "Block"