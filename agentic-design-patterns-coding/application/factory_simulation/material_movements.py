"""Order-linked movements of dedicated fictional rack-module lots."""

from uuid import NAMESPACE_URL, uuid5


ROUTES = {
    "replenishment": ("warehouse", "station-buffer"),
    "issue": ("station-buffer", "production"),
    "release": ("station-buffer", "warehouse"),
    "completion": ("production", "finished-goods"),
    "dispatch": ("finished-goods", "customer"),
    "return": ("customer", "returns-quarantine"),
}
ORDER_MOVEMENTS = {"queued": ("replenishment",), "running": ("issue",),
                   "cancelled": ("release",), "completed": ("completion", "dispatch"),
                   "returned": ("return",)}


def material_movements(order: dict) -> list[dict]:
    """Move the order's dedicated lot; completion includes scripted dispatch.

    Each lot begins with the order quantity in warehouse. This is a synthetic
    movement ledger, not a shared-inventory allocator or production controller.
    """
    version = "rack-material-v2" if order["scenario_id"] == "rack-order-v3" else "rack-material-v1"
    records = []
    for movement in ORDER_MOVEMENTS.get(order["status"], ()):
        run_id = str(uuid5(NAMESPACE_URL, f"{version}:{order['order_id']}:{movement}"))
        common = {key: order[key] for key in ("schema_version", "device_id", "occurred_at", "sequence", "synthetic", "reading_event_id")}
        source, destination = ROUTES[movement]
        records.append(common | {
            "scenario_id": version, "event_type": "material_movement",
            "run_id": run_id, "event_id": str(uuid5(NAMESPACE_URL, f"{run_id}:{order['sequence']}")),
            "order_id": order["order_id"], "order_event_id": order["event_id"],
            "material_id": "rack-module-v1",
            "lot_id": str(uuid5(NAMESPACE_URL, f"{order['order_id']}:material-lot")),
            "movement": movement, "from_location": source, "to_location": destination,
            "quantity": order["quantity"], "unit": "units",
        })
    return records
