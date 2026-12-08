-- Chapter 001 schema v1. Applied explicitly before ingestion.
BEGIN;
CREATE TABLE IF NOT EXISTS public.factory_events (
    event_id uuid PRIMARY KEY,
    run_id uuid NOT NULL,
    device_id text NOT NULL CHECK (device_id <> ''),
    event_type text NOT NULL CHECK (event_type = 'temperature_reading'),
    occurred_at timestamptz NOT NULL CHECK (isfinite(occurred_at)),
    sequence bigint NOT NULL CHECK (sequence >= 0),
    payload jsonb NOT NULL,
    received_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    UNIQUE (run_id, sequence)
);
CREATE INDEX IF NOT EXISTS factory_events_device_time
    ON public.factory_events (device_id, event_type, occurred_at DESC);
CREATE INDEX IF NOT EXISTS factory_events_device_receipt
    ON public.factory_events (device_id, event_type, received_at DESC, event_id DESC);

CREATE TABLE IF NOT EXISTS public.factory_current_state (
    device_id text NOT NULL,
    event_type text NOT NULL,
    event_id uuid NOT NULL REFERENCES public.factory_events(event_id),
    occurred_at timestamptz NOT NULL,
    sequence bigint NOT NULL,
    PRIMARY KEY (device_id, event_type)
);
CREATE INDEX IF NOT EXISTS factory_current_state_event
    ON public.factory_current_state (event_id);

CREATE OR REPLACE FUNCTION public.ingest_factory_event(event jsonb)
RETURNS boolean LANGUAGE plpgsql AS $$
DECLARE
    inserted_id uuid;
BEGIN
    INSERT INTO public.factory_events
        (event_id, run_id, device_id, event_type, occurred_at, sequence, payload)
    VALUES ((event->>'event_id')::uuid, (event->>'run_id')::uuid,
            event->>'device_id', event->>'event_type',
            (event->>'occurred_at')::timestamptz, (event->>'sequence')::bigint, event)
    ON CONFLICT (event_id) DO NOTHING
    RETURNING event_id INTO inserted_id;

    IF inserted_id IS NULL THEN
        IF (SELECT payload FROM public.factory_events
            WHERE event_id = (event->>'event_id')::uuid) IS DISTINCT FROM event THEN
            RAISE EXCEPTION 'Event identity reused with a different payload';
        END IF;
        RETURN false;
    END IF;

    INSERT INTO public.factory_current_state AS current
        (device_id, event_type, event_id, occurred_at, sequence)
    VALUES (event->>'device_id', event->>'event_type', inserted_id,
            (event->>'occurred_at')::timestamptz, (event->>'sequence')::bigint)
    ON CONFLICT (device_id, event_type) DO UPDATE
    SET event_id = excluded.event_id, occurred_at = excluded.occurred_at,
        sequence = excluded.sequence
    -- The UUID is a deterministic tie-breaker across runs at the same time.
    WHERE (excluded.occurred_at, excluded.sequence, excluded.event_id)
        > (current.occurred_at, current.sequence, current.event_id);
    RETURN true;
END;
$$;
COMMIT;
