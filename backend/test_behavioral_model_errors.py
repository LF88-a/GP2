import pytest
from backend.behavioral_model import (
    create_tfidf_vectorizer,
    predict_text,
    train_svm_model,
)
def test_predict_text_rejects_non_string():
    vectorizer, model = train_svm_model(
        ["What is a firewall?", "My password is secret123"],
        ["Not Sensitive", "Sensitive"],
    )
    with pytest.raises(ValueError, match="Input must be a string"):
        predict_text(123, vectorizer, model)
def test_train_svm_model_returns_vectorizer_and_model():
    vectorizer, model = train_svm_model(
        [
            "What is a firewall?",
            "Explain how DNS works",
            "My password is secret123",
            "Customer confidential information",
        ],
        [
            "Not Sensitive",
            "Not Sensitive",
            "Sensitive",
            "Sensitive",
        ],
    )
    assert vectorizer is not None
    assert model is not None
def test_create_tfidf_vectorizer():
    vectorizer = create_tfidf_vectorizer()
    assert vectorizer is not None