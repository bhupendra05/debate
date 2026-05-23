"""Example: debate with project context — verdict changes based on context."""
import anthropic
from debate import run_debate
from debate.report import print_terminal

client = anthropic.Anthropic()

result = run_debate(
    "Microservices or monolith",
    client,
    context=(
        "Team: 5 backend engineers. "
        "Product: B2B SaaS, 50 customers, ~10k DAU. "
        "Pain points: 20-minute deploys, frequent merge conflicts. "
        "Team experience: most have shipped Rails monoliths but only one has done microservices."
    ),
    thinking_budget=12000,
)

print_terminal(result)
