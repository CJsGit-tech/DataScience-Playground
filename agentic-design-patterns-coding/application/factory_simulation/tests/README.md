# Factory simulation checks

From `agentic-design-patterns-coding/`, run:

```sh
python3 -m unittest discover -s application/factory_simulation/tests -v
```

Checks cover repeatable events, stable replay prefixes, unique event IDs, timestamp spacing and timezone normalization, invalid inputs, and the JSON-lines CLI. Additional checks compare warming at equal elapsed times with sensor noise disabled and verify complete output against `fixtures/rack-temperature-v2.json` (seed 42, UTC start 2026-01-01, three readings spaced two seconds apart). The fixture pins IDs, timestamps, values and the event contract; do not regenerate it automatically when tests fail. Investigate unintended changes or introduce a new scenario version. Ingestion validation also checks malformed events and oversized batches without connecting to Docker. Pacing tests also verify preserved pause duration, stable sequences, no catch-up burst after slow writes, stopping before generation, and real CLI commands. Overheating checks cover repeated recovery boundaries and CLI timing options, onset in scenario time, immediate faults, invalid thresholds, stable prefixes and distinct run identities. Expect twenty-eight passing offline tests. No services, credentials or third-party packages are required.


## Live ingestion checks

Provision the local factory database first, then run from the course root:

```sh
python3 -m unittest discover -s application/factory_simulation/tests -p live_ingestion.py -v
```

Requires Docker and the running provisioned monitoring PostgreSQL service. Expect nine passing tests. They initialize the schema twice, verify complete persisted payloads and unchanged first receipt times after replay, ingest out of order, reject changed duplicates with full batch rollback, and check that SQL-like event text remains literal data. An additional check persists and replays faulty and recovered readings. Each test uses a unique device and cleans up only its own records. Operational checks cover scheduled pass/fail/recovery, threshold validation, separate event identities and independent current-state records. No model credentials are required.

These checks use separate database connections, so committed history is verified across client processes. They do not verify container restart survival, live pacing or dashboard updates.


## Live pause and resume with PostgreSQL

With the same Docker/database prerequisites, run:

```sh
python3 -m unittest discover -s application/factory_simulation/tests -p live_stream.py -v
```

Expect one passing integration test. It starts the real live CLI, observes a committed event, pauses for longer than two publishing intervals, verifies the database row count stays unchanged, resumes to sequence one, and stops with two committed events. It uses a unique seed and an old scenario start, then removes its own run's rows. This avoids advancing an existing newer demonstration state. Run it while other publishers are stopped. This is not a dashboard or restart-survival check.


## Explicit PostgreSQL restart check

Stop other publishers, then run from the course root:

```sh
python3 -m application.factory_simulation.tests.restart_storage
```

This restarts the PostgreSQL container shared with Langfuse, causing a short interruption. It keeps the existing persistent volume. Five sensor events and five test results under a unique test device must retain their full history, receipt timestamps and two current states across restart. Replay must add no duplicates. The test cleans up only its own device. Expect a final PASS line. Docker access and the initialized factory schema are required; this disruptive check is intentionally excluded from automatic discovery.


## Order event coverage

The offline suite also checks queued/running/completed timing, quantities, source references, replay prefixes, distinct identities and CLI composition of sensor/test/order records. The live ingestion suite stores all three types, replays them and delivers them in reverse order to verify current order state remains completed. Legacy fixture checks preserve earlier contracts; gated CLI coverage is described below.


Recurring-order tests cover placement intervals and CLI validation, overlapping lifecycles, cancellation precedence, full-return quantities, distinct identities, stable replay prefixes and per-order terminal states after reverse delivery. The live suite also verifies that conflicting identity payloads cannot mutate projected order state. The per-order projection is backfilled when storage is initialized.


Material checks validate every generated payload, source order references, per-lot quantity conservation/nonnegative locations, cancellation releases, returned-goods quarantine, stable prefixes and invalid payload rejection. Live storage tests compare complete movement payloads after reverse delivery and duplicate replay. No shared-inventory enforcement is implied.


## Quality gate checks

The offline suite covers failed-test holds, cadence-delayed retests, order-scoped tests for overlapping orders, missing evidence, return timing after delayed completion, replay, contiguous input and prevention of repeated material issues on resume.

```sh
python3 -m unittest discover -s application/factory_simulation/tests -p 'live_*.py' -v
```

Expect thirteen live tests in total. The three `live_quality.py` checks verify persisted holds and recovery, duplicate replay, rejection of an older pass or another order's pass, rollback of the whole rejected batch, and rejection of dispatch from a held source event. They use unique devices and clean up their own rows. These checks exercise the new gated contracts; reverse-delivery checks exercise historical versions.


The combined completion audit exercises all four event types through `FactoryStream`, with fault hold/recovery, cancellation and return outcomes in one history. It checks source links, passing quality evidence, nonnegative/conserved material quantities, complete persisted payloads and per-order projections. Replaying the same bundle must preserve both payloads and original receipt timestamps. This isolated audit does not start a live publisher or restart PostgreSQL.
