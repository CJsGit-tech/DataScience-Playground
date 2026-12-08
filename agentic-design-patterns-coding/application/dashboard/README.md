# Factory dashboard

A read-only BI dashboard for rack-test-001 with Temperature, Orders and Materials views. Raw event tables are collapsed under **Explore … records**. Entry points: `__main__.py` (HTTP server), `data.py` (snapshot query) and `static/` (native HTML/CSS/JavaScript).

## Layout

A command bar holds the three view links. Every view then answers the same three questions in the same places:

| Question | Where | Temperature | Orders | Materials |
| --- | --- | --- | --- | --- |
| What was last observed? | Freshness banner, hero readout and four tiles | Last temperature with a range strip (window range, last reading and the 45 °C limit on one scale) | Orders in the run with a stacked bar of their states | Units dispatched in the window |
| What happened recently? | Wide panel | Thermal history chart, then a log of the six latest issues | Lifecycle tracks: the 12 latest changes grouped by order, read left to right | Column chart of units per movement, split into supply-to-dispatch and releases-and-returns |
| What needs attention? | Side panel | Warnings, plus the six latest test outcomes as a strip | Quality hold queue | Movement watch |

Flags and log rows carry a text tag naming their evidence (Delivery, Limit, Hold, Retest, Return, Cancel, Normal, Clear). While delivery is Stale or Unavailable, each hero readout shows a "last observed" or "last known" caveat. `dashboard.css` documents the colour tokens; it follows the system light or dark scheme and has forced-colours fallbacks.

## Run

From the course root, with Docker and the provisioned PostgreSQL service running:

```sh
python3 -m application.factory_simulation.postgres
python3 -m application.dashboard
```

Open http://127.0.0.1:8081. In a second terminal, start the publisher:

```sh
python3 -m application.factory_simulation --live --store --interval 1
```

Type `pause` and press Enter. The dashboard retains readings and changes from Live to Stale after five seconds without a new stored event. Type `resume` to restore Live delivery. Type `stop` to stop publishing. Stop the dashboard with Ctrl+C.

Use `python3 -m application.dashboard --port 8082 --stale-after 10` to change the local port or positive stale threshold. The server binds only to 127.0.0.1 and has no write endpoint. This is a local teaching server, not an authenticated production deployment.

## Data and freshness

The snapshot API (`data.py`) reads one SQL statement scoped to the latest simulation run, which is the run of the current temperature reading. Tests, order changes and material movements belong to that run when their `reading_event_id` references one of its source readings. Three scopes apply:

| Scope | Used by |
| --- | --- |
| Entire latest run | Order total, state composition and status tiles, quality-hold tiles, critical strip, hold queue (oldest five), latest tests and test strip (six), order states, changes and lifecycle tracks (12 changes) |
| Displayed window: at most 60 latest source readings by scenario time | Thermal chart, range strip, window peak, readings at or above the limit, readings in window, recent issues, material movement volumes and tiles, and the material table (12) |
| Current state | Last temperature, its margin to the test limit, sequence and delivery freshness |

Material route volumes sum movement units per route in the window. One lot can cross several routes, so they are not stock on hand.

Current temperature and sequence follow the greatest scenario timestamp, sequence and event UUID, matching ingestion rules. Delivery freshness follows the most recent first-receipt timestamp across the run's source readings. Consequently, newly ingested historical data can show live delivery while the current temperature remains unchanged. Exact duplicate replay does not refresh receipt time.

The chart plots the window by scenario time with the 45 °C test limit; readings at or above it are red diamonds, and the line between two such readings is red. The last observed reading is ringed and labelled, and the window peak is labelled. The line and its shaded area break at missing sequence numbers, and an isolated sample is drawn as a dot. A lifecycle track can start mid-lifecycle because only the 12 latest changes are loaded; its dashed first step is the state before the first loaded change. Time labels use the browser timezone; full dates are available in time-element tooltips. The API includes database time so client wall-clock differences do not change freshness classification. The frontend advances the age using a monotonic clock between snapshots.

