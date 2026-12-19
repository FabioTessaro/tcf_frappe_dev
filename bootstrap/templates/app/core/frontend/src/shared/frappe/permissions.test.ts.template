import { describe, expect, it } from "vitest";

import { can, canAny } from "./permissions";

describe("document permissions (guide 104, UX only)", () => {
  it("allows only what the server said", () => {
    const permissions = { read: true, write: false };
    expect(can(permissions, "read")).toBe(true);
    expect(can(permissions, "write")).toBe(false);
    expect(can(permissions, "delete")).toBe(false);
    expect(can(undefined, "read")).toBe(false);
  });

  it("answers for a group of actions", () => {
    expect(canAny({ delete: true }, ["write", "delete"])).toBe(true);
    expect(canAny({ read: true }, ["write", "delete"])).toBe(false);
  });
});
