import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report

# قراءة الداتا
data = pd.read_csv("dataset_final.csv")

# النصوص
X = data["text"]

# الليبل
y = data["label"]

# تحويل النصوص إلى Features
vectorizer = TfidfVectorizer()

X_features = vectorizer.fit_transform(X)

# تقسيم البيانات
X_train, X_test, y_train, y_test = train_test_split(
    X_features,
    y,
    test_size=0.2,
    random_state=42
)

# إنشاء نموذج SVM
model = SVC(kernel="linear")

# التدريب
model.fit(X_train, y_train)

# التنبؤ
y_pred = model.predict(X_test)

# التقييم
print("Accuracy:", accuracy_score(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))


