#!/usr/bin/env python3
"""Add an app to platform.lock for the first time and open the pull request.

Usage: add_app.py LOCK OWNER APP VERSION [--dry-run]

APP is the repository name under OWNER and VERSION a release tag vX.Y.Z.
Before writing anything it checks that the app may be released (FND-CONF-005):
the tagged commit is on main, its checks passed and docs/conformance.md lists
no open rule. It never tags the app and never merges the pull request. Later
versions are proposed by Renovate, not by this tool.

Needs git and gh (logged in): run it where they are, not in the CI image.
--dry-run runs the checks and prints the entry without changing anything.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess  # noqa: S404 - git and gh are called with validated arguments
import sys
import tomllib
from collections.abc import Callable
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lock as platform_lock  # noqa: E402

RELEASE_TAG = re.compile(r"^v[0-9]+\.[0-9]+\.[0-9]+$")
PASSED = {"success", "neutral", "skipped"}
RAW = "Accept: application/vnd.github.raw+json"

Api = Callable[..., str]


class AddError(Exception):
    pass


def run(*command: str) -> str:
    result = subprocess.run(  # noqa: S603 - no shell, validated arguments
        list(command), capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        raise AddError(f"{' '.join(command[:3])}: {result.stderr.strip() or result.stdout.strip()}")
    return result.stdout


def gh_api(path: str, *headers: str) -> str:
    options = [part for header in headers for part in ("-H", header)]
    return run("gh", "api", *options, path)


def open_rules(conformance: str) -> list[str]:
    """Lines of the "Open rules" section that still name something open."""
    section: list[str] | None = None
    for line in re.sub(r"<!--.*?-->", "", conformance, flags=re.DOTALL).splitlines():
        if line.startswith("## "):
            if section is not None:
                break
            if line[3:].strip().lower() == "open rules":
                section = []
        elif section is not None and line.strip():
            section.append(line.strip())
    if section is None:
        raise AddError("docs/conformance.md has no 'Open rules' section")
    if len(section) >= 2 and section[0].startswith("|") and set(section[1]) <= set("|-: "):
        section = section[2:]
    return [line for line in section if line.rstrip(".").lower() != "none"]


def setting(justfile: str, name: str) -> str:
    match = re.search(rf'^{name}\s*:=\s*"([^"]*)"', justfile, flags=re.MULTILINE)
    if not match:
        raise AddError(f"the app's justfile does not set '{name}'")
    return match.group(1)


def inspect_app(owner: str, app: str, version: str, api: Api = gh_api) -> dict[str, str]:
    """Check the tagged app and return its platform.lock entry."""
    repo = f"repos/{owner}/{app}"
    try:
        tagged = api(f"{repo}/commits/tags/{version}")
    except AddError as exc:
        raise AddError(
            f"cannot read tag {version} of {owner}/{app}: is it pushed? ({exc})"
        ) from exc
    commit = str(json.loads(tagged)["sha"])

    status = json.loads(api(f"{repo}/compare/{commit}...main"))["status"]
    if status not in {"ahead", "identical"}:
        raise AddError(f"{version} is not on main: tag a commit of main")

    checks = json.loads(api(f"{repo}/commits/{commit}/check-runs?per_page=100"))["check_runs"]
    if not checks:
        raise AddError(f"no CI run found for {version} ({commit[:12]})")
    bad = sorted(
        f"{c['name']}: {c['conclusion'] or c['status']}"
        for c in checks
        if c["status"] != "completed" or c["conclusion"] not in PASSED
    )
    if bad:
        raise AddError(f"CI has not passed on {version}: {'; '.join(bad)}")

    remaining = open_rules(api(f"{repo}/contents/docs/conformance.md?ref={commit}", RAW))
    if remaining:
        listed = "\n".join(f"  {line[:100]}" for line in remaining)
        raise AddError(
            f"{app} does not conform yet (FND-CONF-005). Open rules at {version}:\n{listed}"
        )

    justfile = api(f"{repo}/contents/justfile?ref={commit}", RAW)
    if setting(justfile, "app") != app:
        raise AddError(f"the justfile names the app '{setting(justfile, 'app')}', not '{app}'")
    return {
        "kind": setting(justfile, "kind"),
        "repository": f"https://github.com/{owner}/{app}",
        "version": version,
        "commit": commit,
    }


def add_entry(text: str, app: str, entry: dict[str, str]) -> str:
    """platform.lock with the app appended; the rest of the file is unchanged."""
    table = "".join(f"{key} = {json.dumps(value)}\n" for key, value in entry.items())
    updated = f"{text.rstrip()}\n\n[{app}]\n{table}"
    found = platform_lock.problems(tomllib.loads(updated))
    if found:
        raise AddError("platform.lock would be invalid: " + "; ".join(found))
    return updated


def check_new(text: str, app: str, version: str) -> None:
    if not platform_lock.APP_NAME.match(app):
        raise AddError(f"invalid app name '{app}' (SYS-APP-001)")
    if not RELEASE_TAG.match(version):
        raise AddError(f"'{version}' is not a release tag vX.Y.Z")
    if app in tomllib.loads(text):
        raise AddError(f"{app} is already in platform.lock: Renovate proposes its new versions")


def pr_body(template: str, app: str, entry: dict[str, str]) -> str:
    what = (
        f"Adds {app} {entry['version']} ({entry['kind']}, commit {entry['commit']}) to"
        " `platform.lock` (DEL-REPO-002, FND-CONF-005).\n\n"
        "`just add-app` checked that the commit is on main, that its checks passed and that"
        " `docs/conformance.md` lists no open rule."
    )
    if entry["kind"] == "core":
        what += (
            "\n\n**Before merging:** on the host, on this branch, run `just build-image` and"
            " `just accept-upstream-vulns`, review `.trivyignore.yaml` and commit it here"
            " (ADR 0003)."
        )
    marker = "## What and why\n"
    if marker not in template:
        return f"{marker}\n{what}\n"
    head, _, tail = template.partition(marker)
    tail = re.sub(r"\A\s*<!--.*?-->", "", tail, flags=re.DOTALL)
    return f"{head}{marker}\n{what}\n{tail}"


def open_pull_request(lock_path: Path, app: str, entry: dict[str, str]) -> None:
    root = lock_path.resolve().parent
    git = ("git", "-C", str(root))
    branch = f"feat/add-{app.replace('_', '-')}"
    title = f"feat: add {app} {entry['version']} to the platform"
    run(*git, "switch", "--create", branch, "origin/main")
    lock_path.write_text(add_entry(lock_path.read_text("utf-8"), app, entry), "utf-8")
    run(*git, "commit", "--message", title, "--", lock_path.name)
    run(*git, "push", "--set-upstream", "origin", branch)
    template = root / ".github" / "pull_request_template.md"
    body = pr_body(template.read_text("utf-8") if template.exists() else "", app, entry)
    url = run(
        "gh", "pr", "create", "--base", "main", "--head", branch, "--title", title, "--body", body
    )
    print(f"pull request: {url.strip()}\nyou are now on branch {branch}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("lock", type=Path)
    parser.add_argument("owner")
    parser.add_argument("app")
    parser.add_argument("version")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        git = ("git", "-C", str(args.lock.resolve().parent))
        if not args.dry_run:
            if run(*git, "status", "--porcelain", "--untracked-files=no").strip():
                raise AddError("uncommitted changes: commit or stash them first")
            run(*git, "fetch", "--quiet", "origin", "main")
        # The lock as it is on main: what the pull request changes.
        text = (
            args.lock.read_text("utf-8")
            if args.dry_run
            else run(*git, "show", f"origin/main:{args.lock.name}")
        )
        check_new(text, args.app, args.version)
        entry = inspect_app(args.owner, args.app, args.version)
        updated = add_entry(text, args.app, entry)
        if args.dry_run:
            print(updated[len(text.rstrip()) :].strip())
            print("\ndry run: nothing changed")
        else:
            open_pull_request(args.lock, args.app, entry)
    except (AddError, OSError, tomllib.TOMLDecodeError) as exc:
        print(f"add-app: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
