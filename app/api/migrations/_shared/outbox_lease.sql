-- Outbox v2 (phase review B1A-ENG-01): rows are claimed with a short lease and the handler runs outside
-- the claiming transaction; events of one aggregate are delivered in order.
-- Included files are frozen once applied anywhere: change behaviour with a new file, never by editing one.
ALTER TABLE outbox ADD COLUMN locked_until timestamptz;
ALTER TABLE outbox ADD COLUMN aggregate_key text;
CREATE INDEX outbox_aggregate_pending ON outbox (aggregate_key, id) WHERE delivered_at IS NULL;
