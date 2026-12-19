// Contract test `locales-parity` (FE-I18N-002, FE-I18N-004): every locale
// folder of the core app and the installed apps has a file for every
// registered language, each with exactly the keys of the default language,
// under the folder's namespace. A plural message has exactly the plural forms
// of its language (shared/i18n/plural), and only plural messages have forms.
/* eslint-disable security/detect-non-literal-fs-filename -- build tooling: paths come from the bench layout, never from user input */
import { existsSync, readdirSync, readFileSync } from "node:fs";
import path from "node:path";

import { describe, expect, it } from "vitest";

import { coreApp, coreFrontend, discoverApps } from "../../plugins/apps";
import { defaultLanguage, languages } from "../../src/shared/i18n/languages";

function localeDirs(root: string): string[] {
  const found: string[] = [];
  const walk = (dir: string) => {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
      if (!entry.isDirectory() || ["node_modules", "coverage", ".cache"].includes(entry.name))
        continue;
      const sub = path.join(dir, entry.name);
      if (entry.name === "locales") found.push(sub);
      else walk(sub);
    }
  };
  if (existsSync(root)) walk(root);
  return found;
}

function keys(tree: unknown, prefix = ""): string[] {
  if (typeof tree !== "object" || tree === null) return [prefix];
  return Object.entries(tree).flatMap(([k, v]) => keys(v, prefix ? `${prefix}.${k}` : k));
}

function leaves(tree: unknown, prefix = ""): [string, string][] {
  if (typeof tree === "string") return [[prefix, tree]];
  if (typeof tree !== "object" || tree === null) return [];
  return Object.entries(tree).flatMap(([k, v]) => leaves(v, prefix ? `${prefix}.${k}` : k));
}

/** The message's forms: split on "|", except a literal {'|'}. */
const forms = (message: string) => message.replace(/\{'\|'\}/g, "").split("|").length;

/** The number of plural categories of LANG (CLDR, as Intl.PluralRules has them). */
const categories = (lang: string) =>
  new Intl.PluralRules(lang).resolvedOptions().pluralCategories.length;

const roots = [
  { app: coreApp, dir: path.join(coreFrontend, "src") },
  ...discoverApps().map((a) => ({ app: a.name, dir: a.frontend })),
];
const folders = roots.flatMap(({ app, dir }) => localeDirs(dir).map((d) => ({ app, dir: d })));

describe.each(folders)("locales of $dir", ({ app, dir }) => {
  const files = readdirSync(dir).filter((f) => f.endsWith(".json"));
  const read = (f: string): unknown => JSON.parse(readFileSync(path.join(dir, f), "utf8"));
  it("include the default language", () => {
    expect(files).toContain(`${defaultLanguage}.json`);
  });
  it("have a file for every registered language (FE-I18N-004)", () => {
    expect(files.sort()).toEqual(languages.map((l) => `${l.code}.json`).sort());
  });
  it("give plural messages exactly their language's plural forms", () => {
    const plural = new Set(
      leaves(read(`${defaultLanguage}.json`))
        .filter(([, message]) => forms(message) > 1)
        .map(([key]) => key),
    );
    for (const f of files) {
      const lang = f.replace(/\.json$/, "");
      for (const [key, message] of leaves(read(f))) {
        const expected = plural.has(key) ? categories(lang) : 1;
        expect(forms(message), `${f}: ${key}`).toBe(expected);
      }
    }
  });
  it("have the default language's keys in every language", () => {
    const expected = keys(read(`${defaultLanguage}.json`)).sort();
    for (const f of files) expect(keys(read(f)).sort()).toEqual(expected);
  });
  it("are namespaced (FE-I18N-002)", () => {
    const top = Object.keys(read(`${defaultLanguage}.json`) as object);
    const allowed = dir.includes(`${path.sep}shared${path.sep}i18n${path.sep}`)
      ? ["common"]
      : [app];
    expect(top.every((k) => allowed.includes(k))).toBe(true);
  });
});
