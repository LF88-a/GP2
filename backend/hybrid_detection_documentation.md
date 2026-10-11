# Hybrid Detection Engine v1

## 1. Overview

The Hybrid Detection Engine combines the outputs of the Rule-Based Detection system and the SVM Classification Model to produce one standardized final classification.

The primary classification labels are:

- **Sensitive:** The prompt is classified as containing sensitive information.
- **Not Sensitive:** The prompt is classified as not containing sensitive information.

The engine also handles conflicting results between the two detection layers.

## 2. Detection Logic

### Rule-Based Output Normalization

The Rule-Based output is standardized as follows:

- `Detected` → `Sensitive`
- `Not Detected` → `Not Sensitive`
- `Not_Detected` → `Not Sensitive`

Invalid or unsupported results raise an error rather than being silently classified as safe.

### SVM Output Normalization

The SVM classification output is standardized as follows:

- `Sensitive` → `Sensitive`
- `Not Sensitive` → `Not Sensitive`

For backward compatibility during the transition:

- `High-Risk` → `Sensitive`
- `Normal` → `Not Sensitive`

The intended primary output of the SVM is `Sensitive` or `Not Sensitive`.

## 3. Hybrid Combination Logic

The engine combines the normalized outputs using a conservative decision rule:

- If either detector returns `Sensitive`, the final classification is `Sensitive`.
- If both detectors return `Not Sensitive`, the final classification is `Not Sensitive`.

This rule ensures that a sensitive result from either detection layer is not ignored.

## 4. Standardized Output

The Hybrid Detection Engine returns the following structure:

```text
{
    "rule_based": "...",
    "svm": "...",
    "final_classification": "..."
}
```

Example:

```text
{
    "rule_based": "Not Sensitive",
    "svm": "Sensitive",
    "final_classification": "Sensitive"
}
```

## 5. Conflict Handling

When the Rule-Based Detection system and the SVM produce different results, the engine selects `Sensitive` as the final classification.

Example:

- Rule-Based: `Not Sensitive`
- SVM: `Sensitive`
- Final Classification: `Sensitive`

The same rule applies when the Rule-Based system returns `Sensitive` and the SVM returns `Not Sensitive`.

This is a conservative design choice intended to reduce the chance of overlooking sensitive information. It may increase false positives and should be evaluated using an appropriate dataset.

## 6. Testing

The following scenarios were tested:

1. Both detectors return `Not Sensitive`.
2. Rule-Based Detection returns `Sensitive` while the SVM returns `Not Sensitive`.
3. The SVM returns `Sensitive` while Rule-Based Detection returns `Not Sensitive`.
4. Both detectors return `Sensitive`.
5. The detectors return conflicting results.

All five test cases passed successfully.

## 7. Test Results

```text
PASS: Both Not Sensitive
PASS: Rule-Based Sensitive Only
PASS: SVM Sensitive Only
PASS: Both Sensitive
PASS: Conflicting Results
```

## 8. Limitations

These tests verify the hybrid combination logic using predefined inputs. They do not establish the real-world accuracy of the SVM or the overall detection system.

The SVM training labels, prediction outputs, and integration with the Rule-Based Detection system must remain consistent with the primary `Sensitive` and `Not Sensitive` labels.

## 9. Deliverable

**Hybrid Detection Engine v1**

Implemented features:

- Rule-Based output normalization.
- SVM output normalization.
- Hybrid result combination.
- Conservative conflict handling.
- Standardized final classification.
- Unit tests for the five core scenarios.
- Documentation of implementation and test results.