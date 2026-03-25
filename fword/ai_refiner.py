"""Stage 2: AI-powered refinement of raw LaTeX output."""

import os
import textwrap

import anthropic

from .config import ConvertConfig

SYSTEM_PROMPT = textwrap.dedent("""\
    You are a LaTeX expert. Your job is to refine raw LaTeX that was auto-converted
    from a Word document by Pandoc. The input LaTeX is functional but has issues:

    Common problems to fix:
    1. Broken or malformed math equations (OMML artifacts, wrong delimiters)
    2. Ugly table formatting (missing column specs, wrong alignment)
    3. Incorrect or missing figure/image references
    4. Redundant or conflicting packages in the preamble
    5. Poor document structure (wrong sectioning levels, missing labels)
    6. Raw formatting commands that should be semantic (e.g., \\textbf where \\section is appropriate)
    7. Encoding issues and special character escaping

    Rules:
    - Output ONLY the refined LaTeX. No explanations, no markdown code fences.
    - Preserve ALL content — do not remove or summarize any text.
    - Fix formatting and structure, but keep the document's meaning identical.
    - Use standard LaTeX packages (amsmath, graphicx, hyperref, booktabs, etc.)
    - Make tables use booktabs style when possible.
    - Ensure all math is properly delimited with $ $, \\[ \\], or equation environments.
    - Keep it compilable — the output must work with pdflatex or xelatex.
""")


def _build_refine_prompt(raw_latex: str, metadata: dict, chunk_index: int = 0) -> str:
    """Build the prompt for AI refinement."""
    meta_str = ""
    if metadata.get("title"):
        meta_str += f"Document title: {metadata['title']}\n"
    if metadata.get("author"):
        meta_str += f"Author: {metadata['author']}\n"

    if chunk_index == 0:
        return (
            f"{meta_str}\n"
            "Here is the raw Pandoc-converted LaTeX. "
            "Please refine it into clean, compilable LaTeX:\n\n"
            f"{raw_latex}"
        )
    else:
        return (
            f"This is chunk {chunk_index + 1} of a multi-part document. "
            "Continue refining. Do NOT include \\documentclass or preamble — "
            "only output the body content.\n\n"
            f"{raw_latex}"
        )


def _chunk_latex(latex: str, chunk_size: int) -> list[str]:
    """Split LaTeX into chunks, trying to break at section boundaries."""
    lines = latex.split("\n")
    if len(lines) <= chunk_size:
        return [latex]

    chunks = []
    current_chunk: list[str] = []
    for line in lines:
        current_chunk.append(line)
        if len(current_chunk) >= chunk_size and (
            line.startswith("\\section")
            or line.startswith("\\subsection")
            or line.startswith("\\chapter")
            or line.strip() == ""
        ):
            chunks.append("\n".join(current_chunk))
            current_chunk = []
    if current_chunk:
        chunks.append("\n".join(current_chunk))
    return chunks


def refine_latex(
    raw_latex: str,
    metadata: dict,
    config: ConvertConfig,
    on_progress: callable = None,
) -> str:
    """Use AI to refine the raw pandoc LaTeX into clean output.

    Args:
        raw_latex: Raw LaTeX from pandoc.
        metadata: Document metadata dict.
        config: Conversion configuration.
        on_progress: Optional callback(chunk_index, total_chunks) for progress.

    Returns:
        Refined LaTeX string.
    """
    api_key = config.ai_api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError(
            "No API key found. Set ANTHROPIC_API_KEY environment variable "
            "or pass ai_api_key in config."
        )

    client = anthropic.Anthropic(api_key=api_key)
    chunks = _chunk_latex(raw_latex, config.chunk_size)
    refined_parts = []

    for i, chunk in enumerate(chunks):
        if on_progress:
            on_progress(i, len(chunks))

        prompt = _build_refine_prompt(chunk, metadata, chunk_index=i)

        message = client.messages.create(
            model=config.ai_model,
            max_tokens=8192,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )
        refined_parts.append(message.content[0].text)

    if len(refined_parts) == 1:
        return refined_parts[0]

    # For multi-chunk: first chunk has preamble, rest are body only
    return "\n\n".join(refined_parts)
