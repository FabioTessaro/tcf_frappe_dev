// Dates, times and time zones for the pickers (05.23), on Luxon. Components
// import these functions, never Luxon itself, so the library stays behind one
// file (a later move to Temporal changes only this one).
//
// Values, as stored and sent to the API:
// - a date is "YYYY-MM-DD", with no zone (a due date is the same day
//   everywhere); calendar arithmetic runs in UTC, where days are 24 h long;
// - a time of day is "HH:mm";
// - a moment (date and time) is an ISO 8601 instant in UTC
//   ("2026-11-28T13:30:00Z", SEC-BASE-009), shown and edited in a zone.
//
// Text follows the locale: the order of day, month and year, the separators,
// the 12- or 24-hour clock, the names of months and weekdays, the first day of
// the week.
import { DateTime, Info } from "luxon";

export type IsoDate = string;
export type IsoTime = string;
export type IsoInstant = string;

const isoDatePattern = /^\d{4}-\d{2}-\d{2}$/;
const isoTimePattern = /^([01]\d|2[0-3]):[0-5]\d$/;

const utcDay = (value: IsoDate): DateTime => DateTime.fromISO(value, { zone: "utc" });

// --- Zones ---------------------------------------------------------------------

/** The browser's time zone (IANA name). */
export function localZone(): string {
  return DateTime.local().zoneName ?? "UTC";
}

export function isValidZone(zone: string): boolean {
  return Info.isValidIANAZone(zone);
}

/** Every IANA zone the browser knows, sorted. */
export function timeZones(): string[] {
  const intl = Intl as typeof Intl & { supportedValuesOf?: (key: string) => string[] };
  return intl.supportedValuesOf?.("timeZone") ?? [localZone(), "UTC"];
}

/** The zone's offset at INSTANT (default now), as the locale writes it ("GMT+1"). */
export function zoneOffsetName(zone: string, locale: string, instant?: IsoInstant): string {
  const at = instant ? DateTime.fromISO(instant, { zone: "utc" }) : DateTime.utc();
  return at.setZone(zone).setLocale(locale).toFormat("ZZZZ");
}

// --- Dates ---------------------------------------------------------------------

export function isIsoDate(value: unknown): boolean {
  return typeof value === "string" && isoDatePattern.test(value) && utcDay(value).isValid;
}

/** Today in ZONE (default the browser's). */
export function today(zone = localZone()): IsoDate {
  return DateTime.now().setZone(zone).toISODate() ?? "";
}

/** The time now in ZONE, rounded down to STEP minutes. */
export function nowTime(zone = localZone(), step = 1): IsoTime {
  const now = DateTime.now().setZone(zone);
  const minute = Math.floor(now.minute / step) * step;
  return `${String(now.hour).padStart(2, "0")}:${String(minute).padStart(2, "0")}`;
}

export function addDays(value: IsoDate, days: number): IsoDate {
  return utcDay(value).plus({ days }).toISODate() ?? value;
}

/** Months later or earlier; the day is clamped to the month (31 Jan + 1 = 28 Feb). */
export function addMonths(value: IsoDate, months: number): IsoDate {
  return utcDay(value).plus({ months }).toISODate() ?? value;
}

export function addYears(value: IsoDate, years: number): IsoDate {
  return utcDay(value).plus({ years }).toISODate() ?? value;
}

/** The parts of a date (month 1–12). */
export function dateParts(value: IsoDate): { year: number; month: number; day: number } {
  const date = utcDay(value);
  return { year: date.year, month: date.month, day: date.day };
}

export function makeDate(year: number, month: number, day = 1): IsoDate {
  return DateTime.utc(year, month, day).toISODate() ?? "";
}

export function daysInMonth(year: number, month: number): number {
  return DateTime.utc(year, month, 1).daysInMonth ?? 31;
}

/**
 * Whether LOCALE names a region ("en-GB", "it-IT", "en-US"). A regional
 * locale brings all its conventions (date order, 12- or 24-hour clock, first
 * weekday). A bare language ("de", "ja") keeps its own date order (de
 * dd.mm.yyyy, ja yyyy/mm/dd), except month first (bare "en" is the US
 * order), where the portal's dd/mm/yyyy holds; its clock is 24-hour and its
 * weeks start on Monday (FE-I18N-010).
 */
export function hasRegion(locale: string): boolean {
  try {
    return Boolean(new Intl.Locale(locale).region);
  } catch {
    return false;
  }
}

/** First day of the week in LOCALE: 1 Monday … 7 Sunday (Monday without a region). */
export function weekStart(locale: string): number {
  return hasRegion(locale) ? Info.getStartOfWeek({ locale }) : 1;
}

/** Weekday of a date: 1 Monday … 7 Sunday. */
export function weekday(value: IsoDate): number {
  return utcDay(value).weekday;
}

/** Weekday names from the locale's first day. */
export function weekdayNames(locale: string, style: "narrow" | "short" | "long"): string[] {
  const names = Info.weekdays(style, { locale });
  const start = weekStart(locale) - 1;
  return [...names.slice(start), ...names.slice(0, start)];
}

