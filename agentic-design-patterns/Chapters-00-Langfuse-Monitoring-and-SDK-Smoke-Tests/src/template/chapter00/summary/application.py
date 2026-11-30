"""Run the summary task through any adapter that follows Summarizer."""

from .domain import ControlledFailure, Summarizer, Summary

async def summarize_company(
    adapter: Summarizer, fail: bool = False) -> Summary:

    # Stop here for the failure exercise, before calling the model.
    if fail:
        raise ControlledFailure("Intentional Chapter 00 application failure")

    result = await adapter.summarize()

    # Reject an empty answer, but this does not check whether its facts are true.
    if not result.text.strip():
        raise ValueError("The runtime returned no summary")

    return result