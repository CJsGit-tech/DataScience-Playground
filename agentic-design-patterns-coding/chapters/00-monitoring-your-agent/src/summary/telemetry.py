"""Set up Langfuse and verify that a summary trace is stored."""
import math
import os
import time
from importlib.metadata import PackageNotFoundError, version

from langfuse import Langfuse

ROOT_OBSERVATION_NAME = "chapter00.summary"
PACKAGES = ["langfuse", "langgraph", "openai-agents", "claude-agent-sdk", "openai"]


def versions() -> dict[str, str]:
    result = {}
    for name in PACKAGES:
        try:
            result[name] = version(name)
        except PackageNotFoundError:
            result[name] = "not-installed"
    return result


def mask(*, data, **_kwargs):
    # This course sends a fixed fictional fixture. Also remove known credential values.
    credential_values = [
        value for name, value in os.environ.items()
        if any(word in name for word in ("KEY", "SECRET", "PASSWORD", "TOKEN")) and len(value) >= 8
    ]

    def clean(value):
        if isinstance(value, str):
            for secret in credential_values:
                value = value.replace(secret, "[REDACTED]")
            return value
        if isinstance(value, dict):
            return {k: clean(v) for k, v in value.items()}
        if isinstance(value, (tuple, list)):
            return [clean(v) for v in value]
        return value

    return clean(data)


def client() -> Langfuse:
    return Langfuse(mask=mask)


def wait_for_trace(
    langfuse: Langfuse, trace_id: str, runtime_observation: str, timeout: float
) -> None:
    """Wait for the root and its SDK call to be readable from storage."""
    deadline = time.monotonic() + timeout
    last_api_error = None
    while (remaining := deadline - time.monotonic()) > 0:
        try:
            observations = langfuse.api.observations.get_many(
                trace_id=trace_id,
                fields="core,basic",
                limit=100,
                request_options={
                    "timeout_in_seconds": min(math.ceil(remaining), 3),
                    "max_retries": 0,
                },
            )
        except Exception as exc:
            last_api_error = type(exc).__name__
        else:
            last_api_error = None
            rows = observations.data or []
            root_ids = {row.id for row in rows if row.name == ROOT_OBSERVATION_NAME}
            if any(
                row.name == runtime_observation and row.parent_observation_id in root_ids
                for row in rows
            ):
                return

        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        time.sleep(min(1, remaining))

    detail = f" Last Langfuse API error: {last_api_error}." if last_api_error else ""
    raise TimeoutError(f"Langfuse did not confirm the trace within {timeout:g}s.{detail}")
