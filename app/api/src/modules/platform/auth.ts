/**
 * Sign-in with Microsoft Entra ID (PLT-01), the new-device email code (PLT-02, A-05) and request guards.
 *
 * Flow: /auth/login -> Entra (authorization code + PKCE, state, nonce) -> /auth/callback.
 * The callback accepts only the group tenant, a registered active user matched on tenant ID + object ID,
 * and (when required) MFA in the token's amr claim. A browser without a trusted-device cookie gets a
 * pending session and an email code; the verified code replaces it with a new active session (session ID
 * rotation) and trusts the device for 30 days.
 */
import { DevSignInBody, DeviceCodeBody, type Role } from "@almiras/contracts";
import type { FastifyInstance, FastifyReply, FastifyRequest } from "fastify";
import * as oidc from "openid-client";
import { type Config, oidcIssuer } from "../../config.js";
import { auditNow } from "../../shared/audit.js";
import { hmacMatchesAny, safeEqual, sha256, signValue, unsignValue } from "../../shared/crypto.js";
import type { Databases } from "../../shared/db.js";
import { codeEmail, type MailTransport } from "../../shared/mail.js";
import { bindingHash, CODE_RULES, issueCode, verifyCode } from "./codes.js";
import {
  createSession,
  csrfToken,
  DEVICE_COOKIE,
  getSession,
  isTrustedDevice,
  OIDC_COOKIE,
  revokeSession,
  SESSION_COOKIE,
  SESSION_RULES,
  type SessionInfo,
  trustDevice,
} from "./sessions.js";
import { findUserByEntra, landingFor, loadUser, type UserContext } from "./users.js";

export interface PlatformDeps {
  config: Config;
  dbs: Databases;
  mail: MailTransport;
  now: () => Date;
}

declare module "fastify" {
  interface FastifyRequest {
    session: SessionInfo | null;
    user: UserContext | null;
  }
}

const cookieBase = { path: "/", httpOnly: true, secure: true, sameSite: "lax" as const };
/** Per-IP limits (B1A-SEC-01). */
const AUTH_LIMIT = { rateLimit: { max: 30, timeWindow: "1 minute" } };
const CODE_LIMIT = { rateLimit: { max: 10, timeWindow: "1 minute" } };

function originOf(value: string | undefined): string | undefined {
  if (!value) return undefined;
  try {
    return new URL(value).origin;
  } catch {
    return "invalid";
  }
}

export async function mailboxes(dbs: Databases): Promise<{ erp: string; pr: string; store: string }> {
  const row = await dbs.platform.selectFrom("platform_setting").select("value").where("key", "=", "mailboxes").orderBy("version", "desc").limit(1).executeTakeFirstOrThrow();
  return row.value as { erp: string; pr: string; store: string };
}

function clientInfo(req: FastifyRequest) {
  return { ip: req.ip ?? null, userAgent: (req.headers["user-agent"] ?? "").slice(0, 300) || null };
}

/** Attach session and user to every request; enforce CSRF and Origin on state-changing requests. */
export function registerAuthHooks(app: FastifyInstance, deps: PlatformDeps): void {
  app.decorateRequest("session", null);
  app.decorateRequest("user", null);
  const origin = new URL(deps.config.APP_BASE_URL).origin;

  app.addHook("onRequest", async (req, reply) => {
    const s = await getSession(deps.dbs.platform, req.cookies[SESSION_COOKIE], deps.now());
    req.session = s;
    req.user = s?.state === "active" ? await loadUser(deps.dbs.platform, s.userId) : null;

    if (["GET", "HEAD", "OPTIONS"].includes(req.method)) return;
    const reqOrigin = req.headers.origin ?? originOf(req.headers.referer);
    if (reqOrigin !== origin) return reply.code(403).send({ error: "bad_origin", message: "Request origin not allowed." });
    if (s) {
      const sent = req.headers["x-csrf-token"];
      const ok = typeof sent === "string" && sent.length < 100 && hmacMatchesAny(deps.config.SESSION_SECRETS, `csrf:${s.idHash.toString("hex")}`, Buffer.from(sent, "base64url"));
      if (!ok) return reply.code(403).send({ error: "bad_csrf", message: "Missing or invalid CSRF token." });
    }
  });
}

export function requireUser(...roles: Role[]) {
  return async (req: FastifyRequest, reply: FastifyReply) => {
    if (!req.user) return reply.code(401).send({ error: "unauthenticated", message: "Sign in first." });
    if (roles.length && !roles.some((r) => req.user!.roles.includes(r))) {
      return reply.code(403).send({ error: "forbidden", message: "Your role does not allow this." });
    }
  };
}

