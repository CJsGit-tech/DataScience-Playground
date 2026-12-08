"""Isolated PostgreSQL checks for the run-scoped BI dashboard snapshot."""

from datetime import datetime, timezone
import unittest
from uuid import uuid4

from application.dashboard.data import snapshot
from application.factory_simulation.events import temperature_events
from application.factory_simulation.postgres import initialize, ingest, query
from application.factory_simulation.quality_stream import FactoryStream


class LiveSnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        initialize()

    def test_latest_run_scope_complete_hold_counts_and_bounded_history(self):
        device = "dashboard-" + uuid4().hex
        try:
            old_stream = FactoryStream(test_every=1, order_step=1, order_every=100, materials=True)
            old_readings = list(temperature_events(seed=uuid4().int,
                start=datetime(2025, 1, 1, tzinfo=timezone.utc), count=3,
                fault_after=2, fault_duration=10))
            for reading in old_readings:
                reading["device_id"] = device
            old_records = [event for reading in old_readings for event in old_stream.events(reading)]
            ingest(old_records)
            stream = FactoryStream(test_every=10000, order_step=1, order_every=1, materials=True)
            readings = list(temperature_events(seed=uuid4().int,
                start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=75))
            for reading in readings:
                reading["device_id"] = device
            records = [event for reading in readings for event in stream.events(reading)]
            ingest(records)
            data = snapshot(device)
            self.assertEqual(data["scope"]["source_run_id"], readings[-1]["run_id"])
            self.assertEqual(data["scope"]["sample_count"], 60)
            self.assertEqual([row["event"]["sequence"] for row in data["recent"]], list(range(74, 14, -1)))
            self.assertEqual(data["order_status_counts"], {"held": 73, "running": 1, "queued": 1})
            self.assertEqual(len(data["orders"]), 12)
            self.assertEqual(len(data["held_orders"]), 5)
            first_order = next(event for event in records if event.get("status") == "queued")
            self.assertEqual(data["held_orders"][0]["event"]["order_id"], first_order["order_id"])
            self.assertNotIn(first_order["order_id"], {row["event"]["order_id"] for row in data["orders"]})
            self.assertIsNone(data["latest_test"])
            self.assertEqual(data["tests"], [])
            old_ids = {event["event_id"] for event in old_records}
            for key in ("recent", "orders", "order_events", "held_orders", "materials", "issue_events"):
                self.assertTrue(all(row["event"]["event_id"] not in old_ids for row in data[key]))
            self.assertLessEqual(len(data["issue_events"]), 8)
            self.assertLessEqual(len(data["materials"]), 12)
            totals = {row["movement"]: row["quantity"] for row in data["movement_totals"]}
            self.assertEqual(totals, {"replenishment": 600, "issue": 600})
            self.assertEqual(sum(row["event_count"] for row in data["movement_totals"]), 120)
        finally:
            query(f"BEGIN; DELETE FROM public.factory_current_state WHERE device_id = '{device}'; DELETE FROM public.factory_events WHERE device_id = '{device}'; COMMIT;")

    def test_empty_station_snapshot(self):
        data = snapshot("dashboard-empty-" + uuid4().hex)
        self.assertIsNone(data["current"])
        self.assertIsNone(data["scope"]["source_run_id"])
        self.assertEqual(data["scope"]["sample_count"], 0)
        self.assertEqual(data["order_status_counts"], {})
        for key in ("recent", "orders", "held_orders", "issue_events", "movement_totals"):
            self.assertEqual(data[key], [])
