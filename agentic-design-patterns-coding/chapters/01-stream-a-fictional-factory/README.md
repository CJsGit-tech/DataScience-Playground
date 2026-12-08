# Chapter 001 · Stream a fictional factory

Chapter 001 prepares the running data and operator dashboard that later agents will investigate. One fictional rack station publishes temperature readings, thermal tests, recurring order changes and material movements. PostgreSQL stores their history and current state; the dashboard shows last-observed conditions, recent issues and critical warnings.

**Status: complete for Chapter 001.** Streaming, persistence, pause/resume, fault/recovery cycles, quality holds, cancellations/returns and deterministic replay are implemented. The dashboard is read-only. Agent investigations, retrieved procedures and operator-approved actions begin in later chapters.

## Run the complete demonstration

Use Python 3.12 or newer and Docker with Compose. Complete [Lesson 00 monitoring setup](../../monitoring/README.md) so its PostgreSQL service is running. These factory commands run from `agentic-design-patterns-coding/`; Chapter 001 needs no model credentials or frontend packages.

Provision the separate factory database and apply its schema/projections/quality guard:

```sh
python3 infrastructure/postgres/provision.py
python3 -m application.factory_simulation.postgres
```

Start the dashboard in one terminal:

```sh
python3 -m application.dashboard
```

