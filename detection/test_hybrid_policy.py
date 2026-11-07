from detection.policy_mapping import decide_from_hybrid


def test_sensitive_is_blocked():
    result = decide_from_hybrid({
        "status": "success",
        "final_classification": "Sensitive",
        "error": None
    })

    assert result["action"] == "Block"


def test_not_sensitive_is_allowed():
    result = decide_from_hybrid({
        "status": "success",
        "final_classification": "Not Sensitive",
        "error": None
    })

    assert result["action"] == "Allow"


def test_hybrid_error_is_blocked():
    result = decide_from_hybrid({
        "status": "error",
        "final_classification": None,
        "error": [
            {
                "detector": "svm",
                "type": "ValueError",
                "message": "Invalid SVM result"
            }
        ]
    })

    assert result["action"] == "Block"


def test_invalid_result_is_blocked():
    result = decide_from_hybrid(None)

    assert result["action"] == "Block"


def test_invalid_classification_is_blocked():
    result = decide_from_hybrid({
        "status": "success",
        "final_classification": "Unknown",
        "error": None
    })

    assert result["action"] == "Block"


def test_missing_status_is_blocked():
    result = decide_from_hybrid({
        "final_classification": "Not Sensitive"
    })

    assert result["action"] == "Block"