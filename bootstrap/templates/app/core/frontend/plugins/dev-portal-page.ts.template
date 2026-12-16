// dev-portal-page (FE-COMP-011): under the Vite dev server the portal opens
// at http://localhost:5173/portal/…, like on the bench. Each portal page asks
// the bench for the same path, with the browser's cookies, so the page
// controller (www/portal.py) still decides: its redirects (the login wall) and
// cookies pass through, and its boot data (CT-BOOT-001) fills the dev server's
// own index.html, which loads the sources with hot reload.
//
// The bench page needs www/portal.html, the output of a build (FE-COMP-010).
// Without one, the dev server writes a stand-in that holds only the boot data;
// `just build` replaces it.
/* eslint-disable security/detect-non-literal-fs-filename -- build tooling: paths come from the bench layout, never from user input */
/* eslint-disable no-restricted-globals -- build tooling in Node, not portal code: FE-CLI-001 is about the browser's requests */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import type { IncomingHttpHeaders } from "node:http";
import path from "node:path";

import type { Plugin } from "vite";

import { coreApp, coreFrontend } from "./apps.ts";

/** The portal's path on the bench (www/portal.py: PORTAL_PATH). */
export const portalPath = "/portal";

const placeholder = `<!doctype html>
<!-- Written by the Vite dev server (plugins/dev-portal-page.ts): \`just build\` replaces it. -->
<html lang="en">
  <head><meta charset="UTF-8" /><title>Portal</title></head>
  <body>
    <p>The portal is not built: open it through the Vite dev server (port 5173), or run <code>just build</code>.</p>
    <script type="application/json" id="boot">
      {{ boot_json | safe }}
    </script>
  </body>
</html>
`;

const bootPattern = /<script[^>]*\bid="?boot"?[^>]*>([\s\S]*?)<\/script>/;

/** Whether URL is a portal page: the portal path or below it. */
export function isPortalPage(url: string): boolean {
  return url === portalPath || url.startsWith(`${portalPath}/`) || url.startsWith(`${portalPath}?`);
}

/** The boot data in a bench page, or undefined. */
export function bootOf(page: string): string | undefined {
  return bootPattern.exec(page)?.[1]?.trim();
}

/** LOCATION without the bench's origin, so a redirect stays on the dev server. */
export function localLocation(location: string, benchUrl: string): string {
  const origin = new URL(benchUrl).origin;
  return location.startsWith(origin) ? location.slice(origin.length) || "/" : location;
}

/** The browser's headers the page controller reads: session, language. */
function forwarded(headers: IncomingHttpHeaders): Record<string, string> {
  const { cookie, "accept-language": language, "user-agent": agent } = headers;
  return {
    accept: "text/html",
    ...(cookie ? { cookie } : {}),
    ...(language ? { "accept-language": language } : {}),
    ...(agent ? { "user-agent": agent } : {}),
  };
}

export function devPortalPagePlugin(benchUrl: string): Plugin {
  const indexHtml = path.join(coreFrontend, "index.html");
  const benchPage = path.join(coreFrontend, "..", coreApp, "www", "portal.html");
  return {
    name: "portal:dev-page",
    // The dev server only: not the build, not Vitest (which starts a server too).
    apply: (_config, env) => env.command === "serve" && !process.env.VITEST,
    configureServer(server) {
      if (!existsSync(benchPage)) {
        mkdirSync(path.dirname(benchPage), { recursive: true });
        writeFileSync(benchPage, placeholder);
      }
      // Added here, the middleware runs before Vite's own (base path, proxy).
      server.middlewares.use((req, res, next) => {
        const url = req.url ?? "";
        if (req.method === "GET" && url === "/") {
          res.statusCode = 302;
          res.setHeader("Location", portalPath);
          res.end();
          return;
        }
        if (req.method !== "GET" || !isPortalPage(url)) {
          next();
          return;
        }
        void (async () => {
          const response = await fetch(new URL(url, benchUrl), {
            redirect: "manual",
            headers: forwarded(req.headers),
          });
          for (const cookie of response.headers.getSetCookie())
            res.appendHeader("Set-Cookie", cookie);
          res.setHeader("Cache-Control", "no-store");
          if (response.status >= 300 && response.status < 400) {
            res.statusCode = response.status;
            res.setHeader(
              "Location",
              localLocation(response.headers.get("location") ?? portalPath, benchUrl),
            );
            res.end();
            return;
          }
          const boot = bootOf(await response.text());
          if (!response.ok || boot === undefined) {
            throw new Error(`the bench answered ${response.status} for ${url} without boot data`);
          }
          const template = readFileSync(indexHtml, "utf8").replace("{{ boot_json | safe }}", boot);
          res.statusCode = 200;
          res.setHeader("Content-Type", "text/html; charset=utf-8");
          res.end(await server.transformIndexHtml(url, template));
        })().catch(next);
      });
    },
  };
}
