-- Defense in depth for new quality-gated scenarios. Historical v1/v2 events stay unchanged.
BEGIN;
CREATE INDEX IF NOT EXISTS factory_quality_test_lookup
ON public.factory_events ((payload->>'order_id'), (payload->>'lot_id'), occurred_at DESC, sequence DESC)
WHERE event_type = 'test_result';

CREATE OR REPLACE FUNCTION public.factory_quality_pass(order_key text, lot_key text, at_time timestamptz, evidence text)
RETURNS boolean LANGUAGE sql STABLE AS $$
    SELECT coalesce((SELECT event_id::text = evidence AND payload->>'result' = 'pass'
        FROM public.factory_events
        WHERE event_type = 'test_result' AND payload->>'order_id' = order_key
          AND payload->>'lot_id' = lot_key AND occurred_at <= at_time
        ORDER BY occurred_at DESC, sequence DESC, event_id DESC LIMIT 1), false);
$$;

CREATE OR REPLACE FUNCTION public.enforce_factory_quality()
RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE
    source_event jsonb;
BEGIN
    IF NEW.event_type = 'order_change' AND NEW.payload->>'scenario_id' = 'rack-order-v3'
       AND NEW.payload->>'status' = 'completed' THEN
        IF NOT public.factory_quality_pass(NEW.payload->>'order_id', NEW.payload->>'lot_id',
                                          NEW.occurred_at, NEW.payload->>'quality_test_id') THEN
            RAISE EXCEPTION 'Order completion blocked: latest applicable test must pass';
        END IF;
    END IF;
    IF NEW.event_type = 'material_movement' AND NEW.payload->>'scenario_id' = 'rack-material-v2' THEN
        SELECT payload INTO source_event FROM public.factory_events
        WHERE event_id = (NEW.payload->>'order_event_id')::uuid AND event_type = 'order_change';
        IF source_event IS NULL OR source_event->>'scenario_id' <> 'rack-order-v3'
           OR source_event->>'order_id' <> NEW.payload->>'order_id'
           OR source_event->>'lot_id' <> NEW.payload->>'lot_id'
           OR source_event->>'quantity' <> NEW.payload->>'quantity' THEN
            RAISE EXCEPTION 'Material movement has no matching gated order event';
        END IF;
        IF NEW.payload->>'movement' IN ('completion', 'dispatch') THEN
            IF source_event->>'status' <> 'completed' OR NOT public.factory_quality_pass(
                source_event->>'order_id', source_event->>'lot_id', NEW.occurred_at,
                source_event->>'quality_test_id') THEN
                RAISE EXCEPTION 'Material completion or dispatch blocked by quality gate';
            END IF;
        END IF;
    END IF;
    RETURN NEW;
END;
$$;
CREATE OR REPLACE TRIGGER factory_quality_guard BEFORE INSERT ON public.factory_events
FOR EACH ROW EXECUTE FUNCTION public.enforce_factory_quality();
COMMIT;
