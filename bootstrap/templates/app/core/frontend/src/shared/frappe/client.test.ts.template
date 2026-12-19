import { http, HttpResponse } from "msw";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { server } from "../../../tests/mocks/server";

import { call } from "./call";
import {
  PING_PATH,
  checkConnection,
  isOnline,
  newTraceId,
  onBuildChange,
  onConnectionChange,
  onSessionExpired,
  request,
  resetClient,
  timing,
} from "./client";
import { boot } from "./session";
import { AppError, NetworkError } from "./types";

const envelope = (code: string, extra: object = {}) => ({
  error: { code, params: {}, message: "server text", fields: [], trace_id: "t-1", ...extra },
});

const delays = { ...timing };
beforeEach(() => {
  Object.assign(timing, { retries: [1, 1, 1], pingFirst: 5, pingMax: 20 });
});

afterEach(() => {
  Object.assign(timing, delays);
  resetClient();
  delete boot.build_id;
  delete boot.csrf_token;
});

describe("request (guide 104)", () => {
  it("sends the CSRF token and a trace id (SYS-LIFE-001)", async () => {
    boot.csrf_token = "csrf";
    let headers = new Headers();
    server.use(
      http.get("/api/method/x.y.api.read", ({ request: r }) => {
        headers = r.headers;
        return HttpResponse.json({ message: 1 });
      }),
    );
    await request("/api/method/x.y.api.read", { traceId: "trace-123" });
    expect(headers.get("X-Frappe-CSRF-Token")).toBe("csrf");
    expect(headers.get("X-Trace-Id")).toBe("trace-123");
  });

  it("parses the error envelope into an AppError (CT-ERR-001, FE-CLI-002)", async () => {
    const fields = [{ field: "name", code: "core.field.required", params: {} }];
    server.use(
      http.post("/api/method/x.y.api.write", () =>
        HttpResponse.json(envelope("core.validation_failed", { fields }), { status: 422 }),
      ),
    );
    const error = await request("/api/method/x.y.api.write", { method: "POST", data: {} }).catch(
      (e: unknown) => e,
    );
    expect(error).toBeInstanceOf(AppError);
    expect(error).toMatchObject({ code: "core.validation_failed", status: 422, traceId: "t-1" });
    expect((error as AppError).fields).toEqual(fields);
  });

  it("treats a response without an envelope as core.internal", async () => {
    server.use(http.get("/x", () => new HttpResponse("<html>bad gateway</html>", { status: 502 })));
    await expect(request("/x")).rejects.toMatchObject({ code: "core.internal", status: 502 });
  });

  it("reports a network failure as NetworkError with its trace id", async () => {
    server.use(http.get("/x", () => HttpResponse.error()));
    const error = await request("/x", { traceId: "trace-9" }).catch((e: unknown) => e);
    expect(error).toBeInstanceOf(NetworkError);
    expect((error as NetworkError).traceId).toBe("trace-9");
  });

  it("signals an ended session (guide 104)", async () => {
    const listener = vi.fn();
    const stop = onSessionExpired(listener);
    server.use(
      http.get("/x", () => HttpResponse.json(envelope("core.session_expired"), { status: 401 })),
    );
    await request("/x").catch(() => undefined);
    stop();
    expect(listener).toHaveBeenCalledOnce();
  });

  it("signals another build once (CT-BOOT-004)", async () => {
    boot.build_id = "1+a";
    const listener = vi.fn();
    const stop = onBuildChange(listener);
    server.use(http.get("/x", () => HttpResponse.json({}, { headers: { "X-Build-Id": "2+b" } })));
    await request("/x");
    await request("/x");
    stop();
    expect(listener).toHaveBeenCalledTimes(1);
    expect(listener).toHaveBeenCalledWith("2+b");
  });
});

