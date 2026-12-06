"""Command-line entry point for the monitored company-summary lesson."""
import argparse
import sys

from src.summary.config import SUPPORTED_RUNTIMES, SettingsError
from tests.smoke_test import run


def main() -> int:
    parser = argparse.ArgumentParser(description="Chapter 00 monitored SDK summaries")
    commands = parser.add_subparsers(dest="command", required=True)
    smoke = commands.add_parser("run", help="Run a summary and confirm its trace in Langfuse")
    smoke.add_argument("runtime", choices=SUPPORTED_RUNTIMES, help="SDK to use for the summary")
    smoke.add_argument("--fail", action="store_true", help="Trace a controlled failure without a model call")
    arguments = parser.parse_args()
    try:
        return run(arguments.runtime, fail=arguments.fail)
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
