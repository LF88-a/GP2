import pytest
from detection.preprocessing import normalize_text, tokenize_text


def test_normalize_text():
    text = "  My PASSWORD   is   Test123  "
    result = normalize_text(text)

    assert result == "my password is test123"


def test_tokenize_text():
    text = "my password is test123"
    result = tokenize_text(text)

    assert result == ["my", "password", "is", "test123"]


def test_empty_input():
    text = ""

    assert normalize_text(text) == ""
    assert tokenize_text(text) == []


def test_invalid_input():
    with pytest.raises(ValueError):
        normalize_text(123)

    with pytest.raises(ValueError):
        tokenize_text(None)