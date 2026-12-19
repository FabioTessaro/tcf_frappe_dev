# Logging explained (non-normative)

A plain-language guide to the platform's logs: what they are, who writes them, where they live,
who reads them, and how production differs from development. The rules are in
[306-observability](../30-security-and-compliance/306-observability.md),
[302-audit](../30-security-and-compliance/302-audit.md) and
[402-backend-tests](../40-testing/402-backend-tests.md). This page only explains them.

## Three kinds of record

| | What it is | Where it lives | Can it be deleted? |
|---|---|---|---|
| **Logs** | A running diary of what the software did, one line per event | Text files on the server, then a central log store | Yes: working notes, kept for a set time (SEC-OBS-006) |
| **Error Log** | One entry per crash, with the full technical detail | Frappe's database, shown in Desk | Yes, cleaned up over time |
| **Audit trail** | A permanent, tamper-evident record of who did what and when | Frappe's database (Audit Event), chained and locked | No: it is the legal and security record (SEC-AUD) |

Logs and the Error Log help people run and fix the system. The audit trail proves what happened.

## Log levels

Every log line has a level, from least to most serious:

| Level | Meaning | Example |
|---|---|---|
| **DEBUG** | Fine detail, useful only while chasing a bug | "checked 14 permission rules" |
| **INFO** | Normal events worth knowing about | "password reset requested" |
| **WARNING** | Something odd, but the software coped | "an app's launcher entry was malformed and skipped" |
| **ERROR** | Something failed | "the email could not be sent" |
| **CRITICAL** | The system itself is in trouble | "database unreachable" |

The level setting is a filter: "WARNING" keeps warnings and anything worse and drops the rest. A
lower setting keeps more lines, so files grow faster but quieter events are visible; a higher
setting keeps less.

- **Frappe's own loggers** keep WARNING and above when the processes are started with
  `bench start`, and only ERROR and above everywhere else: production, plain `bench serve`, test
  runs.
- **The platform's loggers** (`sdk.logging`) keep INFO and above everywhere (SEC-OBS-012).
  `platform_log_level` in `common_site_config.json` (every site) or a site's `site_config.json`
  (one site) changes it. DEBUG is for investigations only.

## The bench, sites and log files

- The **bench** is one installation: code, programs, folders.
- A **site** is one environment on that bench, with its own database and settings. A
  development bench usually has a development site and two test sites (the full site and the
  minimal site, TST-BE-001).
- Every log line goes to **two files**: the shared one in `<bench>/logs/`, with every site mixed
  together, and a copy in `<bench>/sites/<site>/logs/` for the site that served the call. The
  platform's logger looks the site up for each line, because one process serves several sites.
- **Rotation:** each file is capped at about 100 KB. When it fills up it is renamed (`.log.1`,
  `.log.2`, …) and a new one starts; up to 20 old copies are kept, then the oldest is deleted.
- `FRAPPE_STREAM_LOGGING` sends the lines to the process's standard error instead of files,
  which suits containers whose output is collected.

## Two different "development" switches

| Switch | What it is | Who turns it on | What it changes for logging |
|---|---|---|---|
| **Dev server** (`DEV_SERVER`) | How the processes were started | `bench start`; never production, plain `bench serve` or tests | Frappe's own loggers keep WARNING instead of only ERROR |
| **Developer mode** | A setting of one site | The site's configuration: development and test sites only, never a real site | Developer tools; the development reset-link log (below) |

## Who writes what

### Log files

| File | Written by | Contents |
|---|---|---|
| `<app>.<feature>.log` | **The platform's apps**, through `sdk.logging` | JSON event lines (below) |
| `<core-app>.auth.dev_links.log` | **Core**, development sites only | Password-reset links (SEC-OBS-005 exception) |
| `frappe.log` | **Frappe** | Framework problems, such as a failed request and its details |
| `scheduler.log` | **Frappe** | Scheduled background jobs starting, failing or being skipped |
| `database.log` | **Frappe** | Database problems; queries when debugging is on |
| `worker.log`, `worker.error.log` | **Frappe's background workers**, through the bench's `Procfile` | What the workers print: jobs run, errors |
| `render-template.log`, `pdf.log`, `data_import.log`, … | **Frappe** features | Each feature's own problems |
| `ipython.log` | **Frappe** | Commands typed in `bench console` |
| `frappe.testing.log` | **Frappe's test runner** | Test runs |
| `bench.log` | **The bench tool** (a separate program) | Every `bench …` command run |

### Database records (seen in Desk)

