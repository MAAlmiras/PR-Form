/**
 * Company settings (PLT-03), function mailboxes (PLT-10, D-103), departments and projects (PLT-15, A-28).
 * Settings are versioned: a change inserts a new version, so a PDF made earlier can always be explained.
 * Departments and projects are switched off, never deleted.
 */
import { CompanySettingsChange, Mailboxes, NewDepartment, NewProject } from "@almiras/contracts";
import type { FastifyInstance, FastifyRequest } from "fastify";
import { sql } from "kysely";
import { audit } from "../../shared/audit.js";
import { recordEvent } from "../../shared/events.js";
import { handleDomainError, idOf } from "./admin.js";
import { type PlatformDeps, requireUser } from "./auth.js";
import { DomainError } from "./users.js";

const LOCK_SETTINGS = 727_201;

function actorOf(req: FastifyRequest) {
  return { actorUserId: req.user!.id, ip: req.ip ?? null, userAgent: req.headers["user-agent"]?.slice(0, 300) ?? null };
}

const FIELD_MAP = {
  legalNameEn: "legal_name_en",
  legalNameAr: "legal_name_ar",
  crNumber: "cr_number",
  addressEn: "address_en",
  addressAr: "address_ar",
  colorPrimary: "color_primary",
  colorAccent: "color_accent",
  colorTint: "color_tint",
  colorTextAccent: "color_text_accent",
  documentFont: "document_font",
  procurementEnabled: "procurement_enabled",
} as const;

/** Companies the request's user may act on (super admin: all). */
function canSeeCompany(req: FastifyRequest, companyId: string): boolean {
  const u = req.user!;
  return u.roles.includes("super_admin") || u.companyIds.includes(companyId);
}

