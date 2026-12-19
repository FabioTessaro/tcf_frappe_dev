// emit-shared-assets (guide 107). From the icon union of every app's
// icons.json (FE-ICON-002) it generates:
//
// - src/icon-names.d.ts, so an unknown icon name fails type checking
//   (FE-ICON-004);
// - the subset icon font and its stylesheet in
//   src/assets/icons/material-symbols/generated/ (FE-ICON-003): the Icon
//   primitive imports the stylesheet, so the portal bundles both with hashed
//   names;
//
// and, after a build, publishes the website's copy in
// <core-app>/public/shared-assets/: the same font and stylesheet, the brand
// files and a manifest whose version changes with their content (FE-ASSET-001).
//
// Icons are drawn by code point, not by ligature: the subset keeps only the
// listed glyphs (a ligature would keep every icon spelled with the same
// letters). The font keeps the axes the design uses: FILL 0–1, wght 200–400
// (default 300), GRAD −25–0, opsz 20–48 (01.09).
/* eslint-disable security/detect-non-literal-fs-filename -- build tooling: paths come from the bench layout, never from user input */
import { createHash } from "node:crypto";
import {
  copyFileSync,
  existsSync,
  mkdirSync,
  readdirSync,
  readFileSync,
  writeFileSync,
} from "node:fs";
import path from "node:path";

import subsetFont from "subset-font";
import type { Plugin } from "vite";

import { coreApp, coreFrontend, generatedHeader, iconUnion } from "./apps.ts";

const iconNamesFile = path.join(coreFrontend, "src", "icon-names.d.ts");
export const iconSourceDir = path.join(coreFrontend, "src", "assets", "icons", "material-symbols");
export const iconSourceFont = path.join(iconSourceDir, "material-symbols-sharp.woff2");
export const iconCodepointsFile = path.join(iconSourceDir, "material-symbols-sharp.codepoints");
export const iconGeneratedDir = path.join(iconSourceDir, "generated");
const brandDir = path.join(coreFrontend, "src", "assets", "brand");
const sharedAssetsDir = path.join(coreFrontend, "..", coreApp, "public", "shared-assets");

/** File names of the generated icon font and stylesheet (stable: FE-ASSET-001). */
export const iconFontFile = "material-symbols.woff2";
export const iconStylesheetFile = "icons.css";

/** The axes kept in the subset (01.09). */
const axes = {
  wght: { min: 200, max: 400, default: 300 },
  GRAD: { min: -25, max: 0, default: 0 },
};

function writeIfChanged(file: string, content: string | Buffer): void {
  if (existsSync(file) && readFileSync(file).equals(Buffer.from(content))) return;
  mkdirSync(path.dirname(file), { recursive: true });
  writeFileSync(file, content);
}

/** Source of src/icon-names.d.ts for NAMES (exported for tests). */
export function iconNamesSource(names: string[]): string {
  const union = names.length ? names.map((n) => JSON.stringify(n)).join(" | ") : "never";
  return `${generatedHeader("every app's icons.json", "emit-shared-assets")}export type IconName = ${union};\n`;
}

/** Write src/icon-names.d.ts from the installed apps. */
export function writeIconNames(): void {
  writeIfChanged(iconNamesFile, iconNamesSource(iconUnion()));
}

/** The Material Symbols code points: icon name → code point (hex). */
export function readCodepoints(): Map<string, string> {
  return new Map(
    readFileSync(iconCodepointsFile, "utf8")
      .trim()
      .split("\n")
      .map((line) => line.split(" ") as [string, string]),
  );
}

/** Names of NAMES missing from the Material Symbols set. */
export function unknownIcons(names: string[], codepoints = readCodepoints()): string[] {
  return names.filter((name) => !codepoints.has(name));
}

/**
 * The icon stylesheet for NAMES: the @font-face of the subset (next to it),
 * the `ms` base class and one `ms-<name>` class per icon. Plain HTML uses it as
 * it is (<span class="ms ms-home" aria-hidden="true"></span>), sizing with
 * --ms-size and --ms-weight; the Icon primitive sets them from the tokens.
 */
