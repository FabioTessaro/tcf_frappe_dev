/**
 * Role helpers for showing or hiding UI. Convenience only: the server checks
 * every request (CT-REG-004, FE-SHELL-002).
 */
export function hasAnyRole(
  userRoles: readonly string[],
  required: readonly string[] | undefined,
): boolean {
  return !required?.length || required.some((role) => userRoles.includes(role));
}

/**
 * Whether an external user's parties have one of the REQUIRED Party Type
 * codes (CT-REG-002). USER_TYPES is undefined for an internal user, whom
 * party types don't limit.
 */
export function hasPartyType(
  userTypes: readonly string[] | undefined,
  required: readonly string[] | undefined,
): boolean {
  return userTypes === undefined || hasAnyRole(userTypes, required);
}
