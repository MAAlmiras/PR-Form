/**
 * Configuration from environment variables only. No secret has a default.
 * The full list, with which build phase needs it, is in docs/plan-phase1.html and app/api/.env.example.
 */
import { z } from "zod";

const secretList = z
  .string()
  .transform((s) => s.split(",").map((x) => x.trim()).filter(Boolean))
  .refine((l) => l.length > 0 && l.every((x) => Buffer.byteLength(x) >= 32), "each value needs at least 32 characters");

const bool = z.enum(["true", "false"]).transform((v) => v === "true");

const Schema = z.object({
  NODE_ENV: z.enum(["development", "test", "production"]).default("development"),
  /** Where this runs; required, never defaulted (D108-SEC-01). Staging and production get the same guards. */
  APP_ENV: z.enum(["local", "test", "staging", "production"]),
  APP_BASE_URL: z.url(),
  PORT: z.coerce.number().int().default(3000),
  /** Number of proxy hops to trust for the client IP (Railway: 1). Never "trust everything" (B1A-SEC-05). */
  TRUST_PROXY_HOPS: z.coerce.number().int().min(0).max(3).default(0),
  /** Built web app to serve from the same origin (Docker image: /app/web). Unset in development (Vite serves it). */
  WEB_DIST_DIR: z.string().min(1).optional(),
  LOG_LEVEL: z.enum(["fatal", "error", "warn", "info", "debug", "trace", "silent"]).default("info"),

  DATABASE_URL_PLATFORM: z.string().min(1),
  DATABASE_URL_PROCUREMENT: z.string().min(1),
  DATABASE_URL_STORE: z.string().min(1),

  SESSION_SECRETS: secretList,
  DEVICE_SECRETS: secretList,
  CODE_PEPPERS: secretList,

  /**
   * Sign-in adapter (D-108). "entra" is Microsoft 365; "dev" is the stand-in used until the tenant is
   * connected at the end of phase 1. Production refuses to start with "dev".
   */
  AUTH_PROVIDER: z.enum(["entra", "dev"]).default("entra"),
  /** Shared passphrase for the dev sign-in (at least 32 characters); never set in production. */
  DEV_SIGNIN_SECRET: z.string().min(32).optional(),

  ENTRA_TENANT_ID: z.string().min(1).optional(),
  ENTRA_CLIENT_ID: z.string().min(1).optional(),
  ENTRA_CLIENT_SECRET: z.string().min(1).optional(),
  ENTRA_REDIRECT_URI: z.url().optional(),
  ENTRA_REQUIRE_MFA: bool.default(true),
  /** Tests and local development only: issuer of a mock OpenID provider. */
  OIDC_ISSUER_OVERRIDE: z.url().optional(),

  /**
   * Mail adapter (D-108): memory (tests), dev-file (local), outbox (stored in the database and readable
   * in the app, the stand-in on staging), graph (Microsoft 365). Production refuses anything but graph.
   */
  MAIL_TRANSPORT: z.enum(["memory", "dev-file", "outbox", "graph"]).default("dev-file"),
  GRAPH_TENANT_ID: z.string().min(1).optional(),
  GRAPH_CLIENT_ID: z.string().min(1).optional(),
  GRAPH_CLIENT_CERT_PEM: z.string().min(1).optional(),
  GRAPH_CLIENT_KEY_PEM: z.string().min(1).optional(),
  /** Users may only be registered with an email in these domains (B1A-SEC-04), e.g. "almiras.com". */
  ALLOWED_EMAIL_DOMAINS: z
    .string()
    .transform((s) => s.split(",").map((x) => x.trim().toLowerCase()).filter(Boolean))
    .refine((l) => l.length > 0, "at least one domain"),
});

export type Config = z.infer<typeof Schema>;

/** Addresses that are production, whatever the other variables say. */
export const PRODUCTION_HOSTS = ["erp.almiras.com"];