export function registerAuthRoutes(app: FastifyInstance, deps: PlatformDeps): void {
  const { config, dbs } = deps;
  let oidcConfig: Promise<oidc.Configuration> | null = null;
  const getOidc = () => {
    oidcConfig ??= oidc
      .discovery(new URL(oidcIssuer(config)), config.ENTRA_CLIENT_ID!, config.ENTRA_CLIENT_SECRET!, undefined, {
        timeout: 10,
        ...(config.OIDC_ISSUER_OVERRIDE?.startsWith("http://") ? { execute: [oidc.allowInsecureRequests] } : {}),
      })
      .catch((e) => {
        oidcConfig = null;
        throw e;
      });
    return oidcConfig;
  };

  const sendDeviceCode = async (userId: string, idHash: Buffer, log: FastifyRequest["log"]) => {
    const now = deps.now();
    const res = await issueCode(dbs.platform, { userId, purpose: "device", binding: bindingHash(userId, "device", { session: idHash.toString("hex") }), peppers: config.CODE_PEPPERS, now });
    if (!res.ok) return res;
    try {
      const user = await dbs.platform.selectFrom("app_user").select("email").where("id", "=", userId).executeTakeFirstOrThrow();
      const { erp } = await mailboxes(dbs);
      await deps.mail.send({ from: erp, to: user.email, ...codeEmail("device", res.code, CODE_RULES.ttlMinutes), sensitive: true });
    } catch (e) {
      log.error({ err: (e as Error).message }, "device code email failed");
      return { ok: false as const, reason: "mail_failed" as const, retryAt: now };
    }
    return { ok: true as const, expiresAt: res.expiresAt };
  };

  /**
   * After any sign-in adapter has identified an active, registered user: start a session, trusted or
   * waiting for the device code. Both adapters share this, so the session and role model is the same.
   */
  const beginSession = async (req: FastifyRequest, reply: FastifyReply, userId: string, amr: string[], how: string): Promise<string> => {
    const now = deps.now();
    const { ip, userAgent } = clientInfo(req);
    const trusted = await isTrustedDevice(dbs.platform, { userId, token: req.cookies[DEVICE_COOKIE], secrets: config.DEVICE_SECRETS, now });
    const token = await createSession(dbs.platform, { userId, state: trusted ? "active" : "pending_device", amr, ip, userAgent, now });
    reply.setCookie(SESSION_COOKIE, token, { ...cookieBase, maxAge: trusted ? SESSION_RULES.absoluteHours * 3600 : SESSION_RULES.pendingMinutes * 60 });
    await auditNow(dbs.platform, { action: trusted ? "auth.signin" : "auth.signin.device_check", entityType: "user", entityId: userId, actorUserId: userId, details: { via: how }, ip, userAgent });
    if (trusted) return `${config.APP_BASE_URL}/`;
    const s = await getSession(dbs.platform, token, now);
    const sent = s ? await sendDeviceCode(userId, s.idHash, req.log) : null;
    return `${config.APP_BASE_URL}/device-check?status=${sent?.ok ? "sent" : (sent?.reason ?? "failed")}`;
  };

  /** Ends whatever session this browser had before a new sign-in (B1A-SEC-08). */
  const endPreviousSession = async (req: FastifyRequest, reply: FastifyReply) => {
    if (req.session) await revokeSession(dbs.platform, req.session.idHash, deps.now());
    reply.clearCookie(SESSION_COOKIE, cookieBase);
  };

  /** State of the current session, the CSRF token, and which adapters are active (for the web app). */
  app.get("/auth/session", async (req) => {
    const adapters = { provider: config.AUTH_PROVIDER, mailOutbox: config.MAIL_TRANSPORT === "outbox" };
    if (!req.session) return { state: "signed_out" as const, ...adapters };
    return { state: req.session.state, csrfToken: csrfToken(config.SESSION_SECRETS[0]!, req.session.idHash), ...adapters };
  });

  if (config.AUTH_PROVIDER === "dev") {
    registerDevSignIn(app, deps, { beginSession, endPreviousSession });
  } else {
    registerEntraRoutes();
  }

  function registerEntraRoutes() {
  app.get("/auth/login", { config: AUTH_LIMIT }, async (_req, reply) => {
    const c = await getOidc();
    const verifier = oidc.randomPKCECodeVerifier();
    const state = oidc.randomState();
    const nonce = oidc.randomNonce();
    const url = oidc.buildAuthorizationUrl(c, {
      redirect_uri: config.ENTRA_REDIRECT_URI!,
      scope: "openid profile email",
      response_type: "code",
      code_challenge: await oidc.calculatePKCECodeChallenge(verifier),
      code_challenge_method: "S256",
      state,
      nonce,
      prompt: "select_account",
    });
    reply.setCookie(OIDC_COOKIE, signValue(config.SESSION_SECRETS, { verifier, state, nonce }, 600, deps.now().getTime()), { ...cookieBase, maxAge: 600 });
    return reply.redirect(url.href);
  });

  app.get("/auth/callback", { config: AUTH_LIMIT }, async (req, reply) => {
    const pending = unsignValue<{ verifier: string; state: string; nonce: string }>(config.SESSION_SECRETS, req.cookies[OIDC_COOKIE], deps.now().getTime());
    reply.clearCookie(OIDC_COOKIE, cookieBase);
    const { ip, userAgent } = clientInfo(req);
    // Any session this browser already had ends here; a new one starts below (B1A-SEC-08).
    await endPreviousSession(req, reply);
    const deny = async (reason: string, details: Record<string, unknown> = {}) => {
      await auditNow(dbs.platform, { action: "auth.denied", entityType: "session", details: { reason, ...details }, ip, userAgent });
      return reply.code(403).send({ error: "no_access", message: "No access. Contact your administrator." });
    };
    if (!pending) {
      // Not written to the audit chain: anyone can call this URL, and the chain must not be floodable.
      req.log.warn({ reason: "missing_state" }, "auth.denied");
      return reply.code(403).send({ error: "no_access", message: "No access. Contact your administrator." });
    }

    let claims: oidc.IDToken | undefined;
    try {
      const c = await getOidc();
      const current = new URL(config.ENTRA_REDIRECT_URI!);
      current.search = new URL(req.url, "http://x").search;
      const tokens = await oidc.authorizationCodeGrant(c, current, {
        pkceCodeVerifier: pending.verifier,
        expectedState: pending.state,
        expectedNonce: pending.nonce,
        idTokenExpected: true,
      });
      claims = tokens.claims();
    } catch (e) {
      return deny("token_rejected", { error: (e as Error).message.slice(0, 200) });
    }
    if (!claims) return deny("no_id_token");
    const tid = claims.tid;
    const oid = claims.oid;
    if (tid !== config.ENTRA_TENANT_ID) return deny("wrong_tenant");
    if (typeof oid !== "string") return deny("no_object_id");
    const amr = Array.isArray(claims.amr) ? (claims.amr as string[]) : [];
    if (config.ENTRA_REQUIRE_MFA && !amr.includes("mfa")) return deny("mfa_required");

    const user = await findUserByEntra(dbs.platform, tid as string, oid);
    if (!user?.active) return deny(user ? "user_inactive" : "user_not_registered", { oid });
    // The account must still be the one the admin registered: codes go to the stored email (B1A-SEC-04).
    const claimed = String(claims.email ?? claims.preferred_username ?? "").toLowerCase();
    if (!claimed || claimed !== user.email.toLowerCase()) return deny("email_mismatch", { oid });

    return reply.redirect(await beginSession(req, reply, user.id, amr, "entra"));
  });
  }

  app.post("/auth/device-code/send", { config: CODE_LIMIT }, async (req, reply) => {
    const s = req.session;
    if (!s || s.state !== "pending_device") return reply.code(409).send({ error: "no_pending_session", message: "Nothing to confirm." });
    const res = await sendDeviceCode(s.userId, s.idHash, req.log);
    if (!res.ok && res.reason === "mail_failed") return reply.code(503).send({ error: "mail_failed", message: "The code could not be sent. Try again shortly." });
    if (!res.ok) return reply.code(429).send({ error: res.reason, message: "Please wait before asking for another code.", retryAt: res.retryAt.toISOString() });
    return { sent: true, expiresAt: res.expiresAt.toISOString() };
  });

  app.post("/auth/device-code/verify", { config: CODE_LIMIT }, async (req, reply) => {
    const s = req.session;
    if (!s || s.state !== "pending_device") return reply.code(409).send({ error: "no_pending_session", message: "Nothing to confirm." });
    const body = DeviceCodeBody.safeParse(req.body);
    if (!body.success) return reply.code(400).send({ error: "bad_code", message: "Enter the 6-digit code." });
    const now = deps.now();
    const { ip, userAgent } = clientInfo(req);
    const outcome = await dbs.platform.transaction().execute(async (trx) => {
      const res = await verifyCode(trx, {
        userId: s.userId,
        purpose: "device",
        binding: bindingHash(s.userId, "device", { session: s.idHash.toString("hex") }),
        code: body.data.code,
        peppers: config.CODE_PEPPERS,
        now,
      });
      if (!res.ok) return { res } as const;
      // Rotate: the pending session ends and a new active one starts (SEC2-06), all or nothing.
      await revokeSession(trx, s.idHash, now);
      const token = await createSession(trx, { userId: s.userId, state: "active", amr: s.amr, ip, userAgent, now });
      const device = await trustDevice(trx, { userId: s.userId, secrets: config.DEVICE_SECRETS, userAgent, now });
      return { res, token, device } as const;
    });
    const res = outcome.res;
    if (!res.ok) {
      await auditNow(dbs.platform, { action: "auth.device_code.failed", entityType: "user", entityId: s.userId, actorUserId: s.userId, details: { reason: res.reason }, ip, userAgent });
      const status = res.reason === "locked" ? 423 : 400;
      return reply.code(status).send({ error: res.reason, message: "The code is not valid.", ...(res.retryAt ? { retryAt: res.retryAt.toISOString() } : {}) });
    }
    const { token, device } = outcome as { token: string; device: string };
    reply.setCookie(SESSION_COOKIE, token, { ...cookieBase, maxAge: SESSION_RULES.absoluteHours * 3600 });
    reply.setCookie(DEVICE_COOKIE, device, { ...cookieBase, maxAge: SESSION_RULES.deviceDays * 86400 });
    await auditNow(dbs.platform, { action: "auth.device_trusted", entityType: "user", entityId: s.userId, actorUserId: s.userId, ip, userAgent });
    return { state: "active" };
  });

  app.post("/auth/logout", async (req, reply) => {
    if (req.session) {
      await revokeSession(dbs.platform, req.session.idHash, deps.now());
      const { ip, userAgent } = clientInfo(req);
      await auditNow(dbs.platform, { action: "auth.signout", entityType: "user", entityId: req.session.userId, actorUserId: req.session.userId, ip, userAgent });
    }
    reply.clearCookie(SESSION_COOKIE, cookieBase);
    return { state: "signed_out" };
  });

  app.get("/api/me", { preHandler: requireUser() }, async (req) => {
    const u = req.user!;
    const companies = u.companyIds.length
      ? await dbs.platform.selectFrom("company").select(["id", "code", "name_en", "name_ar"]).where("id", "in", u.companyIds).orderBy("code").execute()
      : [];
    return {
      user: { id: u.id, email: u.email, displayName: u.displayName, jobTitle: u.jobTitle, locale: u.locale },
      roles: u.roles,
      companies: companies.map((c) => ({ id: c.id, code: c.code, nameEn: c.name_en, nameAr: c.name_ar })),
      landing: landingFor(u.roles),
      csrfToken: csrfToken(config.SESSION_SECRETS[0]!, req.session!.idHash),
    };
  });
}

