"""Verify the Backend source-of-truth pins (WP-M0-01) against the stored originals.

Reads docs/10-backend-implementation/source-of-truth/SOURCE_PINS.csv and
DECISION_STATUS_PINS.csv from the Git index. "Missing or conflicting source
=> STOP" is enforced as a failure when:
  - a required source key is absent, or a key is duplicated;
  - a pinned folder, manifest or status source is not tracked;
  - a pinned manifest's SHA-256 differs from its committed blob;
  - an upstream ZIP hash is not corroborated by every listed register, or any
    listed register records that ZIP with a different hash;
  - a recorded status is not found verbatim in its source;
  - a CSV-backed decision status differs from its original register (rows are
    compared in order, so duplicated source IDs must be pinned as duplicates);
  - a register pinned with coverage=complete has an ID that is not pinned;
  - an evidence-phrase (non-CSV) row records an approving status.

Usage: python3 scripts/docs_integrity/check_source_pins.py [--root DIR]
"""
import csv
import hashlib
import io
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gitdata import Index, finish, parse_args  # noqa: E402

PIN_DIR = 'docs/10-backend-implementation/source-of-truth/'
SOURCE_PINS = PIN_DIR + 'SOURCE_PINS.csv'
DECISION_PINS = PIN_DIR + 'DECISION_STATUS_PINS.csv'
REQUIRED_KEYS = ('d1', 's04', 's06', 's10', 's11')
APPROVING = re.compile(r'\b(ACCEPTED|APPROVED|AUTHORI[SZ]ED|PASSED|VALIDATED)\b')
HEX = re.compile(r'(?<![0-9a-fA-F])[0-9a-fA-F]{64}(?![0-9a-fA-F])')


def read_csv(idx, path):
    text = idx.read(path).decode('utf-8-sig')
    return list(csv.DictReader(io.StringIO(text, newline='')))


def zip_lines(text, name):
    """Lines that name the ZIP exactly (not as a suffix of a longer name) and carry a hash."""
    pat = re.compile(r'(?<![\w.-])' + re.escape(name) + r'(?![\w.-])')
    return [ln for ln in text.splitlines() if pat.search(ln) and HEX.search(ln)]


def check_sources(idx, failures):
    pins = read_csv(idx, SOURCE_PINS)
    keys = [p['key'] for p in pins]
    for k in REQUIRED_KEYS:
        if k not in keys:
            failures.append(f'required source key not pinned: {k}')
    for k in sorted({k for k in keys if keys.count(k) > 1}):
        failures.append(f'duplicate source key: {k}')
    corroborated = 0
    for p in pins:
        k = p['key']
        if p['repo_path'] not in idx.dirs:
            failures.append(f'{k}: pinned folder not tracked: {p["repo_path"]}')
        man = p['manifest_path']
        if man not in idx.oid:
            failures.append(f'{k}: pinned manifest not tracked: {man}')
        else:
            if not man.startswith(p['repo_path'] + '/'):
                failures.append(f'{k}: manifest is outside the pinned folder: {man}')
            if hashlib.sha256(idx.read(man)).hexdigest() != p['manifest_sha256'].lower():
                failures.append(f'{k}: manifest SHA-256 differs from pin: {man}')
        src = p['status_source']
        if src not in idx.oid:
            failures.append(f'{k}: status source not tracked: {src}')
        elif p['status_as_recorded'] not in idx.read(src).decode('utf-8-sig'):
            failures.append(f'{k}: recorded status not found verbatim in {src}')
        name, digest = p['upstream_zip'], p['upstream_zip_sha256'].lower()
        if not name:
            continue
        registers = [r for r in p['zip_registers'].split(';') if r]
        if not registers:
            failures.append(f'{k}: upstream ZIP hash has no corroborating register')
        for reg in registers:
            if reg not in idx.oid:
                failures.append(f'{k}: ZIP register not tracked: {reg}')
                continue
            lines = zip_lines(idx.read(reg).decode('utf-8-sig'), name)
            hashes = [{h.lower() for h in HEX.findall(ln)} for ln in lines]
            if not any(digest in hs for hs in hashes):
                failures.append(f'{k}: {reg} does not record {name} with the pinned SHA-256')
            elif any(digest not in hs for hs in hashes):
                failures.append(f'{k}: conflicting SHA-256 for {name} in {reg}')
            else:
                corroborated += 1
    return len(pins), corroborated


def check_decisions(idx, failures):
    pins = read_csv(idx, DECISION_PINS)
    groups = defaultdict(list)   # (source, id_field, status_field) -> pinned rows
    evidence_rows = 0
    for p in pins:
        src, did = p['source_path'], p['decision_id']
        if src not in idx.oid:
            failures.append(f'{did}: status source not tracked: {src}')
            continue
        if src.endswith('.csv'):
            groups[(src, p['id_field'], p['status_field'])].append(p)
            continue
        evidence_rows += 1
        if not p['evidence'] or p['evidence'] not in idx.read(src).decode('utf-8-sig'):
            failures.append(f'{did}: evidence phrase not found verbatim in {src}')
        if APPROVING.search(p['status_as_recorded']):
            failures.append(f'{did}: evidence-only pin may not record an approving status '
                            f'({p["status_as_recorded"]}); pin it from a structured register')
    compared = duplicates = 0
    for (src, id_field, status_field), rows in sorted(groups.items()):
        source = read_csv(idx, src)
        if source and (id_field not in source[0] or status_field not in source[0]):
            failures.append(f'{src}: column {id_field!r} or {status_field!r} not present')
            continue
        actual = defaultdict(list)
        for r in source:
            actual[r[id_field]].append(r[status_field])
        pinned = defaultdict(list)
        for r in rows:
            pinned[r['decision_id']].append(r['status_as_recorded'])
        duplicates += sum(len(s) - 1 for s in actual.values())
        for did, statuses in pinned.items():
            if did not in actual:
                failures.append(f'{did}: pinned decision not found in {src}')
            elif statuses != actual[did]:
                failures.append(f'{did}: status {statuses} differs from source {actual[did]} '
                                f'({src}, {status_field})')
            else:
                compared += len(statuses)
        coverage = {r['coverage'] for r in rows}
        if len(coverage) > 1:
            failures.append(f'{src}: mixed coverage values {sorted(coverage)}')
        if 'complete' in coverage:
            for did in actual:
                if did not in pinned:
                    failures.append(f'{did}: present in {src} but not pinned (coverage=complete)')
    return len(pins), compared, evidence_rows, duplicates


def run(root, data):
    del data  # pins are read from the Git index, not the baseline directory
    idx = Index(root)
    failures = []
    for path in (SOURCE_PINS, DECISION_PINS):
        if path not in idx.oid:
            failures.append(f'pin file not tracked: {path}')
    if failures:
        idx.close()
        return failures, []
    n_src, n_zip = check_sources(idx, failures)
    n_dec, n_cmp, n_ev, n_dup = check_decisions(idx, failures)
    idx.close()
    summary = [
        f'source pins: {n_src} (ZIP hash corroborations: {n_zip})',
        f'decision pins: {n_dec} (CSV statuses matched: {n_cmp}; evidence phrases: {n_ev}; '
        f'duplicated source IDs pinned as recorded: {n_dup})',
        'coverage: pins vs. stored originals; not approval, implementation or test evidence',
    ]
    return failures, summary


def main(argv):
    root, data = parse_args(argv)
    failures, summary = run(root, data)
    return finish('source-pins', failures, summary)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
