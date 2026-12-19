import { describe, expect, it } from "vitest";

import { defaultLanguage, languageOf, languages } from "./languages";

describe("languages", () => {
  it("registers the default language", () => {
    expect(languages.map((l) => l.code)).toContain(defaultLanguage);
  });
  it("FE-I18N-012 every language is left-to-right", () => {
    expect(languages.filter((l) => l.dir !== "ltr").map((l) => l.code)).toEqual([]);
  });
  it("falls back to the default language (FE-I18N-003)", () => {
    expect(languageOf("xx").code).toBe(defaultLanguage);
    expect(languageOf(undefined).code).toBe(defaultLanguage);
    expect(languageOf(defaultLanguage).code).toBe(defaultLanguage);
  });
});
