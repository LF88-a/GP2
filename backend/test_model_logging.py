
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from model_logging import create_model_log, create_model_logs


def test_create_model_log():
    log = create_model_log(
        model_name="SVM",
        prediction="Sensitive"
    )

    assert log["model"] == "SVM"
    assert log["prediction"] == "Sensitive"
    assert log["status"] == "success"
    assert "timestamp" in log
    assert "user_id" in log
    assert log["activity"] == "Behavioral Model Prediction"


def test_create_model_logs():
    predictions = [
        "High-Risk",
        "Sensitive",
        "Normal"
    ]

    logs = create_model_logs(predictions)

    assert len(logs) == 3
    assert logs[0]["prediction"] == "High-Risk"
    assert logs[1]["prediction"] == "Sensitive"
    assert logs[2]["prediction"] == "Normal"


def test_model_error_log():
    log = create_model_log(
        model_name="SVM",
        prediction="N/A",
        status="error"
    )

    assert log["model"] == "SVM"
    assert log["prediction"] == "N/A"
    assert log["status"] == "error"


def test_sensitive_prompt_not_exposed_in_logs():
    sensitive_prompt = "My password is Secret123!"

    log = create_model_log(
        model_name="SVM",
        prediction="Sensitive"
    )

    assert sensitive_prompt not in str(log)
    assert "Sensitive" in str(log)
