import { describe, expect, it } from "vitest";

import { detectPlatform } from "./usePlatform";

const nav = (platform: string, uaData?: string) =>
  ({ platform, userAgentData: uaData ? { platform: uaData } : undefined }) as unknown as Navigator;

describe("usePlatform (03.10)", () => {
  it("is mac on macOS and iOS", () => {
    expect(detectPlatform(nav("MacIntel"))).toBe("mac");
    expect(detectPlatform(nav("iPhone"))).toBe("mac");
    expect(detectPlatform(nav("", "macOS"))).toBe("mac");
  });

  it("is other on Windows, Linux and unknown", () => {
    expect(detectPlatform(nav("Win32"))).toBe("other");
    expect(detectPlatform(nav("Linux x86_64", "Linux"))).toBe("other");
    expect(detectPlatform(nav(""))).toBe("other");
  });
});
