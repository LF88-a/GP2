
from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.svm import SVC
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    precision_score,
    recall_score,
    f1_score,
)


BASE_DIR = Path(__file__).resolve().parent
DATASET_PATH = BASE_DIR.parent / "datasets" / "dataset_final.csv"
MODEL_PATH = BASE_DIR / "svm_model.joblib"
VECTORIZER_PATH = BASE_DIR / "tfidf_vectorizer.joblib"


def create_tfidf_vectorizer():
    return TfidfVectorizer()


def create_svm_model():
    return SVC(kernel="linear")


def train_svm_model(texts, labels):
    vectorizer = create_tfidf_vectorizer()
    X_features = vectorizer.fit_transform(texts)

    model = create_svm_model()
    model.fit(X_features, labels)

    return vectorizer, model


def predict_text(text, vectorizer, model):
    if not isinstance(text, str):
        raise ValueError("Input must be a string")

    X_features = vectorizer.transform([text])
    prediction = model.predict(X_features)[0]

    if prediction not in ["Sensitive", "Not Sensitive"]:
        raise ValueError(f"Unexpected model label: {prediction}")

    return prediction


def train_evaluate_and_save():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    data = pd.read_csv(DATASET_PATH)

    required_columns = {"text", "label"}
    if not required_columns.issubset(data.columns):
        raise ValueError(
            "Dataset must contain 'text' and 'label' columns"
        )

    data = data.dropna(subset=["text", "label"])
    data["text"] = data["text"].astype(str)
    data["label"] = data["label"].astype(str).str.strip()

    allowed_labels = {"Sensitive", "Not Sensitive"}
    actual_labels = set(data["label"].unique())

    if actual_labels != allowed_labels:
        raise ValueError(
            f"Unexpected labels: {actual_labels}"
        )

    X_train, X_test, y_train, y_test = train_test_split(
        data["text"],
        data["label"],
        test_size=0.2,
        random_state=42,
        stratify=data["label"],
    )

    # Fit TF-IDF on training data only to avoid data leakage.
    vectorizer = create_tfidf_vectorizer()
    X_train_features = vectorizer.fit_transform(X_train)
    X_test_features = vectorizer.transform(X_test)

    model = create_svm_model()
    model.fit(X_train_features, y_train)

    predictions = model.predict(X_test_features)

    print("Evaluation Results")
    print("------------------")
    print(f"Accuracy:  {accuracy_score(y_test, predictions):.4f}")
    print(
        f"Precision: {precision_score(y_test, predictions, pos_label='Sensitive', zero_division=0):.4f}"
    )
    print(
        f"Recall:    {recall_score(y_test, predictions, pos_label='Sensitive', zero_division=0):.4f}"
    )
    print(
        f"F1-score:  {f1_score(y_test, predictions, pos_label='Sensitive', zero_division=0):.4f}"
    )
    print("\nClassification Report:")
    print(classification_report(y_test, predictions, zero_division=0))

    joblib.dump(model, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)

    print(f"Model saved to: {MODEL_PATH}")
    print(f"TF-IDF saved to: {VECTORIZER_PATH}")

    return vectorizer, model


def load_saved_model():
    if not MODEL_PATH.exists() or not VECTORIZER_PATH.exists():
        raise FileNotFoundError(
            "Saved model files not found. Train the model first."
        )

    model = joblib.load(MODEL_PATH)
    vectorizer = joblib.load(VECTORIZER_PATH)

    return vectorizer, model


if __name__ == "__main__":
    train_evaluate_and_save()
