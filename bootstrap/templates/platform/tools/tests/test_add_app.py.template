"""Tests of tools/add_app.py (`just test-unit`)."""

from __future__ import annotations

import json
import sys
import tomllib
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import add_app  # noqa: E402

SHA = "a" * 40
LOCK = (
    "# comment kept\n[frappe]\n"
    'repository = "https://github.com/frappe/frappe"\n'
    f'version = "v16.0.0"\ncommit = "{"b" * 40}"\n'
)
CONFORMS = "## Open rules\n\n| Rule | What |\n|---|---|\n\n## Implemented\n\n| X | y |\n"
OPEN = "## Open rules\n\n| Rule | What |\n|---|---|\n| BE-API-032 | inactive |\n"
JUSTFILE = 'app := "base"\nkind := "core"\n'


def fake_api(
    conformance: str = CONFORMS, status: str = "ahead", conclusion: str | None = "success"
) -> add_app.Api:
    def api(path: str, *headers: str) -> str:
        if "/commits/tags/" in path:
            return json.dumps({"sha": SHA})
        if "/compare/" in path:
            return json.dumps({"status": status})
        if "/check-runs" in path:
            check = {"name": "level1", "status": "completed", "conclusion": conclusion}
            return json.dumps({"check_runs": [check]})
        return conformance if "conformance.md" in path else JUSTFILE

    return api


class AddAppTest(unittest.TestCase):
    def test_adds_a_conforming_app_and_keeps_the_file(self) -> None:
        entry = add_app.inspect_app("owner", "base", "v0.1.0", fake_api())
        updated = add_app.add_entry(LOCK, "base", entry)
        self.assertTrue(updated.startswith(LOCK))
        self.assertEqual(
            tomllib.loads(updated)["base"],
            {
                "kind": "core",
                "repository": "https://github.com/owner/base",
                "version": "v0.1.0",
                "commit": SHA,
            },
        )

    def test_refuses_open_rules(self) -> None:
        with self.assertRaisesRegex(add_app.AddError, "BE-API-032"):
            add_app.inspect_app("owner", "base", "v0.1.0", fake_api(conformance=OPEN))

    def test_refuses_failed_or_unfinished_ci(self) -> None:
        for conclusion in ("failure", None):
            with self.assertRaisesRegex(add_app.AddError, "CI has not passed"):
                add_app.inspect_app("owner", "base", "v0.1.0", fake_api(conclusion=conclusion))

    def test_refuses_a_tag_outside_main(self) -> None:
        with self.assertRaisesRegex(add_app.AddError, "not on main"):
            add_app.inspect_app("owner", "base", "v0.1.0", fake_api(status="diverged"))

    def test_open_rules_needs_the_section(self) -> None:
        self.assertEqual(add_app.open_rules("## Open rules\n\nNone.\n"), [])
        with self.assertRaises(add_app.AddError):
            add_app.open_rules("# Conformance\n")

    def test_refuses_pre_releases_and_listed_apps(self) -> None:
        with self.assertRaises(add_app.AddError):
            add_app.check_new(LOCK, "base", "v0.1.0-rc.1")
        with self.assertRaisesRegex(add_app.AddError, "already"):
            add_app.check_new(LOCK, "frappe", "v16.1.0")

    def test_core_pull_request_asks_to_accept_vulnerabilities(self) -> None:
        template = "## What and why\n\n<!-- hint -->\n\n## Review checklist\n"
        entry = {"kind": "core", "version": "v0.1.0", "commit": SHA}
        body = add_app.pr_body(template, "base", entry)
        self.assertIn("just accept-upstream-vulns", body)
        self.assertIn("## Review checklist", body)
        self.assertNotIn("hint", body)


if __name__ == "__main__":
    unittest.main()
