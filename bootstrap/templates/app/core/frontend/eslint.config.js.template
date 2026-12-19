// ESLint of the portal: the shared configuration (eslint.shared.js, copied by
// `just sync-config`, DEL-TOOL-003) plus the boundary rules of the layout
// (FE-STR-001, 004, 006), the direction of the shared component categories
// (guide 101) and the request rules (FE-CLI-001).
//
// scripts/portal.ts runs it from the bench's apps folder with --config, so the
// same configuration covers the core app and every installed app's frontend.
// Element patterns are relative to that folder: <app>/frontend/...
import path from "node:path";
import { fileURLToPath } from "node:url";

import boundaries from "eslint-plugin-boundaries";

import shared from "./eslint.shared.js";

const here = path.dirname(fileURLToPath(import.meta.url));

export default [
  { ignores: ["**/node_modules/**", "**/coverage/**", "**/.cache/**", "**/dist/**", "**/*.d.ts"] },
  ...shared,
  {
    // Template layout is Prettier's (the shared configuration: "ESLint does
    // not format"); eslint-plugin-vue's layout rules contradict it on void
    // elements and attribute wrapping. To move into eslint.shared.js in the
    // platform repository.
    files: ["**/*.vue"],
    rules: {
      "vue/html-self-closing": "off",
      "vue/max-attributes-per-line": "off",
      "vue/singleline-html-element-content-newline": "off",
      "vue/multiline-html-element-content-newline": "off",
      "vue/html-indent": "off",
      "vue/html-closing-bracket-newline": "off",
      // vue-tsc checks names in single-file components, as tsc does in .ts
      // files (where typescript-eslint already turns no-undef off); browser
      // globals would otherwise need listing. Belongs in the platform's
      // eslint.shared.js too.
      "no-undef": "off",
    },
  },
  {
    files: ["**/*.{ts,vue}"],
    plugins: { boundaries },
    settings: {
      "import/resolver": {
        typescript: { project: path.join(here, "tsconfig.json") },
      },
      // Generated declarations (src/icon-names.d.ts): types for every layer.
      "boundaries/ignore": ["**/frontend/src/*.d.ts"],
      "boundaries/elements": [
        { type: "shell", pattern: "*/frontend/src/app" },
        { type: "platform", pattern: "*/frontend/src/platform/*", capture: ["core", "feature"] },
        { type: "sdk", pattern: "*/frontend/src/sdk" },
        // Shared components by category, matched before the rest of shared/.
        {
          type: "shared-component",
          pattern: "*/frontend/src/shared/components/*",
          capture: ["app", "category"],
        },
        { type: "shared", pattern: "*/frontend/src/shared" },
        { type: "styles", pattern: "*/frontend/src/styles" },
        { type: "assets", pattern: "*/frontend/src/assets" },
        { type: "app-feature", pattern: "*/frontend/features/*", capture: ["app", "feature"] },
        { type: "app-shared", pattern: "*/frontend/shared", capture: ["app"] },
        // The rest of an app's frontend (manifest.ts); listed last, so features and shared match first.
        { type: "app-root", pattern: "*/frontend", capture: ["app"] },
      ],
    },
    rules: {
      // Dependency direction app → platform / features → shared (guide 101).
      "boundaries/dependencies": [
        "error",
        {
          default: "disallow",
          policies: [
            { allow: { to: { element: { types: ["shared"] } } } },
            // Shared components: for everything outside shared/; inside it,
            // only other components, in the direction primitives → forms,
            // overlays, data, feedback → layout, navigation (guide 101).
            {
              from: {
                element: { types: ["shell", "platform", "app-root", "app-feature", "app-shared"] },
              },
              allow: { to: { element: { types: ["shared-component"] } } },
            },
            {
              from: { element: { types: ["shared-component"] } },
              allow: {
                to: {
                  element: {
                    types: ["shared-component"],
                    captured: { category: "{{ from.element.captured.category }}" },
                  },
                },
              },
            },
            {
              from: {
                element: {
                  types: ["shared-component"],
                  captured: { category: "{forms,overlays,data,feedback,layout,navigation}" },
                },
              },
              allow: {
                to: {
                  element: { types: ["shared-component"], captured: { category: "primitives" } },
                },
              },
            },
            {
              from: {
                element: {
                  types: ["shared-component"],
                  captured: { category: "{forms,overlays,data,feedback,layout,navigation}" },
                },
              },
              allow: {
                to: {
                  element: {
                    types: ["shared-component"],
                    captured: { category: "{forms,overlays,data,feedback}" },
                  },
                },
              },
            },
            {
              from: {
                element: {
                  types: ["shared-component"],
                  captured: { category: "{layout,navigation}" },
                },
              },
              allow: {
                to: {
                  element: {
                    types: ["shared-component"],
                    captured: { category: "{layout,navigation}" },
                  },
                },
              },
            },
            // Icon and Logo render the icon font and the brand files (FE-ICON-004).
            {
              from: {
                element: { types: ["shared-component"], captured: { category: "primitives" } },
              },
              allow: { to: { element: { types: ["assets"] } } },
            },
            {
              from: { element: { types: ["sdk"] } },
              allow: { to: { element: { types: ["sdk"] } } },
            },
            {
              from: { element: { types: ["shell"] } },
              allow: {
                to: { element: { types: ["shell", "platform", "sdk", "styles", "assets"] } },
              },
            },
            {
              from: { element: { types: ["platform"] } },
              allow: { to: { element: { types: ["sdk"] } } },
            },
            {
              from: { element: { types: ["platform"] } },
              allow: {
                to: {
                  element: {
                    types: ["platform"],
                    captured: { feature: "{{ from.element.captured.feature }}" },
                  },
                },
              },
            },
            {
              from: { element: { types: ["app-root", "app-feature", "app-shared"] } },
              allow: { to: { element: { types: ["sdk"] } } },
            },
            {
              from: { element: { types: ["app-root", "app-feature", "app-shared"] } },
              allow: {
                to: {
                  element: {
                    types: ["app-shared"],
                    captured: { app: "{{ from.element.captured.app }}" },
                  },
                },
              },
            },
            {
              from: { element: { types: ["app-root"] } },
              allow: {
                to: {
                  element: {
                    types: ["app-feature"],
                    captured: { app: "{{ from.element.captured.app }}" },
                  },
                },
              },
            },
            {
              from: { element: { types: ["app-feature"] } },
              allow: {
                to: {
                  element: {
                    types: ["app-feature"],
                    captured: {
                      app: "{{ from.element.captured.app }}",
                      feature: "{{ from.element.captured.feature }}",
                    },
                  },
                },
              },
            },
          ],
        },
      ],
      // Every HTTP call goes through shared/frappe/client.ts (FE-CLI-001).
      "no-restricted-globals": [
        "error",
        { name: "fetch", message: "Use shared/frappe (FE-CLI-001)." },
        { name: "XMLHttpRequest", message: "Use shared/frappe (FE-CLI-001)." },
      ],
      "no-restricted-imports": [
        "error",
        { paths: [{ name: "axios", message: "Use shared/frappe (FE-CLI-001)." }] },
      ],
    },
  },
  {
    files: ["*/frontend/src/shared/frappe/client.ts"],
    rules: { "no-restricted-globals": "off" },
  },
  {
    // Tooling and tests: Node globals, no layout.
    files: [
      "*/frontend/*.{js,ts}",
      "*/frontend/plugins/**",
      "*/frontend/scripts/**",
      "**/*.test.ts",
      "*/frontend/tests/**",
      "*/frontend/.storybook/**",
      "*/frontend/stories/**",
      "**/*.stories.ts",
    ],
    rules: { "boundaries/dependencies": "off" },
  },
];
