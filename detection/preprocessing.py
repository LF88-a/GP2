import re
# Preprocessing module:
# Normalizes input text by converting it to lowercase,
# removing extra spaces, and trimming leading/trailing spaces.
# Tokenization splits the normalized text into individual words.
# Invalid non-string inputs are rejected with ValueError.

def normalize_text(text):
    if not isinstance(text, str):
        raise ValueError("Input must be a string")

    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    text = text.strip()
    return text


def tokenize_text(text):
    if not isinstance(text, str):
        raise ValueError("Input must be a string")

    return text.split()