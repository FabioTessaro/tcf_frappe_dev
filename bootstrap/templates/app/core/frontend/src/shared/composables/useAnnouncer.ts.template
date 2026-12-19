// Announcements for screen readers (03.03, 03.04, 03.12, 03.16): one polite
// and one assertive live region for the whole page, created on first use.
// A message is announced by changing the region's text; KEY and INTERVAL
// keep a source from speaking more often than once per interval (a badge
// count: at most once a minute), keeping only its latest message.

export type Politeness = "polite" | "assertive";

export interface AnnounceOptions {
  politeness?: Politeness;
  /** Messages with the same key are throttled together. */
  key?: string;
  /** Minimum time between two messages of the same key, in ms. */
  interval?: number;
}

const regions = new Map<Politeness, HTMLElement>();
const throttled = new Map<string, { last: number; timer?: ReturnType<typeof setTimeout> }>();

function region(politeness: Politeness): HTMLElement {
  const existing = regions.get(politeness);
  if (existing?.isConnected) return existing;
  const element = document.createElement("div");
  element.dataset.announcer = politeness;
  element.setAttribute("aria-live", politeness);
  element.setAttribute("aria-atomic", "true");
  element.setAttribute("role", politeness === "assertive" ? "alert" : "status");
  // Visually hidden (abstracts/_mixins.scss visually-hidden), inline: no
  // stylesheet may be loaded yet.
  Object.assign(element.style, {
    position: "absolute",
    width: "1px",
    height: "1px",
    margin: "-1px",
    padding: "0",
    overflow: "hidden",
    clipPath: "inset(50%)",
    whiteSpace: "nowrap",
    border: "0",
  });
  document.body.append(element);
  regions.set(politeness, element);
  return element;
}

function speak(message: string, politeness: Politeness): void {
  const element = region(politeness);
  // Clear first, so the same message twice is announced twice.
  element.textContent = "";
  requestAnimationFrame(() => (element.textContent = message));
}

/** Announce MESSAGE to screen readers. */
export function announce(message: string, options: AnnounceOptions = {}): void {
  const { politeness = "polite", key, interval = 0 } = options;
  if (!message) return;
  if (!key || interval <= 0) return speak(message, politeness);
  const entry = throttled.get(key) ?? { last: -Infinity };
  throttled.set(key, entry);
  clearTimeout(entry.timer);
  const wait = entry.last + interval - Date.now();
  if (wait <= 0) {
    entry.last = Date.now();
    speak(message, politeness);
  } else {
    entry.timer = setTimeout(() => {
      entry.last = Date.now();
      speak(message, politeness);
    }, wait);
  }
}

export function useAnnouncer(): { announce: typeof announce } {
  return { announce };
}

/** Remove the regions and pending messages (tests). */
export function resetAnnouncer(): void {
  for (const element of regions.values()) element.remove();
  regions.clear();
  for (const entry of throttled.values()) clearTimeout(entry.timer);
  throttled.clear();
}
