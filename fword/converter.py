"""Core conversion pipeline — bidirectional Word ↔ LaTeX conversion.

Forward:  docx → pandoc → AI refinement → clean LaTeX
Reverse:  LaTeX → pandoc (+ reference doc) → Word
"""

from pathlib import Path

from rich.console import Console

from .ai_refiner import refine_latex
from .config import ConvertConfig
from .latex2docx import latex_to_docx
from .pandoc_stage import docx_to_latex_raw, extract_metadata
from .workspace import create_workspace, get_workspace, record_conversion

console = Console()


def convert(
    input_path: str | Path,
    output_path: str | Path | None = None,
    config: ConvertConfig | None = None,
) -> str:
    """Convert a Word document to clean LaTeX.

    Pipeline:
        1. Create .fword workspace (saves original docx as reference template)
        2. Extract metadata from docx
        3. Pandoc: docx → raw LaTeX
        4. AI Agent: refine raw LaTeX into clean, compilable output
        5. Write to output file

    Args:
        input_path: Path to the .docx file.
        output_path: Path for the output .tex file. Defaults to same name with .tex extension.
        config: Conversion configuration. Uses defaults if None.

    Returns:
        The refined LaTeX string.
    """
    config = config or ConvertConfig()
    input_path = Path(input_path)
    if output_path is None:
        output_path = input_path.with_suffix(".tex")
    else:
        output_path = Path(output_path)

    # Stage 0: Create workspace for round-trip support
    console.print(f"[bold blue]→[/] Reading: {input_path.name}")
    workspace = create_workspace(input_path, output_dir=output_path.parent)
    console.print(f"  Workspace: {workspace}")

    metadata = extract_metadata(input_path)
    if metadata.get("title"):
        console.print(f"  Title: {metadata['title']}")

    # Stage 1: Pandoc conversion
    console.print("[bold blue]→[/] Stage 1: Pandoc conversion (docx → raw LaTeX)")
    raw_latex = docx_to_latex_raw(input_path, extra_args=config.pandoc_extra_args)

    if config.keep_intermediate:
        raw_path = input_path.with_suffix(".raw.tex")
        raw_path.write_text(raw_latex, encoding="utf-8")
        console.print(f"  Saved intermediate: {raw_path.name}")

    console.print(f"  Raw output: {len(raw_latex)} characters, {raw_latex.count(chr(10))} lines")

    # Stage 2: AI refinement
    console.print("[bold blue]→[/] Stage 2: AI refinement (cleaning up LaTeX)")

    def on_progress(chunk_idx, total):
        if total > 1:
            console.print(f"  Processing chunk {chunk_idx + 1}/{total}...")

    refined_latex = refine_latex(raw_latex, metadata, config, on_progress=on_progress)

    # Stage 3: Write output
    output_path.write_text(refined_latex, encoding="utf-8")
    record_conversion(workspace, "docx2latex", input_path.name, output_path.name)
    console.print(f"[bold green]✓[/] Output: {output_path}")
    console.print(f"  {len(refined_latex)} characters, {refined_latex.count(chr(10))} lines")
    console.print(
        f"  [dim]Workspace saved. Use [bold]fword back {output_path.name}[/bold] to convert back to Word.[/dim]"
    )

    return refined_latex


def convert_raw(
    input_path: str | Path,
    output_path: str | Path | None = None,
    config: ConvertConfig | None = None,
) -> str:
    """Convert using Pandoc only, without AI refinement.

    Useful for quick conversion or when no API key is available.
    """
    config = config or ConvertConfig()
    input_path = Path(input_path)
    if output_path is None:
        output_path = input_path.with_suffix(".tex")
    else:
        output_path = Path(output_path)

    console.print(f"[bold blue]→[/] Reading: {input_path.name}")

    # Create workspace for round-trip support
    workspace = create_workspace(input_path, output_dir=output_path.parent)

    console.print("[bold blue]→[/] Pandoc conversion (no AI refinement)")
    raw_latex = docx_to_latex_raw(input_path, extra_args=config.pandoc_extra_args)

    output_path.write_text(raw_latex, encoding="utf-8")
    record_conversion(workspace, "docx2latex", input_path.name, output_path.name)
    console.print(f"[bold green]✓[/] Output: {output_path}")

    return raw_latex


def convert_back(
    input_path: str | Path,
    output_path: str | Path | None = None,
    reference_doc: str | Path | None = None,
) -> Path:
    """Convert a LaTeX file back to Word, recovering original styles.

    Uses the .fword workspace (created during initial Word→LaTeX conversion)
    to find the original document template. Pandoc applies the original styles,
    fonts, headers/footers, and page layout from that template.

    Args:
        input_path: Path to the .tex file.
        output_path: Path for the output .docx. Defaults to same name with .docx.
        reference_doc: Explicit reference .docx template. If None, uses workspace.

    Returns:
        Path to the output .docx file.
    """
    input_path = Path(input_path)
    if output_path is None:
        output_path = input_path.with_suffix(".docx")
    else:
        output_path = Path(output_path)

    workspace = get_workspace(input_path.parent)
    if workspace:
        console.print(f"[bold blue]→[/] Found workspace: {workspace}")
        console.print("  Using original document as style reference")
    else:
        console.print("[bold yellow]![/] No .fword workspace found — styles may differ from original")

    console.print("[bold blue]→[/] Converting LaTeX → Word")
    result = latex_to_docx(input_path, output_path, reference_doc=reference_doc)

    if workspace:
        record_conversion(workspace, "latex2docx", input_path.name, output_path.name)

    console.print(f"[bold green]✓[/] Output: {result}")
    return result
