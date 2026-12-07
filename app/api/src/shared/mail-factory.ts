/** Picks the mail adapter from MAIL_TRANSPORT (D-108). One setting switches the stand-in to Microsoft 365. */
import type { Config } from "../config.js";
import type { Databases } from "./db.js";
import { GraphMailTransport } from "./graph-mail.js";
import { DevFileTransport, type MailTransport, MemoryTransport, OutboxTransport } from "./mail.js";

export function mailTransportFor(config: Config, dbs: Databases, devDir: string): MailTransport {
  switch (config.MAIL_TRANSPORT) {
    case "graph":
      return new GraphMailTransport({
        tenantId: config.GRAPH_TENANT_ID!,
        clientId: config.GRAPH_CLIENT_ID!,
        certPem: config.GRAPH_CLIENT_CERT_PEM!,
        keyPem: config.GRAPH_CLIENT_KEY_PEM!,
      });
    case "outbox":
      return new OutboxTransport(dbs.platform);
    case "memory":
      return new MemoryTransport();
    default:
      return new DevFileTransport(devDir);
  }
}
