/**
 * Phase 1A shell: sign-in, device check and a placeholder landing that shows roles and companies.
 * This is scaffolding to exercise the 1A API; the real screens come after the UI/UX gate.
 */
import type { MeResponse } from "@almiras/contracts";
import { Languages, LogIn, LogOut, ShieldCheck } from "lucide-react";
import { type FormEvent, type ReactNode, useCallback, useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useLang } from "@/i18n/lang";
import type { MessageKey } from "@/i18n/messages";
import { getJson, postJson, type SessionInfo, sessionInfo } from "@/lib/api";

type State = "loading" | "signed_out" | "pending_device" | "active";

/** Touch targets at least 44 px (NFR-01). */
const tap = "min-h-11 w-full text-base";

function Shell({ children }: { children: ReactNode }) {
  const { t, toggle, lang } = useLang();
  return (
    <div className="min-h-dvh bg-background">
      <header className="bg-navy text-sand">
        <div className="mx-auto flex max-w-5xl items-center justify-between gap-4 px-4 py-3">
          <img src={lang === "ar" ? "/brand/almiras-logo-ar-white.png" : "/brand/almiras-logo-en-white.png"} alt={t("appName")} className="h-7" />
          <Button variant="ghost" className="min-h-11 text-sand hover:bg-white/10 hover:text-sand" onClick={toggle} lang={lang === "ar" ? "en" : "ar"}>
            <Languages aria-hidden="true" />
            {t("language")}
          </Button>
        </div>
      </header>
      <main className="mx-auto max-w-md px-4 py-10">{children}</main>
    </div>
  );
}

/** Stand-in sign-in until Microsoft 365 is connected (D-108). The API refuses it in production. */
function DevSignIn() {
  const { t } = useLang();
  const [email, setEmail] = useState("");
  const [passphrase, setPassphrase] = useState("");
  const [error, setError] = useState(false);
  const submit = async (e: FormEvent) => {
    e.preventDefault();
    const r = await postJson<{ location?: string }>("/auth/dev/sign-in", { email, passphrase });
    if (r.status === 200 && r.body.location) location.assign(r.body.location);
    else setError(true);
  };
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-2xl">{t("signInTitle")}</CardTitle>
        <CardDescription className="rounded-md bg-secondary p-3 text-secondary-foreground">{t("devBanner")}</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={submit} className="grid gap-4">
          <div className="grid gap-2">
            <Label htmlFor="email">{t("devEmail")}</Label>
            <Input id="email" type="email" dir="ltr" autoComplete="username" className="min-h-11" value={email} onChange={(e) => setEmail(e.target.value)} required />
          </div>
          <div className="grid gap-2">
            <Label htmlFor="pass">{t("devPassphrase")}</Label>
            <Input id="pass" type="password" dir="ltr" autoComplete="current-password" className="min-h-11" value={passphrase} onChange={(e) => setPassphrase(e.target.value)} required />
          </div>
          {error && <output className="block text-sm text-destructive">{t("errorGeneric")}</output>}
          <Button type="submit" className={tap}>
            <LogIn aria-hidden="true" className="rtl:-scale-x-100" />
            {t("devSignIn")}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}

/** The signed-in user's own messages while mail stays in the in-app outbox (D-108). */
function TestMailbox() {
  const { t } = useLang();
  const [mail, setMail] = useState<{ id: string; subject: string; body: string; created_at: string }[] | null>(null);
  useEffect(() => {
    const load = () => getJson<typeof mail>("/api/dev/mailbox").then(setMail, () => setMail([]));
    load();
    const id = setInterval(load, 5000);
    return () => clearInterval(id);
  }, []);
  return (
    <Card className="mt-6">
      <CardHeader>
        <CardTitle className="text-lg">{t("mailboxTitle")}</CardTitle>
        <CardDescription>{t("mailboxLead")}</CardDescription>
      </CardHeader>
      <CardContent>
        {!mail?.length ? (
          <p className="text-sm text-muted-foreground">{t("mailboxEmpty")}</p>
        ) : (
          <ul className="grid gap-3">
            {mail.map((m) => (
              <li key={m.id} className="rounded-md border p-3 text-sm">
                <p className="font-semibold">{m.subject}</p>
                <pre className="mt-1 whitespace-pre-wrap font-sans">{m.body}</pre>
              </li>
            ))}
          </ul>
        )}
      </CardContent>
    </Card>
  );
}

function SignIn() {
  const { t } = useLang();
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-2xl">{t("signInTitle")}</CardTitle>
        <CardDescription>{t("signInLead")}</CardDescription>
      </CardHeader>
      <CardContent>
        <Button asChild className={tap}>
          <a href="/auth/login">
            <LogIn aria-hidden="true" className="rtl:-scale-x-100" />
            {t("signInButton")}
          </a>
        </Button>
      </CardContent>
    </Card>
  );
}

