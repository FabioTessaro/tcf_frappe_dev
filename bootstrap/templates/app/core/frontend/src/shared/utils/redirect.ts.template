// Where to go after signing in (FE-SHELL-003, SYS-ACC-003).

/**
 * The remembered destination (`?redirect=`) if it is an internal portal path,
 * else null (FE-SHELL-003, SYS-ACC-003). Values are router paths, as the guard
 * and the portal page controller write them: "/hr/leave?tab=1". Anything that
 * could leave the portal (another origin, "//host", "/\\host", a scheme) is refused.
 */
export function internalRedirect(value: unknown): string | null {
  if (typeof value !== "string" || !value.startsWith("/") || /^\/[/\\]/.test(value)) return null;
  if ([...value].some((c) => c.charCodeAt(0) < 32)) return null;
  const base = "https://portal.invalid";
  let url: URL;
  try {
    url = new URL(value, base);
  } catch {
    return null;
  }
  if (url.origin !== base) return null;
  return `${url.pathname}${url.search}${url.hash}`;
}
