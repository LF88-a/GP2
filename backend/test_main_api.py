from unittest.mock import patch

from backend.main import AnalyzeRequest, analyze


def test_prompt_sensitive_returns_block():
    request = AnalyzeRequest(
        type="prompt",
        encrypted_key="test-key",
        iv="test-iv",
        encrypted_prompt="test-prompt",
    )

    detection_result = {
        "status": "success",
        "final_classification": "Sensitive",
        "decision": "Block",
    }

    with patch(
        "backend.main.decrypt_prompt",
        return_value="My password is 123456",
    ), patch(
        "backend.main.analyze_text",
        return_value=detection_result,
    ):
        response = analyze(request)

    assert response["status"] == "success"
    assert response["classification"] == "Sensitive"
    assert response["decision"] == "Block"


def test_file_sensitive_returns_block():
    request = AnalyzeRequest(
        type="file",
        encrypted_key="test-key",
        iv="test-iv",
        encrypted_file="test-file",
        filename="test.txt",
        mime_type="text/plain",
    )

    detection_result = {
        "status": "success",
        "final_classification": "Sensitive",
        "decision": "Block",
    }

    with patch(
        "backend.main.decrypt_file",
        return_value=b"Sensitive file content",
    ), patch(
        "backend.main.extract_text",
        return_value="Confidential information",
    ), patch(
        "backend.main.analyze_text",
        return_value=detection_result,
    ):
        response = analyze(request)

    assert response["status"] == "success"
    assert response["classification"] == "Sensitive"
    assert response["decision"] == "Block"
    assert response["type"] == "file"


def test_prompt_with_file_sensitive_returns_block():
    request = AnalyzeRequest(
        type="prompt_with_file",
        encrypted_key="prompt-key",
        iv="prompt-iv",
        encrypted_prompt="encrypted-prompt",
        file={
            "filename": "test.txt",
            "mime_type": "text/plain",
            "encrypted_key": "file-key",
            "iv": "file-iv",
            "encrypted_file": "encrypted-file",
        },
    )

    detection_result = {
        "status": "success",
        "final_classification": "Sensitive",
        "decision": "Block",
    }

    with patch(
        "backend.main.decrypt_prompt",
        return_value="Please summarize this document",
    ), patch(
        "backend.main.decrypt_file",
        return_value=b"Confidential information",
    ), patch(
        "backend.main.extract_text",
        return_value="Confidential information",
    ), patch(
        "backend.main.analyze_text",
        return_value=detection_result,
    ) as mock_analyze:
        response = analyze(request)

    assert response["status"] == "success"
    assert response["classification"] == "Sensitive"
    assert response["decision"] == "Block"
    assert response["type"] == "prompt_with_file"

    analyzed_text = mock_analyze.call_args.args[0]
    assert "Please summarize this document" in analyzed_text
    assert "Confidential information" in analyzed_text


def test_analysis_failure_returns_block():
    request = AnalyzeRequest(
        type="prompt",
        encrypted_key="test-key",
        iv="test-iv",
        encrypted_prompt="test-prompt",
    )

    with patch(
        "backend.main.decrypt_prompt",
        side_effect=ValueError("Decryption failed"),
    ):
        response = analyze(request)

    assert response["status"] == "error"
    assert response["classification"] == "Unknown"
    assert response["decision"] == "Block"