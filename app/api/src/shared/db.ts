/**
 * One connection pool per module database, each with its own database user (SEC-10).
 * A module receives only its own Kysely instance; it never sees another module's pool.
 */
import { type Generated, Kysely, PostgresDialect } from "kysely";
import pg from "pg";

export const MODULES = ["platform", "procurement", "store"] as const;
export type ModuleName = (typeof MODULES)[number];

// --- shared event tables (every module) -----------------------------------------------
export interface BusinessEventTable {
  id: string;
  seq: Generated<string>;
  aggregate_type: string;
  aggregate_id: string;
  aggregate_seq: number;
  type: string;
  schema_version: number;
  payload: unknown;
  actor_user_id: string | null;
  occurred_at: Date;
}
export interface OutboxTable {
  id: Generated<string>;
  event_id: string | null;
  topic: string;
  payload: unknown;
  created_at: Generated<Date>;
  available_at: Generated<Date>;
  attempts: Generated<number>;
  last_error: string | null;
  delivered_at: Date | null;
  locked_until: Date | null;
  aggregate_key: string | null;
}
export interface InboxTable {
  consumer: string;
  event_id: string;
  processed_at: Generated<Date>;
}
export interface EventTables {
  business_event: BusinessEventTable;
  outbox: OutboxTable;
  inbox: InboxTable;
}

// --- platform ---------------------------------------------------------------------------
export interface PlatformDb extends EventTables {
  company: {
    id: Generated<string>;
    code: string;
    kind: "group" | "subsidiary";
    name_en: string;
    name_ar: string;
    short_name_en: string;
    short_name_ar: string;
    odoo_id: number | null;
    created_at: Generated<Date>;
  };
  company_settings: {
    id: Generated<string>;
    company_id: string;
    version: number;
    legal_name_en: string;
    legal_name_ar: string;
    cr_number: string | null;
    address_en: string | null;
    address_ar: string | null;
    logo_file_id: string | null;
    color_primary: string;
    color_accent: string;
    color_tint: string;
    color_text_accent: string;
    document_font: string;
    header_layout: string;
    procurement_enabled: boolean;
    created_at: Generated<Date>;
    created_by: string | null;
  };
  platform_setting: { key: string; version: number; value: unknown; created_at: Generated<Date>; created_by: string | null };
  department: { id: Generated<string>; company_id: string; name_en: string; name_ar: string; active: Generated<boolean>; odoo_id: number | null; created_at: Generated<Date> };
  project: { id: Generated<string>; company_id: string; number: string; name_en: string; name_ar: string; active: Generated<boolean>; odoo_id: number | null; created_at: Generated<Date> };
  app_user: {
    id: Generated<string>;
    entra_tenant_id: string | null;
    entra_object_id: string | null;
    email: string;
    display_name: string;
    job_title: string | null;
    locale: "en" | "ar";
    active: Generated<boolean>;
    deactivated_at: Date | null;
    odoo_id: number | null;
    created_at: Generated<Date>;
    created_by: string | null;
  };
  user_role: { id: Generated<string>; user_id: string; role: string; granted_at: Generated<Date>; granted_by: string | null; revoked_at: Date | null; revoked_by: string | null };
  user_company: { id: Generated<string>; user_id: string; company_id: string; granted_at: Generated<Date>; granted_by: string | null; revoked_at: Date | null; revoked_by: string | null };
  session: {
    id_hash: Buffer;
    user_id: string;
    state: "pending_device" | "active";
    created_at: Date;
    last_seen_at: Date;
    absolute_expires_at: Date;
    revoked_at: Date | null;
    ip: string | null;
    user_agent: string | null;
    amr: string[];
  };
  trusted_device: { id: Generated<string>; user_id: string; token_mac: Buffer; created_at: Date; expires_at: Date; revoked_at: Date | null; user_agent: string | null };
  email_code: {
    id: Generated<string>;
    user_id: string;
    purpose: string;
    binding_hash: string;
    code_mac: Buffer;
    created_at: Date;
    expires_at: Date;
    attempts: Generated<number>;
    consumed_at: Date | null;
    cancelled_at: Date | null;
  };
  mail_message: { id: Generated<string>; from_email: string; to_email: string; subject: string; body: string; sensitive: boolean; created_at: Generated<Date> };
  code_lock: { user_id: string; purpose: string; failures: number; locked_until: Date | null };
  audit_log: {
    id: Generated<string>;
    occurred_at: Date;
    actor_user_id: string | null;
    on_behalf_of_user_id: string | null;
    action: string;
    entity_type: string;
    entity_id: string | null;
    company_id: string | null;
    details: unknown;
    ip: string | null;
    user_agent: string | null;
    prev_hash: string;
    hash: string;
  };
}

// Procurement and store hold only event tables in 1A; their business tables arrive in later phases.
export type ProcurementDb = EventTables;
export type StoreDb = EventTables;

export interface Databases {
  platform: Kysely<PlatformDb>;
  procurement: Kysely<ProcurementDb>;
  store: Kysely<StoreDb>;
  pools: pg.Pool[];
}

function pool(connectionString: string): pg.Pool {
  return new pg.Pool({ connectionString, max: 10, idleTimeoutMillis: 30_000, application_name: "almiras-api" });
}

export function openDatabases(urls: Record<ModuleName, string>): Databases {
  const p = { platform: pool(urls.platform), procurement: pool(urls.procurement), store: pool(urls.store) };
  return {
    platform: new Kysely<PlatformDb>({ dialect: new PostgresDialect({ pool: p.platform }) }),
    procurement: new Kysely<ProcurementDb>({ dialect: new PostgresDialect({ pool: p.procurement }) }),
    store: new Kysely<StoreDb>({ dialect: new PostgresDialect({ pool: p.store }) }),
    pools: [p.platform, p.procurement, p.store],
  };
}

export async function closeDatabases(d: Databases): Promise<void> {
  await Promise.all([d.platform.destroy(), d.procurement.destroy(), d.store.destroy()]);
}
