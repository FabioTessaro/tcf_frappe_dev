<!-- markdownlint-disable-file MD041 -->
<!-- Shared pull-request template (DEL-TOOL-003) — copied by `just sync-config`;
     do not edit the copy. Title: a Conventional Commit (DEL-REL-001). -->

## What and why

<!-- One or two sentences. Cite guide rule IDs when relevant. -->

## Review checklist

Reviewer, or the author as self-review in a single-maintainer repository
(DEL-REPO-005). Tick what applies; explain any unticked item.

- [ ] CI is green; no check was skipped or disabled (DEL-CI-001)
- [ ] The change follows the guide; deviations from a SHOULD have an ADR (FND-GOV-004)
- [ ] Rules marked *manual review* that this change touches were checked (FND-CONF-003)
- [ ] Permissions and party scoping are enforced on the server, not only in the UI
- [ ] Guest endpoints (`api/public.py`, or core's `auth/api.py`) changed? Reviewed as a security change (BE-API-021, BE-API-022)
- [ ] No secrets, personal data or real records in code, tests, fixtures or logs (SEC-OBS-005); secrets go by POST, never in an API call's URL (BE-API-036)
- [ ] New log lines are events with fields, each with a `captured_log` test (SEC-OBS-002, TST-BE-004)
- [ ] Sign-in and password pages still work with the browser's password manager (FE-SHELL-011)
- [ ] Generated files were regenerated, not edited by hand (CT-GEN-001)
- [ ] Docs, `docs/conformance.md` and translations updated where needed
- [ ] Breaking change? Marked `!` / `BREAKING CHANGE:` with a deprecation path (DEL-REL-003)
