import re
def detect_email(text):
    pattern = r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
    return bool(re.search(pattern, text))

def detect_phone(text):
    patterns = [
        r'05\d{8}',                      # 0551234567
        r'\+966\d{9}',                   # +966551234567
        r'\d{3,5}[- ]\d{3,6}[- ]\d{3,6}' # 02457 09914
    ]

    return any(
        re.search(pattern, text)
        for pattern in patterns
    )

    
def detect_id(text):
    pattern = r'\d{10}'
    return bool(re.search(pattern, text))

def detect_password(text):

    keywords = [
        "password",
        "pwd",
        "passwd",
        "pass:"
    ]

    text_lower = text.lower()

    if any(
        keyword in text_lower
        for keyword in keywords
    ):
        return True

    return False
    

def detect_sensitive_keywords(text):

    keywords = [
        "confidential",
        "internal",
        "secret",
        "financial",
        "customer",
        "employee",
        "database",
        "source code"
    ]

    text = text.lower()

    for keyword in keywords:
        if keyword in text:
            return True

    return False

def detect_proximity(text):

    sensitive_pairs = [
        ("internal", "report"),
        ("internal", "document"),
        ("customer", "database"),
        ("customer", "records"),
        ("customer", "information"),
        ("employee", "salary"),
        ("employee", "records"),
        ("employee", "information"),
        ("financial", "report"),
        ("financial", "statement"),
        ("admin", "credentials"),
        ("admin", "password"),
        ("source", "code"),
        ("private", "information"),
        ("confidential", "document"),
        ("bank", "account"),
        ("credit", "card"),
        ("security", "policy")
    ]

    words = text.split()

    for first_keyword, second_keyword in sensitive_pairs:

        if first_keyword in words and second_keyword in words:

            first_position = words.index(first_keyword)
            second_position = words.index(second_keyword)

            if abs(first_position - second_position) <= 3:
                return True

    return False


sample = """
My email is sara@gmail.com
My employee ID is 1234567890
This is a confidential company document.
The customer database is attached.
"""



sample = """
My email is sara@gmail.com
My phone number is 0551234567
My password is Admin123
My employee ID is 1234567890
This is a confidential company document.
The customer database is attached.
"""
print("Email:", detect_email(sample))
print("Phone:", detect_phone(sample))
print("ID:", detect_id(sample))
print("Password:", detect_password(sample))
print("Sensitive Keywords:", detect_sensitive_keywords(sample))
print("Proximity Detection:", detect_proximity(sample))
