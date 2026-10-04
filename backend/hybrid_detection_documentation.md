# Hybrid Detection Engine v1

## 1. Overview

The Hybrid Detection Engine combines the outputs of the Rule-Based Detection system and the Behavioral Classification Model to produce one standardized final risk result.

The engine supports Normal, Sensitive, and High-Risk classifications.

## 2. Detection Logic

The Rule-Based Detection output is standardized as follows:

* `Normal` → `Normal`
* `Detected` → `Sensitive`

The Behavioral Model already provides one of the following results:

* `Normal`
* `Sensitive`
* `High-Risk`

The Hybrid Detection Engine compares both results and selects the highest risk level.

Risk priority:

`Normal < Sensitive < High-Risk`

## 3. Standardized Output

The Hybrid Detection Engine returns:

```text
{
    "rule_based": "...",
    "behavioral": "...",
    "final_risk": "..."
}
```

Example:

```text
{
    "rule_based": "Sensitive",
    "behavioral": "High-Risk",
    "final_risk": "High-Risk"
}
```

## 4. Conflict Handling

When Rule-Based Detection and Behavioral Classification produce different results, the engine selects the higher risk level.

Example:

* Rule-Based: `Normal`
* Behavioral: `High-Risk`
* Final Risk: `High-Risk`

This prevents a higher-risk behavioral result from being ignored.

## 5. Testing

The following scenarios were tested:

1. Both Rule-Based and Behavioral results are Normal.
2. Rule-Based Detection only.
3. Behavioral Detection only.
4. Both detections indicate High-Risk.
5. Conflicting Rule-Based and Behavioral results.

All test cases passed successfully.

## 6. Test Result

```text
PASS: Both Normal
PASS: Rule-Based Detection Only
PASS: Behavioral Detection Only
PASS: Combined High-Risk
PASS: Conflicting Results

All hybrid detection tests passed!
```

## 7. Deliverable

**Hybrid Detection Engine v1**

Implemented features:

* Rule-Based output normalization.
* Behavioral output normalization.
* Hybrid result combination.
* Highest-risk selection.
* Conflict handling.
* Standardized final response.
* Unit testing for hybrid detection.
* Documentation of implementation and test results.
