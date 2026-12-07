"""Load only this project's .env and validate required names."""
import math
import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

MONITORING_DIR = Path(__file__).resolve().parents[2]
SUPPORTED_PROVIDERS = ("openai", "anthropic")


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
    provider: str
    model: str
    timeout: float
    trace_timeout: float

    @classmethod
    def load(cls, provider: str | None = None, live: bool = True) -> "Settings":
        # A run-specific shell override can select a different project or model.
        load_dotenv(MONITORING_DIR / ".env", override=False)
        provider = provider if provider is not None else os.getenv("MODEL_PROVIDER", "openai")
        if provider not in SUPPORTED_PROVIDERS:
            raise SettingsError(f"Choose a supported provider ({', '.join(SUPPORTED_PROVIDERS)}).")
        if provider == "anthropic":
            provider_key_name, model_setting_name = "ANTHROPIC_API_KEY", "ANTHROPIC_MODEL"
        else:
            provider_key_name, model_setting_name = "OPENAI_API_KEY", "OPENAI_MODEL"

        required = ["LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY", "LANGFUSE_BASE_URL"]
        if live:
            required.extend((provider_key_name, model_setting_name))
        model = os.getenv(model_setting_name, "").strip()
        if provider == "anthropic" and not model:
            model = os.getenv("CLAUDE_MODEL", "").strip()
        missing = [name for name in required if not (model if name == model_setting_name else os.getenv(name, "").strip())]
        if missing:
            raise SettingsError(
                f"Missing settings: {', '.join(missing)}. Set them in .env or your shell environment."
            )
        timeout = _read_timeout("RUN_TIMEOUT_SECONDS", "90")
        trace_timeout = _read_timeout("TRACE_TIMEOUT_SECONDS", "30")
        # Keep existing local .env files using CLAUDE_MODEL working.
        model = model or "not-called"
        return cls(provider, model, timeout, trace_timeout)
