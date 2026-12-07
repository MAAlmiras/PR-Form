/**
 * Stand-ins until Microsoft 365 is connected (D-108): dev sign-in, in-app mail outbox and its reader,
 * the configuration guards that keep them out of production, and the real Graph adapter against a fake Graph.
 */
import { execFileSync } from "node:child_process";
import { createVerify, randomUUID, X509Certificate } from "node:crypto";
import { mkdtempSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import type { FastifyInstance } from "fastify";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { buildApp } from "../src/app.js";
import { loadConfig } from "../src/config.js";
import { GraphMailTransport } from "../src/shared/graph-mail.js";
import { mailTransportFor } from "../src/shared/mail-factory.js";
import { cutoverToMicrosoft365 } from "../src/modules/platform/cutover.js";
import { startupGuards } from "../src/modules/platform/startup-guards.js";
import { registerUser } from "../src/modules/platform/users.js";
import { APP_URL, clock, createTestDb, type TestDb, testConfig } from "./helpers.js";

const PASS = "staging-passphrase-0123456789-abcdef";

let t: TestDb;
let app: FastifyInstance;
const c = clock();

type Jar = Record<string, string>;
function absorb(jar: Jar, sc: string | string[] | undefined) {
  for (const s of [sc ?? []].flat()) {
    const [pair] = s.split(";");
    const i = pair!.indexOf("=");
    const v = pair!.slice(i + 1);
    if (v === "" || /Max-Age=0|Expires=Thu, 01 Jan 1970/i.test(s)) delete jar[pair!.slice(0, i)];
    else jar[pair!.slice(0, i)] = v;
  }
}
const ck = (jar: Jar) => Object.entries(jar).map(([k, v]) => `${k}=${v}`).join("; ");
async function csrf(jar: Jar) {
  return (await app.inject({ method: "GET", url: "/auth/session", headers: { cookie: ck(jar) } })).json().csrfToken as string;
}

beforeAll(async () => {
  t = await createTestDb();
  const config = testConfig(t, { AUTH_PROVIDER: "dev", DEV_SIGNIN_SECRET: PASS, MAIL_TRANSPORT: "outbox" });
  app = await buildApp({ config, dbs: t.dbs, mail: mailTransportFor(config, t.dbs, ""), now: c.now });
  const lz = (await t.dbs.platform.selectFrom("company").select("id").where("code", "=", "LZ").executeTakeFirstOrThrow()).id;
  for (const [email, role] of [["applicant@example.test", "applicant"], ["store@example.test", "store_manager"]] as const) {
    await registerUser(t.dbs.platform, null, { entraObjectId: null, email, displayName: email, jobTitle: null, locale: "ar", roles: [role], companyIds: [lz] }, { userId: null }, ["example.test"]);
  }
});
afterAll(async () => {
  await app?.close();
  await t?.close();
});

const signIn = (jar: Jar, email: string, passphrase = PASS) =>
  app.inject({ method: "POST", url: "/auth/dev/sign-in", payload: { email, passphrase }, headers: { cookie: ck(jar), origin: APP_URL } });

describe("dev sign-in (D-108)", () => {
  it("tells the web app which adapters are active", async () => {
    expect((await app.inject({ method: "GET", url: "/auth/session" })).json()).toEqual({ state: "signed_out", provider: "dev", mailOutbox: true });
  });

  it("the Microsoft routes do not exist while the stand-in is on", async () => {
    expect((await app.inject({ method: "GET", url: "/auth/login" })).statusCode).toBe(404);
  });

  it("refuses a wrong passphrase, an unknown user and another origin", async () => {
    expect((await signIn({}, "applicant@example.test", "wrong-passphrase")).statusCode).toBe(403);
    expect((await signIn({}, "nobody@example.test")).statusCode).toBe(403);
    const other = await app.inject({ method: "POST", url: "/auth/dev/sign-in", payload: { email: "applicant@example.test", passphrase: PASS }, headers: { origin: "https://evil.test" } });
    expect(other.statusCode).toBe(403);
    const reasons = (await t.dbs.platform.selectFrom("audit_log").select("details").where("action", "=", "auth.dev_signin.denied").execute()).map((r) => (r.details as { reason: string }).reason);
    // Wrong passphrases go to the app log only (D108-SEC-05); attempts with the right one are audited.
    expect(reasons).toEqual(["user_not_registered"]);
  });

  it("goes through the same device check; the code is read in the in-app mailbox", async () => {
    const jar: Jar = {};
    const r = await signIn(jar, "applicant@example.test");
    expect(r.statusCode).toBe(200);
    expect(r.json().location).toBe(`${APP_URL}/device-check?status=sent`);
    absorb(jar, r.headers["set-cookie"]);
    expect((await app.inject({ method: "GET", url: "/api/me", headers: { cookie: ck(jar) } })).statusCode).toBe(401);

    const box = await app.inject({ method: "GET", url: "/api/dev/mailbox", headers: { cookie: ck(jar) } });
    expect(box.statusCode).toBe(200);
    const code = (box.json()[0].body as string).match(/\d{6}/)![0];

    const v = await app.inject({ method: "POST", url: "/auth/device-code/verify", payload: { code }, headers: { cookie: ck(jar), origin: APP_URL, "x-csrf-token": await csrf(jar) } });
    expect(v.statusCode).toBe(200);
    absorb(jar, v.headers["set-cookie"]);
    const me = await app.inject({ method: "GET", url: "/api/me", headers: { cookie: ck(jar) } });
    expect(me.json()).toMatchObject({ roles: ["applicant"], landing: "procurement.my-requests" });
    const audit = await t.dbs.platform.selectFrom("audit_log").select("details").where("action", "=", "auth.signin.device_check").execute();
    expect(audit.some((a) => (a.details as { via: string }).via === "dev")).toBe(true);
  });

  it("a user sees only their own mail", async () => {
    const jar: Jar = {};
    c.advance(60_000);
    const r = await signIn(jar, "store@example.test");
    absorb(jar, r.headers["set-cookie"]);
    const box = (await app.inject({ method: "GET", url: "/api/dev/mailbox", headers: { cookie: ck(jar) } })).json() as { body: string }[];
    expect(box.length).toBe(1);
    expect((await app.inject({ method: "GET", url: "/api/dev/mailbox" })).statusCode).toBe(401);
  });

  it("users can be registered by email only, and email stays unique", async () => {
    const lz = (await t.dbs.platform.selectFrom("company").select("id").where("code", "=", "LZ").executeTakeFirstOrThrow()).id;
    await expect(
      registerUser(t.dbs.platform, null, { entraObjectId: null, email: "Applicant@Example.test", displayName: "x", jobTitle: null, locale: "ar", roles: ["viewer"], companyIds: [lz] }, { userId: null }, ["example.test"]),
    ).rejects.toThrow(/already registered/);
    await expect(
      registerUser(t.dbs.platform, null, { entraObjectId: randomUUID(), email: "new@example.test", displayName: "x", jobTitle: null, locale: "ar", roles: ["viewer"], companyIds: [lz] }, { userId: null }, ["example.test"]),
    ).rejects.toThrow(/not connected/);
  });
});

describe("the stand-ins cannot run in production (D-108)", () => {
  const base = {
    APP_BASE_URL: "https://erp.almiras.com",
    DATABASE_URL_PLATFORM: "x", DATABASE_URL_PROCUREMENT: "x", DATABASE_URL_STORE: "x",
    SESSION_SECRETS: "a".repeat(32), DEVICE_SECRETS: "b".repeat(32), CODE_PEPPERS: "c".repeat(32),
    ALLOWED_EMAIL_DOMAINS: "almiras.com", NODE_ENV: "production",
  };
  const entra = { ENTRA_TENANT_ID: "t", ENTRA_CLIENT_ID: "c", ENTRA_CLIENT_SECRET: "s", ENTRA_REDIRECT_URI: "https://erp.almiras.com/auth/callback" };
  const graph = { MAIL_TRANSPORT: "graph", GRAPH_TENANT_ID: "t", GRAPH_CLIENT_ID: "c", GRAPH_CLIENT_CERT_PEM: "x", GRAPH_CLIENT_KEY_PEM: "x" };

  it("production refuses the dev sign-in, its passphrase and the in-app outbox", () => {
    expect(() => loadConfig({ ...base, APP_ENV: "production", AUTH_PROVIDER: "dev", DEV_SIGNIN_SECRET: PASS, ...graph })).toThrow(/AUTH_PROVIDER=entra/);
    expect(() => loadConfig({ ...base, APP_ENV: "production", ...entra, DEV_SIGNIN_SECRET: PASS, ...graph })).toThrow(/DEV_SIGNIN_SECRET/);
    expect(() => loadConfig({ ...base, APP_ENV: "production", ...entra, MAIL_TRANSPORT: "outbox" })).toThrow(/MAIL_TRANSPORT=graph/);
    expect(loadConfig({ ...base, APP_ENV: "production", ...entra, ...graph }).AUTH_PROVIDER).toBe("entra");
  });

  it("a built image must say where it runs, so it never falls back to local", () => {
    expect(() => loadConfig({ ...base, AUTH_PROVIDER: "dev", DEV_SIGNIN_SECRET: PASS, MAIL_TRANSPORT: "outbox" })).toThrow(/APP_ENV/);
  });

  const staging = { ...base, APP_BASE_URL: "https://staging-erp.up.railway.app" };
  it("staging may run on the stand-ins, with a passphrase", () => {
    expect(loadConfig({ ...staging, APP_ENV: "staging", AUTH_PROVIDER: "dev", DEV_SIGNIN_SECRET: PASS, MAIL_TRANSPORT: "outbox" }).AUTH_PROVIDER).toBe("dev");
    expect(() => loadConfig({ ...staging, APP_ENV: "staging", AUTH_PROVIDER: "dev", MAIL_TRANSPORT: "outbox" })).toThrow(/DEV_SIGNIN_SECRET/);
    expect(() => loadConfig({ ...staging, APP_ENV: "staging", AUTH_PROVIDER: "dev", DEV_SIGNIN_SECRET: "short", MAIL_TRANSPORT: "outbox" })).toThrow();
  });

  it("the bypasses found in the security check are closed (D108-SEC-01)", () => {
    const dev = { AUTH_PROVIDER: "dev", DEV_SIGNIN_SECRET: PASS, MAIL_TRANSPORT: "outbox" };
    // The production address never runs anything but production.
    expect(() => loadConfig({ ...base, APP_ENV: "staging", ...dev })).toThrow(/production address/);
    expect(() => loadConfig({ ...base, NODE_ENV: "development", ...dev })).toThrow(/APP_ENV/);
    expect(() => loadConfig({ ...base, NODE_ENV: "development", APP_ENV: "local", ...dev })).toThrow(/production address/);
    expect(() => loadConfig({ ...base, NODE_ENV: "test", APP_ENV: "test", ...dev })).toThrow(/production address/);
    // A mock sign-in provider is accepted only locally or in tests, never in a built image.
    expect(() => loadConfig({ ...staging, NODE_ENV: "test", APP_ENV: "staging", ...entra, ...graph, OIDC_ISSUER_OVERRIDE: "http://evil" })).toThrow(/OIDC_ISSUER_OVERRIDE/);
    expect(() => loadConfig({ ...staging, NODE_ENV: "production", APP_ENV: "test", ...entra, ...graph, OIDC_ISSUER_OVERRIDE: "http://evil" })).toThrow();
  });
});

describe("Microsoft Graph sendMail adapter (SEC-04)", () => {
  const dir = mkdtempSync(join(tmpdir(), "graph-"));
  execFileSync("openssl", ["req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", join(dir, "k.pem"), "-out", join(dir, "c.pem"), "-days", "1", "-subj", "/CN=test"], { stdio: "ignore" });
  const certPem = readFileSync(join(dir, "c.pem"), "utf8");
  const keyPem = readFileSync(join(dir, "k.pem"), "utf8");

  function fakeGraph(sendStatus = 202) {
    const calls: { url: string; init: RequestInit }[] = [];
    const f = (async (url: string | URL, init?: RequestInit) => {
      calls.push({ url: String(url), init: init ?? {} });
      if (String(url).includes("/oauth2/v2.0/token")) return new Response(JSON.stringify({ access_token: "tok", expires_in: 3600 }), { status: 200 });
      return new Response(null, { status: sendStatus });
    }) as typeof fetch;
    return { f, calls };
  }

  it("signs in with a certificate assertion and sends without saving a copy", async () => {
    const g = fakeGraph();
    const m = new GraphMailTransport({ tenantId: "tenant-1", clientId: "app-1", certPem, keyPem, fetch: g.f });
    await m.send({ from: "erp@almiras.com", to: "user@almiras.com", subject: "Code", text: "123456", sensitive: true });
    await m.send({ from: "pr@almiras.com", to: "user@almiras.com", subject: "PR", text: "x" });

    const tokenCalls = g.calls.filter((x) => x.url.includes("/token"));
    expect(tokenCalls).toHaveLength(1); // token cached
    const form = new URLSearchParams(String(tokenCalls[0]!.init.body));
    expect(form.get("grant_type")).toBe("client_credentials");
    expect(form.get("client_secret")).toBeNull();
    const [h, p, s] = form.get("client_assertion")!.split(".");
    const header = JSON.parse(Buffer.from(h!, "base64url").toString());
    const payload = JSON.parse(Buffer.from(p!, "base64url").toString());
    expect(header.alg).toBe("RS256");
    expect(payload).toMatchObject({ iss: "app-1", sub: "app-1", aud: "https://login.microsoftonline.com/tenant-1/oauth2/v2.0/token" });
    const ok = createVerify("RSA-SHA256").update(`${h}.${p}`).verify(new X509Certificate(certPem).publicKey, Buffer.from(s!, "base64url"));
    expect(ok).toBe(true);

    const send = g.calls.filter((x) => x.url.includes("/sendMail"));
    expect(send.map((x) => x.url)).toEqual(["https://graph.microsoft.com/v1.0/users/erp%40almiras.com/sendMail", "https://graph.microsoft.com/v1.0/users/pr%40almiras.com/sendMail"]);
    const body = JSON.parse(String(send[0]!.init.body));
    expect(body.saveToSentItems).toBe(false);
    expect(body.message.toRecipients[0].emailAddress.address).toBe("user@almiras.com");
  });

  it("concurrent sends share one token request; throttling is retried; unknown senders are refused", async () => {
    let tokens = 0;
    let first = true;
    const f = (async (url: string | URL) => {
      if (String(url).includes("/token")) {
        tokens++;
        await new Promise((r) => setTimeout(r, 10));
        return new Response(JSON.stringify({ access_token: "tok", expires_in: 3600 }), { status: 200 });
      }
      if (first) {
        first = false;
        return new Response(null, { status: 429, headers: { "retry-after": "1" } });
      }
      return new Response(null, { status: 202 });
    }) as typeof fetch;
    const waits: number[] = [];
    const m = new GraphMailTransport({ tenantId: "t", clientId: "c", certPem, keyPem, fetch: f, allowedSenders: async () => ["erp@almiras.com"], sleep: async (ms) => { waits.push(ms); } });
    await Promise.all([1, 2, 3].map(() => m.send({ from: "erp@almiras.com", to: "u@almiras.com", subject: "s", text: "t" })));
    expect(tokens).toBe(1);
    expect(waits).toEqual([1000]);
    await expect(m.send({ from: "ceo@almiras.com", to: "u@almiras.com", subject: "s", text: "t" })).rejects.toThrow(/function mailboxes/);
  });

  it("a failed send throws without the message body in the error", async () => {
    const g = fakeGraph(403);
    const m = new GraphMailTransport({ tenantId: "t", clientId: "c", certPem, keyPem, fetch: g.f });
    const err = await m.send({ from: "erp@almiras.com", to: "u@almiras.com", subject: "Code", text: "SECRET-654321", sensitive: true }).catch((e: Error) => e);
    expect(String(err)).toMatch(/403/);
    expect(String(err)).not.toMatch(/654321/);
  });
});

describe("start-up guards and the cut-over (D108-SEC-01, D108-SEC-03)", () => {
  const cfg = (extra: Record<string, string>) =>
    testConfig(t, { APP_BASE_URL: "https://staging-erp.up.railway.app", ...extra });
  const graphVars = { MAIL_TRANSPORT: "graph", GRAPH_TENANT_ID: "t", GRAPH_CLIENT_ID: "c", GRAPH_CLIENT_CERT_PEM: "x", GRAPH_CLIENT_KEY_PEM: "x" };

  it("Microsoft 365 sign-in refuses to start while dev sessions or test mail remain; the cut-over clears them", async () => {
    await expect(startupGuards(cfg({ MAIL_TRANSPORT: "outbox" }), t.dbs.platform)).rejects.toThrow(/dev sign-in are still live/);
    await expect(startupGuards(cfg({ AUTH_PROVIDER: "dev", DEV_SIGNIN_SECRET: PASS, ...graphVars }), t.dbs.platform)).rejects.toThrow(/test mail is still stored/);
    const r = await cutoverToMicrosoft365(t.urls.platform.owner);
    expect(r.messages).toBeGreaterThan(0);
    await expect(startupGuards(cfg(graphVars), t.dbs.platform)).resolves.toBeUndefined();
  });

  it("once a production server has started on a database, a stand-in can never start on it", async () => {
    const prod = testConfig(t, { APP_ENV: "production", APP_BASE_URL: "https://erp.almiras.com", ...graphVars });
    await startupGuards(prod, t.dbs.platform);
    await expect(startupGuards(cfg({ AUTH_PROVIDER: "dev", DEV_SIGNIN_SECRET: PASS, MAIL_TRANSPORT: "outbox" }), t.dbs.platform)).rejects.toThrow(/production database/);
  });
});