describe("read retries (FE-CLI-005)", () => {
  it("retries a read three times on a network failure, with one trace id", async () => {
    const traces: (string | null)[] = [];
    server.use(
      http.get("/x", ({ request: r }) => {
        traces.push(r.headers.get("X-Trace-Id"));
        return HttpResponse.error();
      }),
    );
    await expect(request("/x")).rejects.toBeInstanceOf(NetworkError);
    expect(traces).toHaveLength(4);
    expect(new Set(traces).size).toBe(1);
  });

  it("resolves when a retry succeeds", async () => {
    let calls = 0;
    server.use(
      http.get("/x", () => (++calls < 3 ? HttpResponse.error() : HttpResponse.json({ ok: 1 }))),
    );
    await expect(request("/x")).resolves.toEqual({ ok: 1 });
    expect(calls).toBe(3);
  });

  it("never retries a write", async () => {
    let calls = 0;
    server.use(
      http.post("/x", () => {
        calls++;
        return HttpResponse.error();
      }),
    );
    await expect(request("/x", { method: "POST", data: {} })).rejects.toBeInstanceOf(NetworkError);
    expect(calls).toBe(1);
  });

  it("can be turned off for a read", async () => {
    let calls = 0;
    server.use(
      http.get("/x", () => {
        calls++;
        return HttpResponse.error();
      }),
    );
    await expect(request("/x", { retry: false })).rejects.toBeInstanceOf(NetworkError);
    expect(calls).toBe(1);
  });

  it("waits retry_after on core.rate_limited, and gives up when it is long", async () => {
    let calls = 0;
    const limited = (after: number) =>
      HttpResponse.json(envelope("core.rate_limited", { params: { retry_after: after } }), {
        status: 429,
      });
    server.use(http.get("/x", () => (++calls === 1 ? limited(0) : HttpResponse.json({}))));
    await expect(request("/x")).resolves.toEqual({});
    expect(calls).toBe(2);
    calls = 0;
    server.use(http.get("/x", () => (++calls, limited(60))));
    await expect(request("/x")).rejects.toMatchObject({ code: "core.rate_limited" });
    expect(calls).toBe(1);
  });

  it("does not retry other errors", async () => {
    let calls = 0;
    server.use(
      http.get(
        "/x",
        () => (++calls, HttpResponse.json(envelope("core.not_found"), { status: 404 })),
      ),
    );
    await expect(request("/x")).rejects.toMatchObject({ code: "core.not_found" });
    expect(calls).toBe(1);
  });
});

describe("connection state (FE-CACHE-005)", () => {
  it("is lost on a network failure and back when the ping answers", async () => {
    const changes: boolean[] = [];
    const stop = onConnectionChange((online) => changes.push(online));
    let down = true;
    server.use(
      http.get("/x", () => HttpResponse.error()),
      http.get(PING_PATH, () =>
        down ? HttpResponse.error() : HttpResponse.json({ message: "pong" }),
      ),
    );
    await request("/x", { retry: false }).catch(() => undefined);
    expect(isOnline()).toBe(false);
    down = false;
    await vi.waitFor(() => expect(isOnline()).toBe(true));
    stop();
    expect(changes).toEqual([false, true]);
  });

  it("checks at once on Try now", async () => {
    timing.pingFirst = 60_000;
    server.use(
      http.get("/x", () => HttpResponse.error()),
      http.get(PING_PATH, () => HttpResponse.json({ message: "pong" })),
    );
    await request("/x", { retry: false }).catch(() => undefined);
    expect(isOnline()).toBe(false);
    await expect(checkConnection()).resolves.toBe(true);
  });

  it("is back as soon as any request gets a response, an error included", async () => {
    timing.pingFirst = 60_000;
    server.use(http.get("/x", () => HttpResponse.error()));
    await request("/x", { retry: false }).catch(() => undefined);
    server.use(
      http.get("/x", () => HttpResponse.json(envelope("core.not_found"), { status: 404 })),
    );
    await request("/x").catch(() => undefined);
    expect(isOnline()).toBe(true);
  });
});

describe("call (guide 104)", () => {
  it("reads with GET and returns the message", async () => {
    server.use(
      http.get("/api/method/x.y.api.read", ({ request: r }) =>
        HttpResponse.json({ message: new URL(r.url).searchParams.get("name") }),
      ),
    );
    await expect(call("x.y.api.read", { name: "a" })).resolves.toBe("a");
  });

  it("writes with POST and a JSON body", async () => {
    server.use(
      http.post("/api/method/x.y.api.write", async ({ request: r }) =>
        HttpResponse.json({ message: await r.json() }),
      ),
    );
    await expect(call("x.y.api.write", { n: 1 }, { write: true })).resolves.toEqual({ n: 1 });
  });
});

describe("newTraceId", () => {
  it("is a UUID v4, also outside a secure context (no randomUUID)", () => {
    const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;
    expect(newTraceId()).toMatch(uuid);
    const original = crypto.randomUUID;
    Object.defineProperty(crypto, "randomUUID", { value: undefined, configurable: true });
    try {
      expect(newTraceId()).toMatch(uuid);
    } finally {
      Object.defineProperty(crypto, "randomUUID", { value: original, configurable: true });
    }
  });
});
