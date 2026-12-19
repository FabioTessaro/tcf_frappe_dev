import { describe, expect, it, vi } from "vitest";

import { useToasts } from "@shared/composables";
import { AppError, NetworkError } from "@shared/frappe";

import { handleError, isChunkLoadError, reloadOnce, traceOf, userMessage } from "./error-handler";

const i18n = {
  t: (key: string, params?: Record<string, unknown>) =>
    params ? `${key} ${JSON.stringify(params)}` : key,
  te: (key: string) => key === "errors.core.rate_limited",
};
const appError = (code: string, params = {}) =>
  new AppError({ code, params, message: "server text", fields: [], trace_id: "t-7" }, 400);

describe("isChunkLoadError (FE-SHELL-004)", () => {
  it("recognises failed lazy chunk loads", () => {
    expect(
      isChunkLoadError(new TypeError("Failed to fetch dynamically imported module: /x.js")),
    ).toBe(true);
    expect(isChunkLoadError(new Error("other"))).toBe(false);
    expect(isChunkLoadError("text")).toBe(false);
  });
});

describe("reloadOnce (FE-CACHE-003, FE-SHELL-004)", () => {
  it("reloads only the first time", () => {
    const reload = vi.fn();
    sessionStorage.clear();
    expect(reloadOnce(sessionStorage, reload)).toBe(true);
    expect(reloadOnce(sessionStorage, reload)).toBe(false);
    expect(reload).toHaveBeenCalledTimes(1);
  });
});

describe("userMessage (FE-SHELL-004, FE-CLI-002)", () => {
  it("translates by code, with params, never the server's text", () => {
    expect(userMessage(appError("core.rate_limited", { retry_after: 5 }), i18n)).toBe(
      'errors.core.rate_limited {"retry_after":5}',
    );
    expect(userMessage(appError("x.unknown"), i18n)).toBe("errors.core.internal {}");
  });
  it("has its own messages for network failures and other errors", () => {
    expect(userMessage(new NetworkError("t"), i18n)).toBe("common.shell.network");
    expect(userMessage(new Error("boom"), i18n)).toBe("errors.core.internal");
  });
});

describe("handleError (FE-SHELL-004)", () => {
  it("reports with the trace id and shows a fallback", () => {
    const log = vi.spyOn(console, "error").mockImplementation(() => undefined);
    handleError(appError("core.forbidden"), i18n);
    expect(log).toHaveBeenCalledWith("trace_id=t-7", expect.any(AppError));
    expect(useToasts()[0]?.severity).toBe("danger");
    expect(traceOf(new Error("x"))).toBeUndefined();
    log.mockRestore();
  });
});
