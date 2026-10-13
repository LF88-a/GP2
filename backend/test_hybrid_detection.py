
import pytest

import backend.hybrid_detection as hybrid
from backend.hybrid_detection import (
    combine_detection_results,
    analyze_text,
)


NOT_SENSITIVE_RULE = {
    "status": "Not Detected",
    "detections": [],
}

SENSITIVE_RULE = {
    "status": "Detected",
    "detections": [{"category": "Email"}],
}


# 1. Test the four required decision combinations

@pytest.mark.parametrize(
    "rule_result, svm_result, expected_class, expected_decision",
    [
        (SENSITIVE_RULE, "Sensitive", "Sensitive", "Block"),
        (
            NOT_SENSITIVE_RULE,
            "Not Sensitive",
            "Not Sensitive",
            "Allow",
        ),
        (SENSITIVE_RULE, "Not Sensitive", "Sensitive", "Block"),
        (NOT_SENSITIVE_RULE, "Sensitive", "Sensitive", "Block"),
    ],
)
def test_four_hybrid_decisions(
    rule_result, svm_result, expected_class, expected_decision
):
    result = combine_detection_results(rule_result, svm_result)

    assert result["status"] == "success"
    assert result["rule_based"] == (
        "Sensitive"
        if rule_result["status"] == "Detected"
        else "Not Sensitive"
    )
    assert result["svm"] == svm_result
    assert result["final_classification"] == expected_class
    assert result["decision"] == expected_decision
    assert result["error"] is None


# 2. Test invalid detector results fail closed

def test_rule_based_failure():
    result = combine_detection_results(
        {"status": "INVALID"},
        "Not Sensitive",
    )

    assert result["status"] == "error"
    assert result["final_classification"] is None
    assert result["decision"] == "Block"
    assert result["error"] is not None


def test_svm_failure():
    result = combine_detection_results(
        SENSITIVE_RULE,
        "INVALID",
    )

    assert result["status"] == "error"
    assert result["final_classification"] is None
    assert result["decision"] == "Block"
    assert result["error"] is not None


def test_both_fail():
    result = combine_detection_results(
        {"status": "INVALID"},
        "INVALID",
    )

    assert result["status"] == "error"
    assert result["final_classification"] is None
    assert result["decision"] == "Block"
    assert result["error"] is not None


# 3. Preserve unexpected-error behavior of the combination function

def test_unexpected_rule_error(monkeypatch):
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
    def raise_error(_):
        raise RuntimeError("Unexpected SVM error")

    monkeypatch.setattr(
        hybrid, "normalize_svm_result", raise_error
    )

    with pytest.raises(RuntimeError):
        hybrid.combine_detection_results(
            NOT_SENSITIVE_RULE, "Not Sensitive"
        )


# 4. Test actual integration: both detectors receive the same text

@pytest.mark.parametrize(
    "rule_result, svm_result, expected_class, expected_decision",
    [
        (SENSITIVE_RULE, "Sensitive", "Sensitive", "Block"),
        (
            NOT_SENSITIVE_RULE,
            "Not Sensitive",
            "Not Sensitive",
            "Allow",
        ),
        (SENSITIVE_RULE, "Not Sensitive", "Sensitive", "Block"),
        (NOT_SENSITIVE_RULE, "Sensitive", "Sensitive", "Block"),
    ],
)
def test_analyze_text_runs_both_detectors(
    monkeypatch,
    rule_result,
    svm_result,
    expected_class,
    expected_decision,
):
    input_text = "The same test text"
    received_by_rules = []
    received_by_svm = []

    def fake_rule_detector(text):
        received_by_rules.append(text)
        return rule_result

    def fake_svm_predictor(text, vectorizer, model):
        received_by_svm.append(text)
        assert vectorizer == "test-vectorizer"
        assert model == "test-model"
        return svm_result

    monkeypatch.setattr(
        hybrid, "run_rule_based", fake_rule_detector
    )
    monkeypatch.setattr(
        hybrid, "predict_text", fake_svm_predictor
    )

    result = analyze_text(
        input_text,
        vectorizer="test-vectorizer",
        model="test-model",
    )

    assert received_by_rules == [input_text]
    assert received_by_svm == [input_text]
    assert result["status"] == "success"
    assert result["final_classification"] == expected_class
    assert result["decision"] == expected_decision
    assert result["rule_based_details"] == rule_result


def test_analyze_text_blocks_if_svm_fails(monkeypatch):
    def fake_rule_detector(text):
        return NOT_SENSITIVE_RULE

    def failing_svm(text, vectorizer, model):
        raise RuntimeError("SVM unavailable")

    monkeypatch.setattr(
        hybrid, "run_rule_based", fake_rule_detector
    )
    monkeypatch.setattr(
        hybrid, "predict_text", failing_svm
    )

    result = analyze_text(
        "Test text",
        vectorizer="test-vectorizer",
        model="test-model",
    )

    assert result["status"] == "error"
    assert result["final_classification"] is None
    assert result["decision"] == "Block"
    assert result["error"] is not None


def test_analyze_text_rejects_invalid_input():
    result = analyze_text(
        None,
        vectorizer="test-vectorizer",
        model="test-model",
    )

    assert result["status"] == "error"
    assert result["decision"] == "Block"
