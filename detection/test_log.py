from detection.log import create_detection_log, save_logs, LOG_FILE


def test_create_detection_log():
    result = create_detection_log(
        rule_id="R001",
        category="Email",
        status="Detected"
    )

    assert result["rule_id"] == "R001"
    assert result["category"] == "Email"
    assert result["status"] == "Detected"
    assert result["activity"] == "Prompt Analysis"
    assert "timestamp" in result
    assert "user_id" in result


def test_save_logs():
    logs = [
        create_detection_log(
            rule_id="R001",
            category="Email",
            status="Detected"
        )
    ]

    save_logs(logs)

    assert LOG_FILE.exists()