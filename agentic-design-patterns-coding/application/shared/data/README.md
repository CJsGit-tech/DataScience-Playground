# Factory data adapters

`local_postgres.py` provides the shared local Docker/psql connection used by factory ingestion and dashboard queries. It reads the Git-ignored provisioning configuration, passes credentials over stdin, and accepts only trusted application SQL. Callers can set a query timeout. Event contracts and writes remain with factory simulation; dashboard snapshot queries remain with the dashboard.

This checkout-only adapter requires the existing monitoring PostgreSQL container and Docker access. See [provisioning](../../../infrastructure/postgres/README.md).
