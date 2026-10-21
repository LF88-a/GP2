from rules import (
    detect_email,
    detect_phone,
    detect_id,
    detect_password,
    detect_sensitive_keywords,
)

test_cases = [
    ("Clouds are Cooler than Smoke", "Not Sensitive"),
    ("Which Diet is Best?", "Not Sensitive"),
    ("Last Year's Flu Shot Imperfect But Effective", "Not Sensitive"),
    ("My email is sara@gmail.com", "Sensitive"),
    ("My password is Admin123", "Sensitive"),
    ("Confidential customer database", "Sensitive"),
]

for text, expected in test_cases:

    result = (
        detect_email(text)
        or detect_phone(text)
        or detect_id(text)
        or detect_password(text)
        or detect_sensitive_keywords(text)
    )

    classification = (
        "Sensitive"
        if result
        else "Not Sensitive"
    )

    status = (
        "PASS"
        if classification == expected
        else "FAIL"
    )

    print(
        f"{status} | Expected: {expected} | Got: {classification}"
    )
    print(f"Text: {text}\n")
    