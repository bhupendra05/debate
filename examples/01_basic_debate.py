"""Example: simple two-sided debate, no context."""
import anthropic
from debate import run_debate
from debate.report import print_terminal

client = anthropic.Anthropic()  # uses ANTHROPIC_API_KEY

result = run_debate(
    "PostgreSQL vs MongoDB for a new SaaS product",
    client,
    thinking_budget=8000,
)

print_terminal(result)
