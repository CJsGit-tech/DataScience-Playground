"""Offline validation checks; no Docker connection is made."""

from datetime import datetime, timezone
import unittest
from unittest.mock import patch

from application.factory_simulation.events import temperature_events
from application.factory_simulation.postgres import ingest


class IngestionValidationTests(unittest.TestCase):
    def test_invalid_events_never_reach_database(self):
        event = next(temperature_events(seed=42, start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=1))
        for changes in ({"unit": "F"}, {"value": float("nan")}, {"sequence": True},
                        {"occurred_at": "2026-01-01T00:00:00"}, {"synthetic": False},
                        {"event_id": "bad-id"}, {"schema_version": 2}, {"extra": "field"}):
            with self.subTest(changes=changes), patch("application.factory_simulation.postgres.query") as query:
                with self.assertRaises(ValueError):
                    ingest([event, event | changes])
                query.assert_not_called()

    def test_empty_and_oversized_batches_do_not_connect(self):
        event = next(temperature_events(seed=42, start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=1))
        with patch("application.factory_simulation.postgres.query") as query:
            self.assertEqual(ingest([]), {"received": 0, "inserted": 0, "duplicates": 0})
            with self.assertRaises(ValueError):
                ingest([event] * 501)
            query.assert_not_called()
