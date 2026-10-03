from detection.policy_mapping import load_policy_actions


def test_policy_actions_are_defined():
    policies = load_policy_actions()

    assert "Low" in policies
    assert "Medium" in policies
    assert "High" in policies


def test_low_risk_action():
    policies = load_policy_actions()

    assert policies["Low"]["action"] == "Allow"


def test_medium_risk_action():
    policies = load_policy_actions()

    assert policies["Medium"]["action"] == "Warn"


def test_high_risk_action():
    policies = load_policy_actions()

    assert policies["High"]["action"] == "Block"