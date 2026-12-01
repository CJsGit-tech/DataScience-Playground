import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

# Go from chapter00/config.py up to the template folder.
ROOT = Path(__file__).resolve().parent.parent

# Keep the loaded settings together and prevent accidental changes.
@dataclass(frozen=True)
class Settings:
    runtime: str
    model: str
    timeout: float

    # Allows us to call Settings.load(...) without creating Settings first.
    @classmethod
    def load(cls, runtime: str, live: bool = True) -> "Settings":
        # Read .env; keep any values already set in the terminal environment.
        load_dotenv(ROOT / ".env", override=False)

        required = [
            "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY", "LANGFUSE_BASE_URL",
        ]

        # Only require provider credentials when making a real model call.
        if live:
            if runtime == "claude":
                required.extend(["ANTHROPIC_API_KEY", "CLAUDE_MODEL"])
            else:
                required.extend(["OPENAI_API_KEY", "OPENAI_MODEL"])

        # Collect missing setting names without revealing secret values.
        missing = []
        for name in required:
            value = os.getenv(name, "")
            if not value.strip():
                missing.append(name)

        if missing:
            raise ValueError("Set these names in .env: " + ", ".join(missing))

        # Environment values are text; convert the timeout into a number.
        timeout = float(os.getenv("RUN_TIMEOUT_SECONDS", "90"))
        if timeout <= 0:
            raise ValueError("RUN_TIMEOUT_SECONDS must be positive")

        if runtime == "claude":
            model = os.getenv("CLAUDE_MODEL", "not-called")
        else:
            model = os.getenv("OPENAI_MODEL", "not-called")

        return cls(runtime=runtime, model=model, timeout=timeout)
