[中文版](./README_zh.md) | English

# Fword

**AI-powered bidirectional Word ↔ LaTeX converter — because Word should die.**

Word documents are notoriously unfriendly to AI. Fword provides bidirectional conversion:

- **Word → LaTeX**: Pandoc initial conversion + Claude AI refinement → clean, compilable LaTeX
- **LaTeX → Word**: After editing, convert back to Word with original styles preserved

Edit efficiently in LaTeX with AI, deliver seamlessly in Word.

## Installation

```bash
git clone https://github.com/Jinzhengxu/Fword.git
cd Fword
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

Prerequisites: [Pandoc](https://pandoc.org/installing.html) must be installed on your system.

## Usage

### Word → LaTeX

```bash
# AI-powered conversion (requires Anthropic API key)
export ANTHROPIC_API_KEY="your-key"
fword convert paper.docx

# Specify output path
fword convert paper.docx -o output.tex

# Pandoc-only conversion (no API key needed)
fword convert paper.docx --raw

# Keep intermediate Pandoc output for comparison
fword convert paper.docx --keep-intermediate
```

### LaTeX → Word (back-conversion)

```bash
# Convert back to Word (auto-detects original styles from .fword/ workspace)
fword back paper.tex

# Specify output path
fword back paper.tex -o final.docx

# Use a custom Word template for styles
fword back paper.tex --reference-doc company_template.docx
```

### Web UI

```bash
pip install streamlit
streamlit run web/app.py
```

### Python API

```python
from fword.converter import convert, convert_back
from fword.config import ConvertConfig

# Word → LaTeX
config = ConvertConfig(ai_api_key="your-key")
latex = convert("paper.docx", "paper.tex", config)

# Edit the LaTeX with AI or manually...

# LaTeX → Word
convert_back("paper.tex", "paper.docx")
```

## How It Works

```
Word → LaTeX (edit with AI) → Word (deliver)

.docx ──→ [Pandoc] ──→ raw LaTeX ──→ [Claude AI] ──→ clean .tex
                                                          │
                                                     (AI editing)
                                                          │
.docx ←── [Pandoc + reference doc] ←──────────────── edited .tex
```

### Round-trip workflow

1. `fword convert` creates a `.fword/` workspace that stores the original `.docx` as a style reference
2. You edit the LaTeX freely — by hand, with AI, or both
3. `fword back` uses the workspace to recover the original styles, fonts, headers/footers, and page layout

### Conversion stages

- **Stage 1 (Pandoc):** Parses docx XML, extracts text/math/tables/images, produces raw LaTeX
- **Stage 2 (AI Refiner):** Fixes broken equations, cleans up table formatting, corrects document structure, ensures compilability

For large documents, the AI stage automatically chunks the input at section boundaries.

## Options

### `fword convert`

| Flag | Description |
|------|-------------|
| `-o, --output` | Output .tex file path |
| `--model` | AI model (default: `claude-sonnet-4-20250514`) |
| `--api-key` | Anthropic API key (or set `ANTHROPIC_API_KEY`) |
| `--raw` | Pandoc-only, skip AI refinement |
| `--keep-intermediate` | Save raw Pandoc output as `.raw.tex` |
| `--document-class` | LaTeX document class (default: `article`) |

### `fword back`

| Flag | Description |
|------|-------------|
| `-o, --output` | Output .docx file path |
| `--reference-doc` | Reference .docx for styles (overrides workspace) |

## License

MIT
