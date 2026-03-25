"""CLI entry point for Fword."""

import click
from rich.console import Console
from rich.panel import Panel

from . import __version__
from .config import PROVIDERS, ConvertConfig
from .converter import convert, convert_back, convert_raw

console = Console()

PROVIDER_NAMES = list(PROVIDERS.keys())


@click.group()
@click.version_option(__version__, prog_name="fword")
def main():
    """Fword — AI-powered bidirectional Word <-> LaTeX converter.

    Because Word should die. Convert your .docx files to clean,
    compilable LaTeX with AI-powered refinement — and convert back
    when you need to deliver in Word format.

    Supported AI providers: anthropic, openai, qwen, kimi, minimax, deepseek, zhipu.
    """
    pass


@main.command()
@click.argument("input_file", type=click.Path(exists=True))
@click.option("-o", "--output", type=click.Path(), default=None, help="Output .tex file path.")
@click.option(
    "-p", "--provider",
    type=click.Choice(PROVIDER_NAMES, case_sensitive=False),
    default="anthropic",
    help="AI provider.",
)
@click.option("--model", default=None, help="AI model (default: provider's default).")
@click.option("--api-key", default=None, help="API key (or set provider's env var).")
@click.option("--base-url", default=None, help="Custom API base URL (overrides provider preset).")
@click.option(
    "--raw",
    is_flag=True,
    default=False,
    help="Pandoc-only conversion, no AI refinement.",
)
@click.option(
    "--keep-intermediate",
    is_flag=True,
    default=False,
    help="Save Pandoc's raw output as .raw.tex.",
)
@click.option(
    "--document-class",
    default="article",
    help="LaTeX document class.",
)
def convert_cmd(input_file, output, provider, model, api_key, base_url, raw, keep_intermediate, document_class):
    """Convert a Word document to LaTeX.

    Examples:

        fword convert paper.docx

        fword convert paper.docx -p qwen

        fword convert paper.docx -p kimi --model moonshot-v1-32k

        fword convert paper.docx --raw  (no AI, pandoc only)
    """
    provider_info = PROVIDERS.get(provider, {})
    console.print(
        Panel(
            f"[bold]Fword v{__version__}[/bold] — Word ↔ LaTeX converter\n"
            f"[dim]Provider: {provider} | Model: {model or provider_info.get('default_model', '?')}[/dim]",
            subtitle="github.com/Jinzhengxu/Fword",
        )
    )

    config = ConvertConfig(
        ai_provider=provider,
        ai_model=model,
        ai_api_key=api_key,
        ai_base_url=base_url,
        keep_intermediate=keep_intermediate,
        document_class=document_class,
    )

    try:
        if raw:
            convert_raw(input_file, output, config)
        else:
            convert(input_file, output, config)
    except (FileNotFoundError, ValueError) as e:
        console.print(f"[bold red]Error:[/] {e}")
        raise SystemExit(1)
    except Exception as e:
        console.print(f"[bold red]Error:[/] {e}")
        raise SystemExit(1)


@main.command()
@click.argument("input_file", type=click.Path(exists=True))
@click.option("-o", "--output", type=click.Path(), default=None, help="Output .docx file path.")
@click.option(
    "--reference-doc",
    type=click.Path(exists=True),
    default=None,
    help="Reference .docx for styles (overrides workspace).",
)
def back(input_file, output, reference_doc):
    """Convert LaTeX back to Word, recovering original styles.

    If a .fword/ workspace exists (from a previous `fword convert`),
    the original document is used as a style template automatically.

    Examples:

        fword back paper.tex

        fword back paper.tex -o final.docx

        fword back paper.tex --reference-doc template.docx
    """
    console.print(
        Panel(
            f"[bold]Fword v{__version__}[/bold] — LaTeX → Word",
            subtitle="github.com/Jinzhengxu/Fword",
        )
    )

    try:
        convert_back(input_file, output, reference_doc=reference_doc)
    except (FileNotFoundError, ValueError) as e:
        console.print(f"[bold red]Error:[/] {e}")
        raise SystemExit(1)
    except Exception as e:
        console.print(f"[bold red]Error:[/] {e}")
        raise SystemExit(1)


main.add_command(convert_cmd, name="convert")
main.add_command(back, name="back")
