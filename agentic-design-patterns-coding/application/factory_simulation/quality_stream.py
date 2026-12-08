"""Deterministic, order-scoped quality gates for the runnable factory stream."""

from uuid import NAMESPACE_URL, uuid5

from .material_movements import material_movements
from .order_changes import order_changes
from .test_results import reading_events


class FactoryStream:
    """Process contiguous readings once; replay with a fresh instance.

    Each active order is tested on the configured reading cadence. A failed
    test holds only its order. No order completes without a passing applicable
    test; a held order resumes only on its own passing retest.
    """

    def __init__(self, *, test_every=0, order_step=0, order_every=None,
                 cancel_every=0, return_every=0, materials=False):
        if order_step and test_every <= 0:
            raise ValueError("Quality-gated orders require --test-every greater than zero")
        for name, value in (("test_every", test_every), ("order_step", order_step), ("cancel_every", cancel_every), ("return_every", return_every)):
            if type(value) is not int or value < 0:
                raise ValueError(f"{name} must be a nonnegative integer")
        if order_every is not None and (type(order_every) is not int or order_every <= 0):
            raise ValueError("order_every must be positive")
        if not order_step and (order_every is not None or cancel_every or return_every or materials):
            raise ValueError("Order settings and materials require a positive --order-step")
        self.test_every, self.step = test_every, order_step
        self.every = order_every or 3 * order_step
        self.options = dict(order_step=order_step, order_every=order_every,
                            cancel_every=cancel_every, return_every=return_every)
        self.cancel_every, self.return_every = cancel_every, return_every
        self.materials = materials
        self.orders = {}
        self.last_sequence = -1
        self.source_run = None

    def events(self, reading):
        if reading["sequence"] != self.last_sequence + 1:
            raise ValueError("FactoryStream requires contiguous readings beginning at sequence zero")
        if self.source_run is not None and reading["run_id"] != self.source_run:
            raise ValueError("Use a new FactoryStream for a new sensor run")
        self.last_sequence, self.source_run = reading["sequence"], reading["run_id"]
        if not self.step:
            return reading_events(reading, test_every=self.test_every)
        records = [reading]
        sample = reading["sequence"]

        def transition(order, status):
            previous = order["status"]
            order["status"] = status
            order["ordinal"] += 1
            event = {key: reading[key] for key in ("schema_version", "device_id", "occurred_at", "synthetic")}
            event |= dict(event_type="order_change", scenario_id="rack-order-v3",
                          run_id=order["run_id"], order_id=order["order_id"], lot_id=order["lot_id"],
                          sequence=order["ordinal"], reading_sequence=sample,
                          event_id=str(uuid5(NAMESPACE_URL, f"{order['run_id']}:{order['ordinal']}:{status}")),
                          previous_status=previous, status=status, quantity=10,
                          completed_quantity=10 if status in ("completed", "returned") else 0,
                          returned_quantity=10 if status == "returned" else 0,
                          quality_test_id=order["test"]["event_id"] if order["test"] else None,
                          reading_event_id=reading["event_id"])
            records.append(event)
            if self.materials:
                for movement in material_movements(event):
                    if movement["movement"] not in order["movements"]:
                        records.append(movement)
                        order["movements"].add(movement["movement"])

        # The old stateless generator supplies placement identities only. New
        # lifecycle identities include the test cadence and gate version.
        for placement in order_changes(reading, **self.options):
            if placement["status"] != "queued":
                continue
            run = str(uuid5(NAMESPACE_URL, f"rack-quality-v1:{placement['run_id']}:{self.test_every}"))
            order_id = str(uuid5(NAMESPACE_URL, f"{run}:order"))
            number = sample // self.every + 1
            order = dict(run_id=run, order_id=order_id,
                         lot_id=str(uuid5(NAMESPACE_URL, f"{order_id}:material-lot")),
                         start=sample, status=None, ordinal=-1, test=None, movements=set(),
                         cancel=bool(self.cancel_every and number % self.cancel_every == 0),
                         returns=bool(self.return_every and number % self.return_every == 0))
            self.orders[order_id] = order
            transition(order, "queued")

        for order in self.orders.values():
            status = order["status"]
            if status in ("cancelled", "returned"):
                continue
            if status == "completed":
                if order["returns"] and sample >= order["completed_at"] + self.step:
                    transition(order, "returned")
                continue
            if order["cancel"] and sample >= order["start"] + self.step:
                transition(order, "cancelled")
                continue
            if (sample + 1) % self.test_every == 0:
                test_run = str(uuid5(NAMESPACE_URL, f"rack-order-test-v1:{order['order_id']}"))
                test = reading | dict(event_id=str(uuid5(NAMESPACE_URL, f"{test_run}:{sample}")),
                    run_id=test_run, scenario_id="rack-order-test-v1", event_type="test_result",
                    test_id="rack-thermal-v1", threshold=45.0,
                    result="pass" if reading["value"] < 45 else "fail",
                    reading_event_id=reading["event_id"], order_id=order["order_id"], lot_id=order["lot_id"])
                records.append(test)
                order["test"] = test
                if test["result"] == "fail" and order["status"] != "held":
                    order["resume"] = order["status"]
                    transition(order, "held")
                elif test["result"] == "pass" and order["status"] == "held":
                    transition(order, order["resume"])
            if order["status"] == "held":
                continue
            if order["status"] == "queued" and sample >= order["start"] + self.step:
                transition(order, "running")
            if order["status"] == "running" and sample >= order["start"] + 2 * self.step:
                if order["test"] and order["test"]["result"] == "pass":
                    transition(order, "completed")
                    order["completed_at"] = sample
                else:
                    order["resume"] = "running"
                    transition(order, "held")
        self.orders = {key: order for key, order in self.orders.items()
                       if order["status"] not in ("cancelled", "returned")
                       and (order["status"] != "completed" or order["returns"])}
        return records
