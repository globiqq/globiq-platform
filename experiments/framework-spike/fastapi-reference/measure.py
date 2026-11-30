#!/usr/bin/env python3
"""Size measurements of both framework candidates, counted the same way. Facts only, no ranking.

A code line is a line of a .py file that is not blank and not only a comment.
Docstrings count. The Django candidate is read, never changed.
"""
import glob
import os
import re

SPIKE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANDIDATES = {
    'Django/DRF': ('django-drf', {
        'application': ['candidate/*.py', 'reference/*.py'],
        'migrations': ['reference/migrations/*.py'],
        'tests and support': ['tests/*.py'],
        'runner and mutation tooling': ['run.py', 'mutations.py']}),
    'FastAPI': ('fastapi-reference', {
        'application': ['reference_app/*.py'],
        'migrations': ['migrations/*.py', 'migrations/versions/*.py'],
        'tests and support': ['tests/*.py'],
        'runner and mutation tooling': ['run.py', 'mutations.py']}),
}


def code_lines(path):
    with open(path, encoding='utf-8') as f:
        return sum(1 for line in f if line.strip() and not line.strip().startswith('#'))


def packages(folder):
    """Packages installed on Linux (Windows-only pins excluded)."""
    with open(os.path.join(SPIKE, folder, 'requirements.lock'), encoding='utf-8') as f:
        pins = re.findall(r'^([A-Za-z0-9_.-]+)==\S+(.*)$', f.read(), re.M)
    return len([name for name, rest in pins if 'win32' not in rest])


def measure():
    table = {}
    for candidate, (folder, groups) in CANDIDATES.items():
        row = {group: sum(code_lines(p) for pattern in patterns
                          for p in glob.glob(os.path.join(SPIKE, folder, pattern)))
               for group, patterns in groups.items()}
        row['packages installed on Linux'] = packages(folder)
        table[candidate] = row
    return table


if __name__ == '__main__':
    result = measure()
    print('| Measure | ' + ' | '.join(result) + ' |')
    print('| --- |' + ' --- |' * len(result))
    for measure_name in next(iter(result.values())):
        print(f'| {measure_name} | ' + ' | '.join(str(row[measure_name]) for row in result.values()) + ' |')
