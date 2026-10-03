from datetime import datetime


def create_model_log(
    model_name,
    prediction,
    status="success",
    user_id="unknown"
):
    return {
        "timestamp": datetime.now().isoformat(),
        "user_id": user_id,
        "activity": "Behavioral Model Prediction",
        "model": model_name,
        "prediction": prediction,
        "status": status
    }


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