# TF-IDF and SVM Classification Documentation

## 1. Overview

The text classification pipeline converts user prompts into numerical representations using Term Frequency–Inverse Document Frequency (TF-IDF).

The TF-IDF representations are then processed by a Support Vector Machine (SVM) classifier to identify whether a prompt contains sensitive information.

The pipeline is part of the Shadow Prompt Detector project.

## 2. Text Preprocessing and Feature Extraction

The pipeline uses `TfidfVectorizer` from Scikit-learn to transform text into numerical feature vectors.

TF-IDF represents text based on the importance of words within a document and across the dataset.

The vectorizer learns the vocabulary and calculates TF-IDF weights from the training text. The same fitted vectorizer is then used to transform new prompts before classification.

This approach replaces the previous manually defined eight-feature pipeline.

## 3. Classification Model

The classification algorithm is Support Vector Machine (SVM).

Configuration:

- Algorithm: Support Vector Machine (SVM)
- Kernel: Linear
- Feature extraction: TF-IDF
- Library: Scikit-learn

The model classifies prompts into two categories:

- `Sensitive`
- `Not Sensitive`

## 4. Model Training

The model is trained using `dataset_final.csv`.

The dataset contains two required columns:

- `text`: The prompt or text sample.
- `label`: The expected classification (`Sensitive` or `Not Sensitive`).

The dataset is checked for missing values and valid labels before training.

The data is divided into training and testing sets using an 80/20 split, with `random_state=42` and stratification by label.

The TF-IDF vectorizer is fitted on the training text only. The trained SVM model and fitted vectorizer are saved for later use.

## 5. Prediction