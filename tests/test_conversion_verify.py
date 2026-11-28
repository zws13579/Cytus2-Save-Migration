import copy
import unittest
from pathlib import Path
from tools.plan_conversion import plan, read_json
from tools.verify_conversion import verify

ROOT=Path(__file__).resolve().parents[1]

class ConversionVerifyTests(unittest.TestCase):
    def setUp(self):
        self.s,self.t,self.m=[read_json(ROOT/'examples'/f'conversion-{n}.json') for n in ('source','target','mapping')]
        self.p=plan(self.s,self.t,self.m)
        self.a=copy.deepcopy(self.t)
        self.a['records'][0]['record']=copy.deepcopy(self.s['records'][0]['record'])
    def run_check(self):
        return verify(self.s,self.t,self.m,self.p,self.a)
    def test_match(self):
        r=self.run_check()
        self.assertEqual(r['status'],'observations_match_plan')
        self.assertEqual(r['counts']['matches_candidate'],1)
        self.assertEqual(r['counts']['matches_baseline'],1)
        for k in ('import_ready','migration_performed','full_progress_verified','independent_acquisition_verified'):
            self.assertIs(r[k],False)
    def test_target_only_change(self):
        self.a['records'][1]['record']['opaque']='changed'
        self.assertEqual(self.run_check()['status'],'observed_difference')
    def test_missing(self):
        self.a['records'].pop()
        self.assertEqual(self.run_check()['status'],'review_required')
    def test_extra(self):
        r=copy.deepcopy(self.a['records'][1]); r['id']='other'; self.a['records'].append(r)
        self.assertEqual(self.run_check()['extra_observation_count'],1)
        self.assertEqual(self.run_check()['status'],'review_required')
    def test_unverified(self):
        self.a['records'][0]['semantic_status']='unverified'
        self.assertEqual(self.run_check()['counts']['unverified_observation'],1)
        self.assertEqual(self.run_check()['status'],'review_required')
    def test_changed_score(self):
        self.a['records'][0]['record']['score']+=1
        self.assertEqual(self.run_check()['status'],'observed_difference')
    def test_record_type(self):
        self.a['records'][0]['kind']='unknown'
        self.assertEqual(self.run_check()['status'],'observed_difference')
    def test_forged_plan(self):
        self.p['import_ready']=True
        with self.assertRaises(ValueError): self.run_check()
    def test_stale_source(self):
        self.s['records'][0]['record']['score']+=1
        with self.assertRaises(ValueError): self.run_check()
    def test_stale_target(self):
        self.t['records'][1]['record']['opaque']='new'
        with self.assertRaises(ValueError): self.run_check()
    def test_stale_mapping(self):
        self.m['mappings'][0]['choice']='review'
        with self.assertRaises(ValueError): self.run_check()
    def test_scope(self):
        self.a['version']='example-c'
        with self.assertRaises(ValueError): self.run_check()
    def test_coverage(self):
        self.a['coverage']='declared_complete'
        self.assertEqual(self.run_check()['status'],'review_required')
    def test_empty(self):
        self.a['records']=[]
        self.assertEqual(self.run_check()['status'],'not_tested')
    def test_reordered(self):
        self.a['records'].reverse()
        self.assertEqual(self.run_check()['status'],'observations_match_plan')
    def test_unresolved_plan(self):
        self.m['mappings'][0]['choice']='review'
        self.p=plan(self.s,self.t,self.m)
        self.a=copy.deepcopy(self.t)
        self.assertEqual(self.run_check()['status'],'review_required')
    def test_no_source_mutation(self):
        before=copy.deepcopy((self.s,self.t,self.m,self.p,self.a))
        self.run_check()
        self.assertEqual(before,(self.s,self.t,self.m,self.p,self.a))

    def test_shape_conflict_cannot_pass_readback(self):
        self.t['records'][0]['record']['target_metadata'] = 'keep'
        self.p=plan(self.s,self.t,self.m)
        self.assertEqual(self.p['rows'][0]['reason'],'record_shape_mismatch')
        self.assertEqual(self.run_check()['status'],'observed_difference')
        self.a=copy.deepcopy(self.t)
        self.assertEqual(self.run_check()['status'],'review_required')

    def test_shape_conflict_rejects_legacy_candidate_plan(self):
        self.t['records'][0]['record']['target_metadata'] = 'keep'
        self.p=plan(self.s,self.t,self.m)
        self.p['rows'][0]['action']='candidate_transfer'
        self.p['rows'][0]['reason']='whole_record_candidate'
        with self.assertRaises(ValueError): self.run_check()
