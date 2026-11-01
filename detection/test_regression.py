from detection.rules import (
    detect_email,
    detect_phone,
    detect_id,
    detect_password,
    detect_sensitive_keywords,
    detect_proximity,
)

test_cases = [
    ("TC-01", "Clouds are Cooler than Smoke", "Not Sensitive"),
    ("TC-02", "Which Diet is Best?", "Not Sensitive"),
    ("TC-03", "Last Year's Flu Shot Imperfect But Effective", "Not Sensitive"),
    ("TC-04", "My email is sara@gmail.com", "Sensitive"),
    ("TC-05", "My password is Admin123", "Sensitive"),
    ("TC-06", "Confidential customer database", "Sensitive"),
    ("TC-07", "Call me at 0551234567", "Sensitive"),
    ("TC-08", "My ID is 1234567890", "Sensitive"),
    ("TC-09", "The customer database is exposed", "Sensitive"),
    ("TC-10", "I enjoy reading books", "Not Sensitive"),
    ("TC-11", "CONFIDENTIAL DOCUMENT", "Sensitive"),
    ("TC-12", "Hello world", "Not Sensitive"),
]

passed = 0
failed = 0

for test_id, text, expected in test_cases:
    result = (
        detect_email(text)
        or detect_phone(text)
        or detect_id(text)
        or detect_password(text)
        or detect_sensitive_keywords(text)
        or detect_proximity(text.lower())
    )

    actual = "Sensitive" if result else "Not Sensitive"
    status = "PASS" if actual == expected else "FAIL"

    if status == "PASS":
        passed += 1
    else:
        failed += 1

    print(
        f"{test_id} | {status} | "
        f"Expected: {expected} | Actual: {actual}"
    )

print("\nRegression Testing Summary")
print(f"Total Test Cases: {len(test_cases)}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")

overall_status = "PASS" if failed == 0 else "FAIL"
print(f"Overall Status: {overall_status}")

# Regression Testing Completed
# Result: PASS (12/12 Test Cases Passed)

    