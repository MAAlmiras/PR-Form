import { join } from "node:path";
import { buildApp } from "./app.js";
import { loadConfig } from "./config.js";
import { type EventTables, openDatabases } from "./shared/db.js";
import type { Kysely } from "kysely";
import { dispatchOutbox } from "./shared/events.js";
import { DevFileTransport, GraphTransportNotReady, type MailTransport, MemoryTransport } from "./shared/mail.js";

const config = loadConfig();
const dbs = openDatabases({ platform: config.DATABASE_URL_PLATFORM, procurement: config.DATABASE_URL_PROCUREMENT, store: config.DATABASE_URL_STORE });
const mail: MailTransport =
  config.MAIL_TRANSPORT === "graph" ? new GraphTransportNotReady() : config.MAIL_TRANSPORT === "memory" ? new MemoryTransport() : new DevFileTransport(join(process.cwd(), ".dev-mail"));

const app = await buildApp({ config, dbs, mail });

// Outbox delivery loop. Handlers for cross-module events are added with the modules in later phases.
const handlers = { "*": async () => {} };
const timer = setInterval(() => {
  for (const db of [dbs.platform, dbs.procurement, dbs.store] as unknown as Kysely<EventTables>[]) {
    dispatchOutbox(db, handlers, { onAlert: (topic, attempts, error) => app.log.error({ topic, attempts, error }, "outbox.alert") }).catch((e) =>
      app.log.error({ err: (e as Error).message }, "outbox dispatch failed"),
    );
  }
}, 2000);

const stop = async () => {
  clearInterval(timer);
  await app.close();
  process.exit(0);
};
process.on("SIGTERM", stop);
process.on("SIGINT", stop);

await app.listen({ port: config.PORT, host: "0.0.0.0" });
