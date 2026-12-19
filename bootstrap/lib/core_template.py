#!/usr/bin/env python3
"""Keep the core app template in step with the core app it comes from.

Usage:  core_template.py sync|check CORE_DIR
        core_template.py review CORE_DIR PATH...

The core app template (bootstrap/templates/app/core plus the core parts of
.../common) holds the framework of a core app: what a second project, with
another business, brand and languages, keeps unchanged. The project's own work
(components, styles, pages, business features, its languages) stays out.
bootstrap/templates/app/core.manifest sorts every file of the core app:

  copy  PATH            framework, copied by `sync` with the app's names
                        replaced by placeholders
  adapt PATH TEMPLATE FINGERPRINT
                        framework that touches project code: the template keeps
                        its own version (TEMPLATE, relative to templates/app);
                        FINGERPRINT is the core file's at the last review
  skip  GLOB            the project's own (a file listed as copy or adapt is
                        never skipped: a GLOB may cover the rest of a folder)
  own   TEMPLATE        a template file with no counterpart in the core app
                        (blank placeholders of what the project builds)

PATH and GLOB use __APP__ for the core app's package; GLOB takes ** for any
folders and * within one. `sync` rewrites the copied files; `check` reports
copies that differ, adapted files whose core version changed since the review,
core files the manifest doesn't sort, template files nobody owns and names of
the project left in a copy; `review PATH...` records the current fingerprint of
adapted files after you compared them.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent.parent / "templates" / "app"
MANIFEST = TEMPLATES / "core.manifest"


def fail(msg: str) -> None:
    raise SystemExit(f"core_template.py: {msg}")


def module_title(app: str) -> str:
    return " ".join(p.capitalize() for p in app.split("_"))


class Core:
    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.app = self.root.name
        if not (self.root / self.app / "hooks.py").is_file():
            fail(f"{root} is not an app (no {self.app}/hooks.py)")
        # git from PATH on a path of this machine: no untrusted input.
        out = subprocess.run(  # noqa: S603
            ["git", "-C", str(self.root), "ls-files", "-z"],  # noqa: S607
            capture_output=True,
            check=True,
        ).stdout.decode()
        self.files = sorted(f for f in out.split("\0") if f)
        # Names of the project a copy must not keep (case-insensitive): the app
        # and its prefix, e.g. tcf_core and tcf.
        prefix = self.app.split("_")[0]
        self.project_words = re.compile(rf"(?i)(?<![a-z]){re.escape(prefix)}(?![a-z])")
        self.replacements = [
            (self.app, "@@APP@@"),
            (module_title(self.app), "@@APP_MODULE@@"),
            (self.app.replace("_", "-"), "@@APP_ROUTE@@"),
        ]

    def real(self, path: str) -> str:
        return path.replace("__APP__", self.app)

    def generic(self, path: str) -> str:
        return path.replace(self.app, "__APP__")

    def fingerprint(self, path: str) -> str:
        return hashlib.sha256((self.root / self.real(path)).read_bytes()).hexdigest()[:12]

    def as_template(self, path: str) -> str:
        text = (self.root / self.real(path)).read_text(encoding="utf-8")
        if "@@" in text:
            fail(f"{path}: contains '@@', which templates reserve")
        for old, new in self.replacements:
            text = text.replace(old, new)
        return text


def glob_re(glob: str) -> re.Pattern[str]:
    out = ""
    i = 0
    while i < len(glob):
        if glob.startswith("**/", i):
            out += "(?:.*/)?"
            i += 3
        elif glob.startswith("**", i):
            out += ".*"
            i += 2
        elif glob[i] == "*":
            out += "[^/]*"
            i += 1
        else:
            out += re.escape(glob[i])
            i += 1
    return re.compile(out + r"\Z")


class Manifest:
    def __init__(self) -> None:
        self.lines = MANIFEST.read_text(encoding="utf-8").splitlines()
        self.copy: list[str] = []
        self.adapt: dict[str, tuple[str, str, int]] = {}
        self.skip: list[tuple[str, re.Pattern[str]]] = []
        self.own: list[str] = []
        for n, line in enumerate(self.lines):
            words = line.split("#", 1)[0].split()
            if not words:
                continue
            kind, args = words[0], words[1:]
            if kind == "copy" and len(args) == 1:
                self.copy.append(args[0])
            elif kind == "adapt" and len(args) == 3:
                self.adapt[args[0]] = (args[1], args[2], n)
            elif kind == "skip" and len(args) == 1:
                self.skip.append((args[0], glob_re(args[0])))
            elif kind == "own" and len(args) == 1:
                self.own.append(args[0])
            else:
                fail(f"core.manifest:{n + 1}: can't read {line.strip()!r}")
        listed = self.copy + list(self.adapt)
        dupes = {p for p in listed if listed.count(p) > 1}
        if dupes:
            fail(f"core.manifest: listed twice: {', '.join(sorted(dupes))}")

    def save(self) -> None:
        MANIFEST.write_text("\n".join(self.lines) + "\n", encoding="utf-8")


def copy_target(path: str) -> Path:
    return TEMPLATES / "core" / f"{path}.template"


def sync(core: Core, man: Manifest) -> int:
    for path in man.copy:
        target = copy_target(path)
        text = core.as_template(path)
        if not target.exists() or target.read_text(encoding="utf-8") != text:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
            print(f"synced {target.relative_to(TEMPLATES)}")
    return check(core, man)


def check(core: Core, man: Manifest) -> int:
    problems: list[str] = []
    generic = {core.generic(f): f for f in core.files}
    for path in man.copy + list(man.adapt):
        if path not in generic:
            problems.append(f"{path}: listed in core.manifest but not a file of {core.app}")
    # Every core file sorted once: copied or adapted, or else skipped.
    listed = set(man.copy) | set(man.adapt)
    for path in generic:
        if path not in listed and not any(rx.match(path) for _, rx in man.skip):
            problems.append(f"{path}: not in core.manifest (copy, adapt or skip it)")
    for path in man.copy:
        if path not in generic:
            continue
        target = copy_target(path)
        text = core.as_template(path)
        if not target.exists() or target.read_text(encoding="utf-8") != text:
            problems.append(
                f"{target.relative_to(TEMPLATES)}: differs from {path}: run just sync-core-template"
            )
        for n, line in enumerate(text.splitlines(), 1):
            if core.project_words.search(line):
                problems.append(
                    f"{path}:{n}: a name of the project in a copied file: {line.strip()[:80]}"
                )
    for path, (template, mark, _) in man.adapt.items():
        if not (TEMPLATES / template).is_file():
            problems.append(f"{template}: adapted from {path}, missing")
        if path in generic and core.fingerprint(path) != mark:
            problems.append(
                f"{path} changed since its template was reviewed: compare it with {template}, "
                f"then run just review-core-template {path}"
            )
    # Every file of the core layer comes from the manifest.
    owned = {copy_target(p) for p in man.copy}
    owned |= {TEMPLATES / t for t, _, _ in man.adapt.values()}
    owned |= {TEMPLATES / t for t in man.own}
    for t in man.own:
        if not (TEMPLATES / t).is_file():
            problems.append(f"{t}: listed as own in core.manifest, missing")
    for f in sorted((TEMPLATES / "core").rglob("*")):
        if f.is_file() and f not in owned:
            problems.append(
                f"{f.relative_to(TEMPLATES)}: in the core template but not in core.manifest"
            )
    for p in problems:
        print(p, file=sys.stderr)
    if problems:
        print(
            f"{len(problems)} problem(s): the core template is out of step with {core.app}",
            file=sys.stderr,
        )
        return 1
    print(
        f"core template in step with {core.app}: {len(man.copy)} copied, {len(man.adapt)} adapted, "
        f"{len(man.own)} template-only file(s)"
    )
    return 0


def review(core: Core, man: Manifest, paths: list[str]) -> int:
    for path in paths:
        path = core.generic(path)
        if path not in man.adapt:
            fail(f"{path} is not an adapted file of core.manifest")
        template, _, n = man.adapt[path]
        man.lines[n] = f"adapt {path} {template} {core.fingerprint(path)}"
        print(f"reviewed {path}")
    man.save()
    return 0


def main(argv: list[str]) -> int:
    if len(argv) < 3 or argv[1] not in {"sync", "check", "review"}:
        raise SystemExit(__doc__)
    core = Core(Path(argv[2]))
    man = Manifest()
    if argv[1] == "sync":
        return sync(core, man)
    if argv[1] == "check":
        return check(core, man)
    return review(core, man, argv[3:])


if __name__ == "__main__":
    sys.exit(main(sys.argv))
