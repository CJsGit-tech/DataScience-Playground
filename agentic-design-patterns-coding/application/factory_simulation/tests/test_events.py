"""Behavioral contracts for scenario replay and event identity."""

from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from application.factory_simulation.events import temperature_events


class TemperatureEventsTests(unittest.TestCase):
    def events(self, **overrides):
        args = dict(seed=42, start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=5)
        args.update(overrides)
        return list(temperature_events(**args))

    def test_replay_and_longer_run_preserve_prefix(self):
        self.assertEqual(self.events(), self.events())
        self.assertEqual(self.events(), self.events(count=8)[:5])
        self.assertNotEqual(self.events(), self.events(seed=43))

    def test_versioned_replay_fixture(self):
        fixture = Path(__file__).with_name("fixtures") / "rack-temperature-v2.json"
        expected = json.loads(fixture.read_text())
        self.assertEqual(self.events(count=3, interval=2), expected)

    def test_drift_depends_on_elapsed_time_not_sampling_interval(self):
        # Remove sensor noise to isolate the physical warming rate.
        with patch("application.factory_simulation.events.random.Random") as random_source:
            random_source.return_value.uniform.return_value = 0.0
            frequent = self.events(count=11, interval=1)
            sparse = self.events(count=6, interval=2)
            self.assertEqual(frequent[-1]["occurred_at"], sparse[-1]["occurred_at"])
            self.assertEqual(frequent[-1]["value"], 35.5)
            self.assertEqual(sparse[-1]["value"], 35.5)

    def test_identity_timestamps_and_contract(self):
        events = self.events(interval=2)
        self.assertEqual(len({e["event_id"] for e in events}), 5)
        for sequence, event in enumerate(events):
            self.assertEqual(event["sequence"], sequence)
            self.assertEqual(event["unit"], "degC")
            self.assertTrue(event["synthetic"])
            self.assertEqual(event["device_id"], "rack-test-001")
            self.assertEqual(datetime.fromisoformat(event["occurred_at"]),
                             datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=2 * sequence))
        offset_start = datetime.fromisoformat("2026-01-01T08:00:00+08:00")
        self.assertEqual(self.events(), self.events(start=offset_start))

    def test_overheat_starts_at_scenario_time_boundary(self):
        normal = self.events(count=5, interval=2)
        faulty = self.events(count=5, interval=2, fault_after=5)
        self.assertEqual([round(f["value"] - n["value"], 3) for f, n in zip(faulty, normal)],
                         [0, 0, 0, 10, 10])
        self.assertEqual(faulty[0]["scenario_id"], "rack-overheat-v2")
        self.assertNotEqual(faulty[0]["event_id"], normal[0]["event_id"])
        self.assertEqual(faulty, self.events(count=5, interval=2, fault_after=5))
        self.assertEqual(faulty, self.events(count=8, interval=2, fault_after=5)[:5])
        self.assertNotEqual(faulty[0]["run_id"], self.events(fault_after=6)[0]["run_id"])
        self.assertEqual(self.events(fault_after=5), self.events(fault_after=5.0))

    def test_overheat_validation_and_immediate_fault(self):
        self.assertAlmostEqual(self.events(fault_after=0)[0]["value"] - self.events()[0]["value"], 10)
        for fault_after in (-1, float("nan"), float("inf")):
            with self.subTest(fault_after=fault_after), self.assertRaises(ValueError):
                self.events(fault_after=fault_after)

    def test_fault_recovers_and_repeats_at_exact_boundaries(self):
        options = dict(count=12, interval=0.5)
        normal = self.events(**options)
        faulty = self.events(**options, fault_after=1, fault_duration=1, fault_interval=1)
        self.assertEqual([round(f["value"] - n["value"], 3) for f, n in zip(faulty, normal)],
                         [0, 0, 10, 10, 0, 0, 10, 10, 0, 0, 10, 10])
        self.assertNotEqual(faulty[0]["run_id"], self.events(fault_after=1, fault_duration=2)[0]["run_id"])
        self.assertNotEqual(faulty[0]["run_id"], self.events(fault_after=1, fault_interval=2)[0]["run_id"])
        for name in ("fault_duration", "fault_interval"):
            for value in (0, -1, float("nan"), float("inf")):
                with self.subTest(name=name, value=value), self.assertRaises(ValueError):
                    self.events(fault_after=1, **{name: value})

    def test_invalid_inputs_and_empty_run(self):
        self.assertEqual(self.events(count=0), [])
        for overrides in ({"count": -1}, {"interval": 0}, {"interval": float("nan")},
                          {"interval": float("inf")}, {"start": datetime(2026, 1, 1)}):
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                self.events(**overrides)

    def test_cli_emits_json_lines_and_rejects_invalid_interval(self):
        command = [sys.executable, "-m", "application.factory_simulation"]
        result = subprocess.run(command + ["--count", "2"], capture_output=True, text=True, check=True)
        self.assertEqual([json.loads(line) for line in result.stdout.splitlines()], self.events(count=2))
        invalid = subprocess.run(command + ["--interval", "0"], capture_output=True, text=True)
        self.assertEqual(invalid.returncode, 2)
        self.assertEqual(invalid.stdout, "")
        fault = subprocess.run(command + ["--fault", "--fault-after", "1", "--fault-duration", "1",
            "--fault-interval", "1", "--count", "5"], capture_output=True, text=True, check=True)
        self.assertEqual([json.loads(line) for line in fault.stdout.splitlines()],
                         self.events(fault_after=1, fault_duration=1, fault_interval=1))
