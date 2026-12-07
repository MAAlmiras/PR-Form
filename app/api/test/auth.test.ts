/**
 * Sign-in end to end against a mock OpenID provider (PLT-01, PLT-02), with CSRF, Origin and role checks.
 */
import type { FastifyInstance } from "fastify";
import { OAuth2Server } from "oauth2-mock-server";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { buildApp } from "../src/app.js";
import { verifyAuditChain } from "../src/shared/audit.js";
import { MemoryTransport } from "../src/shared/mail.js";
import { registerUser } from "../src/modules/platform/users.js";
import { APP_URL, clock, createTestDb, TENANT, type TestDb, testConfig } from "./helpers.js";

const ADMIN_OID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa";
const STORE_OID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb";

let t: TestDb;
let app: FastifyInstance;
let oauth: OAuth2Server;
const mail = new MemoryTransport();
const c = clock();
let adminId: string;
let storeId: string;
let lzId: string;
const identity = { tid: TENANT, oid: ADMIN_OID, amr: ["pwd", "mfa"] as string[], email: "admin@example.test", forgeNonce: false };

beforeAll(async () => {
  t = await createTestDb();
  oauth = new OAuth2Server();
  await oauth.issuer.keys.generate("RS256");
  await oauth.start(0, "localhost");
  oauth.service.on("beforeTokenSigning", (token) => {
    Object.assign(token.payload, { tid: identity.tid, oid: identity.oid, amr: identity.amr, preferred_username: identity.email });
    if (identity.forgeNonce && token.payload.nonce) token.payload.nonce = "forged";
  });
  const config = testConfig(t, { OIDC_ISSUER_OVERRIDE: oauth.issuer.url! });
  app = await buildApp({ config, dbs: t.dbs, mail, now: c.now });
  lzId = (await t.dbs.platform.selectFrom("company").select("id").where("code", "=", "LZ").executeTakeFirstOrThrow()).id;
  adminId = await registerUser(t.dbs.platform, TENANT, { entraObjectId: ADMIN_OID, email: "admin@example.test", displayName: "Admin", jobTitle: null, locale: "en", roles: ["super_admin"], companyIds: [lzId] }, { userId: null }, ["example.test"]);
  storeId = await registerUser(t.dbs.platform, TENANT, { entraObjectId: STORE_OID, email: "store@example.test", displayName: "Store", jobTitle: "Store manager", locale: "ar", roles: ["store_manager"], companyIds: [lzId] }, { userId: null }, ["example.test"]);
});
afterAll(async () => {
  await app?.close();
  await oauth?.stop();
  await t?.close();
});

type Jar = Record<string, string>;
function absorb(jar: Jar, setCookie: string | string[] | undefined) {
  for (const sc of [setCookie ?? []].flat()) {
    const [pair] = sc.split(";");
    const i = pair!.indexOf("=");
    const name = pair!.slice(0, i);
    const value = pair!.slice(i + 1);
    if (value === "" || /Max-Age=0|Expires=Thu, 01 Jan 1970/i.test(sc)) delete jar[name];
    else jar[name] = value;
  }
}
const cookieHeader = (jar: Jar) => Object.entries(jar).map(([k, v]) => `${k}=${v}`).join("; ");

/** Runs the browser part of the sign-in flow; returns the callback response. */
async function signIn(jar: Jar, who: Partial<typeof identity> = {}) {
  Object.assign(identity, { tid: TENANT, oid: ADMIN_OID, amr: ["pwd", "mfa"], email: "admin@example.test", forgeNonce: false }, who);
  const login = await app.inject({ method: "GET", url: "/auth/login", headers: { cookie: cookieHeader(jar) } });
  expect(login.statusCode).toBe(302);
  absorb(jar, login.headers["set-cookie"]);
  const authorize = new URL(login.headers.location as string);
  expect(authorize.searchParams.get("code_challenge_method")).toBe("S256");
  expect(authorize.searchParams.get("nonce")).toBeTruthy();
  const r = await fetch(authorize, { redirect: "manual" });
  const back = new URL(r.headers.get("location")!);
  expect(back.origin + back.pathname).toBe(`${APP_URL}/auth/callback`);
  const cb = await app.inject({ method: "GET", url: `/auth/callback${back.search}`, headers: { cookie: cookieHeader(jar) } });
  absorb(jar, cb.headers["set-cookie"]);
  return cb;
}

