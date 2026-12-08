"""Material provenance, conservation and cancellation/return contracts."""

from collections import defaultdict
from datetime import datetime, timezone
import unittest

from application.factory_simulation.events import temperature_events
from application.factory_simulation.operational_events import stream_events
from application.factory_simulation.postgres import validate_event


class MaterialMovementTests(unittest.TestCase):
    def records(self, count=13):
        return [event for reading in temperature_events(seed=42, start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=count)
                for event in stream_events(reading, test_every=1, order_step=1, order_every=3,
                                           cancel_every=2, return_every=3, materials=True)]

    def test_material_paths_conserve_each_order_lot(self):
        records = self.records()
        by_id = {event["event_id"]: event for event in records}
        self.assertEqual(len(by_id), len(records))
        balances, movements = {}, defaultdict(list)
        for event in records:
            validate_event(event)
            if event["event_type"] != "material_movement":
                continue
            order = by_id[event["order_event_id"]]
            self.assertEqual(order["order_id"], event["order_id"])
            self.assertEqual(order["quantity"], event["quantity"])
            lot = event["lot_id"]
            balance = balances.setdefault(lot, defaultdict(int, warehouse=10))
            balance[event["from_location"]] -= event["quantity"]
            balance[event["to_location"]] += event["quantity"]
            self.assertTrue(all(value >= 0 for value in balance.values()))
            self.assertEqual(sum(balance.values()), 10)
            movements[event["order_id"]].append(event["movement"])
        self.assertIn(["replenishment", "release"], movements.values())
        self.assertIn(["replenishment", "issue", "completion", "dispatch", "return"], movements.values())
        self.assertEqual(records, self.records(17)[:len(records)])

    def test_invalid_material_payloads(self):
        event = next(e for e in self.records() if e["event_type"] == "material_movement")
        for changes in ({"quantity": 0}, {"quantity": True}, {"to_location": "warehouse"},
                        {"unit": "degC"}, {"order_event_id": "invalid"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate_event(event | changes)
        with self.assertRaises(ValueError):
            stream_events({}, test_every=0, order_step=0, materials=True)
