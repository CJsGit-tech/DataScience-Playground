"""Verify that a paused live CLI makes no PostgreSQL writes."""

import json
from queue import Queue
import subprocess
import sys
from threading import Event, Thread
import unittest
from uuid import uuid4

from application.factory_simulation.postgres import initialize, query


class LiveStoredStreamTests(unittest.TestCase):
    def test_pause_and_resume_persist_contiguous_events(self):
        initialize()
        process = subprocess.Popen(
            [sys.executable, "-m", "application.factory_simulation", "--live", "--store",
             "--interval", "0.3", "--seed", str(uuid4().int), "--start", "2020-01-01T00:00:00Z"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1,
        )
        output, statuses = Queue(), Queue()

        def reader(stream, destination):
            for line in stream:
                destination.put(line.strip())

        threads = [Thread(target=reader, args=(process.stdout, output), daemon=True),
                   Thread(target=reader, args=(process.stderr, statuses), daemon=True)]
        for thread in threads:
            thread.start()

        def command(text):
            process.stdin.write(text + "\n")
            process.stdin.flush()

        run_id = None
        try:
            self.assertIn("Live run starts", statuses.get(timeout=10))
            first = json.loads(output.get(timeout=10))
            run_id = first["event"]["run_id"]
            self.assertEqual(first["storage"]["inserted"], 1)
            command("pause")
            self.assertEqual(statuses.get(timeout=10), "Paused")
            before = query(f"SELECT count(*) FROM public.factory_events WHERE run_id = '{run_id}';")
            Event().wait(0.7)
            self.assertEqual(query(f"SELECT count(*) FROM public.factory_events WHERE run_id = '{run_id}';"), before)
            self.assertEqual(before, "1")
            command("resume")
            self.assertEqual(statuses.get(timeout=10), "Resumed")
            second = json.loads(output.get(timeout=10))
            self.assertEqual(second["event"]["sequence"], 1)
            self.assertEqual(second["storage"]["inserted"], 1)
            command("stop")
            self.assertEqual(statuses.get(timeout=10), "Stopped")
            self.assertEqual(process.wait(timeout=10), 0)
            self.assertEqual(query(f"SELECT count(*) FROM public.factory_events WHERE run_id = '{run_id}';"), "2")
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()
            for thread in threads:
                thread.join(timeout=1)
            for stream in (process.stdin, process.stdout, process.stderr):
                stream.close()
            if run_id is not None:
                query(f"BEGIN; DELETE FROM public.factory_current_state WHERE event_id IN (SELECT event_id FROM public.factory_events WHERE run_id = '{run_id}'); DELETE FROM public.factory_events WHERE run_id = '{run_id}'; COMMIT;")


if __name__ == "__main__":
    unittest.main()
