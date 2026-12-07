import { createHash, createHmac, randomBytes, randomInt, timingSafeEqual } from "node:crypto";

/** 256-bit random token, base64url. */
export function randomToken(bytes = 32): string {
  return randomBytes(bytes).toString("base64url");
}

/** Six-digit code from a CSPRNG, zero padded. */
export function randomDigits(n = 6): string {
  return randomInt(0, 10 ** n).toString().padStart(n, "0");
}

export function sha256(data: string | Buffer): Buffer {
  return createHash("sha256").update(data).digest();
}

export function sha256Hex(data: string | Buffer): string {
  return createHash("sha256").update(data).digest("hex");
}

export function hmac(key: string, data: string): Buffer {
  return createHmac("sha256", key).update(data).digest();
}

export function safeEqual(a: Buffer, b: Buffer): boolean {
  return a.length === b.length && timingSafeEqual(a, b);
}

/** True when `data` matches `mac` under any of the keys (key rotation: newest first). */
export function hmacMatchesAny(keys: string[], data: string, mac: Buffer): boolean {
  let ok = false;
  for (const k of keys) ok = safeEqual(hmac(k, data), mac) || ok; // no early exit
  return ok;
}

/** Signed, expiring value for short-lived cookies (for example OIDC state). */
export function signValue(keys: string[], payload: unknown, ttlSeconds: number, now = Date.now()): string {
  const body = Buffer.from(JSON.stringify({ p: payload, exp: now + ttlSeconds * 1000 })).toString("base64url");
  const mac = hmac(keys[0]!, body).toString("base64url");
  return `${body}.${mac}`;
}

export function unsignValue<T>(keys: string[], value: string | undefined, now = Date.now()): T | null {
  if (!value) return null;
  const [body, mac] = value.split(".");
  if (!body || !mac) return null;
  if (!hmacMatchesAny(keys, body, Buffer.from(mac, "base64url"))) return null;
  try {
    const parsed = JSON.parse(Buffer.from(body, "base64url").toString()) as { p: T; exp: number };
    return parsed.exp > now ? parsed.p : null;
  } catch {
    return null;
  }
}
