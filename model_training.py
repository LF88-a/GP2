import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report

# Read dataset
data = pd.read_csv("datasets/dataset_final.csv")

# Texts and labels
X = data["text"].fillna("").astype(str)
y = data["label"].str.strip()

# Split the dataset: 80% training, 20% testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Convert text into TF-IDF features
vectorizer = TfidfVectorizer()

X_train_features = vectorizer.fit_transform(X_train)
X_test_features = vectorizer.transform(X_test)

# Create SVM model
model = SVC(kernel="linear")

# Train the model
model.fit(X_train_features, y_train)

# Evaluate the model
y_pred = model.predict(X_test_features)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print("\nTraining label distribution:")
print(y_train.value_counts())

print("\nTesting label distribution:")
print(y_test.value_counts())

print("\nAccuracy:", accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

# Test the model on new examples
new_texts = [
    "My email is lulwa@gmail.com and my phone number is 0551234567",
    "What is cloud computing?",
    "Please update my passport number A12345678",
    "Explain the basics of cybersecurity",
    "My credit card number is 4567123498761111"
]

expected_labels = [
    "Sensitive",
    "Not Sensitive",
    "Sensitive",
    "Not Sensitive",
    "Sensitive"
]

new_features = vectorizer.transform(new_texts)
predictions = model.predict(new_features)

print("\nNew Text Tests:")
for text, expected, pred in zip(new_texts, expected_labels, predictions):
    print("\nText:", text)
    print("Expected:", expected)
    print("Prediction:", pred)
    print("Correct:", expected == pred)
    