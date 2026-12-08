# Shared integration boundaries

The [local PostgreSQL data adapter](data/README.md) is implemented and shared by factory ingestion and dashboard snapshots. It runs Docker Compose/psql against the provisioned factory database; event rules stay in `factory_simulation/`, and snapshot queries stay in `dashboard/`.

Other shared model, knowledge, approval, protocol, memory, adaptation and skill-runtime integrations remain planned for later chapters. Features own their behavior and focused tests; shared integrations are extracted when multiple callers need the same capability. Start with the [monitoring foundation](../../monitoring/README.md) and [Chapter 001 streaming foundation](../../chapters/01-stream-a-fictional-factory/README.md).
