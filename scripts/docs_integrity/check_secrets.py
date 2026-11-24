"""Credential scan of tracked text files and members of ZIP/Office containers.

Matched values are never printed: findings show path, line, rule and a
fingerprint (SHA-256 of rule, path and match, first 16 hex). An exception must
name the exact rule, path and fingerprint in baseline/secret-scan-exceptions.tsv
with a reason; prefix- or path-wide allowlisting is not supported.
Binary formats other than ZIP/Office (PDF, images) are not inspected.

Usage: python3 scripts/docs_integrity/check_secrets.py [--root DIR] [--data DIR]
"""
import hashlib
import io
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gitdata import Index, finish, parse_args, read_tsv  # noqa: E402

RULES = [
    ('private-key', re.compile(rb'-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP |ENCRYPTED )?PRIVATE KEY(?: BLOCK)?-----')),
    ('aws-access-key-id', re.compile(rb'(?<![A-Z0-9])(?:AKIA|ASIA)[0-9A-Z]{16}(?![A-Z0-9])')),
    ('github-token', re.compile(rb'(?<![A-Za-z0-9_])(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,})')),
    ('slack-token', re.compile(rb'(?<![A-Za-z0-9-])xox[abprs]-[A-Za-z0-9-]{10,}')),
    ('google-api-key', re.compile(rb'(?<![A-Za-z0-9_-])AIza[0-9A-Za-z_-]{35}(?![0-9A-Za-z_-])')),
    ('openai-or-anthropic-key', re.compile(rb'(?<![A-Za-z0-9_-])sk-(?:ant-[a-z0-9]{2,8}-|proj-)?[A-Za-z0-9_-]{32,}')),
    ('huggingface-token', re.compile(rb'(?<![A-Za-z0-9_])hf_[A-Za-z0-9]{34,}(?![A-Za-z0-9])')),
    ('stripe-live-key', re.compile(rb'(?<![A-Za-z0-9_])[rs]k_live_[0-9A-Za-z]{20,}')),
    ('jwt', re.compile(rb'(?<![A-Za-z0-9_-])eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}')),
    ('credential-in-url', re.compile(rb'\b[a-zA-Z][a-zA-Z0-9+.-]{1,20}://[^\s:/@]{1,64}:[^\s@/]{6,128}@[A-Za-z0-9.-]+')),
    ('credential-assignment', re.compile(
        rb'(?i)\b(?:password|passwd|api[_-]?key|secret[_-]?key|client[_-]?secret|access[_-]?token|auth[_-]?token)\b'
        rb'["\']?\s*[:=]\s*["\']?([^\s"\'<>${}]{12,})')),
]
PLACEHOLDER = re.compile(rb'(?i)(example|sample|changeme|change_me|your[_-]|placeholder|redacted|dummy|xxxx|\*\*\*|<|\$\{)')
CONTAINERS = ('.zip', '.docx', '.xlsx', '.pptx')
MAX_MEMBER = 50 * 1024 * 1024
MAX_DEPTH = 3  # e.g. archive.zip!report.docx!word/document.xml


def plausible(rule, match, group):
    """Reject prose look-alikes without allowlisting any credential prefix."""
    if rule in ('openai-or-anthropic-key', 'credential-assignment', 'credential-in-url'):
        value = group or match
        if PLACEHOLDER.search(value):
            return False
        if not re.search(rb'[0-9]', value) or not re.search(rb'[A-Za-z]', value):
            return False
    return True


def scan_bytes(label, data, findings):
    if b'\0' in data[:8000]:
        return
    for rule, rx in RULES:
        for m in rx.finditer(data):
            group = m.group(1) if rx.groups else None
            if not plausible(rule, m.group(0), group):
                continue
            line = data.count(b'\n', 0, m.start()) + 1
            fp = hashlib.sha256(rule.encode() + b'\0' + label.encode() + b'\0' + m.group(0)).hexdigest()[:16]
            findings.append((rule, label, line, fp))


def scan_container(label, data, findings, depth):
    """Scan a ZIP/Office container; nested containers are opened up to MAX_DEPTH."""
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        findings.append(('unreadable-container', label, 0, '-'))
        return 0
    scanned = 0
    for info in zf.infolist():
        if info.is_dir():
            continue
        inner = f'{label}!{info.filename}'
        if info.file_size > MAX_MEMBER:
            findings.append(('oversized-member-not-scanned', inner, 0, '-'))
            continue
        if info.flag_bits & 0x1:
            findings.append(('encrypted-member', inner, 0, '-'))
            continue
        member = zf.read(info)
        scanned += 1
        if info.filename.lower().endswith(CONTAINERS):
            if depth >= MAX_DEPTH:
                findings.append(('nested-container-too-deep', inner, 0, '-'))
            else:
                scanned += scan_container(inner, member, findings, depth + 1)
        else:
            scan_bytes(inner, member, findings)
    return scanned


def scan(idx):
    findings, scanned = [], 0
    for path in idx.paths():
        data = idx.read(path)
        scanned += 1
        if path.lower().endswith(CONTAINERS):
            scanned += scan_container(path, data, findings, 1)
        else:
            scan_bytes(path, data, findings)
    return findings, scanned


def run(root, data):
    exceptions = {}
    for n, cols in read_tsv(os.path.join(data, 'secret-scan-exceptions.tsv')):
        if len(cols) != 4 or not cols[3].strip() or len(cols[2]) != 16:
            raise SystemExit(f'secret-scan-exceptions.tsv:{n}: expected <rule>\\t<path>\\t<fingerprint16>\\t<reason>')
        exceptions[(cols[0], cols[1], cols[2])] = cols[3]
    idx = Index(root)
    findings, scanned = scan(idx)
    idx.close()
    seen = set()
    failures = []
    for rule, label, line, fp in findings:
        key = (rule, label, fp)
        if key in exceptions:
            seen.add(key)
            continue
        failures.append(f'{rule}: {label}:{line} fingerprint={fp} (value not shown)')
    failures += [f'unused secret-scan exception (remove it): {r} {p} {f}'
                 for (r, p, f) in sorted(set(exceptions) - seen)]
    summary = [f'files and archive members scanned: {scanned}', f'rules: {len(RULES)}',
               f'reviewed exceptions in use: {len(seen)}',
               'not inspected: PDF and image content']
    return failures, summary


def main(argv):
    root, data = parse_args(argv)
    failures, summary = run(root, data)
    return finish('secrets', failures, summary)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
