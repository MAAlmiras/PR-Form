/**
 * Microsoft Graph sendMail adapter (PLT-10, SEC-04, D-108). Written and tested now, switched on with
 * MAIL_TRANSPORT=graph when the tenant is connected at the end of phase 1.
 *
 * - Its own app registration, authenticated with a certificate (client credentials with a signed JWT
 *   assertion); no client secret (SEC2-03).
 * - Mail.Send is granted only through Exchange RBAC for Applications, scoped to the function mailboxes;
 *   this code sends only from the mailbox it is given.
 * - saveToSentItems=false, so no copy of a code stays in the mailbox (SEC2-05).
 */
import { createHash, createSign, randomUUID, X509Certificate } from "node:crypto";
import type { MailMessage, MailTransport } from "./mail.js";

export interface GraphMailOptions {
  tenantId: string;
  clientId: string;
  certPem: string;
  keyPem: string;
  /** Injected in tests; defaults to the global fetch. */
  fetch?: typeof fetch;
  now?: () => number;
  authorityHost?: string;
  graphHost?: string;
}

const b64url = (b: Buffer | string) => Buffer.from(b).toString("base64url");

export class GraphMailTransport implements MailTransport {
  private token: { value: string; expiresAt: number } | null = null;
  private readonly f: typeof fetch;
  private readonly now: () => number;
  private readonly certDer: Buffer;
  private readonly tokenUrl: string;
  private readonly graph: string;

  constructor(private readonly o: GraphMailOptions) {
    this.f = o.fetch ?? fetch;
    this.now = o.now ?? Date.now;
    this.certDer = new X509Certificate(o.certPem).raw;
    this.tokenUrl = `${o.authorityHost ?? "https://login.microsoftonline.com"}/${encodeURIComponent(o.tenantId)}/oauth2/v2.0/token`;
    this.graph = o.graphHost ?? "https://graph.microsoft.com";
  }

  /** Signed client assertion (RFC 7523) identifying the app by its certificate. */
  clientAssertion(): string {
    const nowS = Math.floor(this.now() / 1000);
    const header = {
      alg: "RS256",
      typ: "JWT",
      x5t: b64url(createHash("sha1").update(this.certDer).digest()),
      "x5t#S256": b64url(createHash("sha256").update(this.certDer).digest()),
    };
    const payload = { aud: this.tokenUrl, iss: this.o.clientId, sub: this.o.clientId, jti: randomUUID(), nbf: nowS, iat: nowS, exp: nowS + 600 };
    const input = `${b64url(JSON.stringify(header))}.${b64url(JSON.stringify(payload))}`;
    const sig = createSign("RSA-SHA256").update(input).sign(this.o.keyPem);
    return `${input}.${b64url(sig)}`;
  }

  private async accessToken(): Promise<string> {
    if (this.token && this.token.expiresAt - 60_000 > this.now()) return this.token.value;
    const body = new URLSearchParams({
      client_id: this.o.clientId,
      scope: "https://graph.microsoft.com/.default",
      grant_type: "client_credentials",
      client_assertion_type: "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
      client_assertion: this.clientAssertion(),
    });
    const r = await this.f(this.tokenUrl, { method: "POST", headers: { "content-type": "application/x-www-form-urlencoded" }, body, signal: AbortSignal.timeout(15_000) });
    if (!r.ok) throw new Error(`Graph token request failed: ${r.status}`);
    const j = (await r.json()) as { access_token: string; expires_in: number };
    this.token = { value: j.access_token, expiresAt: this.now() + j.expires_in * 1000 };
    return j.access_token;
  }

  async send(msg: MailMessage): Promise<void> {
    const token = await this.accessToken();
    const r = await this.f(`${this.graph}/v1.0/users/${encodeURIComponent(msg.from)}/sendMail`, {
      method: "POST",
      headers: { authorization: `Bearer ${token}`, "content-type": "application/json" },
      body: JSON.stringify({
        message: { subject: msg.subject, body: { contentType: "Text", content: msg.text }, toRecipients: [{ emailAddress: { address: msg.to } }] },
        saveToSentItems: false,
      }),
      signal: AbortSignal.timeout(15_000),
    });
    if (r.status === 401) this.token = null;
    // Never include the message body in errors or logs: it may hold a code.
    if (r.status !== 202) throw new Error(`Graph sendMail failed: ${r.status}${r.headers.get("retry-after") ? ` (retry after ${r.headers.get("retry-after")}s)` : ""}`);
  }
}
