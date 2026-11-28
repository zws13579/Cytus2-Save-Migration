import base64
import io
import json
import stat
import tempfile
import unittest
import zipfile
from pathlib import Path
from tools.export_adapter import inspect, read_export, load_file
from tools.reconcile_scores import reconcile
from tools.prepare_backups import prepare
from tools.verify_workspace import check

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=json.loads((ROOT/'tests/synthetic-rsa-fixture.json').read_text())
RAW=base64.b64decode(FIXTURE['raw_base64'])
PEM=FIXTURE['public_pem'].encode()

def archive(*entries):
    f=io.BytesIO()
    with zipfile.ZipFile(f,'w') as z:
        for n,d in entries:z.writestr(n,d)
    return f.getvalue()

class ExportTests(unittest.TestCase):
    def test_raw(self):
        r=inspect(RAW,PEM);self.assertEqual(r['main_signature'],'signature_valid');self.assertFalse(r['import_ready'])
    def test_nested_main_and_backup(self):
        r=inspect(archive(('files/save_data_00',RAW),('files/SaveBackups/99.0.1',RAW)),PEM)
        self.assertEqual(r['main_signature'],'signature_valid');self.assertTrue(r['backups'][0]['equal_to_main'])
    def test_different_backup(self):
        r=inspect(archive(('save_data_00',RAW),('SaveBackups/99.0.1',RAW[:-1]+bytes([RAW[-1]^1]))))
        self.assertFalse(r['backups'][0]['equal_to_main']);self.assertEqual(r['main_signature'],'not_tested')
    def test_bad_signature(self):
        r=inspect(RAW[:21]+bytes([RAW[21]^1])+RAW[22:],PEM);self.assertEqual(r['main_signature'],'signature_mismatch')
    def test_missing_main(self):self.assertRaises(ValueError,read_export,archive(('unknown',RAW)))
    def test_multiple_main(self):self.assertRaises(ValueError,read_export,archive(('a/save_data_00',RAW),('b/save_data_00',RAW)))
    def test_wrong_backup_container(self):self.assertRaises(ValueError,read_export,archive(('a/save_data_00',RAW),('b/SaveBackups/99.0.1',RAW)))
    def test_normalized_collision(self):self.assertRaises(ValueError,read_export,archive(('a/save_data_00',RAW),('a\\save_data_00',RAW)))
    def test_case_collision(self):self.assertRaises(ValueError,read_export,archive(('save_data_00',RAW),('SAVE_DATA_00',RAW)))
    def test_traversal(self):self.assertRaises(ValueError,read_export,archive(('../save_data_00',RAW)))
    def test_absolute(self):self.assertRaises(ValueError,read_export,archive(('/save_data_00',RAW)))
    def test_symlink_member(self):
        info=zipfile.ZipInfo('save_data_00');info.create_system=3;info.external_attr=(stat.S_IFLNK|0o777)<<16
        self.assertRaises(ValueError,read_export,archive((info,b'x')))
    def test_invalid_raw(self):self.assertEqual(inspect(b'x')['status'],'unrecognized_layout')
    def test_damaged_zip(self):self.assertRaises(ValueError,read_export,b'PK\x03\x04broken')
    def test_bounded_input(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'file';p.write_bytes(b'abc');self.assertRaises(ValueError,load_file,p,2)


def point(chart, difficulty='EASY'):return {'chart':chart,'difficulty':difficulty}
def record(chart,score):return dict(point(chart),score=score)
def mapping(s,t,relationship='confirmed_same_chart'):return {'source':point(s),'target':point(t),'relationship':relationship}

class ReconcileTests(unittest.TestCase):
    def setUp(self):
        self.a={'scores':[record('A',100),record('B',200),record('C',300)]}
        self.b={'scores':[record('X',150),record('Y',100),record('Z',300),record('T',500)]}
        self.m={'mappings':[mapping('A','X'),mapping('B','Y'),mapping('C','Z')]}
    def test_approved_mapping(self):
        r=reconcile(self.a,self.b,self.m);self.assertEqual(r['status'],'sample_plan_complete');self.assertEqual(r['counts']['preserve_higher_target'],1);self.assertEqual(r['counts']['source_score_higher'],1);self.assertEqual(r['counts']['equal'],1);self.assertEqual(r['unmapped_target_count'],1);self.assertFalse(r['import_ready'])
    def test_unmapped(self):
        self.m['mappings'].pop();r=reconcile(self.a,self.b,self.m);self.assertEqual(r['status'],'review_required');self.assertEqual(r['unmapped_source_indices'],[2])
    def test_unverified(self):
        self.m['mappings'][0]['relationship']='unverified';self.assertEqual(reconcile(self.a,self.b,self.m)['counts']['review_mapping'],1)
    def test_missing_target(self):
        self.m['mappings'][0]['target']=point('unknown');self.assertEqual(reconcile(self.a,self.b,self.m)['counts']['review_target_chart_availability'],1)
    def test_duplicate_source(self):
        self.m['mappings'].append(mapping('A','Q'));self.assertRaises(ValueError,reconcile,self.a,self.b,self.m)
    def test_duplicate_target(self):
        self.m['mappings'][1]['target']=point('X');self.assertRaises(ValueError,reconcile,self.a,self.b,self.m)
    def test_unknown_source(self):
        self.m['mappings'][0]['source']=point('not-found');self.assertRaises(ValueError,reconcile,self.a,self.b,self.m)
    def test_empty(self):self.assertEqual(reconcile({'scores':[]},self.b,{'mappings':[]})['status'],'not_tested')
    def test_no_identifiers_output(self):
        r=reconcile(self.a,self.b,self.m);self.assertNotIn('chart',r['rows'][0]);self.assertNotIn('score',r['rows'][0])

class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);p=Path(self.temp.name)
        a,b=p/'a.bak',p/'b.zip';a.write_bytes(b'source');b.write_bytes(b'target');self.p=p/'new';prepare(a,b,self.p)
    def test_valid(self):
        r=check(self.p);self.assertEqual(r['status'],'copies_match_manifest');self.assertFalse(r['restore_tested'])
    def test_tampered(self):
        (self.p/'source.bak').write_bytes(b'changed');self.assertEqual(check(self.p)['status'],'backup_mismatch')
    def test_missing(self):
        (self.p/'source.bak').unlink();self.assertRaises(ValueError,check,self.p)
    def test_manifest_path(self):
        f=self.p/'manifest.local.json';m=json.loads(f.read_text());m['copies']['source']['file']='../a.bak';f.write_text(json.dumps(m));self.assertRaises(ValueError,check,self.p)
    def test_incomplete(self):
        (self.p/'manifest.local.json').unlink();self.assertRaises(ValueError,check,self.p)

if __name__=='__main__':unittest.main()
