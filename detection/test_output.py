from output import analyze_prompt


prompt = """
My email is test@example.com
My phone is 0551234567
My ID is 1234567890
This document is confidential.
My password is password123
"""

result = analyze_prompt(prompt)

print("=== Final Output Verification ===")
print(result)

print("\n=== Format Verification ===")

for detection in result["detections"]:
    required_fields = [
        "rule_id",
        "category",
        "pattern_condition",
        "severity",
        "status"
    ]

    if all(field in detection for field in required_fields):
        print(detection["rule_id"], "→ Format OK")
    else:
        print(detection["rule_id"], "→ Format ERROR")