# 0009 · Core's auth endpoints are guest-reachable

- Status: accepted
- Date: 2026-12-14
- Deciders: repository owner
- Guide version: 1.9.0
- Rules concerned: BE-API-020, BE-API-021, BE-API-022 (new), BE-STR-006, BE-LAY-001,
  SEC-MOD-020, SEC-RATE-004, SEC-AUD-001, CT-ERR-001

## Context

Guide 1.8.0 placed every guest-reachable method in `<site-app>/api/public.py` (BE-API-020), and
in the same guide gave core the portal's login and password-reset request (102 `platform/auth`),
let "auth endpoints" through the request guard (SEC-MOD-020) and gave "the forgot-password
endpoint" the `guest` rate tier (SEC-RATE-004). Core cannot depend on a site app, and a platform
may have none, so the portal's own login had nowhere to live.

Calling Frappe's `/api/method/login` and `reset_password` directly does not satisfy the rest of
the guide: their errors are English messages, not envelope codes (CT-ERR-001, FE-CLI-002), so the
portal cannot tell a wrong password from a locked account; the reset request keeps Frappe's own
limit instead of the `guest` tier (SEC-RATE-004); and the request cannot be audited (SEC-AUD-001).

## Decision

New rule BE-API-022: login and the password-reset request MAY be guest-reachable in
`<core-app>/auth/api.py`, and nowhere else outside the site app. They use `guest_api` with the
`guest` tier and stay thin: Frappe still checks credentials, applies lockout, creates the session
and issues the reset token. The reset request answers the same way whether or not the account
exists. Both are audited as security events and reviewed as security changes (BE-API-021).
Logout needs a session and is an ordinary portal API method.

Rejected: Frappe's endpoints called directly (above); a site app required by core (inverts the
dependency direction of guide 11).

## Consequences

- BE-API-020, BE-STR-006, BE-LAY-001, the access model, the overview, the glossary, the
  `whitelist` contract test (403) and the `guest` tier (307) name the exception.
- Minor version: the change only widens where guest methods may live, so no conforming code
  becomes non-conforming. Apps targeting 1.8.0 move to 1.9.0 when they next touch conformance.

## Review

When SSO or MFA is decided (open decision 4): either may change what the auth endpoints do.
