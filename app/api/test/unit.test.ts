import { describe, expect, it } from "vitest";
import { loadConfig } from "../src/config.js";
import { canonicalJson, fingerprint } from "../src/shared/canonical.js";
import { signValue, unsignValue } from "../src/shared/crypto.js";
import { dec, movingAverage, toDb } from "../src/shared/decimal.js";
import { landingFor } from "../src/modules/platform/users.js";

describe("canonical JSON (RFC 8785)", () => {
  it("sorts keys and has no whitespace", () => {
    expect(canonicalJson({ b: "2", a: { d: "x", c: ["1", "2"] } })).toBe('{"a":{"c":["1","2"],"d":"x"},"b":"2"}');
  });
  it("normalises Unicode to NFC", () => {
    expect(canonicalJson({ n: "é" })).toBe(canonicalJson({ n: "é" }));
  });
  it("gives the same fingerprint whatever the key order", () => {
    const a = fingerprint({ qty: "10.0000", item: "إسمنت", company: "LZ" });
    const b = fingerprint({ company: "LZ", item: "إسمنت", qty: "10.0000" });
    expect(a).toEqual(b);
    expect(a.version).toBe(1);
    expect(a.sha256).toMatch(/^[0-9a-f]{64}$/);
  });
  it("changes when any field changes", () => {
    expect(fingerprint({ qty: "10.0000" }).sha256).not.toBe(fingerprint({ qty: "10.0001" }).sha256);
  });
  it("refuses numbers, so decimals cannot be rounded", () => {
    expect(() => fingerprint({ lines: [{ qty: 10.5 }] })).toThrow(/decimal string/);
  });
});

describe("signed values", () => {
  const keys = ["k".repeat(40)];
  it("round-trips before expiry and fails after", () => {
    const v = signValue(keys, { a: 1 }, 60, 1000);
    expect(unsignValue(keys, v, 2000)).toEqual({ a: 1 });
    expect(unsignValue(keys, v, 1000 + 61_000)).toBeNull();
  });
  it("rejects a tampered value and accepts a rotated key", () => {
    const v = signValue(keys, { a: 1 }, 60, 0);
    expect(unsignValue(keys, `${v}x`, 0)).toBeNull();
    expect(unsignValue(["n".repeat(40), ...keys], v, 0)).toEqual({ a: 1 });
  });
});

describe("decimals (ST-06)", () => {
  it("moving average after two receipts: 10 at 5.00 then 30 at 7.00 is 6.5000", () => {
    const first = movingAverage(dec("0"), dec("0"), dec("10"), dec("5.00"));
    const second = movingAverage(dec("10"), first, dec("30"), dec("7.00"));
    expect(toDb(second)).toBe("6.5000");
  });
  it("adds without float error", () => {
    expect(toDb(dec("0.1").plus(dec("0.2")))).toBe("0.3000");
  });
  it("refuses JavaScript numbers", () => {
    expect(() => dec(0.1 as unknown as string)).toThrow();
  });
});

describe("landing after sign-in (PLT-05)", () => {
  it("picks the module by role", () => {
    expect(landingFor(["store_manager"])).toBe("store.waiting");
    expect(landingFor(["procurement_manager"])).toBe("procurement.received");
    expect(landingFor(["applicant"])).toBe("procurement.my-requests");
    expect(landingFor(["viewer"])).toBe("viewer.lists");
    expect(landingFor(["super_admin"])).toBe("admin");
    expect(landingFor(["applicant", "store_manager"])).toBe("store.waiting");
  });
});

describe("configuration", () => {
  const base = {
    APP_ENV: "local",
    APP_BASE_URL: "https://erp.almiras.com",
    DATABASE_URL_PLATFORM: "x", DATABASE_URL_PROCUREMENT: "x", DATABASE_URL_STORE: "x",
    SESSION_SECRETS: "a".repeat(32), DEVICE_SECRETS: "b".repeat(32), CODE_PEPPERS: "c".repeat(32),
    ENTRA_TENANT_ID: "t", ENTRA_CLIENT_ID: "c", ENTRA_CLIENT_SECRET: "s", ENTRA_REDIRECT_URI: "https://erp.almiras.com/auth/callback",
    ALLOWED_EMAIL_DOMAINS: "almiras.com",
  };
  it("rejects short secrets", () => {
    expect(() => loadConfig({ ...base, SESSION_SECRETS: "short" })).toThrow(/SESSION_SECRETS/);
  });
  it("forbids a mock OpenID provider and non-Graph mail in production", () => {
    expect(() => loadConfig({ ...base, NODE_ENV: "production", APP_ENV: "production", MAIL_TRANSPORT: "graph", GRAPH_TENANT_ID: "t", GRAPH_CLIENT_ID: "c", GRAPH_CLIENT_CERT_PEM: "x", GRAPH_CLIENT_KEY_PEM: "x", OIDC_ISSUER_OVERRIDE: "http://localhost:1" })).toThrow();
    expect(() => loadConfig({ ...base, NODE_ENV: "production", APP_ENV: "production", MAIL_TRANSPORT: "dev-file" })).toThrow();
    expect(loadConfig({ ...base, NODE_ENV: "production", APP_ENV: "production", MAIL_TRANSPORT: "graph", GRAPH_TENANT_ID: "t", GRAPH_CLIENT_ID: "c", GRAPH_CLIENT_CERT_PEM: "x", GRAPH_CLIENT_KEY_PEM: "x" }).ENTRA_REQUIRE_MFA).toBe(true);
  });
});

describe("staging guards (B1A-SEC-06)", () => {
  const base = {
    APP_BASE_URL: "https://staging.erp.almiras.com",
    DATABASE_URL_PLATFORM: "x", DATABASE_URL_PROCUREMENT: "x", DATABASE_URL_STORE: "x",
    SESSION_SECRETS: "a".repeat(32), DEVICE_SECRETS: "b".repeat(32), CODE_PEPPERS: "c".repeat(32),
    ENTRA_TENANT_ID: "t", ENTRA_CLIENT_ID: "c", ENTRA_CLIENT_SECRET: "s", ENTRA_REDIRECT_URI: "https://staging.erp.almiras.com/auth/callback",
    ALLOWED_EMAIL_DOMAINS: "almiras.com", APP_ENV: "staging", MAIL_TRANSPORT: "graph",
    GRAPH_TENANT_ID: "t", GRAPH_CLIENT_ID: "c", GRAPH_CLIENT_CERT_PEM: "x", GRAPH_CLIENT_KEY_PEM: "x",
  };
  it("staging refuses a mock provider, file mail and MFA switched off", () => {
    expect(() => loadConfig({ ...base, OIDC_ISSUER_OVERRIDE: "http://localhost:1" })).toThrow();
    expect(() => loadConfig({ ...base, MAIL_TRANSPORT: "dev-file" })).toThrow();
    expect(() => loadConfig({ ...base, ENTRA_REQUIRE_MFA: "false" })).toThrow();
    expect(loadConfig(base).APP_ENV).toBe("staging");
  });
});
