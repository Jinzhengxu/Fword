"""Fword workspace — stores round-trip context for bidirectional conversion.

When converting Word → LaTeX, a .fword/ workspace directory is created alongside
the output. It stores:
  - The original .docx as a reference template (for style recovery on back-conversion)
  - Document metadata
  - Media files extracted from the original document
  - A manifest tracking the conversion history

This enables high-fidelity LaTeX → Word back-conversion by reusing the original
document's styles, fonts, headers/footers, and layout.
"""

import json
import shutil
from pathlib import Path


WORKSPACE_DIR = ".fword"
MANIFEST_FILE = "manifest.json"
REFERENCE_DOC = "reference.docx"


def create_workspace(
    original_docx: str | Path,
    output_dir: str | Path | None = None,
) -> Path:
    """Create a .fword workspace from the original Word document.

    Args:
        original_docx: Path to the original .docx file.
        output_dir: Directory for the workspace. Defaults to same dir as the docx.

    Returns:
        Path to the .fword workspace directory.
    """
    original_docx = Path(original_docx)
    if output_dir is None:
        output_dir = original_docx.parent
    else:
        output_dir = Path(output_dir)

    workspace = output_dir / WORKSPACE_DIR
    workspace.mkdir(parents=True, exist_ok=True)

    # Save original docx as reference template
    ref_path = workspace / REFERENCE_DOC
    shutil.copy2(original_docx, ref_path)

    # Extract and save metadata
    from .pandoc_stage import extract_metadata
    metadata = extract_metadata(original_docx)

    # Write manifest
    manifest = {
        "version": "1",
        "original_file": original_docx.name,
        "metadata": metadata,
        "conversions": [],
    }
    (workspace / MANIFEST_FILE).write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    return workspace


def get_workspace(search_dir: str | Path) -> Path | None:
    """Find the .fword workspace in the given directory or parents.

    Returns:
        Path to the workspace, or None if not found.
    """
    search_dir = Path(search_dir).resolve()
    for d in [search_dir, *search_dir.parents]:
        ws = d / WORKSPACE_DIR
        if ws.is_dir() and (ws / MANIFEST_FILE).exists():
            return ws
    return None


def get_reference_doc(workspace: Path) -> Path | None:
    """Get the reference .docx from the workspace."""
    ref = workspace / REFERENCE_DOC
    return ref if ref.exists() else None


def load_manifest(workspace: Path) -> dict:
    """Load the workspace manifest."""
    manifest_path = workspace / MANIFEST_FILE
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def record_conversion(workspace: Path, direction: str, input_file: str, output_file: str):
    """Record a conversion in the workspace manifest.

    Args:
        workspace: Path to the .fword workspace.
        direction: "docx2latex" or "latex2docx".
        input_file: Input filename.
        output_file: Output filename.
    """
    manifest = load_manifest(workspace)
    from datetime import datetime, timezone
    manifest["conversions"].append({
        "direction": direction,
        "input": input_file,
        "output": output_file,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })
    (workspace / MANIFEST_FILE).write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
