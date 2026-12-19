import { describe, expect, it } from "vitest";

import {
  currencySymbol,
  decimalsOf,
  formatList,
  formatNumber,
  formatPercent,
  numberSeparators,
  parseNumber,
  roundTo,
} from "./number";

describe("number: the locale's marks", () => {
  it("knows grouping and decimal marks", () => {
    expect(numberSeparators("it")).toEqual({ group: ".", decimal: "," });
    expect(numberSeparators("en")).toEqual({ group: ",", decimal: "." });
  });

  it("formats with fraction digits, grouping and currencies", () => {
    expect(formatNumber(1240.5, "it", { minFractionDigits: 2 })).toBe("1.240,50");
    expect(formatNumber(1240.5, "en", { minFractionDigits: 2 })).toBe("1,240.50");
    expect(formatNumber(1240.5, "en", { grouping: false })).toBe("1240.5");
    expect(formatNumber(1.23456, "en", { maxFractionDigits: 2 })).toBe("1.23");
    expect(formatNumber(1240, "it", { currency: "EUR" })).toBe("1.240,00");
    expect(formatNumber(1240, "ja", { currency: "JPY" })).toBe("1,240");
    expect(currencySymbol("EUR", "it")).toBe("€");
    expect(currencySymbol("USD", "en")).toBe("$");
  });
});

describe("number: reading typed numbers", () => {
  it("reads both conventions", () => {
    expect(parseNumber("", "it")).toBeNull();
    expect(parseNumber("1.240,50", "it")).toBe(1240.5);
    expect(parseNumber("1,240.50", "it")).toBe(1240.5);
    expect(parseNumber("12,5", "it")).toBe(12.5);
    expect(parseNumber("12.5", "it")).toBe(12.5);
    expect(parseNumber("1.240", "it")).toBe(1240);
    expect(parseNumber("1.240", "en")).toBe(1.24);
    expect(parseNumber("1,240", "en")).toBe(1240);
    expect(parseNumber("1.240.500", "en")).toBe(1240500);
    expect(parseNumber("1 240 500", "fr")).toBe(1240500);
    expect(parseNumber("1'240.5", "de-CH")).toBe(1240.5);
  });

  it("reads minus signs and refuses words", () => {
    expect(parseNumber("-12", "it")).toBe(-12);
    expect(parseNumber("−12,5", "it")).toBe(-12.5);
    expect(parseNumber("12a", "it")).toBeNull();
    expect(parseNumber("-", "it")).toBeNull();
    expect(parseNumber(".", "it")).toBeNull();
  });

  it("counts decimals and rounds without float noise", () => {
    expect(decimalsOf(1)).toBe(0);
    expect(decimalsOf(0.05)).toBe(2);
    expect(decimalsOf(1e-7)).toBe(7);
    expect(roundTo(0.1 + 0.2, 2)).toBe(0.3);
    expect(roundTo(1.005, 0)).toBe(1);
  });
});

describe("percentages and lists in the locale", () => {
  it("writes a percentage as the locale does", () => {
    expect(formatPercent(0.5, "en")).toBe("50%");
    expect(formatPercent(0.5, "de")).toBe("50\u00a0%");
    expect(formatPercent(0.125, "en", 1)).toBe("12.5%");
  });

  it("joins a list as the locale does", () => {
    expect(formatList(["A", "B", "C"], "en")).toBe("A, B, and C");
    expect(formatList(["A", "B"], "it")).toBe("A e B");
    expect(formatList(["A", "B"], "en", "disjunction")).toBe("A or B");
  });
});
