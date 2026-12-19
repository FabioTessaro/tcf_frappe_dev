# 0010 · Logging levels and format, the development reset-link log, and the last guide candidates

- Status: accepted
- Date: 2026-12-19
- Deciders: repository owner
- Guide version: 2.1.0, 2.2.0
- Rules concerned: SEC-OBS-002, SEC-OBS-004, SEC-OBS-005, SEC-OBS-012 (new), TST-BE-004 (new),
  FE-SHELL-010, FE-SHELL-011 (new), BE-API-036 (new), FE-STR-009, FE-STR-010 (new)

## Context

Core's set-password page needed a way for developers to read reset links before a mail server
exists. The owner chose the logs. But SEC-OBS-005 forbids secrets in logs, and a reset link
works like a password.

Testing that the link was really written showed that Frappe's loggers drop INFO lines everywhere.
They keep WARNING and above only under `bench start`, and only ERROR and above in production,
plain `bench serve` and tests. So the platform's warnings would also vanish in production. Core's
logger wrote plain text instead of the JSON of SEC-OBS-002. It stayed tied to the first site it
served. Its tests mocked the logger, which is how the dropped lines went unnoticed.

Core's ADRs 0003 to 0006 also listed guide candidates. Most became rules in 1.11.0 and 2.0.0;
the rest are settled here.

## Decision

- **2.1.0:** SEC-OBS-005 allows one exception. On a site in developer mode with no outgoing
  email account, core may write reset links to `logs/<core-app>.auth.dev_links.log`. That file
  is never shipped or copied out of the development environment.
- **2.2.0, logging:**
  - A log line is an event name with fields, written to the files of the site serving it
    (SEC-OBS-002).
  - Unexpected errors are also logged as `unexpected_error` lines (SEC-OBS-004).
  - The platform's loggers keep INFO and above everywhere, and `platform_log_level` changes the
    level (SEC-OBS-012). The key name is neutral, because the guide names no platform.
  - Log lines are tested on the real logger with `sdk.testing.captured_log` (TST-BE-004).
  - A plain-language appendix, `90-appendices/logging-explained.md`, explains it all.
- **2.2.0, candidates enacted:**
  - Pages that sign in or set a password work with password managers (FE-SHELL-011).
  - Secrets travel in POST bodies (BE-API-036).
  - Server-paged lists use the shared tables and views in lazy mode (FE-STR-009).
  - Shared components emit changes instead of changing their data (FE-STR-010).
- **Candidates not taken into the guide:** a data table chooses on its own between table and
  grid roles, and turns rows into cards on phones. These are accessibility details of one shared
  component, and its specification and tests already cover them. The guide sets the target
  (WCAG 2.1 AA, axe in tests), not how each component meets it.

## Consequences

- New MUST rules: TST-BE-004, FE-SHELL-011, BE-API-036, FE-STR-010. Core, the only app, already
  meets them, so no conforming code becomes non-conforming and the version is minor (FND-GOV-002).
  New apps meet them from the start.
- Frappe's own loggers stay at Frappe's defaults. Their files are plain text and fall outside
  SEC-OBS-002. Whether they are shipped to the central store is decided with the first
  deployment.
