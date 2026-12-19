import { describe, expect, it } from "vitest";

import { hasAnyRole, hasPartyType } from "./permissions";

describe("hasAnyRole", () => {
  it("allows when nothing is required", () => {
    expect(hasAnyRole([], undefined)).toBe(true);
    expect(hasAnyRole([], [])).toBe(true);
  });
  it("needs one of the required roles", () => {
    expect(hasAnyRole(["Employee"], ["HR Manager", "Employee"])).toBe(true);
    expect(hasAnyRole(["Employee"], ["HR Manager"])).toBe(false);
  });
});

describe("hasPartyType (CT-REG-002)", () => {
  it("does not limit internal users", () => {
    expect(hasPartyType(undefined, ["supplier"])).toBe(true);
  });
  it("needs one of the required types for an external user", () => {
    expect(hasPartyType(["customer", "supplier"], ["supplier"])).toBe(true);
    expect(hasPartyType(["customer"], ["supplier"])).toBe(false);
    expect(hasPartyType([], undefined)).toBe(true);
  });
});
