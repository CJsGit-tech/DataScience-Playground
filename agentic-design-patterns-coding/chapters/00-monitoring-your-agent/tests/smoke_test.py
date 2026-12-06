"""Run the company-summary smoke test and confirm its trace receipt."""
import asyncio
import sys
import uuid

from src.summary.application import summarize_company
from src.summary.config import Settings
from src.summary.domain import FIXTURE_VERSION, PROMPT, Summarizer
from src.summary.telemetry import ROOT_OBSERVATION_NAME, create_langfuse_client, sdk_versions, wait_for_trace


def _adapter_for(settings: Settings) -> Summarizer:
    # Import just the selected SDK so each runtime can run on its own.
    if settings.runtime == "langgraph":
        from src.summary.adapters.langgraph_runtime import LangGraphSummarizer
        return LangGraphSummarizer(settings.model)
    if settings.runtime == "openai":
        from src.summary.adapters.openai_runtime import OpenAIAgentsSummarizer
        return OpenAIAgentsSummarizer(settings.model)
    from src.summary.adapters.claude_runtime import ClaudeSummarizer
    return ClaudeSummarizer(settings.model)


def run(runtime: str, *, fail: bool = False) -> int:
    settings = Settings.load(runtime, live=not fail)
    langfuse = create_langfuse_client()
    child_observation_name = f"{settings.runtime}.runtime-call"
    result = None
    run_error = None
    try:
        with langfuse.start_as_current_observation(
            name=ROOT_OBSERVATION_NAME,
            as_type="span",
            input=PROMPT,
            metadata={
                "run_id": str(uuid.uuid4()),
                "runtime": settings.runtime,
                "model": settings.model,
                "fixture_version": FIXTURE_VERSION,
                "versions": sdk_versions(),
                "environment": "chapter00-local",
            },
        ) as span:
            trace_id = langfuse.get_current_trace_id()
            with langfuse.start_as_current_observation(
                name=child_observation_name,
                as_type="generation",
                model=settings.model,
                input=PROMPT,
            ) as generation:
                try:
                    adapter = None if fail else _adapter_for(settings)
                    result = asyncio.run(
                        asyncio.wait_for(summarize_company(adapter, fail=fail), timeout=settings.timeout)
                    )
                except Exception as exc:
                    # Raw provider errors can include request headers or payloads.
                    run_error = type(exc).__name__
                    generation.update(level="ERROR", status_message=run_error)
                    span.update(level="ERROR", status_message=run_error)
                else:
                    generation.update(
                        output=result.text,
                        usage_details=result.usage or None,
                        cost_details={"total": result.cost_usd} if result.cost_usd is not None else None,
                    )
                    span.update(output=result.text)

        if result is not None:
            print(f"Summary: {result.text}")
        else:
            print(f"Smoke test failed ({run_error}).", file=sys.stderr)
        if not trace_id:
            print("Error: Langfuse did not assign a trace ID.", file=sys.stderr)
            return 2

        print(f"Trace ID: {trace_id}", flush=True)
        # Export the finished spans before checking whether the worker stored them.
        langfuse.flush()
        print(f"Waiting up to {settings.trace_timeout:g}s for Langfuse to store the trace...", flush=True)
        try:
            wait_for_trace(langfuse, trace_id, child_observation_name, settings.trace_timeout)
        except TimeoutError as exc:
            print(f"Error: {exc} Check the Langfuse project keys and worker.", file=sys.stderr)
            return 2

        print("Trace stored in Langfuse.")
        try:
            dashboard_url = langfuse.get_trace_url(trace_id=trace_id)
        except Exception:
            dashboard_url = None
        if dashboard_url:
            print(f"Langfuse dashboard: {dashboard_url}")
        else:
            print("Open the configured Langfuse project and search for the trace ID above.")
        return 1 if run_error else 0
    finally:
        langfuse.shutdown()
