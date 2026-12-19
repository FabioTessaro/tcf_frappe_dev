import { http, HttpResponse } from "msw";
import { afterEach, describe, expect, it } from "vitest";
import { effectScope, nextTick, ref } from "vue";

import { server } from "../../../tests/mocks/server";

import { resetClient } from "./client";
import { useList, useResource } from "./resource";
import { AppError } from "./types";

const scopes: ReturnType<typeof effectScope>[] = [];
function inScope<T>(make: () => T): T {
  const scope = effectScope();
  scopes.push(scope);
  return scope.run(make) as T;
}

async function settled(): Promise<void> {
  for (let i = 0; i < 10; i++) await new Promise((resolve) => setTimeout(resolve, 0));
  await nextTick();
}

afterEach(() => {
  for (const scope of scopes.splice(0)) scope.stop();
  resetClient();
});

const ROWS = Array.from({ length: 5 }, (_, i) => ({ id: i + 1 }));

/** A list endpoint over ROWS that records the queries it received. */
function listEndpoint(seen: URLSearchParams[]) {
  return http.get("/api/method/x.orders.api.list", ({ request }) => {
    const params = new URL(request.url).searchParams;
    seen.push(params);
    const page = Number(params.get("page"));
    const rows = Number(params.get("rows"));
    const items = ROWS.slice((page - 1) * rows, page * rows);
    return HttpResponse.json({ message: { items, total: ROWS.length, page } });
  });
}

describe("useResource (guide 104)", () => {
  it("loads, and loads again when the params change", async () => {
    server.use(
      http.get("/api/method/x.orders.api.get", ({ request }) =>
        HttpResponse.json({ message: { name: new URL(request.url).searchParams.get("name") } }),
      ),
    );
    const name = ref("A-1");
    const order = inScope(() =>
      useResource<{ name: string }>("x.orders.api.get", () => ({ name: name.value })),
    );
    expect(order.loading.value).toBe(true);
    await settled();
    expect(order.data.value).toEqual({ name: "A-1" });
    name.value = "A-2";
    await settled();
    expect(order.data.value).toEqual({ name: "A-2" });
    expect(order.loading.value).toBe(false);
  });

  it("keeps the error by code (FE-CLI-002)", async () => {
    server.use(
      http.get("/api/method/x.orders.api.get", () =>
        HttpResponse.json(
          {
            error: {
              code: "core.not_found",
              params: {},
              message: "",
              fields: [],
              trace_id: "t",
            },
          },
          { status: 404 },
        ),
      ),
    );
    const order = inScope(() => useResource("x.orders.api.get"));
    await settled();
    expect(order.error.value).toBeInstanceOf(AppError);
    expect((order.error.value as AppError).code).toBe("core.not_found");
  });

  it("waits when not immediate", async () => {
    const order = inScope(() => useResource("x.orders.api.get", undefined, { immediate: false }));
    await settled();
    expect(order.loading.value).toBe(false);
    expect(order.data.value).toBeUndefined();
  });
});

describe("useList (BE-API-031, 034)", () => {
  it("sends the list query and reads the envelope", async () => {
    const seen: URLSearchParams[] = [];
    server.use(listEndpoint(seen));
    const list = inScope(() =>
      useList<{ id: number }>("x.orders.api.list", {
        rows: 2,
        sort: [{ field: "date", order: "desc" }],
        params: { party: "P-1" },
      }),
    );
    await settled();
    expect(list.items.value).toEqual([{ id: 1 }, { id: 2 }]);
    expect(list.total.value).toBe(5);
    expect(list.hasMore.value).toBe(true);
    const query = seen.at(-1);
    expect(query?.get("party")).toBe("P-1");
    expect(JSON.parse(query?.get("sort") ?? "")).toEqual([{ field: "date", order: "desc" }]);
    expect(JSON.parse(query?.get("filters") ?? "")).toEqual({});
  });

  it("appends the next page with loadMore, and starts over on a new filter", async () => {
    const seen: URLSearchParams[] = [];
    server.use(listEndpoint(seen));
    const list = inScope(() => useList<{ id: number }>("x.orders.api.list", { rows: 2 }));
    await settled();
    await list.loadMore();
    expect(list.items.value.map((row) => row.id)).toEqual([1, 2, 3, 4]);
    await list.loadMore();
    await list.loadMore(); // nothing left: no request
    expect(list.items.value).toHaveLength(5);
    expect(seen).toHaveLength(3);
    list.filters.value = { status: { values: ["Open"] } };
    await settled();
    expect(list.page.value).toBe(1);
    expect(list.items.value.map((row) => row.id)).toEqual([1, 2]);
  });

  it("loads a page in place", async () => {
    server.use(listEndpoint([]));
    const list = inScope(() => useList<{ id: number }>("x.orders.api.list", { rows: 2 }));
    await settled();
    await list.load(3);
    expect(list.items.value).toEqual([{ id: 5 }]);
    expect(list.hasMore.value).toBe(false);
  });
});
