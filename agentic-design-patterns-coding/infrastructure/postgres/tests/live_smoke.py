"""Verify repeatable provisioning against the running local PostgreSQL."""

from pathlib import Path
import subprocess
import sys


directory = Path(__file__).resolve().parents[1]
command = [sys.executable, str(directory / "provision.py")]
subprocess.run(command, check=True)
original = (directory / ".env").read_bytes()
subprocess.run(command, check=True)
if (directory / ".env").read_bytes() != original:
    raise SystemExit("Repeated provisioning changed local credentials.")
print("PASS: two provisioning runs authenticated, verified database writes and preserved credentials.")
