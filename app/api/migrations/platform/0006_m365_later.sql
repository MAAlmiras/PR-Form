-- D-108: Microsoft 365 is connected at the end of phase 1. Until then users are registered by email only;
-- their Entra tenant and object IDs are linked by the super admin when the tenant is connected.
-- Sign-in through Entra still matches only on tenant ID + object ID, never on email.
ALTER TABLE app_user ALTER COLUMN entra_tenant_id DROP NOT NULL;
ALTER TABLE app_user ALTER COLUMN entra_object_id DROP NOT NULL;
ALTER TABLE app_user ADD CONSTRAINT app_user_entra_both CHECK ((entra_tenant_id IS NULL) = (entra_object_id IS NULL));
CREATE UNIQUE INDEX app_user_email ON app_user (lower(email));

-- In-app mail outbox, the stand-in for Microsoft Graph on staging (D-108). Insert and read only.
-- It holds codes in clear, which is why production refuses MAIL_TRANSPORT=outbox.
CREATE TABLE mail_message (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  from_email  text NOT NULL,
  to_email    text NOT NULL,
  subject     text NOT NULL,
  body        text NOT NULL,
  sensitive   boolean NOT NULL DEFAULT false,
  created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX mail_message_to ON mail_message (lower(to_email), created_at DESC);
DO $$ BEGIN
  EXECUTE format('REVOKE UPDATE ON mail_message FROM %I', current_database() || '_app');
END $$;
