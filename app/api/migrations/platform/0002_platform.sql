-- Platform module: companies, settings, users, roles, sessions, devices, codes, audit (build phase 1A).
-- Conventions: UUID keys, empty odoo_id on mapped tables, timestamps in UTC, no hard deletes.

CREATE TABLE company (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  code          char(2) NOT NULL UNIQUE CHECK (code ~ '^[A-Z]{2}$'),
  kind          text NOT NULL CHECK (kind IN ('group', 'subsidiary')),
  name_en       text NOT NULL,
  name_ar       text NOT NULL,
  short_name_en text NOT NULL,
  short_name_ar text NOT NULL,
  odoo_id       integer,
  created_at    timestamptz NOT NULL DEFAULT now()
);

-- Versioned: a new row per change, so an old PDF can always be explained (PLT-03).
CREATE TABLE company_settings (
  id                  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id          uuid NOT NULL REFERENCES company (id),
  version             integer NOT NULL CHECK (version > 0),
  legal_name_en       text NOT NULL,
  legal_name_ar       text NOT NULL,
  cr_number           text,
  address_en          text,
  address_ar          text,
  logo_file_id        uuid,
  color_primary       text NOT NULL CHECK (color_primary ~ '^#[0-9a-f]{6}$'),
  color_accent        text NOT NULL CHECK (color_accent ~ '^#[0-9a-f]{6}$'),
  color_tint          text NOT NULL CHECK (color_tint ~ '^#[0-9a-f]{6}$'),
  color_text_accent   text NOT NULL CHECK (color_text_accent ~ '^#[0-9a-f]{6}$'),
  document_font       text NOT NULL,
  header_layout       text NOT NULL CHECK (header_layout IN ('bilingual-centre-logo')),
  procurement_enabled boolean NOT NULL DEFAULT true,
  created_at          timestamptz NOT NULL DEFAULT now(),
  created_by          uuid,
  UNIQUE (company_id, version)
);

-- Platform-wide settings such as the function mailboxes (D-103), versioned the same way.
CREATE TABLE platform_setting (
  key         text NOT NULL,
  version     integer NOT NULL CHECK (version > 0),
  value       jsonb NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now(),
  created_by  uuid,
  PRIMARY KEY (key, version)
);

