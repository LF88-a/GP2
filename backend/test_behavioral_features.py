
from backend.behavioral_model import (
    train_svm_model,
    predict_text,
)


def get_test_model():
    texts = [
        "Explain cloud computing",
        "What is a computer network",
        "How does the internet work",
        "Describe software development",
        "My password is Admin123",
        "Confidential customer database",
        "Employee salary records",
        "Private financial information",
    ]

    labels = [
        "Not Sensitive",
        "Not Sensitive",
        "Not Sensitive",
        "Not Sensitive",
        "Sensitive",
        "Sensitive",
        "Sensitive",
        "Sensitive",
    ]

    return train_svm_model(texts, labels)


def test_training():
    vectorizer, model = get_test_model()

    assert vectorizer is not None
    assert model is not None

    print("PASS: TF-IDF and SVM training")


def test_not_sensitive_prediction():
    vectorizer, model = get_test_model()

    result = predict_text(
        "Explain cloud computing",
        vectorizer,
        model,
    )

    assert result == "Not Sensitive"

    print("PASS: Not Sensitive prediction")


def test_sensitive_prediction():
    vectorizer, model = get_test_model()

    result = predict_text(
        "My password is Admin123",
        vectorizer,
        model,
    )

    assert result == "Sensitive"

    print("PASS: Sensitive prediction")


def test_invalid_input():
    vectorizer, model = get_test_model()

    try:
        predict_text(12345, vectorizer, model)
        assert False, "Expected ValueError"
    except ValueError:
        print("PASS: Invalid input")


if __name__ == "__main__":
    test_training()
    test_not_sensitive_prediction()
    test_sensitive_prediction()
    test_invalid_input()

    print("\nAll TF-IDF and SVM tests passed!")
