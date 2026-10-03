import json
from pathlib import Path


POLICY_ACTIONS_FILE = Path(__file__).parent / "policy_actions.json"


def load_policy_actions():
    """
    Load risk-to-action mappings from the policy configuration file.
    """

    with open(POLICY_ACTIONS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def map_risk_to_action(risk_level):
    """
    Map the detected risk level to the appropriate policy action.
    """

    if not isinstance(risk_level, str):
        raise ValueError("Risk level must be a string")

    risk_level = risk_level.strip().capitalize()

    policy_actions = load_policy_actions()

    if risk_level not in policy_actions:
        raise ValueError("Invalid risk level")

    return policy_actions[risk_level]["action"]


def get_policy_action(risk_level):
    """
    Return the risk level and corresponding policy action.
    """

    return {
        "risk_level": risk_level,
        "action": map_risk_to_action(risk_level)
    }