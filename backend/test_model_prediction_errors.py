import pytest

from backend.behavioral_model import (
    create_tfidf_vectorizer,
    create_svm_model,
    predict_text,
    train_svm_model,
)
from backend.hybrid_detection import analyze_text


@pytest.fixture
def trained_model():
    texts = [
        "What is a firewall?",
        "Explain how DNS works",
        "Write a poem about the sea",
        "My password is secret123",
        "Customer confidential information",
        "My email is ali@example.com",
    ]

    labels = [
        "Not Sensitive",
        "Not Sensitive",
        "Not Sensitive",
        "Sensitive",
        "Sensitive",
        "Sensitive",
    ]

    return train_svm_model(texts, labels)


def test_valid_prompt_returns_final_label(trained_model):
    vectorizer, model = trained_model

    result = predict_text(
        "What is a firewall?",
        vectorizer,
        model,
    )

    assert result in ("Sensitive", "Not Sensitive")


@pytest.mark.parametrize("bad_text", [None, 123, ["text"]])
def test_invalid_text_is_rejected(trained_model, bad_text):
    vectorizer, model = trained_model

    with pytest.raises(ValueError, match="Input must be a string"):
        predict_text(bad_text, vectorizer, model)


def test_untrained_model_cannot_predict():
    vectorizer = create_tfidf_vectorizer()
    model = create_svm_model()

    with pytest.raises(ValueError):
        predict_text(
            "What is a firewall?",
            vectorizer,
            model,
        )


def test_unknown_model_label_is_rejected():
    class WeirdLabelModel:
        def predict(self, vectors):
            return ["banana"]

    vectorizer = create_tfidf_vectorizer()
    vectorizer.fit(["What is a firewall?"])

    with pytest.raises(ValueError, match="Unexpected model label"):
        predict_text(
            "What is a firewall?",
            vectorizer,
            WeirdLabelModel(),
        )


def test_training_returns_vectorizer_and_model(trained_model):
    vectorizer, model = trained_model

    assert vectorizer is not None
    assert model is not None


def test_create_tfidf_vectorizer():
    assert create_tfidf_vectorizer() is not None


def test_create_svm_model():
    assert create_svm_model() is not None


def test_svm_sensitive_result_is_blocked(monkeypatch):
    monkeypatch.setattr(
        "backend.hybrid_detection.run_rule_based",
        lambda text: {
            "status": "Not Detected",
            "checks": {},
            "detected_types": [],
        },
    )

    monkeypatch.setattr(
        "backend.hybrid_detection.load_saved_model",
        lambda: (object(), object()),
    )

    monkeypatch.setattr(
        "backend.hybrid_detection.predict_text",
        lambda text, vectorizer, model: "Sensitive",
    )

    result = analyze_text("test prompt")

    assert result["status"] == "success"
    assert result["svm"] == "Sensitive"
    assert result["final_classification"] == "Sensitive"
    assert result["decision"] == "Block"


def test_model_loading_failure_blocks_analysis(monkeypatch):
    monkeypatch.setattr(
        "backend.hybrid_detection.run_rule_based",
        lambda text: {
            "status": "Not Detected",
            "checks": {},
            "detected_types": [],
        },
    )

    def fail_loading():
        raise FileNotFoundError("Saved model files not found")

    monkeypatch.setattr(
        "backend.hybrid_detection.load_saved_model",
        fail_loading,
    )

    result = analyze_text("What is a firewall?")

    assert result["status"] == "error"
    assert result["final_classification"] is None
    assert result["decision"] == "Block"
    assert result["error"][0]["detector"] == "svm"