from detection.policy import load_policies, get_policy, apply_policy


def test_load_policies():
    policies = load_policies()

    assert isinstance(policies, list)
    assert len(policies) > 0


def test_get_policy():
    policy = get_policy("R001")

    assert policy is not None
    assert policy["rule_id"] == "R001"


def test_apply_active_policy():
    result = apply_policy("R001", "Contact me at test@example.com")

    assert result is not None
    assert result["rule_id"] == "R001"


def test_apply_policy_normal_text():
    result = apply_policy("R001", "Hello, how are you?")

    assert result is None