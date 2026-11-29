#!/usr/bin/env python3
"""Prove that the security tests fail when a protection is removed.

Each mutation edits a throwaway copy of the candidate, never the working tree, and
runs the targeted tests there. It is proven only if those tests FAIL by assertion
(not by an import or setup error) and the same tests pass on an unmutated copy.
There is no switch in the candidate itself that disables a protection.

Exit 0: every mutation was detected. 1: a mutation survived. 2: BLOCKED_ENV.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
CANDIDATE = 'experiments/framework-spike/django-drf'
SERVICES = CANDIDATE + '/reference/services.py'
GUARDS = CANDIDATE + '/reference/migrations/0002_guards.py'
COPY = (CANDIDATE, 'experiments/framework-spike/shared', 'experiments/framework-spike/WP-M1-01.md',
        'scripts/dev/devenv.py', 'infra/local/synthetic.env.example')

NON_ATOMIC_FROM = """            document.review_revision = review.revision
            document.save(update_fields=['review_revision'])
            AuditEvent.objects.create(organization_ref=org_id, actor=user, action=CONFIRM,
                                      outcome=AuditEvent.SUCCESS, document_ref=document.pk,
                                      version_ref=version.label, review=review)
"""
NON_ATOMIC_TO = """            document.review_revision = review.revision
            document.save(update_fields=['review_revision'])
        AuditEvent.objects.create(organization_ref=org_id, actor=user, action=CONFIRM,
                                  outcome=AuditEvent.SUCCESS, document_ref=document.pk,
                                  version_ref=version.label, review=review)
"""

MUTATIONS = [
    ('M1 maker-checker removed', SERVICES,
     'if provenance.maker_user_id == user.pk or provenance.maker_person_id == account.person_id:', 'if False:',
     ['test_eo_08', 'test_eo_09']),
    ('M2 actor row lock removed', SERVICES,
     """            account = Account.objects.select_for_update().filter(user=user).first()
            document = Document""",
     """            account = Account.objects.filter(user=user).first()
            document = Document""",
     ['test_p0_facts_cannot_change_while_a_decision_is_open']),
    ('M3 review and audit not atomic', SERVICES, NON_ATOMIC_FROM, NON_ATOMIC_TO, ['test_eo_14']),
    ('M4 one-active-membership constraint dropped', GUARDS, '-- guards\n',
     '-- guards\nDROP INDEX one_active_membership_per_user;\n',
     ['test_p0_database_refuses_second_active_membership']),
    ('M5 effect-time membership check removed', SERVICES,
     'if not _has_active_membership(user, org_id):  # effect-time membership', 'if False:', ['test_eo_04']),
    ('M6 tenant filter removed', SERVICES,
     'Document.objects.select_for_update().filter(pk=document_id, organization_id=org_id)',
     'Document.objects.select_for_update().filter(pk=document_id)', ['test_eo_05']),
    ('M7 document row lock removed', SERVICES,
     'Document.objects.select_for_update().filter(pk=document_id, organization_id=org_id)',
     'Document.objects.filter(pk=document_id, organization_id=org_id)',
     ['test_p0_facts_cannot_change_while_a_decision_is_open']),
]


def copy_tree(destination):
    for relative in COPY:
        source, target = os.path.join(ROOT, relative), os.path.join(destination, relative)
        if os.path.isdir(source):
            shutil.copytree(source, target, ignore=shutil.ignore_patterns('__pycache__'))
        else:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copyfile(source, target)


def run(tree, tests):
    report_path = os.path.join(tree, 'report.json')
    done = subprocess.run([sys.executable, os.path.join(tree, CANDIDATE, 'run.py'), '--skip-migration-check',
                           '--json', report_path, '--only', *tests],
                          capture_output=True, text=True, timeout=600)
    report = {}
    if os.path.exists(report_path):
        with open(report_path, encoding='utf-8') as f:
            report = json.load(f)
    return done.returncode, report, done.stdout + done.stderr


def main():
    targeted = sorted({name for *_, tests in MUTATIONS for name in tests})
    with tempfile.TemporaryDirectory(prefix='wpm102-control-') as tree:
        copy_tree(tree)
        code, report, output = run(tree, targeted)
        if code == 2:
            print(output[-1500:])
            print('MUTATIONS: BLOCKED_ENV (exit 2). Nothing was proven.')
            return 2
        if code != 0:
            print(output[-4000:])
            print('MUTATIONS: FAILED, the unmutated control run did not pass (exit 1)')
            return 1
    print(f'CONTROL  unmutated copy: {len(targeted)} targeted tests PASS')
    survived = []
    for label, path, old, new, tests in MUTATIONS:
        with tempfile.TemporaryDirectory(prefix='wpm102-mutant-') as tree:
            copy_tree(tree)
            target = os.path.join(tree, path)
            with open(target, encoding='utf-8') as f:
                source = f.read()
            if source.count(old) != 1:
                survived.append(label)
                print(f'INVALID  {label}: the protected text matched {source.count(old)} times')
                continue
            with open(target, 'w', encoding='utf-8', newline='\n') as f:
                f.write(source.replace(old, new))
            code, report, output = run(tree, tests)
        results = {name: report.get('tests', {}).get(name, {}) for name in tests}
        detected = code == 1 and all(r.get('result') == 'FAIL' for r in results.values())
        print(f'{"DETECTED" if detected else "SURVIVED"} {label} (exit {code})')
        for name, r in results.items():
            print(f'         {name}: {r.get("result", "NO RESULT")} {r.get("detail", "")}')
        if not detected:
            survived.append(label)
            print(output[-3000:])
    if survived:
        print(f'MUTATIONS: FAILED, not detected: {survived} (exit 1)')
        return 1
    print(f'MUTATIONS: all {len(MUTATIONS)} detected; working tree untouched (exit 0)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
