POLICY_RULES = [
    {
        "rule_id": "R001",
        "category": "Email",
        "pattern_condition": "Email address detected",
        "severity": "Medium",
        "status": "Active"
    },
    {
        "rule_id": "R002",
        "category": "Phone",
        "pattern_condition": "Phone number starting with 05 detected",
        "severity": "Medium",
        "status": "Active"
    },
    {
        "rule_id": "R003",
        "category": "ID",
        "pattern_condition": "10-digit ID number detected",
        "severity": "High",
        "status": "Active"
    },
    {
        "rule_id": "R004",
        "category": "Password",
        "pattern_condition": "Password-related keyword detected",
        "severity": "High",
        "status": "Active"
    },
    {
        "rule_id": "R005",
        "category": "Sensitive Keyword",
        "pattern_condition": "Sensitive keyword detected",
        "severity": "High",
        "status": "Active"
    }
]