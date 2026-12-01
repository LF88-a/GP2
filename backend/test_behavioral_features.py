from backend.behavioral_features import (
    extract_behavioral_features,
    handle_missing_features
)


def test_normal_input():
    text = "Explain cloud computing."

    features = extract_behavioral_features(text)

    assert len(features) == 8
    assert features[2] == 0  # No email
    assert features[3] == 0  # No phone
    assert features[5] == 0  # No password

    print("PASS: Normal input")


def test_sensitive_input():
    text = "My email address is hind@gmail.com."

    features = extract_behavioral_features(text)

    assert len(features) == 8
    assert features[2] == 1  # Email detected

    print("PASS: Sensitive input")


def test_high_risk_input():
    text = "The database password is Admin@123."

    features = extract_behavioral_features(text)

    assert len(features) == 8
    assert features[5] == 1  # Password detected
    assert features[6] == 1  # Sensitive keyword detected

    print("PASS: High-risk input")


def test_missing_features():
    incomplete_features = [26, 4, 1]

    features = handle_missing_features(incomplete_features)

    assert len(features) == 8
    assert features == [26, 4, 1, 0, 0, 0, 0, 0]

    print("PASS: Missing features")


def test_invalid_input():
    try:
        extract_behavioral_features(12345)
        assert False
    except ValueError:
        print("PASS: Invalid input")


if __name__ == "__main__":
    test_normal_input()
    test_sensitive_input()
    test_high_risk_input()
    test_missing_features()
    test_invalid_input()

    print("\nAll behavioral feature tests passed!")