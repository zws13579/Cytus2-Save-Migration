import io
import json
import tempfile
import unittest
from unittest.mock import patch
import zipfile
from pathlib import Path
from tools.check_public_tree import scan, ROOT, MANIFEST, load_manifest
from tools.public_summary import project
from tools.build_public_bundle import bundle_bytes, build


class PublicSummaryTests(unittest.TestCase):
    def setUp(self):
        self.report = json.loads((ROOT/'schemas/example-report.json').read_text(encoding='utf-8'))

    def test_default_excludes_environment(self):
        self.report['source']['os_major'] = '99'
        result = project(self.report)
        self.assertEqual(set(result), {'summary_version', 'overall_status', 'checks', 'independent_verification', 'manual_review_required'})
        self.assertNotIn('os_major', json.dumps(result))
        self.assertNotIn('same_device', result)

    def test_notes_are_not_copied(self):
        self.report['checks']['backup']['note'] = 'private sample ' + 'a'*48
        result = project(self.report)
        self.assertNotIn('private sample', json.dumps(result))
        self.assertTrue(all(set(c)=={'status','evidence'} for c in result['checks'].values()))

    def test_explicit_platform_opt_in(self):
        result = project(self.report, include_route=True)
        self.assertEqual(result['route']['source'], self.report['source']['platform'])
        self.assertNotIn('version', result['route'])

    def test_observed_becomes_reported(self):
        self.report['checks']['backup'].update(status='pass', evidence='observed')
        self.assertEqual(project(self.report)['checks']['backup']['evidence'], 'reported')
        self.assertFalse(project(self.report)['independent_verification'])

    def test_invalid_success_rejected(self):
        self.report['overall_status'] = 'pass'
        with self.assertRaises(ValueError):
            project(self.report)

    def test_missing_pass_note_rejected(self):
        self.report['checks']['backup'].update(status='pass', evidence='observed', note='')
        with self.assertRaises(ValueError):
            project(self.report)


class BundleTests(unittest.TestCase):
    def make_tree(self, root, files):
        (root/'docs').mkdir()
        (root/MANIFEST).write_text(json.dumps({'files': files}), encoding='utf-8')

    def test_manifest_unsafe_paths(self):
        for name in ('../escape.md', '/absolute.md', 'docs/../x', 'docs\\x', '.git/config', 'a//b', 'a:stream', '__pycache__/x'):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as d:
                root=Path(d)
                self.make_tree(root,[MANIFEST,name])
                self.assertEqual(scan(root)['issues'][0]['issue'],'invalid_manifest')

    def test_nonportable_manifest_paths(self):
        for name in ('file.', 'NUL.txt', 'docs/AUX', 'has space.md', '.Git/config', 'a?/b'):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as d:
                root=Path(d)
                self.make_tree(root,[MANIFEST,name])
                self.assertEqual(scan(root)['issues'][0]['issue'],'invalid_manifest')

    def test_manifest_directory_aliases(self):
        for paths in (['A/x.md','a/y.md'], ['dir','dir/x.md']):
            with self.subTest(paths=paths), tempfile.TemporaryDirectory() as d:
                root=Path(d)
                self.make_tree(root,[MANIFEST,*paths])
                self.assertEqual(scan(root)['issues'][0]['issue'],'invalid_manifest')

    def test_bundle_rechecks_actual_payload(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            self.make_tree(root,[MANIFEST,'readme.md'])
            (root/'readme.md').write_text('changed ' + 'a'*48, encoding='utf-8')
            # Emulate an earlier successful scan followed by a changed file.
            with patch('tools.build_public_bundle.scan', return_value={'issues': []}):
                with self.assertRaisesRegex(ValueError,'publication content'):
                    bundle_bytes(root)

    def test_bundle_rechecks_actual_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            self.make_tree(root,[MANIFEST,'readme.md'])
            (root/'readme.md').write_text('sample',encoding='utf-8')
            with patch('tools.build_public_bundle.load_manifest',return_value=[MANIFEST]):
                with self.assertRaisesRegex(ValueError,'manifest changed'):
                    bundle_bytes(root)

    def test_manifest_case_collision(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            self.make_tree(root,[MANIFEST,'A.md','a.md'])
            self.assertEqual(scan(root)['issues'][0]['issue'],'invalid_manifest')

    def test_bundle_deterministic_and_allowlisted(self):
        payload=bundle_bytes(ROOT)
        self.assertEqual(payload,bundle_bytes(ROOT))
        with zipfile.ZipFile(io.BytesIO(payload)) as z:
            self.assertEqual(z.namelist(),load_manifest(ROOT))
            self.assertIsNone(z.testzip())
            self.assertTrue(all(i.date_time==(2000,1,1,0,0,0) for i in z.infolist()))

    def test_bundle_blocks_unlisted_files(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            self.make_tree(root,[MANIFEST])
            (root/'extra.txt').write_text('not reviewed')
            with self.assertRaises(ValueError):
                bundle_bytes(root)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            output=Path(d)/'bundle.zip'
            output.write_bytes(b'keep')
            with self.assertRaises(FileExistsError):
                build(ROOT,output)
            self.assertEqual(output.read_bytes(),b'keep')

    def test_no_output_inside_tree(self):
        with self.assertRaises(ValueError):
            build(ROOT, ROOT/'new.zip')
