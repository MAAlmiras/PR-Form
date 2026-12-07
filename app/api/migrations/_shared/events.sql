-- Business events, outbox and inbox (PRD section 9). Included by every module's first migration.
CREATE TABLE business_event (
  id              uuid PRIMARY KEY,
  seq             bigserial UNIQUE,
  aggregate_type  text NOT NULL,
  aggregate_id    text NOT NULL,
  aggregate_seq   integer NOT NULL CHECK (aggregate_seq > 0),
  type            text NOT NULL,
  schema_version  integer NOT NULL CHECK (schema_version > 0),
  payload         jsonb NOT NULL,
  actor_user_id   uuid,
  occurred_at     timestamptz NOT NULL,
  UNIQUE (aggregate_type, aggregate_id, aggregate_seq)
);

CREATE TABLE outbox (
  id            bigserial PRIMARY KEY,
  event_id      uuid,
  topic         text NOT NULL,
  payload       jsonb NOT NULL,
  created_at    timestamptz NOT NULL DEFAULT now(),
  available_at  timestamptz NOT NULL DEFAULT now(),
  attempts      integer NOT NULL DEFAULT 0,
  last_error    text,
  delivered_at  timestamptz
);
CREATE INDEX outbox_pending ON outbox (available_at) WHERE delivered_at IS NULL;

CREATE TABLE inbox (
  consumer      text NOT NULL,
  event_id      uuid NOT NULL,
  processed_at  timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (consumer, event_id)
);

CREATE FUNCTION forbid_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION '% is insert-only', TG_TABLE_NAME USING ERRCODE = 'insufficient_privilege';
END $$;

CREATE TRIGGER business_event_insert_only BEFORE UPDATE OR DELETE ON business_event
  FOR EACH ROW EXECUTE FUNCTION forbid_change();
CREATE TRIGGER business_event_no_truncate BEFORE TRUNCATE ON business_event
  FOR EACH STATEMENT EXECUTE FUNCTION forbid_change();

DO $$ BEGIN
  EXECUTE format('REVOKE UPDATE ON business_event FROM %I', current_database() || '_app');
END $$;
