
from backend.behavioral_model import load_saved_model, predict_text
from backend.hybrid_detection import analyze_text


def test_hybrid_safe_prompt():
    result = analyze_text("Explain cloud computing")

    assert result["status"] == "success"
    assert result["final_classification"] == "Not Sensitive"
    assert result["decision"] == "Allow"


def test_hybrid_sensitive_prompt():
    result = analyze_text("My password is abc123")

    assert result["status"] == "success"
    assert result["final_classification"] == "Sensitive"
    assert result["decision"] == "Block"


if __name__ == "__main__":
    vectorizer, model = load_saved_model()

    for text in [
        "Explain cloud computing",
        "My password is abc123",
    ]:
        result = analyze_text(text, vectorizer, model)
        print("Input:", text)
        print("Classification:", result["final_classification"])
        print("Decision:", result["decision"])
        print("-" * 40)