export function registerSettingsRoutes(app: FastifyInstance, deps: PlatformDeps): void {
  const db = deps.dbs.platform;

  app.get<{ Params: { id: string } }>("/api/platform/companies/:id/settings", { preHandler: requireUser() }, async (req, reply) => {
    const id = idOf(req, reply);
    if (!id) return reply;
    if (!canSeeCompany(req, id)) return reply.code(404).send({ error: "not_found", message: "Company not found." });
    const s = await db.selectFrom("company_settings").selectAll().where("company_id", "=", id).orderBy("version", "desc").limit(1).executeTakeFirst();
    if (!s) return reply.code(404).send({ error: "not_found", message: "Company not found." });
    return s;
  });

  app.post<{ Params: { id: string } }>("/api/platform/companies/:id/settings", { preHandler: requireUser("super_admin") }, async (req, reply) => {
    const id = idOf(req, reply);
    if (!id) return reply;
    const body = CompanySettingsChange.safeParse(req.body);
    if (!body.success) return reply.code(400).send({ error: "invalid", message: body.error.issues.map((i) => i.message).join("; ") });
    try {
      const version = await db.transaction().execute(async (trx) => {
        await sql`SELECT pg_advisory_xact_lock(${LOCK_SETTINGS}, hashtext(${id}))`.execute(trx);
        const cur = await trx.selectFrom("company_settings").selectAll().where("company_id", "=", id).orderBy("version", "desc").limit(1).executeTakeFirst();
        if (!cur) throw new DomainError("not_found", "Company not found.", 404);
        const changes: Record<string, unknown> = {};
        for (const [k, col] of Object.entries(FIELD_MAP)) {
          const v = (body.data as Record<string, unknown>)[k];
          if (v !== undefined) changes[col] = v;
        }
        const { id: _old, created_at: _c, ...rest } = cur;
        const next = { ...rest, ...changes, version: cur.version + 1, created_by: req.user!.id };
        await trx.insertInto("company_settings").values(next).execute();
        await recordEvent(trx, { aggregateType: "company", aggregateId: id, type: "platform.company.settings_changed", payload: { version: next.version, fields: Object.keys(changes) }, actorUserId: req.user!.id });
        await audit(trx, { action: "company.settings", entityType: "company", entityId: id, companyId: id, details: { version: next.version, changes }, ...actorOf(req) });
        return next.version;
      });
      return reply.code(201).send({ version });
    } catch (e) {
      return handleDomainError(e, reply);
    }
  });

  app.get("/api/platform/settings/mailboxes", { preHandler: requireUser("super_admin") }, async () => {
    const row = await db.selectFrom("platform_setting").select(["value", "version"]).where("key", "=", "mailboxes").orderBy("version", "desc").limit(1).executeTakeFirstOrThrow();
    return { ...(row.value as object), version: row.version };
  });

  app.put("/api/platform/settings/mailboxes", { preHandler: requireUser("super_admin") }, async (req, reply) => {
    const body = Mailboxes.safeParse(req.body);
    if (!body.success) return reply.code(400).send({ error: "invalid", message: "Three valid email addresses are needed." });
    const domains = deps.config.ALLOWED_EMAIL_DOMAINS;
    if (Object.values(body.data).some((e) => !domains.includes(e.toLowerCase().split("@")[1] ?? ""))) {
      return reply.code(400).send({ error: "email_domain", message: "Mailboxes must be in one of the group's domains." });
    }
    const version = await db.transaction().execute(async (trx) => {
      await sql`SELECT pg_advisory_xact_lock(${LOCK_SETTINGS}, 0)`.execute(trx);
      const cur = await trx.selectFrom("platform_setting").select("version").where("key", "=", "mailboxes").orderBy("version", "desc").limit(1).executeTakeFirstOrThrow();
      const v = cur.version + 1;
      await trx.insertInto("platform_setting").values({ key: "mailboxes", version: v, value: JSON.stringify(body.data), created_by: req.user!.id }).execute();
      await audit(trx, { action: "platform.mailboxes", entityType: "platform_setting", entityId: "mailboxes", details: { version: v, ...body.data }, ...actorOf(req) });
      return v;
    });
    return { version };
  });

  app.get<{ Querystring: { companyId?: string } }>("/api/platform/departments", { preHandler: requireUser() }, async (req) => {
    let q = db.selectFrom("department").selectAll().orderBy("name_en");
    if (req.query.companyId) q = q.where("company_id", "=", req.query.companyId);
    if (!req.user!.roles.includes("super_admin")) q = req.user!.companyIds.length ? q.where("company_id", "in", req.user!.companyIds) : q.where(sql<boolean>`false`);
    return q.execute();
  });

  app.post("/api/platform/departments", { preHandler: requireUser("super_admin") }, async (req, reply) => {
    const body = NewDepartment.safeParse(req.body);
    if (!body.success) return reply.code(400).send({ error: "invalid", message: body.error.issues.map((i) => i.message).join("; ") });
    const id = await db.transaction().execute(async (trx) => {
      const { id } = await trx
        .insertInto("department")
        .values({ company_id: body.data.companyId, name_en: body.data.nameEn, name_ar: body.data.nameAr, odoo_id: null })
        .returning("id")
        .executeTakeFirstOrThrow();
      await audit(trx, { action: "department.create", entityType: "department", entityId: id, companyId: body.data.companyId, details: body.data, ...actorOf(req) });
      return id;
    });
    return reply.code(201).send({ id });
  });

  app.get<{ Querystring: { companyId?: string } }>("/api/platform/projects", { preHandler: requireUser() }, async (req) => {
    let q = db.selectFrom("project").selectAll().orderBy("number");
    if (req.query.companyId) q = q.where("company_id", "=", req.query.companyId);
    if (!req.user!.roles.includes("super_admin")) q = req.user!.companyIds.length ? q.where("company_id", "in", req.user!.companyIds) : q.where(sql<boolean>`false`);
    return q.execute();
  });

  app.post("/api/platform/projects", { preHandler: requireUser("super_admin") }, async (req, reply) => {
    const body = NewProject.safeParse(req.body);
    if (!body.success) return reply.code(400).send({ error: "invalid", message: body.error.issues.map((i) => i.message).join("; ") });
    const dup = await db.selectFrom("project").select("id").where("company_id", "=", body.data.companyId).where("number", "=", body.data.number).executeTakeFirst();
    if (dup) return reply.code(409).send({ error: "project_exists", message: "A project with this number already exists." });
    const id = await db.transaction().execute(async (trx) => {
      const { id } = await trx
        .insertInto("project")
        .values({ company_id: body.data.companyId, number: body.data.number, name_en: body.data.nameEn, name_ar: body.data.nameAr, odoo_id: null })
        .returning("id")
        .executeTakeFirstOrThrow();
      await audit(trx, { action: "project.create", entityType: "project", entityId: id, companyId: body.data.companyId, details: body.data, ...actorOf(req) });
      return id;
    });
    return reply.code(201).send({ id });
  });

  for (const table of ["department", "project"] as const) {
    app.post<{ Params: { id: string } }>(`/api/platform/${table}s/:id/deactivate`, { preHandler: requireUser("super_admin") }, async (req, reply) => {
      const id = idOf(req, reply);
      if (!id) return reply;
      const done = await db.transaction().execute(async (trx) => {
        const r = await trx.updateTable(table).set({ active: false }).where("id", "=", id).where("active", "=", true).returning("company_id").executeTakeFirst();
        if (!r) return false;
        await audit(trx, { action: `${table}.deactivate`, entityType: table, entityId: id, companyId: r.company_id, ...actorOf(req) });
        return true;
      });
      return done ? { ok: true } : reply.code(404).send({ error: "not_found", message: "Not found or already inactive." });
    });
  }
}
