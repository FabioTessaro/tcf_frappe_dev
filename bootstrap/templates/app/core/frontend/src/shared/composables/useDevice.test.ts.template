import { afterEach, describe, expect, it, vi } from "vitest";
import { effectScope } from "vue";

import { fakeMatchMedia } from "@tests/utils/render";

import { useHoverPointer, usePhone } from "./useDevice";

afterEach(() => vi.unstubAllGlobals());

describe("useDevice (01.04)", () => {
  it("knows phones and hovering pointers", () => {
    const media = fakeMatchMedia(["(width < 40.0625em)"]);
    vi.stubGlobal("matchMedia", media.matchMedia);
    const scope = effectScope();
    const [phone, hover] = scope.run(() => [usePhone(), useHoverPointer()]) ?? [];
    expect(phone?.value).toBe(true);
    expect(hover?.value).toBe(false);
    media.set("(hover: hover) and (pointer: fine)", true);
    expect(hover?.value).toBe(true);
    scope.stop();
  });
});
