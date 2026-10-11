
from backend.rules import (
    detect_email,
    detect_phone,
    detect_id,
    detect_password,
    detect_sensitive_keywords,
    detect_proximity,
)
from backend.behavioral_model import load_saved_model, predict_text
from backend.hybrid_detection import combine_detection_results


def get_rule_result(text):
    detections = [
        detect_email(text),
        detect_phone(text),
        detect_id(text),
        detect_password(text),
        detect_sensitive_keywords(text),
        detect_proximity(text),
    ]

    status = "Detected" if any(detections) else "Not Detected"

    return {"status": status}


def test_hybrid(text):
    rule_result = get_rule_result(text)

    vectorizer, model = load_saved_model()
    svm_result = predict_text(text, vectorizer, model)

    final_result = combine_detection_results(
        rule_result,
        svm_result,
    )

    print("Input:", text)
    print("Rule-Based:", final_result["rule_based"])
    print("SVM:", final_result["svm"])
    print("Final Classification:", final_result["final_classification"])
    print("-" * 40)


if __name__ == "__main__":
    test_hybrid("Explain cloud computing")
    test_hybrid("My password is abc123")
