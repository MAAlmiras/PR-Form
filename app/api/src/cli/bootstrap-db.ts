/**
 * One-time database set-up with a superuser connection: creates the three databases and their roles.
 * ADMIN_DATABASE_URL, optional DB_PREFIX, and the passwords PLATFORM_OWNER_PASSWORD, PLATFORM_APP_PASSWORD,
 * PROCUREMENT_OWNER_PASSWORD, PROCUREMENT_APP_PASSWORD, STORE_OWNER_PASSWORD, STORE_APP_PASSWORD.
 */
import { bootstrapDatabases } from "../shared/bootstrap.js";
import { MODULES, type ModuleName } from "../shared/db.js";

const admin = process.env.ADMIN_DATABASE_URL;
if (!admin) throw new Error("ADMIN_DATABASE_URL is not set");
const need = (k: string) => {
  const v = process.env[k];
  if (!v || v.length < 16) throw new Error(`${k} must be set (at least 16 characters)`);
  return v;
};
const passwords = Object.fromEntries(
  MODULES.map((m) => [m, { owner: need(`${m.toUpperCase()}_OWNER_PASSWORD`), app: need(`${m.toUpperCase()}_APP_PASSWORD`) }]),
) as Record<ModuleName, { owner: string; app: string }>;
await bootstrapDatabases(admin, process.env.DB_PREFIX ?? "", passwords);
console.log("databases and roles ready");
