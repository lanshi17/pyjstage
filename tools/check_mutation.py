#!/usr/bin/env python3
"""Fail-closed mutation gate.

Exits 0 only when every surviving mutant is listed in the allowlist with a
reason, no allowlisted mutant disappeared (stale allowlist), and mutmut did
not skip, flag, interrupt, or segfault any mutant.
"""
import argparse
import json
import sys
from pathlib import Path


def _fail(message: str) -> None:
    print(f'check_mutation: {message}', file=sys.stderr)
    raise SystemExit(1)


def _read_allowlist(path: Path) -> dict:
    entries = {}
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        key, separator, reason = line.partition('#')
        key = key.strip()
        reason = reason.strip()
        if not separator or not key or not reason:
            _fail(f'allowlist line lacks key or reason: {raw!r}')
        if key in entries:
            _fail(f'duplicate allowlist key: {key}')
        entries[key] = reason
    return entries


def _read_results(path: Path) -> tuple:
    survived = set()
    other = {}
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if not line:
            continue
        key, separator, status = line.partition(': ')
        if not separator or not key:
            _fail(f'unparsable results line: {raw!r}')
        if status == 'survived':
            survived.add(key)
        else:
            other[status] = other.get(status, 0) + 1
    return survived, other


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--stats', required=True, type=Path)
    parser.add_argument('--results', required=True, type=Path)
    parser.add_argument('--allowlist', required=True, type=Path)
    args = parser.parse_args()

    stats = json.loads(args.stats.read_text(encoding='utf-8'))
    allowlisted = _read_allowlist(args.allowlist)
    survived, other = _read_results(args.results)

    if stats.get('total', 0) <= 0:
        _fail('mutmut reported no mutants')
    if stats.get('check_was_interrupted_by_user'):
        _fail('mutmut run was interrupted')
    for key in ('segfault', 'suspicious', 'no_tests'):
        if stats.get(key, 0):
            _fail(f'mutmut reported {key}={stats[key]}')
    unknown = sorted(set(other) - {'timeout'})
    if unknown:
        _fail(f'unexpected mutant statuses: {unknown}')
    if stats.get('survived') != len(survived):
        _fail(f'stats say {stats.get("survived")} survivors, results list {len(survived)}')

    unlisted = survived - allowlisted.keys()
    if unlisted:
        _fail('unclassified survivors: ' + ', '.join(sorted(unlisted)))
    stale = allowlisted.keys() - survived
    if stale:
        _fail('stale allowlist entries: ' + ', '.join(sorted(stale)))

    score = stats['killed'] / stats['total'] * 100
    print(
        f'mutation: {stats["killed"]}/{stats["total"]} killed '
        f'({score:.1f}%), {len(survived)} equivalent survivors, '
        f'{stats.get("timeout", 0)} timeouts'
    )


if __name__ == '__main__':
    main()
