"""Large-file and archive guard.

- Any tracked file larger than MAX_BYTES fails unless it is an inventoried
  historical source file with the exact recorded SHA-256.
- Any tracked archive (ZIP, 7z, tar, gz, ...) fails unless it is an
  inventoried historical source artifact with the exact recorded SHA-256.
Archives are never extracted or executed.

Usage: python3 scripts/docs_integrity/check_files.py [--root DIR] [--data DIR]
"""
import hashlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gitdata import Index, finish, parse_args  # noqa: E402
from check_source_inventory import load_inventory  # noqa: E402

MAX_BYTES = 5 * 1024 * 1024
ARCHIVE_EXT = ('.zip', '.7z', '.rar', '.tar', '.gz', '.tgz', '.bz2', '.xz', '.zst',
               '.jar', '.war', '.whl', '.apk', '.iso', '.dmg', '.cab')


def run(root, data):
    inv = load_inventory(os.path.join(data, 'source-inventory.sha256'))
    idx = Index(root)
    failures = []
    archives = large = 0
    for path in idx.paths():
        blob = idx.read(path)
        digest = hashlib.sha256(blob).hexdigest()
        documented = path in inv and inv[path][0] == digest
        if path.lower().endswith(ARCHIVE_EXT):
            archives += 1
            if not documented:
                failures.append(f'archive not documented as a historical source artifact: {path}')
        if len(blob) > MAX_BYTES:
            large += 1
            if not documented:
                failures.append(f'file larger than {MAX_BYTES // (1024 * 1024)} MiB: {path} ({len(blob)} bytes)')
    idx.close()
    summary = [f'tracked files: {len(idx.oid)}', f'archives: {archives} (all must be inventoried)',
               f'files over {MAX_BYTES // (1024 * 1024)} MiB: {large}']
    return failures, summary


def main(argv):
    root, data = parse_args(argv)
    failures, summary = run(root, data)
    return finish('files', failures, summary)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
