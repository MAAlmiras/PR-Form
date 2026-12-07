import { join } from "node:path";
import { buildApp } from "./app.js";
import { loadConfig } from "./config.js";
import { closeDatabases, type EventTables, openDatabases } from "./shared/db.js";
import type { Kysely } from "kysely";
import { dispatchOutbox } from "./shared/events.js";
import { DevFileTransport, GraphTransportNotReady, type MailTransport, MemoryTransport } from "./shared/mail.js";

const config = loadConfig();
const dbs = openDatabases({ platform: config.DATABASE_URL_PLATFORM, procurement: config.DATABASE_URL_PROCUREMENT, store: config.DATABASE_URL_STORE });
const mail: MailTransport =
  config.MAIL_TRANSPORT === "graph" ? new GraphTransportNotReady() : config.MAIL_TRANSPORT === "memory" ? new MemoryTransport() : new DevFileTransport(join(process.cwd(), ".dev-mail"));

const app = await buildApp({ config, dbs, mail });

// Outbox delivery: one loop per database, never overlapping itself (B1A-ENG-01).
// Handlers for cross-module events are added with the modules in later phases.
const handlers = { "*": async () => {} };
let stopping = false;
const loops = ([dbs.platform, dbs.procurement, dbs.store] as unknown as Kysely<EventTables>[]).map(async (db) => {
  while (!stopping) {
    try {
      const r = await dispatchOutbox(db, handlers, { onAlert: (topic, attempts, error) => app.log.error({ topic, attempts, error }, "outbox.alert") });
      if (r.delivered + r.failed > 0) continue;
    } catch (e) {
      app.log.error({ err: (e as Error).message }, "outbox dispatch failed");
    }
    await new Promise((res) => setTimeout(res, 2000));
  }
});

const stop = async () => {
  stopping = true;
  await app.close();
  await Promise.all(loops);
  await closeDatabases(dbs);
  process.exit(0);
};
process.on("SIGTERM", stop);
process.on("SIGINT", stop);

await app.listen({ port: config.PORT, host: "0.0.0.0" });
