# 102 · Shell, routing and layouts

## Purpose

The application shell in `src/app/` and core's own features in `src/platform/`.

## Shell (`src/app/`): wiring only, no business logic

- `App.vue` / `App.scss`: root component; renders the layout chosen by the route; hosts global
  overlays (toasts, update prompt).
- `main.ts`: creates the app, installs providers in order, loads the initial session, mounts.
- `router/index.ts`: router with the portal base path, guards, dynamic app routes.
- `router/guards.ts` (+ test): login wall and role/party-type checks (UX only).
- `router/routes.ts`: assembles core routes (public auth routes, protected launcher, catch-all).
- `router/register-apps.ts` (+ test): builds each app's route subtree from the registry with lazy
  views, the app shell layout and declared role metadata.
- `providers/`: `pinia.ts`, `i18n.ts`, `error-handler.ts`, `app-registry.ts`, `index.ts`.
- `layouts/`: `AuthLayout` (public), `LauncherLayout`, `AppShellLayout` (navbar and sidebar from
  the active app's navigation). Layouts fetch no data.

## Platform features (`src/platform/`)

- `auth/`: login, logout, password reset request, setting a new password with a reset key,
  current session. Its routes are public.
- `launcher/`: lists the apps the user may open ([03-contracts/33-registry-manifests](../03-contracts/33-registry-manifests.md)).

## Rules

- `FE-SHELL-001` Every route MUST be protected unless explicitly marked public; only auth routes
  carry the public mark.
- `FE-SHELL-002` Guards MUST redirect guests to login remembering the destination, redirect
  logged-in users away from auth pages, and block app routes when roles or party types are missing.
  Guards are UX, not security.
- `FE-SHELL-003` The remembered destination MUST be validated as an internal portal path.
- `FE-SHELL-004` The error handler MUST report errors with `trace_id`, show a user-facing fallback,
  and reload the page **once** on a failed lazy chunk load.
- `FE-SHELL-005` Unknown routes: guests → login; logged-in users → 404 view.
- `FE-SHELL-006` An app route blocked by the guards (FE-SHELL-002) SHOULD show the 404 view at
  the requested address, as an unknown route does, so the portal never confirms that an app the
  user may not open exists.
- `FE-SHELL-007` The browser's back action (button or gesture) SHOULD
  close the topmost open overlay before it leaves the page.
- `FE-SHELL-008` The shell's regions (top bar, side bar, content) SHOULD be reachable with F6 and
  Shift+F6.
- `FE-SHELL-009` The page-wide context menu (right click anywhere) MUST be off unless an app turns
  it on for its own routes; item menus on single elements are always available.
- `FE-SHELL-010` Password-reset emails SHOULD lead to the portal's set-password page, which sets
  the password through core's auth endpoint (BE-API-022) and shows the password policy's feedback
  in the portal language. Frappe's own `/update-password` page stays for Desk-only flows. An
  invalid or expired key shows one message for both cases and a way to ask for a new email.
- `FE-SHELL-011` **Password managers.** Every page that signs in or sets a password MUST work
  with the browser's password manager: a real `<form>` submitted by its button, the account as
  an `autocomplete="username"` field (hidden when it is not typed, as on the set-password page),
  `current-password` or `new-password` on the password fields, and a full page load after
  success, so browsers offer to fill and to save the credentials.
