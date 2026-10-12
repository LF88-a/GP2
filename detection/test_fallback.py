from unittest.mock import patch
from detection.output import analyze_prompt, RULES


def test_rule_based_failure():
    # Simulate failure of all rule-based detectors
    patches = [
        patch.dict(rule, {"detector": lambda text: (_ for _ in ()).throw(
            RuntimeError("Simulated rule failure")
        )})
        for rule in RULES
    ]

    for p in patches:
        p.start()

    try:
        with patch(
            "detection.output.predict_behavioral",
            return_value="sensitive"
        ):
            result = analyze_prompt("Confidential information")

        print("Rule-based failure result:", result)

        assert any(
            item.get("source") == "behavioral"
            for item in result.get("detections", [])
        ), "Behavioral model did not continue after rule failure"

        print("Rule-based fallback test passed")

    finally:
        for p in patches:
            p.stop()


def test_behavioral_failure():
    with patch(
        "detection.output.predict_behavioral",
        side_effect=RuntimeError("Simulated SVM failure")
    ):
        result = analyze_prompt("My email is test@example.com")

    print("Behavioral failure result:", result)

    assert any(
        item.get("source") == "rule_based"
        for item in result.get("detections", [])
    ), "Rule-based detection did not continue after SVM failure"

    print("Behavioral fallback test passed")


if __name__ == "__main__":
    test_rule_based_failure()
    test_behavioral_failure()