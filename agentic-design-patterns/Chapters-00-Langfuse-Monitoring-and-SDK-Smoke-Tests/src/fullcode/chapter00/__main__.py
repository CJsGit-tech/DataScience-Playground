"""Run from the selected workspace: python -m chapter00 ..."""
import argparse
import asyncio
import json
import platform
import time
import uuid
from dataclasses import asdict
from pathlib import Path
from .config import ROOT, Settings
from .summary.application import summarize_company
from .summary.domain import FIXTURE_VERSION, PROMPT
from .telemetry import client, versions


def adapter_for(settings):
    if settings.runtime == "langgraph":
        from .summary.adapters.langgraph_runtime import LangGraphSummarizer
        return LangGraphSummarizer(settings.model)
    if settings.runtime == "openai":
        from .summary.adapters.openai_runtime import OpenAIAgentsSummarizer
        return OpenAIAgentsSummarizer(settings.model)
    from .summary.adapters.claude_runtime import ClaudeSummarizer
    return ClaudeSummarizer(settings.model)


def run(args):
    settings = Settings.load(args.runtime, live=not args.fail)
    lf = client()
    run_id = str(uuid.uuid4())
    record = {"run_id": run_id, "runtime": args.runtime, "model": settings.model,
              "fixture_version": FIXTURE_VERSION, "versions": versions(),
              "python": platform.python_version(), "environment": "chapter00-local",
              "controlled_failure": args.fail, "trace_received": "unverified",
              "quality_review": "pending", "status": "failed"}
    started = time.perf_counter()
    try:
        with lf.start_as_current_observation(name="chapter00.summary", as_type="span",
                input=PROMPT, metadata={k: record[k] for k in (
                    "run_id", "runtime", "model", "fixture_version", "versions", "environment")}) as span:
            record["trace_id"] = lf.get_current_trace_id()
            try:
                # This observation wraps the entire SDK call, not individual provider requests.
                with lf.start_as_current_observation(name=f"{args.runtime}.runtime-call",
                        as_type="generation", model=settings.model, input=PROMPT,
                        metadata={"scope": "SDK call aggregate; internal spans not captured"}) as generation:
                    try:
                        result = asyncio.run(asyncio.wait_for(
                            summarize_company(None if args.fail else adapter_for(settings), args.fail),
                            timeout=settings.timeout))
                        generation.update(output=result.text, usage_details=result.usage or None,
                            cost_details={"total": result.cost_usd} if result.cost_usd is not None else None)
                    except Exception as exc:
                        generation.update(level="ERROR", status_message=type(exc).__name__)
                        # Do not send raw provider errors (they may contain headers or payloads).
                        record["error_type"] = type(exc).__name__
                if "error_type" in record:
                    span.update(level="ERROR", status_message=record["error_type"])
                else:
                    span.update(output=result.text)
                    record.update(status="completed", result=asdict(result))
            except Exception as exc:
                record["error_type"] = type(exc).__name__
                span.update(level="ERROR", status_message=type(exc).__name__)
    finally:
        try:
            lf.flush()
            record["export"] = "flush_returned; receipt unverified"
        except Exception as exc:
            record["export"] = "flush_failed:" + type(exc).__name__
        try:
            record["trace_url"] = lf.get_trace_url(trace_id=record.get("trace_id"))
        except Exception:
            record["trace_url"] = None  # Locate by trace ID in the project instead.
        lf.shutdown()
    record["elapsed_seconds"] = round(time.perf_counter() - started, 3)
    output = ROOT / "evidence"
    output.mkdir(exist_ok=True)
    path = output / f"{run_id}.json"
    path.write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record, indent=2))
    print(f"Evidence: {path}")
    return 0 if record["status"] == "completed" else 1


def verify(args):
    Settings.load("langgraph", live=False)
    path = Path(args.evidence).resolve()
    if path.parent != (ROOT / "evidence").resolve():
        raise ValueError("Choose a JSON record inside this workspace's evidence folder")
    record = json.loads(path.read_text())
    lf = client()
    try:
        # Authenticated readback proves storage; allow time for worker ingestion.
        observations = lf.api.observations.get_many(
            trace_id=record["trace_id"], fields="core,basic", limit=100)
        rows = observations.data or []
        names = {row.name for row in rows}
        required = {"chapter00.summary", f"{record['runtime']}.runtime-call"}
        if not required.issubset(names):
            print("Receipt incomplete. Wait for both observations and retry.")
            return 2
        record["trace_received"] = "confirmed"
        record["stored_observation_count"] = len(rows)
        record["quality_review"] = "pending; inspect answer and span tree in Langfuse"
        path.write_text(json.dumps(record, indent=2) + "\n")
        print("Trace received. Inspect exactly one root and one runtime-call observation:")
        print(record.get("trace_url"))
        return 0
    except Exception as exc:
        print("Receipt remains unverified: " + type(exc).__name__ + ". Check project keys, endpoint and worker; retry after ingestion.")
        return 2
    finally:
        lf.shutdown()


def main():
    parser = argparse.ArgumentParser(description="Chapter 00 monitored SDK summaries")
    commands = parser.add_subparsers(dest="command", required=True)
    smoke = commands.add_parser("run")
    smoke.add_argument("runtime", choices=["langgraph", "openai", "claude"])
    smoke.add_argument("--fail", action="store_true", help="Fail before calling a paid model")
    receipt = commands.add_parser("verify")
    receipt.add_argument("evidence", help="Path to evidence/<run-id>.json")
    args = parser.parse_args()
    try:
        return run(args) if args.command == "run" else verify(args)
    except Exception as exc:
        print(f"Setup failed ({type(exc).__name__}). Check .env names, dependencies and service availability.")
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
