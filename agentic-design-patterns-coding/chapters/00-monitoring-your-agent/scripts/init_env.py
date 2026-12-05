"""Create a local .env once. Never print its generated secret values."""

import secrets
import os
from pathlib import Path

root = Path(__file__).resolve().parent.parent
# Start with the example settings, which contain GENERATE_LOCALLY placeholders.
text = (root / ".env.example").read_text()

for name in (
    "POSTGRES_PASSWORD",
    "CLICKHOUSE_PASSWORD",
    "REDIS_AUTH",
    "MINIO_ROOT_PASSWORD",
    "NEXTAUTH_SECRET",
    "SALT",
    "ENCRYPTION_KEY",
    "LANGFUSE_INIT_USER_PASSWORD",
):
    # Replace each placeholder with a cryptographically random 32-byte secret.
    text = text.replace(
        f"{name}=GENERATE_LOCALLY",
        f"{name}={secrets.token_hex(32)}",
    )

# Generate project API keys for Langfuse to provision on first launch.
for prefix in ("pk-lf-", "sk-lf-"):
    text = text.replace(prefix + "GENERATE_LOCALLY", prefix + secrets.token_hex(24))

path = root / ".env"

try:
    # Create a new file only. The permission value 0o600 means only you can read or write it.
    file_descriptor = os.open(
        path,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL,
        0o600,
    )
except FileExistsError:
    raise SystemExit(".env already exists; edit it locally. It was not overwritten.")

with os.fdopen(file_descriptor, "w") as env_file:
    env_file.write(text)

print("Created .env with local service secrets. Configure your model provider in your local environment.")
