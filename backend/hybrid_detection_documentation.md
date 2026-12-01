# Hybrid Detection Engine v1 Documentation

## 1. Overview

The Hybrid Detection Engine combines the outputs of the Rule-Based Detection system and the SVM Classification Model to produce a standardized final classification and security decision.

The SVM model uses TF-IDF for text feature extraction and a linear Support Vector Machine (SVM) for binary classification.

The primary classification labels are:

- `Sensitive`: The prompt is classified as containing sensitive information.
- `Not Sensitive`: The prompt is classified as not containing sensitive information.

The engine also handles conflicting results and detection errors.

## 2. Detection Logic

### Rule-Based Detection

The Rule-Based Detector checks prompts for patterns and indicators such as email addresses, phone numbers, identification numbers, password-related terms, sensitive keywords, and proximity between sensitive terms.

Its output is normalized as follows:

- `Detected` → `Sensitive`
- `Not Detected` → `Not Sensitive`
- `Not_Detected` → `Not Sensitive`

Invalid or unsupported results are treated as errors.

### SVM Classification

The SVM classifier uses a fitted TF-IDF vectorizer to convert the prompt into numerical features before predicting its classification.

The expected output labels are:

- `Sensitive`
- `Not Sensitive`

Legacy labels may be normalized for backward compatibility if they are still supported by the implementation.

## 3. Hybrid Combination Logic

Both detectors analyze the same prompt independently. Their normalized results are combined using an OR-based rule:

- If either detector returns `Sensitive`, the final classification is `Sensitive` and the decision is `Block`.
- If both detectors return `Not Sensitive`, the final classification is `Not Sensitive` and the decision is `Allow`.

This conservative approach ensures that a sensitive result from either detector is not ignored.

## 4. Standardized Output

A successful analysis returns the normalized results, final classification, and security decision.

Example:

```text
{
    "status": "success",
    "rule_based": "Not Sensitive",
    "svm": "Sensitive",
    "final_classification": "Sensitive",
    "decision": "Block",
    "error": null
}
```

The implementation may also include detailed Rule-Based detection results.

## 5. Conflict and Error Handling

When the detectors disagree, the engine selects `Sensitive` as the final classification.

Examples:

- Rule-Based: `Not Sensitive`; SVM: `Sensitive` → `Block`
- Rule-Based: `Sensitive`; SVM: `Not Sensitive` → `Block`
- Rule-Based: `Not Sensitive`; SVM: `Not Sensitive` → `Allow`
- Rule-Based: `Sensitive`; SVM: `Sensitive` → `Block`

If a detector fails or the input is invalid, the engine returns an error and uses `Block` as the default decision. This fail-closed behavior helps prevent prompts from being allowed when detection has not completed successfully.

## 6. Testing

The hybrid test suite contains 15 tests covering:

- The four combinations of Rule-Based and SVM classifications.
- Rule-Based result validation failures.
- SVM result validation failures.
- Failure of both result inputs.
- Unexpected errors from either normalization function.
- Integration testing of `analyze_text` with both detectors.
- Blocking when SVM analysis fails.
- Rejection of invalid input.

## 7. Test Results

The test command was:

```text
python -m pytest backend/test_hybrid_detection.py -v
```

Reported result:

```text
15 passed in 35.29s
```

All 15 tests passed successfully in the reported test run.

## 8. Limitations

Passing unit and integration tests verifies the tested behavior, but does not establish real-world classification accuracy.

The SVM model's performance must be evaluated using appropriate test data and metrics such as accuracy, precision, recall, and F1-score. End-to-end integration with the browser extension and backend should also be verified separately.

## 9. Deliverable

**Hybrid Detection Engine v1**

Implemented features:

- Rule-Based output normalization.
- SVM output normalization.
- Hybrid result combination.
- Conservative conflict handling.
- Final classification and Allow/Block decision.
- Error handling with a default Block decision.
- Tests for classification combinations, integration behavior, and error scenarios.
- Documentation of implementation and test results.