async function post(jar: Jar, url: string, body: unknown, csrf?: string) {
  return app.inject({ method: "POST", url, payload: body as object, headers: { cookie: cookieHeader(jar), origin: APP_URL, ...(csrf ? { "x-csrf-token": csrf } : {}) } });
}

async function csrfOf(jar: Jar) {
  const s = await app.inject({ method: "GET", url: "/auth/session", headers: { cookie: cookieHeader(jar) } });
  return s.json().csrfToken as string;
}

describe("sign-in (PLT-01, PLT-02)", () => {
  const adminJar: Jar = {};

  it("a new device gets a pending session and an email code from erp@", async () => {
    const cb = await signIn(adminJar);
    expect(cb.statusCode).toBe(302);
    expect(cb.headers.location).toBe(`${APP_URL}/device-check?status=sent`);
    expect(Object.keys(adminJar)).toContain("__Host-almiras-sid");
    const m = mail.last("admin@example.test");
    expect(m?.from).toBe("erp@almiras.com");
    expect(m?.sensitive).toBe(true);
    const me = await app.inject({ method: "GET", url: "/api/me", headers: { cookie: cookieHeader(adminJar) } });
    expect(me.statusCode).toBe(401);
  });

  it("cookies are __Host-, Secure, HttpOnly and SameSite=Lax", async () => {
    const res = await app.inject({ method: "GET", url: "/auth/login" });
    const sc = [res.headers["set-cookie"]].flat().join("\n");
    expect(sc).toMatch(/__Host-almiras-oidc=.*Secure/);
    expect(sc).toMatch(/HttpOnly/);
    expect(sc).toMatch(/SameSite=Lax/);
  });

  it("refuses the code without a CSRF token or from another origin", async () => {
    const code = mail.last("admin@example.test")!.text.match(/\d{6}/)![0];
    expect((await post(adminJar, "/auth/device-code/verify", { code })).statusCode).toBe(403);
    const other = await app.inject({ method: "POST", url: "/auth/device-code/verify", payload: { code }, headers: { cookie: cookieHeader(adminJar), origin: "https://evil.test", "x-csrf-token": await csrfOf(adminJar) } });
    expect(other.statusCode).toBe(403);
  });

  it("the right code activates a new session and trusts the device", async () => {
    const before = adminJar["__Host-almiras-sid"];
    const code = mail.last("admin@example.test")!.text.match(/\d{6}/)![0];
    const res = await post(adminJar, "/auth/device-code/verify", { code }, await csrfOf(adminJar));
    expect(res.statusCode).toBe(200);
    absorb(adminJar, res.headers["set-cookie"]);
    expect(adminJar["__Host-almiras-sid"]).not.toBe(before);
    expect(adminJar["__Host-almiras-dev"]).toBeTruthy();
    const me = await app.inject({ method: "GET", url: "/api/me", headers: { cookie: cookieHeader(adminJar) } });
    expect(me.statusCode).toBe(200);
    expect(me.json()).toMatchObject({ roles: ["super_admin"], landing: "admin", companies: [{ code: "LZ" }] });
  });

  it("the same browser within 30 days signs in without a code", async () => {
    const sent = mail.sent.length;
    const cb = await signIn(adminJar);
    expect(cb.headers.location).toBe(`${APP_URL}/`);
    expect(mail.sent.length).toBe(sent);
  });

  it("after 30 days the browser asks again", async () => {
    c.advance(31 * 24 * 3600_000);
    const cb = await signIn(adminJar);
    expect(cb.headers.location).toBe(`${APP_URL}/device-check?status=sent`);
  });

  it("refuses an unregistered user, another tenant and a sign-in without MFA", async () => {
    expect((await signIn({}, { oid: "cccccccc-cccc-4ccc-8ccc-cccccccccccc" })).statusCode).toBe(403);
    expect((await signIn({}, { tid: "99999999-9999-4999-8999-999999999999" })).statusCode).toBe(403);
    expect((await signIn({}, { amr: ["pwd"] })).statusCode).toBe(403);
    const denied = await t.dbs.platform.selectFrom("audit_log").select("details").where("action", "=", "auth.denied").execute();
    const reasons = denied.map((d) => (d.details as { reason: string }).reason);
    expect(reasons).toEqual(expect.arrayContaining(["user_not_registered", "wrong_tenant", "mfa_required"]));
  });

  it("refuses a token with the wrong nonce, and an account whose email no longer matches", async () => {
    c.advance(60_000);
    expect((await signIn({}, { forgeNonce: true })).statusCode).toBe(403);
    expect((await signIn({}, { email: "someone@outside.test" })).statusCode).toBe(403);
    const reasons = (await t.dbs.platform.selectFrom("audit_log").select("details").where("action", "=", "auth.denied").execute()).map((d) => (d.details as { reason: string }).reason);
    expect(reasons).toEqual(expect.arrayContaining(["token_rejected", "email_mismatch"]));
  });

  it("a callback without the state cookie is refused and never reaches the audit chain", async () => {
    const before = await t.dbs.platform.selectFrom("audit_log").select((eb) => eb.fn.countAll().as("n")).executeTakeFirstOrThrow();
    const r = await app.inject({ method: "GET", url: "/auth/callback?code=x&state=y" });
    expect(r.statusCode).toBe(403);
    const after = await t.dbs.platform.selectFrom("audit_log").select((eb) => eb.fn.countAll().as("n")).executeTakeFirstOrThrow();
    expect(after.n).toBe(before.n);
  });

  it("signing in again during the device check ends the first session; the new code works", async () => {
    c.advance(120_000);
    const jar: Jar = {};
    await signIn(jar);
    const first = jar["__Host-almiras-sid"];
    const second = await signIn(jar); // within 30 seconds: no new code yet
    expect(second.headers.location).toBe(`${APP_URL}/device-check?status=too_soon`);
    const firstStill = await app.inject({ method: "GET", url: "/auth/session", headers: { cookie: `__Host-almiras-sid=${first}` } });
    expect(firstStill.json().state).toBe("signed_out");
    c.advance(31_000);
    const send = await post(jar, "/auth/device-code/send", {}, await csrfOf(jar));
    expect(send.statusCode).toBe(200);
    const code = mail.last("admin@example.test")!.text.match(/\d{6}/)![0];
    const ok = await post(jar, "/auth/device-code/verify", { code }, await csrfOf(jar));
    expect(ok.statusCode).toBe(200);
  });

  it("a session waiting for the device code ends after 15 minutes", async () => {
    c.advance(120_000);
    const jar: Jar = {};
    await signIn(jar, { oid: STORE_OID, email: "store@example.test" });
    c.advance(16 * 60_000);
    const s = await app.inject({ method: "GET", url: "/auth/session", headers: { cookie: cookieHeader(jar) } });
    expect(s.json().state).toBe("signed_out");
  });

  it("a malformed Referer is refused as a bad origin, not an error", async () => {
    const r = await app.inject({ method: "POST", url: "/auth/logout", headers: { referer: "::not a url::" } });
    expect(r.statusCode).toBe(403);
  });

  it("refuses a callback with a forged state", async () => {
    const jar: Jar = {};
    const login = await app.inject({ method: "GET", url: "/auth/login" });
    absorb(jar, login.headers["set-cookie"]);
    const authorize = new URL(login.headers.location as string);
    authorize.searchParams.set("state", "forged");
    const r = await fetch(authorize, { redirect: "manual" });
    const back = new URL(r.headers.get("location")!);
    const cb = await app.inject({ method: "GET", url: `/auth/callback${back.search}`, headers: { cookie: cookieHeader(jar) } });
    expect(cb.statusCode).toBe(403);
  });
});

