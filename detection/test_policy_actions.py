import pytest
from detection.policy_mapping import (
    load_policy_actions,
    map_risk_to_action,
    get_policy_action
)


def test_policy_actions_are_defined():
    policies = load_policy_actions()
    assert "Not Sensitive" in policies
    assert "Sensitive" in policies


def test_not_sensitive_maps_to_allow():
    assert map_risk_to_action("Not Sensitive") == "Allow"


def test_sensitive_maps_to_block():
    assert map_risk_to_action("Sensitive") == "Block"


def test_classification_ignores_extra_spaces_and_case():
    assert map_risk_to_action(" sensitive ") == "Block"
    assert map_risk_to_action(" NOT SENSITIVE ") == "Allow"


def test_invalid_classification():
    with pytest.raises(ValueError):
        map_risk_to_action("Unknown")


def test_get_policy_action():
    result = get_policy_action("Sensitive")
    assert result == {
        "classification": "Sensitive",
        "action": "Block"
    }