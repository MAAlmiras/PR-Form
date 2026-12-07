import { loadConfig } from "../config.js";
import { verifyAuditChain } from "../shared/audit.js";
import { closeDatabases, openDatabases } from "../shared/db.js";

const config = loadConfig();
const dbs = openDatabases({ platform: config.DATABASE_URL_PLATFORM, procurement: config.DATABASE_URL_PROCUREMENT, store: config.DATABASE_URL_STORE });
const res = await verifyAuditChain(dbs.platform);
console.log(JSON.stringify(res));
await closeDatabases(dbs);
process.exit(res.ok ? 0 : 1);
