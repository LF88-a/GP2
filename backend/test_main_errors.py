from unittest.mock import patch

from backend.main import analyze, AnalyzeRequest


def test_missing_encrypted_key_blocks_request():
    request = AnalyzeRequest(
        type="prompt",
        iv="test-iv",
        encrypted_prompt="test-prompt",
    )

    response = analyze(request)

    assert response["status"] == "error"
    assert response["decision"] == "Block"


def test_decryption_failure_returns_block():
    request = AnalyzeRequest(
        type="prompt",
        encrypted_key="test-key",
        iv="test-iv",
        encrypted_prompt="test-prompt",
    )

    with patch(
        "backend.main.decrypt_prompt",
        side_effect=ValueError("Invalid encrypted data"),
    ):
        response = analyze(request)

    assert response["status"] == "error"
    assert response["decision"] == "Block"
    assert response["classification"] == "Unknown"