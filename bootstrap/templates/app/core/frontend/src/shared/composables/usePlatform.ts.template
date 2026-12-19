// The user's platform, for what differs between them: modifier keys (03.10)
// and whether a hardware keyboard is likely. Read once; it does not change
// while the page is open.

export type Platform = "mac" | "other";

interface NavigatorWithUAData extends Navigator {
  userAgentData?: { platform?: string };
}

/** "mac" on macOS and iOS (⌘ ⌥ ⇧), "other" elsewhere (Ctrl Alt Shift). */
export function detectPlatform(nav: Navigator | undefined = globalThis.navigator): Platform {
  if (!nav) return "other";
  const name = (nav as NavigatorWithUAData).userAgentData?.platform ?? nav.platform ?? "";
  return /mac|iphone|ipad|ipod/i.test(name) ? "mac" : "other";
}

export function usePlatform(): { platform: Platform; isMac: boolean } {
  const platform = detectPlatform();
  return { platform, isMac: platform === "mac" };
}
