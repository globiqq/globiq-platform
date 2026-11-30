#!/usr/bin/env python3
"""Prove that the security tests fail when a protection is removed.

Each mutation edits a throwaway copy of the candidate, never the working tree, and
runs the targeted tests there. It is proven only if those tests FAIL by assertion
(not by an import or setup error) and the same tests pass on an unmutated copy.
There is no switch in the candidate itself that disables a protection.

M1 to M7 remove the same protections as the Django candidate's seven mutations.
M8 and M9 are additional, for handwritten code Django provides itself.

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
CANDIDATE = 'experiments/framework-spike/fastapi-reference'
SERVICES = CANDIDATE + '/reference_app/services.py'
GUARDS = CANDIDATE + '/migrations/versions/0002_guards.py'
API = CANDIDATE + '/reference_app/api.py'
SECURITY = CANDIDATE + '/reference_app/security.py'
COPY = (CANDIDATE, 'experiments/framework-spike/shared', 'experiments/framework-spike/WP-M1-01.md',
        'scripts/dev/devenv.py', 'infra/local/synthetic.env.example')

ACCOUNT_LOCK = """select(Account).where(Account.user_id == user_id).with_for_update())
            document = db.scalar("""
ACCOUNT_UNLOCKED = """select(Account).where(Account.user_id == user_id))
            document = db.scalar("""
AUDIT_FROM = """            db.add(AuditEvent(organization_ref=org_id, actor_id=user_id, action=CONFIRM, outcome=SUCCESS,
                              document_ref=document.id, version_ref=version.label, review_id=review.id))
"""
AUDIT_TO = """        with sessions.begin() as db:
            db.add(AuditEvent(organization_ref=org_id, actor_id=user_id, action=CONFIRM, outcome=SUCCESS,
                              document_ref=document.id, version_ref=version.label, review_id=review.id))
"""
DOCUMENT_QUERY = """                                 .where(Document.id == document_id, Document.organization_id == org_id)
                                 .with_for_update())
"""
ANY_TENANT = """                                 .where(Document.id == document_id)
                                 .with_for_update())
"""
DOCUMENT_UNLOCKED = """                                 .where(Document.id == document_id, Document.organization_id == org_id))
"""
OPEN_DECISION = 'test_p0_facts_cannot_change_while_a_decision_is_open'

MUTATIONS = [
    ('M1 maker-checker removed', SERVICES,
     'if provenance.maker_user_id == user_id or provenance.maker_person_id == account.person_id:', 'if False:',
     ['test_eo_08', 'test_eo_09']),
    ('M2 actor row lock removed', SERVICES, ACCOUNT_LOCK, ACCOUNT_UNLOCKED, [OPEN_DECISION]),
    ('M3 review and audit not atomic', SERVICES, AUDIT_FROM, AUDIT_TO, ['test_eo_14']),
    ('M4 one-active-membership constraint dropped', GUARDS, '    # guards installed\n',
     "    op.execute('DROP INDEX one_active_membership_per_user')\n",
     ['test_p0_database_refuses_second_active_membership']),
    ('M5 effect-time membership check removed', SERVICES,
     'if not _has_active_membership(db, user_id, org_id):  # effect-time membership', 'if False:', ['test_eo_04']),
    ('M6 tenant filter removed', SERVICES, DOCUMENT_QUERY, ANY_TENANT, ['test_eo_05']),
    ('M7 document row lock removed', SERVICES, DOCUMENT_QUERY, DOCUMENT_UNLOCKED, [OPEN_DECISION]),
    ('M8 CSRF check removed', API,
     'if not security.csrf_matches(token, request.headers.get(security.CSRF_HEADER)):', 'if False:',
     ['test_p0_csrf_is_required', 'test_fx_csrf_token_of_another_session_is_refused']),
    ('M9 session expiry check removed', SECURITY, ', LoginSession.expires_at > func.now()))', '))',
     ['test_fx_expired_session_is_refused']),
]


def copy_tree(destination):
    for relative in COPY:
        source, target = os.path.join(ROOT, relative), os.path.join(destination, relative)
        if os.path.isdir(source):
            shutil.copytree(source, target, ignore=shutil.ignore_patterns('__pycache__'))
        else:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copyfile(source, target)


def mutate(tree, path, old, new):
    """Apply one edit in the copy. Returns how often the protected text matched; it must be exactly once."""
    target = os.path.join(tree, path)
    with open(target, encoding='utf-8') as f:
        source = f.read()
    matches = source.count(old)
    if matches == 1:
        changed = source.replace(old, new)
        compile(changed, target, 'exec')          # a mutant that does not compile proves nothing
        with open(target, 'w', encoding='utf-8', newline='\n') as f:
            f.write(changed)
    return matches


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
    with tempfile.TemporaryDirectory(prefix='wpm103-control-') as tree:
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
        with tempfile.TemporaryDirectory(prefix='wpm103-mutant-') as tree:
            copy_tree(tree)
            matches = mutate(tree, path, old, new)
            if matches != 1:
                survived.append(label)
                print(f'INVALID  {label}: the protected text matched {matches} times')
                continue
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
