#!/usr/bin/env python3
"""Print installed-package licenses and fail on missing or copyleft metadata.

--path points at one or more .dist-info parent directories; it exists so the
check can be exercised against a synthetic GPL package (negative control).
"""
import argparse
import sys
from importlib.metadata import distributions


def _license_of(metadata) -> tuple:
    expression = (metadata.get('License-Expression') or '').strip()
    classifier = [
        item for item in metadata.get_all('Classifier') or []
        if item.startswith('License ::')
    ]
    license_text = (metadata.get('License') or '').strip()
    if expression:
        return expression, classifier
    if classifier:
        return '; '.join(item.split('::')[-1].strip() for item in classifier), classifier
    return license_text, classifier


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--path', action='append', default=None)
    args = parser.parse_args()

    packages = distributions(path=args.path) if args.path else distributions()
    missing = []
    copyleft = []
    rows = []
    for dist in packages:
        metadata = dist.metadata
        name = metadata.get('Name') or '?'
        license_text, classifiers = _license_of(metadata)
        rows.append((name, dist.version or '?', license_text or '?'))
        if not license_text:
            missing.append(name)
        combined = ' '.join([license_text, *classifiers]).upper()
        if ('GPL' in combined and 'LGPL' not in combined) or 'AGPL' in combined:
            copyleft.append(name)

    width = max((len(name) for name, _, _ in rows), default=4)
    for name, version, license_text in sorted(rows):
        print(f'{name:<{width}}  {version:<12}  {license_text[:80]}')

    failed = False
    if missing:
        print(f'licenses: missing license metadata: {", ".join(sorted(missing))}', file=sys.stderr)
        failed = True
    if copyleft:
        print(f'licenses: copyleft license: {", ".join(sorted(copyleft))}', file=sys.stderr)
        failed = True
    if failed:
        raise SystemExit(1)
    print(f'licenses: {len(rows)} packages, no missing or copyleft licenses')


if __name__ == '__main__':
    main()
