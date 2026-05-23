"""Output formatters — Rich terminal + Markdown."""
from __future__ import annotations

from debate.types import DebateResult


def print_terminal(d: DebateResult) -> None:
    try:
        from rich.console import Console
        from rich.panel import Panel
        from rich import box
        from rich.columns import Columns
        console = Console()
    except ImportError:
        print(to_markdown(d))
        return

    console.print()
    console.print(Panel(
        f"[bold]{d.question}[/bold]" + (f"\n\n[dim]Context: {d.context}[/dim]" if d.context else ""),
        title="[bold magenta]⚖️  DEBATE[/bold magenta]",
        border_style="magenta",
        padding=(1, 2),
    ))

    # Render each position
    panels = []
    colors = ["cyan", "yellow", "green", "blue", "red"]
    for i, pos in enumerate(d.positions):
        color = colors[i % len(colors)]
        body_lines = [f"[italic]{pos.one_liner}[/italic]\n"]
        body_lines.append("[bold]Strongest arguments:[/bold]")
        for j, arg in enumerate(pos.arguments, 1):
            body_lines.append(f"  {j}. [bold]{arg.claim}[/bold]")
            body_lines.append(f"     [dim]{arg.reasoning}[/dim]")
            if arg.evidence:
                body_lines.append(f"     [dim italic]ev: {arg.evidence}[/dim italic]")
        if pos.best_fit:
            body_lines.append("\n[bold green]Best fit:[/bold green]")
            for bf in pos.best_fit:
                body_lines.append(f"  ✓ {bf}")
        if pos.weaknesses:
            body_lines.append("\n[bold yellow]Honest weaknesses:[/bold yellow]")
            for w in pos.weaknesses:
                body_lines.append(f"  ✗ {w}")

        panels.append(Panel(
            "\n".join(body_lines),
            title=f"[bold {color}]{pos.name}[/bold {color}]",
            border_style=color,
            padding=(1, 2),
        ))

    for p in panels:
        console.print(p)

    # Verdict
    v = d.verdict
    confidence_color = "green" if v.confidence >= 0.75 else "yellow" if v.confidence >= 0.55 else "red"
    console.print(Panel(
        f"[bold]Winner:[/bold] {v.winner}\n"
        f"[bold]Confidence:[/bold] [{confidence_color}]{v.confidence:.0%}[/{confidence_color}]\n\n"
        f"{v.reasoning}\n\n"
        f"[bold]Decisive factors:[/bold]\n" +
        "\n".join(f"  • {f}" for f in v.decisive_factors) + "\n\n"
        f"[bold]When to reconsider:[/bold]\n" +
        "\n".join(f"  → {c}" for c in v.when_to_reconsider),
        title="[bold magenta]🏆 VERDICT[/bold magenta]",
        border_style="magenta",
        padding=(1, 2),
    ))

    if d.thinking_excerpt:
        console.print(Panel(
            f"[dim italic]{d.thinking_excerpt}[/dim italic]",
            title="[dim]🧠 Extended Thinking Excerpt[/dim]",
            border_style="dim",
            padding=(0, 1),
        ))
    console.print()


def to_markdown(d: DebateResult) -> str:
    lines = [f"# Debate: {d.question}"]
    if d.context:
        lines.append(f"\n> Context: {d.context}")

    for pos in d.positions:
        lines.append(f"\n## {pos.name}")
        lines.append(f"\n*{pos.one_liner}*")
        lines.append("\n**Strongest arguments:**")
        for i, arg in enumerate(pos.arguments, 1):
            lines.append(f"{i}. **{arg.claim}** — {arg.reasoning}")
            if arg.evidence:
                lines.append(f"   - *Evidence: {arg.evidence}*")
        if pos.best_fit:
            lines.append("\n**Best fit:**")
            for bf in pos.best_fit:
                lines.append(f"- ✓ {bf}")
        if pos.weaknesses:
            lines.append("\n**Honest weaknesses:**")
            for w in pos.weaknesses:
                lines.append(f"- ✗ {w}")

    v = d.verdict
    lines += [
        f"\n## 🏆 Verdict: {v.winner}",
        f"\n**Confidence:** {v.confidence:.0%}",
        f"\n{v.reasoning}",
        f"\n**Decisive factors:**",
    ]
    for f in v.decisive_factors:
        lines.append(f"- {f}")
    lines.append(f"\n**When to reconsider:**")
    for c in v.when_to_reconsider:
        lines.append(f"- {c}")

    return "\n".join(lines)
