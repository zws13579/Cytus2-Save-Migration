import copy
import json
import tempfile
import unittest
from pathlib import Path
from tools.plan_conversion import plan, read_json


def record(ident, kind='chart_score', value=None, status='observed'):
    return {'id':ident,'kind':kind,'semantic_status':status,'record':{'score':100} if value is None else value}


def sample():
    s = {'schema_version':1,'platform':'android_play','version':'example-a','coverage':'observed_subset','records':[record('s',value={'score':200,'grade':'A'})]}
    t = {'schema_version':1,'platform':'ios_appstore','version':'example-b','coverage':'observed_subset','records':[record('t',value={'score':100,'grade':'B'}),record('extra','unknown',{'opaque':'keep'})]}
    m = {'schema_version':1,'source_platform':s['platform'],'target_platform':t['platform'],'source_version':s['version'],'target_version':t['version'],'mappings':[{'source_id':'s','target_id':'t','relationship':'confirmed','semantics':'confirmed','dependencies':'satisfied','choice':'prefer_source'}]}
    return s,t,m


class ConversionTests(unittest.TestCase):
    def setUp(self):
        self.s,self.t,self.m=sample()

    def result(self):
        return plan(self.s,self.t,self.m)

    def test_candidate_and_target_only(self):
        r=self.result()
        self.assertEqual(r['counts']['candidate_transfer'],1)
        self.assertEqual(r['rows'][1]['reason'],'target_only')
        self.assertEqual(r['status'],'plan_complete')
        self.assertFalse(r['import_ready'])
        self.assertFalse(r['migration_performed'])
        self.assertFalse(r['full_progress_verified'])

    def test_inputs_unchanged(self):
        original=copy.deepcopy((self.s,self.t,self.m))
        self.result()
        self.assertEqual(original,(self.s,self.t,self.m))

    def test_higher_target(self):
        self.t['records'][0]['record']['score']=300
        self.assertEqual(self.result()['rows'][0]['reason'],'higher_target_score')

    def test_equal_score_different_grade(self):
        self.t['records'][0]['record']['score']=200
        self.assertEqual(self.result()['rows'][0]['reason'],'equal_score_different_record')

    def test_equal_record(self):
        self.t['records'][0]['record']=copy.deepcopy(self.s['records'][0]['record'])
        self.assertEqual(self.result()['rows'][0]['reason'],'equal_record')

    def test_target_choice(self):
        self.m['mappings'][0]['choice']='preserve_target'
        self.assertEqual(self.result()['rows'][0]['reason'],'explicit_target_choice')

    def test_target_only_field_inside_record(self):
        self.t['records'][0]['record']['local_metadata'] = 'keep'
        r = self.result()
        self.assertEqual(r['rows'][0]['reason'], 'record_shape_mismatch')
        self.assertEqual(r['counts']['candidate_transfer'], 0)
        self.assertEqual(r['status'], 'review_required')

    def test_source_only_field_inside_record(self):
        self.s['records'][0]['record']['extra'] = 1
        self.assertEqual(self.result()['rows'][0]['reason'], 'record_shape_mismatch')

    def test_nested_shape_and_type_mismatch(self):
        for a,b in [({'flag': True}, {'flag': 1}), ({'value': 1}, {'value': 1.0}),
                    ({'value': 1}, {'value': 1, 'local': 2}), ([1,2],[1]),
                    ([1, 'a'], ['a', 1]), (None, '')]:
            with self.subTest(a=a,b=b):
                s,t,m=sample()
                s['records'][0]['record']['detail']=a
                t['records'][0]['record']['detail']=b
                self.assertEqual(plan(s,t,m)['rows'][0]['reason'],'record_shape_mismatch')

    def test_same_nested_shape_remains_candidate(self):
        self.s['records'][0]['record']['detail']={'points':[2,3], 'flag':True}
        self.t['records'][0]['record']['detail']={'flag':False, 'points':[0,1]}
        self.assertEqual(self.result()['counts']['candidate_transfer'],1)

    def test_higher_target_preserved_even_when_shape_differs(self):
        self.t['records'][0]['record'].update(score=300, local_metadata='keep')
        self.assertEqual(self.result()['rows'][0]['reason'],'higher_target_score')

    def test_review_choice(self):
        self.m['mappings'][0]['choice']='review'
        self.assertEqual(self.result()['status'],'review_required')

    def test_unverified_assertions(self):
        for k in ('relationship','semantics','dependencies'):
            with self.subTest(k=k):
                s,t,m=sample();m['mappings'][0][k]='unverified'
                self.assertEqual(plan(s,t,m)['rows'][0]['reason'],'missing_semantic_evidence')

    def test_unverified_record(self):
        self.s['records'][0]['semantic_status']='unverified'
        self.assertEqual(self.result()['status'],'review_required')

    def test_protected_target(self):
        for kind in ('identity','settings','entitlement','currency','platform','unknown','statistic'):
            with self.subTest(kind=kind):
                s,t,m=sample();t['records'][0]['kind']=kind
                self.assertEqual(plan(s,t,m)['rows'][0]['reason'],'protected_target_mapping')

    def test_protected_source(self):
        self.s['records'][0]['kind']='currency'
        self.assertEqual(self.result()['counts']['candidate_transfer'],0)

    def test_kind_mismatch(self):
        self.t['records'][0]['kind']='story_progress'
        self.assertEqual(self.result()['rows'][0]['reason'],'kind_mismatch')

    def test_story_candidate(self):
        for x in (self.s,self.t): x['records'][0]['kind']='story_progress'
        self.assertEqual(self.result()['counts']['candidate_transfer'],1)

    def test_unmapped(self):
        self.m['mappings']=[]
        r=self.result();self.assertEqual(r['counts']['unmapped'],1);self.assertEqual(r['counts']['preserve_target'],2)

    def test_excluded_source(self):
        self.s['records'].append(record('private','identity',{'secret':'not echoed'}))
        r=self.result();self.assertEqual(r['counts']['excluded_source'],1);self.assertNotIn('not echoed',json.dumps(r))

    def test_unknown_version(self):
        self.s['version']=self.m['source_version']='unknown'
        self.assertEqual(self.result()['status'],'review_required')

    def test_scope_mismatch(self):
        self.m['target_version']='different'
        with self.assertRaises(ValueError): self.result()

    def test_duplicate_mapping(self):
        self.m['mappings'].append(copy.deepcopy(self.m['mappings'][0]))
        with self.assertRaises(ValueError): self.result()

    def test_missing_endpoint(self):
        self.m['mappings'][0]['target_id']='absent'
        with self.assertRaises(ValueError): self.result()

    def test_duplicate_record(self):
        self.s['records'].append(copy.deepcopy(self.s['records'][0]))
        with self.assertRaises(ValueError): self.result()

    def test_bool_score(self):
        self.s['records'][0]['record']['score']=True
        with self.assertRaises(ValueError): self.result()

    def test_empty(self):
        self.s['records']=[];self.m['mappings']=[]
        self.assertEqual(self.result()['status'],'not_tested')

    def test_snapshot_binding(self):
        a=self.result();self.t['records'][1]['record']['opaque']='changed';b=self.result()
        self.assertNotEqual(a['target_snapshot_sha256'],b['target_snapshot_sha256'])
        self.assertEqual(a['mapping_sha256'],b['mapping_sha256'])

    def test_duplicate_json_key(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'input.json';p.write_text('{"a":1,"a":2}')
            with self.assertRaises(ValueError):read_json(p)

    def test_nonfinite_json(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'input.json';p.write_text('{"a":NaN}')
            with self.assertRaises(ValueError):read_json(p)

    def test_example_files(self):
        root=Path(__file__).resolve().parents[1]/'examples'
        result=plan(*(read_json(root/f'conversion-{x}.json') for x in ('source','target','mapping')))
        self.assertEqual(result['status'],'plan_complete')
