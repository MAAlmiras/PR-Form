/**
 * Email codes (PLT-08, SEC-03, SEC2-09): 6 digits from a CSPRNG, valid 10 minutes, single use, bound to
 * user + purpose + binding (for signing: document revision and action). Stored only as an HMAC with a secret
 * pepper and compared in constant time. 5 wrong tries lock that purpose for 15 minutes. A new code cancels the
 * previous one of the same purpose; resend after 30 seconds and at most 5 codes an hour per purpose, and at most
 * 15 codes an hour per user across purposes (SEC2-09, B1A-SEC-09).
 */
import { type Kysely, sql } from "kysely";
import { canonicalJson } from "../../shared/canonical.js";
import { hmac, hmacMatchesAny, randomDigits, sha256Hex } from "../../shared/crypto.js";
import type { PlatformDb } from "../../shared/db.js";

export const CODE_RULES = { ttlMinutes: 10, maxFailures: 5, lockMinutes: 15, resendSeconds: 30, perHour: 5, perHourAllPurposes: 15 } as const;

/** Run inside the caller's transaction when there is one, otherwise in a new one. */
function inTrx<T>(db: Kysely<PlatformDb>, fn: (trx: Kysely<PlatformDb>) => Promise<T>): Promise<T> {
  return db.isTransaction ? fn(db) : db.transaction().execute(fn);
}

export type CodePurpose = "device" | "sign" | "sign_window" | "delegation";

export type IssueResult = { ok: true; code: string; expiresAt: Date } | { ok: false; reason: "locked" | "too_soon" | "hourly_limit"; retryAt: Date };
export type VerifyResult = { ok: true } | { ok: false; reason: "locked" | "invalid" | "expired" | "none"; retryAt?: Date };

export function bindingHash(userId: string, purpose: CodePurpose, binding: Record<string, string>): string {
  return sha256Hex(canonicalJson({ userId, purpose, binding }));
}

const macInput = (binding: string, code: string) => `${binding}|${code}`;
const addMs = (d: Date, ms: number) => new Date(d.getTime() + ms);

async function lockRow(trx: Kysely<PlatformDb>, userId: string, purpose: string) {
  await trx.insertInto("code_lock").values({ user_id: userId, purpose, failures: 0, locked_until: null }).onConflict((oc) => oc.doNothing()).execute();
  return trx.selectFrom("code_lock").selectAll().where("user_id", "=", userId).where("purpose", "=", purpose).forUpdate().executeTakeFirstOrThrow();
}

export async function issueCode(
  db: Kysely<PlatformDb>,
  p: { userId: string; purpose: CodePurpose; binding: string; peppers: string[]; now: Date },
): Promise<IssueResult> {
  return inTrx(db, async (trx) => {
    const lock = await lockRow(trx, p.userId, p.purpose);
    if (lock.locked_until && lock.locked_until > p.now) return { ok: false, reason: "locked", retryAt: lock.locked_until };

    const lastHour = await trx
      .selectFrom("email_code")
      .select(["created_at", "purpose"])
      .where("user_id", "=", p.userId)
      .where("created_at", ">", addMs(p.now, -3600_000))
      .orderBy("created_at", "desc")
      .execute();
    if (lastHour.length >= CODE_RULES.perHourAllPurposes) {
      return { ok: false, reason: "hourly_limit", retryAt: addMs(lastHour[lastHour.length - 1]!.created_at, 3600_000) };
    }
    const recent = lastHour.filter((r) => r.purpose === p.purpose);
    const newest = recent[0];
    if (newest && newest.created_at > addMs(p.now, -CODE_RULES.resendSeconds * 1000)) {
      return { ok: false, reason: "too_soon", retryAt: addMs(newest.created_at, CODE_RULES.resendSeconds * 1000) };
    }
    if (recent.length >= CODE_RULES.perHour) {
      const oldest = recent[recent.length - 1]!;
      return { ok: false, reason: "hourly_limit", retryAt: addMs(oldest.created_at, 3600_000) };
    }

    await trx
      .updateTable("email_code")
      .set({ cancelled_at: p.now })
      .where("user_id", "=", p.userId)
      .where("purpose", "=", p.purpose)
      .where("consumed_at", "is", null)
      .where("cancelled_at", "is", null)
      .execute();

    const code = randomDigits(6);
    const expiresAt = addMs(p.now, CODE_RULES.ttlMinutes * 60_000);
    await trx
      .insertInto("email_code")
      .values({
        user_id: p.userId,
        purpose: p.purpose,
        binding_hash: p.binding,
        code_mac: hmac(p.peppers[0]!, macInput(p.binding, code)),
        created_at: p.now,
        expires_at: expiresAt,
        consumed_at: null,
        cancelled_at: null,
      })
      .execute();
    return { ok: true, code, expiresAt };
  });
}

export async function verifyCode(
  db: Kysely<PlatformDb>,
  p: { userId: string; purpose: CodePurpose; binding: string; code: string; peppers: string[]; now: Date },
): Promise<VerifyResult> {
  return inTrx(db, async (trx) => {
    const lock = await lockRow(trx, p.userId, p.purpose);
    if (lock.locked_until && lock.locked_until > p.now) return { ok: false, reason: "locked", retryAt: lock.locked_until };

    // The open code for exactly this binding (document revision and action, or browser session).
    const open = await trx
      .selectFrom("email_code")
      .selectAll()
      .where("user_id", "=", p.userId)
      .where("purpose", "=", p.purpose)
      .where("binding_hash", "=", p.binding)
      .where("consumed_at", "is", null)
      .where("cancelled_at", "is", null)
      .orderBy("created_at", "desc")
      .limit(1)
      .forUpdate()
      .executeTakeFirst();
    if (!open) return { ok: false, reason: "none" };
    if (open.expires_at <= p.now) return { ok: false, reason: "expired" };

    const good = /^\d{6}$/.test(p.code) && hmacMatchesAny(p.peppers, macInput(p.binding, p.code), open.code_mac);
    if (good) {
      await trx.updateTable("email_code").set({ consumed_at: p.now }).where("id", "=", open.id).execute();
      await trx.updateTable("code_lock").set({ failures: 0, locked_until: null }).where("user_id", "=", p.userId).where("purpose", "=", p.purpose).execute();
      return { ok: true };
    }

    const failures = lock.failures + 1;
    await trx.updateTable("email_code").set({ attempts: sql`attempts + 1` }).where("id", "=", open.id).execute();
    if (failures >= CODE_RULES.maxFailures) {
      const until = addMs(p.now, CODE_RULES.lockMinutes * 60_000);
      await trx.updateTable("code_lock").set({ failures: 0, locked_until: until }).where("user_id", "=", p.userId).where("purpose", "=", p.purpose).execute();
      await trx.updateTable("email_code").set({ cancelled_at: p.now }).where("id", "=", open.id).execute();
      return { ok: false, reason: "locked", retryAt: until };
    }
    await trx.updateTable("code_lock").set({ failures }).where("user_id", "=", p.userId).where("purpose", "=", p.purpose).execute();
    return { ok: false, reason: "invalid" };
  });
}
