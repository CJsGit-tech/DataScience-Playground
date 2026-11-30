"""Load only this project's .env and validate required names."""
import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent

@dataclass(frozen=True)
class Settings:
    runtime: str
    model: str
    timeout: float

    @classmethod
    def load(cls, runtime: str, live: bool = True) -> "Settings":
        load_dotenv(ROOT / ".env", override=False)
        required = ["LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY", "LANGFUSE_BASE_URL"]
        if live:
            required += ["ANTHROPIC_API_KEY", "CLAUDE_MODEL"] if runtime == "claude" else ["OPENAI_API_KEY", "OPENAI_MODEL"]
        missing = [name for name in required if not os.getenv(name, "").strip()]
        if missing:
            raise ValueError("Set these names in .env: " + ", ".join(missing))
        timeout = float(os.getenv("RUN_TIMEOUT_SECONDS", "90"))
        if timeout <= 0:
            raise ValueError("RUN_TIMEOUT_SECONDS must be positive")
        return cls(runtime, os.getenv("CLAUDE_MODEL" if runtime == "claude" else "OPENAI_MODEL", "not-called"), timeout)
