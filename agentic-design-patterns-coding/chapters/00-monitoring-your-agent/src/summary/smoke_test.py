"""Run the company-summary smoke test and confirm its trace receipt."""
import asyncio
import sys
import uuid

from .config import Settings
from .application import summarize_company
from .domain import FIXTURE_VERSION, PROMPT
from .telemetry import client, versions, wait_for_trace


def adapter_for(settings: Settings):
    if settings.runtime == "langgraph":
        from .adapters.langgraph_runtime import LangGraphSummarizer
        return LangGraphSummarizer(settings.model)
    if settings.runtime == "openai":
        from .adapters.openai_runtime import OpenAIAgentsSummarizer
        return OpenAIAgentsSummarizer(settings.model)
    from .adapters.claude_runtime import ClaudeSummarizer
    return ClaudeSummarizer(settings.model)


def run(runtime: str, *, fail: bool = False) -> int:
    settings = Settings.load(runtime, live=not fail)
    lf = client()
    runtime_observation = f"{settings.runtime}.runtime-call"
    result = None
    run_error = None
    try:
        with lf.start_as_current_observation(
            name="chapter00.summary",
            as_type="span",
            input=PROMPT,
            metadata={
                "run_id": str(uuid.uuid4()),
                "runtime": settings.runtime,
                "model": settings.model,
                "fixture_version": FIXTURE_VERSION,
                "versions": versions(),
                "environment": "chapter00-local",
            },
        ) as span:
            trace_id = lf.get_current_trace_id()
            with lf.start_as_current_observation(
                name=runtime_observation,
                as_type="generation",
                model=settings.model,
                input=PROMPT,
            ) as generation:
                try:
                    result = asyncio.run(asyncio.wait_for(
                        summarize_company(None if fail else adapter_for(settings), fail),
                        timeout=settings.timeout,
                    ))
                except Exception as exc:
                    # Raw provider errors can include request headers or payloads.
                    run_error = type(exc).__name__
                    generation.update(level="ERROR", status_message=run_error)
                else:
                    generation.update(
                        output=result.text,
                        usage_details=result.usage or None,
                        cost_details={"total": result.cost_usd} if result.cost_usd is not None else None,
                    )
            if run_error:
                span.update(level="ERROR", status_message=run_error)
            else:
                span.update(output=result.text)

        if run_error:
            print(f"Smoke test failed ({run_error}).", file=sys.stderr)
        else:
            print(f"Summary: {result.text}")
        if not trace_id:
            print("Error: Langfuse did not assign a trace ID.", file=sys.stderr)
            return 2

        print(f"Trace ID: {trace_id}", flush=True)
        print(f"Waiting up to {settings.trace_timeout:g}s for Langfuse to store the trace...", flush=True)
        lf.flush()
        try:
            wait_for_trace(lf, trace_id, runtime_observation, settings.trace_timeout)
        except TimeoutError as exc:
            print(f"Error: {exc} Check the Langfuse project keys and worker.", file=sys.stderr)
            return 2

        print("Trace stored in Langfuse.")
        try:
            dashboard_url = lf.get_trace_url(trace_id=trace_id)
        except Exception:
            dashboard_url = None
        if dashboard_url:
            print(f"Langfuse dashboard: {dashboard_url}")
        else:
            print("Open the Chapter 00 project in Langfuse and search for the trace ID above.")
        return 1 if run_error else 0
    finally:
        lf.shutdown()
