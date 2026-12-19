// @vitest-environment node
// Contract test `slices` (FE-STR-002): every feature follows the slice layout
// of guide 101, core's `src/platform/*` features and every feature app's
// `features/*` alike. A slice holds only the slice's folders and files, has
// its `index.ts`, and a slice with views has the `routes.ts` that makes them
// reachable. Folders a feature does not need are left out.
/* eslint-disable security/detect-non-literal-fs-filename -- test: paths come from the repository */
import { existsSync, readdirSync } from "node:fs";
import path from "node:path";

import { describe, expect, it } from "vitest";

import { coreFrontend, discoverApps } from "../../plugins/apps";

const SLICE_FOLDERS = new Set([
  "api",
  "components",
  "composables",
  "stores",
  "types",
  "views",
  "locales",
]);
const SLICE_FILES = new Set(["routes.ts", "index.ts"]);

function slicesIn(dir: string): string[] {
  if (!existsSync(dir)) return [];
  return readdirSync(dir, { withFileTypes: true })
    .filter((entry) => entry.isDirectory())
    .map((entry) => path.join(dir, entry.name));
}

const slices = [
  ...slicesIn(path.join(coreFrontend, "src", "platform")),
  ...discoverApps().flatMap((app) => slicesIn(path.join(app.frontend, "features"))),
];
const name = (slice: string): string => path.relative(path.join(coreFrontend, ".."), slice);

describe("feature slices", () => {
  it("finds core's features", () => {
    expect(slices.length).toBeGreaterThan(0);
  });

  it("a slice holds only the slice's folders and files (FE-STR-002)", () => {
    const stray = slices.flatMap((slice) =>
      readdirSync(slice, { withFileTypes: true })
        .filter((entry) =>
          entry.isDirectory() ? !SLICE_FOLDERS.has(entry.name) : !SLICE_FILES.has(entry.name),
        )
        .map((entry) => `${name(slice)}/${entry.name}`),
    );
    expect(stray).toEqual([]);
  });

  it("a slice has its index.ts (FE-STR-002)", () => {
    const missing = slices.filter((slice) => !existsSync(path.join(slice, "index.ts")));
    expect(missing.map(name)).toEqual([]);
  });

  it("a slice with views has its routes.ts (FE-STR-002)", () => {
    const missing = slices.filter(
      (slice) =>
        existsSync(path.join(slice, "views")) && !existsSync(path.join(slice, "routes.ts")),
    );
    expect(missing.map(name)).toEqual([]);
  });
});
