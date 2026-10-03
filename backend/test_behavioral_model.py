from backend.behavioral_model import create_svm_model


def test_create_svm_model():
    model = create_svm_model()

    assert model is not None


def test_svm_model_prediction():
    model = create_svm_model()

    X_train = [
        [10, 2, 1, 0, 0, 0, 0, 0],
        [30, 5, 0, 0, 0, 1, 1, 1],
        [8, 2, 0, 0, 0, 0, 0, 0]
    ]

    y_train = [
        "Sensitive",
        "High-Risk",
        "Normal"
    ]

    model.fit(X_train, y_train)

    prediction = model.predict([[10, 2, 1, 0, 0, 0, 0, 0]])

    assert len(prediction) == 1
    assert prediction[0] in [
        "Normal",
        "Sensitive",
        "High-Risk"
    ]