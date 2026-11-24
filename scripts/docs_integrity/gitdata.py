"""Shared helpers for documentation integrity checks.

All checks read tracked paths and blob bytes from the Git index, never from
the working tree, so results do not depend on local line-ending conversion.
Standard library only. Nothing in the repository is executed or modified.
"""
import os
import posixpath
import subprocess
import sys

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'baseline')


def repo_root(start='.'):
    out = subprocess.run(['git', '-C', start, 'rev-parse', '--show-toplevel'],
                         capture_output=True, check=True, text=True)
    return out.stdout.strip()


class Index:
    """Tracked blobs of a repository, read through `git cat-file --batch`."""

    def __init__(self, root):
        self.root = root
        raw = subprocess.run(['git', '-C', root, 'ls-files', '-s', '-z'],
                             capture_output=True, check=True).stdout
        self.oid = {}
        self.mode = {}
        for rec in raw.decode('utf-8').split('\0'):
            if not rec:
                continue
            meta, path = rec.split('\t', 1)
            mode, oid, _stage = meta.split()
            if mode in ('100644', '100755'):
                self.oid[path] = oid
                self.mode[path] = mode
        self._proc = None
        dirs = set()
        for p in self.oid:
            d = posixpath.dirname(p)
            while d and d not in dirs:
                dirs.add(d)
                d = posixpath.dirname(d)
        self.dirs = dirs

    def paths(self):
        return sorted(self.oid)

    def read(self, path):
        if self._proc is None:
            self._proc = subprocess.Popen(['git', '-C', self.root, 'cat-file', '--batch'],
                                          stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self._proc.stdin.write(self.oid[path].encode('ascii') + b'\n')
        self._proc.stdin.flush()
        header = self._proc.stdout.readline().split()
        if len(header) != 3 or header[1] != b'blob':
            raise RuntimeError(f'cannot read blob for {path}: {header!r}')
        size = int(header[2])
        data = self._proc.stdout.read(size)
        self._proc.stdout.read(1)
        return data

    def close(self):
        if self._proc is not None:
            self._proc.stdin.close()
            self._proc.wait()
            self._proc.stdout.close()
            self._proc = None


def read_tsv(path):
    """Rows of a tab-separated data file, skipping blank lines and # comments."""
    rows = []
    with open(path, encoding='utf-8') as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip('\n').rstrip('\r')
            if not line.strip() or line.lstrip().startswith('#'):
                continue
            rows.append((n, line.split('\t')))
    return rows


def finish(name, failures, summary):
    for line in summary:
        print(line)
    if failures:
        print(f'\n{name}: FAILED ({len(failures)} problem(s))')
        for f in failures:
            print(f'  - {f}')
        return 1
    print(f'\n{name}: OK')
    return 0


def parse_args(argv):
    """Optional `--root <repo>` and `--data <dir>` arguments (used by tests)."""
    root, data = None, DATA_DIR
    it = iter(argv)
    for a in it:
        if a == '--root':
            root = next(it)
        elif a == '--data':
            data = next(it)
        else:
            sys.exit(f'unknown argument: {a}')
    return (root or repo_root()), data
