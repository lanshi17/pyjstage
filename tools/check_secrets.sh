#!/usr/bin/env bash
# Fail-closed secret scan. With no arguments, scans every git-tracked file;
# with file arguments, scans only those files (used by the negative control).
set -euo pipefail
cd "$(dirname "$0")/.."

patterns=(
    'AKIA[0-9A-Z]{16}'
    '-----BEGIN [A-Z ]*PRIVATE KEY-----'
    '(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}'
)

scan_file() {
    local file="$1"
    local pattern
    for pattern in "${patterns[@]}"; do
        if grep -nE -- "$pattern" "$file"; then
            printf 'secret pattern matched in %s\n' "$file" >&2
            return 1
        elif [ "$?" -ne 1 ]; then
            printf 'secret scan could not read %s\n' "$file" >&2
            return 1
        fi
    done
    return 0
}

if [ "$#" -gt 0 ]; then
    for path in "$@"; do
        if [ ! -f "$path" ]; then
            printf 'missing file: %s\n' "$path" >&2
            exit 1
        fi
        if ! scan_file "$path"; then
            exit 1
        fi
    done
else
    while IFS= read -r path; do
        if ! scan_file "$path"; then
            exit 1
        fi
    done < <(git ls-files)
fi

printf 'secrets: no match\n'
