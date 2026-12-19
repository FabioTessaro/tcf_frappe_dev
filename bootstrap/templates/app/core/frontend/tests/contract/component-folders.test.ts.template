// @vitest-environment node
// Contract test `component-folders` (FE-STR-003, FE-STR-005): components,
// views and layouts are folders following the component pattern (guide
// 101): <Name>.vue, <Name>.test.ts and index.ts; <Name>.scss when it has
// styles, <Name>.types.ts unless trivial, <Name>.stories.ts optional. Other
// .vue files in a folder are that component's private parts (ADR 0003);
// App.vue is the shell's root. Styles live in the SCSS file, scoped, and
// import abstracts only through `_index.scss` (FE-STY-004).
/* eslint-disable security/detect-non-literal-fs-filename -- test: paths come from the repository */
import { existsSync, readdirSync, readFileSync } from "node:fs";
import path from "node:path";

import { describe, expect, it } from "vitest";

const src = path.resolve(__dirname, "../../src");

function filesEnding(dir: string, suffix: string): string[] {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) return filesEnding(full, suffix);
    return entry.name.endsWith(suffix) ? [full] : [];
  });
}

const files = filesEnding(src, ".vue");
const folders = [...new Set(files.map((file) => path.dirname(file)))];

describe("component folders", () => {
  it("every .vue file is in a component folder: its own or its component's (FE-STR-003)", () => {
    const stray = files.filter((file) => {
      if (path.relative(src, file) === path.join("app", "App.vue")) return false;
      const folder = path.dirname(file);
      return !existsSync(path.join(folder, `${path.basename(folder)}.vue`));
    });
    expect(stray.map((file) => path.relative(src, file))).toEqual([]);
  });

  it("every component folder has its test and index.ts (FE-STR-003, FE-STR-005)", () => {
    const missing = folders
      .filter((folder) => existsSync(path.join(folder, `${path.basename(folder)}.vue`)))
      .flatMap((folder) => {
        const name = path.basename(folder);
        return [`${name}.test.ts`, "index.ts"]
          .filter((file) => !existsSync(path.join(folder, file)))
          .map((file) => path.relative(src, path.join(folder, file)));
      });
    expect(missing).toEqual([]);
  });

  it("component styles are scoped SCSS files (FE-STR-003, FE-STY-004)", () => {
    const wrong = files.flatMap((file) =>
      [...readFileSync(file, "utf8").matchAll(/<style\b([^>]*)>/g)]
        .filter(([, attrs = ""]) => !/\bscoped\b/.test(attrs) || !/\bsrc="/.test(attrs))
        .map(([tag]) => `${path.relative(src, file)}: ${tag}`),
    );
    expect(wrong).toEqual([]);
  });

  it("component SCSS imports abstracts only through _index.scss (FE-STY-004)", () => {
    const components = path.join(src, "shared", "components");
    const wrong = filesEnding(components, ".scss").flatMap((file) =>
      [...readFileSync(file, "utf8").matchAll(/@(?:use|import|forward)\s+["']([^"']+)["']/g)]
        .map(([, target = ""]) => target)
        .filter((target) => target !== "@/styles/abstracts" && !target.startsWith("sass:"))
        .map((target) => `${path.relative(src, file)}: ${target}`),
    );
    expect(wrong).toEqual([]);
  });
});
