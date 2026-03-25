"""Stage 1: Pandoc-based initial conversion from docx to LaTeX."""

from pathlib import Path

import pypandoc


def docx_to_latex_raw(input_path: str | Path, extra_args: list[str] | None = None) -> str:
    """Convert a .docx file to raw LaTeX using Pandoc.

    This gets us ~90% of the way. The output will be refined by the AI stage.

    Args:
        input_path: Path to the .docx file.
        extra_args: Additional arguments passed to pandoc.

    Returns:
        Raw LaTeX string from pandoc.
    """
    input_path = Path(input_path)
    if not input_path.exists():
        raise FileNotFoundError(f"File not found: {input_path}")
    if input_path.suffix.lower() not in (".docx", ".doc"):
        raise ValueError(f"Expected .docx file, got: {input_path.suffix}")

    args = [
        "--standalone",
        "--wrap=none",
        f"--extract-media={input_path.parent / 'media'}",
    ]
    if extra_args:
        args.extend(extra_args)

    output = pypandoc.convert_file(
        str(input_path),
        "latex",
        extra_args=args,
    )
    return output


def extract_metadata(input_path: str | Path) -> dict:
    """Extract document metadata (title, author, date) from docx."""
    from docx import Document

    doc = Document(str(input_path))
    props = doc.core_properties
    return {
        "title": props.title or "",
        "author": props.author or "",
        "created": str(props.created or ""),
        "modified": str(props.modified or ""),
        "subject": props.subject or "",
    }
