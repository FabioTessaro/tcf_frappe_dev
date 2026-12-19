import { http, HttpResponse } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";
import { createMemoryHistory, createRouter } from "vue-router";

import { useToasts } from "@shared/composables";
import { boot, request } from "@shared/frappe";

import { server } from "../../../tests/mocks/server";

import { installClient } from "./client";

const i18n = { t: (key: string) => key, te: () => true };
const view = { template: "<div />" };

function router() {
  return createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: "/login", name: "login", component: view, meta: { public: true } },
      { path: "/hr", name: "hr", component: view },
    ],
  });
}

afterEach(() => {
  delete boot.build_id;
});

describe("installClient", () => {
  it("sends the user to login, remembering the page, when the session ends", async () => {
    const r = router();
    await r.push("/hr?tab=1");
    const navigate = vi.fn();
    installClient(r, i18n, navigate);
    server.use(
      http.get("/x", () =>
        HttpResponse.json(
          {
            error: {
              code: "core.session_expired",
              params: {},
              message: "",
              fields: [],
              trace_id: "t",
            },
          },
          { status: 401 },
        ),
      ),
    );
    await request("/x").catch(() => undefined);
    expect(navigate).toHaveBeenCalledWith("/portal/login?redirect=%2Fhr%3Ftab%3D1");
  });

  it("offers a reload when the server runs another build (CT-BOOT-004, FE-CACHE-004)", async () => {
    boot.build_id = "old";
    const reload = vi.fn();
    installClient(router(), i18n, vi.fn(), reload);
    server.use(http.get("/y", () => HttpResponse.json({}, { headers: { "X-Build-Id": "new" } })));
    await request("/y");
    const toast = useToasts()[0];
    expect(toast?.summary).toBe("common.shell.update.summary");
    expect(toast?.life).toBe(0);
    toast?.actions[0]?.run();
    expect(reload).toHaveBeenCalledOnce();
  });
});
