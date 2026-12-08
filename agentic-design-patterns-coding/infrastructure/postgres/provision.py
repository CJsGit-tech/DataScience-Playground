"""Provision the local factory database in the existing monitoring Postgres."""

import json
import os
from pathlib import Path
import re
import secrets
import subprocess


DIRECTORY = Path(__file__).resolve().parent
COMPOSE = DIRECTORY.parent.parent / "monitoring" / "compose.yaml"
CONFIG = DIRECTORY / ".env"


def load_password() -> str:
    """Create credentials once, preserving them for retries and later runs."""
    try:
        descriptor = os.open(CONFIG, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        pass
    else:
        password = secrets.token_hex(32)
        with os.fdopen(descriptor, "w") as config:
            config.write(f"FACTORY_DATABASE_URL=postgresql://factory_app:{password}@postgres:5432/factory\n")
    contents = CONFIG.read_text()
    match = re.fullmatch(
        r"FACTORY_DATABASE_URL=postgresql://factory_app:([0-9a-f]{64})@postgres:5432/factory\n?",
        contents,
    )
    if match is None:
        raise SystemExit("Factory configuration is invalid; expected the generated local connection URL.")
    return match.group(1)


def run_psql(sql: str, *, password: str | None = None) -> str:
    """Use stdin for SQL and secrets; never expose credentials in arguments."""
    command = ["docker", "compose", "-f", str(COMPOSE), "exec", "-T", "postgres"]
    if password is None:
        command += ["psql", "-X", "-v", "ON_ERROR_STOP=1", "-U", "postgres", "-d", "postgres", "-At"]
        payload = sql
    else:
        # The password is a validated hex value, so shell expansion cannot occur.
        command += ["sh", "-c", 'read -r PGPASSWORD; export PGPASSWORD; exec psql -X -v ON_ERROR_STOP=1 -h 127.0.0.1 -U factory_app -d factory -At']
        payload = password + "\n" + sql
    result = subprocess.run(command, input=payload, text=True, capture_output=True)
    if result.returncode:
        # psql error context may contain secret-bearing SQL. Keep it out of logs.
        raise SystemExit("PostgreSQL provisioning/check failed. Verify Docker, the monitoring Postgres service and local configuration. Credentials were not printed.")
    return result.stdout


def main() -> None:
    password = load_password()
    existing_owner = run_psql("SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = 'factory';").strip()
    if existing_owner and existing_owner != "factory_app":
        raise SystemExit("Existing factory database has a different owner; no changes were made.")
    run_psql(rf"""
SELECT 'CREATE ROLE factory_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION'
WHERE NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'factory_app')
\gexec
ALTER ROLE factory_app WITH LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION PASSWORD '{password}';
SELECT 'CREATE DATABASE factory OWNER factory_app'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'factory')
\gexec
""")
    ownership = run_psql("SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = 'factory';")
    if ownership.strip() != "factory_app":
        raise SystemExit("Existing factory database has a different owner; it was not reassigned.")
    result = run_psql("""
SELECT current_database() || ':' || current_user;
SELECT rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication FROM pg_roles WHERE rolname = current_user;
BEGIN;
CREATE TABLE public.factory_provision_check (value integer);
INSERT INTO public.factory_provision_check VALUES (1);
SELECT 'write-read:' || value FROM public.factory_provision_check;
ROLLBACK;
""", password=password)
    if "factory:factory_app" not in result or "write-read:1" not in result or "f" not in result.splitlines():
        raise SystemExit("Factory database verification returned unexpected results.")
    print(json.dumps({"database": "factory", "user": "factory_app", "password_login": "passed", "write_read_rollback": "passed", "elevated_role_privileges": False}))
    print("Saved local connection configuration in infrastructure/postgres/.env (credentials hidden).")


if __name__ == "__main__":
    main()