export function loadConfig(env: NodeJS.ProcessEnv = process.env): Config {
  const parsed = Schema.safeParse(env);
  if (!parsed.success) {
    const names = parsed.error.issues.map((i) => `${i.path.join(".")}: ${i.message}`).join("; ");
    throw new Error(`Invalid configuration: ${names}`);
  }
  const c = parsed.data;
  const fail = (m: string): never => {
    throw new Error(`Invalid configuration: ${m}`);
  };
  // A built image runs with NODE_ENV=production; it must then say where it runs, so it can never fall
  // back to "local" by accident.
  if (c.NODE_ENV === "production" && (c.APP_ENV === "local" || c.APP_ENV === "test")) fail("APP_ENV must be staging or production when NODE_ENV=production");

  if (c.AUTH_PROVIDER === "entra") {
    for (const k of ["ENTRA_TENANT_ID", "ENTRA_CLIENT_ID", "ENTRA_CLIENT_SECRET", "ENTRA_REDIRECT_URI"] as const) if (!c[k]) fail(`${k} is required with AUTH_PROVIDER=entra`);
  } else if (!c.DEV_SIGNIN_SECRET) fail("DEV_SIGNIN_SECRET is required with AUTH_PROVIDER=dev");
  if (c.MAIL_TRANSPORT === "graph") {
    for (const k of ["GRAPH_TENANT_ID", "GRAPH_CLIENT_ID", "GRAPH_CLIENT_CERT_PEM", "GRAPH_CLIENT_KEY_PEM"] as const) if (!c[k]) fail(`${k} is required with MAIL_TRANSPORT=graph`);
  }

  // The stand-ins and the mock provider are refused on the production address, whatever APP_ENV or
  // NODE_ENV say, so one wrong variable cannot switch them on (D108-SEC-01).
  const host = new URL(c.APP_BASE_URL).hostname.toLowerCase();
  if (PRODUCTION_HOSTS.includes(host)) {
    if (c.APP_ENV !== "production") fail(`${host} is the production address; APP_ENV must be production`);
  }
  if (c.OIDC_ISSUER_OVERRIDE && !(c.APP_ENV === "local" || c.APP_ENV === "test")) fail("OIDC_ISSUER_OVERRIDE is allowed only locally and in tests");
  if (c.OIDC_ISSUER_OVERRIDE && c.NODE_ENV === "production") fail("OIDC_ISSUER_OVERRIDE is not allowed in a production build");

  if (c.APP_ENV === "production") {
    // The stand-ins can never run in production (D-108).
    if (c.AUTH_PROVIDER !== "entra") fail("production requires AUTH_PROVIDER=entra");
    if (c.DEV_SIGNIN_SECRET) fail("DEV_SIGNIN_SECRET must not be set in production");
    if (c.MAIL_TRANSPORT !== "graph") fail("production requires MAIL_TRANSPORT=graph");
  }
  if (c.APP_ENV === "staging" || c.APP_ENV === "production") {
    if (c.OIDC_ISSUER_OVERRIDE) fail("OIDC_ISSUER_OVERRIDE is allowed only locally and in tests");
    if (c.MAIL_TRANSPORT === "memory" || c.MAIL_TRANSPORT === "dev-file") fail("staging and production need MAIL_TRANSPORT outbox or graph");
    if (c.AUTH_PROVIDER === "entra" && !c.ENTRA_REQUIRE_MFA) fail("ENTRA_REQUIRE_MFA must be true on staging and production");
    if (!c.APP_BASE_URL.startsWith("https://")) fail("APP_BASE_URL must be https on staging and production");
  }
  return c;
}

/** Issuer URL: always the tenant-specific authority, never /common (SEC2-06). */
export function oidcIssuer(c: Config): string {
  return c.OIDC_ISSUER_OVERRIDE ?? `https://login.microsoftonline.com/${c.ENTRA_TENANT_ID!}/v2.0`;
}
