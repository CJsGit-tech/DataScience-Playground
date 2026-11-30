
from dataclasses import dataclass, field
from typing import Protocol

FIXTURE_VERSION = "aster-v1"
SOURCE = (
    "Aster Devices is a fictional industrial sensor supplier. It offers "
    "temperature sensors and a fleet-monitoring application. Its product "
    "sheet names no customers and makes no claim about semiconductor production."
)
INSTRUCTIONS = (
    "Summarize the supplied company in exactly one sentence using only "
    "the source. Mention its industrial sensors and monitoring software. "
    "Do not invent customers, semiconductor capabilities, or financial results."
)
PROMPT = f"{INSTRUCTIONS}\n\nSource:\n{SOURCE}"

# A standard shape for the answer returned by any runtime.
# frozen=True prevents accidental edits after the result is created.
@dataclass(frozen=True)
class Summary:
    # The one-sentence answer from the model.
    text:str
    # Token counts, when the provider reports them; otherwise an empty dictionary.
    usage: dict[str,int] = field(default_factory=dict)
    # Model cost in US dollars, when available.
    cost_usd: float | None = None

# A shared interface: each AI runtime must provide this async method.
class Summarizer(Protocol):
    async def summarize(self) -> Summary: ...

# A named test error for stopping before a model call is made.
class ControlledFailure(RuntimeError):
    """A deliberate application error before any paid model request."""
