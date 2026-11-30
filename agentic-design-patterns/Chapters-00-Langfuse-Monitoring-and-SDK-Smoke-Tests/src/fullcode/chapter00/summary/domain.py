"""The fixed synthetic task and the result contract. No SDK imports."""
from dataclasses import dataclass, field
from typing import Protocol

FIXTURE_VERSION = "aster-v1"
SOURCE = ("Aster Devices is a fictional industrial sensor supplier. It offers "
          "temperature sensors and a fleet-monitoring application. Its product "
          "sheet names no customers and makes no claim about semiconductor production.")
INSTRUCTIONS = ("Summarize the supplied company in exactly one sentence using only "
                "the source. Mention its industrial sensors and monitoring software. "
                "Do not invent customers, semiconductor capabilities, or financial results.")
PROMPT = f"{INSTRUCTIONS}\n\nSource:\n{SOURCE}"

@dataclass(frozen=True)
class Summary:
    text: str
    usage: dict[str, int] = field(default_factory=dict)
    cost_usd: float | None = None

class Summarizer(Protocol):
    async def summarize(self) -> Summary: ...

class ControlledFailure(RuntimeError):
    """A deliberate application error before any paid model request."""
