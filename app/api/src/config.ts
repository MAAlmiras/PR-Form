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
  /** Where this runs. Staging and production get the same guards (SEC-12, B1A-SEC-06). */
  APP_ENV: z.enum(["local", "test", "staging", "production"]).default("local"),
  APP_BASE_URL: z.url(),
  PORT: z.coerce.number().int().default(3000),
  /** Number of proxy hops to trust for the client IP (Railway: 1). Never "trust everything" (B1A-SEC-05). */
  TRUST_PROXY_HOPS: z.coerce.number().int().min(0).max(3).default(0),
  LOG_LEVEL: z.enum(["fatal", "error", "warn", "info", "debug", "trace", "silent"]).default("info"),

  DATABASE_URL_PLATFORM: z.string().min(1),
  DATABASE_URL_PROCUREMENT: z.string().min(1),
  DATABASE_URL_STORE: z.string().min(1),

  SESSION_SECRETS: secretList,
  DEVICE_SECRETS: secretList,
  CODE_PEPPERS: secretList,

  ENTRA_TENANT_ID: z.string().min(1),
  ENTRA_CLIENT_ID: z.string().min(1),
  ENTRA_CLIENT_SECRET: z.string().min(1),
  ENTRA_REDIRECT_URI: z.url(),
  ENTRA_REQUIRE_MFA: bool.default(true),
  /** Tests and local development only: issuer of a mock OpenID provider. */
  OIDC_ISSUER_OVERRIDE: z.url().optional(),

  MAIL_TRANSPORT: z.enum(["memory", "dev-file", "graph"]).default("dev-file"),
  /** Users may only be registered with an email in these domains (B1A-SEC-04), e.g. "almiras.com". */
  ALLOWED_EMAIL_DOMAINS: z
    .string()
    .transform((s) => s.split(",").map((x) => x.trim().toLowerCase()).filter(Boolean))
    .refine((l) => l.length > 0, "at least one domain"),
});

export type Config = z.infer<typeof Schema>;

export function loadConfig(env: NodeJS.ProcessEnv = process.env): Config {
  const parsed = Schema.safeParse(env);
  if (!parsed.success) {
    const names = parsed.error.issues.map((i) => `${i.path.join(".")}: ${i.message}`).join("; ");
    throw new Error(`Invalid configuration: ${names}`);
  }
  const c = parsed.data;
  const deployed = c.NODE_ENV === "production" || c.APP_ENV === "staging" || c.APP_ENV === "production";
  if (deployed) {
    if (c.OIDC_ISSUER_OVERRIDE) throw new Error("OIDC_ISSUER_OVERRIDE is not allowed on staging or production");
    if (c.MAIL_TRANSPORT !== "graph") throw new Error("MAIL_TRANSPORT must be graph on staging and production");
    if (!c.ENTRA_REQUIRE_MFA) throw new Error("ENTRA_REQUIRE_MFA must be true on staging and production");
    if (!c.APP_BASE_URL.startsWith("https://")) throw new Error("APP_BASE_URL must be https on staging and production");
  }
  return c;
}

/** Issuer URL: always the tenant-specific authority, never /common (SEC2-06). */
export function oidcIssuer(c: Config): string {
  return c.OIDC_ISSUER_OVERRIDE ?? `https://login.microsoftonline.com/${c.ENTRA_TENANT_ID}/v2.0`;
}
