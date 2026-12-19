// @vitest-environment node
// Contract test `texts`: shared components take their built-in texts as
// overrides (FE-I18N-005) and their tests assert those texts through
// translation keys, never as literals (TST-STR-005).
//
// - A component folder whose code calls t("common.…") declares `texts?:` in
//   its types and calls useTexts; shared/components holds no locale files.
// - In a component test, a string literal inside a matcher's arguments, an
//   aria-label selector or a text comparison (=== "…") must not be one of
//   the component's built-in texts (a message of a namespace in
//   its TextOverrides union, any plural form, placeholders matching
//   anything). A literal the test also feeds in elsewhere in the file (an
//   item label that happens to read "Delete") is test data and allowed.
/* eslint-disable security/detect-non-literal-fs-filename, security/detect-non-literal-regexp -- test: paths and patterns come from the repository */
import { existsSync, readdirSync, readFileSync } from "node:fs";
import path from "node:path";

import { describe, expect, it } from "vitest";

import en from "../../src/shared/i18n/locales/en.json";

const components = path.resolve(__dirname, "../../src/shared/components");

const folders = readdirSync(components, { withFileTypes: true })
  .filter((group) => group.isDirectory())
  .flatMap((group) =>
    readdirSync(path.join(components, group.name), { withFileTypes: true })
      .filter((entry) => entry.isDirectory())
      .map((entry) => path.join(components, group.name, entry.name)),
  );

// Folders whose texts prop and useTexts call come from another folder's code:
// TreeTable extends TableBaseProps and runs the DataTable engine (use-table).
const textsFrom: Record<string, string> = { TreeTable: "data/DataTable" };
const textsFolder = (folder: string) => {
  const from = textsFrom[path.basename(folder)];
  return from ? path.join(components, from) : folder;
};

const read = (file: string) => readFileSync(file, "utf8");
const filesOf = (folder: string, suffix: string) =>
  readdirSync(folder)
    .filter((name) => name.endsWith(suffix))
    .map((name) => path.join(folder, name));

/** The namespaces of the folder's TextOverrides unions. */
function namespaces(folder: string): string[] {
  return filesOf(textsFolder(folder), ".types.ts").flatMap((file) =>
    [...read(file).matchAll(/TextOverrides<([^>]*)>/g)].flatMap((union) =>
      [...(union[1] ?? "").matchAll(/"([\w.]+)"/g)].map((name) => name[1] ?? ""),
    ),
  );
}

/** Every message form under common, by key. */
function messages(tree: unknown, prefix = ""): [string, string][] {
  if (typeof tree === "string")
    return tree.split(" | ").map((form): [string, string] => [prefix, form.trim()]);
  if (typeof tree !== "object" || tree === null) return [];
  return Object.entries(tree).flatMap(([key, value]) =>
    messages(value, prefix ? `${prefix}.${key}` : key),
  );
}
const common = messages(en.common);

function matcherFor(message: string): (text: string) => boolean {
  if (!message.includes("{")) return (text) => text === message;
  // Placeholders only, or nearly so ("{label}, {badge}"), would match any
  // text: such messages are left to review.
  if (message.replace(/\{\w+\}|[^A-Za-z]/g, "").length < 4) return () => false;
  const escaped = message.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const pattern = new RegExp(`^${escaped.replace(/\\\{\w+\\\}/g, ".+?")}$`, "s");
  return (text) => pattern.test(text);
}

const MATCHER =
  /\.(toBe|toEqual|toStrictEqual|toContain|toContainEqual|toMatch|toHaveBeenCalledWith|toHaveBeenLastCalledWith)\(/g;
const LITERAL = /"((?:[^"\\\n]|\\.)*)"|'((?:[^'\\\n]|\\.)*)'|`((?:[^`\\]|\\.)*)`/g;

