#!/usr/bin/env bash
# Single fail-closed entry point for the verification gauntlet.
# Requires: `uv sync` at the repo root and a clean git worktree.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PKG="$ROOT/pyjstage"
PY="$ROOT/.venv/bin/python"
SCRATCH="$(mktemp -d)"
trap 'rm -rf "$SCRATCH"' EXIT

step() {
    printf '\n==> %s\n' "$*"
}

if [ ! -x "$PY" ]; then
    printf 'gauntlet: %s is missing; run `uv sync` first\n' "$PY" >&2
    exit 1
fi
if ! command -v uvx >/dev/null 2>&1; then
    printf 'gauntlet: uvx is required for pip-audit\n' >&2
    exit 1
fi
SITE="$("$PY" -c 'import sysconfig; print(sysconfig.get_paths()["purelib"])')"

step "tests"
(cd "$PKG" && "$PY" -m pytest -q -p no:randomly)

step "types"
(cd "$PKG" && "$PY" -m mypy pyjstage)

step "lint"
(cd "$PKG" && "$PY" -m flake8 pyjstage test --max-complexity=10)
"$PY" -m flake8 --config "$PKG/setup.cfg" --max-complexity=10 "$ROOT/tools"

step "coverage"
(cd "$PKG" && "$PY" -m coverage erase && "$PY" -m coverage run --branch -m pytest -q -p no:randomly)
(cd "$PKG" && "$PY" -m coverage report --fail-under=100)

step "mutation"
rm -rf "$PKG/mutants"
(cd "$PKG" && "$PY" -m mutmut run)
(cd "$PKG" && "$PY" -m mutmut export-cicd-stats)
(cd "$PKG" && "$PY" -m mutmut results) > "$SCRATCH/survivors.txt"
"$PY" "$ROOT/tools/check_mutation.py" \
    --stats "$PKG/mutants/mutmut-cicd-stats.json" \
    --results "$SCRATCH/survivors.txt" \
    --allowlist "$ROOT/tools/mutmut_allowlist.txt"

step "properties"
(cd "$PKG" && "$PY" -m pytest -q -p no:randomly test/test_properties.py)

step "real execution"
"$PY" "$ROOT/tools/smoke.py"

step "supply chain"
uvx --quiet pip-audit==2.10.1 --path "$SITE" --skip-editable
"$PY" "$ROOT/tools/licenses.py"
bash "$ROOT/tools/check_secrets.sh"

step "suite health"
(cd "$PKG" && "$PY" -m pytest -q -p randomly --randomly-seed=12345)
(cd "$PKG" && "$PY" -m pytest -q -p randomly --randomly-seed=67890)

step "source state"
bash "$ROOT/tools/source_state.sh"

printf '\nGAUNTLET PASSED\n'
