"""Local factory PostgreSQL access through Docker Compose and psql."""

from pathlib import Path
import re
import subprocess


COURSE_ROOT = Path(__file__).resolve().parents[3]


def query(sql: str, *, timeout: float = 60) -> str:
    """Run SQL as factory_app; credentials and SQL travel only over stdin.

    This checkout-only adapter requires Docker and provisioned local config.
    SQL is trusted application code, not an interface for external user input.
    """
    config = COURSE_ROOT / "infrastructure/postgres/.env"
    match = re.fullmatch(
        r"FACTORY_DATABASE_URL=postgresql://factory_app:([0-9a-f]{64})@postgres:5432/factory\n?",
        config.read_text(),
    )
    if match is None:
        raise ValueError("Invalid local factory database configuration")
    command = [
        "docker", "compose", "-f", str(COURSE_ROOT / "monitoring/compose.yaml"),
        "exec", "-T", "postgres", "sh", "-c",
        'read -r PGPASSWORD; export PGPASSWORD; exec psql -X -q -v ON_ERROR_STOP=1 -h 127.0.0.1 -U factory_app -d factory -At',
    ]
    result = subprocess.run(command, input=match.group(1) + "\n" + sql,
                            text=True, capture_output=True, timeout=timeout)
    if result.returncode:
        raise RuntimeError("Factory database operation failed; transaction rolled back. Check service, schema and event identity conflicts.")
    return result.stdout.strip()
