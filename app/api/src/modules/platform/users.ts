/**
 * Users, roles and companies (PLT-04, D-58, D-90). Users are never deleted, only deactivated.
 * A role applies in every company the user is assigned to. A super admin cannot change their own roles.
 */
import type { Landing, RegisterUserBody, Role } from "@almiras/contracts";
import { type Kysely, sql } from "kysely";
import { audit } from "../../shared/audit.js";
import type { PlatformDb } from "../../shared/db.js";
import { recordEvent } from "../../shared/events.js";
import { revokeUser } from "./sessions.js";

export class DomainError extends Error {
  constructor(readonly code: string, message: string, readonly status = 400) {
    super(message);
  }
}

export interface UserContext {
  id: string;
  email: string;
  displayName: string;
  jobTitle: string | null;
  locale: "en" | "ar";
  roles: Role[];
  companyIds: string[];
}

export async function findUserByEntra(db: Kysely<PlatformDb>, tenantId: string, objectId: string) {
  return db
    .selectFrom("app_user")
    .select(["id", "active", "email"])
    .where("entra_tenant_id", "=", tenantId)
    .where("entra_object_id", "=", objectId)
    .executeTakeFirst();
}

export async function loadUser(db: Kysely<PlatformDb>, userId: string): Promise<UserContext | null> {
  const u = await db.selectFrom("app_user").selectAll().where("id", "=", userId).where("active", "=", true).executeTakeFirst();
  if (!u) return null;
  const roles = (await db.selectFrom("user_role").select("role").where("user_id", "=", userId).where("revoked_at", "is", null).execute()).map((r) => r.role as Role);
  const companyIds = (await db.selectFrom("user_company").select("company_id").where("user_id", "=", userId).where("revoked_at", "is", null).execute()).map(
    (r) => r.company_id,
  );
  return { id: u.id, email: u.email, displayName: u.display_name, jobTitle: u.job_title, locale: u.locale, roles, companyIds };
}

/** Landing module after sign-in (PLT-05): the first match in this order. */
const LANDING_ORDER: [Role, Landing][] = [
  ["store_manager", "store.waiting"],
  ["procurement_manager", "procurement.received"],
  ["applicant", "procurement.my-requests"],
  ["viewer", "viewer.lists"],
  ["super_admin", "admin"],
];
export function landingFor(roles: Role[]): Landing {
  for (const [role, landing] of LANDING_ORDER) if (roles.includes(role)) return landing;
  return "viewer.lists";
}

interface Actor {
  userId: string | null;
  ip?: string | null;
  userAgent?: string | null;
}

export async function registerUser(
  db: Kysely<PlatformDb>,
  tenantId: string | null,
  body: RegisterUserBody,
  actor: Actor,
  allowedDomains: string[],
): Promise<string> {
  const domain = body.email.toLowerCase().split("@")[1] ?? "";
  if (!allowedDomains.includes(domain)) throw new DomainError("email_domain", "The email must be in one of the group's domains.");
  if (body.entraObjectId && !tenantId) throw new DomainError("no_tenant", "Microsoft 365 is not connected yet; register the user by email only.");
  return db.transaction().execute(async (trx) => {
    const byEmail = await trx.selectFrom("app_user").select("id").where(sql<string>`lower(email)`, "=", body.email.toLowerCase()).executeTakeFirst();
    if (byEmail) throw new DomainError("user_exists", "A user with this email is already registered.", 409);
    if (body.entraObjectId) {
      const exists = await trx
        .selectFrom("app_user")
        .select("id")
        .where("entra_tenant_id", "=", tenantId)
        .where("entra_object_id", "=", body.entraObjectId)
        .executeTakeFirst();
      if (exists) throw new DomainError("user_exists", "This Microsoft 365 account is already registered.", 409);
    }
    const companies = await trx.selectFrom("company").select("id").where("id", "in", body.companyIds).execute();
    if (companies.length !== new Set(body.companyIds).size) throw new DomainError("unknown_company", "One of the companies does not exist.");

    const { id } = await trx
      .insertInto("app_user")
      .values({
        entra_tenant_id: body.entraObjectId ? tenantId : null,
        entra_object_id: body.entraObjectId,
        email: body.email.toLowerCase(),
        display_name: body.displayName,
        job_title: body.jobTitle,
        locale: body.locale,
        deactivated_at: null,
        odoo_id: null,
        created_by: actor.userId,
      })
      .returning("id")
      .executeTakeFirstOrThrow();
    await trx.insertInto("user_role").values([...new Set(body.roles)].map((role) => ({ user_id: id, role, granted_by: actor.userId, revoked_at: null, revoked_by: null }))).execute();
    await trx
      .insertInto("user_company")
      .values([...new Set(body.companyIds)].map((company_id) => ({ user_id: id, company_id, granted_by: actor.userId, revoked_at: null, revoked_by: null })))
      .execute();
    await recordEvent(trx, { aggregateType: "user", aggregateId: id, type: "platform.user.registered", payload: { roles: body.roles, companyIds: body.companyIds }, actorUserId: actor.userId });
    await audit(trx, { action: "user.register", entityType: "user", entityId: id, actorUserId: actor.userId, details: { email: body.email, roles: body.roles, companyIds: body.companyIds }, ip: actor.ip, userAgent: actor.userAgent });
    return id;
  });
}

