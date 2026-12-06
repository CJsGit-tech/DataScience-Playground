"""Apply the same summary checks to every runtime adapter."""
from .domain import ControlledFailure, Summarizer, Summary


async def summarize_company(adapter: Summarizer | None, fail: bool = False) -> Summary:
    """Allow a controlled failure before a runtime adapter is created."""
    if fail:
        raise ControlledFailure("Intentional Chapter 00 application failure")
    if adapter is None:
        raise ValueError("A runtime adapter is required for a live summary")
    result = await adapter.summarize()
    if not result.text.strip():
        raise ValueError("The runtime returned no summary")
    return result
