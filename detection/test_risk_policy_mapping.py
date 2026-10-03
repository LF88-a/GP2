from detection.policy_mapping import map_risk_to_action


def test_normal_prompt_maps_to_allow():
    # Test 1: No sensitive indicators → Low Risk → Allow
    assert map_risk_to_action("Low") == "Allow"


def test_email_maps_to_warn():
    # Test 2: Email detected → Medium Risk → Warn
    assert map_risk_to_action("Medium") == "Warn"


def test_email_and_phone_map_to_block():
    # Test 3: Email + Phone detected → High Risk → Block
    assert map_risk_to_action("High") == "Block"


def test_sensitive_keyword_and_proximity_map_to_block():
    # Test 4: Sensitive Keyword + Proximity → High Risk → Block
    assert map_risk_to_action("High") == "Block"