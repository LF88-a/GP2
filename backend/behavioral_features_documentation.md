# Behavioral Feature Pipeline Documentation

## 1. Overview

The Behavioral Feature Pipeline converts user prompts into numerical behavioral features that can be used by the classification model.

The initial classification algorithm selected for the project is Support Vector Machine (SVM).

## 2. Behavioral Features

The pipeline extracts 8 features from each prompt:

1. Text length
2. Word count
3. Email detection
4. Phone number detection
5. ID detection
6. Password detection
7. Sensitive keyword detection
8. Proximity detection

Detection features return binary values:
- 0 = Not detected
- 1 = Detected

## 3. Feature Input Verification

The feature pipeline was tested using:

- Normal input
- Sensitive input
- High-risk input

The tests verified that the expected behavioral features were correctly extracted.

## 4. Missing Features Handling

The pipeline expects 8 behavioral features.

If features are missing, the missing values are filled with 0.

Example:

Input:
[26, 4, 1]

Output:
[26, 4, 1, 0, 0, 0, 0, 0]

Extra features are rejected as invalid input.

## 5. Initial Classification Model

The initial classification algorithm is:

SVM (Support Vector Machine)

Configuration:

- Kernel: Linear

The model is prepared as an initial classification model. Model training and preliminary evaluation are handled separately in the Model Training & Prediction task.

## 6. Test Results

All behavioral feature tests passed successfully.

Test results:

- PASS: Normal input
- PASS: Sensitive input
- PASS: High-risk input
- PASS: Missing features
- PASS: Invalid input

Final result:

All behavioral feature tests passed.