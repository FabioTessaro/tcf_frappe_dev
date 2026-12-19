// The whole portal in a test (guide 401, integration tests): the shell's
// routes and guards as main.ts builds them, every core view and layout, the
// core strings, on an in-memory history under /portal. The session is the boot
// data's, as on the portal page: SESSION here, a guest without one; PARTIES
// make the user external.
import { flushPromises } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";

import App from "@/app/App.vue";
import AppShellLayout from "@/app/layouts/AppShellLayout";
import { installGuards } from "@/app/router/guards";
import { appRoutes } from "@/app/router/register-apps";
import { catchAllRoute, coreRoutes } from "@/app/router/routes";
import auth from "@/platform/auth/locales/en.json";
import launcher from "@/platform/launcher/locales/en.json";
import type { AppManifest } from "@sdk";
import { boot, type PartyInfo, type SessionInfo } from "@shared/frappe";
import { mergeLocales, type Messages } from "@shared/i18n";

import { render } from "./render";

/** The core strings of the views (the shared ones and the error messages come with render). */
export const coreStrings = mergeLocales(auth, launcher);

/** A signed-in internal user with ROLES. */
export function fakeSession(roles: string[] = []): SessionInfo {
  return { user: "ada@example.com", full_name: "Ada Lovelace", roles, user_type: "System User" };
}

export interface PortalOptions {
  /** The signed-in user; none for a guest. */
  session?: SessionInfo;
  /** The parties of an external user; none for an internal user. */
  parties?: PartyInfo[];
  /** The apps' manifests, whose routes the router gets (the build's registry). */
  manifests?: AppManifest[];
  /** More strings, e.g. the apps' titles. */
  messages?: Messages;
}

/** Mount the portal at PATH as OPTIONS say. */
export async function mountPortal(
  path: string,
  { session, parties, manifests = [], messages = {} }: PortalOptions = {},
) {
  boot.session = session;
  boot.parties = parties;
  const router = createRouter({
    history: createMemoryHistory("/portal"),
    routes: [...coreRoutes, ...appRoutes(manifests, AppShellLayout), catchAllRoute],
  });
  installGuards(router);
  await router.push(path);
  await router.isReady();
  const wrapper = render(
    App,
    { global: { plugins: [router] } },
    mergeLocales(coreStrings, messages),
  );
  await flushPromises();
  return { wrapper, router };
}

/** Back to a guest page (call after each test). */
export function resetPortal(): void {
  delete boot.session;
  delete boot.parties;
}
