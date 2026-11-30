"""Manual tracing avoids duplicate automatic SDK observations."""
import os
from importlib.metadata import version, PackageNotFoundError
from langfuse import Langfuse

PACKAGES = ["langfuse", "langgraph", "openai-agents", "claude-agent-sdk", "openai"]

def versions() -> dict[str, str]:
    result = {}
    for name in PACKAGES:
        try:
            result[name] = version(name)
        except PackageNotFoundError:
            result[name] = "not-installed"
    return result

def mask(*, data, **kwargs):
    # This course sends a fixed fictional fixture. Also remove known credential values.
    secrets = [v for k, v in os.environ.items()
               if any(word in k for word in ("KEY", "SECRET", "PASSWORD", "TOKEN")) and len(v) >= 8]
    def clean(value):
        if isinstance(value, str):
            for secret in secrets:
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
