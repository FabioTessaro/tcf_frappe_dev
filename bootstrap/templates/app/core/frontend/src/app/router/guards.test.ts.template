import { describe, expect, it } from "vitest";
import { createMemoryHistory, createRouter } from "vue-router";

import type { SessionInfo } from "@shared/frappe";

import { installGuards, loginWall, roleGuard } from "./guards";

const view = { template: "<div />" };

function user(roles: string[] = []): SessionInfo {
  return { user: "u@example.com", full_name: "U", roles, user_type: "System User" };
}

function router(loggedIn?: boolean, roles: string[] = [], types?: string[]) {
  const r = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: "/login", name: "login", component: view, meta: { public: true } },
      { path: "/", name: "launcher", component: view },
      { path: "/hr", name: "hr", component: view },
      {
        path: "/payroll",
        component: view,
        meta: { roles: ["HR Manager", "Payroll"] },
        children: [
          { path: "", name: "payroll", component: view },
          { path: "audit", name: "payroll-audit", component: view, meta: { roles: ["Auditor"] } },
        ],
      },
      {
        path: "/suppliers",
        name: "suppliers",
        component: view,
        meta: { partyTypes: ["supplier"] },
      },
      { path: "/:pathMatch(.*)*", name: "not-found", component: view },
    ],
  });
  if (loggedIn === undefined) installGuards(r);
  else
    installGuards(
      r,
      () => (loggedIn ? user(roles) : undefined),
      () => types,
    );
  return r;
}

describe("loginWall (FE-SHELL-002)", () => {
  it("sends guests to login, remembering the destination", async () => {
    const r = router(false);
    await r.push("/hr?tab=1");
    expect(r.currentRoute.value.name).toBe("login");
    expect(r.currentRoute.value.query.redirect).toBe("/hr?tab=1");
  });
  it("lets guests open public routes (FE-SHELL-001)", async () => {
    const r = router(false);
    await r.push("/login");
    expect(r.currentRoute.value.name).toBe("login");
  });
  it("sends logged-in users away from login", async () => {
    const r = router(true);
    await r.push("/login");
    expect(r.currentRoute.value.name).toBe("launcher");
  });
  it("lets logged-in users open protected routes", async () => {
    const r = router(true);
    await r.push("/hr");
    expect(r.currentRoute.value.name).toBe("hr");
  });
  it("reads the session from the boot data by default (a guest here)", async () => {
    const r = router();
    await r.push("/hr");
    expect(r.currentRoute.value.name).toBe("login");
  });
  it("is a pure function of the route and the session", () => {
    const to = { meta: {}, fullPath: "/x", name: undefined } as never;
    expect(loginWall(to, true)).toBe(true);
  });
});

describe("roleGuard (FE-SHELL-002)", () => {
  it("opens a route when the user has any of its roles", async () => {
    const r = router(true, ["Payroll"]);
    await r.push("/payroll");
    expect(r.currentRoute.value.name).toBe("payroll");
  });
  it("shows not-found at the same address when every role is missing (FE-SHELL-006)", async () => {
    const r = router(true, ["Employee"]);
    await r.push("/payroll?tab=1#top");
    expect(r.currentRoute.value.name).toBe("not-found");
    expect(r.currentRoute.value.fullPath).toBe("/payroll?tab=1#top");
  });
  it("checks the roles of every matched route, parent and child", async () => {
    const r = router(true, ["Payroll"]);
    await r.push("/payroll/audit");
    expect(r.currentRoute.value.name).toBe("not-found");
    const both = router(true, ["Payroll", "Auditor"]);
    await both.push("/payroll/audit");
    expect(both.currentRoute.value.name).toBe("payroll-audit");
  });
  it("opens party-type routes to internal users by role alone (CT-REG-002)", async () => {
    const r = router(true, ["System Manager"]);
    await r.push("/suppliers");
    expect(r.currentRoute.value.name).toBe("suppliers");
  });
  it("opens party-type routes to external users of a party of that type", async () => {
    const supplier = router(true, [], ["customer", "supplier"]);
    await supplier.push("/suppliers");
    expect(supplier.currentRoute.value.name).toBe("suppliers");
    const customer = router(true, [], ["customer"]);
    await customer.push("/suppliers");
    expect(customer.currentRoute.value.name).toBe("not-found");
  });
  it("leaves routes without roles to every logged-in user", () => {
    const to = { matched: [{ meta: {} }], path: "/hr", query: {}, hash: "" } as never;
    expect(roleGuard(to, [])).toBe(true);
  });
  it("comes after the login wall: guests go to login, not to not-found", async () => {
    const r = router(false);
    await r.push("/payroll");
    expect(r.currentRoute.value.name).toBe("login");
  });
});
