/** Administration routes for the super admin (PLT-03, PLT-04, PLT-12), and company lists scoped by user (SEC-02). */
import { RegisterUserBody, SetRolesBody } from "@almiras/contracts";
import { sql } from "kysely";
import { z } from "zod";
import type { FastifyInstance, FastifyReply, FastifyRequest } from "fastify";
import { verifyAuditChain } from "../../shared/audit.js";
import { type PlatformDeps, requireUser } from "./auth.js";
import { DomainError, deactivateUser, registerUser, setRoles } from "./users.js";

function actor(req: FastifyRequest) {
  return { userId: req.user!.id, ip: req.ip ?? null, userAgent: req.headers["user-agent"]?.slice(0, 300) ?? null };
}

const IdParam = z.object({ id: z.uuid() });

/** Validates :id before any query, so a bad id is a 400 and never a database error. */
export function idOf(req: FastifyRequest, reply: FastifyReply): string | null {
  const p = IdParam.safeParse(req.params);
  if (!p.success) {
    reply.code(400).send({ error: "invalid_id", message: "Invalid id." });
    return null;
  }
  return p.data.id;
}

export function handleDomainError(e: unknown, reply: FastifyReply) {
  if (e instanceof DomainError) return reply.code(e.status).send({ error: e.code, message: e.message });
  throw e;
}

export function registerAdminRoutes(app: FastifyInstance, deps: PlatformDeps): void {
  const db = deps.dbs.platform;

  /** Companies the user may see: all for the super admin, otherwise only assigned ones. */
  app.get("/api/platform/companies", { preHandler: requireUser() }, async (req) => {
    const u = req.user!;
    let q = db
      .selectFrom("company")
      .innerJoin("company_settings as s", "s.company_id", "company.id")
      .select(["company.id", "company.code", "company.kind", "company.name_en", "company.name_ar", "company.short_name_en", "company.short_name_ar", "s.version", "s.cr_number", "s.procurement_enabled"])
      .where("s.version", "=", (eb) => eb.selectFrom("company_settings as s2").select((e2) => e2.fn.max("s2.version").as("v")).whereRef("s2.company_id", "=", "company.id"))
      .orderBy("company.code");
    if (!u.roles.includes("super_admin")) {
      if (!u.companyIds.length) return [];
      q = q.where("company.id", "in", u.companyIds);
    }
    return q.execute();
  });

  app.get("/api/platform/users", { preHandler: requireUser("super_admin") }, async () => {
    return db
      .selectFrom("app_user")
      .select(["id", "email", "display_name", "job_title", "locale", "active", "created_at"])
      .orderBy("display_name")
      .execute();
  });

  app.post("/api/platform/users", { preHandler: requireUser("super_admin") }, async (req, reply) => {
    const body = RegisterUserBody.safeParse(req.body);
    if (!body.success) return reply.code(400).send({ error: "invalid", message: body.error.issues.map((i) => i.message).join("; ") });
    try {
      const id = await registerUser(db, deps.config.ENTRA_TENANT_ID ?? null, body.data, actor(req), deps.config.ALLOWED_EMAIL_DOMAINS);
      return reply.code(201).send({ id });
    } catch (e) {
      return handleDomainError(e, reply);
    }
  });

  app.put<{ Params: { id: string } }>("/api/platform/users/:id/roles", { preHandler: requireUser("super_admin") }, async (req, reply) => {
    const id = idOf(req, reply);
    if (!id) return reply;
    const body = SetRolesBody.safeParse(req.body);
    if (!body.success) return reply.code(400).send({ error: "invalid", message: "Give at least one valid role." });
    try {
      await setRoles(db, id, body.data.roles, actor(req), deps.now());
      return { ok: true };
    } catch (e) {
      return handleDomainError(e, reply);
    }
  });

  app.post<{ Params: { id: string } }>("/api/platform/users/:id/deactivate", { preHandler: requireUser("super_admin") }, async (req, reply) => {
    const id = idOf(req, reply);
    if (!id) return reply;
    try {
      await deactivateUser(db, id, actor(req), deps.now());
      return { ok: true };
    } catch (e) {
      return handleDomainError(e, reply);
    }
  });

  /**
   * Test mailbox (D-108): while mail is kept in the in-app outbox, each user reads their own messages here,
   * including the device code before the session is active. Not registered with Microsoft Graph.
   */
  if (deps.config.MAIL_TRANSPORT === "outbox") {
    app.get("/api/dev/mailbox", async (req, reply) => {
      if (!req.session) return reply.code(401).send({ error: "unauthenticated", message: "Sign in first." });
      const me = await db.selectFrom("app_user").select("email").where("id", "=", req.session.userId).executeTakeFirstOrThrow();
      return db
        .selectFrom("mail_message")
        .select(["id", "from_email", "subject", "body", "created_at"])
        .where(sql<string>`lower(to_email)`, "=", me.email.toLowerCase())
        .orderBy("created_at", "desc")
        .limit(20)
        .execute();
    });
  }

  app.get("/api/platform/audit/verify", { preHandler: requireUser("super_admin") }, async () => verifyAuditChain(db));
}
