# Tasks of the development environment repository. `just` lists them.
# Recipe names follow guide chapter 501 (platform/guide/); the environment's
# lifecycle stays in ./install.sh, ./setup.sh, ./initialize.sh, ./teardown.sh.

set shell := ["bash", "-euo", "pipefail", "-c"]

# List the recipes
default:
    @just --list

# Install the git hooks and their environments (not to be confused with ./setup.sh).
# The hooks are portable (bootstrap/lib/githooks.sh): host and container share .git.
setup:
    bash -c 'source bootstrap/lib/githooks.sh && git_hooks_install .'
    pre-commit install-hooks

# Format Python (Ruff) and fix whitespace / end of files (rerun `just lint` after)
fmt:
    -pre-commit run ruff-format --all-files
    -pre-commit run trailing-whitespace --all-files
    -pre-commit run end-of-file-fixer --all-files

# Every check of the git hooks, on every file
lint:
    pre-commit run --all-files

# Secret scan of the whole git history
scan:
    gitleaks git --redact --no-banner .

# The core app this environment develops (CORE_APP in .env), empty when there is none
_core_dir:
    #!/usr/bin/env bash
    app=$(sed -n 's/^CORE_APP=["'"'"']\{0,1\}\([a-z0-9_]*\).*/\1/p' .env 2>/dev/null | head -n 1)
    [[ -n "$app" && -f "frappe-bench/apps/$app/$app/hooks.py" ]] && echo "frappe-bench/apps/$app" || true

# Copy the core app's framework files into its template (bootstrap/templates/app/core.manifest)
sync-core-template:
    #!/usr/bin/env bash
    set -euo pipefail
    core=$(just _core_dir); [[ -n "$core" ]] || { echo "no core app checked out (CORE_APP in .env)" >&2; exit 1; }
    python3 bootstrap/lib/core_template.py sync "$core"

# Fail when the core app template is out of step with the core app (skipped without one)
check-core-template:
    #!/usr/bin/env bash
    set -euo pipefail
    core=$(just _core_dir); [[ -n "$core" ]] || { echo "no core app checked out: core template not checked"; exit 0; }
    python3 bootstrap/lib/core_template.py check "$core"

# Record that adapted template files were compared with the core app's PATHS
review-core-template +paths:
    #!/usr/bin/env bash
    set -euo pipefail
    core=$(just _core_dir); [[ -n "$core" ]] || { echo "no core app checked out (CORE_APP in .env)" >&2; exit 1; }
    python3 bootstrap/lib/core_template.py review "$core" {{ paths }}

# What CI runs on every change
ci: lint scan check-core-template
