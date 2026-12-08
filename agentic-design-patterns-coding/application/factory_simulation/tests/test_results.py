"""Operational test scheduling, threshold and validation contracts."""

from datetime import datetime, timezone
import unittest

from application.factory_simulation.events import temperature_events
from application.factory_simulation.postgres import validate_event
from application.factory_simulation.test_results import reading_events


class OperationalResultsTests(unittest.TestCase):
    def test_scheduled_results_follow_fault_and_recovery(self):
        readings = list(temperature_events(seed=42, start=datetime(2026, 1, 1, tzinfo=timezone.utc),
            count=7, fault_after=2, fault_duration=2, fault_interval=2))
        records = [record for reading in readings for record in reading_events(reading, test_every=1)]
        results = records[1::2]
        self.assertEqual([event["result"] for event in results], ["pass", "pass", "fail", "fail", "pass", "pass", "fail"])
        self.assertEqual(len({event["event_id"] for event in records}), 14)
        for reading, result in zip(readings, results):
            validate_event(result)
            self.assertEqual(result["reading_event_id"], reading["event_id"])
            self.assertNotEqual(reading["run_id"], result["run_id"])
            self.assertEqual(reading_events(reading, test_every=1)[1], result)
        self.assertEqual([len(reading_events(r, test_every=3)) for r in readings], [1, 1, 2, 1, 1, 2, 1])

    def test_threshold_and_contradictory_result(self):
        reading = next(temperature_events(seed=42, start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=1))
        result = reading_events(reading | {"value": 45.0}, test_every=1)[1]
        self.assertEqual(result["result"], "fail")
        with self.assertRaises(ValueError):
            validate_event(result | {"result": "pass"})
        self.assertEqual(reading_events(reading, test_every=0), [reading])
