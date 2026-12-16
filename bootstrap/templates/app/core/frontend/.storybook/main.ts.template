// Storybook of the shared components (guide 504: only for shared components).
// Runs locally on port 6006 (`just storybook`), never published with the
// portal. It reuses the portal's Vite configuration, without what
// only the portal build needs.
import type { StorybookConfig } from "@storybook/vue3-vite";

const config: StorybookConfig = {
  stories: ["../src/shared/components/**/*.stories.ts", "../stories/**/*.stories.ts"],
  addons: ["@storybook/addon-a11y", "@storybook/addon-docs"],
  framework: { name: "@storybook/vue3-vite", options: {} },
  core: { disableTelemetry: true, disableWhatsNewNotifications: true },
  viteFinal(config) {
    return {
      ...config,
      // Served from its own root, not under the portal's /assets/ path.
      base: "/",
      // Storybook's own bundles (docs, axe) are large by nature.
      build: { ...config.build, chunkSizeWarningLimit: 2048 },
      // The portal page and its preload belong to the portal build only.
      plugins: (config.plugins ?? []).filter(
        (plugin) =>
          !(plugin && typeof plugin === "object" && "name" in plugin) ||
          plugin.name !== "portal:copy-index-html",
      ),
    };
  },
};

export default config;
