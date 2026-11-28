"""Self-tests for the documentation integrity checks.

Each test builds a throwaway Git repository in a temporary directory, stages
fixture files (no commits needed) and runs a check against it. Credential-like
fixtures are assembled at runtime so this file contains no credential literal.

Run: python3 -m unittest discover -s scripts/docs_integrity/tests -v
"""
import hashlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import check_embedded_manifests  # noqa: E402
import check_files  # noqa: E402
import check_links  # noqa: E402
import check_secrets  # noqa: E402
import check_source_inventory  # noqa: E402
import check_source_pins  # noqa: E402

SRC = 'docs/04-ai-architecture/source-package/'
ATTRS = f'/{SRC}** -text\n*.zip binary\n'


def sha(b):
    return hashlib.sha256(b).hexdigest()


class Repo:
    def __init__(self, files):
        self.dir = tempfile.mkdtemp(prefix='docs-integrity-repo-')
        self.data = tempfile.mkdtemp(prefix='docs-integrity-data-')
        self.git('init', '-q')
        self.git('config', 'core.autocrlf', 'false')
        self.files = dict(files)
        for path, content in self.files.items():
            self.write(path, content)
        self.git('add', '-A')
        for name in ('known-broken-links.tsv', 'embedded-manifests.tsv', 'secret-scan-exceptions.tsv'):
            self.data_file(name, '')
        self.data_file('source-inventory.sha256', ''.join(
            f'{sha(c)}  {len(c)}  {p}\n' for p, c in self.files.items() if p.startswith(SRC)))

    def git(self, *a):
        subprocess.run(['git', '-C', self.dir, *a], check=True, capture_output=True)

    def write(self, path, content):
        full = os.path.join(self.dir, *path.split('/'))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, 'wb') as f:
            f.write(content)

    def stage(self, path, content):
        self.write(path, content)
        self.git('add', '--', path)

    def data_file(self, name, text):
        with open(os.path.join(self.data, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)

    def run(self, module):
        return module.run(self.dir, self.data)

    def cleanup(self):
        shutil.rmtree(self.dir, ignore_errors=True)
        shutil.rmtree(self.data, ignore_errors=True)


class Base(unittest.TestCase):
    def make(self, files):
        r = Repo(files)
        self.addCleanup(r.cleanup)
        return r


class SourceInventoryTests(Base):
    FILES = {'.gitattributes': ATTRS.encode(), SRC + 'a.md': b'original\r\n', SRC + 'b.csv': b'x,y\n'}

    def test_unchanged_sources_pass(self):
        failures, _ = self.make(self.FILES).run(check_source_inventory)
        self.assertEqual(failures, [])

    def test_modified_source_fails(self):
        r = self.make(self.FILES)
        r.stage(SRC + 'a.md', b'edited\r\n')
        failures, _ = r.run(check_source_inventory)
        self.assertTrue(any('changed' in f and 'a.md' in f for f in failures), failures)

    def test_missing_source_fails(self):
        r = self.make(self.FILES)
        r.git('rm', '-q', '--cached', '--', SRC + 'b.csv')
        failures, _ = r.run(check_source_inventory)
        self.assertTrue(any('missing' in f for f in failures), failures)

    def test_unlisted_file_in_protected_tree_fails(self):
        r = self.make(self.FILES)
        r.stage(SRC + 'new.md', b'added later\n')
        failures, _ = r.run(check_source_inventory)
        self.assertTrue(any('unlisted' in f for f in failures), failures)

    def test_missing_gitattributes_protection_fails(self):
        files = dict(self.FILES)
        files['.gitattributes'] = b'*.zip binary\n'
        failures, _ = self.make(files).run(check_source_inventory)
        self.assertTrue(any('.gitattributes' in f for f in failures), failures)


class LinkTests(Base):
    FILES = {
        'docs/README.md': b'[ok](guide.md) [dir](sub/) [web](https://example.org) [anchor](#x)\n',
        'docs/guide.md': b'[up](README.md)\n',
        'docs/sub/x.md': b'x\n',
        'docs/legacy.md': b'[gone](missing.png) and again [gone](missing.png)\n',
    }
    BASE = 'docs/legacy.md\tmissing.png\t2\tknown legacy image\n'

    def test_baselined_links_pass(self):
        r = self.make(self.FILES)
        r.data_file('known-broken-links.tsv', self.BASE)
        failures, _ = r.run(check_links)
        self.assertEqual(failures, [])

    def test_new_broken_link_fails(self):
        r = self.make(self.FILES)
        r.data_file('known-broken-links.tsv', self.BASE)
        r.stage('docs/guide.md', b'[up](README.md) [bad](nowhere.md)\n')
        failures, _ = r.run(check_links)
        self.assertTrue(any('new broken link' in f and 'nowhere.md' in f for f in failures), failures)

    def test_occurrence_count_change_fails(self):
        r = self.make(self.FILES)
        r.data_file('known-broken-links.tsv', 'docs/legacy.md\tmissing.png\t1\tknown legacy image\n')
        failures, _ = r.run(check_links)
        self.assertTrue(any('count changed' in f for f in failures), failures)

    def test_stale_baseline_entry_fails(self):
        r = self.make(self.FILES)
        r.data_file('known-broken-links.tsv', self.BASE + 'docs/guide.md\told.md\t1\tfixed already\n')
        failures, _ = r.run(check_links)
        self.assertTrue(any('no longer' in f for f in failures), failures)


class EmbeddedManifestTests(Base):
    def files(self, recorded_hash=None):
        body = b'hello\n'
        h = recorded_hash or sha(body)
        return {
            SRC + 'pkg/file.txt': body,
            SRC + 'pkg/SHA256SUMS.txt': f'{h}  file.txt\n{"0" * 64}  not_stored.zip\n'.encode(),
        }

    CFG = f'verify\t{SRC}pkg/SHA256SUMS.txt\t{SRC}pkg\t1\tfixture\n'

    def test_present_entries_verify_and_absent_are_outside_coverage(self):
        r = self.make(self.files())
        r.data_file('embedded-manifests.tsv', self.CFG)
        failures, summary = r.run(check_embedded_manifests)
        self.assertEqual(failures, [])
        self.assertTrue(any('outside_coverage=1' in s for s in summary), summary)

    def test_hash_mismatch_fails(self):
        r = self.make(self.files(recorded_hash='f' * 64))
        r.data_file('embedded-manifests.tsv', self.CFG)
        failures, _ = r.run(check_embedded_manifests)
        self.assertTrue(any('mismatch' in f for f in failures), failures)

    def test_unconfigured_manifest_fails(self):
        r = self.make(self.files())
        failures, _ = r.run(check_embedded_manifests)
        self.assertTrue(any('not configured' in f for f in failures), failures)


class SecretTests(Base):
    TOKEN = 'gh' + 'p_' + 'A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8'

    def test_token_detected_without_printing_value(self):
        r = self.make({'docs/a.md': f'config: {self.TOKEN}\n'.encode()})
        failures, _ = r.run(check_secrets)
        self.assertTrue(any(f.startswith('github-token: docs/a.md:1') for f in failures), failures)
        self.assertFalse(any(self.TOKEN in f for f in failures))

    def test_token_inside_zip_detected(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w') as z:
            z.writestr('inner/notes.txt', f'key {self.TOKEN}\n')
        r = self.make({'docs/a.zip': buf.getvalue()})
        failures, _ = r.run(check_secrets)
        self.assertTrue(any('docs/a.zip!inner/notes.txt' in f for f in failures), failures)

    def test_token_inside_docx_nested_in_zip_detected(self):
        docx = io.BytesIO()
        with zipfile.ZipFile(docx, 'w') as z:
            z.writestr('word/document.xml', f'<w:t>{self.TOKEN}</w:t>')
        outer = io.BytesIO()
        with zipfile.ZipFile(outer, 'w') as z:
            z.writestr('pkg/report.docx', docx.getvalue())
        r = self.make({'docs/pkg.zip': outer.getvalue()})
        failures, _ = r.run(check_secrets)
        self.assertTrue(any('docs/pkg.zip!pkg/report.docx!word/document.xml' in f for f in failures), failures)

    def test_prose_lookalike_not_flagged(self):
        prose = 'Assess each ri' + 'sk-based-review-and-mitigation-of-supplier-claims here.\n'
        r = self.make({'docs/a.md': prose.encode()})
        failures, _ = r.run(check_secrets)
        self.assertEqual(failures, [])

    def test_exact_exception_suppresses_and_unused_exception_fails(self):
        r = self.make({'docs/a.md': f'config: {self.TOKEN}\n'.encode()})
        failures, _ = r.run(check_secrets)
        fp = failures[0].split('fingerprint=')[1].split()[0]
        r.data_file('secret-scan-exceptions.tsv', f'github-token\tdocs/a.md\t{fp}\treviewed fixture\n')
        self.assertEqual(r.run(check_secrets)[0], [])
        r.data_file('secret-scan-exceptions.tsv', f'github-token\tdocs/b.md\t{fp}\tstale\n')
        failures, _ = r.run(check_secrets)
        self.assertTrue(any('unused secret-scan exception' in f for f in failures), failures)


class FileGuardTests(Base):
    def test_inventoried_archive_passes_and_new_archive_fails(self):
        files = {'.gitattributes': ATTRS.encode(), SRC + 'orig.zip': b'PK\x05\x06' + b'\0' * 18}
        r = self.make(files)
        self.assertEqual(r.run(check_files)[0], [])
        r.stage('docs/new.zip', b'PK\x05\x06' + b'\0' * 18)
        failures, _ = r.run(check_files)
        self.assertTrue(any('archive not documented' in f and 'docs/new.zip' in f for f in failures), failures)

    def test_large_file_fails(self):
        r = self.make({'docs/big.bin': b'\0' * (check_files.MAX_BYTES + 1)})
        failures, _ = r.run(check_files)
        self.assertTrue(any('larger than' in f for f in failures), failures)


class SourcePinTests(Base):
    MAN = b'path,sha256\nREADME.md,0\n'
    ZIP = 'Stage_v0.1.zip'
    ZIP_SHA = 'ab' * 32
    DEC_PINS = ('D-1,docs/arch/DEC.csv,id,status,ACCEPTED,,complete\n'
                'D-1,docs/arch/DEC.csv,id,status,RECOMMENDED,,complete\n'
                'D-2,docs/arch/DEC.csv,id,status,RECOMMENDED,,complete\n')
    GATE_PIN = 'GATE-FW,docs/arch/GATES.md,,,OPEN,**framework selection OPEN**,selected\n'

    def files(self, register=None, decisions=None, decision_pins=None):
        pin_dir = check_source_pins.PIN_DIR
        if register is None:
            register = f'zip,sha256\n{self.ZIP},{self.ZIP_SHA}\n'.encode()
        if decisions is None:
            decisions = b'id,status\nD-1,ACCEPTED\nD-1,RECOMMENDED\nD-2,RECOMMENDED\n'
        if decision_pins is None:
            decision_pins = self.DEC_PINS + self.GATE_PIN
        head = ('key,title,version,repo_path,manifest_path,manifest_sha256,upstream_zip,'
                'upstream_zip_sha256,zip_registers,import_merge,status_source,status_as_recorded\n')
        rows = ''.join(
            f'{k},T,v0.1,docs/arch/S1,docs/arch/S1/FILE_MANIFEST_SHA256.csv,{sha(self.MAN)},'
            f'{self.ZIP},{self.ZIP_SHA},docs/arch/REG.csv,abc,docs/arch/INDEX.md,**PREPARED**\n'
            for k in check_source_pins.REQUIRED_KEYS)
        dec_head = 'decision_id,source_path,id_field,status_field,status_as_recorded,evidence,coverage\n'
        return {
            'docs/arch/S1/FILE_MANIFEST_SHA256.csv': self.MAN,
            'docs/arch/REG.csv': register,
            'docs/arch/INDEX.md': b'| S1 | **PREPARED** |\n',
            'docs/arch/DEC.csv': decisions,
            'docs/arch/GATES.md': b'- **framework selection OPEN** until spikes.\n',
            pin_dir + 'SOURCE_PINS.csv': (head + rows).encode(),
            pin_dir + 'DECISION_STATUS_PINS.csv': (dec_head + decision_pins).encode(),
        }

    def fails_with(self, r, text):
        failures, _ = r.run(check_source_pins)
        self.assertTrue(any(text in f for f in failures), failures)

    def test_consistent_pins_pass_including_duplicate_source_ids(self):
        failures, summary = self.make(self.files()).run(check_source_pins)
        self.assertEqual(failures, [])
        self.assertTrue(any('duplicated source IDs pinned as recorded: 1' in s for s in summary), summary)

    def test_manifest_hash_mismatch_fails(self):
        r = self.make(self.files())
        r.stage('docs/arch/S1/FILE_MANIFEST_SHA256.csv', b'changed\n')
        self.fails_with(r, 'manifest SHA-256 differs from pin')

    def test_status_change_in_source_fails(self):
        r = self.make(self.files())
        r.stage('docs/arch/DEC.csv', b'id,status\nD-1,ACCEPTED\nD-1,RECOMMENDED\nD-2,ACCEPTED\n')
        self.fails_with(r, "D-2: status ['RECOMMENDED'] differs from source ['ACCEPTED']")

    def test_collapsed_duplicate_fails(self):
        pins = ('D-1,docs/arch/DEC.csv,id,status,ACCEPTED,,complete\n'
                'D-2,docs/arch/DEC.csv,id,status,RECOMMENDED,,complete\n')
        self.fails_with(self.make(self.files(decision_pins=pins)), 'D-1: status')

    def test_missing_and_unpinned_decisions_fail(self):
        r = self.make(self.files(decisions=b'id,status\nD-1,ACCEPTED\nD-1,RECOMMENDED\nD-3,RECOMMENDED\n'))
        failures, _ = r.run(check_source_pins)
        self.assertTrue(any('D-2: pinned decision not found' in f for f in failures), failures)
        self.assertTrue(any('D-3: present in docs/arch/DEC.csv but not pinned' in f for f in failures), failures)

    def test_missing_source_file_fails(self):
        r = self.make(self.files())
        r.git('rm', '-q', '--cached', 'docs/arch/GATES.md')
        self.fails_with(r, 'GATE-FW: status source not tracked')

    def test_conflicting_zip_register_fails(self):
        reg = f'zip,sha256\n{self.ZIP},{self.ZIP_SHA}\n{self.ZIP},{"cd" * 32}\n'.encode()
        self.fails_with(self.make(self.files(register=reg)), f'conflicting SHA-256 for {self.ZIP}')

    def test_uncorroborated_zip_hash_fails(self):
        reg = f'zip,sha256\nOther_{self.ZIP},{self.ZIP_SHA}\n'.encode()
        self.fails_with(self.make(self.files(register=reg)), 'does not record')

    def test_evidence_only_pin_cannot_record_approval(self):
        pins = self.DEC_PINS + self.GATE_PIN.replace(',OPEN,', ',ACCEPTED,')
        self.fails_with(self.make(self.files(decision_pins=pins)), 'may not record an approving status')

    def test_required_key_missing_fails(self):
        files = self.files()
        path = check_source_pins.SOURCE_PINS
        kept = [ln for ln in files[path].split(b'\n') if not ln.startswith(b's06,')]
        files[path] = b'\n'.join(kept)
        self.fails_with(self.make(files), 'required source key not pinned: s06')


if __name__ == '__main__':
    unittest.main()
