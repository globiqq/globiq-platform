"""Verify SHA-256 records inside the original source manifests, only where the
referenced file and its expected hash are actually present in the repository.

baseline/embedded-manifests.tsv lists every manifest-like tracked file as either
  verify <TAB> <manifest> <TAB> <base dir> <TAB> <expected verified count> <TAB> <note>
  skip   <TAB> <manifest> <TAB> <reason>
Entries whose file is not stored in the repository are reported as outside
coverage, not as failures. Fails on any hash mismatch, on a verified count that
differs from the recorded one, or on a manifest-like file that is not listed.

Usage: python3 scripts/docs_integrity/check_embedded_manifests.py [--root DIR] [--data DIR]
"""
import hashlib
import os
import posixpath
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gitdata import Index, finish, parse_args, read_tsv  # noqa: E402

HEX = re.compile(r'(?<![0-9a-fA-F])([0-9a-fA-F]{64})(?![0-9a-fA-F])')
MANIFEST_NAME = re.compile(r'(sha256|checksum|manifest)', re.I)
MANIFEST_EXT = ('.txt', '.csv', '.sha256', '.md', '.json', '.tsv')
SCOPE = 'docs/'


def candidates(line):
    rest = HEX.sub(' ', line)
    tokens = re.split(r'[,\t|;]|\s{2,}|\s(?=\S*[/.]\S*$)', rest)
    out = []
    for t in tokens:
        t = t.strip().strip('"\'`*').strip()
        while t.startswith('./'):
            t = t[2:]
        if t and ('.' in t or '/' in t) and not t.replace('.', '').isdigit():
            out.append(t)
    return out


def verify_manifest(idx, manifest, base):
    counts = {'verified': 0, 'mismatch': 0, 'outside_coverage': 0, 'self': 0}
    mismatches = []
    text = idx.read(manifest).decode('utf-8', 'replace')
    for line in text.splitlines():
        hashes = HEX.findall(line)
        if len(hashes) != 1:
            continue
        expected = hashes[0].lower()
        resolved = None
        for tok in candidates(line):
            options = [posixpath.normpath(posixpath.join(base, tok))]
            if '/' in tok:
                options.append(posixpath.normpath(posixpath.join(base, tok.split('/', 1)[1])))
            resolved = next((o for o in options if o in idx.oid), None)
            if resolved:
                break
        if resolved is None:
            counts['outside_coverage'] += 1
        elif resolved == manifest:
            counts['self'] += 1
        elif hashlib.sha256(idx.read(resolved)).hexdigest() == expected:
            counts['verified'] += 1
        else:
            counts['mismatch'] += 1
            mismatches.append(resolved)
    return counts, mismatches


def run(root, data):
    idx = Index(root)
    failures, summary = [], []
    listed = set()
    totals = {'verified': 0, 'outside_coverage': 0, 'mismatch': 0}
    for n, cols in read_tsv(os.path.join(data, 'embedded-manifests.tsv')):
        kind = cols[0]
        if kind == 'skip' and len(cols) == 3 and cols[2].strip():
            listed.add(cols[1])
            if cols[1] not in idx.oid:
                failures.append(f'skipped manifest no longer tracked (update config): {cols[1]}')
            summary.append(f'SKIP     {cols[1]} ({cols[2]})')
            continue
        if kind != 'verify' or len(cols) != 5 or not cols[3].isdigit():
            raise SystemExit(f'embedded-manifests.tsv:{n}: malformed entry')
        manifest, base, expected = cols[1], cols[2].rstrip('/'), int(cols[3])
        listed.add(manifest)
        if manifest not in idx.oid:
            failures.append(f'manifest missing: {manifest}')
            continue
        counts, mismatches = verify_manifest(idx, manifest, base)
        for k in totals:
            totals[k] += counts[k]
        for m in mismatches:
            failures.append(f'hash mismatch for {m} (recorded in {manifest})')
        if counts['verified'] != expected:
            failures.append(f'{manifest}: verified {counts["verified"]} entries, expected {expected}')
        summary.append(f'VERIFY   {manifest}: verified={counts["verified"]}/{expected} '
                       f'outside_coverage={counts["outside_coverage"]} mismatch={counts["mismatch"]}')
    for p in idx.paths():
        if p.startswith(SCOPE) and p.lower().endswith(MANIFEST_EXT) \
                and MANIFEST_NAME.search(posixpath.basename(p)) and p not in listed:
            failures.append(f'manifest-like file not configured in embedded-manifests.tsv: {p}')
    idx.close()
    summary.append(f'total verified={totals["verified"]} outside_coverage={totals["outside_coverage"]} '
                   f'mismatch={totals["mismatch"]}')
    summary.append('outside_coverage = referenced file intentionally not stored here '
                   '(e.g. restricted evidence, excluded duplicate, upstream package)')
    return failures, summary


def main(argv):
    root, data = parse_args(argv)
    failures, summary = run(root, data)
    return finish('embedded-manifests', failures, summary)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
