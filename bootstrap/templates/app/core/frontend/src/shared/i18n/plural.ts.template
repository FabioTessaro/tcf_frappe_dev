// Plural forms per language (FE-I18N-008). A message lists its forms with "|" in CLDR order, exactly the
// categories the language has: zero, one, two, few, many, other (English:
// "{count} file | {count} files"; French and Italian: one | many | other;
// Polish: one | few | many | other; Japanese: other). The category comes
// from Intl.PluralRules, so 21 is "one" in Russian and 0.5 is "other" in
// English. A text for nothing ("No files") is a key of its own, never an
// extra form: a form count can't tell it from a language's own forms.
// vue-i18n calls the rule with the count and the number of forms.

const order = ["zero", "one", "two", "few", "many", "other"] as const;

const cache = new Map<string, { rules: Intl.PluralRules; categories: string[] }>();

function rulesOf(locale: string) {
  let entry = cache.get(locale);
  if (!entry) {
    const rules = new Intl.PluralRules(locale);
    const present = rules.resolvedOptions().pluralCategories as readonly string[];
    entry = { rules, categories: order.filter((category) => present.includes(category)) };
    cache.set(locale, entry);
  }
  return entry;
}

/** The index of the form for COUNT among FORMS forms, in LOCALE. */
export function pluralChoice(locale: string, count: number, forms: number): number {
  if (forms < 2) return 0;
  const { rules, categories } = rulesOf(locale);
  const index = Math.max(0, categories.indexOf(rules.select(Math.abs(count))));
  // With fewer forms than categories (a message not yet translated, one |
  // other in French), the last form stands for the rest.
  return Math.min(index, forms - 1);
}

/** vue-i18n's pluralRules for the language CODES. */
export function pluralRules(
  codes: readonly string[],
): Record<string, (choice: number, choicesLength: number) => number> {
  return Object.fromEntries(
    codes.map((code) => [
      code,
      (choice: number, choicesLength: number) => pluralChoice(code, choice, choicesLength),
    ]),
  );
}
