"""Map provider token counts to the categories recorded in Langfuse."""
from typing import Protocol


class TokenTotals(Protocol):
    """Fields required from an SDK usage object by the token-counting helper."""

    input_tokens: int
    output_tokens: int


def openai_token_counts(usage: TokenTotals | None) -> dict[str, int]:
    """Return five non-overlapping Langfuse counts when usage is available."""
    if usage is None:
        return {}

    input_details = getattr(usage, "input_tokens_details", None)
    output_details = getattr(usage, "output_tokens_details", None)
    cached_input = getattr(input_details, "cached_tokens", 0) or 0
    cache_write = getattr(input_details, "cache_write_tokens", 0) or 0
    reasoning = getattr(output_details, "reasoning_tokens", 0) or 0

    # OpenAI includes these subtypes in its input and output counts.
    # Subtract them before sending separate counts to Langfuse.
    return {
        "input": usage.input_tokens - cached_input - cache_write,
        "input_cached_tokens": cached_input,
        "input_cache_write_tokens": cache_write,
        "output": usage.output_tokens - reasoning,
        "output_reasoning_tokens": reasoning,
    }


def claude_token_counts(usage: dict | None) -> dict[str, int]:
    """Preserve Claude's separate cache counts and map input and output names."""
    counts = {
        name: value for name, value in (usage or {}).items()
        if isinstance(value, int) and not isinstance(value, bool)
    }
    # Claude's ordinary input count already excludes cache reads and writes.
    if "input_tokens" in counts:
        counts["input"] = counts.pop("input_tokens")
    if "output_tokens" in counts:
        counts["output"] = counts.pop("output_tokens")
    return counts
