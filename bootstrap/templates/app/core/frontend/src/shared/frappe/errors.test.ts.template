import { describe, expect, it } from "vitest";

import { errorKey } from "./errors";
import { errorMessages } from "./generated/error-messages";

const known = new Set([
  "errors.core.not_found",
  "errors.core._generic",
  "errors.core.field._generic",
  "errors.hr._generic",
  "errors.core.internal",
]);
const exists = (key: string) => known.has(key);

describe("errorKey (CT-ERR-006)", () => {
  it("uses the code's own message", () => {
    expect(errorKey("core.not_found", exists)).toBe("errors.core.not_found");
  });
  it("falls back to the nearest namespace's generic message", () => {
    expect(errorKey("core.field.new_kind", exists)).toBe("errors.core.field._generic");
    expect(errorKey("hr.leave_requests.new_code", exists)).toBe("errors.hr._generic");
  });
  it("ends at core.internal, never a raw code", () => {
    expect(errorKey("unknown.app.code", exists)).toBe("errors.core.internal");
  });
});

describe("generated error messages (FE-I18N-006, CT-ERR-008)", () => {
  it("cover the core codes in the default language", () => {
    const core = (errorMessages.en?.errors as Record<string, Record<string, unknown>>).core;
    expect(core).toMatchObject({ not_found: expect.any(String), internal: expect.any(String) });
    expect(core?.rate_limited).toContain("{retry_after}");
  });
});