export function iconStylesheet(names: string[], codepoints = readCodepoints()): string {
  const header = generatedHeader("every app's icons.json", "emit-shared-assets").replace(
    /^\/\/ (.*)\n$/,
    "/* $1 */\n",
  );
  const icons = names
    .map((name) => `.ms-${name}::before {\n  content: "\\${codepoints.get(name)}";\n}\n`)
    .join("");
  return `${header}@font-face {
  font-family: "Material Symbols Sharp";
  font-style: normal;
  font-weight: ${axes.wght.min} ${axes.wght.max};
  font-display: block;
  src: url("./${iconFontFile}") format("woff2");
}

.ms {
  display: inline-block;
  width: 1em;
  height: 1em;
  overflow: hidden;
  font-family: "Material Symbols Sharp";
  font-size: var(--ms-size, 1.5rem);
  font-style: normal;
  font-weight: var(--ms-weight, ${axes.wght.default});
  font-variation-settings:
    "FILL" var(--ms-fill, 0),
    "GRAD" var(--ms-grad, 0);
  font-optical-sizing: auto;
  line-height: 1;
  letter-spacing: normal;
  text-transform: none;
  white-space: nowrap;
  direction: ltr;
  user-select: none;
  -webkit-font-smoothing: antialiased;
}

.ms-filled {
  --ms-fill: 1;
}

${icons}`;
}

/**
 * Generate the icon names, the subset font and its stylesheet. A core app
 * without its icon set yet (FE-ICON-001) gets the names only: no font, so
 * icons don't show until the set is added.
 */
export async function writeIconAssets(): Promise<void> {
  writeIconNames();
  const names = iconUnion();
  if (!existsSync(iconSourceFont) || !existsSync(iconCodepointsFile)) {
    if (names.length)
      console.warn(
        `icons.json lists icons, but ${path.relative(coreFrontend, iconSourceDir)} has no Material Symbols font and code points yet (FE-ICON-001): no icon font is built`,
      );
    return;
  }
  const codepoints = readCodepoints();
  const unknown = unknownIcons(names, codepoints);
  if (unknown.length)
    throw new Error(
      `icons.json lists names that are not in Material Symbols: ${unknown.join(", ")} (FE-ICON-002)`,
    );
  const text = names.map((name) => String.fromCodePoint(parseInt(codepoints.get(name) ?? "", 16)));
  const font = await subsetFont(readFileSync(iconSourceFont), text.join(""), {
    targetFormat: "woff2",
    variationAxes: axes,
  });
  writeIfChanged(path.join(iconGeneratedDir, iconFontFile), font);
  writeIfChanged(
    path.join(iconGeneratedDir, iconStylesheetFile),
    iconStylesheet(names, codepoints),
  );
}

/** Publish the website's shared assets; returns the manifest (FE-ASSET-001). */
export function writeSharedAssets(): { version: string; icons: string[]; brand: string[] } {
  const hash = createHash("sha256");
  const copy = (from: string, to: string) => {
    hash.update(to).update(readFileSync(from));
    mkdirSync(path.dirname(path.join(sharedAssetsDir, to)), { recursive: true });
    copyFileSync(from, path.join(sharedAssetsDir, to));
  };
  for (const file of [iconFontFile, iconStylesheetFile])
    if (existsSync(path.join(iconGeneratedDir, file)))
      copy(path.join(iconGeneratedDir, file), file);
  const brand = existsSync(brandDir)
    ? readdirSync(brandDir)
        .filter((file) => file.endsWith(".svg"))
        .sort()
    : [];
  for (const file of brand) copy(path.join(brandDir, file), path.join("brand", file));
  const manifest = { version: hash.digest("hex").slice(0, 12), icons: iconUnion(), brand };
  writeIfChanged(
    path.join(sharedAssetsDir, "manifest.json"),
    `${JSON.stringify(manifest, null, 2)}\n`,
  );
  return manifest;
}

export function emitSharedAssetsPlugin(): Plugin {
  return {
    name: "portal:emit-shared-assets",
    async buildStart() {
      await writeIconAssets();
    },
    closeBundle() {
      writeSharedAssets();
    },
  };
}