Open [Temperature](http://127.0.0.1:8081/#temperature), [Orders](http://127.0.0.1:8081/#orders) or [Materials](http://127.0.0.1:8081/#materials). In another terminal, start a bounded live demonstration:

```sh
python3 -m application.factory_simulation --live --store --count 180 \
  --interval 1 --test-every 1 --order-step 3 --order-interval 6 \
  --cancel-every 3 --return-every 2 \
  --fault --fault-after 4 --fault-duration 8 --fault-interval 8 --materials
```

The first order starts production at scenario second 3, fails its test and enters Held at second 4, then passes its retest and completes at second 12. Completion and dispatch movements appear only after that pass. Every third placed order cancels before production; every second placed order returns one lifecycle step after actual completion unless cancelled. Wall-clock timing also includes database write latency.

Type `pause`, `resume` or `stop` and press Enter in the publisher terminal. Pause freezes scenario time and generation; the dashboard becomes Stale after five seconds without a new receipt. Resume continues the next sample and restores Live delivery. Stop leaves the stored data available. Ctrl+C stops the dashboard. Without `--count`, live publishing continues until stopped or stdin closes.

See the [simulator guide](../../application/factory_simulation/README.md), [dashboard guide](../../application/dashboard/README.md) and [database provisioning guide](../../infrastructure/postgres/README.md) for individual entry points and configuration.

## Chapter architecture

The runnable path is simulator → validation and ingestion → PostgreSQL → dashboard. The simulator and storage rules make operational outcomes explicit; the dashboard does not invent production state.

```mermaid
flowchart TB
    Scenario["Seeded scenario and reset"]
    Simulator["Fictional factory simulator"]
    Ingest["Event ingestion and validation"]
    State[("PostgreSQL factory database<br/>Event history and current state")]
    Dashboard["Live factory dashboard"]
    Operator["Factory operator"]
    Replay["Deterministic replay"]

    Scenario -->|"Configure repeatable conditions"| Simulator
    Simulator -->|"Publish readings and operational events"| Ingest
    Ingest -->|"Validate and store"| State
    State -->|"Supply current values and timestamps"| Dashboard
    Dashboard -->|"Show changes and stale readings"| Operator
    Scenario -->|"Provide repeatable scenario inputs"| Replay
    Replay -->|"Reproduce event sequence"| Ingest

    classDef client fill:#E8F1FC,stroke:#234A73,color:#142E47
    classDef app fill:#EAF5EA,stroke:#30613B,color:#193D22
    classDef data fill:#FFF2D6,stroke:#8A5A16,color:#4B3010
    classDef events fill:#E4F5F6,stroke:#28636D,color:#123C43
    class Operator,Dashboard client
    class Simulator,Replay app
    class Scenario,State data
    class Ingest events
```

**Color key:** Blue: operator and interface. Green: simulation and replay. Amber: scenario inputs and stored data. Cyan: event ingestion.

The factory uses the existing PostgreSQL service in `monitoring/compose.yaml`, with a separate `factory` database and `factory_app` login. The local adapter runs Docker Compose/psql without publishing a PostgreSQL host port. Factory tables and migrations remain separate from Langfuse tables. The existing `postgres-data` volume provides persistence; retaining the volume is required across restarts.

## Four linked event types

| Event type | Generated data | Links and purpose |
| --- | --- | --- |
| `temperature_reading` | Rack temperature in `degC`, source sample sequence, scenario time | Source event for tests and operational changes |
| `test_result` | Measured value, 45 °C threshold, pass/fail, test ID | `reading_event_id`; with orders enabled, also `order_id` and `lot_id` |
| `order_change` | Queued/running/held/completed/cancelled/returned state, target/completed/returned quantities | Source reading, order and lot IDs, applicable `quality_test_id` |
| `material_movement` | Movement, material ID, quantity in units, source/destination locations | Source reading, source `order_event_id`, order and lot IDs |

All records include schema version, event/scenario/run/device identity, `occurred_at`, `sequence` and `synthetic: true`. Orders omit sensor value/unit fields. For gated orders, `sequence` is the per-order transition ordinal and `reading_sequence` preserves the source sample number. Operational records have their own run identities; follow references to the source reading to identify their sensor run.

`factory_events` stores full payload history and the first `received_at` timestamp. `factory_current_state` projects the latest event per device/type. `factory_order_state` projects each order independently, so overlapping orders retain their own outcomes. Live bundles for one source reading commit atomically. Finite ingestion batches allow at most 500 total records across all four types.

Exact duplicate delivery is a no-op and preserves first receipt time. Conflicting reuse of an event ID or run/sequence aborts the batch. Current state follows scenario time, sequence and event-ID tie-breakers; older history cannot regress it.

## Timing and operational rules

- `--interval` sets source sample spacing in scenario seconds. `--live` adds wall-clock pacing; finite batch mode emits immediately.
- `--test-every N` tests every Nth source reading. Orders require a positive value; each active order gets its own scoped test on that cadence.
- `--order-step N` sets lifecycle spacing in source samples. `--order-interval S` sets placement spacing in scenario seconds and must be a positive whole multiple of `--interval`. The default placement spacing is three lifecycle steps.
- `--cancel-every K` cancels every Kth placed order before production starts, including a queued order on hold. `--return-every R` returns every Rth placed order after completion. Cancellation takes precedence; zero disables either schedule.
- `--fault-after`, `--fault-duration` and `--fault-interval` control initial normal time, fault duration and normal time between faults. Faults add 10 °C; recovery removes that offset while retaining underlying drift and seeded noise.

Each order targets ten synthetic units and owns a dedicated material lot. Queuing replenishes warehouse → station-buffer; starting production issues station-buffer → production. Cancellation releases to warehouse. Completion transfers to finished-goods and dispatches to customer; returns move to returns-quarantine. Resuming a held order never repeats replenishment or issue.

### Quality gate

A thermal test passes below 45 °C and fails at or above it. Failure holds the associated queued/running order and blocks completion, finished-goods transfer and dispatch. A later passing retest for the same order and lot resumes it. Normal temperature alone is insufficient until the next scheduled retest passes. Missing test evidence also holds an order at its completion deadline.

A pass from another order, or an older pass followed by a failure, cannot authorize completion. Both `FactoryStream` and the PostgreSQL insert guard enforce the gated contracts. Completion can occur on the recovery sample if its original deadline has elapsed. Returns are timed from actual completion.

Current contracts use `rack-order-v3`, `rack-order-test-v1` and `rack-material-v2`. Legacy ungated histories remain replayable and are labeled in order detail when present; they do not acquire a quality gate retroactively.

## Review the dashboard

The instrument-sheet design uses a compact command bar, strong readouts, thin rules, monospaced labels and a cobalt accent. Amber/red flags carry text and distinct markers. Desktop and mobile layouts keep source records collapsed until requested.

| View | Last observed or current stored state | Recent window and warnings |
| --- | --- | --- |
| Temperature | Last temperature, distance from the test limit, range strip, peak and over-limit sample count | Threshold chart, latest six scoped tests, issue/recovery log, delivery/thermal/hold warnings |
| Orders | Entire latest run's order total, stacked state composition and counts | Lifecycle tracks from the latest 12 changes, oldest five held orders, expandable order records |
| Materials | Dispatched/finished/returned movement units and movement-event count | Shared-scale route-volume columns, hold/return watch and expandable movement records |

The snapshot selects the sensor run referenced by the current temperature projection. Order status/hold counts cover every order in that run, even those outside the 12-row detail table. Thermal history, recent issues and material volumes use at most 60 source readings by scenario time. A lot can cross several routes; movement volume is not stock on hand or a count of unique produced units.

The dashboard polls once per second. Live means source readings are arriving, not that equipment is safe. Stale means no recent delivery; Unavailable means the snapshot could not be fetched. Last-known values remain visible with a caveat during errors. Duplicate replay does not refresh receipt time. The last test's Pass applies only to its own scope and does not clear other held orders.

![Temperature dashboard with last-observed values after the publisher stops](assets/dashboard-temperature-2026-12-08.jpg)

The screenshot uses synthetic example data from a stopped publisher; it is a documentation snapshot, not a live feed. Full dashboard and verification details are in the [dashboard guide](../../application/dashboard/README.md).

## Replay without duplicate storage

For a finite, reproducible run, keep seed, start, interval and all operational/fault options fixed:

```sh
python3 -m application.factory_simulation --store --seed 42 \
  --start 2026-01-01T00:00:00Z --count 19 --interval 1 \
  --test-every 1 --order-step 1 --order-interval 3 \
  --cancel-every 2 --return-every 3 \
  --fault-after 2 --fault-duration 3 --fault-interval 100 --materials
```

The first run inserts its records if they are absent. Run it again unchanged: inserted must be zero and duplicates must equal received. If an identical capture already exists, the first invocation can already report duplicates. Use a different start for a new run. Batch `--count` limits sensor readings; additional tests, order changes and material movements count toward the 500-record ingestion limit.

A fresh publisher rebuilds in-memory order state from contiguous source sequence zero. Replay does not delete stored history, alter first-receipt times or resume from a database checkpoint. Very old replay remains queryable but may not replace the dashboard's current run.

## Verification and completion

From the course root:

```sh
python3 -m unittest discover -s application/factory_simulation/tests -v
python3 -m unittest discover -s application/factory_simulation/tests -p 'live_*.py' -v
python3 -m unittest discover -s application/dashboard/tests -v
python3 -m unittest discover -s application/dashboard/tests -p 'live_*.py' -v
```

| Suite | Expected checks | What it establishes |
| --- | --- | --- |
| Simulator offline | 28 | Deterministic contracts, timing, fault cycles, lifecycle/quality rules and CLI controls |
| Factory live | 13 | Atomic persistence, replay, identity conflict rollback, gated completion/dispatch and pause/resume |
| Dashboard HTTP/source | 5 | Read-only HTTP behavior, sanitized errors, DOM IDs and device-input validation |
| Dashboard live snapshot | 2 | Latest-run isolation, full hold counts beyond the table window, bounded history/material totals and empty data |
| **Total** | **48** | Chapter 001 automated coverage |

Live suites require Docker/PostgreSQL and use isolated synthetic records that they clean up. They do not leave an ongoing publisher running. See the [simulator test guide](../../application/factory_simulation/tests/README.md) and [dashboard test guide](../../application/dashboard/tests/README.md) for prerequisites and exact coverage.

The 2026-12-08 browser pass checked the redesigned dashboard in its dark scheme at 1440 × 1000 and 390 × 844: all three routes, Back, Refresh, disclosures, thermal/hold warnings, recovery, unavailable/empty states and console health. A mobile material-column overlap was corrected and rechecked. Light scheme, forced colors, reduced motion and a full screen-reader/cross-browser audit remain unverified manually.

PostgreSQL restart survival passed on 2026-12-07 for sensor/test history, current state, original receipt timestamps and duplicate replay. The explicit check below briefly interrupts the PostgreSQL service shared with Langfuse; it is separate from normal test discovery and is not rerun as part of ordinary documentation updates:

```sh
python3 -m application.factory_simulation.tests.restart_storage
```

Completion means the running stream, durable storage, repeatable scenarios and read-only review surface are ready. Agent reasoning and approved operational changes are later work.

## Boundaries and next chapter

This is one synthetic station with a fixed fictional test rule and dedicated lots, not a shared inventory allocator or a physical factory controller. Normal temperature drifts upward at 0.05 °C per scenario second; after roughly 200 seconds it can itself reach the test limit even between fault intervals. Use bounded demonstrations and a fresh scenario start for a new run.

[Chapter 002](../02-investigate-equipment/README.md) adds bounded equipment-history queries and an agent investigation. Retrieval, MCP, approvals/actions, A2A and investigation memory remain in their later lessons. Langfuse continues to be the separate interface for agent observability.

The [Chapter 001 Space README](https://chatgpt.com/space/page_fc9f13b41e7c8191949ff80e6fba6241) and [AIoT with Agents overview](https://chatgpt.com/space/page_6b13ba00ed4c81919296ce373acefe90) provide the shared course account.
