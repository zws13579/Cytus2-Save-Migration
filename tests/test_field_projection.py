import copy
import unittest
from tools.plan_conversion import plan, candidate_record
from tools.verify_conversion import verify
from test_conversion_plan import sample


def pair(a,b):
    return {'source_path':a,'target_path':b,'semantics':'confirmed'}


class ProjectionTests(unittest.TestCase):
    def setUp(self):
        self.s,self.t,self.m=sample()
        self.s['records'][0]['record']={'score':200,'grade':'A','detail':{'accuracy':95},'source_only':'ignored'}
        self.t['records'][0]['record']={'score':100,'rank':'B','metrics':{'precision':80,'local':'keep'},'target_only':'keep'}
        self.m['schema_version']=2
        self.pairs=[pair(['score'],['score']),pair(['grade'],['rank']),pair(['detail','accuracy'],['metrics','precision'])]
        self.m['mappings'][0]['field_pairs']=self.pairs

    def plan(self):
        return plan(self.s,self.t,self.m)

    def test_projection_and_readback(self):
        before=copy.deepcopy((self.s,self.t,self.m))
        p=self.plan()
        self.assertEqual(p['status'],'plan_complete')
        self.assertEqual(p['rows'][0]['reason'],'field_projection_candidate')
        wanted={'score':200,'rank':'A','metrics':{'precision':95,'local':'keep'},'target_only':'keep'}
        self.assertEqual(candidate_record(self.s,self.t,self.m,p['rows'][0]),wanted)
        a=copy.deepcopy(self.t);a['records'][0]['record']=wanted
        self.assertEqual(verify(self.s,self.t,self.m,p,a)['status'],'observations_match_plan')
        self.assertEqual((self.s,self.t,self.m),before)
        self.assertFalse(p['import_ready'])

    def test_readback_rejects_overwrite(self):
        p=self.plan();a=copy.deepcopy(self.t)
        a['records'][0]['record']=copy.deepcopy(self.s['records'][0]['record'])
        self.assertEqual(verify(self.s,self.t,self.m,p,a)['status'],'observed_difference')

    def test_readback_rejects_target_nested_change(self):
        p=self.plan();a=copy.deepcopy(self.t)
        a['records'][0]['record']=candidate_record(self.s,self.t,self.m,p['rows'][0])
        a['records'][0]['record']['metrics']['local']='changed'
        self.assertEqual(verify(self.s,self.t,self.m,p,a)['status'],'observed_difference')

    def test_invalid_pairs_require_review(self):
        bad=[ [pair(['grade'],['rank'])], [pair(['score'],['rank'])],
              self.pairs+[pair(['grade'],['target_only'])], self.pairs+[pair(['source_only'],['rank'])],
              self.pairs+[pair(['source_only'],['missing'])], self.pairs+[pair(['detail'],['metrics'])],
              self.pairs+[pair(['detail','accuracy'],['metrics','local'])],
              [pair(['score'],['score']),{'source_path':['grade'],'target_path':['rank'],'semantics':'unverified'}],
              self.pairs+[pair(['source_only'],['metrics','precision','x'])]]
        for pairs in bad:
            with self.subTest(pairs=pairs):
                self.m['mappings'][0]['field_pairs']=pairs
                self.assertEqual(self.plan()['rows'][0]['reason'],'field_mapping_needs_review')

    def test_no_array_position_mapping(self):
        self.s['records'][0]['record']['items']=[1]
        self.t['records'][0]['record']['items']=[0]
        self.pairs.append(pair(['items','0'],['items','0']))
        self.assertEqual(self.plan()['rows'][0]['reason'],'field_mapping_needs_review')

    def test_no_coercion(self):
        self.s['records'][0]['record']['detail']['accuracy']=95.0
        self.assertEqual(self.plan()['rows'][0]['reason'],'field_mapping_needs_review')

    def test_higher_target_preserved(self):
        self.t['records'][0]['record']['score']=300
        self.assertEqual(self.plan()['rows'][0]['reason'],'higher_target_score')

    def test_protected_record_no_transfer(self):
        self.t['records'][0]['kind']='entitlement'
        self.assertEqual(self.plan()['rows'][0]['reason'],'protected_target_mapping')

    def test_assertions_gate(self):
        self.m['mappings'][0]['dependencies']='unverified'
        self.assertEqual(self.plan()['rows'][0]['reason'],'missing_semantic_evidence')

    def test_v2_null_uses_whole_record_guard(self):
        self.m['mappings'][0]['field_pairs']=None
        self.assertEqual(self.plan()['rows'][0]['reason'],'record_shape_mismatch')

    def test_stale_field_pairs(self):
        p=self.plan();a=copy.deepcopy(self.t)
        self.pairs.pop()
        with self.assertRaises(ValueError): verify(self.s,self.t,self.m,p,a)

    def test_version_one_cannot_accept_field_pairs(self):
        self.m['schema_version']=1
        with self.assertRaises(ValueError): self.plan()