/**
 * Stand-in sign-in until Microsoft 365 is connected (D-108). Never registered when AUTH_PROVIDER=entra,
 * and configuration refuses AUTH_PROVIDER=dev in production. It needs the shared DEV_SIGNIN_SECRET and the
 * email of a registered, active user in the group's domains; the new-device email code still applies, so
 * the rest of the sign-in path is the one Microsoft 365 will use.
 */
function registerDevSignIn(
  app: FastifyInstance,
  deps: PlatformDeps,
  h: {
    beginSession: (req: FastifyRequest, reply: FastifyReply, userId: string, amr: string[], how: string) => Promise<string>;
    endPreviousSession: (req: FastifyRequest, reply: FastifyReply) => Promise<void>;
  },
): void {
  const { config, dbs } = deps;
  const secretHash = sha256(config.DEV_SIGNIN_SECRET!);
  app.post("/auth/dev/sign-in", { config: CODE_LIMIT }, async (req, reply) => {
    const { ip, userAgent } = clientInfo(req);
    const body = DevSignInBody.safeParse(req.body);
    const deny = async (reason: string) => {
      await auditNow(dbs.platform, { action: "auth.dev_signin.denied", entityType: "session", details: { reason }, ip, userAgent });
      return reply.code(403).send({ error: "no_access", message: "No access. Contact your administrator." });
    };
    if (!body.success) return reply.code(400).send({ error: "invalid", message: "Email and passphrase are needed." });
    if (!safeEqual(sha256(body.data.passphrase), secretHash)) {
      // App log only: anyone can call this, and the audit chain must not be floodable (D108-SEC-05).
      req.log.warn({ reason: "bad_passphrase" }, "auth.dev_signin.denied");
      return reply.code(403).send({ error: "no_access", message: "No access. Contact your administrator." });
    }
    const email = body.data.email.toLowerCase();
    if (!config.ALLOWED_EMAIL_DOMAINS.includes(email.split("@")[1] ?? "")) return deny("email_domain");
    const user = await dbs.platform.selectFrom("app_user").select(["id", "active"]).where("email", "=", email).executeTakeFirst();
    if (!user?.active) return deny(user ? "user_inactive" : "user_not_registered");
    await h.endPreviousSession(req, reply);
    return { location: await h.beginSession(req, reply, user.id, ["dev"], "dev") };
  });
}
