import json

from sklearn.model_selection import train_test_split
from sklearn.svm import SVC

from backend.behavioral_features import (
    extract_behavioral_features,
    handle_missing_features
)

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score
)


# =====================================================
# Read Dataset
# =====================================================

with open("datasets/prompt_dataset.json", "r", encoding="utf-8") as file:
    data = json.load(file)


texts = []
labels = []


# Normal prompts
for prompt in data["normal"]:
    texts.append(prompt)
    labels.append("Normal")


# Sensitive prompts
for prompt in data["sensitive"]:
    texts.append(prompt)
    labels.append("Sensitive")


# High-Risk prompts
for prompt in data["high_risk"]:
    texts.append(prompt)
    labels.append("High-Risk")


# =====================================================
# Train / Test Split
# =====================================================

X_train, X_test, y_train, y_test = train_test_split(
    texts,
    labels,
    test_size=0.2,
    random_state=42
)


print("Training Samples:", len(X_train))
print("Testing Samples:", len(X_test))


# =====================================================
# Convert Prompts to Behavioral Features
# =====================================================

X_train_features = []

for text in X_train:

    features = extract_behavioral_features(text)

    features = handle_missing_features(features)

    X_train_features.append(features)


X_test_features = []

for text in X_test:

    features = extract_behavioral_features(text)

    features = handle_missing_features(features)

    X_test_features.append(features)


print("Behavioral Feature Extraction Completed Successfully")


# =====================================================
# Train SVM Model
# =====================================================

model = SVC(kernel="linear")

model.fit(
    X_train_features,
    y_train
)


print("Model Training Completed Successfully")


# =====================================================
# Predictions
# =====================================================

predictions = model.predict(X_test_features)


print("Predictions:", predictions)


# =====================================================
# Evaluation Metrics
# =====================================================

accuracy = accuracy_score(
    y_test,
    predictions
)


precision = precision_score(
    y_test,
    predictions,
    average="weighted"
)


recall = recall_score(
    y_test,
    predictions,
    average="weighted"
)


f1 = f1_score(
    y_test,
    predictions,
    average="weighted"
)


# =====================================================
# Results
# =====================================================

print("Accuracy:", accuracy)
print("Precision:", precision)
print("Recall:", recall)
print("F1-Score:", f1)