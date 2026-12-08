"""Live PostgreSQL checks; run from the course root as documented."""

from datetime import datetime, timezone
import json
import unittest
from uuid import uuid4

from application.factory_simulation.events import temperature_events
from application.factory_simulation.postgres import ingest, initialize, query
from application.factory_simulation.test_results import reading_events
from application.factory_simulation.operational_events import stream_events


class LiveIngestionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        initialize()
        initialize()

    def setUp(self):
        self.device = "test-" + uuid4().hex
        self.events = list(temperature_events(seed=uuid4().int, start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=4))
        for event in self.events:
            event["device_id"] = self.device

    def tearDown(self):
        # Remove only the unique test device; leave demonstration data intact.
        query(f"BEGIN; DELETE FROM public.factory_current_state WHERE device_id = '{self.device}'; DELETE FROM public.factory_events WHERE device_id = '{self.device}'; COMMIT;")

    def history(self):
        return json.loads(query(f"SELECT coalesce(json_agg(payload ORDER BY sequence), '[]'::json) FROM public.factory_events WHERE device_id = '{self.device}';"))

    def test_replay_keeps_history_and_first_receipt_time(self):
        self.assertEqual(ingest(self.events + self.events), {"received": 8, "inserted": 4, "duplicates": 4})
        receipt = query(f"SELECT received_at FROM public.factory_events WHERE event_id = '{self.events[0]['event_id']}';")
        self.assertEqual(ingest(self.events), {"received": 4, "inserted": 0, "duplicates": 4})
        self.assertEqual(self.history(), self.events)
        self.assertEqual(query(f"SELECT received_at FROM public.factory_events WHERE event_id = '{self.events[0]['event_id']}';"), receipt)

    def test_out_of_order_events_preserve_latest_state(self):
        ingest(list(reversed(self.events)))
        ingest([self.events[0]])
        self.assertEqual(self.history(), self.events)
        self.assertEqual(query(f"SELECT event_id FROM public.factory_current_state WHERE device_id = '{self.device}';"), self.events[-1]["event_id"])

    def test_changed_duplicate_rolls_back_entire_batch(self):
        ingest([self.events[0]])
        with self.assertRaises(RuntimeError):
            ingest([self.events[1], self.events[0] | {"value": 99}])
        self.assertEqual(self.history(), [self.events[0]])
        self.assertEqual(query(f"SELECT event_id FROM public.factory_current_state WHERE device_id = '{self.device}';"), self.events[0]["event_id"])
        with self.assertRaises(RuntimeError):
            ingest([self.events[1], self.events[0] | {"event_id": str(uuid4())}])
        self.assertEqual(self.history(), [self.events[0]])

    def test_event_text_cannot_execute_sql(self):
        event = self.events[0] | {"scenario_id": "quote'; DROP TABLE factory_events; --\n\\q"}
        self.assertEqual(ingest([event])["inserted"], 1)
        self.assertEqual(self.history(), [event])

    def test_operational_events_do_not_replace_temperature_state(self):
        reading = self.events[0] | {"value": 46.0}
        records = reading_events(reading, test_every=1)
        self.assertEqual(ingest(records)["inserted"], 2)
        self.assertEqual(ingest(records)["duplicates"], 2)
        states = json.loads(query(f"SELECT json_object_agg(event_type, event_id) FROM public.factory_current_state WHERE device_id = '{self.device}';"))
        self.assertEqual(states, {"temperature_reading": reading["event_id"], "test_result": records[1]["event_id"]})

    def test_order_history_replay_and_out_of_order_current_state(self):
        records = [event for reading in self.events for event in stream_events(reading, test_every=1, order_step=1, order_every=100)]
        orders = [event for event in records if event["event_type"] == "order_change"]
        self.assertEqual(ingest(reversed(records))["inserted"], 11)
        self.assertEqual(ingest(records)["duplicates"], 11)
        current = query(f"SELECT e.payload->>'status' FROM public.factory_current_state s JOIN public.factory_events e USING(event_id) WHERE s.device_id = '{self.device}' AND s.event_type = 'order_change';")
        self.assertEqual(current, "completed")
        stored = json.loads(query(f"SELECT json_agg(payload ORDER BY sequence) FROM public.factory_events WHERE device_id = '{self.device}' AND event_type = 'order_change';"))
        self.assertEqual(stored, orders)

    def test_recurring_orders_keep_independent_terminal_states(self):
        readings = list(temperature_events(seed=uuid4().int, start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=19))
        for reading in readings:
            reading["device_id"] = self.device
        records = [event for reading in readings for event in stream_events(
            reading, test_every=1, order_step=2, order_every=3, cancel_every=2, return_every=3)]
        orders = [event for event in records if event["event_type"] == "order_change"]
        expected = {}
        for event in orders:
            expected[event["order_id"]] = event["status"]
        self.assertIn("cancelled", expected.values())
        self.assertIn("returned", expected.values())
        self.assertEqual(ingest(reversed(records))["inserted"], len(records))
        statement = f"SELECT json_object_agg(s.order_id, e.payload->>'status') FROM public.factory_order_state s JOIN public.factory_events e USING(event_id) WHERE e.device_id = '{self.device}';"
        self.assertEqual(json.loads(query(statement)), expected)

        self.assertEqual(ingest(records)["duplicates"], len(records))
        self.assertEqual(json.loads(query(statement)), expected)
        with self.assertRaises(RuntimeError):
            ingest([orders[0] | {"quantity": 20}])
        self.assertEqual(json.loads(query(statement)), expected)

    def test_material_history_and_replay(self):
        readings = list(temperature_events(seed=uuid4().int, start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=13))
        for reading in readings:
            reading["device_id"] = self.device
        records = [event for reading in readings for event in stream_events(
            reading, test_every=1, order_step=1, order_every=3, cancel_every=2, return_every=3, materials=True)]
        materials = {event["event_id"]: event for event in records if event["event_type"] == "material_movement"}
        self.assertEqual(ingest(reversed(records))["inserted"], len(records))
        self.assertEqual(ingest(records)["duplicates"], len(records))
        stored = json.loads(query(f"SELECT json_object_agg(event_id, payload) FROM public.factory_events WHERE device_id = '{self.device}' AND event_type = 'material_movement';"))
        self.assertEqual(stored, materials)

    def test_overheat_readings_persist_and_replay(self):
        fault = list(temperature_events(seed=uuid4().int,
            start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=9, fault_after=2))
        for event in fault:
            event["device_id"] = self.device
        self.assertEqual(ingest(fault)["inserted"], 9)
        self.assertEqual(self.history(), fault)
        self.assertLess(fault[1]["value"], 36)
        self.assertGreater(fault[2]["value"], 44)
        self.assertLess(fault[7]["value"], 36)
        self.assertEqual(ingest(fault)["duplicates"], 9)


if __name__ == "__main__":
    unittest.main()
