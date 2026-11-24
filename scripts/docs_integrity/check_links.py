"""Relative Markdown link check over tracked files.

A link target must be a tracked file or a directory containing tracked files.
Pre-existing broken links in original sources are listed individually in
baseline/known-broken-links.tsv (exact source file, exact link text and exact
number of occurrences). The check fails on any broken link not in that list,
on an occurrence count that differs, and on list entries that no longer occur
(so the baseline cannot silently go stale). External URLs and in-page anchors
are not checked.

Usage: python3 scripts/docs_integrity/check_links.py [--root DIR] [--data DIR]
"""
import collections
import os
import posixpath
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gitdata import Index, finish, parse_args, read_tsv  # noqa: E402

LINK = re.compile(r'\[[^\]]*\]\(([^)\s]+)(?:\s+"[^"]*")?\)')
SCHEME = re.compile(r'^[a-z][a-z0-9+.-]*:', re.I)


def broken_links(idx):
    files = set(idx.oid)
    found, total = collections.Counter(), 0
    for f in idx.paths():
        if not f.lower().endswith('.md'):
            continue
        text = idx.read(f).decode('utf-8', 'replace')
        for m in LINK.finditer(text):
            target = m.group(1)
            if SCHEME.match(target) or target.startswith('#'):
                continue
            total += 1
            path = urllib.parse.unquote(target.split('#')[0])
            if not path:
                continue
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(f), path))
            if resolved not in files and resolved.rstrip('/') not in idx.dirs:
                found[(f, target)] += 1
    return found, total


def run(root, data):
    baseline, reasons = {}, {}
    for n, cols in read_tsv(os.path.join(data, 'known-broken-links.tsv')):
        if len(cols) != 4 or not cols[2].isdigit() or not cols[3].strip():
            raise SystemExit(f'known-broken-links.tsv:{n}: expected <source>\\t<link>\\t<count>\\t<reason>')
        if (cols[0], cols[1]) in baseline:
            raise SystemExit(f'known-broken-links.tsv:{n}: duplicate entry')
        baseline[(cols[0], cols[1])] = int(cols[2])
        reasons[(cols[0], cols[1])] = cols[3]
    idx = Index(root)
    found, total = broken_links(idx)
    idx.close()
    failures = []
    for key in sorted(set(found) | set(baseline)):
        s, t = key
        have, known = found.get(key, 0), baseline.get(key, 0)
        if known == 0:
            failures.append(f'new broken link: {s} -> {t} (x{have})')
        elif have == 0:
            failures.append(f'baseline entry no longer broken or no longer present (remove it): {s} -> {t}')
        elif have != known:
            failures.append(f'broken link occurrence count changed ({known} -> {have}): {s} -> {t}')
    occurrences = sum(found.values())
    summary = [f'relative links checked: {total}',
               f'broken link occurrences: {occurrences} in {len(found)} unique source/link pairs; '
               f'baseline: {sum(baseline.values())} occurrences in {len(baseline)} entries']
    for reason in sorted(set(reasons.values())):
        keys = [k for k, v in reasons.items() if v == reason]
        summary.append(f'  baselined {len(keys)} entries / {sum(baseline[k] for k in keys)} occurrences: {reason}')
    return failures, summary


def main(argv):
    root, data = parse_args(argv)
    failures, summary = run(root, data)
    return finish('links', failures, summary)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
