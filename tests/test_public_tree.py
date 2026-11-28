import json
import tempfile
import unittest
from pathlib import Path
from tools.check_public_tree import scan, ROOT, MANIFEST

class PublicTreeTests(unittest.TestCase):
    def test_release_tree(self):
        self.assertEqual(scan(ROOT)['issues'], [])
    def test_unlisted_and_secret_like_content(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p/'docs').mkdir()
            (p/MANIFEST).write_text(json.dumps({'files':[MANIFEST, 'readme.md']}), encoding='utf-8')
            (p/'readme.md').write_text('sample ' + 'a'*48, encoding='utf-8')
            (p/'unlisted.txt').write_text('sample', encoding='utf-8')
            r = scan(p)
            self.assertEqual(r['status'], 'review_required')
            self.assertEqual({x['issue'] for x in r['issues']}, {'long_hex', 'not_allowlisted'})
            self.assertFalse(r['anonymity_certified'])
