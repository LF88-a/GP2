import unittest

from detection.policy_mapping import decide


DETECTED = {
    "status": "Detected",
    "detections": [
        {"rule_id": "R001", "category": "Email"}
    ]
}

NORMAL = {
    "status": "Normal",
    "detections": []
}


class TestDecisionPolicy(unittest.TestCase):

    def test_both_sensitive_blocks(self):
        result = decide(DETECTED, "Sensitive")

        self.assertEqual(result["classification"], "Sensitive")
        self.assertEqual(result["action"], "Block")
        self.assertEqual(result["source"], "both")

    def test_rule_only_detects_sensitive(self):
        result = decide(DETECTED, "Not Sensitive")

        self.assertEqual(result["classification"], "Sensitive")
        self.assertEqual(result["action"], "Block")
        self.assertEqual(result["source"], "rule_based")

    def test_svm_only_detects_sensitive(self):
        result = decide(NORMAL, "Sensitive")

        self.assertEqual(result["classification"], "Sensitive")
        self.assertEqual(result["action"], "Block")
        self.assertEqual(result["source"], "svm")

    def test_both_not_sensitive_allows(self):
        result = decide(NORMAL, "Not Sensitive")

        self.assertEqual(result["classification"], "Not Sensitive")
        self.assertEqual(result["action"], "Allow")
        self.assertEqual(result["source"], "both_agree")

    def test_svm_failure_blocks(self):
        result = decide(DETECTED, None)

        self.assertEqual(result["action"], "Block")
        self.assertIn("SVM", result["reason"])

    def test_svm_failure_blocks_even_if_rule_is_normal(self):
        result = decide(NORMAL, None)

        self.assertEqual(result["classification"], "Unknown")
        self.assertEqual(result["action"], "Block")

    def test_rule_failure_blocks(self):
        result = decide(None, "Sensitive")

        self.assertEqual(result["action"], "Block")
        self.assertIn("Rule-Based", result["reason"])

    def test_rule_failure_blocks_even_if_svm_is_normal(self):
        result = decide(None, "Not Sensitive")

        self.assertEqual(result["classification"], "Unknown")
        self.assertEqual(result["action"], "Block")

    def test_both_failures_block(self):
        result = decide(None, None)

        self.assertEqual(result["classification"], "Unknown")
        self.assertEqual(result["action"], "Block")

    def test_invalid_svm_label_blocks(self):
        result = decide(NORMAL, "banana")

        self.assertEqual(result["action"], "Block")
        self.assertIn("SVM", result["reason"])

    def test_invalid_rule_status_blocks(self):
        invalid_result = {
            "status": "ERROR",
            "detections": []
        }

        result = decide(invalid_result, "Not Sensitive")

        self.assertEqual(result["action"], "Block")
        self.assertIn("Rule-Based", result["reason"])

    def test_svm_label_case_and_spaces(self):
        result = decide(NORMAL, "  SENSITIVE ")

        self.assertEqual(result["action"], "Block")

    def test_legacy_high_risk_label_blocks(self):
        result = decide(NORMAL, "High Risk")

        self.assertEqual(result["action"], "Block")


if __name__ == "__main__":
    unittest.main()