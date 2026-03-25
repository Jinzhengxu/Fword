[中文版](./README_zh.md) | English

# Fword

**AI-powered bidirectional Word ↔ LaTeX converter — because Word should die.**

Word documents are notoriously unfriendly to AI. Fword provides bidirectional conversion:

- **Word → LaTeX**: Pandoc initial conversion + AI refinement → clean, compilable LaTeX
- **LaTeX → Word**: After editing, convert back to Word with original styles preserved

Edit efficiently in LaTeX with AI, deliver seamlessly in Word.

## Supported AI Providers

| Provider | Env Variable | Default Model |
|----------|-------------|---------------|
| Anthropic (Claude) | `ANTHROPIC_API_KEY` | `claude-sonnet-4-20250514` |
| OpenAI | `OPENAI_API_KEY` | `gpt-4o` |
| Qwen (Alibaba) | `DASHSCOPE_API_KEY` | `qwen-plus` |
| Kimi (Moonshot) | `MOONSHOT_API_KEY` | `moonshot-v1-8k` |
| MiniMax | `MINIMAX_API_KEY` | `MiniMax-Text-01` |
| DeepSeek | `DEEPSEEK_API_KEY` | `deepseek-chat` |
| Zhipu (GLM) | `ZHIPU_API_KEY` | `glm-4-plus` |

Any OpenAI-compatible API can also be used via `--base-url`.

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
# Default provider (Anthropic Claude)
export ANTHROPIC_API_KEY="your-key"
fword convert paper.docx

# Use Qwen (Alibaba Bailian)
export DASHSCOPE_API_KEY="your-key"
fword convert paper.docx -p qwen

# Use Kimi with a specific model
export MOONSHOT_API_KEY="your-key"
fword convert paper.docx -p kimi --model moonshot-v1-32k

# Use DeepSeek
export DEEPSEEK_API_KEY="your-key"
fword convert paper.docx -p deepseek

# Any OpenAI-compatible API
fword convert paper.docx -p openai --base-url http://localhost:8080/v1 --api-key your-key

# Pandoc-only conversion (no AI, no API key needed)
fword convert paper.docx --raw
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

# Word → LaTeX (with Qwen)
config = ConvertConfig(ai_provider="qwen", ai_api_key="your-key")
latex = convert("paper.docx", "paper.tex", config)

# Edit the LaTeX with AI or manually...

# LaTeX → Word
convert_back("paper.tex", "paper.docx")
```

## How It Works

```
Word → LaTeX (edit with AI) → Word (deliver)

.docx ──→ [Pandoc] ──→ raw LaTeX ──→ [AI] ──→ clean .tex
                                                    │
                                               (AI editing)
                                                    │
.docx ←── [Pandoc + reference doc] ←────────── edited .tex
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
| `-p, --provider` | AI provider: anthropic, openai, qwen, kimi, minimax, deepseek, zhipu |
| `--model` | AI model (default: provider's default) |
| `--api-key` | API key (or set provider's env var) |
| `--base-url` | Custom API base URL (for any OpenAI-compatible API) |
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
