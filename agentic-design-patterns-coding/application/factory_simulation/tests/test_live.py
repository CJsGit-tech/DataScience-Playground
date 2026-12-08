"""Check scheduling with a simulated clock and controls through the real CLI."""

from datetime import datetime, timezone
from queue import Empty, Queue
import subprocess
import sys
from threading import Thread
import unittest
from unittest.mock import patch

from application.factory_simulation.events import temperature_events
from application.factory_simulation.live import publish


class ScheduledCommands:
    def __init__(self, schedule):
        self.now = 0.0
        self.schedule = list(schedule)

    def get(self, timeout):
        if self.schedule and (timeout is None or self.schedule[0][0] <= self.now + timeout):
            self.now, command = self.schedule.pop(0)
            return command
        if timeout is None:
            raise AssertionError("Paused stream has no scheduled command")
        self.now += timeout
        raise Empty


class LivePublishingTests(unittest.TestCase):
    def events(self, count=None):
        return temperature_events(seed=42, start=datetime(2026, 1, 1, tzinfo=timezone.utc), count=count)

    def test_pause_freezes_sequence_and_remaining_wait(self):
        commands = ScheduledCommands([(0.4, "pause"), (3.0, "resume"), (4.0, "stop")])
        delivered, statuses = [], []
        with patch("application.factory_simulation.live.time.monotonic", side_effect=lambda: commands.now):
            count = publish(self.events(), interval=1, emit=lambda event: delivered.append((commands.now, event)),
                            commands=commands, status=statuses.append)
        self.assertEqual(count, 2)
        self.assertEqual([round(t, 3) for t, _ in delivered], [0, 3.6])
        self.assertEqual([event for _, event in delivered], list(self.events(count=2)))
        self.assertEqual(statuses, ["Paused", "Resumed", "Stopped"])

    def test_slow_write_does_not_create_catch_up_burst(self):
        commands = ScheduledCommands([])
        delivered, statuses = [], []

        def emit(event):
            delivered.append(commands.now)
            commands.now += 2

        with patch("application.factory_simulation.live.time.monotonic", side_effect=lambda: commands.now):
            count = publish(self.events(), interval=1, emit=emit, commands=commands,
                            status=statuses.append, limit=3)
        self.assertEqual(count, 3)
        self.assertEqual(delivered, [0, 3, 6])
        self.assertEqual(statuses, ["Completed"])

    def test_stop_before_first_event(self):
        commands = Queue()
        commands.put("stop")
        delivered = []
        self.assertEqual(publish(self.events(), interval=1, emit=delivered.append,
                                 commands=commands, status=lambda _: None), 0)
        self.assertEqual(delivered, [])

    def test_cli_pause_resume_and_stop(self):
        process = subprocess.Popen(
            [sys.executable, "-m", "application.factory_simulation", "--live", "--interval", "0.2"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1,
        )
        output, status = Queue(), Queue()

        def read_lines(stream, destination):
            for line in stream:
                destination.put(line.strip())

        readers = [Thread(target=read_lines, args=(process.stdout, output), daemon=True),
                   Thread(target=read_lines, args=(process.stderr, status), daemon=True)]
        for reader in readers:
            reader.start()

        def command(value):
            process.stdin.write(value + "\n")
            process.stdin.flush()

        try:
            import json

            self.assertIn("Live run starts", status.get(timeout=5))
            self.assertEqual(json.loads(output.get(timeout=5))["sequence"], 0)
            command("pause")
            self.assertEqual(status.get(timeout=5), "Paused")
            # Acknowledged pause lasts longer than a publishing interval.
            with self.assertRaises(Empty):
                output.get(timeout=0.3)
            command("resume")
            self.assertEqual(status.get(timeout=5), "Resumed")
            self.assertEqual(json.loads(output.get(timeout=5))["sequence"], 1)
            command("stop")
            self.assertEqual(status.get(timeout=5), "Stopped")
            self.assertEqual(process.wait(timeout=5), 0)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
            for reader in readers:
                reader.join(timeout=1)
            for stream in (process.stdin, process.stdout, process.stderr):
                stream.close()
