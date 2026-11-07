import pytest

from detection.policy_mapping import map_risk_to_action, get_policy_action


def test_not_sensitive_maps_to_allow():
    assert map_risk_to_action("Not Sensitive") == "Allow"


def test_sensitive_maps_to_block():
    assert map_risk_to_action("Sensitive") == "Block"


def test_low_medium_high_not_supported_yet():
    # Low/Medium/High are postponed until a documented criterion exists
    for level in ("Low", "Medium", "High"):
        with pytest.raises(ValueError):
            map_risk_to_action(level)


def test_invalid_risk_level():
    with pytest.raises(ValueError):
        map_risk_to_action("Unknown")


def test_get_policy_action():
    result = get_policy_action("Sensitive")
    assert result == {"classification": "Sensitive", "action": "Block"}