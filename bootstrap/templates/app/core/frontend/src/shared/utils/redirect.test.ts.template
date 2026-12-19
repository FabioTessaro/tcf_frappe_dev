import { describe, expect, it } from "vitest";

import { internalRedirect } from "./redirect";

describe("internalRedirect (FE-SHELL-003, SYS-ACC-003)", () => {
  it("keeps internal portal paths", () => {
    expect(internalRedirect("/hr/leave?tab=1#top")).toBe("/hr/leave?tab=1#top");
    expect(internalRedirect("/")).toBe("/");
  });
  it.each([
    ["https://evil.example/x"],
    ["//evil.example/x"],
    ["/\\evil.example/x"],
    ["javascript:alert(1)"],
    ["hr/leave"],
    ["/a\nb"],
    [undefined],
    [["/hr"]],
  ])("refuses %s", (value) => {
    expect(internalRedirect(value)).toBeNull();
  });
});
