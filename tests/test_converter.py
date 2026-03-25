"""Tests for the conversion pipeline."""

import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from fword.config import ConvertConfig
from fword.pandoc_stage import docx_to_latex_raw
from fword.workspace import create_workspace, get_workspace, load_manifest


def test_config_defaults():
    config = ConvertConfig()
    assert config.ai_provider == "anthropic"
    assert config.ai_model is None  # uses provider default
    assert config.chunk_size == 200
    assert config.document_class == "article"


def test_provider_config():
    config = ConvertConfig(ai_provider="qwen")
    pc = config.get_provider_config()
    assert "dashscope" in pc["base_url"]
    assert pc["default_model"] == "qwen-plus"
    assert pc["env_key"] == "DASHSCOPE_API_KEY"


def test_provider_config_with_override():
    config = ConvertConfig(ai_provider="kimi", ai_model="moonshot-v1-32k")
    pc = config.get_provider_config()
    assert pc["default_model"] == "moonshot-v1-32k"


def test_provider_config_custom_base_url():
    config = ConvertConfig(ai_provider="openai", ai_base_url="http://localhost:8080/v1")
    pc = config.get_provider_config()
    assert pc["base_url"] == "http://localhost:8080/v1"


def test_docx_not_found():
    with pytest.raises(FileNotFoundError):
        docx_to_latex_raw("/nonexistent/file.docx")


def test_wrong_file_type(tmp_path):
    txt_file = tmp_path / "test.txt"
    txt_file.write_text("hello")
    with pytest.raises(ValueError, match="Expected .docx"):
        docx_to_latex_raw(txt_file)


@patch("fword.ai_refiner._call_anthropic")
def test_refine_latex_anthropic(mock_call):
    from fword.ai_refiner import refine_latex

    mock_call.return_value = "\\documentclass{article}\n\\begin{document}\nHello\n\\end{document}"

    config = ConvertConfig(ai_api_key="test-key", ai_provider="anthropic")
    result = refine_latex("\\documentclass{article}\nraw content", {}, config)

    assert "\\documentclass" in result
    mock_call.assert_called_once()


@patch("fword.ai_refiner._call_openai_compatible")
def test_refine_latex_qwen(mock_call):
    from fword.ai_refiner import refine_latex

    mock_call.return_value = "\\documentclass{article}\n\\begin{document}\nHello\n\\end{document}"

    config = ConvertConfig(ai_api_key="test-key", ai_provider="qwen")
    result = refine_latex("\\documentclass{article}\nraw content", {}, config)

    assert "\\documentclass" in result
    mock_call.assert_called_once()


@patch("fword.pandoc_stage.extract_metadata")
def test_workspace_creation(mock_meta, tmp_path):
    mock_meta.return_value = {"title": "Test", "author": "Author", "created": "", "modified": "", "subject": ""}

    # Create a fake docx
    fake_docx = tmp_path / "test.docx"
    fake_docx.write_bytes(b"fake docx content")

    workspace = create_workspace(fake_docx)

    assert workspace.exists()
    assert (workspace / "reference.docx").exists()
    assert (workspace / "manifest.json").exists()

    manifest = load_manifest(workspace)
    assert manifest["original_file"] == "test.docx"
    assert manifest["metadata"]["title"] == "Test"


@patch("fword.pandoc_stage.extract_metadata")
def test_workspace_lookup(mock_meta, tmp_path):
    mock_meta.return_value = {"title": "", "author": "", "created": "", "modified": "", "subject": ""}

    fake_docx = tmp_path / "test.docx"
    fake_docx.write_bytes(b"fake")
    create_workspace(fake_docx)

    # Should find workspace from same dir
    found = get_workspace(tmp_path)
    assert found is not None

    # Should find from subdirectory
    sub = tmp_path / "subdir"
    sub.mkdir()
    found = get_workspace(sub)
    assert found is not None

    # Should not find from unrelated dir
    other = tmp_path.parent / "other_test_dir"
    other.mkdir(exist_ok=True)
    found = get_workspace(other)
    assert found is None


def test_latex_to_docx_wrong_type(tmp_path):
    from fword.latex2docx import latex_to_docx

    txt = tmp_path / "test.txt"
    txt.write_text("hello")
    with pytest.raises(ValueError, match="Expected .tex"):
        latex_to_docx(txt)
