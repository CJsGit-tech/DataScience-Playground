"""Compose historical ungated fixtures; the runnable CLI uses FactoryStream."""

from .order_changes import order_changes
from .test_results import reading_events
from .material_movements import material_movements


def stream_events(reading: dict, *, test_every: int, order_step: int, order_every: int | None = None, cancel_every: int = 0, return_every: int = 0, materials: bool = False) -> list[dict]:
    if materials and not order_step:
        raise ValueError("Material movements require a positive --order-step")
    records = reading_events(reading, test_every=test_every)
    for order in order_changes(reading, order_step=order_step, order_every=order_every,
                               cancel_every=cancel_every, return_every=return_every):
        records.append(order)
        if materials:
            records.extend(material_movements(order))
    return records
