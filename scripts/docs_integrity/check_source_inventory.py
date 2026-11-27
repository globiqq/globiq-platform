"""Original-source integrity: every inventoried source file is tracked, unchanged
(SHA-256 and size), protected from line-ending conversion by .gitattributes,
and no unlisted file appears inside a protected source tree.

Usage: python3 scripts/docs_integrity/check_source_inventory.py [--root DIR] [--data DIR]
"""
import hashlib
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gitdata import Index, finish, parse_args  # noqa: E402

PROTECTED_ROOTS = (
    'docs/01-product-discovery/baseline-v0.1.1-RC/',
    'docs/02-business-analysis/source-package/',
    'docs/02-business-analysis/unpacked-phase-baselines/',
    'docs/03-system-design/source-archives/',
    'docs/03-system-design/source-bundle/',
    'docs/03-system-design/unpacked-phase-archives/',
    'docs/04-ai-architecture/source-package/',
    'docs/08-mvp-implementation/source-package/',
    'docs/09-backend-architecture/Backend-Architecture/',
    'docs/10-backend-implementation/Backend-Implementation-Plan/',
)


def load_inventory(path):
    entries = {}
    with open(path, encoding='utf-8') as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip('\n')
            if not line or line.startswith('#'):
                continue
            parts = line.split('  ', 2)
            if len(parts) != 3 or len(parts[0]) != 64 or not parts[1].isdigit():
                raise SystemExit(f'{path}:{n}: malformed inventory line')
            if parts[2] in entries:
                raise SystemExit(f'{path}:{n}: duplicate path {parts[2]}')
            entries[parts[2]] = (parts[0], int(parts[1]))
    return entries


def text_attr(root, paths):
    if not paths:
        return {}
    out = subprocess.run(['git', '-C', root, 'check-attr', '-z', '--stdin', 'text'],
                         input=('\0'.join(paths) + '\0').encode('utf-8'),
                         capture_output=True, check=True).stdout.decode('utf-8').split('\0')
    return {out[i]: out[i + 2] for i in range(0, len(out) - 2, 3)}


def run(root, data):
    inv = load_inventory(os.path.join(data, 'source-inventory.sha256'))
    idx = Index(root)
    failures = []
    verified = 0
    for path, (digest, size) in sorted(inv.items()):
        if not path.startswith(PROTECTED_ROOTS):
            failures.append(f'inventory path outside protected source trees: {path}')
        if path not in idx.oid:
            failures.append(f'original source file missing: {path}')
            continue
        blob = idx.read(path)
        if len(blob) != size or hashlib.sha256(blob).hexdigest() != digest:
            failures.append(f'original source file changed: {path}')
            continue
        verified += 1
    unlisted = [p for p in idx.paths() if p.startswith(PROTECTED_ROOTS) and p not in inv]
    for p in unlisted:
        failures.append(f'unlisted file inside protected source tree: {p}')
    attrs = text_attr(root, sorted(p for p in inv if p in idx.oid))
    unprotected = [p for p, v in attrs.items() if v != 'unset']
    for p in unprotected:
        failures.append(f'.gitattributes does not disable EOL conversion (text={attrs[p]}): {p}')
    idx.close()
    summary = [
        f'inventory entries: {len(inv)}',
        f'verified byte-identical (SHA-256 + size): {verified}',
        f'protected by .gitattributes (text unset): {len(attrs) - len(unprotected)}',
        f'unlisted files in protected trees: {len(unlisted)}',
        'coverage: committed files vs. migration-manifest inventory; not a re-check of external original uploads',
    ]
    return failures, summary


def main(argv):
    root, data = parse_args(argv)
    failures, summary = run(root, data)
    return finish('source-inventory', failures, summary)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
