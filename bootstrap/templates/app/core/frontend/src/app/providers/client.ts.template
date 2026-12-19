// What the shell does with the client's signals (guide 104, CT-BOOT-004): a
// non-blocking reload prompt when the server runs another build, and back to
// login, remembering the page, when the session has ended.
import type { Router } from "vue-router";

import { showToast } from "@shared/composables";
import { onBuildChange, onSessionExpired } from "@shared/frappe";

import { portalPath } from "../router";

import type { Translator } from "./error-handler";

export function installClient(
  router: Router,
  i18n: Translator,
  navigate: (url: string) => void = (url) => window.location.assign(url),
  reload: () => void = () => window.location.reload(),
): void {
  onBuildChange(() => {
    showToast({
      severity: "info",
      summary: i18n.t("common.shell.update.summary"),
      detail: i18n.t("common.shell.update.detail"),
      actions: [{ label: i18n.t("common.shell.update.reload"), run: reload }],
      sticky: true,
      contrast: true,
    });
  });
  onSessionExpired(() => {
    const route = router.currentRoute.value;
    if (route.meta.public) return;
    // A full load: the page controller serves login with a guest's boot data.
    navigate(`${portalPath}/login?redirect=${encodeURIComponent(route.fullPath)}`);
  });
}
