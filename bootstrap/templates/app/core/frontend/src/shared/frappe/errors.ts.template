// Error codes to messages (guide 104, CT-ERR-006, FE-I18N-006): the portal shows
// its own translation of a code, from the generated `errors.*` messages, never
// the server's text. A code this build does not know falls back to its
// namespace's generic message, then to `core.internal`; raw codes are never shown.

/** The translation key for CODE: its own, a parent namespace's generic, or core.internal. */
export function errorKey(code: string, exists: (key: string) => boolean): string {
  const own = `errors.${code}`;
  if (exists(own)) return own;
  const parts = code.split(".");
  for (let n = parts.length - 1; n > 0; n -= 1) {
    const generic = `errors.${parts.slice(0, n).join(".")}._generic`;
    if (exists(generic)) return generic;
  }
  return "errors.core.internal";
}
