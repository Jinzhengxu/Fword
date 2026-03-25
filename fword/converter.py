"""Core conversion pipeline: docx → pandoc → AI refinement → clean LaTeX."""

from pathlib import Path

from rich.console import Console

from .ai_refiner import refine_latex
from .config import ConvertConfig
from .pandoc_stage import docx_to_latex_raw, extract_metadata

console = Console()


def convert(
    input_path: str | Path,
    output_path: str | Path | None = None,
    config: ConvertConfig | None = None,
) -> str:
    """Convert a Word document to clean LaTeX.

    Pipeline:
        1. Extract metadata from docx
        2. Pandoc: docx → raw LaTeX
        3. AI Agent: refine raw LaTeX into clean, compilable output
        4. Write to output file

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

    # Stage 1: Extract metadata
    console.print(f"[bold blue]→[/] Reading: {input_path.name}")
    metadata = extract_metadata(input_path)
    if metadata.get("title"):
        console.print(f"  Title: {metadata['title']}")

    # Stage 2: Pandoc conversion
    console.print("[bold blue]→[/] Stage 1: Pandoc conversion (docx → raw LaTeX)")
    raw_latex = docx_to_latex_raw(input_path, extra_args=config.pandoc_extra_args)

    if config.keep_intermediate:
        raw_path = input_path.with_suffix(".raw.tex")
        raw_path.write_text(raw_latex, encoding="utf-8")
        console.print(f"  Saved intermediate: {raw_path.name}")

    console.print(f"  Raw output: {len(raw_latex)} characters, {raw_latex.count(chr(10))} lines")

    # Stage 3: AI refinement
    console.print("[bold blue]→[/] Stage 2: AI refinement (cleaning up LaTeX)")

    def on_progress(chunk_idx, total):
        if total > 1:
            console.print(f"  Processing chunk {chunk_idx + 1}/{total}...")

    refined_latex = refine_latex(raw_latex, metadata, config, on_progress=on_progress)

    # Stage 4: Write output
    output_path.write_text(refined_latex, encoding="utf-8")
    console.print(f"[bold green]✓[/] Output: {output_path}")
    console.print(f"  {len(refined_latex)} characters, {refined_latex.count(chr(10))} lines")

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
    console.print("[bold blue]→[/] Pandoc conversion (no AI refinement)")

    raw_latex = docx_to_latex_raw(input_path, extra_args=config.pandoc_extra_args)

    output_path = Path(output_path)
    output_path.write_text(raw_latex, encoding="utf-8")
    console.print(f"[bold green]✓[/] Output: {output_path}")

    return raw_latex
