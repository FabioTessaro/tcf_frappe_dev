// Mount a component with the portal's providers (guide 401): a fresh Pinia
// and the core strings and error messages in English, plus a feature's own (MESSAGES). Feature
// apps reuse it through @tests.
import { mount, type ComponentMountingOptions } from "@vue/test-utils";
import { createPinia, setActivePinia } from "pinia";
import { defineComponent, type Component } from "vue";
import { createI18n } from "vue-i18n";

import { errorMessages } from "@shared/frappe";
import { mergeLocales, pluralRules, type Messages } from "@shared/i18n";
import en from "@shared/i18n/locales/en.json";

export function render<C extends Component>(
  component: C,
  options: ComponentMountingOptions<C> = {},
  messages: Messages = {},
) {
  const pinia = createPinia();
  setActivePinia(pinia);
  const i18n = createI18n({
    legacy: false,
    locale: "en",
    messages: { en: mergeLocales(en, errorMessages.en ?? {}, messages) },
    pluralRules: pluralRules(["en"]),
  });
  return mount(component, {
    attachTo: document.body,
    ...options,
    global: { ...options.global, plugins: [pinia, i18n, ...(options.global?.plugins ?? [])] },
  } as ComponentMountingOptions<C>);
}

/** A matchMedia stand-in (jsdom has none): QUERIES that match, changeable. */
export function fakeMatchMedia(matching: string[] = []) {
  const lists = new Map<string, { matches: boolean; listeners: Set<(e: unknown) => void> }>();
  const matchMedia = (query: string) => {
    let entry = lists.get(query);
    if (!entry) {
      entry = { matches: matching.includes(query), listeners: new Set() };
      lists.set(query, entry);
    }
    const list = entry;
    return {
      get matches() {
        return list.matches;
      },
      media: query,
      addEventListener: (_: string, fn: (e: unknown) => void) => list.listeners.add(fn),
      removeEventListener: (_: string, fn: (e: unknown) => void) => list.listeners.delete(fn),
    } as unknown as MediaQueryList;
  };
  return {
    matchMedia,
    /** Change whether QUERY matches and notify the listeners. */
    set(query: string, matches: boolean) {
      matchMedia(query);
      const list = lists.get(query);
      if (!list) return;
      list.matches = matches;
      for (const fn of list.listeners) fn({ matches, media: query });
    },
    listeners: (query: string) => lists.get(query)?.listeners.size ?? 0,
  };
}

/**
 * Mount TEMPLATE with COMPONENTS and the bindings SETUP returns: a test's
 * own harness, without declaring a component in the test file.
 */
export function renderTemplate(
  template: string,
  components: Record<string, Component>,
  setup: () => Record<string, unknown> = () => ({}),
) {
  return render(defineComponent({ components, setup, template }));
}
