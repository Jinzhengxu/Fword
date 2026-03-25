"""Tests for the conversion pipeline."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from fword.config import ConvertConfig
from fword.pandoc_stage import docx_to_latex_raw


def test_config_defaults():
    config = ConvertConfig()
    assert config.ai_model == "claude-sonnet-4-20250514"
    assert config.chunk_size == 200
    assert config.document_class == "article"


def test_docx_not_found():
    with pytest.raises(FileNotFoundError):
        docx_to_latex_raw("/nonexistent/file.docx")


def test_wrong_file_type(tmp_path):
    txt_file = tmp_path / "test.txt"
    txt_file.write_text("hello")
    with pytest.raises(ValueError, match="Expected .docx"):
        docx_to_latex_raw(txt_file)


@patch("fword.ai_refiner.anthropic")
def test_refine_latex_calls_api(mock_anthropic):
    from fword.ai_refiner import refine_latex

    # Mock the API response
    mock_client = MagicMock()
    mock_anthropic.Anthropic.return_value = mock_client
    mock_message = MagicMock()
    mock_message.content = [MagicMock(text="\\documentclass{article}\n\\begin{document}\nHello\n\\end{document}")]
    mock_client.messages.create.return_value = mock_message

    config = ConvertConfig(ai_api_key="test-key")
    result = refine_latex("\\documentclass{article}\nraw content", {}, config)

    assert "\\documentclass" in result
    mock_client.messages.create.assert_called_once()
