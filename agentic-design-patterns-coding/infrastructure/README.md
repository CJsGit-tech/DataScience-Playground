# Infrastructure

[Factory PostgreSQL provisioning](postgres/README.md) is implemented and reuses the monitoring PostgreSQL service with a separate `factory` database and `factory_app` login. Factory schema, event projections and quality-gate migrations are initialized by `python3 -m application.factory_simulation.postgres` from the course root with publishers stopped. See the [Chapter 001 walkthrough](../chapters/01-stream-a-fictional-factory/README.md).

The existing Langfuse stack stays in `monitoring/compose.yaml`. The current factory runtime uses Docker Compose/psql for local database access and a localhost Python dashboard server. Deployment of shared application services remains future work.
