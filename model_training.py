import json
from sklearn.model_selection import train_test_split

# Read dataset

with open("datasets/prompt_dataset.json", "r") as file:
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

# Train/Test Split

X_train, X_test, y_train, y_test = train_test_split(
    texts,
    labels,
    test_size=0.2,
    random_state=42
)

print("Training Samples:", len(X_train))
print("Testing Samples:", len(X_test))


from sklearn.svm import SVC
from behavioral_features import (
    extract_behavioral_features,
    handle_missing_features
)

# Convert prompts to behavioral features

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

# Train SVM Model

model = SVC(kernel="linear")

model.fit(X_train_features, y_train)

print("Model Training Completed Successfully")

# Predictions

predictions = model.predict(X_test_features)

print("Predictions:", predictions)


from sklearn.metrics import accuracy_score
from sklearn.metrics import precision_score
from sklearn.metrics import recall_score
from sklearn.metrics import f1_score

accuracy = accuracy_score(y_test, predictions)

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

print("Accuracy:", accuracy)
print("Precision:", precision)
print("Recall:", recall)
print("F1-Score:", f1)

