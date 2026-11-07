from datetime import datetime
import json
from pathlib import Path


LOG_FILE = Path(__file__).parent / "logs.json"


def create_detection_log(
    rule_id,
    category,
    status,
    user_id="unknown"
):
    return {
        "timestamp": datetime.now().isoformat(),
        "user_id": user_id,
        "activity": "Prompt Analysis",
        "rule_id": rule_id,
        "category": category,
        "status": status
    }


def create_logs_from_detection(result, user_id="unknown"):
    logs = []

    for detection in result.get("detections", []):
        log = create_detection_log(
            rule_id=detection["rule_id"],
            category=detection["category"],
            status=detection["status"],
            user_id=user_id
        )
        logs.append(log)

    return logs


def save_logs(logs):
    existing_logs = []

    if LOG_FILE.exists():
        with open(LOG_FILE, "r", encoding="utf-8") as file:
            existing_logs = json.load(file)

    existing_logs.extend(logs)

    with open(LOG_FILE, "w", encoding="utf-8") as file:
        json.dump(existing_logs, file, indent=4)