export function monthNames(locale: string, style: "short" | "long"): string[] {
  return Info.months(style, { locale });
}

/** Six weeks of dates covering the month, from the locale's first weekday. */
export function monthGrid(year: number, month: number, locale: string): IsoDate[][] {
  const first = DateTime.utc(year, month, 1);
  const lead = (first.weekday - weekStart(locale) + 7) % 7;
  const start = first.minus({ days: lead });
  return Array.from({ length: 6 }, (_, week) =>
    Array.from({ length: 7 }, (_, day) => start.plus({ days: week * 7 + day }).toISODate() ?? ""),
  );
}

/** "November 2026" in the locale. */
export function formatMonthYear(year: number, month: number, locale: string): string {
  return DateTime.utc(year, month, 1)
    .setLocale(locale)
    .toLocaleString({ month: "long", year: "numeric" });
}

/** The full name of a day, for screen readers: "Friday 28 November 2026". */
export function formatLongDate(value: IsoDate, locale: string): string {
  return utcDay(value)
    .setLocale(locale)
    .toLocaleString({ weekday: "long", day: "numeric", month: "long", year: "numeric" });
}

/** "Fri 28 Nov 2026". */
export function formatMediumDate(value: IsoDate, locale: string): string {
  return utcDay(value)
    .setLocale(locale)
    .toLocaleString({ weekday: "short", day: "numeric", month: "short", year: "numeric" });
}

export interface DatePattern {
  /** Luxon format with padding, for display: "dd/MM/yyyy". */
  display: string;
  /** Luxon format without padding, for typing: "d/M/yyyy". */
  parse: string;
  /** The hint in English letters: "dd/mm/yyyy" (dateHint writes the language's). */
  hint: string;
  /** The hint's layout: "{day}/{month}/{year}". */
  template: string;
  /** Order of the parts. */
  order: ("day" | "month" | "year")[];
  separator: string;
}

const patterns = new Map<string, DatePattern>();

/** The default without a region: day, month, year. */
const defaultPattern: DatePattern = {
  display: "dd'/'MM'/'yyyy",
  parse: "d'/'M'/'yyyy",
  hint: "dd/mm/yyyy",
  template: "{day}/{month}/{year}",
  order: ["day", "month", "year"],
  separator: "/",
};

/**
 * How LOCALE writes a short numeric date; a bare language whose order is
 * month first (en) writes dd/mm/yyyy (see hasRegion).
 */
export function datePattern(locale: string): DatePattern {
  const own = localePattern(locale);
  return !hasRegion(locale) && own.order[0] === "month" ? defaultPattern : own;
}

function localePattern(locale: string): DatePattern {
  const known = patterns.get(locale);
  if (known) return known;
  const parts = new Intl.DateTimeFormat(locale, {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    timeZone: "UTC",
  }).formatToParts(new Date(Date.UTC(2026, 10, 28)));
  const order: DatePattern["order"] = [];
  let separator = "/";
  const display: string[] = [];
  const parse: string[] = [];
  const hint: string[] = [];
  const template: string[] = [];
  for (const part of parts) {
    if (part.type === "day") {
      order.push("day");
      display.push("dd");
      parse.push("d");
      hint.push("dd");
      template.push("{day}");
    } else if (part.type === "month") {
      order.push("month");
      display.push("MM");
      parse.push("M");
      hint.push("mm");
      template.push("{month}");
    } else if (part.type === "year") {
      order.push("year");
      display.push("yyyy");
      parse.push("yyyy");
      hint.push("yyyy");
      template.push("{year}");
    } else if (part.type === "literal") {
      separator = part.value.trim() || part.value;
      // Luxon formats: literal text is quoted.
      display.push(`'${part.value}'`);
      parse.push(`'${part.value}'`);
      hint.push(part.value);
      template.push(part.value);
    }
  }
  const pattern = {
    display: display.join(""),
    parse: parse.join(""),
    hint: hint.join(""),
    template: template.join(""),
    order,
    separator,
  };
  patterns.set(locale, pattern);
  return pattern;
}

/**
 * PATTERN's hint in the language's letters for day, month and year (LETTERS):
 * "gg/mm/aaaa" in Italian, "TT.MM.JJJJ" in German.
 */
export function dateHint(
  pattern: DatePattern,
  letters: { day: string; month: string; year: string },
): string {
  return pattern.template
    .replace("{day}", letters.day)
    .replace("{month}", letters.month)
    .replace("{year}", letters.year);
}

/** A date as the locale writes it: "28/11/2026". */
export function formatDate(value: IsoDate, locale: string): string {
  if (!isIsoDate(value)) return "";
  return utcDay(value).setLocale(locale).toFormat(datePattern(locale).display);
}

export type DateParseResult =
  { value: IsoDate } | { error: "format" } | { error: "day"; month: number; days: number };

/**
 * Read a typed date: the locale's order with any of / . - or a space between
 * the parts, two-digit years as 20xx, or ISO. Empty text is no date (null).
 * A day past the month's end says so ("November has 30 days").
 */
