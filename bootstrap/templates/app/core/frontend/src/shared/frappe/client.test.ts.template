import { http, HttpResponse } from "msw";
import { afterEach, describe, expect, it, vi } from "vitest";

import { server } from "../../../tests/mocks/server";

import { call } from "./call";
import { newTraceId, onBuildChange, onSessionExpired, request, resetClient } from "./client";
import { boot } from "./session";
import { AppError, NetworkError } from "./types";

const envelope = (code: string, extra: object = {}) => ({
  error: { code, params: {}, message: "server text", fields: [], trace_id: "t-1", ...extra },
});

afterEach(() => {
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