The page polls one second after each completed request, without overlap. Polling pauses when the page is hidden. Backend query timeout is four seconds, browser request timeout five seconds. Connection errors show Unavailable, retain the last known readings, and retry automatically. Empty history shows No data. If a timestamp cannot be parsed, the page shows Stale rather than Live. Status is textual as well as colored, and each state has its own marker shape; only status changes are announced, not every reading. The status label stays visible at every width.

The local Docker/psql adapter is shared with ingestion in `application/shared/data/local_postgres.py`. The chart window is selected by scenario time; freshness is computed separately from receipt time. Each poll starts a local psql process; connection pooling and push transport can be introduced when application scale requires them.

## Verification

See [dashboard tests](tests/README.md). Browser checks cover desktop and mobile layouts, manual refresh, the Temperature navigation link, live-to-stale-to-live delivery, and connection failure/recovery.

The UI uses native HTML/CSS/JavaScript to keep this Python application free of frontend build dependencies. Later investigation, evidence, approval and action screens remain planned.


## Rack test outcomes

The Temperature view includes the latest operational test result, a visual strip of the six latest tests in the run, and their exact records under Explore event records. The snapshot reads `test_result` events independently from temperature readings, so tests cannot overwrite the temperature state or refresh sensor-delivery status. The latest test and the table follow scenario timestamp, sequence and event ID. The measured value, 45 °C threshold, pass/fail text and test time are shown. First receipt date/time is shown for the latest test, so a stored Pass is not presented as a current safety verdict.

Publish outcomes with `--test-every 3`; the repeating fault scenario can produce failures followed by passing recovered tests. With no tests, the panel says No tests yet. Existing unavailable-data behavior retains last-known results. Thermal test outcomes remain in Temperature; order tables appear in Orders and the movement ledger appears in Materials. Scoped tests show their full order and lot IDs; station-only results explicitly do not authorize completion.


## Orders, cancellations and returns

The Orders view leads with the run-wide order total, a stacked state composition, status tiles, lifecycle tracks for the 12 latest changes and the quality hold queue. Its record tables hold the 12 most recently updated per-order states and the 12 latest lifecycle changes. Cancelled/returned counts above the table apply to that table only; the KPIs cover the entire run. Quantities distinguish target, gross completed and fully returned units. A cancelled order shows zero completed/returned units; a returned order can show ten completed and ten returned units.

Current states come from `factory_order_state`, preserving independent outcomes for overlapping orders. Both tables follow scenario time. Expand an abbreviated order ID to read or copy its full value. Expanded identities and keyboard focus are preserved during polling. With no data, the panel says No orders in this run. The command bar switches between distinct Temperature, Orders and Materials views. Browser history and direct #orders links select the correct view.

```sh
python3 -m application.factory_simulation --live --store --test-every 1 --order-step 2 --order-interval 10 --cancel-every 3 --return-every 2
```

This panel is read-only. Cancellation and return events are scripted by the publisher; there are no action buttons to cancel or return an order manually.


## Separate dashboard views

Open http://127.0.0.1:8081/#orders for order-state composition and lifecycle tracks. Materials has its own route-volume view and source table at #materials; Temperature is available at #temperature. Each navigation entry shows its own content; the heading, document title, current-page indicator and focus update on navigation. Back/forward restores the selected view. The existing #orders-title bookmark resolves to Orders.

The Material movements table shows the latest 12 movements in the displayed window with quantities, locations and scenario time. Expand an ID for the associated lot. These events are an immutable movement history; the dashboard does not infer a stock balance from a truncated window. Refresh and error recovery continue to apply to all three views.

Quality-gated orders show **Held** with zero completed units after a failure. They resume only after a passing retest for their order and lot. Historical ungated states carry a **Legacy ungated** label. Verify the latest test in Temperature and its matching hold/recovery activity in Orders; Materials must contain no completion or dispatch for that order until recovery.
