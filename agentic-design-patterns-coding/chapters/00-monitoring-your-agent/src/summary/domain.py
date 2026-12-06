"""Define the company-summary prompt and the shared adapter result."""
from dataclasses import dataclass, field
from importlib.resources import files
from typing import Protocol

FIXTURE_VERSION = "aster-v1"
SOURCE = files(__package__).joinpath("fixtures", f"{FIXTURE_VERSION}.txt").read_text(
    encoding="utf-8"
).strip()
INSTRUCTIONS = (
    "Summarize the supplied company in exactly one sentence using only "
    "the source. Mention its industrial sensors and monitoring software. "
    "Do not invent customers, semiconductor capabilities, or financial results."
)
PROMPT = f"{INSTRUCTIONS}\n\nSource:\n{SOURCE}"


@dataclass(frozen=True)
class Summary:
    """Summary text and any usage or cost reported by the runtime."""

    text: str
    usage: dict[str, int] = field(default_factory=dict)
    cost_usd: float | None = None


class Summarizer(Protocol):
    async def summarize(self) -> Summary: ...


class ControlledFailure(RuntimeError):
    """A deliberate application error before any paid model request."""
