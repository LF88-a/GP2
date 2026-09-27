from rules import (
    detect_email,
    detect_phone,
    detect_id,
    detect_password,
    detect_sensitive_keywords
)

test_prompt = """
My email is sara@gmail.com
My employee ID is 1234567890
This is a confidential company document
My phone number is 0551234567
My password is Admin123
0551234567
The customer database is attached
"""

print("Email:", detect_email(test_prompt))
print("Phone:", detect_phone(test_prompt))
print("ID:", detect_id(test_prompt))
print("Password:", detect_password(test_prompt))
print("Sensitive Keywords:", detect_sensitive_keywords(test_prompt))


