"""Configuration for Fword."""

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class ConvertConfig:
    """Conversion pipeline configuration."""

    # AI refinement
    ai_provider: str = "anthropic"  # "anthropic" or "openai"
    ai_model: str = "claude-sonnet-4-20250514"
    ai_api_key: str | None = None  # reads from env if None

    # Pandoc options
    pandoc_extra_args: list[str] = field(default_factory=list)

    # Output options
    document_class: str = "article"
    keep_intermediate: bool = False  # keep pandoc's raw output for debugging

    # Chunk size for AI refinement (in lines)
    chunk_size: int = 200
