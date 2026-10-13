from datetime import datetime


def create_model_log(
    model_name,
    prediction,
    status="success",
    user_id="unknown",
    error=None,
    error_type=None
):
    log = {
        "timestamp": datetime.now().isoformat(),
        "user_id": user_id,
        "activity": "Behavioral Model Prediction",
        "model": model_name,
        "prediction": prediction,
        "status": status
    }

    if error is not None:
        log["error"] = error

    if error_type is not None:
        log["error_type"] = error_type

    return log


def create_model_logs(predictions, model_name="SVM", user_id="unknown"):
    logs = []

    for prediction in predictions:
        log = create_model_log(
            model_name=model_name,
            prediction=prediction,
            user_id=user_id
        )

        logs.append(log)

    return logs


def create_model_error_log(
    model_name, error, user_id="unknown", error_type="unknown"
):
    return create_model_log(
        model_name=model_name,
        prediction="N/A",
        status="error",
        user_id=user_id,
        error=error,
        error_type=error_type
    )


def log_model_result(result, model_name="SVM", user_id="unknown"):
    """Turn a safe_predict() result into a log entry (success or error)."""
    if result.get("status") == "success":
        return create_model_log(
            model_name=model_name,
            prediction=result["label"],
            user_id=user_id
        )

    return create_model_error_log(
        model_name=model_name,
        error=result.get("error", "unknown error"),
        user_id=user_id,
        error_type=result.get("error_type", "unknown")
    )