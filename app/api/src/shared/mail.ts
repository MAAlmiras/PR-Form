/**
 * Email transports. Graph (staging and production) arrives in build phase 1B; until then mail is kept in
 * memory (tests) or written to app/api/.dev-mail/ (local development, git-ignored).
 * Codes are sent directly, never through the outbox, so no code is ever stored in plain text (SEC2-05).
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

export class GraphTransportNotReady implements MailTransport {
  async send(): Promise<void> {
    throw new Error("Graph mail is configured in build phase 1B");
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
