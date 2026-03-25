中文 | [English](./README.md)

# Fword

**AI 驱动的 Word ↔ LaTeX 双向转换器 — 让 Word 见鬼去吧。**

Word 文档对 AI 极不友好。Fword 提供双向转换能力：

- **Word → LaTeX**：Pandoc 初步转换 + Claude AI 智能修正，输出干净可编译的 LaTeX
- **LaTeX → Word**：编辑完成后转回 Word，自动恢复原始文档的样式和格式

在 LaTeX 环境中用 AI 高效编辑，交付时无缝转回 Word。

## 安装

```bash
git clone https://github.com/Jinzhengxu/Fword.git
cd Fword
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

前置依赖：系统需要安装 [Pandoc](https://pandoc.org/installing.html)。

## 使用方法

### Word → LaTeX

```bash
# AI 智能转换（需要 Anthropic API key）
export ANTHROPIC_API_KEY="your-key"
fword convert paper.docx

# 指定输出路径
fword convert paper.docx -o output.tex

# 仅 Pandoc 转换（不需要 API key）
fword convert paper.docx --raw

# 保留 Pandoc 中间输出用于对比
fword convert paper.docx --keep-intermediate
```

### LaTeX → Word（回转）

```bash
# 转回 Word（自动从 .fword/ 工作区检测原始样式）
fword back paper.tex

# 指定输出路径
fword back paper.tex -o final.docx

# 使用自定义 Word 模板
fword back paper.tex --reference-doc company_template.docx
```

### Web 界面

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

# 用 AI 或手动编辑 LaTeX...

# LaTeX → Word
convert_back("paper.tex", "paper.docx")
```

## 工作原理

```
Word → LaTeX（AI 编辑）→ Word（交付）

.docx ──→ [Pandoc] ──→ raw LaTeX ──→ [Claude AI] ──→ clean .tex
                                                          │
                                                      (AI 编辑)
                                                          │
.docx ←── [Pandoc + 参考文档] ←──────────────────── edited .tex
```

### 往返工作流

1. `fword convert` 创建 `.fword/` 工作区，保存原始 `.docx` 作为样式参考模板
2. 自由编辑 LaTeX — 手动、AI、或两者结合
3. `fword back` 利用工作区恢复原始样式、字体、页眉页脚和页面布局

### 转换阶段

- **阶段 1（Pandoc）**：解析 docx XML，提取文本/公式/表格/图片，生成原始 LaTeX
- **阶段 2（AI 修正）**：修复损坏的公式、清理表格格式、修正文档结构、确保可编译

对于大文档，AI 阶段会自动在章节边界处分块处理。

## 参数选项

### `fword convert`

| 参数 | 说明 |
|------|------|
| `-o, --output` | 输出 .tex 文件路径 |
| `--model` | AI 模型（默认：`claude-sonnet-4-20250514`） |
| `--api-key` | Anthropic API key（或设置环境变量 `ANTHROPIC_API_KEY`） |
| `--raw` | 仅 Pandoc 转换，跳过 AI 修正 |
| `--keep-intermediate` | 保存 Pandoc 原始输出为 `.raw.tex` |
| `--document-class` | LaTeX 文档类（默认：`article`） |

### `fword back`

| 参数 | 说明 |
|------|------|
| `-o, --output` | 输出 .docx 文件路径 |
| `--reference-doc` | 用于样式的参考 .docx（覆盖工作区设置） |

## 许可证

MIT
