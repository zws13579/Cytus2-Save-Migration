import itertools
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from tools.plan import plan
from tools.audit_save import audit, structure

SYNTHETIC = b'\x01\x00\x00\x00' + bytes(16+32+256)
ROOT = Path(__file__).resolve().parents[1]

class PreviewTests(unittest.TestCase):
    def test_all_routes(self):
        m = json.loads((ROOT/'compatibility.json').read_text(encoding='utf-8'))
        pairs = {(r['source'],r['target']) for r in m['routes']}
        self.assertEqual(pairs, set(itertools.product(m['platforms'],repeat=2)))
        self.assertEqual(len(m['routes']),16)
        self.assertTrue(all(not r['adapter_available'] for r in m['routes']))
    def test_history_not_capability(self):
        r=plan('android_play','ios_appstore',target_version='99.0.1')
        self.assertEqual(r['route']['status'],'unverified')
        self.assertEqual(r['manual_import'],'blocked_no_public_adapter')
        self.assertEqual(r['target_version_status'],'unknown')
    def test_chain(self):
        self.assertEqual(plan('android_taptap','ios_appstore')['historical_chain'],[])
    def test_reverse(self):
        self.assertEqual(plan('ios_appstore','android_play')['route']['status'],'unverified')
    def test_version_mismatch(self):
        self.assertEqual(plan('android_play','ios_appstore',target_version='9.9.9')['target_version_status'],'unknown')
    def test_unknown(self):
        with self.assertRaises(ValueError): plan('bogus','android_play')
    def test_structure(self):
        self.assertTrue(structure(SYNTHETIC)['matches_observed_outer_layout'])
        self.assertFalse(structure(SYNTHETIC[:-1])['matches_observed_outer_layout'])
        self.assertEqual(structure(SYNTHETIC)['cryptographic_verification'],'not_performed')
    def test_archive(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fake.zip'
            with zipfile.ZipFile(p,'w') as z:
                z.writestr('save_data_00',SYNTHETIC)
                z.writestr('SaveBackups/99.0.1',SYNTHETIC)
            before=p.read_bytes()
            r=audit(p)
            self.assertTrue(r['main_backup_equal'])
            self.assertTrue(r['zip_crc_pass'])
            self.assertEqual(p.read_bytes(),before)
    def test_different_backup(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fake.zip'
            with zipfile.ZipFile(p,'w') as z:
                z.writestr('save_data_00',SYNTHETIC)
                z.writestr('SaveBackups/99.0.1',SYNTHETIC[:-1]+b'\x01')
            self.assertFalse(audit(p)['main_backup_equal'])
    def test_audit_wrong_backup_container(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fake.zip'
            with zipfile.ZipFile(p,'w') as z:
                z.writestr('a/save_data_00',SYNTHETIC)
                z.writestr('b/SaveBackups/99.0.1',SYNTHETIC)
            with self.assertRaises(ValueError): audit(p)

    def test_audit_normalized_collision(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fake.zip'
            with zipfile.ZipFile(p,'w') as z:
                z.writestr('a/save_data_00',SYNTHETIC)
                z.writestr('A/save_data_00',SYNTHETIC)
            with self.assertRaises(ValueError): audit(p)

    def test_audit_invalid_member_path(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fake.zip'
            with zipfile.ZipFile(p,'w') as z:
                z.writestr('.',SYNTHETIC)
            with self.assertRaises(ValueError): audit(p)

    def test_audit_damaged_zip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fake.zip';p.write_bytes(b'PKbroken')
            with self.assertRaises(ValueError): audit(p)

    def test_no_candidates(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fake.zip'
            with zipfile.ZipFile(p,'w') as z: z.writestr('other.txt','example')
            self.assertEqual(audit(p)['files'],[])
            self.assertIsNone(audit(p)['main_backup_equal'])

if __name__ == '__main__': unittest.main()
