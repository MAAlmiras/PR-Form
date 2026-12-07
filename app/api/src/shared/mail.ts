/**
 * Email transports (D-108): memory (tests), dev-file (local, app/api/.dev-mail/, git-ignored), outbox
 * (staging stand-in, readable in the app) and Microsoft Graph (graph-mail.ts, production).
 * Codes are sent directly, never through the event outbox. The in-app mail outbox (staging stand-in) does
 * store codes in clear, which is why production refuses it and the cut-over deletes its rows (D108-SEC-08).
 */
import { mkdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

export type Mailbox = "erp" | "pr" | "store";

export interface MailMessage {
  from: string;
  to: string;
  subject: string;
  text: string;
  /** Marks mail that carries a secret, so no transport ever logs its body. */
  sensitive?: boolean;
}

export interface MailTransport {
  send(msg: MailMessage): Promise<void>;
}

export class MemoryTransport implements MailTransport {
  readonly sent: MailMessage[] = [];
  async send(msg: MailMessage): Promise<void> {
    this.sent.push(msg);
  }
  last(to?: string): MailMessage | undefined {
    return [...this.sent].reverse().find((m) => !to || m.to === to);
  }
}

export class DevFileTransport implements MailTransport {
  constructor(private readonly dir: string) {}
  async send(msg: MailMessage): Promise<void> {
    mkdirSync(this.dir, { recursive: true });
    writeFileSync(join(this.dir, `${Date.now()}-${msg.to.replace(/[^a-z0-9@.]/gi, "_")}.json`), JSON.stringify(msg, null, 2));
  }
}

/** Bilingual email for a one-time code. Arabic first, then English. */
export function codeEmail(purpose: "device" | "sign", code: string, minutes: number): { subject: string; text: string } {
  const what = purpose === "device"
    ? { ar: "رمز الدخول من جهاز جديد", en: "Sign-in code for a new device" }
    : { ar: "رمز التوقيع", en: "Signing code" };
  return {
    subject: `${what.ar} | ${what.en}`,
    text: [
      `${what.ar}: ${code}`,
      `صالح ${minutes} دقائق ولمرة واحدة. إن لم تطلبه فتجاهل هذه الرسالة وأبلغ مسؤول النظام.`,
      "",
      `${what.en}: ${code}`,
      `Valid for ${minutes} minutes, once. If you did not ask for it, ignore this email and tell your administrator.`,
    ].join("\n"),
  };
}

/**
 * Stand-in for Microsoft Graph on staging (D-108): messages are stored in the platform database and each
 * user reads their own in the app. Production refuses this transport, because codes are stored in clear.
 */
export class OutboxTransport implements MailTransport {
  constructor(private readonly db: import("kysely").Kysely<import("./db.js").PlatformDb>) {}
  async send(msg: MailMessage): Promise<void> {
    await this.db
      .insertInto("mail_message")
      .values({ from_email: msg.from, to_email: msg.to.toLowerCase(), subject: msg.subject, body: msg.text, sensitive: !!msg.sensitive })
      .execute();
  }
}
