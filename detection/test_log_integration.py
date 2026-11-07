from detection.log import (
    create_logs_from_detection,
    save_logs,
    LOG_FILE
)


def test_create_logs_from_detection():
    detection_result = {
        "detections": [
            {
                "rule_id": "R001",
                "category": "Email",
                "status": "Detected"
            }
        ]
    }

    logs = create_logs_from_detection(detection_result)

    assert len(logs) == 1
    assert logs[0]["rule_id"] == "R001"
    assert logs[0]["category"] == "Email"
    assert logs[0]["status"] == "Detected"
    assert logs[0]["activity"] == "Prompt Analysis"


def test_detection_logs_are_saved():
    detection_result = {
        "detections": [
            {
                "rule_id": "R001",
                "category": "Email",
                "status": "Detected"
            }
        ]
    }

    logs = create_logs_from_detection(detection_result)

    save_logs(logs)

    assert LOG_FILE.exists()