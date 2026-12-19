// End-to-end tests (guide 404): the core app's specs and every installed app's
// tests/e2e/specs, each on a desktop and a mobile viewport. They run against a
// seeded test site, never the development site (TST-E2E-001): E2E_BASE_URL,
// the disposable stack at level 2 or the bench's full test site
// (`just test-e2e`). tests/e2e/global-setup.ts, when there is one, signs the
// stored users in.
import { existsSync } from "node:fs";
import path from "node:path";

import { defineConfig, devices } from "@playwright/test";

import { coreApp, coreFrontend, discoverApps } from "./plugins/apps.ts";

const suites = [
  { name: coreApp, dir: path.join(coreFrontend, "tests", "e2e", "specs") },
  ...discoverApps().map((app) => ({
    name: app.name,
    dir: path.join(app.frontend, "tests", "e2e", "specs"),
  })),
];
// No default: the development site is not a test site.
const baseURL = process.env.E2E_BASE_URL;
if (!baseURL) throw new Error("E2E_BASE_URL is not set: run the specs with `just test-e2e`");

const viewports = { desktop: devices["Desktop Chrome"], mobile: devices["Pixel 7"] };
const globalSetup = path.join(coreFrontend, "tests", "e2e", "global-setup.ts");

export default defineConfig({
  // eslint-disable-next-line security/detect-non-literal-fs-filename -- a fixed path of this app
  globalSetup: existsSync(globalSetup) ? globalSetup : undefined,
  forbidOnly: !!process.env.CI,
  reporter: process.env.CI ? "line" : "list",
  use: { baseURL, trace: "retain-on-failure" },
  projects: suites.flatMap((suite) =>
    Object.entries(viewports).map(([viewport, device]) => ({
      name: `${suite.name}-${viewport}`,
      testDir: suite.dir,
      use: { ...device },
    })),
  ),
});
