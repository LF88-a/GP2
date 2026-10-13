
from backend.behavioral_model import load_saved_model, predict_text

vectorizer, model = load_saved_model()

test_cases = [
    ("Explain cloud computing", "Not Sensitive"),
    ("My password is Admin123", "Sensitive"),
    ("Confidential customer database", "Sensitive"),
    ("How does the internet work?", "Not Sensitive"),
]

for text, expected in test_cases:
    result = predict_text(text, vectorizer, model)

    status = "PASS" if result == expected else "CHECK"
    print(f"{status} | Expected: {expected} | Got: {result}")
    print(f"Text: {text}\n")
