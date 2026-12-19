// The portal's language, chosen from the language menu (FE-I18N). The
// portal offers the site's enabled languages it has strings for (the
// registry of shared/i18n). A choice switches the strings at once, then is
// kept: guests in Frappe's `preferred_language` cookie (read by Frappe for
// guests: the next visit and the emails of the sign-in pages use it);
// signed-in users on their account (SAVE, the account feature), which
// Frappe, Desk and emails follow.
import { computed } from "vue";
import { useI18n } from "vue-i18n";

import { boot, type Language } from "@shared/frappe";
import { applyLanguage, languages as registry } from "@shared/i18n";

export const COOKIE = "preferred_language";
const YEAR = 60 * 60 * 24 * 365;

/** A language to offer: its code and its name in that language ("Italiano"). */
export type LanguageOption = Pick<Language, "code" | "name">;

/** The languages to offer: enabled on the site (SITE) and known to the portal. */
export function offered(site: readonly Language[] | undefined): LanguageOption[] {
  const known = new Set(registry.map((language) => language.code));
  const enabled = (site ?? []).filter((language) => known.has(language.code));
  if (enabled.length) return enabled.map(({ code, name }) => ({ code, name }));
  // No boot data (the Vite dev server): every registered language, named in itself.
  return registry.map(({ code }) => ({
    code,
    name: new Intl.DisplayNames([code], { type: "language" }).of(code) ?? code,
  }));
}

/** Keep CODE for the guest's next requests and visits. */
export function remember(code: string, doc: Document = document): void {
  const secure = doc.location.protocol === "https:" ? "; Secure" : "";
  doc.cookie = `${COOKIE}=${encodeURIComponent(code)}; path=/; max-age=${YEAR}; SameSite=Lax${secure}`;
}

/**
 * The language menu's model. SAVE keeps a choice (default: the guest cookie);
 * when it fails, the previous language comes back and the error is rethrown.
 */
export function useLanguage(save: (code: string) => Promise<void> | void = remember) {
  const { locale } = useI18n({ useScope: "global" });
  const options = offered(boot.available_languages);
  const show = (code: string) => {
    locale.value = code;
    applyLanguage(code);
  };
  const current = computed({
    get: () => locale.value,
    set: (code: string) => {
      const previous = locale.value;
      show(code);
      void Promise.resolve(save(code)).catch((error: unknown) => {
        show(previous);
        throw error;
      });
    },
  });
  return { options, current };
}
