// Client-side document permission checks (guide 104): convenience for showing
// or hiding actions, never security; the server checks every request
// (SEC-MOD-005). The permissions come with the document, from the backend
// sdk's `permissions_of(doc)`.
import type { DocPermission, DocPermissions } from "./types";

/** Whether PERMISSIONS allow PERMISSION; unknown or missing means no. */
export function can(permissions: DocPermissions | undefined, permission: DocPermission): boolean {
  return Object.entries(permissions ?? {}).some(([key, value]) => key === permission && value);
}

/** Whether PERMISSIONS allow any of PERMISSIONS_WANTED (e.g. a menu with edit and delete). */
export function canAny(
  permissions: DocPermissions | undefined,
  wanted: readonly DocPermission[],
): boolean {
  return wanted.some((permission) => can(permissions, permission));
}
