"""Real PostgreSQL rejection of stale/unrelated quality evidence and unsafe dispatch."""

from datetime import datetime, timezone
import json
import unittest
from uuid import uuid4

from application.factory_simulation.events import temperature_events
from application.factory_simulation.material_movements import material_movements
from application.factory_simulation.postgres import initialize, ingest, query
from application.factory_simulation.quality_stream import FactoryStream


class LiveQualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        initialize()

    def setUp(self):
        self.device = "quality-" + uuid4().hex
        self.readings = list(temperature_events(seed=uuid4().int, start=datetime(2026, 1, 1, tzinfo=timezone.utc),
                            count=7, fault_after=2, fault_duration=3, fault_interval=100))
        for reading in self.readings:
            reading["device_id"] = self.device
        self.factory = FactoryStream(test_every=1, order_step=1, order_every=100, materials=True)

    def tearDown(self):
        query(f"BEGIN; DELETE FROM public.factory_current_state WHERE device_id = '{self.device}'; DELETE FROM public.factory_events WHERE device_id = '{self.device}'; COMMIT;")

    def test_failed_order_is_held_then_own_passing_retest_completes_and_replays(self):
        before = [event for reading in self.readings[:5] for event in self.factory.events(reading)]
        self.assertEqual(ingest(before)["inserted"], len(before))
        held = next(e for e in before if e.get("status") == "held")
        self.assertEqual(query(f"SELECT e.payload->>'status' FROM public.factory_order_state s JOIN public.factory_events e USING(event_id) WHERE s.order_id = '{held['order_id']}';"), "held")
        self.assertEqual(query(f"SELECT count(*) FROM public.factory_events WHERE device_id = '{self.device}' AND payload->>'movement' IN ('completion','dispatch');"), "0")
        after = [event for reading in self.readings[5:] for event in self.factory.events(reading)]
        self.assertEqual(ingest(after)["inserted"], len(after))
        self.assertEqual(query(f"SELECT e.payload->>'status' FROM public.factory_order_state s JOIN public.factory_events e USING(event_id) WHERE s.order_id = '{held['order_id']}';"), "completed")
        self.assertEqual(ingest(before + after)["duplicates"], len(before + after))

    def test_database_blocks_old_pass_other_order_pass_and_held_dispatch(self):
        records = [event for reading in self.readings[:3] for event in self.factory.events(reading)]
        ingest(records)
        held = next(e for e in records if e.get("status") == "held")
        old_pass = next(e for e in records if e.get("result") == "pass")
        other_pass = old_pass | dict(event_id=str(uuid4()), run_id=str(uuid4()), order_id=str(uuid4()), lot_id=str(uuid4()))
        ingest([other_pass])
        for evidence in (old_pass["event_id"], other_pass["event_id"]):
            forged = held | dict(event_id=str(uuid4()), sequence=held["sequence"] + 1,
                                 previous_status="running", status="completed", completed_quantity=10,
                                 quality_test_id=evidence)
            with self.subTest(evidence=evidence), self.assertRaises(RuntimeError):
                ingest([self.readings[3], forged])
        self.assertEqual(query(f"SELECT count(*) FROM public.factory_events WHERE event_id = '{self.readings[3]['event_id']}';"), "0")
        forged_source = held | dict(status="completed")
        dispatch = next(e for e in material_movements(forged_source) if e["movement"] == "dispatch")
        with self.assertRaises(RuntimeError):
            ingest([dispatch])

    def test_combined_order_material_history_links_and_replay(self):
        """Audit all four event types together through the gated runtime path."""
        readings = list(temperature_events(
            seed=uuid4().int, start=datetime(2026, 1, 1, tzinfo=timezone.utc),
            count=19, fault_after=2, fault_duration=3, fault_interval=100))
        for reading in readings:
            reading["device_id"] = self.device
        factory = FactoryStream(test_every=1, order_step=1, order_every=3,
                                cancel_every=2, return_every=3, materials=True)
        records = [event for reading in readings for event in factory.events(reading)]
        by_id = {event["event_id"]: event for event in records}
        self.assertEqual(len(by_id), len(records))
        self.assertEqual({event["event_type"] for event in records},
                         {"temperature_reading", "test_result", "order_change", "material_movement"})
        placements = [event for event in records if event.get("previous_status") is None
                      and event.get("status") == "queued"]
        final_states = {}
        balances = {}
        for event in records:
            if "reading_event_id" in event:
                reading = by_id[event["reading_event_id"]]
                self.assertEqual(reading["event_type"], "temperature_reading")
                self.assertEqual(reading["occurred_at"], event["occurred_at"])
            if event["event_type"] == "order_change":
                final_states[event["order_id"]] = event
                if event["status"] == "completed":
                    evidence = by_id[event["quality_test_id"]]
                    self.assertEqual(evidence["result"], "pass")
                    self.assertEqual((evidence["order_id"], evidence["lot_id"]),
                                     (event["order_id"], event["lot_id"]))
            if event["event_type"] == "material_movement":
                source = by_id[event["order_event_id"]]
                self.assertEqual((event["order_id"], event["lot_id"]),
                                 (source["order_id"], source["lot_id"]))
                balance = balances.setdefault(event["lot_id"], {"warehouse": 10})
                origin, destination = event["from_location"], event["to_location"]
                balance[origin] = balance.get(origin, 0) - event["quantity"]
                balance[destination] = balance.get(destination, 0) + event["quantity"]
                self.assertGreaterEqual(min(balance.values()), 0)
                self.assertEqual(sum(balance.values()), 10)
        self.assertEqual([final_states[event["order_id"]]["status"] for event in placements[:3]],
                         ["completed", "cancelled", "returned"])
        first_path = [event["status"] for event in records
                      if event["event_type"] == "order_change"
                      and event["order_id"] == placements[0]["order_id"]]
        self.assertEqual(first_path, ["queued", "running", "held", "running", "completed"])

        self.assertEqual(ingest(records)["inserted"], len(records))
        history_sql = f"SELECT json_object_agg(event_id, json_build_object('event', payload, 'received_at', received_at)) FROM public.factory_events WHERE device_id = '{self.device}';"
        history = json.loads(query(history_sql))
        self.assertEqual({key: row["event"] for key, row in history.items()}, by_id)
        state_sql = f"SELECT json_object_agg(s.order_id, e.payload) FROM public.factory_order_state s JOIN public.factory_events e USING(event_id) WHERE e.device_id = '{self.device}';"
        self.assertEqual(json.loads(query(state_sql)), final_states)
        self.assertEqual(ingest(records), {"received": len(records), "inserted": 0,
                                         "duplicates": len(records)})
        self.assertEqual(json.loads(query(history_sql)), history)
        self.assertEqual(json.loads(query(state_sql)), final_states)
