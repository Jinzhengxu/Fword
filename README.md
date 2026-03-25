# Fword

**AI-powered Word to LaTeX converter — because Word should die.**

Word 文档对 AI 极不友好。Fword 通过两阶段管道将 `.docx` 转换为干净、可编译的 LaTeX：

1. **Pandoc** 做初步转换（覆盖 ~90%）
2. **Claude AI** 智能修正公式、表格、结构等问题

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

### CLI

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

### Web UI

```bash
pip install streamlit
streamlit run web/app.py
```

Upload a `.docx` file in the browser, configure settings in the sidebar, and download the converted `.tex` file.

### Python API

```python
from fword.converter import convert
from fword.config import ConvertConfig

config = ConvertConfig(ai_api_key="your-key")
latex = convert("paper.docx", "paper.tex", config)
```

## How It Works

```
.docx → [Pandoc] → raw LaTeX → [Claude AI] → clean LaTeX
```

- **Stage 1 (Pandoc):** Parses docx XML, extracts text/math/tables/images, produces raw LaTeX
- **Stage 2 (AI Refiner):** Fixes broken equations, cleans up table formatting, corrects document structure, ensures compilability

For large documents, the AI stage automatically chunks the input at section boundaries and processes each chunk independently.

## Options

| Flag | Description |
|------|-------------|
| `-o, --output` | Output .tex file path |
| `--model` | AI model (default: `claude-sonnet-4-20250514`) |
| `--api-key` | Anthropic API key (or set `ANTHROPIC_API_KEY`) |
| `--raw` | Pandoc-only, skip AI refinement |
| `--keep-intermediate` | Save raw Pandoc output as `.raw.tex` |
| `--document-class` | LaTeX document class (default: `article`) |

## License

MIT
