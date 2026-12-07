/**
 * Creates the three databases and their roles on a PostgreSQL server (Railway, Docker or CI).
 * Run once with a superuser connection; the superuser is never given to the application.
 *
 * For each module m (database name = prefix + m):
 *   <db>_owner  owns the database and runs migrations
 *   <db>_app    used by the API: SELECT, INSERT, UPDATE only (no DELETE anywhere)
 *   CONNECT revoked from PUBLIC, so one module's roles cannot open another database.
 */
import { createHash, createHmac, pbkdf2Sync, randomBytes } from "node:crypto";
import pg from "pg";
import { MODULES, type ModuleName } from "./db.js";

export interface RolePasswords {
  owner: string;
  app: string;
}

/**
 * SCRAM-SHA-256 verifier computed here, so the clear password never reaches the server or its logs
 * (B1A-SEC-10). Same format PostgreSQL stores in pg_authid.
 */
export function scramVerifier(password: string, iterations = 4096): string {
  const salt = randomBytes(16);
  const salted = pbkdf2Sync(password.normalize("NFKC"), salt, iterations, 32, "sha256");
  const clientKey = createHmac("sha256", salted).update("Client Key").digest();
  const storedKey = createHash("sha256").update(clientKey).digest();
  const serverKey = createHmac("sha256", salted).update("Server Key").digest();
  return `SCRAM-SHA-256$${iterations}:${salt.toString("base64")}$${storedKey.toString("base64")}:${serverKey.toString("base64")}`;
}

const ident = (s: string) => {
  if (!/^[a-z_][a-z0-9_]*$/.test(s)) throw new Error(`unsafe identifier ${s}`);
  return `"${s}"`;
};

export async function bootstrapDatabases(adminUrl: string, prefix: string, passwords: Record<ModuleName, RolePasswords>): Promise<void> {
  const admin = new pg.Client({ connectionString: adminUrl });
  await admin.connect();
  try {
    for (const m of MODULES) {
      const db = `${prefix}${m}`;
      const owner = `${db}_owner`;
      const app = `${db}_app`;
      for (const [role, pw] of [[owner, passwords[m].owner], [app, passwords[m].app]] as const) {
        const exists = await admin.query("SELECT 1 FROM pg_roles WHERE rolname = $1", [role]);
        const lit = admin.escapeLiteral(scramVerifier(pw));
        await admin.query(exists.rowCount ? `ALTER ROLE ${ident(role)} LOGIN PASSWORD ${lit}` : `CREATE ROLE ${ident(role)} LOGIN PASSWORD ${lit}`);
      }
      // On managed servers (RDS) the admin is not a superuser and needs membership to act for the owner.
      const su = await admin.query("SELECT rolsuper FROM pg_roles WHERE rolname = current_user");
      if (!su.rows[0]?.rolsuper) await admin.query(`GRANT ${ident(owner)} TO current_user WITH SET TRUE`);
      const dbExists = await admin.query("SELECT 1 FROM pg_database WHERE datname = $1", [db]);
      if (!dbExists.rowCount) await admin.query(`CREATE DATABASE ${ident(db)} OWNER ${ident(owner)}`);
      await admin.query(`REVOKE CONNECT, TEMPORARY ON DATABASE ${ident(db)} FROM PUBLIC`);
      await admin.query(`GRANT CONNECT ON DATABASE ${ident(db)} TO ${ident(owner)}, ${ident(app)}`);

      const url = new URL(adminUrl);
      url.pathname = `/${db}`;
      const c = new pg.Client({ connectionString: url.toString() });
      await c.connect();
      try {
        await c.query("REVOKE CREATE ON SCHEMA public FROM PUBLIC");
        await c.query(`GRANT USAGE, CREATE ON SCHEMA public TO ${ident(owner)}`);
        await c.query(`GRANT USAGE ON SCHEMA public TO ${ident(app)}`);
        await c.query(`ALTER DEFAULT PRIVILEGES FOR ROLE ${ident(owner)} IN SCHEMA public GRANT SELECT, INSERT, UPDATE ON TABLES TO ${ident(app)}`);
        await c.query(`ALTER DEFAULT PRIVILEGES FOR ROLE ${ident(owner)} IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO ${ident(app)}`);
        await c.query(`ALTER DEFAULT PRIVILEGES FOR ROLE ${ident(owner)} IN SCHEMA public GRANT EXECUTE ON FUNCTIONS TO ${ident(app)}`);
      } finally {
        await c.end();
      }
    }
  } finally {
    await admin.end();
  }
}

export async function dropDatabases(adminUrl: string, prefix: string): Promise<void> {
  const admin = new pg.Client({ connectionString: adminUrl });
  await admin.connect();
  try {
    for (const m of MODULES) {
      const db = `${prefix}${m}`;
      await admin.query(`DROP DATABASE IF EXISTS ${ident(db)} WITH (FORCE)`);
      await admin.query(`DROP ROLE IF EXISTS ${ident(`${db}_owner`)}`);
      await admin.query(`DROP ROLE IF EXISTS ${ident(`${db}_app`)}`);
    }
  } finally {
    await admin.end();
  }
}

export function moduleUrl(baseUrl: string, db: string, user: string, password: string): string {
  const u = new URL(baseUrl);
  u.username = user;
  u.password = password;
  u.pathname = `/${db}`;
  return u.toString();
}
