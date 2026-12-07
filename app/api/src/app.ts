/** Builds the Fastify app: one API holding the platform, procurement and store modules (PRD section 14). */
import cookie from "@fastify/cookie";
import helmet from "@fastify/helmet";
import rateLimit from "@fastify/rate-limit";
import fastifyStatic from "@fastify/static";
import Fastify, { type FastifyError, type FastifyInstance } from "fastify";
import { sql } from "kysely";
import type { Config } from "./config.js";
import type { Databases } from "./shared/db.js";
import type { MailTransport } from "./shared/mail.js";
import { registerAdminRoutes } from "./modules/platform/admin.js";
import { registerSettingsRoutes } from "./modules/platform/settings.js";
import { type PlatformDeps, registerAuthHooks, registerAuthRoutes } from "./modules/platform/auth.js";

export interface AppDeps {
  config: Config;
  dbs: Databases;
  mail: MailTransport;
  now?: () => Date;
}

/** Never log query strings (OIDC codes), cookies or tokens (SEC2, log redaction). */
const serializers = {
  req(req: { method: string; url: string; id: string }) {
    return { method: req.method, path: req.url.split("?")[0], id: req.id };
  },
};

export async function buildApp(d: AppDeps): Promise<FastifyInstance> {
  const app = Fastify({
    logger:
      d.config.LOG_LEVEL === "silent"
        ? false
        : { level: d.config.LOG_LEVEL, serializers, redact: { paths: ["req.headers.cookie", "req.headers.authorization", 'req.headers["x-csrf-token"]', 'res.headers["set-cookie"]'], remove: true } },
    trustProxy: (_address: string, hop: number) => hop < d.config.TRUST_PROXY_HOPS,
    bodyLimit: 1_048_576,
    genReqId: () => crypto.randomUUID(),
  });

  await app.register(helmet, {
    contentSecurityPolicy: {
      directives: {
        defaultSrc: ["'self'"],
        scriptSrc: ["'self'"],
        styleSrc: ["'self'"],
        imgSrc: ["'self'", "data:", "blob:"],
        connectSrc: ["'self'"],
        frameAncestors: ["'none'"],
        formAction: ["'self'", "https://login.microsoftonline.com"],
        objectSrc: ["'none'"],
        baseUri: ["'none'"],
      },
    },
    referrerPolicy: { policy: "no-referrer" },
    crossOriginResourcePolicy: { policy: "same-origin" },
    strictTransportSecurity: { maxAge: 31_536_000, includeSubDomains: true },
  });
  await app.register(cookie);
  // Per-IP limits on sign-in and code routes (SEC-03, B1A-SEC-01); routes opt in through config.rateLimit.
  await app.register(rateLimit, { global: false });

  const deps: PlatformDeps = { config: d.config, dbs: d.dbs, mail: d.mail, now: d.now ?? (() => new Date()) };

  app.get("/health", async () => ({ status: "ok" }));
  app.get("/ready", async (_req, reply) => {
    try {
      await Promise.all([sql`select 1`.execute(d.dbs.platform), sql`select 1`.execute(d.dbs.procurement), sql`select 1`.execute(d.dbs.store)]);
      return { status: "ready" };
    } catch {
      return reply.code(503).send({ status: "not_ready" });
    }
  });

  registerAuthHooks(app, deps);
  registerAuthRoutes(app, deps);
  registerAdminRoutes(app, deps);
  registerSettingsRoutes(app, deps);

  // The web app is served from the same origin as the API, so __Host- cookies and CSRF checks work unchanged.
  if (d.config.WEB_DIST_DIR) {
    await app.register(fastifyStatic, { root: d.config.WEB_DIST_DIR, wildcard: false, index: ["index.html"], maxAge: "1h" });
    app.setNotFoundHandler((req, reply) => {
      const path = req.url.split("?")[0] ?? "";
      if (req.method !== "GET" || path.startsWith("/api/") || path.startsWith("/auth/")) {
        return reply.code(404).send({ error: "not_found", message: "Not found." });
      }
      // Client-side routes (for example /device-check) all load the app shell.
      return reply.header("cache-control", "no-cache").sendFile("index.html");
    });
  }

  app.setErrorHandler((err: FastifyError, req, reply) => {
    req.log.error({ err: { message: err.message, code: err.code } }, "request failed");
    const status = err.statusCode && err.statusCode < 500 ? err.statusCode : 500;
    return reply.code(status).send({ error: status === 500 ? "internal" : "bad_request", message: status === 500 ? "Something went wrong." : err.message });
  });

  return app;
}
