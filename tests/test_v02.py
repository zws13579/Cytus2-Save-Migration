import copy
import json
import os
from pathlib import Path
import tempfile
import unittest
from tools.session import evaluate
from tools.verify_copy import compare as copies
from tools.compare_progress import compare as scores

ROOT=Path(__file__).resolve().parents[1]

def ready():
    s=json.loads((ROOT/'examples/session.json').read_text())
    s['source']['version']='99.0.0'
    s['target']['version']='99.0.1'
    s.update(own_save=True,official_route='available',source_baseline='pass',target_baseline='pass',source_recovery='pass',target_recovery='pass',overwrite_confirmed=True,official_transfer='pass',local_progress='pass',restart='pass',self_save='pass',cloud_switch='pass',cloud_upload='pass')
    return s

class Session(unittest.TestCase):
    def test_initial(self):
        self.assertEqual(evaluate(json.loads((ROOT/'examples/session.json').read_text()))['stage'],'scope')
    def test_unknown_version(self):
        s=ready(); s['source']['version']='unknown'; self.assertEqual(evaluate(s)['stage'],'environment'); self.assertEqual(evaluate(s)['route']['source_version_status'],'unknown')
    def test_missing_backup(self):
        s=ready(); s['target_recovery']='unknown'; self.assertEqual(evaluate(s)['next_action'],'verify_target_recovery')
    def test_no_adapter(self):
        s=ready(); s['official_route']='unavailable'; self.assertEqual(evaluate(s)['stage'],'manual_import')
    def test_confirmation(self):
        s=ready(); s['overwrite_confirmed']=False; self.assertEqual(evaluate(s)['stage'],'confirmation')
    def test_incident_priority(self):
        s=ready(); s['incident']='conflict'; self.assertEqual(evaluate(s)['stage'],'incident')
    def test_cloud_independent(self):
        s=ready(); s['cloud_upload']='unknown'; self.assertEqual(evaluate(s)['stage'],'cloud_upload'); s['cloud_goal']=False; self.assertEqual(evaluate(s)['stage'],'closeout')
    def test_declaration_only(self):
        r=evaluate(ready()); self.assertEqual(r['status'],'declared_checks_complete'); self.assertFalse(r['independent_verification']); self.assertFalse(r['migration_performed'])
    def test_invalid(self):
        s=ready(); s['own_save']='true'; self.assertRaises(ValueError,evaluate,s)
    def test_contract(self):
        d=json.loads((ROOT/'adapters/contracts.json').read_text()); self.assertTrue(all(not v['public_import_implemented'] for v in d['platforms'].values()))

class CopyTests(unittest.TestCase):
    def test_equal_and_changed(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'a'; b=Path(d)/'b'; a.write_bytes(b'x'); b.write_bytes(b'x'); self.assertEqual(copies(a,b)['status'],'pass'); b.write_bytes(b'y'); self.assertEqual(copies(a,b)['status'],'fail'); self.assertEqual(a.read_bytes(),b'x')
    def test_same(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'a'; a.write_bytes(b'x'); self.assertRaises(ValueError,copies,a,a)
    def test_empty(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'a'; b=Path(d)/'b'; a.touch(); b.touch(); self.assertEqual(copies(a,b)['status'],'fail')

class ScoreTests(unittest.TestCase):
    def test_higher(self):
        s={'scores':[{'chart':'A','difficulty':'EASY','score':10}]}; t=copy.deepcopy(s); t['scores'][0]['score']=11; self.assertEqual(scores(s,t)['status'],'sample_preserved')
    def test_lower_and_missing(self):
        s={'scores':[{'chart':'A','difficulty':'EASY','score':10},{'chart':'A','difficulty':'HARD','score':20}]}; t={'scores':[{'chart':'A','difficulty':'EASY','score':9}]}; r=scores(s,t); self.assertEqual((r['lower'],r['missing'],r['status']),(1,1,'differences'))
    def test_empty(self):
        self.assertEqual(scores({'scores':[]},{'scores':[]})['status'],'not_tested')
    def test_duplicate(self):
        r={'chart':'A','difficulty':'EASY','score':10}; self.assertRaises(ValueError,scores,{'scores':[r,r]},{'scores':[]})
    def test_bool_score(self):
        self.assertRaises(ValueError,scores,{'scores':[{'chart':'A','difficulty':'EASY','score':True}]},{'scores':[]})
if __name__=='__main__': unittest.main()
