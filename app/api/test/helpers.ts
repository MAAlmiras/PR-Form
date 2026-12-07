/**
 * Test harness: real PostgreSQL databases (one set per test file, unique prefix), created with the same
 * bootstrap and migrations as production, and opened with the application roles.
 * TEST_ADMIN_DATABASE_URL defaults to a local superuser connection.
 */
import { randomBytes } from "node:crypto";
import { type Config, loadConfig } from "../src/config.js";
import { bootstrapDatabases, dropDatabases, moduleUrl } from "../src/shared/bootstrap.js";
import { type Databases, MODULES, type ModuleName, openDatabases, closeDatabases } from "../src/shared/db.js";
import { migrate } from "../src/shared/migrate.js";

export const ADMIN_URL = process.env.TEST_ADMIN_DATABASE_URL ?? "postgres://postgres:postgres@localhost:5432/postgres";
export const TENANT = "11111111-1111-4111-8111-111111111111";
export const APP_URL = "https://erp.test";

const pw = () => randomBytes(18).toString("base64url");

export interface TestDb {
  prefix: string;
  urls: Record<ModuleName, { app: string; owner: string; appUser: string }>;
  dbs: Databases;
  close(): Promise<void>;
}

export async function createTestDb(): Promise<TestDb> {
  const prefix = `t${randomBytes(4).toString("hex")}_`;
  const passwords = Object.fromEntries(MODULES.map((m) => [m, { owner: pw(), app: pw() }])) as Record<ModuleName, { owner: string; app: string }>;
  await bootstrapDatabases(ADMIN_URL, prefix, passwords);
  const urls = {} as TestDb["urls"];
  for (const m of MODULES) {
    const db = `${prefix}${m}`;
    urls[m] = { owner: moduleUrl(ADMIN_URL, db, `${db}_owner`, passwords[m].owner), app: moduleUrl(ADMIN_URL, db, `${db}_app`, passwords[m].app), appUser: `${db}_app` };
    await migrate(m, urls[m].owner);
  }
  const dbs = openDatabases({ platform: urls.platform.app, procurement: urls.procurement.app, store: urls.store.app });
  return {
    prefix,
    urls,
    dbs,
    async close() {
      await closeDatabases(dbs);
      await dropDatabases(ADMIN_URL, prefix);
    },
  };
}

export function testConfig(t: TestDb, extra: Record<string, string> = {}): Config {
  return loadConfig({
    NODE_ENV: "test",
    APP_BASE_URL: APP_URL,
    LOG_LEVEL: "silent",
    DATABASE_URL_PLATFORM: t.urls.platform.app,
    DATABASE_URL_PROCUREMENT: t.urls.procurement.app,
    DATABASE_URL_STORE: t.urls.store.app,
    SESSION_SECRETS: "s".repeat(40),
    DEVICE_SECRETS: "d".repeat(40),
    CODE_PEPPERS: "p".repeat(40),
    ENTRA_TENANT_ID: TENANT,
    ENTRA_CLIENT_ID: "test-client",
    ENTRA_CLIENT_SECRET: "test-secret",
    ENTRA_REDIRECT_URI: `${APP_URL}/auth/callback`,
    MAIL_TRANSPORT: "memory",
    APP_ENV: "test",
    ALLOWED_EMAIL_DOMAINS: "example.test",
    ...extra,
  });
}

/** A controllable clock. */
export function clock(start = new Date("2026-12-07T08:00:00Z")) {
  let t = start.getTime();
  return { now: () => new Date(t), advance: (ms: number) => { t += ms; }, set: (d: Date) => { t = d.getTime(); } };
}

export const MIN = 60_000;
export const HOUR = 3_600_000;
