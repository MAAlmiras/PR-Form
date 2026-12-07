/**
 * Plain SQL migrations, forward-only, one folder per module database, run by the migration job
 * with the owner credentials only (SEC2-13). An advisory lock stops two runners colliding; a checksum
 * stops an applied file from being edited afterwards. Files pulled in with `-- @include` are part of that
 * checksum, so an included file is frozen once applied: change behaviour with a new migration.
 * A file whose first line is `-- @no-transaction` runs outside a transaction (for example CREATE INDEX CONCURRENTLY).
 */
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import pg from "pg";
import { sha256Hex } from "./crypto.js";
import type { ModuleName } from "./db.js";

/** The migrations folder at the package root, found from the source tree (tsx) or the build (dist/src). */
function findMigrationsDir(): string {
  if (process.env.MIGRATIONS_DIR) return resolve(process.env.MIGRATIONS_DIR);
  let dir = dirname(fileURLToPath(import.meta.url));
  for (let i = 0; i < 5; i++) {
    if (existsSync(join(dir, "migrations", "_shared"))) return join(dir, "migrations");
    dir = dirname(dir);
  }
  throw new Error("migrations folder not found; set MIGRATIONS_DIR");
}
export const MIGRATIONS_DIR = findMigrationsDir();
const LOCK_KEY = 727_001;

function load(file: string): string {
  return readFileSync(file, "utf8").replace(/^-- @include (\S+)\s*$/gm, (_m, rel: string) => readFileSync(join(MIGRATIONS_DIR, rel), "utf8"));
}

export function listMigrations(module: ModuleName): { version: string; sql: string; checksum: string }[] {
  const dir = join(MIGRATIONS_DIR, module);
  return readdirSync(dir)
    .filter((f) => /^\d{4}_[a-z0-9_]+\.sql$/.test(f))
    .sort()
    .map((f) => {
      const sql = load(join(dir, f));
      return { version: f.replace(/\.sql$/, ""), sql, checksum: sha256Hex(sql) };
    });
}

export async function migrate(module: ModuleName, ownerUrl: string, log: (m: string) => void = () => {}): Promise<string[]> {
  const client = new pg.Client({ connectionString: ownerUrl, application_name: "almiras-migrate" });
  await client.connect();
  const applied: string[] = [];
  try {
    await client.query("SELECT pg_advisory_lock($1)", [LOCK_KEY]);
    await client.query(`CREATE TABLE IF NOT EXISTS schema_migration (
      version text PRIMARY KEY, checksum text NOT NULL, applied_at timestamptz NOT NULL DEFAULT now())`);
    // The application must never be able to mark a migration as applied (B1A-SEC-02).
    await client.query(`DO $$ BEGIN EXECUTE format('REVOKE ALL ON schema_migration FROM %I', current_database() || '_app'); END $$`);
    const done = new Map((await client.query("SELECT version, checksum FROM schema_migration")).rows.map((r) => [r.version as string, r.checksum as string]));
    for (const m of listMigrations(module)) {
      const prev = done.get(m.version);
      if (prev) {
        if (prev !== m.checksum) throw new Error(`${module}/${m.version} was changed after it was applied`);
        continue;
      }
      const noTx = m.sql.startsWith("-- @no-transaction");
      try {
        if (!noTx) await client.query("BEGIN");
        await client.query(m.sql);
        await client.query("INSERT INTO schema_migration (version, checksum) VALUES ($1, $2)", [m.version, m.checksum]);
        if (!noTx) await client.query("COMMIT");
      } catch (e) {
        if (!noTx) await client.query("ROLLBACK");
        throw new Error(`${module}/${m.version} failed: ${(e as Error).message}`);
      }
      applied.push(m.version);
      log(`applied ${module}/${m.version}`);
    }
  } finally {
    await client.query("SELECT pg_advisory_unlock($1)", [LOCK_KEY]).catch(() => {});
    await client.end();
  }
  return applied;
}
