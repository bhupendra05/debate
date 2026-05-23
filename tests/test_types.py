"""Tests for debate types — no API key required."""
from debate.types import Argument, Position, Verdict, DebateResult


def test_position_construction():
    p = Position(
        name="PostgreSQL",
        one_liner="A battle-tested relational database",
        arguments=[
            Argument(claim="ACID guarantees", reasoning="Critical for financial data", evidence="Used by Stripe"),
        ],
        best_fit=["Multi-table joins", "Strong consistency requirements"],
        weaknesses=["Vertical scaling limits"],
    )
    assert p.name == "PostgreSQL"
    assert len(p.arguments) == 1
    assert p.arguments[0].evidence == "Used by Stripe"


def test_verdict_confidence_range():
    v = Verdict(
        winner="PostgreSQL",
        confidence=0.82,
        reasoning="Decisive on consistency",
        when_to_reconsider=["If data becomes truly document-shaped"],
        decisive_factors=["JSONB gives us doc flexibility", "Joins are core to the schema"],
    )
    assert 0.0 <= v.confidence <= 1.0
    assert v.winner == "PostgreSQL"


def test_debate_result_serializable():
    d = DebateResult(
        question="A vs B",
        positions=[
            Position(name="A", one_liner="A wins", arguments=[], best_fit=[], weaknesses=[]),
            Position(name="B", one_liner="B wins", arguments=[], best_fit=[], weaknesses=[]),
        ],
        verdict=Verdict(
            winner="A", confidence=0.7, reasoning="Because",
            when_to_reconsider=[], decisive_factors=[],
        ),
    )
    json_str = d.model_dump_json()
    assert "A vs B" in json_str
    assert "0.7" in json_str
