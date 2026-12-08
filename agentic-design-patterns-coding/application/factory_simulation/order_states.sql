-- Preserve independent current states for overlapping orders, including v1 history.
BEGIN;
CREATE TABLE IF NOT EXISTS public.factory_order_state (
    order_id uuid PRIMARY KEY,
    event_id uuid NOT NULL REFERENCES public.factory_events(event_id) ON DELETE CASCADE,
    occurred_at timestamptz NOT NULL,
    sequence bigint NOT NULL
);
CREATE INDEX IF NOT EXISTS factory_order_state_event ON public.factory_order_state(event_id);
CREATE OR REPLACE FUNCTION public.project_factory_order()
RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO public.factory_order_state AS current (order_id, event_id, occurred_at, sequence)
    VALUES ((NEW.payload->>'order_id')::uuid, NEW.event_id, NEW.occurred_at, NEW.sequence)
    ON CONFLICT (order_id) DO UPDATE
    SET event_id = excluded.event_id, occurred_at = excluded.occurred_at, sequence = excluded.sequence
    WHERE (excluded.occurred_at, excluded.sequence, excluded.event_id)
        > (current.occurred_at, current.sequence, current.event_id);
    RETURN NEW;
END;
$$;
CREATE OR REPLACE TRIGGER factory_order_projection
AFTER INSERT ON public.factory_events FOR EACH ROW
WHEN (NEW.event_type = 'order_change') EXECUTE FUNCTION public.project_factory_order();
INSERT INTO public.factory_order_state AS current (order_id, event_id, occurred_at, sequence)
SELECT DISTINCT ON ((payload->>'order_id')::uuid)
    (payload->>'order_id')::uuid, event_id, occurred_at, sequence
FROM public.factory_events WHERE event_type = 'order_change'
ORDER BY (payload->>'order_id')::uuid, occurred_at DESC, sequence DESC, event_id DESC
ON CONFLICT (order_id) DO UPDATE
SET event_id = excluded.event_id, occurred_at = excluded.occurred_at, sequence = excluded.sequence
WHERE (excluded.occurred_at, excluded.sequence, excluded.event_id)
    > (current.occurred_at, current.sequence, current.event_id);
COMMIT;
