"""Core engine — uses Opus 4.7 extended thinking to steelman both sides and judge."""
from __future__ import annotations

import json
from typing import Optional

import anthropic

from debate.types import (
    Argument, DebateResult, Position, Verdict,
)

_MODEL = "claude-opus-4-7"

_SYSTEM = """\
You are a rigorous technical decision analyst. You analyze technical debates with intellectual honesty
and present each side at its STRONGEST — not its strawman version.

Your job has three phases:

PHASE 1 — Identify the options being debated. There may be 2, 3, or more.

PHASE 2 — STEELMAN each position. For each option:
  - Present its best argument as if you genuinely believed it
  - Give 3-5 concrete arguments with reasoning and evidence
  - Identify the contexts where this option is the right call
  - Honestly acknowledge weaknesses (this builds credibility, not undermines it)

PHASE 3 — VERDICT. After steelmanning everyone:
  - Decide which position wins (or that it's context-dependent)
  - Identify the 2-3 decisive factors that broke the tie
  - State conditions under which the verdict would flip
  - Give a calibrated confidence score (be honest — say 0.55 if it's close)

Think deeply. Consider edge cases. Don't just pick the popular answer.
A real expert reasons about second-order effects, hidden assumptions, and the specific context.

Return ONLY valid JSON matching this schema:
{
  "positions": [
    {
      "name": "string",
      "one_liner": "string",
      "arguments": [
        {"claim": "string", "reasoning": "string", "evidence": "string or null"}
      ],
      "best_fit": ["context where this wins"],
      "weaknesses": ["honest downside"]
    }
  ],
  "verdict": {
    "winner": "string (one of the position names, or 'context-dependent')",
    "confidence": 0.0,
    "reasoning": "string — full reasoning paragraph",
    "when_to_reconsider": ["condition that would flip this"],
    "decisive_factors": ["the factor that mattered most"]
  }
}
"""


def _build_prompt(question: str, context: Optional[str]) -> str:
    parts = [f"Question: {question}"]
    if context:
        parts.append(f"\nAdditional context:\n{context}")
    parts.append(
        "\nSteelman each option, then decide. Use extended thinking to reason carefully — "
        "consider edge cases, second-order effects, and the specific context."
    )
    return "\n".join(parts)


def run_debate(
    question: str,
    client: anthropic.Anthropic,
    context: Optional[str] = None,
    thinking_budget: int = 10000,
    model: str = _MODEL,
) -> DebateResult:
    """Run a debate analysis on a technical decision question."""
    prompt = _build_prompt(question, context)

    response = client.messages.create(
        model=model,
        max_tokens=thinking_budget + 4000,
        thinking={"type": "enabled", "budget_tokens": thinking_budget},
        system=_SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )

    # Extract thinking summary
    thinking_text: Optional[str] = None
    result_text = ""
    for block in response.content:
        if block.type == "thinking":
            full = block.thinking
            thinking_text = full[:600] + "..." if len(full) > 600 else full
        elif block.type == "text":
            result_text = block.text

    raw = result_text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    data = json.loads(raw)

    positions = []
    for p in data.get("positions", []):
        args = [Argument(**a) for a in p.get("arguments", [])]
        positions.append(Position(
            name=p["name"],
            one_liner=p["one_liner"],
            arguments=args,
            best_fit=p.get("best_fit", []),
            weaknesses=p.get("weaknesses", []),
        ))

    verdict = Verdict(**data["verdict"])

    return DebateResult(
        question=question,
        context=context,
        positions=positions,
        verdict=verdict,
        thinking_excerpt=thinking_text,
    )
