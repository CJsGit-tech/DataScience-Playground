"""Local Docker/psql adapter for the first factory persistence checkpoint."""

from collections.abc import Iterable
from datetime import datetime
import json
import math
from pathlib import Path
from uuid import UUID


from application.shared.data.local_postgres import query
from .material_movements import ROUTES
EVENT_FIELDS = {
    "schema_version", "event_id", "scenario_id", "run_id", "device_id",
    "event_type", "occurred_at", "sequence", "value", "unit", "synthetic",
}



def initialize() -> None:
    """Apply the first schema explicitly; do not change schema while ingesting."""
    query(Path(__file__).with_name("schema.sql").read_text())
    query(Path(__file__).with_name("operational_events.sql").read_text())
    query(Path(__file__).with_name("order_states.sql").read_text())
    query(Path(__file__).with_name("quality_gate.sql").read_text())


def validate_event(event: dict) -> None:
    """Reject unsupported or malformed temperature events before database writes."""
    material = event.get("event_type") == "material_movement"
    order = event.get("event_type") == "order_change"
    operational = event.get("event_type") == "test_result"
    expected = EVENT_FIELDS | {"test_id", "threshold", "result", "reading_event_id"} if operational else EVENT_FIELDS
    if order:
        expected = (EVENT_FIELDS - {"value", "unit"}) | {"order_id", "previous_status", "status", "quantity", "completed_quantity", "reading_event_id"}
    if material:
        expected = (EVENT_FIELDS - {"value"}) | {"reading_event_id", "order_id", "order_event_id", "material_id", "lot_id", "movement", "from_location", "to_location", "quantity"}
    gated_order = order and event.get("scenario_id") == "rack-order-v3"
    scoped_test = operational and event.get("scenario_id") == "rack-order-test-v1"
    if scoped_test:
        expected |= {"order_id", "lot_id"}
    if gated_order:
        expected |= {"lot_id", "reading_sequence", "quality_test_id"}
    legacy_order = order and event.get("scenario_id") == "rack-order-v1"
    if order and not legacy_order:
        expected |= {"returned_quantity"}
    if set(event) != expected:
        raise ValueError("Unexpected or missing event fields")
    if type(event["schema_version"]) is not int or event["schema_version"] != 1:
        raise ValueError("Unsupported event schema")
    if event["event_type"] not in ("temperature_reading", "test_result", "order_change", "material_movement") or (not order and not material and event["unit"] != "degC") or event["synthetic"] is not True:
        raise ValueError("Expected synthetic temperature readings in degC")
    for name in ("scenario_id", "device_id"):
        if not isinstance(event[name], str) or not event[name].strip():
            raise ValueError(f"{name} must be a nonempty string")
    for name in ("event_id", "run_id"):
        if not isinstance(event[name], str) or str(UUID(event[name])) != event[name]:
            raise ValueError(f"{name} must be a canonical UUID")
    if type(event["sequence"]) is not int or not 0 <= event["sequence"] <= 2**63 - 1:
        raise ValueError("sequence must be a nonnegative bigint")
    if not order and not material and (type(event["value"]) not in (int, float) or not math.isfinite(event["value"])):
        raise ValueError("value must be a finite number")
    if order:
        transitions = {"queued": None, "running": "queued", "completed": "running"}
        if not legacy_order:
            transitions |= {"cancelled": "queued", "returned": "completed"}
        if gated_order:
            transitions = {"queued": (None, "held"), "running": ("queued", "held"),
                           "held": ("queued", "running"), "completed": ("running",),
                           "cancelled": ("queued", "held"), "returned": ("completed",)}
        else:
            transitions = {key: (value,) for key, value in transitions.items()}
        if not isinstance(event["status"], str) or event["status"] not in transitions or event["previous_status"] not in transitions[event["status"]]:
            raise ValueError("Unsupported order transition")
        if type(event["quantity"]) is not int or event["quantity"] <= 0 or type(event["completed_quantity"]) is not int:
            raise ValueError("Order quantities must be integers with a positive target")
        if event["completed_quantity"] != (event["quantity"] if event["status"] in ("completed", "returned") else 0):
            raise ValueError("Completed quantity contradicts order status")
        if not legacy_order and (type(event["returned_quantity"]) is not int or event["returned_quantity"] != (event["quantity"] if event["status"] == "returned" else 0)):
            raise ValueError("Returned quantity contradicts order status")
        if gated_order:
            if type(event["reading_sequence"]) is not int or event["reading_sequence"] < 0:
                raise ValueError("reading_sequence must be nonnegative")
            if event["quality_test_id"] is not None:
                if not isinstance(event["quality_test_id"], str) or str(UUID(event["quality_test_id"])) != event["quality_test_id"]:
                    raise ValueError("quality_test_id must be a canonical UUID")
            if event["status"] in ("completed", "returned") and event["quality_test_id"] is None:
                raise ValueError("Completion requires passing order-scoped test evidence")
            if not isinstance(event["lot_id"], str) or str(UUID(event["lot_id"])) != event["lot_id"]:
                raise ValueError("lot_id must be a canonical UUID")
        for name in ("order_id", "reading_event_id"):
            if not isinstance(event[name], str) or str(UUID(event[name])) != event[name]:
                raise ValueError(f"{name} must be a canonical UUID")
    if material:
        movement = event["movement"]
        if not isinstance(movement, str) or movement not in ROUTES:
            raise ValueError("Unsupported material movement")
        if (event["from_location"], event["to_location"]) != ROUTES[movement]:
            raise ValueError("Material movement has inconsistent locations")
        if event["material_id"] != "rack-module-v1" or event["unit"] != "units":
            raise ValueError("Unsupported material or unit")
        if type(event["quantity"]) is not int or event["quantity"] <= 0:
            raise ValueError("Material quantity must be a positive integer")
        for name in ("order_id", "order_event_id", "lot_id", "reading_event_id"):
            if not isinstance(event[name], str) or str(UUID(event[name])) != event[name]:
                raise ValueError(f"{name} must be a canonical UUID")
    if operational:
        if event["test_id"] != "rack-thermal-v1" or type(event["threshold"]) not in (int, float) or event["threshold"] != 45:
            raise ValueError("Unsupported thermal test procedure")
        if event["result"] != ("pass" if event["value"] < 45 else "fail"):
            raise ValueError("Test result contradicts the measured temperature")
        if not isinstance(event["reading_event_id"], str) or str(UUID(event["reading_event_id"])) != event["reading_event_id"]:
            raise ValueError("reading_event_id must be a canonical UUID")
    if scoped_test:
        for name in ("order_id", "lot_id"):
            if not isinstance(event[name], str) or str(UUID(event[name])) != event[name]:
                raise ValueError(f"{name} must be a canonical UUID")
    if not isinstance(event["occurred_at"], str):
        raise ValueError("occurred_at must be an ISO timestamp string")
    timestamp = datetime.fromisoformat(event["occurred_at"])
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise ValueError("occurred_at must include a timezone")


def ingest(events: Iterable[dict]) -> dict:
    """Atomically store up to 500 events; exact replays are no-ops.

    Reusing an identity with changed data aborts the entire batch. Older events
    enter history without replacing current state. Receipt time is assigned by
    PostgreSQL on first insertion and remains unchanged on replay.
    """
    batch = []
    for event in events:
        if len(batch) == 500:
            raise ValueError("At most 500 events are allowed per ingestion batch")
        validate_event(event)
        batch.append(event)
    if not batch:
        return {"received": 0, "inserted": 0, "duplicates": 0}
    # Hex encoding prevents event strings from becoming SQL or psql commands.
    encoded = json.dumps(batch, allow_nan=False).encode().hex()
    result = query(f"""
BEGIN;
SELECT count(*) FILTER (WHERE inserted)
FROM (SELECT public.ingest_factory_event(value) AS inserted
      FROM jsonb_array_elements(convert_from(decode('{encoded}', 'hex'), 'UTF8')::jsonb)) events;
COMMIT;
""")
    inserted = int(result)
    return {"received": len(batch), "inserted": inserted, "duplicates": len(batch) - inserted}


if __name__ == "__main__":
    initialize()
    print("Factory event history and current-state schema initialized.")