export function parseDate(text: string, locale: string): DateParseResult | null {
  const trimmed = text.trim();
  if (!trimmed) return null;
  if (isIsoDate(trimmed)) return { value: trimmed };
  const numbers = trimmed.split(/[\s./-]+/).filter(Boolean);
  const { order } = datePattern(locale);
  if (numbers.length !== 3 || numbers.some((part) => !/^\d+$/.test(part)))
    return { error: "format" };
  const at = (part: "day" | "month" | "year") => numbers.at(order.indexOf(part)) ?? "";
  const read = { day: Number(at("day")), month: Number(at("month")), year: Number(at("year")) };
  const yearText = at("year");
  if (yearText.length === 2) read.year += 2000;
  else if (yearText.length !== 4) return { error: "format" };
  if (read.month < 1 || read.month > 12 || read.day < 1) return { error: "format" };
  const days = daysInMonth(read.year, read.month);
  if (read.day > days) return { error: "day", month: read.month, days };
  return { value: makeDate(read.year, read.month, read.day) };
}

// --- Times -----------------------------------------------------------------------

export function isIsoTime(value: unknown): boolean {
  return typeof value === "string" && isoTimePattern.test(value);
}

/** Whether LOCALE uses a 12-hour clock (never without a region). */
export function uses12Hours(locale: string): boolean {
  if (!hasRegion(locale)) return false;
  const cycle = new Intl.DateTimeFormat(locale, { hour: "numeric" }).resolvedOptions().hourCycle;
  return cycle === "h12" || cycle === "h11";
}

/** "14:30", or "2:30 PM" where the locale uses a 12-hour clock. */
export function formatTime(value: IsoTime, locale: string): string {
  if (!isIsoTime(value)) return "";
  const time = DateTime.fromISO(`2000-01-01T${value}`, { zone: "utc" }).setLocale(locale);
  return time.toFormat(uses12Hours(locale) ? "h:mm a" : "HH:mm");
}

/** The AM and PM names of LOCALE. */
export function meridiems(locale: string): [string, string] {
  const [am, pm] = Info.meridiems({ locale });
  return [am ?? "AM", pm ?? "PM"];
}

/**
 * Read a typed time: "14:30", "14.30", "1430", "9", "2:30 pm". Empty is no
 * time (null); anything else that is not a time is undefined.
 */
export function parseTime(text: string, locale: string): IsoTime | null | undefined {
  const trimmed = text.trim().toLowerCase();
  if (!trimmed) return null;
  const [am, pm] = meridiems(locale).map((name) => name.toLowerCase());
  const letters = trimmed.replace(/[^a-z]/g, "");
  const isPm = letters === "p" || letters === "pm" || (pm ? trimmed.endsWith(pm) : false);
  const isAm = letters === "a" || letters === "am" || (am ? trimmed.endsWith(am) : false);
  if (letters && !isAm && !isPm) return undefined;
  // "14:30", "14.30", "1430", "930", "9".
  const [hours = "", minutes = "", ...extra] = trimmed.replace(/[^\d:.]/g, "").split(/[:.]/);
  let hourText = hours;
  let minuteText = minutes;
  if (!minutes && hours.length > 2) {
    hourText = hours.slice(0, -2);
    minuteText = hours.slice(-2);
  }
  if (extra.length || !/^\d{1,2}$/.test(hourText) || !/^(\d\d)?$/.test(minuteText))
    return undefined;
  let hour = Number(hourText);
  const minute = Number(minuteText || 0);
  if (isPm || isAm) {
    if (hour < 1 || hour > 12) return undefined;
    hour = (hour % 12) + (isPm ? 12 : 0);
  }
  if (hour > 23 || minute > 59) return undefined;
  return `${String(hour).padStart(2, "0")}:${String(minute).padStart(2, "0")}`;
}

// --- Moments in a zone -------------------------------------------------------------

/** The date and time of INSTANT on the clocks of ZONE. */
export function instantToLocal(
  instant: IsoInstant,
  zone: string,
): { date: IsoDate; time: IsoTime } | null {
  const moment = DateTime.fromISO(instant, { setZone: true });
  if (!moment.isValid) return null;
  const local = moment.setZone(zone);
  return { date: local.toISODate() ?? "", time: local.toFormat("HH:mm") };
}

/**
 * The instant at which the clocks of ZONE show DATE and TIME, in UTC. A time
 * skipped when the clocks go forward moves forward by the gap (02:30 → 03:30);
 * a time that happens twice when they go back is the first (the earlier one).
 */
export function localToInstant(date: IsoDate, time: IsoTime, zone: string): IsoInstant | null {
  const local = DateTime.fromISO(`${date}T${time}`, { zone });
  if (!local.isValid) return null;
  const [first] = local.getPossibleOffsets();
  return (first ?? local).toUTC().toISO({ suppressMilliseconds: true });
}

/** An instant as the locale writes it in ZONE: "28/11/2026 14:30". */
export function formatInstant(instant: IsoInstant, zone: string, locale: string): string {
  const local = instantToLocal(instant, zone);
  if (!local) return "";
  return `${formatDate(local.date, locale)} ${formatTime(local.time, locale)}`;
}
