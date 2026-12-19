// Errors (FE-SHELL-004): every uncaught error is reported with its trace id and
// the user sees a fallback message, translated by error code (FE-CLI-002); a
// failed lazy chunk load, a stale tab after a deploy, reloads the page once
// (FE-CACHE-003).
import type { App } from "vue";
import type { Router } from "vue-router";

import { showToast } from "@shared/composables";
import { AppError, NetworkError, errorKey } from "@shared/frappe";

const RELOADED = "portal:chunk-reload";

export interface Translator {
  t: (key: string, params?: Record<string, unknown>) => string;
  te: (key: string) => boolean;
}

export function isChunkLoadError(error: unknown): boolean {
  return (
    error instanceof Error &&
    /Failed to fetch dynamically imported module|Importing a module script failed|error loading dynamically imported module/i.test(
      error.message,
    )
  );
}

/** Reload once per tab; true when it reloaded. */
export function reloadOnce(storage: Storage, reload: () => void): boolean {
  if (storage.getItem(RELOADED)) return false;
  storage.setItem(RELOADED, "1");
  reload();
  return true;
}

/** The trace id of ERROR, when it comes from a request. */
export function traceOf(error: unknown): string | undefined {
  return error instanceof AppError || error instanceof NetworkError ? error.traceId : undefined;
}

/** What the user reads for ERROR: its code's message, never the raw error. */
export function userMessage(error: unknown, i18n: Translator): string {
  if (error instanceof NetworkError) return i18n.t("common.shell.network");
  if (error instanceof AppError)
    return i18n.t(
      errorKey(error.code, (key) => i18n.te(key)),
      error.params,
    );
  return i18n.t("errors.core.internal");
}

/** Report ERROR with its trace id and show the fallback message. */
export function handleError(error: unknown, i18n: Translator): void {
  const trace = traceOf(error);
  console.error(trace ? `trace_id=${trace}` : "uncaught error", error);
  showToast({ severity: "danger", summary: userMessage(error, i18n) });
}

export function installErrorHandler(app: App, router: Router, i18n: Translator): void {
  app.config.errorHandler = (error) => handleError(error, i18n);
  window.addEventListener("unhandledrejection", (event) => handleError(event.reason, i18n));
  router.onError((error) => {
    if (isChunkLoadError(error) && reloadOnce(sessionStorage, () => window.location.reload()))
      return;
    handleError(error, i18n);
  });
  router.afterEach(() => sessionStorage.removeItem(RELOADED));
}
