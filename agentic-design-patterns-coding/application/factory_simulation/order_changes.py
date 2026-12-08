"""Historical ungated lifecycle fixtures and placement seeds for FactoryStream."""

from uuid import NAMESPACE_URL, uuid5


def order_changes(reading: dict, *, order_step: int, order_every: int | None = None,
                  cancel_every: int = 0, return_every: int = 0) -> list[dict]:
    """Place orders every M samples; transition after N, 2N and 3N samples.

    Every Kth placed order is cancelled before running; every Rth placed order
    is fully returned after completion unless cancelled. Zero disables either
    outcome. Orders can overlap. These are scripted outcomes, not replanning.
    """
    for name, value in (("order_step", order_step), ("cancel_every", cancel_every), ("return_every", return_every)):
        if type(value) is not int or value < 0:
            raise ValueError(f"{name} must be a nonnegative integer")
    if order_every is not None and (type(order_every) is not int or order_every <= 0):
        raise ValueError("order_every must be a positive integer")
    if not order_step:
        if order_every is not None or cancel_every or return_every:
            raise ValueError("Enable orders with a positive --order-step")
        return []
    every = order_every if order_every is not None else 3 * order_step
    sequence = reading["sequence"]
    events = []
    phases = ((0, "queued", None), (order_step, "running", "queued"),
              (2 * order_step, "completed", "running"), (3 * order_step, "returned", "completed"))
    for offset, status, previous in phases:
        if sequence < offset or (sequence - offset) % every:
            continue
        index = (sequence - offset) // every
        cancelled = bool(cancel_every and (index + 1) % cancel_every == 0)
        returned = bool(return_every and (index + 1) % return_every == 0)
        if cancelled:
            if status == "running":
                status, previous = "cancelled", "queued"
            elif status != "queued":
                continue
        elif status == "returned" and not returned:
            continue
        identity = f"rack-order-v2:{reading['run_id']}:{order_step}:{every}:{cancel_every}:{return_every}:{index}"
        run_id = str(uuid5(NAMESPACE_URL, identity))
        event = {key: value for key, value in reading.items() if key not in ("value", "unit")}
        events.append(event | {
            "run_id": run_id, "event_id": str(uuid5(NAMESPACE_URL, f"{run_id}:{status}")),
            "scenario_id": "rack-order-v2", "event_type": "order_change",
            "order_id": str(uuid5(NAMESPACE_URL, f"{run_id}:order")),
            "previous_status": previous, "status": status, "quantity": 10,
            "completed_quantity": 10 if status in ("completed", "returned") else 0,
            "returned_quantity": 10 if status == "returned" else 0,
            "reading_event_id": reading["event_id"],
        })
    return events
