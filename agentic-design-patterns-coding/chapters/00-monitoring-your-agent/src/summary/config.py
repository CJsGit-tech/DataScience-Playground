"""Load only this project's .env and validate required names."""
import math
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

CHAPTER_DIR = Path(__file__).resolve().parents[2]
SUPPORTED_RUNTIMES = ("langgraph", "openai", "claude")


class SettingsError(ValueError):
    """A configuration error safe to show without revealing setting values."""


def _read_timeout(name: str, default: str) -> float:
    message = f"{name} must be a positive, finite number of seconds."
    try:
        seconds = float(os.getenv(name, default))
    except ValueError:
        raise SettingsError(message) from None
    if not math.isfinite(seconds) or seconds <= 0:
        raise SettingsError(message)
    return seconds


@dataclass(frozen=True)
class Settings:
    runtime: str
    model: str
    timeout: float
    trace_timeout: float

    @classmethod
    def load(cls, runtime: str, live: bool = True) -> "Settings":
        if runtime not in SUPPORTED_RUNTIMES:
            raise SettingsError(f"Choose a supported runtime ({', '.join(SUPPORTED_RUNTIMES)}).")

        # A run-specific shell override can select a different project or model.
        load_dotenv(CHAPTER_DIR / ".env", override=False)
        if runtime == "claude":
            provider_key_name, model_setting_name = "ANTHROPIC_API_KEY", "CLAUDE_MODEL"
        else:
            provider_key_name, model_setting_name = "OPENAI_API_KEY", "OPENAI_MODEL"

        required = ["LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY", "LANGFUSE_BASE_URL"]
        if live:
            required.extend((provider_key_name, model_setting_name))
        missing = [name for name in required if not os.getenv(name, "").strip()]
        if missing:
            raise SettingsError(
                f"Missing settings: {', '.join(missing)}. Set them in .env or your shell environment."
            )
        timeout = _read_timeout("RUN_TIMEOUT_SECONDS", "90")
        trace_timeout = _read_timeout("TRACE_TIMEOUT_SECONDS", "30")
        model = os.getenv(model_setting_name) or "not-called"
        return cls(runtime, model, timeout, trace_timeout)
