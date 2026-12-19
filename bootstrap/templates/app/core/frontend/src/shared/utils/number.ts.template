// Numbers in the user's locale (05.08): formatted on blur with the locale's
// grouping and decimal marks (1.240,50 in Italian, 1,240.50 in English) and
// stored as plain numbers. Typing and pasting accept both conventions.

export interface NumberFormatOptions {
  /** Digits after the decimal mark: at least, at most. */
  minFractionDigits?: number;
  maxFractionDigits?: number;
  /** Thousands grouping (default true). */
  grouping?: boolean;
  /** An ISO 4217 currency: the value is formatted as an amount, without its symbol. */
  currency?: string;
}

/** The locale's grouping and decimal marks. */
export function numberSeparators(locale: string): { group: string; decimal: string } {
  const parts = new Intl.NumberFormat(locale).formatToParts(12345.6);
  return {
    group: parts.find((part) => part.type === "group")?.value ?? ",",
    decimal: parts.find((part) => part.type === "decimal")?.value ?? ".",
  };
}

/** VALUE as the locale writes it. */
export function formatNumber(
  value: number,
  locale: string,
  options: NumberFormatOptions = {},
): string {
  const currency = options.currency
    ? new Intl.NumberFormat(locale, { style: "currency", currency: options.currency })
    : undefined;
  const fraction = currency?.resolvedOptions().maximumFractionDigits;
  return new Intl.NumberFormat(locale, {
    minimumFractionDigits: options.minFractionDigits ?? fraction ?? 0,
    maximumFractionDigits: Math.max(
      options.maxFractionDigits ?? fraction ?? 20,
      options.minFractionDigits ?? fraction ?? 0,
    ),
    useGrouping: options.grouping ?? true,
  }).format(value);
}

/** FRACTION (0.5) as the locale writes a percentage: "50%", "50 %", "%50". */
export function formatPercent(fraction: number, locale: string, maxFractionDigits = 0): string {
  return new Intl.NumberFormat(locale, {
    style: "percent",
    maximumFractionDigits: maxFractionDigits,
  }).format(fraction);
}

/** ITEMS joined as the locale joins a list: "A, B and C" ("A, B o C" with "or"). */
export function formatList(
  items: readonly string[],
  locale: string,
  type: "conjunction" | "disjunction" | "unit" = "conjunction",
): string {
  return new Intl.ListFormat(locale, { style: "long", type }).format(items);
}

/** The currency's symbol in LOCALE ("€"). */
export function currencySymbol(currency: string, locale: string): string {
  return (
    new Intl.NumberFormat(locale, { style: "currency", currency })
      .formatToParts(0)
      .find((part) => part.type === "currency")?.value ?? currency
  );
}

/** "1.240", "1 240 500": groups of three after a first group of one to three. */
function groupLike(value: string): boolean {
  const groups = value.split(/[.,'’\s ]/);
  const [first, ...rest] = groups;
  return (
    rest.length > 0 &&
    Boolean(first) &&
    (first?.length ?? 0) <= 3 &&
    rest.every((group) => group.length === 3) &&
    groups.every((group) => /^\d+$/.test(group))
  );
}

/**
 * Read typed or pasted TEXT as a number, or null when it is not one. Spaces,
 * apostrophes and both marks are accepted: with both a dot and a comma, the
 * last is the decimal mark; with only one kind, it is a group mark when every
 * group after it has three digits and the locale groups with it, the decimal
 * mark otherwise. The minus may be the ASCII hyphen or the typographic sign.
 */
export function parseNumber(text: string, locale: string): number | null {
  let value = text.trim().replace(/[−–]/g, "-");
  if (!value) return null;
  const negative = value.startsWith("-");
  if (negative) value = value.slice(1).trim();
  if (!/^[\d.,'’\s ]+$/.test(value) || !/\d/.test(value)) return null;
  const { group } = numberSeparators(locale);
  const lastDot = value.lastIndexOf(".");
  const lastComma = value.lastIndexOf(",");
  let decimalMark: string | undefined;
  if (lastDot >= 0 && lastComma >= 0) decimalMark = lastDot > lastComma ? "." : ",";
  else if (lastDot >= 0 || lastComma >= 0) {
    const mark = lastDot >= 0 ? "." : ",";
    const count = value.split(mark).length - 1;
    // "1.240.500": groups. "1.240": groups where the locale groups with a
    // dot, a decimal elsewhere. "12.5": a decimal.
    const grouped = groupLike(value) && (count > 1 || mark === group);
    decimalMark = grouped ? undefined : mark;
  }
  let digits = value;
  if (decimalMark) {
    const index = digits.lastIndexOf(decimalMark);
    digits = `${digits.slice(0, index).replace(/\D/g, "")}.${digits.slice(index + 1).replace(/\D/g, "")}`;
  } else digits = digits.replace(/\D/g, "");
  const number = Number(digits);
  if (!Number.isFinite(number)) return null;
  return negative ? -number : number;
}

/** Decimal places of a step (0.05 → 2), to keep stepping free of float noise. */
export function decimalsOf(value: number): number {
  const text = String(value);
  if (text.includes("e-")) return Number(text.split("e-")[1]);
  return text.includes(".") ? (text.split(".")[1]?.length ?? 0) : 0;
}

/** VALUE rounded to DECIMALS places. */
export function roundTo(value: number, decimals: number): number {
  const factor = 10 ** decimals;
  return Math.round(value * factor) / factor;
}
