/** Migration job: runs with the owner connections only (MIGRATION_DATABASE_URL_*). */
import { MODULES } from "../shared/db.js";
import { migrate } from "../shared/migrate.js";

for (const m of MODULES) {
  const url = process.env[`MIGRATION_DATABASE_URL_${m.toUpperCase()}`];
  if (!url) throw new Error(`MIGRATION_DATABASE_URL_${m.toUpperCase()} is not set`);
  const done = await migrate(m, url, (msg) => console.log(msg));
  console.log(`${m}: ${done.length} migration(s) applied`);
}
