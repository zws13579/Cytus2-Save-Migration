import copy
import struct
import unittest
from tools.observe_bson import observe
from tools.plan_conversion import plan


def doc(elements):
    b = b''.join(bytes([t]) + k.encode() + b'\0' + v for t,k,v in elements) + b'\0'
    return struct.pack('<i', len(b)+4) + b


def string(s):
    raw = s.encode() + b'\0'
    return struct.pack('<i', len(raw)) + raw


def row(ident, score):
    return doc([(2,'code',string(ident)),(16,'points',struct.pack('<i',score))])


def fixture(items=(('alpha',100),('beta',200)), array=False):
    return doc([(4 if array else 3,'entries',doc([(3,str(i) if array else ident,row(ident,score)) for i,(ident,score) in enumerate(items)]))])


def descriptor(array=False):
    return {'schema_version':2,'platform':'android_play','version':'example-b','collections':[
        {'path':['entries'],'container_type':'array' if array else 'document','id_prefix':'chart',
         'identity':{'mode':'field','path':['code']} if array else {'mode':'key'},
         'kind':'chart_score','semantic_status':'observed',
         'fields':{'score':{'path':['points'],'bson_type':'int32'}}}]}


class CollectionTests(unittest.TestCase):
    def test_batch_dictionary(self):
        result = observe(fixture(),descriptor())
        self.assertEqual([(r['id'],r['record']['score']) for r in result['records']], [('chart:alpha',100),('chart:beta',200)])
        self.assertEqual(result['coverage'],'observed_subset')

    def test_array_stable_identity_reorder(self):
        a=observe(fixture(array=True),descriptor(True))
        b=observe(fixture((('beta',200),('alpha',100)),True),descriptor(True))
        self.assertEqual({r['id']:r for r in a['records']},{r['id']:r for r in b['records']})

    def test_array_index_rejected(self):
        d=descriptor(True); d['collections'][0]['identity']={'mode':'key'}
        with self.assertRaises(ValueError): observe(fixture(array=True),d)

    def test_duplicate_identity_rejected(self):
        with self.assertRaises(ValueError): observe(fixture((('alpha',100),('alpha',200)),True),descriptor(True))

    def test_wrong_collection_type(self):
        with self.assertRaises(ValueError): observe(fixture(array=True),descriptor())

    def test_missing_relative_field(self):
        d=descriptor(); d['collections'][0]['fields']['score']['path']=['missing']
        with self.assertRaises(KeyError): observe(fixture(),d)

    def test_no_partial_on_bad_row(self):
        bad=doc([(3,'entries',doc([(3,'alpha',row('alpha',100)),(16,'beta',struct.pack('<i',1))]))])
        with self.assertRaises(ValueError): observe(bad,descriptor())

    def test_empty_collection_rejected(self):
        with self.assertRaises(ValueError): observe(fixture(()),descriptor())

    def test_collision_across_rules(self):
        d=descriptor(); d['collections'].append(copy.deepcopy(d['collections'][0]))
        with self.assertRaises(ValueError): observe(fixture(),d)

    def test_type_drift(self):
        d=descriptor(); d['collections'][0]['fields']['score']['bson_type']='int64'
        with self.assertRaises(ValueError): observe(fixture(),d)

    def test_no_semantic_promotion(self):
        d=descriptor(); d['collections'][0]['semantic_status']='unverified'
        self.assertTrue(all(r['semantic_status']=='unverified' for r in observe(fixture(),d)['records']))

    def test_planner_integration(self):
        src=observe(fixture(),descriptor()); d=descriptor(True); d['platform']='ios_appstore'
        dst=observe(fixture((('beta',300),('alpha',50)),True),d)
        mapping={'schema_version':1,'source_platform':src['platform'],'target_platform':dst['platform'],
                 'source_version':src['version'],'target_version':dst['version'],'mappings':[
                     {'source_id':r['id'],'target_id':r['id'],'relationship':'confirmed','semantics':'confirmed','dependencies':'satisfied','choice':'prefer_source'} for r in src['records']]}
        result=plan(src,dst,mapping)
        self.assertEqual(result['counts']['candidate_transfer'],1)
        self.assertEqual(result['counts']['preserve_target'],1)
        self.assertFalse(result['import_ready'])

    def test_large_collection(self):
        items=tuple((f'chart-{i}',i) for i in range(1000))
        result=observe(fixture(items),descriptor())
        self.assertEqual(len(result['records']),1000)
        self.assertEqual(result['records'][-1]['record']['score'],999)

    def test_malformed_array_rejected(self):
        bad=doc([(4,'entries',doc([(3,'1',row('alpha',100))]))])
        with self.assertRaises(ValueError): observe(bad,descriptor(True))
