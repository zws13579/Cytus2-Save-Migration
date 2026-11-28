import copy
import json
from pathlib import Path
import struct
import tempfile
import unittest
from tools.prepare_backups import prepare
from tools.review_bson import parse,review
from tools.validate_report import validate
from tools.verify_signature import verify

ROOT=Path(__file__).resolve().parents[1]


def document(*fields):
    body=b''.join(bytes([t])+k.encode()+b'\0'+v for t,k,v in fields)
    return struct.pack('<i',len(body)+5)+body+b'\0'


class BackupTests(unittest.TestCase):
    def test_verified_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d); a=d/'a'; b=d/'b'; a.write_bytes(b'source'); b.write_bytes(b'target'); out=d/'new'
            self.assertEqual(prepare(a,b,out)['status'],'copies_verified')
            self.assertEqual((out/'source.bak').read_bytes(),b'source')
            self.assertEqual((out/'target.bak').read_bytes(),b'target')
            self.assertFalse(json.loads((out/'manifest.local.json').read_text())['recovery_tested'])
            self.assertRaises(FileExistsError,prepare,a,b,out)
            self.assertEqual(a.read_bytes(),b'source'); self.assertEqual(b.read_bytes(),b'target')
    def test_same_input(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d); a=d/'a'; a.write_bytes(b'x'); self.assertRaises(ValueError,prepare,a,a,d/'out'); self.assertFalse((d/'out').exists())
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d); a=d/'a'; b=d/'b'; a.touch(); b.write_bytes(b'x'); self.assertRaises(ValueError,prepare,a,b,d/'out')
    def test_repo_destination(self):
        with tempfile.TemporaryDirectory() as d:
            d=Path(d); a=d/'a'; b=d/'b'; a.write_bytes(b'x'); b.write_bytes(b'y'); self.assertRaises(ValueError,prepare,a,b,ROOT/'never-created')


class BsonTests(unittest.TestCase):
    def test_changes_redacted(self):
        a=document((16,'AllTotalBestScores',struct.pack('<i',100)),(8,'IsCloudSaveOn',b'\0'),(16,'unknown_private_field',b'\0'*4))
        b=document((16,'AllTotalBestScores',struct.pack('<i',100)),(8,'IsCloudSaveOn',b'\1'),(16,'unknown_private_field',b'\1'*4))
        r=review(a,b)
        self.assertEqual(r['known_field_comparisons']['progress_candidates']['AllTotalBestScores'],'equal')
        self.assertEqual(r['known_field_comparisons']['identity_version_settings']['IsCloudSaveOn'],'value_changed')
        self.assertEqual(r['unknown_field_counts']['value_changed'],1)
        self.assertNotIn('unknown_private_field',json.dumps(r)); self.assertFalse(r['import_ready'])
    def test_nested(self):
        a=document((3,'_songDic',document((16,'x',b'\0'*4))))
        self.assertTrue(review(a,a)['all_top_level_values_equal'])
    def test_type_change(self):
        a=document((16,'Version',b'\0'*4)); b=document((8,'Version',b'\1'))
        self.assertEqual(review(a,b)['known_field_comparisons']['identity_version_settings']['Version'],'type_changed')
    def test_entitlement_class(self):
        a=document((3,'_songPackDic',document())); r=review(a,a)
        self.assertIn('_songPackDic',r['known_field_comparisons']['entitlement_related_review_only'])
        self.assertNotIn('_songPackDic',r['known_field_comparisons']['progress_candidates'])
    def test_duplicate(self):
        self.assertRaises(ValueError,parse,document((10,'a',b''),(10,'a',b'')))
    def test_bad_nested(self):
        self.assertRaises(ValueError,parse,document((3,'x',b'\x05\0\0\0\x01')))
    def test_bad_array_index(self):
        self.assertRaises(ValueError,parse,document((4,'x',document((10,'1',b'')))))
    def test_bad_boolean(self):
        self.assertRaises(ValueError,parse,document((8,'x',b'\2')))
    def test_bad_string_length(self):
        self.assertRaises(ValueError,parse,document((2,'x',struct.pack('<i',-1))))
    def test_unsupported_type(self):
        self.assertRaises(ValueError,parse,document((15,'x',b'\0'*8)))


class ReportTests(unittest.TestCase):
    def setUp(self): self.r=json.loads((ROOT/'schemas/example-report.json').read_text())
    def test_example(self): self.assertEqual(validate(self.r)['status'],'valid_format_and_consistency')
    def test_synthetic_pass(self):
        self.r['checks']['local_progress']={'status':'pass','evidence':'synthetic','note':'test'}
        self.assertIn('local_progress_pass_needs_real_evidence',validate(self.r)['errors'])
    def test_overall_false_pass(self):
        self.r['overall_status']='pass'; self.assertIn('overall_pass_missing_local_evidence',validate(self.r)['errors'])
    def test_privacy(self):
        self.r['checks']['backup']['note']='C:\\Users\\example\\backup'; self.assertIn('backup_possible_private_data',validate(self.r)['errors'])
    def test_cloud_identity(self):
        self.r['checks']['cloud_asset_identity']={'status':'pass','evidence':'observed','note':'Digest matched'}
        self.assertIn('asset_identity_without_upload_evidence',validate(self.r)['errors'])
    def test_bad_types(self):
        self.r['source']['platform']=[]; self.r['overall_status']={}; self.assertEqual(validate(self.r)['status'],'invalid')


class SignatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import base64
        f=json.loads((ROOT/'tests/synthetic-rsa-fixture.json').read_text())
        cls.raw=base64.b64decode(f['raw_base64']); cls.pem=f['public_pem'].encode()
    def test_valid(self): self.assertEqual(verify(self.raw,self.pem)['status'],'signature_valid')
    def test_changed_payload(self):
        r=bytearray(self.raw); r[21]^=1; self.assertEqual(verify(bytes(r),self.pem)['status'],'signature_mismatch')
    def test_private_rejected(self): self.assertRaises(ValueError,verify,self.raw,b'-----BEGIN PRIVATE KEY-----\nAAAA\n-----END PRIVATE KEY-----')
    def test_bad_layout(self): self.assertRaises(ValueError,verify,self.raw[:-1],self.pem)

if __name__=='__main__': unittest.main()
