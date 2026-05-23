"""Pydantic models for debate — technical decision steelman engine."""
from __future__ import annotations

from typing import Optional
from pydantic import BaseModel, Field


class Argument(BaseModel):
    """A single argument supporting a position."""
    claim: str                          # the argument itself
    reasoning: str                      # why this argument holds
    evidence: Optional[str] = None      # data/examples backing it


class Position(BaseModel):
    """One side of the debate, presented at its strongest."""
    name: str                           # e.g. "PostgreSQL", "Microservices"
    one_liner: str                      # 1-sentence position summary
    arguments: list[Argument]           # ordered strongest-first
    best_fit: list[str]                 # contexts where this side wins
    weaknesses: list[str]               # honest acknowledgment of downsides


class Verdict(BaseModel):
    """The final decision with reasoning."""
    winner: str                         # name of winning position (or "context-dependent")
    confidence: float                   # 0.0 – 1.0
    reasoning: str                      # why this side wins
    when_to_reconsider: list[str]       # conditions that would flip the verdict
    decisive_factors: list[str]         # the 2-3 facts that broke the tie


class DebateResult(BaseModel):
    """Full output of a debate analysis."""
    question: str
    context: Optional[str] = None
    positions: list[Position]
    verdict: Verdict
    thinking_excerpt: Optional[str] = None    # excerpt from extended thinking
