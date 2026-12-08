"""Paced event delivery controlled by line-based stdin commands."""

from collections.abc import Callable, Iterable
from queue import Empty, Queue
import sys
from threading import Thread
import time


def read_commands(commands: Queue) -> None:
    """Read on a daemon thread so waiting for input never blocks publishing."""
    for line in sys.stdin:
        commands.put(line.strip().lower())
    commands.put("stop")


def publish(
    events: Iterable[dict], *, interval: float, emit: Callable[[dict], None],
    commands: Queue, status: Callable[[str], None], limit: int | None = None,
) -> int:
    """Deliver events with an interruptible delay after each completed write.

    Pause freezes generation and preserves the remaining wait. A write already
    in progress finishes before commands are acknowledged. EOF is sent as stop
    by read_commands. No catch-up events are emitted on resume.
    """
    iterator = iter(events)
    delivered = 0
    paused = False
    remaining = 0.0
    deadline = time.monotonic()
    while limit is None or delivered < limit:
        timeout = None if paused else max(0.0, deadline - time.monotonic())
        try:
            command = commands.get(timeout=timeout)
        except Empty:
            try:
                event = next(iterator)
            except StopIteration:
                break
            emit(event)
            delivered += 1
            deadline = time.monotonic() + interval
            continue
        if command == "stop":
            status("Stopped")
            return delivered
        if command == "pause":
            if not paused:
                remaining = max(0.0, deadline - time.monotonic())
                paused = True
            status("Paused")
        elif command == "resume":
            if paused:
                deadline = time.monotonic() + remaining
                paused = False
            status("Resumed")
        else:
            status("Commands: pause, resume, stop")
    status("Completed")
    return delivered


def start_command_reader() -> Queue:
    commands = Queue()
    Thread(target=read_commands, args=(commands,), daemon=True).start()
    return commands
