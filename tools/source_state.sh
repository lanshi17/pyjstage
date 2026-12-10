#!/usr/bin/env bash
# Identify the source state; fail closed if the worktree is dirty so the
# evidence numbers cannot describe a state other than the commit named.
set -euo pipefail
cd "$(dirname "$0")/.."

if [ -n "$(git status --porcelain)" ]; then
    printf 'source_state: working tree is dirty\n' >&2
    git status --short >&2
    exit 1
fi

commit="$(git rev-parse HEAD)"
tree="$(git rev-parse 'HEAD^{tree}')"
printf 'commit %s\ntree %s\n' "$commit" "$tree"