describe("administration (PLT-04)", () => {
  const adminJar: Jar = {};
  let csrf: string;

  beforeAll(async () => {
    c.advance(60_000); // the 30-second resend rule applies to the earlier sign-ins
    await signIn(adminJar);
    const code = mail.last("admin@example.test")!.text.match(/\d{6}/)![0];
    const r = await post(adminJar, "/auth/device-code/verify", { code }, await csrfOf(adminJar));
    absorb(adminJar, r.headers["set-cookie"]);
    csrf = await csrfOf(adminJar);
  });

  it("the super admin sees all eight companies; a store manager only their own", async () => {
    const all = await app.inject({ method: "GET", url: "/api/platform/companies", headers: { cookie: cookieHeader(adminJar) } });
    expect(all.json()).toHaveLength(8);
  });

  it("a super admin cannot change their own roles or deactivate themselves", async () => {
    const r = await app.inject({ method: "PUT", url: `/api/platform/users/${adminId}/roles`, payload: { roles: ["viewer"] }, headers: { cookie: cookieHeader(adminJar), origin: APP_URL, "x-csrf-token": csrf } });
    expect(r.statusCode).toBe(403);
    expect((await post(adminJar, `/api/platform/users/${adminId}/deactivate`, {}, csrf)).statusCode).toBe(403);
  });

  it("changes another user's roles, keeping the history", async () => {
    const r = await app.inject({ method: "PUT", url: `/api/platform/users/${storeId}/roles`, payload: { roles: ["store_manager", "applicant"] }, headers: { cookie: cookieHeader(adminJar), origin: APP_URL, "x-csrf-token": csrf } });
    expect(r.statusCode).toBe(200);
    const r2 = await app.inject({ method: "PUT", url: `/api/platform/users/${storeId}/roles`, payload: { roles: ["applicant"] }, headers: { cookie: cookieHeader(adminJar), origin: APP_URL, "x-csrf-token": csrf } });
    expect(r2.statusCode).toBe(200);
    const rows = await t.dbs.platform.selectFrom("user_role").select(["role", "revoked_at"]).where("user_id", "=", storeId).execute();
    expect(rows.filter((x) => !x.revoked_at).map((x) => x.role)).toEqual(["applicant"]);
    expect(rows.some((x) => x.role === "store_manager" && x.revoked_at)).toBe(true);
  });

  it("a non-admin cannot use administration", async () => {
    const jar: Jar = {};
    await signIn(jar, { oid: STORE_OID, email: "store@example.test" });
    const code = mail.last("store@example.test")!.text.match(/\d{6}/)![0];
    const r = await post(jar, "/auth/device-code/verify", { code }, await csrfOf(jar));
    absorb(jar, r.headers["set-cookie"]);
    const users = await app.inject({ method: "GET", url: "/api/platform/users", headers: { cookie: cookieHeader(jar) } });
    expect(users.statusCode).toBe(403);
    const companies = await app.inject({ method: "GET", url: "/api/platform/companies", headers: { cookie: cookieHeader(jar) } });
    expect(companies.json().map((x: { code: string }) => x.code)).toEqual(["LZ"]);

    // Deactivating the user ends their session at once.
    expect((await post(adminJar, `/api/platform/users/${storeId}/deactivate`, {}, csrf)).statusCode).toBe(200);
    const me = await app.inject({ method: "GET", url: "/api/me", headers: { cookie: cookieHeader(jar) } });
    expect(me.statusCode).toBe(401);
  });

  it("an invalid id is a 400, never a database error", async () => {
    expect((await post(adminJar, "/api/platform/users/not-a-uuid/deactivate", {}, csrf)).statusCode).toBe(400);
  });

  it("refuses to register an email outside the group's domains", async () => {
    const r = await post(adminJar, "/api/platform/users", { entraObjectId: "dddddddd-dddd-4ddd-8ddd-dddddddddddd", email: "x@gmail.com", displayName: "X", roles: ["viewer"], companyIds: [lzId] }, csrf);
    expect(r.statusCode).toBe(400);
    expect(r.json().error).toBe("email_domain");
  });

  it("the audit chain is intact after all of this", async () => {
    expect((await verifyAuditChain(t.dbs.platform)).ok).toBe(true);
    const v = await app.inject({ method: "GET", url: "/api/platform/audit/verify", headers: { cookie: cookieHeader(adminJar) } });
    expect(v.json().ok).toBe(true);
  });
});

describe("hardening", () => {
  it("sends security headers", async () => {
    const r = await app.inject({ method: "GET", url: "/health" });
    expect(r.headers["content-security-policy"]).toContain("frame-ancestors 'none'");
    expect(r.headers["referrer-policy"]).toBe("no-referrer");
    expect(r.headers["strict-transport-security"]).toBeTruthy();
  });
  it("is ready when the three databases answer", async () => {
    expect((await app.inject({ method: "GET", url: "/ready" })).json()).toEqual({ status: "ready" });
  });
});

describe("rate limits (SEC-03)", () => {
  it("limits sign-in attempts per IP", async () => {
    let limited = false;
    for (let i = 0; i < 40 && !limited; i++) {
      const r = await app.inject({ method: "GET", url: "/auth/login" });
      limited = r.statusCode === 429;
    }
    expect(limited).toBe(true);
  });
});
