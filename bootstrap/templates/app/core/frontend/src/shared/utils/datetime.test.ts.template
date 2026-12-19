import { afterEach, describe, expect, it, vi } from "vitest";

import {
  addDays,
  addMonths,
  addYears,
  dateHint,
  dateParts,
  datePattern,
  daysInMonth,
  formatDate,
  formatInstant,
  formatLongDate,
  formatMediumDate,
  formatMonthYear,
  formatTime,
  instantToLocal,
  isIsoDate,
  isIsoTime,
  isValidZone,
  localToInstant,
  localZone,
  makeDate,
  meridiems,
  monthGrid,
  monthNames,
  parseDate,
  parseTime,
  timeZones,
  today,
  uses12Hours,
  weekday,
  weekdayNames,
  weekStart,
  zoneOffsetName,
} from "./datetime";

afterEach(() => vi.useRealTimers());

describe("datetime: zones", () => {
  it("knows the device's zone and checks IANA names", () => {
    expect(isValidZone(localZone())).toBe(true);
    expect(isValidZone("Europe/Rome")).toBe(true);
    expect(isValidZone("Mars/Olympus")).toBe(false);
    expect(timeZones()).toContain("Europe/Rome");
  });

  it("names a zone's offset at an instant (summer and winter time)", () => {
    expect(zoneOffsetName("Europe/Rome", "en", "2026-07-01T12:00:00Z")).toMatch(/GMT\+2/);
    expect(zoneOffsetName("Europe/Rome", "en", "2026-01-15T12:00:00Z")).toMatch(/GMT\+1/);
    expect(zoneOffsetName("UTC", "en")).toBeTruthy();
  });

  it("today depends on the zone", () => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date("2026-11-28T23:30:00Z"));
    expect(today("UTC")).toBe("2026-11-28");
    expect(today("Europe/Rome")).toBe("2026-11-29");
  });
});

describe("datetime: dates", () => {
  it("checks ISO dates", () => {
    expect(isIsoDate("2026-11-28")).toBe(true);
    expect(isIsoDate("2026-02-30")).toBe(false);
    expect(isIsoDate("28/11/2026")).toBe(false);
    expect(isIsoDate(20261128)).toBe(false);
  });

  it("does calendar arithmetic, clamping months", () => {
    expect(addDays("2026-02-28", 1)).toBe("2026-03-01");
    expect(addDays("2026-03-29", -1)).toBe("2026-03-28");
    expect(addMonths("2026-01-31", 1)).toBe("2026-02-28");
    expect(addYears("2024-02-29", 1)).toBe("2025-02-28");
    expect(dateParts("2026-11-28")).toEqual({ year: 2026, month: 11, day: 28 });
    expect(makeDate(2026, 11)).toBe("2026-11-01");
    expect(daysInMonth(2026, 11)).toBe(30);
    expect(daysInMonth(2024, 2)).toBe(29);
  });

  it("weeks start on the locale's first day", () => {
    expect(weekStart("it")).toBe(1);
    expect(weekStart("en-US")).toBe(7);
    expect(weekday("2026-11-28")).toBe(6);
    expect(weekdayNames("it", "short")[0]?.toLowerCase()).toMatch(/^lun/);
    expect(weekdayNames("en-US", "long")[0]).toBe("Sunday");
    expect(monthNames("en", "long")[10]).toBe("November");
  });

  it("a month grid is six weeks from the first weekday", () => {
    const grid = monthGrid(2026, 11, "it");
    expect(grid).toHaveLength(6);
    expect(grid.every((week) => week.length === 7)).toBe(true);
    expect(grid[0]?.[0]).toBe("2026-10-26");
    expect(grid.flat()).toContain("2026-11-30");
    expect(monthGrid(2026, 11, "en-US")[0]?.[0]).toBe("2026-11-01");
  });

  it("formats in the locale", () => {
    expect(formatMonthYear(2026, 11, "en")).toBe("November 2026");
    expect(formatLongDate("2026-11-28", "en-GB")).toMatch(/^Saturday,? 28 November 2026$/);
    expect(formatMediumDate("2026-11-28", "en-GB")).toMatch(/28 Nov 2026/);
    expect(formatDate("2026-11-28", "it")).toBe("28/11/2026");
    expect(formatDate("2026-11-28", "en-US")).toBe("11/28/2026");
    expect(formatDate("nonsense", "it")).toBe("");
  });

  it("knows each locale's pattern, once", () => {
    const italian = datePattern("it");
    expect(italian).toMatchObject({
      hint: "dd/mm/yyyy",
      order: ["day", "month", "year"],
      separator: "/",
    });
    expect(datePattern("it")).toBe(italian);
    expect(datePattern("en-US").order).toEqual(["month", "day", "year"]);
    expect(datePattern("de-DE").separator).toBe(".");
    // A bare language keeps its own order; month first (en) takes dd/mm/yyyy.
    expect(datePattern("en")).toMatchObject({
      hint: "dd/mm/yyyy",
      order: ["day", "month", "year"],
    });
    expect(datePattern("de")).toMatchObject({ template: "{day}.{month}.{year}", separator: "." });
    expect(datePattern("ja").order).toEqual(["year", "month", "day"]);
    expect(datePattern("zh").template).toBe("{year}/{month}/{day}");
  });

  it("writes the hint in the language's letters", () => {
    expect(dateHint(datePattern("it"), { day: "gg", month: "mm", year: "aaaa" })).toBe(
      "gg/mm/aaaa",
    );
    expect(dateHint(datePattern("de"), { day: "TT", month: "MM", year: "JJJJ" })).toBe(
      "TT.MM.JJJJ",
    );
    expect(dateHint(datePattern("ja"), { day: "dd", month: "mm", year: "yyyy" })).toBe(
      "yyyy/mm/dd",
    );
  });

  it("keeps a bare language on a 24-hour clock and weeks from Monday", () => {
    for (const language of ["en", "ja", "zh"]) {
      expect(uses12Hours(language), language).toBe(false);
      expect(weekStart(language), language).toBe(1);
    }
  });

  it("reads typed dates in the locale's order", () => {
    expect(parseDate("", "it")).toBeNull();
    expect(parseDate("28/11/2026", "it")).toEqual({ value: "2026-11-28" });
    expect(parseDate("28.11.26", "it")).toEqual({ value: "2026-11-28" });
    expect(parseDate("28 11 2026", "it")).toEqual({ value: "2026-11-28" });
    expect(parseDate("11/28/2026", "en-US")).toEqual({ value: "2026-11-28" });
    expect(parseDate("2026-11-28", "en-US")).toEqual({ value: "2026-11-28" });
  });

  it("says what is wrong with a typed date", () => {
    expect(parseDate("31/11/2026", "it")).toEqual({ error: "day", month: 11, days: 30 });
    expect(parseDate("28/13/2026", "it")).toEqual({ error: "format" });
    expect(parseDate("0/11/2026", "it")).toEqual({ error: "format" });
    expect(parseDate("28/11", "it")).toEqual({ error: "format" });
    expect(parseDate("28/11/202", "it")).toEqual({ error: "format" });
    expect(parseDate("aa/11/2026", "it")).toEqual({ error: "format" });
  });
});

