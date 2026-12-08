# Local factory PostgreSQL

Reuse the PostgreSQL service in `monitoring/compose.yaml` with a separate `factory` database owned by the `factory_app` login. This login has no superuser, database creation, role creation or replication privileges. Factory provisioning does not modify Langfuse tables or its database ownership.

From the course root, with the monitoring PostgreSQL service running:

```sh
python3 infrastructure/postgres/provision.py
```

The script creates local credentials once in `infrastructure/postgres/.env`, with owner-only permissions. This file is ignored by Git. Repeated runs preserve its password and reuse the database. Keep this file when rerunning setup; deleting it generates a new password on the next run. SQL and credentials are sent over stdin and are not printed. A conflicting existing database owner causes provisioning to stop.

The command verifies password authentication over TCP and creates, writes and reads a check table inside a transaction that is rolled back. Expect `password_login` and `write_read_rollback` to report `passed`.

The saved URL uses the `postgres` Docker service hostname. It is for a future application container on the monitoring Compose network; it is not a host-Python connection URL. No host port is exposed in this step. The current local ingestion adapter runs psql inside this container through Docker Compose; a future containerized runtime can use the saved URL directly.

The database shares PostgreSQL's existing named volume. Ordinary container recreation preserves its contents; deleting the volume removes both factory and monitoring database data. Database separation keeps application tables and migrations independent, but does not provide resource isolation or prevent default PostgreSQL PUBLIC connection permissions to other databases.

Event tables and batch ingestion are implemented in [factory simulation](../../application/factory_simulation/README.md). See [verification](tests/README.md).


After provisioning, initialize the factory schema from the course root with publishers stopped:

```sh
python3 -m application.factory_simulation.postgres
```

This applies event history/current state, supported operational event types, the per-order projection and the quality guard. Gated completion requires the latest applicable passing test for the same order and lot; completion/dispatch movements also reference the matching completed order event. PostgreSQL history and projections support the [three-view dashboard](../../application/dashboard/README.md). Schema ownership and rules remain in factory simulation, separate from Langfuse migrations.
