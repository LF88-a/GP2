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

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import SVC

# Convert text to numerical features

vectorizer = TfidfVectorizer()

X_train_vectorized = vectorizer.fit_transform(X_train)
X_test_vectorized = vectorizer.transform(X_test)

# Train SVM Model

model = SVC()

model.fit(X_train_vectorized, y_train)

print("Model Training Completed Successfully")

# Predictions

predictions = model.predict(X_test_vectorized)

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

