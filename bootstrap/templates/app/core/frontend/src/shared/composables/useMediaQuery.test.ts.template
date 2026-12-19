import { afterEach, describe, expect, it, vi } from "vitest";
import { effectScope } from "vue";

import { fakeMatchMedia } from "@tests/utils/render";

import { useMediaQuery } from "./useMediaQuery";
import { useReducedMotion } from "./useReducedMotion";

afterEach(() => vi.unstubAllGlobals());

describe("useMediaQuery", () => {
  it("follows the query while the scope lives, and stops listening after", () => {
    const media = fakeMatchMedia();
    vi.stubGlobal("matchMedia", media.matchMedia);
    const scope = effectScope();
    const matches = scope.run(() => useMediaQuery("(hover: hover)"));
    expect(matches?.value).toBe(false);
    media.set("(hover: hover)", true);
    expect(matches?.value).toBe(true);
    scope.stop();
    expect(media.listeners("(hover: hover)")).toBe(0);
  });

  it("is false where matchMedia does not exist", () => {
    vi.stubGlobal("matchMedia", undefined);
    expect(useMediaQuery("(hover: hover)").value).toBe(false);
  });
});

describe("useReducedMotion", () => {
  it("reads prefers-reduced-motion", () => {
    vi.stubGlobal("matchMedia", fakeMatchMedia(["(prefers-reduced-motion: reduce)"]).matchMedia);
    expect(useReducedMotion().value).toBe(true);
  });
});
