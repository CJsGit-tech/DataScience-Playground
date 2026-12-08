"""Generate versioned temperature events without wall-clock dependencies."""

from collections.abc import Iterator
from datetime import datetime, timedelta, timezone
import math
from itertools import count as sequence_numbers
import random
from uuid import NAMESPACE_URL, uuid5


def temperature_events(
    *, seed: int, start: datetime, count: int | None, interval: float = 1.0,
    fault_after: float | None = None,
    fault_duration: float = 5.0, fault_interval: float = 10.0,
) -> Iterator[dict]:
    """Yield JSON-ready events; identical inputs reproduce identities and values.

    Start must include a timezone. Count must be nonnegative (or None for an
    unbounded stream) and interval must
    be finite and at least one microsecond. Scenario time advances independently
    of execution speed; ingestion will record its own receipt time later.
    """
    if start.tzinfo is None or start.utcoffset() is None:
        raise ValueError("start must include a timezone")
    if count is not None and count < 0:
        raise ValueError("count must be nonnegative")
    if not math.isfinite(interval) or interval < 0.000001:
        raise ValueError("interval must be finite and at least 0.000001 seconds")
    if fault_after is not None and (not math.isfinite(fault_after) or fault_after < 0):
        raise ValueError("fault_after must be finite and nonnegative")
    for name, value in (("fault_duration", fault_duration), ("fault_interval", fault_interval)):
        if not math.isfinite(value) or value < 0.000001:
            raise ValueError(f"{name} must be finite and at least 0.000001 seconds")
    onset = timedelta(seconds=fault_after) if fault_after is not None else None
    duration = timedelta(seconds=fault_duration)
    cycle = duration + timedelta(seconds=fault_interval)
    start = start.astimezone(timezone.utc)
    step = timedelta(seconds=interval)
    scenario_id = "rack-temperature-v2"
    if fault_after is not None:
        scenario_id = "rack-overheat-v2"
    # Count is deliberately excluded so a longer replay retains its prefix.
    identity = f"{scenario_id}:{seed}:{start.isoformat()}:{step}"
    if fault_after is not None:
        identity += f":fault_after={float(fault_after):.17g}"
        identity += f":duration={duration}:interval={cycle - duration}"
    run_id = str(uuid5(NAMESPACE_URL, identity))
    noise = random.Random(seed)
    for sequence in sequence_numbers() if count is None else range(count):
        elapsed = sequence * step
        fault_active = onset is not None and elapsed >= onset and (elapsed - onset) % cycle < duration
        fault_offset = 10.0 if fault_active else 0.0
        yield {
            "schema_version": 1,
            "event_id": str(uuid5(NAMESPACE_URL, f"{run_id}:{sequence}")),
            "scenario_id": scenario_id,
            "run_id": run_id,
            "device_id": "rack-test-001",
            "event_type": "temperature_reading",
            "occurred_at": (start + elapsed).isoformat().replace("+00:00", "Z"),
            "sequence": sequence,
            "value": round(35.0 + elapsed.total_seconds() * 0.05 + fault_offset + noise.uniform(-0.1, 0.1), 3),
            "unit": "degC",
            "synthetic": True,
        }