describe("datetime: times", () => {
  it("checks and formats times on the locale's clock", () => {
    expect(isIsoTime("14:30")).toBe(true);
    expect(isIsoTime("24:00")).toBe(false);
    expect(uses12Hours("en-US")).toBe(true);
    expect(uses12Hours("it")).toBe(false);
    expect(formatTime("14:30", "it")).toBe("14:30");
    expect(formatTime("14:30", "en-US")).toBe("2:30 PM");
    expect(formatTime("bad", "it")).toBe("");
    expect(meridiems("en-US")).toEqual(["AM", "PM"]);
  });

  it("reads typed times", () => {
    expect(parseTime("", "it")).toBeNull();
    expect(parseTime("14:30", "it")).toBe("14:30");
    expect(parseTime("14.30", "it")).toBe("14:30");
    expect(parseTime("1430", "it")).toBe("14:30");
    expect(parseTime("930", "it")).toBe("09:30");
    expect(parseTime("9", "it")).toBe("09:00");
    expect(parseTime("2:30 pm", "en-US")).toBe("14:30");
    expect(parseTime("12 am", "en-US")).toBe("00:00");
    expect(parseTime("12:15 PM", "en-US")).toBe("12:15");
  });

  it("refuses what is not a time", () => {
    expect(parseTime("25:00", "it")).toBeUndefined();
    expect(parseTime("10:75", "it")).toBeUndefined();
    expect(parseTime("13 pm", "en-US")).toBeUndefined();
    expect(parseTime("10:30:15", "it")).toBeUndefined();
    expect(parseTime("soon", "it")).toBeUndefined();
    expect(parseTime("10:3", "it")).toBeUndefined();
  });
});

describe("datetime: moments in a zone", () => {
  it("shows an instant on the zone's clocks and back", () => {
    expect(instantToLocal("2026-11-28T13:30:00Z", "Europe/Rome")).toEqual({
      date: "2026-11-28",
      time: "14:30",
    });
    expect(instantToLocal("nonsense", "Europe/Rome")).toBeNull();
    expect(localToInstant("2026-11-28", "14:30", "Europe/Rome")).toBe("2026-11-28T13:30:00Z");
    expect(localToInstant("2026-02-30", "14:30", "Europe/Rome")).toBeNull();
    expect(formatInstant("2026-11-28T13:30:00Z", "Europe/Rome", "it")).toBe("28/11/2026 14:30");
    expect(formatInstant("nonsense", "Europe/Rome", "it")).toBe("");
  });

  it("a skipped time moves forward; a repeated one is the first", () => {
    // 29 March 2026, 02:00 → 03:00 in Rome.
    expect(localToInstant("2026-03-29", "02:30", "Europe/Rome")).toBe("2026-03-29T01:30:00Z");
    // 25 October 2026, 03:00 → 02:00: 02:30 happens twice; the first is CEST.
    expect(localToInstant("2026-10-25", "02:30", "Europe/Rome")).toBe("2026-10-25T00:30:00Z");
  });
});
