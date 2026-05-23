"""Example: 3+ options — extended thinking handles N-way comparisons."""
import anthropic
from debate import run_debate
from debate.report import print_terminal

client = anthropic.Anthropic()

result = run_debate(
    "AWS, GCP, or Cloudflare for hosting a new API service",
    client,
    context=(
        "Workload: low-latency global API, ~1M requests/day, mostly read-heavy. "
        "Team size: 3 engineers, none with deep cloud expertise. "
        "Budget sensitive. "
        "Want to minimize ops overhead."
    ),
    thinking_budget=12000,
)

print_terminal(result)
