/**
 * Registers the first super admin, before anyone can use the admin screens.
 * Usage: pnpm create-user <entra-object-id|-> <email> "<display name>" [company codes, default all]
 * Use "-" for the object ID until Microsoft 365 is connected (D-108).
 */
import { loadConfig } from "../config.js";
import { closeDatabases, openDatabases } from "../shared/db.js";
import { registerUser } from "../modules/platform/users.js";

const [oid, email, name, codes] = process.argv.slice(2);
if (!oid || !email || !name) throw new Error('usage: create-user <entra-object-id> <email> "<display name>" [LZ,AM]');
const config = loadConfig();
const dbs = openDatabases({ platform: config.DATABASE_URL_PLATFORM, procurement: config.DATABASE_URL_PROCUREMENT, store: config.DATABASE_URL_STORE });
let q = dbs.platform.selectFrom("company").select("id");
if (codes) q = q.where("code", "in", codes.split(","));
const companyIds = (await q.execute()).map((c) => c.id);
const id = await registerUser(
  dbs.platform,
  config.ENTRA_TENANT_ID ?? null,
  { entraObjectId: oid === "-" ? null : oid, email, displayName: name, jobTitle: null, locale: "ar", roles: ["super_admin"], companyIds },
  { userId: null, ip: null, userAgent: "cli" },
  config.ALLOWED_EMAIL_DOMAINS,
);
console.log(`super admin registered: ${id}`);
await closeDatabases(dbs);
