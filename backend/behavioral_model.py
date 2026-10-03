from sklearn.svm import SVC

from backend.behavioral_features import (
    extract_behavioral_features,
    handle_missing_features
)


def prepare_behavioral_data(dataset):
    features = []
    labels = []

    for label, texts in dataset.items():
        for text in texts:
            feature_vector = extract_behavioral_features(text)
            feature_vector = handle_missing_features(feature_vector)

            features.append(feature_vector)
            labels.append(label)

    return features, labels


def create_svm_model():
    return SVC(kernel="linear")