/** The argument text of each matcher call, with its offsets. */
function matcherArguments(source: string): { start: number; end: number }[] {
  const found: { start: number; end: number }[] = [];
  for (const call of source.matchAll(MATCHER)) {
    const start = (call.index ?? 0) + call[0].length;
    let depth = 1;
    let at = start;
    while (depth > 0 && at < source.length) {
      const char = source.charAt(at);
      if ("([{".includes(char)) depth += 1;
      else if (")]}".includes(char)) depth -= 1;
      else if ("\"'`".includes(char)) {
        at += 1;
        while (at < source.length && source.charAt(at) !== char)
          at += source.charAt(at) === "\\" ? 2 : 1;
      }
      at += 1;
    }
    found.push({ start, end: at - 1 });
  }
  return found;
}

function literalTexts(source: string, testFile: string): string[] {
  const builtIn = new Set(namespaces(path.dirname(testFile)));
  const own = common
    .filter(([key]) => [...builtIn].some((ns) => key === ns || key.startsWith(`${ns}.`)))
    .map(([key, message]) => ({ key, test: matcherFor(message) }));
  const spans = matcherArguments(source);
  const outside = spans.reduceRight(
    (text, span) => text.slice(0, span.start) + text.slice(span.end),
    source,
  );
  const problems: string[] = [];
  const check = (raw: string, template: boolean) => {
    const text = template ? raw.replace(/\$\{[^}]*\}/g, "x") : raw;
    const hit = text.trim() ? own.find(({ test }) => test(text)) : undefined;
    if (hit) problems.push(`${JSON.stringify(raw)} is common.${hit.key}`);
  };
  // Matcher arguments, unless the literal is test data fed in elsewhere.
  for (const span of spans) {
    for (const literal of source.slice(span.start, span.end).matchAll(LITERAL)) {
      if (outside.includes(literal[0])) continue;
      check(literal[1] ?? literal[2] ?? literal[3] ?? "", literal[3] !== undefined);
    }
  }
  // Elements found by their text: aria-label selectors and text comparisons.
  for (const literal of source.matchAll(LITERAL)) {
    const raw = literal[1] ?? literal[2] ?? literal[3] ?? "";
    for (const label of raw.matchAll(/aria-label=["']([^"'$]+)["']/g)) check(label[1] ?? "", false);
  }
  for (const compared of source.matchAll(/===\s*("(?:[^"\\\n]|\\.)*")/g)) {
    const raw = JSON.parse(compared[1] ?? '""') as string;
    if (source.split(compared[1] ?? "").length === 2) check(raw, false);
  }
  return problems;
}

describe("texts", () => {
  it("a component with built-in texts takes overrides (FE-I18N-005)", () => {
    const missing: string[] = [];
    for (const folder of folders) {
      const code = filesOf(folder, ".vue").map(read).join("\n");
      if (!/\bt\(\s*["'`]common\./.test(code)) continue;
      const source = textsFolder(folder);
      const types = filesOf(source, ".types.ts").map(read).join("\n");
      const setup = [...filesOf(source, ".vue"), ...filesOf(source, ".ts")].map(read).join("\n");
      const name = path.basename(folder);
      if (!/\btexts\?:\s*TextOverrides</.test(types)) missing.push(`${name}: no texts prop`);
      if (!/\buseTexts\(/.test(setup)) missing.push(`${name}: no useTexts`);
    }
    expect(missing).toEqual([]);
  });

  it("shared components hold no locale files (FE-I18N-005)", () => {
    expect(folders.filter((folder) => existsSync(path.join(folder, "locales")))).toEqual([]);
  });

  it("component tests assert built-in texts through keys (TST-STR-005)", () => {
    const problems = folders.flatMap((folder) =>
      filesOf(folder, ".test.ts").flatMap((file) =>
        literalTexts(read(file), file).map(
          (problem) => `${path.relative(components, file)}: ${problem}`,
        ),
      ),
    );
    expect(problems).toEqual([]);
  });
});
