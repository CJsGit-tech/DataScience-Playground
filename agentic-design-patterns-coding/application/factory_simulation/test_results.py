"""Deterministic operational outcomes derived from scheduled rack readings."""

from uuid import NAMESPACE_URL, uuid5


def reading_events(reading: dict, *, test_every: int) -> list[dict]:
    """Include a thermal result every N readings; zero disables tests.

    The synthetic procedure passes below 45 degC and fails at or above it.
    """
    if type(test_every) is not int or test_every < 0:
        raise ValueError("test_every must be a nonnegative integer")
    if test_every == 0 or (reading["sequence"] + 1) % test_every:
        return [reading]
    run_id = str(uuid5(NAMESPACE_URL, f"rack-thermal-test-v1:{reading['run_id']}:{test_every}"))
    result = reading | {
        "event_id": str(uuid5(NAMESPACE_URL, f"{run_id}:{reading['sequence']}")),
        "run_id": run_id, "scenario_id": "rack-thermal-test-v1",
        "event_type": "test_result", "test_id": "rack-thermal-v1",
        "threshold": 45.0, "result": "pass" if reading["value"] < 45 else "fail",
        "reading_event_id": reading["event_id"],
    }
    return [reading, result]
