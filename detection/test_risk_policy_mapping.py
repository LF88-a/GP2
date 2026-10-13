from detection.policy_mapping import map_risk_to_action


def test_not_sensitive_prompt_maps_to_allow():
    assert map_risk_to_action("Not Sensitive") == "Allow"


def test_sensitive_prompt_maps_to_block():
    assert map_risk_to_action("Sensitive") == "Block"


def test_classification_with_extra_spaces():
    assert map_risk_to_action("  Not Sensitive  ") == "Allow"
    assert map_risk_to_action("  Sensitive  ") == "Block"


def test_invalid_classification_is_rejected():
    try:
        map_risk_to_action("Unknown")
        assert False, "Expected ValueError"
    except ValueError:
        pass