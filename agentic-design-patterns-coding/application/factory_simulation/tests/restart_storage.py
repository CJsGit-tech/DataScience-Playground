"""Explicit local PostgreSQL restart check; never part of automatic discovery."""

from datetime import datetime, timezone
import json
import subprocess
import time
from uuid import uuid4

from application.factory_simulation.events import temperature_events
from application.factory_simulation.postgres import ingest, query
from application.factory_simulation.test_results import reading_events
from application.shared.data.local_postgres import COURSE_ROOT


def main():
    device = "restart-check-" + uuid4().hex
    readings = list(temperature_events(seed=uuid4().int, start=datetime(2026, 1, 1, tzinfo=timezone.utc),
                                      count=5, fault_after=1, fault_duration=2, fault_interval=2))
    for reading in readings:
        reading["device_id"] = device
    records = [event for reading in readings for event in reading_events(reading, test_every=1)]
    statement = f"""
SELECT json_build_object(
 'history', (SELECT json_agg(row_to_json(e) ORDER BY event_id) FROM public.factory_events e WHERE device_id = '{device}'),
 'state', (SELECT json_agg(row_to_json(s) ORDER BY event_type) FROM public.factory_current_state s WHERE device_id = '{device}')
);
"""
    try:
        assert ingest(records)["inserted"] == 10
        before = json.loads(query(statement))
        subprocess.run(["docker", "compose", "-f", str(COURSE_ROOT / "monitoring/compose.yaml"),
                        "restart", "postgres"], check=True, capture_output=True, text=True)
        deadline = time.monotonic() + 30
        while True:
            try:
                after = json.loads(query(statement, timeout=3))
                break
            except (RuntimeError, subprocess.TimeoutExpired):
                if time.monotonic() >= deadline:
                    raise RuntimeError("PostgreSQL did not recover within 30 seconds")
                time.sleep(0.5)
        assert before == after, "History, original receipt timestamps or current state changed across restart"
        assert ingest(records) == {"received": 10, "inserted": 0, "duplicates": 10}
        assert json.loads(query(statement)) == before, "Replay changed persisted records"
        print("PASS: 10 sensor/test records, receipt timestamps and both current states survived PostgreSQL restart; replay added no duplicates.")
    finally:
        query(f"BEGIN; DELETE FROM public.factory_current_state WHERE device_id = '{device}'; DELETE FROM public.factory_events WHERE device_id = '{device}'; COMMIT;")


if __name__ == "__main__":
    main()
