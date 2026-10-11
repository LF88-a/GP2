
import pytest

from backend.hybrid_detection import combine_detection_results


NOT_SENSITIVE_RULE = {
    "status": "Not Detected",
    "detections": []
}

SENSITIVE_RULE = {
    "status": "Detected",
    "detections": [{"category": "Email"}]
}


def test_both_not_sensitive():
    result = combine_detection_results(
        NOT_SENSITIVE_RULE, "Not Sensitive"
    )
    assert result["status"] == "success"
    assert result["final_classification"] == "Not Sensitive"


def test_both_sensitive():
    result = combine_detection_results(
        SENSITIVE_RULE, "Sensitive"
    )
    assert result["status"] == "success"
    assert result["final_classification"] == "Sensitive"


def test_rule_based_sensitive():
    result = combine_detection_results(
        SENSITIVE_RULE, "Not Sensitive"
    )
    assert result["final_classification"] == "Sensitive"


def test_svm_sensitive():
    result = combine_detection_results(
        NOT_SENSITIVE_RULE, "Sensitive"
    )
    assert result["final_classification"] == "Sensitive"


def test_rule_based_failure():
    result = combine_detection_results(
        {"status": "INVALID"}, "Not Sensitive"
    )
    assert result["status"] == "error"
    assert result["final_classification"] is None
    assert result["svm"] == "Not Sensitive"
    assert result["error"] is not None


def test_svm_failure():
    result = combine_detection_results(
        SENSITIVE_RULE, "INVALID"
    )
    assert result["status"] == "error"
    assert result["final_classification"] is None
    assert result["rule_based"] == "Sensitive"
    assert result["error"] is not None


def test_both_fail():
    result = combine_detection_results(
        {"status": "INVALID"}, "INVALID"
    )
    assert result["status"] == "error"
    assert result["final_classification"] is None
    assert len(result["error"]) == 2


def test_unexpected_rule_error(monkeypatch):
    import backend.hybrid_detection as hybrid

    def raise_error(_):
        raise RuntimeError("Unexpected rule error")

    monkeypatch.setattr(
        hybrid, "normalize_rule_result", raise_error
    )

    with pytest.raises(RuntimeError):
        hybrid.combine_detection_results(
            NOT_SENSITIVE_RULE, "Not Sensitive"
        )


def test_unexpected_svm_error(monkeypatch):
    import backend.hybrid_detection as hybrid

    def raise_error(_):
        raise RuntimeError("Unexpected SVM error")

    monkeypatch.setattr(
        hybrid, "normalize_svm_result", raise_error
    )

    with pytest.raises(RuntimeError):
        hybrid.combine_detection_results(
            NOT_SENSITIVE_RULE, "Not Sensitive"
        )
