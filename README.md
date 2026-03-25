# Fword

**AI-powered bidirectional Word ↔ LaTeX converter — because Word should die.**

Word 文档对 AI 极不友好。Fword 提供双向转换能力：

- **Word → LaTeX**：Pandoc 初步转换 + Claude AI 智能修正，输出干净可编译的 LaTeX
- **LaTeX → Word**：编辑完成后转回 Word，自动恢复原始文档的样式和格式

在 LaTeX 环境中用 AI 高效编辑，交付时无缝转回 Word。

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
