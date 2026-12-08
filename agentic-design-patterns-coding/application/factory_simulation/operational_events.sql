-- Expand accepted types without changing existing event history.
BEGIN;
ALTER TABLE public.factory_events DROP CONSTRAINT IF EXISTS factory_events_event_type_check;
ALTER TABLE public.factory_events ADD CONSTRAINT factory_events_event_type_check
    CHECK (event_type IN ('temperature_reading', 'test_result', 'order_change', 'material_movement'));
COMMIT;