CREATE TABLE department (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id  uuid NOT NULL REFERENCES company (id),
  name_en     text NOT NULL,
  name_ar     text NOT NULL,
  active      boolean NOT NULL DEFAULT true,
  odoo_id     integer,
  created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE project (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id  uuid NOT NULL REFERENCES company (id),
  number      text NOT NULL,
  name_en     text NOT NULL,
  name_ar     text NOT NULL,
  active      boolean NOT NULL DEFAULT true,
  odoo_id     integer,
  created_at  timestamptz NOT NULL DEFAULT now(),
  UNIQUE (company_id, number)
);

-- Users are matched on tenant ID + object ID, never on email (SEC2-06).
CREATE TABLE app_user (
  id               uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  entra_tenant_id  text NOT NULL,
  entra_object_id  text NOT NULL,
  email            text NOT NULL,
  display_name     text NOT NULL,
  job_title        text,
  locale           text NOT NULL DEFAULT 'ar' CHECK (locale IN ('en', 'ar')),
  active           boolean NOT NULL DEFAULT true,
  deactivated_at   timestamptz,
  odoo_id          integer,
  created_at       timestamptz NOT NULL DEFAULT now(),
  created_by       uuid,
  UNIQUE (entra_tenant_id, entra_object_id)
);

-- Role and company grants are never deleted: a removal sets revoked_at, so the history stays.
CREATE TABLE user_role (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id     uuid NOT NULL REFERENCES app_user (id),
  role        text NOT NULL CHECK (role IN ('applicant', 'store_manager', 'procurement_manager', 'viewer', 'super_admin')),
  granted_at  timestamptz NOT NULL DEFAULT now(),
  granted_by  uuid,
  revoked_at  timestamptz,
  revoked_by  uuid
);
CREATE UNIQUE INDEX user_role_live ON user_role (user_id, role) WHERE revoked_at IS NULL;

CREATE TABLE user_company (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id     uuid NOT NULL REFERENCES app_user (id),
  company_id  uuid NOT NULL REFERENCES company (id),
  granted_at  timestamptz NOT NULL DEFAULT now(),
  granted_by  uuid,
  revoked_at  timestamptz,
  revoked_by  uuid
);
CREATE UNIQUE INDEX user_company_live ON user_company (user_id, company_id) WHERE revoked_at IS NULL;

-- Server-side sessions: only the SHA-256 of the cookie value is stored (SEC-09).
CREATE TABLE session (
  id_hash              bytea PRIMARY KEY,
  user_id              uuid NOT NULL REFERENCES app_user (id),
  state                text NOT NULL CHECK (state IN ('pending_device', 'active')),
  created_at           timestamptz NOT NULL,
  last_seen_at         timestamptz NOT NULL,
  absolute_expires_at  timestamptz NOT NULL,
  revoked_at           timestamptz,
  ip                   text,
  user_agent           text,
  amr                  text[] NOT NULL DEFAULT '{}'
);
CREATE INDEX session_by_user ON session (user_id) WHERE revoked_at IS NULL;

-- Trusted devices (A-05): HMAC of the device token with DEVICE_SECRETS, revocable per user.
CREATE TABLE trusted_device (
  id          uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id     uuid NOT NULL REFERENCES app_user (id),
  token_mac   bytea NOT NULL UNIQUE,
  created_at  timestamptz NOT NULL,
  expires_at  timestamptz NOT NULL,
  revoked_at  timestamptz,
  user_agent  text
);

-- Email codes (PLT-08, SEC-03): only an HMAC with a secret pepper is stored.
CREATE TABLE email_code (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id       uuid NOT NULL REFERENCES app_user (id),
  purpose       text NOT NULL CHECK (purpose IN ('device', 'sign', 'sign_window', 'delegation')),
  binding_hash  text NOT NULL,
  code_mac      bytea NOT NULL,
  created_at    timestamptz NOT NULL,
  expires_at    timestamptz NOT NULL,
  attempts      integer NOT NULL DEFAULT 0,
  consumed_at   timestamptz,
  cancelled_at  timestamptz
);
CREATE INDEX email_code_open ON email_code (user_id, purpose, created_at DESC);

CREATE TABLE code_lock (
  user_id       uuid NOT NULL REFERENCES app_user (id),
  purpose       text NOT NULL,
  failures      integer NOT NULL DEFAULT 0,
  locked_until  timestamptz,
  PRIMARY KEY (user_id, purpose)
);

-- Audit trail (PLT-12, SEC-07): insert-only, hash chained, inserts serialised by an advisory lock in the app.
CREATE TABLE audit_log (
  id                    bigserial PRIMARY KEY,
  occurred_at           timestamptz NOT NULL,
  actor_user_id         uuid,
  on_behalf_of_user_id  uuid,
  action                text NOT NULL,
  entity_type           text NOT NULL,
  entity_id             text,
  company_id            uuid,
  details               jsonb NOT NULL DEFAULT '{}',
  ip                    text,
  user_agent            text,
  prev_hash             text NOT NULL,
  hash                  text NOT NULL UNIQUE
);

CREATE TRIGGER audit_log_insert_only BEFORE UPDATE OR DELETE ON audit_log
  FOR EACH ROW EXECUTE FUNCTION forbid_change();
CREATE TRIGGER audit_log_no_truncate BEFORE TRUNCATE ON audit_log
  FOR EACH STATEMENT EXECUTE FUNCTION forbid_change();

DO $$ BEGIN
  EXECUTE format('REVOKE UPDATE ON audit_log FROM %I', current_database() || '_app');
END $$;
