"""Command-line entry point for the monitored company-summary lesson."""
import argparse
import sys

from .summary.config import SettingsError
from .summary.smoke_test import run


def main() -> int:
    parser = argparse.ArgumentParser(description="Chapter 00 monitored SDK summaries")
    commands = parser.add_subparsers(dest="command", required=True)
    smoke = commands.add_parser("run")
    smoke.add_argument("runtime", choices=["langgraph", "openai", "claude"])
    smoke.add_argument("--fail", action="store_true", help="Fail before calling a paid model")
    args = parser.parse_args()
    try:
        return run(args.runtime, fail=args.fail)
    except SettingsError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(
            f"Smoke test could not complete ({type(exc).__name__}). "
            "Check .env settings and service availability.",
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
