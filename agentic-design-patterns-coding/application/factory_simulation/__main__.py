"""Emit deterministic factory events immediately or as a controlled live stream."""

import argparse
from datetime import datetime, timedelta, timezone
import json
from itertools import chain
import sys

from .events import temperature_events
from .quality_stream import FactoryStream


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--start", help="Scenario start; fixed for batch mode, current UTC for live mode")
    parser.add_argument("--count", type=int, help="Event limit; default 10 in batch mode, unlimited in live mode")
    parser.add_argument("--interval", type=float, default=1.0, help="Scenario seconds between events")
    parser.add_argument("--store", action="store_true", help="Persist in local PostgreSQL (batch limit 500)")
    parser.add_argument("--live", action="store_true", help="Pace events; type pause, resume or stop and press Enter")
    parser.add_argument("--fault", action="store_true", help="Enable repeating overheating and recovery (initial delay 10 seconds)")
    parser.add_argument("--fault-after", type=float, help="Enable faults with this initial delay in scenario seconds")
    parser.add_argument("--fault-duration", type=float, default=5, help="Seconds each overheating fault lasts (default 5)")
    parser.add_argument("--fault-interval", type=float, default=10, help="Normal seconds between faults (default 10)")
    parser.add_argument("--test-every", type=int, default=0, help="Test every N readings (must be positive with orders; otherwise 0 disables)")
    parser.add_argument("--order-step", type=int, default=0, help="Samples per lifecycle step; enables repeating orders (0 disables)")
    parser.add_argument("--order-interval", type=float, help="Scenario seconds between new orders (default 3 * order-step * sampling interval)")
    parser.add_argument("--cancel-every", type=int, default=0, help="Cancel every Kth placed order before running (0 disables)")
    parser.add_argument("--return-every", type=int, default=0, help="Fully return every Kth placed order after completion (0 disables)")
    parser.add_argument("--materials", action="store_true", help="Emit order-linked material movements (requires orders)")
    args = parser.parse_args()
    try:
        start = datetime.fromisoformat(args.start) if args.start else (
            datetime.now(timezone.utc) if args.live else datetime(2026, 1, 1, tzinfo=timezone.utc)
        )
        count = args.count if args.count is not None else (None if args.live else 10)
        # Validate before starting the input reader, including an empty live run.
        fault_options = dict(fault_after=args.fault_after if args.fault_after is not None else (10 if args.fault else None),
                             fault_duration=args.fault_duration, fault_interval=args.fault_interval)
        list(temperature_events(seed=args.seed, start=start, count=0, interval=args.interval, **fault_options))
        order_every = None
        if args.order_interval is not None:
            from math import isfinite
            if not isfinite(args.order_interval) or args.order_interval <= 0:
                raise ValueError("--order-interval must be finite and positive")
            order_every, remainder = divmod(timedelta(seconds=args.order_interval), timedelta(seconds=args.interval))
            if remainder or order_every < 1:
                raise ValueError("--order-interval must be a positive whole multiple of --interval")
        order_options = dict(order_step=args.order_step, order_every=order_every,
                             cancel_every=args.cancel_every, return_every=args.return_every)
        from .order_changes import order_changes
        if args.order_step == 0:
            order_changes({"sequence": 1}, **order_options)
        for value in (args.order_step, args.cancel_every, args.return_every):
            if value < 0:
                raise ValueError("Order timing and cancellation/return frequencies must be nonnegative")
        if args.order_step < 0:
            raise ValueError("--order-step must be nonnegative")
        if args.test_every < 0:
            raise ValueError("--test-every must be nonnegative")
        if count is not None and count < 0:
            raise ValueError("count must be nonnegative")
        if args.materials and not args.order_step:
            raise ValueError("--materials requires a positive --order-step")
        factory = FactoryStream(test_every=args.test_every, materials=args.materials, **order_options)
        events = temperature_events(seed=args.seed, start=start, count=count, interval=args.interval, **fault_options)
        if args.live:
            from .live import publish, start_command_reader

            def status(message: str) -> None:
                print(message, file=sys.stderr, flush=True)

            def emit(event: dict) -> None:
                records = factory.events(event)
                if args.store:
                    from .postgres import ingest

                    result = ingest(records)
                    output = {"event": event, "storage": result}
                    for kind, key in (("test_result", "test_results"), ("order_change", "order_changes"), ("material_movement", "material_movements")):
                        selected = [record for record in records if record["event_type"] == kind]
                        if selected:
                            output[key] = selected
                    print(json.dumps(output, sort_keys=True), flush=True)
                else:
                    for record in records:
                        print(json.dumps(record, sort_keys=True), flush=True)

            status(f"Live run starts at {start.isoformat()}. Commands: pause, resume, stop")
            publish(events, interval=args.interval, emit=emit,
                    commands=start_command_reader(), status=status, limit=count)
            return
        if args.store:
            from .postgres import ingest

            records = chain.from_iterable(factory.events(event) for event in events)
            print(json.dumps(ingest(records), sort_keys=True))
            return
        for event in events:
            for record in factory.events(event):
                print(json.dumps(record, sort_keys=True), flush=True)
    except (ValueError, OverflowError) as error:
        parser.error(str(error))
    except (OSError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")
    except KeyboardInterrupt:
        parser.exit(0, "Stopped\n")


if __name__ == "__main__":
    main()
