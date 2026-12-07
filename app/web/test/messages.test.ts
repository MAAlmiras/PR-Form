import { describe, expect, it } from "vitest";
import { ar, en } from "../src/i18n/messages";

describe("interface strings (NFR-08)", () => {
  it("English and Arabic have exactly the same keys, none empty", () => {
    expect(Object.keys(ar).sort()).toEqual(Object.keys(en).sort());
    for (const [k, v] of Object.entries(ar)) expect(v.trim(), k).not.toBe("");
  });
  it("Arabic strings use no em dash and no Latin question mark", () => {
    for (const v of Object.values(ar)) {
      expect(v).not.toMatch(/—/);
      expect(v).not.toMatch(/\?/);
    }
  });
});
