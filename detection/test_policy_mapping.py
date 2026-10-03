from detection.policy_mapping import map_risk_to_action, get_policy_action


def test_low_risk_maps_to_allow():
    assert map_risk_to_action("Low") == "Allow"


def test_medium_risk_maps_to_warn():
    assert map_risk_to_action("Medium") == "Warn"


def test_high_risk_maps_to_block():
    assert map_risk_to_action("High") == "Block"


def test_invalid_risk_level():
    try:
        map_risk_to_action("Unknown")
        assert False
    except ValueError:
        assert True


def test_get_policy_action():
    result = get_policy_action("High")

    assert result["risk_level"] == "High"
    assert result["action"] == "Block"