| Record | Written by | Contents |
|---|---|---|
| **Error Log** | **Both** | Frappe's own failures (emails, scheduled jobs, …); one entry with the trace id for each unexpected error in an sdk endpoint (SEC-OBS-004) |
| **Activity Log** | **Frappe** | Sign-ins, failed sign-ins, sign-outs |
| **Version** | **Frappe** | Field-by-field changes on documents with change tracking |
| **Email Queue**, **Scheduled Job Log**, **Access Log** | **Frappe** | Emails waiting to go out, background job runs, exports and prints of documents |
| **Audit trail** (Audit Event) | **Core only** | Security and business events through `sdk.audit`; sign-ins, failed sign-ins and sign-outs copied from Frappe's Activity Log as they happen |

### Production only

| Log | Written by | Contents |
|---|---|---|
| `web.log`, `web.error.log` | **Gunicorn**, run by the process manager | Each request and its timing; start-up errors |
| Reverse-proxy logs | **Caddy or nginx**, in front of Frappe | Every visit: address, page, status; outside the bench |
| Database and cache logs | **MariaDB**, **Redis** | Start-ups, slow queries, errors |
| Central log store | **The log shipper**, collecting the files above | Copies of everything for the retention period (SEC-OBS-006) |

The platform's apps write only their JSON lines, one Error Log entry per unexpected error, and the
audit trail. Frappe, the bench tool and the server programs write the rest. The guide's format and
privacy rules (SEC-OBS-002, 005) bind the platform's code; `platform_log_level` changes only the
platform's loggers.

## In production

| Record | What is seen | Where it lives | Who sees it | How it is used |
|---|---|---|---|---|
| **Platform log lines** | INFO and above as JSON; never secrets, no personal data beyond identifiers | Briefly on the server, then the central store, e.g. Grafana Loki ([reference-deployment](reference-deployment.md)) | Operators and developers with access to the store | Following one problem by its trace id, counting events, spotting trouble early |
| **Frappe's log files** | Errors only, in Frappe's plain text | Same | Same | Framework and infrastructure problems |
| **Server program logs** | Requests, visits, database and cache events | Same | Operators | Traffic, performance, outages |
| **Error Log** | Every crash, full detail | The site's database, in Desk | System Managers, developers | Fixing bugs: the person sees a trace id, support searches for it |
| **Audit trail** | Who did what and when | The site's database, locked | Auditors | Security reviews, certifications, investigations; never wiped |

People using the portal never see any of this; they see only the trace id on an error message. The
**trace id** is one id per user action (SEC-OBS-001): it is on the error message, on every log
line of that action, on the Error Log entry and on its Audit Events, so support can follow one
action through all of them. Frappe's files can hold request details and console commands, so the
central store's access is controlled.

## In development

| Record | What is seen | Where it lives | Who sees it | How it is used |
|---|---|---|---|---|
| **Platform log lines** | The same JSON lines | Only the local files; nothing is shipped | The developer | Checking that code logs what it should |
| **Reset-link log** | Password-reset links, on a site in developer mode with no outgoing email account | `<bench>/logs/<core-app>.auth.dev_links.log` | The developer | Following the reset flow without a mail server; never shipped or copied out (SEC-OBS-005) |
| **Frappe's log files** | WARNING and above under `bench start` | Local files | The developer | The framework side and the setup |
| **Test and tool logs** | Test runs, console commands, bench commands | Local files | The developer | The development setup itself |
| **Error Log** | Every crash | Each site's own database | The developer, in Desk | Why something crashed |
| **Audit trail** | The same events as production | Each site's own database | The developer, as Administrator | Checking that events are recorded; unrelated to production's |

Everything in development is disposable: log files can be emptied any time. The audit trail is
never edited; a development site's trail is reset by rebuilding the site.

## How an app logs

```python
from <core-app>.sdk.logging import get_logger

log = get_logger("hr.leave_requests")          # "<app>.<feature>"
log.info("leave_request_submitted", request=doc.name)
log.warning("approver_missing", code="hr.leave_requests.no_approver", employee=employee)
```

One line, as written to the files:

```json
{"timestamp": "2026-12-19T10:08:40+00:00", "level": "WARNING", "logger": "hr.leave_requests",
 "app": "hr", "feature": "leave_requests", "event": "approver_missing",
 "error_code": "hr.leave_requests.no_approver", "trace_id": "dd222a9a…",
 "user": "anna@example.com", "site": "erp.example.com", "employee": "EMP-0001"}
```

- The first argument is an **event name**, not a sentence; details are fields, so the store can
  search and count them (SEC-OBS-002).
- Fields never hold secrets or personal data beyond identifiers (SEC-OBS-005).
- Each line an app relies on has a test that captures it with `sdk.testing.captured_log`, on the
  real logger at the real level (TST-BE-004), so a line the level would drop fails the test.