const STATUS_MESSAGE: Record<string, MessageKey> = { too_soon: "deviceWait", hourly_limit: "deviceWait", mail_failed: "deviceMailFailed", locked: "deviceLocked" };

function DeviceCheck({ onDone }: { onDone: () => void }) {
  const { t } = useLang();
  const initialStatus = new URLSearchParams(location.search).get("status");
  const [code, setCode] = useState("");
  const [message, setMessage] = useState<MessageKey | null>(initialStatus ? (STATUS_MESSAGE[initialStatus] ?? null) : null);
  const [busy, setBusy] = useState(false);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    const r = await postJson<{ error?: string }>("/auth/device-code/verify", { code });
    setBusy(false);
    if (r.status === 200) return onDone();
    setMessage(r.status === 423 ? "deviceLocked" : r.status === 409 ? "errorGeneric" : "deviceInvalid");
  };
  const resend = async () => {
    const r = await postJson<{ error?: string }>("/auth/device-code/send");
    setMessage(r.status === 200 ? "deviceSent" : (STATUS_MESSAGE[r.body.error ?? ""] ?? "errorGeneric"));
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-2xl">
          <ShieldCheck aria-hidden="true" className="text-emphasis" />
          {t("deviceTitle")}
        </CardTitle>
        <CardDescription>{t("deviceLead")}</CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={submit} className="grid gap-4">
          <div className="grid gap-2">
            <Label htmlFor="code">{t("deviceCodeLabel")}</Label>
            <Input
              id="code"
              inputMode="numeric"
              autoComplete="one-time-code"
              pattern="\d{6}"
              maxLength={6}
              dir="ltr"
              className="min-h-11 text-center text-xl tracking-[0.4em]"
              value={code}
              onChange={(e) => setCode(e.target.value.replace(/\D/g, ""))}
              aria-describedby={message ? "code-msg" : undefined}
              required
            />
          </div>
          {message && (
            <output id="code-msg" className="block text-sm text-muted-foreground">
              {t(message)}
            </output>
          )}
          <Button type="submit" className={tap} disabled={busy || code.length !== 6}>
            {t("deviceConfirm")}
          </Button>
          <Button type="button" variant="outline" className={tap} onClick={resend}>
            {t("deviceResend")}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}

function Home({ onSignOut }: { onSignOut: () => void }) {
  const { t, lang } = useLang();
  const [me, setMe] = useState<MeResponse | null>(null);
  useEffect(() => {
    getJson<MeResponse>("/api/me").then(setMe, () => onSignOut());
  }, [onSignOut]);
  if (!me) return <p>{t("loading")}</p>;
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-2xl">{t("homeTitle")}</CardTitle>
        <p className="font-semibold">{me.user.displayName}</p>
        <CardDescription>{t("homeLead")}</CardDescription>
      </CardHeader>
      <CardContent className="grid gap-4">
        <section>
          <h2 className="text-base">{t("homeRoles")}</h2>
          <ul className="mt-1 flex flex-wrap gap-2">
            {me.roles.map((r) => (
              <li key={r} className="rounded-full bg-secondary px-3 py-1 text-sm">
                {t(`role_${r}` as MessageKey)}
              </li>
            ))}
          </ul>
        </section>
        <section>
          <h2 className="text-base">{t("homeCompanies")}</h2>
          <ul className="mt-1 grid gap-1">
            {me.companies.map((c) => (
              <li key={c.id}>
                <bdi className="code-id font-semibold">{c.code}</bdi> {lang === "ar" ? c.nameAr : c.nameEn}
              </li>
            ))}
          </ul>
        </section>
        <Button
          variant="outline"
          className={tap}
          onClick={async () => {
            await postJson("/auth/logout");
            onSignOut();
          }}
        >
          <LogOut aria-hidden="true" className="rtl:-scale-x-100" />
          {t("signOut")}
        </Button>
      </CardContent>
    </Card>
  );
}

export function App() {
  const [state, setState] = useState<State>("loading");
  const [info, setInfo] = useState<SessionInfo | null>(null);
  const refresh = useCallback(() => {
    sessionInfo().then(
      (i) => {
        setInfo(i);
        setState(i.state);
      },
      () => setState("signed_out"),
    );
  }, []);
  useEffect(() => refresh(), [refresh]);
  const { t } = useLang();
  return (
    <Shell>
      {state === "loading" && <p>{t("loading")}</p>}
      {state === "signed_out" && (info?.provider === "dev" ? <DevSignIn /> : <SignIn />)}
      {state === "pending_device" && <DeviceCheck onDone={refresh} />}
      {state === "active" && <Home onSignOut={refresh} />}
      {info?.mailOutbox && (state === "pending_device" || state === "active") && <TestMailbox />}
    </Shell>
  );
}