export async function setRoles(db: Kysely<PlatformDb>, userId: string, roles: Role[], actor: Actor, now: Date): Promise<void> {
  if (actor.userId === userId) throw new DomainError("self_change", "You cannot change your own roles.", 403);
  await db.transaction().execute(async (trx) => {
    const user = await trx.selectFrom("app_user").select("id").where("id", "=", userId).where("active", "=", true).forUpdate().executeTakeFirst();
    if (!user) throw new DomainError("not_found", "Active user not found.", 404);
    const before = (await trx.selectFrom("user_role").select("role").where("user_id", "=", userId).where("revoked_at", "is", null).execute()).map((r) => r.role as Role);
    const wanted = [...new Set(roles)];
    const removed = before.filter((r) => !wanted.includes(r));
    const added = wanted.filter((r) => !before.includes(r));
    if (removed.length) {
      await trx
        .updateTable("user_role")
        .set({ revoked_at: now, revoked_by: actor.userId })
        .where("user_id", "=", userId)
        .where("role", "in", removed)
        .where("revoked_at", "is", null)
        .execute();
    }
    if (added.length) {
      await trx.insertInto("user_role").values(added.map((role) => ({ user_id: userId, role, granted_by: actor.userId, revoked_at: null, revoked_by: null }))).execute();
    }
    await recordEvent(trx, { aggregateType: "user", aggregateId: userId, type: "platform.user.roles_changed", payload: { before, after: roles }, actorUserId: actor.userId });
    await audit(trx, { action: "user.roles", entityType: "user", entityId: userId, actorUserId: actor.userId, details: { before, after: roles }, ip: actor.ip, userAgent: actor.userAgent });
  });
}

export async function deactivateUser(db: Kysely<PlatformDb>, userId: string, actor: Actor, now: Date): Promise<void> {
  if (actor.userId === userId) throw new DomainError("self_change", "You cannot deactivate yourself.", 403);
  await db.transaction().execute(async (trx) => {
    const res = await trx.updateTable("app_user").set({ active: false, deactivated_at: now }).where("id", "=", userId).where("active", "=", true).executeTakeFirst();
    if (!res.numUpdatedRows) throw new DomainError("not_found", "Active user not found.", 404);
    await revokeUser(trx, userId, now);
    await recordEvent(trx, { aggregateType: "user", aggregateId: userId, type: "platform.user.deactivated", payload: {}, actorUserId: actor.userId });
    await audit(trx, { action: "user.deactivate", entityType: "user", entityId: userId, actorUserId: actor.userId, ip: actor.ip, userAgent: actor.userAgent });
  });
}
