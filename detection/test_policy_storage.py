from detection.policy import get_policy, apply_policy


def test_get_policy():
    policy = get_policy("R001")

    assert policy is not None
    assert policy["rule_id"] == "R001"
    assert policy["category"] == "Email"
    assert policy["status"] == "Active"


def test_get_id_policy():
    policy = get_policy("R003")

    assert policy is not None
    assert policy["rule_id"] == "R003"
    assert policy["category"] == "ID"
    assert policy["status"] == "Active"


def test_get_proximity_policy():
    policy = get_policy("R006")

    assert policy is not None
    assert policy["rule_id"] == "R006"
    assert policy["category"] == "Proximity"
    assert policy["status"] == "Active"


def test_unknown_policy():
    policy = get_policy("R999")

    assert policy is None


def test_email_rule_with_policy():
    result = apply_policy("R001", "My email is test@gmail.com")

    assert result is not None
    assert result["rule_id"] == "R001"
    assert result["category"] == "Email"
    assert result["status"] == "Active"


def test_email_rule_without_detection():
    result = apply_policy("R001", "Hello, how are you?")

    assert result is None


def test_all_rules_with_policies():
    test_cases = [
        ("R001", "My email is test@gmail.com"),
        ("R002", "My phone number is 0501234567"),
        ("R003", "My ID is 1234567890"),
        ("R004", "My password is secret123"),
        ("R005", "This is a confidential document"),
        ("R006", "The customer database is available")
    ]

    for rule_id, text in test_cases:
        result = apply_policy(rule_id, text)

        assert result is not None
        assert result["rule_id"] == rule_id
        assert result["status"] == "Active"