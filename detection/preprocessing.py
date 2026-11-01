def normalize_text(text):
    """
    Convert text to lowercase and remove extra spaces.
    """
    return text.lower().strip()


def tokenize_text(text):
    """
    Split text into words.
    """
    return text.split()


# Test
sample = "My Email Address Is SARA@gmail.com"

normalized = normalize_text(sample)
tokens = tokenize_text(normalized)

print("Normalized:", normalized)
print("Tokens:", tokens)
