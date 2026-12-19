import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { announce, resetAnnouncer } from "./useAnnouncer";

const region = (politeness: string) =>
  document.querySelector<HTMLElement>(`[data-announcer="${politeness}"]`);

beforeEach(() => {
  vi.useFakeTimers();
  vi.stubGlobal("requestAnimationFrame", (fn: FrameRequestCallback) => setTimeout(fn, 0));
});
afterEach(() => {
  resetAnnouncer();
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

describe("useAnnouncer", () => {
  it("speaks through one polite live region", () => {
    announce("Saved");
    vi.runAllTimers();
    const polite = region("polite");
    expect(polite?.getAttribute("aria-live")).toBe("polite");
    expect(polite?.textContent).toBe("Saved");
    announce("Saved again");
    vi.runAllTimers();
    expect(document.querySelectorAll('[data-announcer="polite"]')).toHaveLength(1);
  });

  it("speaks assertively on request", () => {
    announce("Connection lost", { politeness: "assertive" });
    vi.runAllTimers();
    expect(region("assertive")?.getAttribute("role")).toBe("alert");
    expect(region("assertive")?.textContent).toBe("Connection lost");
  });

  it("throttles a key to one message per interval, keeping the latest", () => {
    announce("Notifications, 1 new", { key: "n", interval: 60_000 });
    vi.advanceTimersByTime(1);
    expect(region("polite")?.textContent).toBe("Notifications, 1 new");
    announce("Notifications, 2 new", { key: "n", interval: 60_000 });
    announce("Notifications, 3 new", { key: "n", interval: 60_000 });
    vi.advanceTimersByTime(30_000);
    expect(region("polite")?.textContent).toBe("Notifications, 1 new");
    vi.advanceTimersByTime(30_001);
    expect(region("polite")?.textContent).toBe("Notifications, 3 new");
  });

  it("ignores empty messages", () => {
    announce("");
    expect(region("polite")).toBeNull();
  });
});
