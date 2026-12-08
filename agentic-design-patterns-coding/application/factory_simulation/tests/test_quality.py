"""Failure holds, scoped retests and deterministic quality-gated replay."""

from datetime import datetime, timezone
import unittest

from application.factory_simulation.events import temperature_events
from application.factory_simulation.postgres import validate_event
from application.factory_simulation.quality_stream import FactoryStream


class QualityGateTests(unittest.TestCase):
    def records(self, count=8, test_every=1, **fault):
        stream = FactoryStream(test_every=test_every, order_step=1, order_every=100, return_every=1, materials=True)
        readings = temperature_events(seed=42, start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=count, **fault)
        return [event for reading in readings for event in stream.events(reading)]

    def test_failed_running_order_cannot_complete_or_dispatch_until_retest(self):
        records = self.records(fault_after=2, fault_duration=3, fault_interval=100)
        for event in records:
            validate_event(event)
        orders = [event for event in records if event["event_type"] == "order_change"]
        self.assertEqual([(e["reading_sequence"], e["status"]) for e in orders],
                         [(0, "queued"), (1, "running"), (2, "held"), (5, "running"), (5, "completed"), (6, "returned")])
        by_id = {event["event_id"]: event for event in records}
        complete = next(e for e in orders if e["status"] == "completed")
        evidence = by_id[complete["quality_test_id"]]
        self.assertEqual(evidence["result"], "pass")
        self.assertEqual(evidence["order_id"], complete["order_id"])
        self.assertEqual(evidence["lot_id"], complete["lot_id"])
        dispatch = [e for e in records if e.get("movement") == "dispatch"]
        self.assertEqual([e["occurred_at"] for e in dispatch], [complete["occurred_at"]])
        self.assertEqual(len([e for e in records if e.get("movement") == "issue"]), 1)
        self.assertEqual(records, self.records(count=10, fault_after=2, fault_duration=3, fault_interval=100)[:len(records)])

    def test_recovery_reading_alone_does_not_release_hold(self):
        stream = FactoryStream(test_every=2, order_step=2, order_every=100)
        readings = temperature_events(seed=42, start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=7,
                                      fault_after=3, fault_duration=1, fault_interval=100)
        events = [e for reading in readings for e in stream.events(reading)]
        orders = [e for e in events if e["event_type"] == "order_change"]
        self.assertEqual([(e["reading_sequence"], e["status"]) for e in orders],
                         [(0, "queued"), (2, "running"), (3, "held"), (5, "running"), (5, "completed")])

    def test_missing_tests_block_completion_and_untested_order_does_not_borrow(self):
        stream = FactoryStream(test_every=5, order_step=1, order_every=3)
        readings = temperature_events(seed=42, start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=5)
        records = [e for reading in readings for e in stream.events(reading)]
        completed = [e for e in records if e.get("status") == "completed"]
        self.assertEqual(len(completed), 1)
        self.assertEqual(completed[0]["reading_sequence"], 4)
        tests = [e for e in records if e["event_type"] == "test_result"]
        self.assertEqual(len({e["order_id"] for e in tests}), 2)
        self.assertEqual(len({e["event_id"] for e in tests}), 2)
        with self.assertRaises(ValueError):
            FactoryStream(order_step=1, test_every=0)

    def test_contiguous_input_is_required(self):
        stream = FactoryStream(test_every=1, order_step=1)
        readings = list(temperature_events(seed=42, start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=2))
        with self.assertRaises(ValueError):
            stream.events(readings[1])
