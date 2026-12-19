import type { RouteLocationNormalized, RouteLocationRaw, Router } from "vue-router";

import { hasAnyRole, hasPartyType } from "@sdk";
import { boot, partyTypes, type SessionInfo } from "@shared/frappe";

/**
 * The login wall (FE-SHELL-002, UX only: the page controller and the API
 * enforce access). Guests go to login and come back to where they were going;
 * logged-in users don't see the login page.
 */
export function loginWall(to: RouteLocationNormalized, loggedIn: boolean): true | RouteLocationRaw {
  if (to.meta.public) return loggedIn && to.name === "login" ? { name: "launcher" } : true;
  return loggedIn ? true : { name: "login", query: { redirect: to.fullPath } };
}

/**
 * The role and party-type check of app routes (FE-SHELL-002, UX only): every
 * matched route's roles, any one of them, and for an external user its party
 * types, any one of them (TYPES: the user's, undefined for an internal user;
 * CT-REG-002). A blocked route shows the not-found view at the same address:
 * the portal doesn't say whether an app exists (FE-SHELL-006).
 */
export function roleGuard(
  to: RouteLocationNormalized,
  roles: readonly string[],
  types?: readonly string[],
): true | RouteLocationRaw {
  const allowed = to.matched.every(
    (record) => hasAnyRole(roles, record.meta.roles) && hasPartyType(types, record.meta.partyTypes),
  );
  if (allowed) return true;
  return {
    name: "not-found",
    params: { pathMatch: to.path.split("/").filter(Boolean) },
    query: to.query,
    hash: to.hash,
  };
}

/** Both guards, reading the session and party types of the boot data by default. */
export function installGuards(
  router: Router,
  session: () => SessionInfo | undefined = () => boot.session,
  types: () => readonly string[] | undefined = () => partyTypes(),
): void {
  router.beforeEach((to) => {
    const current = session();
    const wall = loginWall(to, current !== undefined);
    if (wall !== true || !current) return wall;
    return roleGuard(to, current.roles, types());
  });
}
