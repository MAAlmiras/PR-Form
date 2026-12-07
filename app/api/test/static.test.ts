/** The API serves the built web app from the same origin (D-108 deployment). */
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import type { FastifyInstance } from "fastify";
import { afterAll, beforeAll, describe, expect, it } from "vitest";
import { buildApp } from "../src/app.js";
import { MemoryTransport } from "../src/shared/mail.js";
import { createTestDb, type TestDb, testConfig } from "./helpers.js";

let t: TestDb;
let app: FastifyInstance;
beforeAll(async () => {
  t = await createTestDb();
  const dir = mkdtempSync(join(tmpdir(), "web-"));
  writeFileSync(join(dir, "index.html"), "<!doctype html><title>shell</title>");
  writeFileSync(join(dir, "app.js"), "console.log(1)");
  app = await buildApp({ config: testConfig(t, { WEB_DIST_DIR: dir }), dbs: t.dbs, mail: new MemoryTransport() });
});
afterAll(async () => {
  await app?.close();
  await t?.close();
});

describe("web app from the same origin", () => {
  it("serves the shell, its files and client-side routes", async () => {
    expect((await app.inject({ method: "GET", url: "/" })).body).toContain("shell");
    expect((await app.inject({ method: "GET", url: "/app.js" })).statusCode).toBe(200);
    const route = await app.inject({ method: "GET", url: "/device-check?status=sent" });
    expect(route.statusCode).toBe(200);
    expect(route.body).toContain("shell");
    expect(route.headers["content-security-policy"]).toContain("default-src 'self'");
  });
  it("unknown API and auth paths stay JSON 404s", async () => {
    const r = await app.inject({ method: "GET", url: "/api/nothing" });
    expect(r.statusCode).toBe(404);
    expect(r.json().error).toBe("not_found");
    expect((await app.inject({ method: "GET", url: "/auth/nothing" })).statusCode).toBe(404);
  });
});
