// Built-in texts of shared components (FE-I18N-005): the defaults come from
// the core common strings (`common.*`), and every shared component accepts
// replacements through its `texts` prop.
//
// useTexts returns vue-i18n's composer with a `t` that looks a `common.*`
// key up in the overrides first. Overrides apply to the component and to
// the shared components inside it (a data table's paginator, a drawer's
// sheet): each component merges its own `texts` over those of the shared
// component around it. Called without a source (a component's private
// parts), it only inherits.
//
// An override keeps the default's placeholders ({name}) and plural forms
// (the language's CLDR forms, "one | other" in English), chosen as vue-i18n
// chooses them (shared/i18n/plural).
//
// Numbers given as named values or as the plural count are written as the
// locale writes them ("1,240" in English, "1.240" in Italian) before they
// fill a placeholder; components pass plain numbers.
import { computed, inject, provide, type ComputedRef, type InjectionKey } from "vue";
import { useI18n, type Composer } from "vue-i18n";

import { pluralChoice } from "@shared/i18n";
import { formatNumber } from "@shared/utils";

type Overrides = Readonly<Record<string, string | undefined>>;
type Named = Readonly<Record<string, unknown>>;

const textsKey: InjectionKey<ComputedRef<Overrides>> = Symbol("texts");

const prefix = "common.";

/**
 * The arguments of t(KEY, …ARGS) with numbers written for LOCALE: named
 * values, and the plural count as {count} and {n} unless named already.
 * Returns the named values and the count (still a number, for the form).
 */
export function localizeArgs(
  args: readonly unknown[],
  locale: string,
): { named?: Record<string, unknown>; count?: number } {
  let named: Named | undefined;
  let count: number | undefined;
  for (const arg of args) {
    if (typeof arg === "number") count = arg;
    else if (arg && typeof arg === "object") named = arg as Named;
  }
  if (!named && count === undefined) return {};
  const written = count === undefined ? undefined : formatNumber(count, locale);
  const entries: [string, unknown][] =
    written === undefined
      ? []
      : [
          ["count", written],
          ["n", written],
        ];
  for (const [name, value] of Object.entries(named ?? {})) {
    entries.push([name, typeof value === "number" ? formatNumber(value, locale) : value]);
  }
  return { named: Object.fromEntries(entries), count };
}

/**
 * A message whose placeholders the template draws itself (a number in its
 * own style): its text parts and placeholder names, in the message's word
 * order, overrides included. T is useTexts' t.
 */
export function textSegments(
  t: (key: string, named: Record<string, unknown>) => string,
  key: string,
  names: readonly string[],
): { text?: string; slot?: string }[] {
  const mark = "\u0000";
  const marked = Object.fromEntries(names.map((name) => [name, `${mark}${name}${mark}`]));
  return t(key, marked)
    .split(mark)
    .map((part, index) => (index % 2 ? { slot: part } : { text: part }))
    .filter((part) => part.slot !== undefined || part.text);
}

/** Fill an override as vue-i18n fills a message: plural form, then {name}. */
export function formatText(
  message: string,
  named: Named = {},
  count?: number,
  locale = "en",
): string {
  const forms = message.split(/\s*\|\s*/);
  const chosen =
    count === undefined || forms.length < 2
      ? (forms[0] ?? "")
      : (forms.at(pluralChoice(locale, count, forms.length)) ?? "");
  const values = new Map(
    Object.entries(
      localizeArgs(count === undefined ? [named] : [named, count], locale).named ?? {},
    ),
  );
  return chosen.replace(/\{\s*(\w+)\s*\}/g, (whole, name: string) =>
    values.has(name) ? String(values.get(name)) : whole,
  );
}

export function useTexts(source?: () => Overrides | undefined): Composer {
  const composer = useI18n() as unknown as Composer;
  const inherited = inject(textsKey, undefined);
  const overrides = computed<Overrides>(() => ({
    ...inherited?.value,
    ...source?.(),
  }));
  if (source) provide(textsKey, overrides);

  const translate = ((key: string, ...args: unknown[]) => {
    const locale = composer.locale.value;
    const { named, count } = localizeArgs(args, locale);
    const override = key.startsWith(prefix) ? overrides.value[key.slice(prefix.length)] : undefined;
    if (override !== undefined) return formatText(override, named, count, locale);
    const t = composer.t as (key: string, ...rest: unknown[]) => string;
    if (count !== undefined) return t(key, named ?? {}, count);
    return named ? t(key, named) : t(key);
  }) as Composer["t"];

  return new Proxy(composer, {
    get: (target, property, receiver) =>
      property === "t" ? translate : Reflect.get(target, property, receiver),
  });
}
