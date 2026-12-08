# PostgreSQL provisioning verification

With Docker and the monitoring PostgreSQL service running, execute from the course root:

```sh
python3 infrastructure/postgres/tests/live_smoke.py
```

This is a live integration check, not an offline unit test. It provisions twice, verifies TCP password login and database write/read on each run, and checks that local credentials remain unchanged. The provisioning check rolls back its test table. It creates the factory database and login if absent. Expect a final `PASS` line. No model credentials or additional Python packages are needed.

This does not verify event persistence, application connectivity from the host, restart survival or ingestion; those require the next implementation steps.
