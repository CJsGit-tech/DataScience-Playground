# Factory application

The Chapter 001 factory foundation is runnable. The [simulator](factory_simulation/README.md) emits deterministic temperature readings, order-scoped thermal tests, recurring order changes and material movements. It supports faults/recovery, quality holds, cancellations/returns, paced publishing and pause/resume. PostgreSQL stores event history and independent current state through a local Docker/psql adapter. The [dashboard](dashboard/README.md) provides separate Temperature, Orders and Materials views with hero readouts, threshold/range cues, lifecycle tracks, route-volume columns, and live/stale/unavailable delivery indicators. Current metrics and hold counts are scoped to the latest source run; detailed records remain available in collapsed disclosures. Agent investigation features remain planned.

Start with [standalone monitoring](../monitoring/README.md), the first course item. Langfuse runs independently from its own Compose setup. The factory application will connect to its configured endpoint and project keys rather than import the monitoring exercise.

Lessons [01–15](../chapters/README.md) extend one application. Features own their behavior, adapters and focused tests. Extract shared integrations only when their callers require them.

Use the [complete Chapter 001 walkthrough](../chapters/01-stream-a-fictional-factory/README.md) for provisioning, the combined fault/order/material demonstration, replay and the 48-check verification commands.
