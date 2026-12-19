# 204 · API surfaces and versioning

## Purpose

The three API surfaces, their authentication and their stability promises.

| Surface | Code | Auth | Consumers | Stability |
|---|---|---|---|---|
| **Portal API** | `<feature>/api.py` | Session cookie + CSRF | The portal | Additive by default; breaking change ⇒ `<fn>_v2` with deprecation |
| **Integration API** | `<feature>/integration/v<N>.py`, served at `/api/ext/v<N>/<app>/<resource>` | Per-party service accounts (API key + secret) | Supplier/customer systems | Strict: major version in URL, months-long deprecation |
| **Guest API** | `<site-app>/api/public.py`; core's auth endpoints in `<core-app>/auth/api.py` | None | Public website; the portal's login pages | Public-safe fields only |

## Portal API rules

- `BE-API-001` Portal API functions MUST use `portal_api` and MUST NOT allow guests.
- `BE-API-002` Additive changes (new optional parameter, new response field, new error code) are
  free. A breaking change MUST be introduced as a new function (`<name>_v2`); the old one is marked
  `deprecated_since="<platform version>"`, logs a warning when called, and is removed after one
  platform release.
- `BE-API-003` Method paths (`<app>.<feature>.api.<function>`) are a public contract; moving or
  renaming them is a breaking change.

## Integration API rules

- `BE-API-010` Integration endpoints MUST use `integration_api(version=, scope=)`; core's router
  maps stable public URLs to registered endpoints so Python modules can move.
- `BE-API-011` Authentication: one **service account** (Website User) per integration client,
  member of exactly one Party, with API key and secret. OAuth2 MAY be added later (pending).
- `BE-API-012` Every endpoint declares a **scope** (`<resource>:read|write`); clients are granted
  scopes explicitly.
- `BE-API-013` Writes MUST accept an `Idempotency-Key` header; repeated keys within 24 h return
  the original result.
- `BE-API-014` OpenAPI MUST be generated from schemas and served per version, filtered by the
  caller's scopes.
- `BE-API-015` A breaking change MUST create a new major version (`v<N+1>`); the previous version
  stays available for at least **12 months** after the new one is released and is announced to
  clients.
- `BE-API-016` Outbound **webhooks** MUST be signed (HMAC-SHA256 over body and timestamp), retried
  with backoff, and logged; clients can replay from the delivery log.
- `BE-API-017` Integration endpoints reuse `service.py` and `queries.py`; they MUST NOT duplicate
  business logic.
- `BE-API-018` A sandbox (the staging environment with synthetic data) SHOULD be offered to
  integration clients.

## Guest API rules

- `BE-API-020` Guest-reachable methods MUST exist only in `<site-app>/api/public.py` (the one
  exception is core's auth endpoints, BE-API-022), use
  `guest_api`, return only public-safe fields of published records, be rate limited per IP and
  cache read-heavy results.
- `BE-API-021` Every change to the guest module or to core's auth endpoints MUST be reviewed as a
  security change.
- `BE-API-022` **Auth endpoints.** Login, the password-reset request and setting a new password
  with a reset key MAY be guest-reachable in `<core-app>/auth/api.py`, and nowhere else outside
  the site app. They MUST use `guest_api` with
  the `guest` tier ([SEC-RATE-004](../30-security-and-compliance/307-rate-limiting.md)), MUST
  leave credential checks, lockout, session creation, reset keys, their expiry and the password
  policy to Frappe, MUST answer a
  password-reset request the same way whether or not the account exists, and MUST be audited as
  security events ([SEC-AUD-001](../30-security-and-compliance/302-audit.md)). The request guard
  allows them as auth endpoints ([SEC-MOD-020](../30-security-and-compliance/300-security-model.md)).

## All surfaces

- `BE-API-030` Errors use the envelope ([03-contracts/30-error-catalog](../03-contracts/30-error-catalog.md)).
- `BE-API-031` Lists use the sdk list envelope.
- `BE-API-032` CI compares generated schemas and the error catalog against the last release:
  unflagged breaking portal changes and any breaking integration change fail CI.
- `BE-API-033` External (Website) users MUST NOT reach Frappe's generic `/api/resource` or
  `/api/method` outside allowlisted namespaces ([SEC-MOD-020](../30-security-and-compliance/300-security-model.md)).
- `BE-API-036` Passwords, reset keys, tokens and other secrets MUST travel in the body of a
  POST request, never in the query string of an API call, which servers and proxies log. A
  link in an email may carry a single-use key; the page it opens sends that key by POST.
- `BE-API-034` **List query.** An endpoint that returns a list a person pages, sorts or filters
  MUST accept the sdk list query (below) and parse it with `sdk.pagination.ListQuery`; it MUST
  NOT invent its own paging, sort or filter parameters. The same shape is what the portal's lazy
  tables and views send, so a list endpoint plugs into them unchanged.
- `BE-API-035` A list endpoint MUST declare which keys may be sorted and filtered and map each to
  a field itself; a key it does not declare is refused with a validation error, never passed to a
  query. Filters narrow the permission-aware read (`queries.py`); they never widen it.

### The sdk list query

| Parameter | Type | Meaning |
|---|---|---|
| `page` | integer ≥ 1 | The page asked for (default 1) |
| `rows` | integer 1–`max_rows` | Rows per page (default 20; the endpoint sets `max_rows`, at most 500) |
| `sort` | list of `{field, order}` | In priority order; `order` is `asc` or `desc`. Empty: the endpoint's default order, which MUST be stable (ends with a unique key) |
| `filters` | object: key → `{values?, conditions?, join?}` | `values`: the row's value is one of them. `conditions`: `{operator, value?, to?}`, joined by `join` (`and`, the default, or `or`). A key with both passes rows that satisfy both |

Operators: `contains`, `notContains`, `startsWith`, `endsWith`, `equals`, `notEquals`, `lt`,
`gt`, `between` (`value` to `to`, inclusive), `before`, `after`, `lastDays` (`value` days up to
today, in the site's time zone), `empty`, `notEmpty`. Text comparisons ignore case. An endpoint
MAY support a subset per key and refuses the rest with a validation error. The answer is the list
envelope (`items`, `total`); "load more" on phones asks for the next page and appends it on the
client, so the server needs no extra mode. Cursors (`cursor` instead of `page`) are only for
feeds without a stable total, and MUST be declared as such by the endpoint.
