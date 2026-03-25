"""Reverse pipeline: LaTeX → Word (.docx) with original style recovery."""

from pathlib import Path

import pypandoc

from .workspace import get_reference_doc, get_workspace


def latex_to_docx(
    input_path: str | Path,
    output_path: str | Path | None = None,
    reference_doc: str | Path | None = None,
    extra_args: list[str] | None = None,
) -> Path:
    """Convert a LaTeX file back to Word, preserving original styles.

    If a .fword workspace exists (created during the initial Word→LaTeX conversion),
    the original .docx is used as a reference template so that styles, fonts,
    headers/footers, and page layout are recovered.

    Args:
        input_path: Path to the .tex file.
        output_path: Path for the output .docx. Defaults to same name with .docx extension.
        reference_doc: Explicit path to a reference .docx template. If None, looks
                       for one in the .fword workspace.
        extra_args: Additional arguments passed to pandoc.

    Returns:
        Path to the output .docx file.
    """
    input_path = Path(input_path)
    if not input_path.exists():
        raise FileNotFoundError(f"File not found: {input_path}")
    if input_path.suffix.lower() not in (".tex", ".latex"):
        raise ValueError(f"Expected .tex file, got: {input_path.suffix}")

    if output_path is None:
        output_path = input_path.with_suffix(".docx")
    else:
        output_path = Path(output_path)

    # Try to find reference doc from workspace
    if reference_doc is None:
        workspace = get_workspace(input_path.parent)
        if workspace:
            reference_doc = get_reference_doc(workspace)

    args = ["--wrap=none"]
    if reference_doc:
        args.append(f"--reference-doc={reference_doc}")
    if extra_args:
        args.extend(extra_args)

    pypandoc.convert_file(
        str(input_path),
        "docx",
        extra_args=args,
        outputfile=str(output_path),
    )

    return output_path
