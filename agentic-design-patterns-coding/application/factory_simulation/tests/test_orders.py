"""Order lifecycle identity, scheduling and validation contracts."""

from datetime import datetime, timezone
import json
import subprocess
import sys
import unittest

from application.factory_simulation.events import temperature_events
from application.factory_simulation.operational_events import stream_events
from application.factory_simulation.order_changes import order_changes
from application.factory_simulation.postgres import validate_event


class OrderChangesTests(unittest.TestCase):
    def readings(self, count=5):
        return list(temperature_events(seed=42, start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=count))

    def test_lifecycle_replay_and_independent_identities(self):
        readings = self.readings()
        records = [record for reading in readings for record in stream_events(reading, test_every=1, order_step=2)]
        orders = [record for record in records if record["event_type"] == "order_change"]
        self.assertEqual([event["status"] for event in orders], ["queued", "running", "completed"])
        self.assertEqual([event["sequence"] for event in orders], [0, 2, 4])
        self.assertEqual([event["completed_quantity"] for event in orders], [0, 0, 10])
        self.assertEqual(len({event["order_id"] for event in orders}), 1)
        self.assertEqual(len({event["event_id"] for event in records}), 13)
        self.assertNotEqual(orders[0]["order_id"], order_changes(readings[0], order_step=3)[0]["order_id"])
        self.assertEqual(orders, [event for reading in self.readings(8) for event in order_changes(reading, order_step=2)][:3])
        for event in orders:
            validate_event(event)
            self.assertNotIn("unit", event)

    def test_invalid_transition_and_quantities(self):
        reading = self.readings()[0]
        order = order_changes(reading, order_step=2)[0]
        for changes in ({"status": "completed"}, {"quantity": 0}, {"completed_quantity": 1}, {"order_id": "bad"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate_event(order | changes)
        self.assertEqual(order_changes(reading, order_step=0), [])
        with self.assertRaises(ValueError):
            order_changes(reading, order_step=-1)

    def test_cli_composes_all_three_event_types(self):
        result = subprocess.check_output([sys.executable, "-m", "application.factory_simulation", "--count", "5",
                                          "--order-step", "2", "--test-every", "1"], text=True)
        records = [json.loads(line) for line in result.splitlines()]
        self.assertEqual(len(records), 13)
        self.assertEqual([event["status"] for event in records if event["event_type"] == "order_change"],
                         ["queued", "running", "completed"])


    def test_overlapping_orders_cancellation_and_full_return(self):
        events = [event for reading in self.readings(19) for event in order_changes(
            reading, order_step=2, order_every=3, cancel_every=2, return_every=3)]
        grouped = {}
        for event in events:
            validate_event(event)
            grouped.setdefault(event["order_id"], []).append(event)
        timelines = list(grouped.values())
        self.assertEqual([e["status"] for e in timelines[0]], ["queued", "running", "completed"])
        self.assertEqual([e["status"] for e in timelines[1]], ["queued", "cancelled"])
        self.assertEqual([e["status"] for e in timelines[2]], ["queued", "running", "completed", "returned"])
        self.assertEqual([e["sequence"] for e in timelines[2]], [6, 8, 10, 12])
        self.assertEqual(timelines[2][-1]["returned_quantity"], 10)
        self.assertEqual([e["status"] for e in timelines[5]], ["queued", "cancelled"])
        self.assertEqual(len({e["event_id"] for e in events}), len(events))
        self.assertEqual(len({(e["run_id"], e["sequence"]) for e in events}), len(events))
        replay = [event for reading in self.readings(25) for event in order_changes(
            reading, order_step=2, order_every=3, cancel_every=2, return_every=3)]
        self.assertEqual(events, replay[:len(events)])
        with self.assertRaises(ValueError):
            validate_event(timelines[1][-1] | {"previous_status": "completed"})
        with self.assertRaises(ValueError):
            validate_event(timelines[2][-1] | {"returned_quantity": 0})

    def test_cli_interval_and_invalid_configuration(self):
        command = [sys.executable, "-m", "application.factory_simulation"]
        output = subprocess.check_output(command + ["--test-every", "1", "--order-step", "1", "--interval", "0.5",
            "--order-interval", "1.5", "--cancel-every", "2", "--return-every", "1", "--count", "10"], text=True)
        orders = [json.loads(line) for line in output.splitlines() if json.loads(line)["event_type"] == "order_change"]
        self.assertEqual([e["reading_sequence"] for e in orders if e["status"] == "queued"], [0, 3, 6, 9])
        self.assertTrue(any(e["status"] == "returned" for e in orders))
        self.assertTrue(any(e["status"] == "cancelled" for e in orders))
        for options in (["--order-step", "1", "--order-interval", "0.7"], ["--cancel-every", "1"],
                        ["--order-step", "1", "--return-every", "-1"], ["--order-step", "1", "--order-interval", "nan"]):
            with self.subTest(options=options):
                invalid = subprocess.run(command + options, text=True, capture_output=True)
                self.assertEqual(invalid.returncode, 2)
                self.assertEqual(invalid.stdout, "")
