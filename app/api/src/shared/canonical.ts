/**
 * Canonical JSON (RFC 8785) and content fingerprints. Computed only in the platform module (PRD PLT-08, ENG-10).
 * Numbers are refused: quantities and money must be passed as decimal strings so no float rounding can creep in.
 */
import { createRequire } from "node:module";
import { sha256Hex } from "./crypto.js";

// canonicalize ships CommonJS whose default export the NodeNext types do not model; load it explicitly.
const canonicalize = createRequire(import.meta.url)("canonicalize") as (input: unknown) => string | undefined;

export const FINGERPRINT_VERSION = 1;

function assertNoNumbers(v: unknown, path: string): void {
  if (typeof v === "number") throw new Error(`fingerprint input has a number at ${path}; use a decimal string`);
  if (Array.isArray(v)) {
    v.forEach((x, i) => {
      assertNoNumbers(x, `${path}[${i}]`);
    });
  } else if (v && typeof v === "object") for (const [k, x] of Object.entries(v)) assertNoNumbers(x, `${path}.${k}`);
}

function isPlain(v: object): boolean {
  const proto = Object.getPrototypeOf(v);
  return proto === Object.prototype || proto === null;
}

function nfc(v: unknown): unknown {
  if (typeof v === "string") return v.normalize("NFC");
  if (Array.isArray(v)) return v.map(nfc);
  if (v && typeof v === "object" && !isPlain(v)) throw new Error("canonical JSON takes plain objects only; convert dates and buffers to strings first");
  if (v && typeof v === "object") return Object.fromEntries(Object.entries(v).map(([k, x]) => [k.normalize("NFC"), nfc(x)]));
  return v;
}

export function canonicalJson(value: unknown): string {
  const out = canonicalize(nfc(value));
  if (out === undefined) throw new Error("value cannot be canonicalised");
  return out;
}

/** Fingerprint of a document's content: SHA-256 over canonical JSON, with the version recorded. */
export function fingerprint(content: Record<string, unknown>): { version: number; sha256: string } {
  assertNoNumbers(content, "$");
  return { version: FINGERPRINT_VERSION, sha256: sha256Hex(canonicalJson({ v: FINGERPRINT_VERSION, content })) };
}
