"""Stage 2: AI-powered refinement of raw LaTeX output.

Supports multiple LLM providers:
  - Anthropic (Claude) — native SDK
  - OpenAI, Qwen/Bailian, Kimi, MiniMax, DeepSeek, Zhipu — via OpenAI-compatible API
"""

import os
import textwrap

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


def _call_anthropic(api_key: str, model: str, system: str, prompt: str) -> str:
    """Call Anthropic's native API."""
    import anthropic

    client = anthropic.Anthropic(api_key=api_key)
    message = client.messages.create(
        model=model,
        max_tokens=8192,
        system=system,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text


def _call_openai_compatible(
    api_key: str, base_url: str, model: str, system: str, prompt: str
) -> str:
    """Call any OpenAI-compatible API (OpenAI, Qwen, Kimi, MiniMax, DeepSeek, Zhipu, etc.)."""
    from openai import OpenAI

    client = OpenAI(api_key=api_key, base_url=base_url)
    response = client.chat.completions.create(
        model=model,
        max_tokens=8192,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    )
    return response.choices[0].message.content


def refine_latex(
    raw_latex: str,
    metadata: dict,
    config: ConvertConfig,
    on_progress: callable = None,
) -> str:
    """Use AI to refine the raw pandoc LaTeX into clean output.

    Supports multiple providers: anthropic, openai, qwen, kimi, minimax, deepseek, zhipu.
    """
    provider_cfg = config.get_provider_config()
    env_key = provider_cfg["env_key"]
    model = provider_cfg["default_model"]
    base_url = provider_cfg["base_url"]

    api_key = config.ai_api_key or os.environ.get(env_key)
    if not api_key:
        raise ValueError(
            f"No API key found. Set {env_key} environment variable "
            f"or pass ai_api_key in config. (provider: {config.ai_provider})"
        )

    chunks = _chunk_latex(raw_latex, config.chunk_size)
    refined_parts = []

    for i, chunk in enumerate(chunks):
        if on_progress:
            on_progress(i, len(chunks))

        prompt = _build_refine_prompt(chunk, metadata, chunk_index=i)

        if config.ai_provider == "anthropic":
            text = _call_anthropic(api_key, model, SYSTEM_PROMPT, prompt)
        else:
            text = _call_openai_compatible(api_key, base_url, model, SYSTEM_PROMPT, prompt)

        refined_parts.append(text)

    if len(refined_parts) == 1:
        return refined_parts[0]

    return "\n\n".join(refined_parts)
