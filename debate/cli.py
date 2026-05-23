"""CLI — `debate "<question>"`."""
from __future__ import annotations

import sys
from pathlib import Path

import click


@click.command()
@click.argument("question", nargs=-1, required=False)
@click.option("--context", "-c", help="Extra context (e.g. use case, scale, constraints)")
@click.option("--context-file", "-f", type=click.Path(exists=True), help="Read context from file")
@click.option("--output", "-o", type=click.Choice(["terminal", "markdown", "json"]), default="terminal")
@click.option("--thinking-budget", default=10000, show_default=True, help="Extended thinking token budget")
@click.option("--model", default="claude-opus-4-7", show_default=True)
@click.option("--api-key", envvar="ANTHROPIC_API_KEY", help="Anthropic API key")
def main(question, context, context_file, output, thinking_budget, model, api_key):
    """Steelman both sides of a technical decision, then decide.

    \b
    Examples:
      debate "PostgreSQL vs MongoDB for a multi-tenant SaaS"
      debate "Microservices or monolith for a 5-person team"
      debate "REST vs GraphQL" --context "B2B API with 100 enterprise customers"
      debate "Should we rewrite our Rails app in Go" -f context.md
    """
    if not question:
        click.echo("Error: provide a question. Example: debate \"Postgres vs Mongo\"", err=True)
        sys.exit(1)

    if not api_key:
        click.echo("Error: ANTHROPIC_API_KEY not set. Run: export ANTHROPIC_API_KEY=sk-...", err=True)
        sys.exit(1)

    q = " ".join(question)
    ctx = context or ""
    if context_file:
        ctx = (ctx + "\n\n" + Path(context_file).read_text()).strip()

    import anthropic
    from debate.engine import run_debate
    from debate.report import print_terminal, to_markdown

    client = anthropic.Anthropic(api_key=api_key)

    click.echo("⚖️  Steelmanning both sides with extended thinking...", err=True)

    try:
        result = run_debate(q, client, context=ctx or None, thinking_budget=thinking_budget, model=model)
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    if output == "terminal":
        print_terminal(result)
    elif output == "markdown":
        click.echo(to_markdown(result))
    elif output == "json":
        click.echo(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
