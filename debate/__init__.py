"""debate — technical decision steelman engine powered by Claude Opus 4.7."""
from debate.engine import run_debate
from debate.types import DebateResult, Position, Verdict, Argument

__all__ = ["run_debate", "DebateResult", "Position", "Verdict", "Argument"]
__version__ = "0.1.0"
