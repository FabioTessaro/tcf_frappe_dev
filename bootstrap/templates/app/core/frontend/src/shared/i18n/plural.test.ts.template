import { describe, expect, it } from "vitest";

import { pluralChoice, pluralRules } from "./plural";

describe("plural forms (CLDR categories)", () => {
  it("English: one | other", () => {
    expect([1, 2, 0, 0.5].map((count) => pluralChoice("en", count, 2))).toEqual([0, 1, 1, 1]);
  });

  it("French, Italian, Spanish: one | many | other; three forms are never none | one | other", () => {
    // fr: 0 and 1 are one; 1 000 000 is many.
    expect([0, 1, 2, 1000000].map((count) => pluralChoice("fr", count, 3))).toEqual([0, 0, 2, 1]);
    expect([1, 2].map((count) => pluralChoice("it", count, 3))).toEqual([0, 2]);
    // Written as one | other only: still right.
    expect([1, 2].map((count) => pluralChoice("es", count, 2))).toEqual([0, 1]);
  });

  it("Japanese and Chinese: one form", () => {
    expect(pluralChoice("ja", 1, 1)).toBe(0);
    expect(pluralChoice("zh", 5, 1)).toBe(0);
  });

  it("Polish and Russian: one | few | many | other", () => {
    // pl: 1 one, 2 few, 5 many, 22 few, 1.5 other.
    expect([1, 2, 5, 22, 1.5].map((count) => pluralChoice("pl", count, 4))).toEqual([
      0, 1, 2, 1, 3,
    ]);
    // ru: 21 is one.
    expect(pluralChoice("ru", 21, 4)).toBe(0);
  });

  it("falls back to the last form when a message has fewer forms", () => {
    expect(pluralChoice("pl", 5, 2)).toBe(1);
    expect(pluralChoice("en", 5, 1)).toBe(0);
  });

  it("builds vue-i18n rules per language", () => {
    const rules = pluralRules(["en", "pl"]);
    expect(rules.en?.(1, 2)).toBe(0);
    expect(rules.pl?.(3, 4)).toBe(1);
  });
});
