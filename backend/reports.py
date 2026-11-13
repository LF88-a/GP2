
from datetime import datetime, timezone

from backend.activity_store import get_activity_logs


def generate_activity_report(limit: int = 100) -> dict:
    """Generate a report from real activity logs stored in SQLite."""
    try:
        logs = get_activity_logs(limit=limit)
    except Exception as exc:
        raise RuntimeError("Failed to retrieve activity logs") from exc

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_records": len(logs),
        "status": "success",
        "message": "No activity logs found" if not logs else "Report generated successfully",
        "activity_logs": logs,
    }
