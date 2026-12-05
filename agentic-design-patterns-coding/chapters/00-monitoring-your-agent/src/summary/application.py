"""The use case depends on a port, not a provider SDK."""
from .domain import ControlledFailure, Summarizer, Summary

async def summarize_company(adapter: Summarizer, fail: bool = False) -> Summary:
    if fail:
        raise ControlledFailure("Intentional Chapter 00 application failure")
    result = await adapter.summarize()
    if not result.text.strip():
        raise ValueError("The runtime returned no summary")
    return result
