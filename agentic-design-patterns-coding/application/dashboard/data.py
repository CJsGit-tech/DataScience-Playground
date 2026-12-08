"""Run-scoped, bounded BI snapshots from persisted factory events."""

import json
import re

from application.shared.data.local_postgres import query


def snapshot(device_id: str = "rack-test-001") -> dict:
    """Read the latest simulation run; aggregate holds beyond the detail window.

    History charts use at most 60 source samples. Status counts cover the entire
    selected run. Movement totals count route volume in that history window,
    never stock on hand. A device argument allows isolated integration checks.
    """
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", device_id):
        raise ValueError("Invalid dashboard device ID")
    result = query(f"""
WITH current AS (
    SELECT e.payload, e.received_at FROM public.factory_current_state s
    JOIN public.factory_events e USING (event_id)
    WHERE s.device_id = '{device_id}' AND s.event_type = 'temperature_reading'
), source AS (
    SELECT e.* FROM public.factory_events e
    WHERE e.device_id = '{device_id}' AND e.event_type = 'temperature_reading'
      AND e.payload->>'run_id' = (SELECT payload->>'run_id' FROM current)
), recent AS (
    SELECT * FROM source ORDER BY occurred_at DESC, sequence DESC LIMIT 60
), scoped AS (
    SELECT e.* FROM public.factory_events e JOIN source r
      ON e.payload->>'reading_event_id' = r.event_id::text
    WHERE e.device_id = '{device_id}'
), window_events AS (
    SELECT e.* FROM scoped e JOIN recent r
      ON e.payload->>'reading_event_id' = r.event_id::text
), tests AS (
    SELECT * FROM scoped WHERE event_type = 'test_result'
    ORDER BY occurred_at DESC, sequence DESC, event_id DESC LIMIT 6
), orders_all AS (
    SELECT e.* FROM public.factory_order_state s JOIN scoped e USING (event_id)
), orders AS (
    SELECT * FROM orders_all ORDER BY occurred_at DESC, sequence DESC, event_id DESC LIMIT 12
), held AS (
    SELECT * FROM orders_all WHERE payload->>'status' = 'held'
    ORDER BY occurred_at, sequence, event_id LIMIT 5
), status_counts AS (
    SELECT payload->>'status' AS status, count(*) AS count FROM orders_all GROUP BY 1
), order_events AS (
    SELECT * FROM scoped WHERE event_type = 'order_change'
    ORDER BY occurred_at DESC, sequence DESC, event_id DESC LIMIT 12
), materials AS (
    SELECT * FROM window_events WHERE event_type = 'material_movement'
    ORDER BY occurred_at DESC, sequence DESC, event_id DESC LIMIT 12
), routes AS (
    SELECT payload->>'movement' AS movement, payload->>'from_location' AS origin,
           payload->>'to_location' AS destination, sum((payload->>'quantity')::numeric) AS quantity,
           count(*) AS event_count FROM window_events WHERE event_type = 'material_movement'
    GROUP BY 1, 2, 3
), issues AS (
    SELECT * FROM window_events WHERE event_type = 'order_change'
      AND (payload->>'status' IN ('held', 'cancelled', 'returned') OR payload->>'previous_status' = 'held')
    ORDER BY occurred_at DESC, sequence DESC, event_id DESC LIMIT 8
)
SELECT json_build_object(
    'device_id', '{device_id}', 'server_time', clock_timestamp(),
    'scope', json_build_object('source_run_id', (SELECT payload->>'run_id' FROM current),
        'sample_count', (SELECT count(*) FROM recent),
        'window_start', (SELECT min(occurred_at) FROM recent),
        'window_end', (SELECT max(occurred_at) FROM recent)),
    'order_status_counts', coalesce((SELECT json_object_agg(status, count) FROM status_counts), '{{}}'::json),
    'movement_totals', coalesce((SELECT json_agg(row_to_json(routes) ORDER BY movement, origin, destination)
        FROM routes), '[]'::json),
    'current', (SELECT json_build_object('event', payload, 'received_at', received_at) FROM current),
    'last_received', (SELECT max(received_at) FROM source),
    -- A CTE's ORDER BY does not order an outer SELECT; repeat it for the latest test.
    'latest_test', (SELECT json_build_object('event', payload, 'received_at', received_at) FROM tests
        ORDER BY occurred_at DESC, sequence DESC, event_id DESC LIMIT 1),
    'tests', coalesce((SELECT json_agg(json_build_object('event', payload, 'received_at', received_at)
        ORDER BY occurred_at DESC, sequence DESC, event_id DESC) FROM tests), '[]'::json),
    'held_orders', coalesce((SELECT json_agg(json_build_object('event', payload, 'received_at', received_at)
        ORDER BY occurred_at) FROM held), '[]'::json),
    'issue_events', coalesce((SELECT json_agg(json_build_object('event', payload, 'received_at', received_at)
        ORDER BY occurred_at DESC, sequence DESC, event_id DESC) FROM issues), '[]'::json),
    'materials', coalesce((SELECT json_agg(json_build_object('event', payload, 'received_at', received_at)
        ORDER BY occurred_at DESC, sequence DESC, event_id DESC) FROM materials), '[]'::json),
    'orders', coalesce((SELECT json_agg(json_build_object('event', payload, 'received_at', received_at)
        ORDER BY occurred_at DESC, sequence DESC, event_id DESC) FROM orders), '[]'::json),
    'order_events', coalesce((SELECT json_agg(json_build_object('event', payload, 'received_at', received_at)
        ORDER BY occurred_at DESC, sequence DESC, event_id DESC) FROM order_events), '[]'::json),
    'recent', coalesce((SELECT json_agg(json_build_object('event', payload, 'received_at', received_at)
        ORDER BY occurred_at DESC, sequence DESC) FROM recent), '[]'::json)
);
""", timeout=4)
    return json.loads(result)
