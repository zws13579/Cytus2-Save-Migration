import copy
import struct
import unittest
from tools.observe_bson import observe
from tools.plan_conversion import plan


def document(elements):
    body = b''.join(bytes([tp])+key.encode()+b'\0'+raw for tp,key,raw in elements) + b'\0'
    return struct.pack('<i', len(body)+4)+body


def text(value):
    b=value.encode()+b'\0'
    return struct.pack('<i',len(b))+b


def sample(score=200):
    row=document([(16,'points',struct.pack('<i',score)),(2,'rating',text('A'))])
    return document([(3,'tracks',document([(3,'sample',row)])),(2,'ignored',text('unused'))])


def descriptor(platform='android_play'):
    return {'schema_version':1,'platform':platform,'version':'example-a','records':[
        {'id':'example','kind':'chart_score','semantic_status':'observed','fields':{
            'score':{'path':['tracks','sample','points'],'bson_type':'int32'},'grade':{'path':['tracks','sample','rating'],'bson_type':'string'}}}]}


class ObserveTests(unittest.TestCase):
    def test_projection_and_planner(self):
        a=observe(sample(),descriptor())
        b=observe(sample(100),descriptor('ios_appstore'))
        self.assertEqual(a['records'][0]['record'],{'score':200,'grade':'A'})
        self.assertEqual(a['coverage'],'observed_subset')
        self.assertNotIn('unused',str(a))
        mapping={'schema_version':1,'source_platform':a['platform'],'target_platform':b['platform'],
                 'source_version':a['version'],'target_version':b['version'],'mappings':[
                     {'source_id':'example','target_id':'example','relationship':'confirmed','semantics':'confirmed',
                      'dependencies':'satisfied','choice':'prefer_source'}]}
        result=plan(a,b,mapping)
        self.assertEqual(result['counts']['candidate_transfer'],1)
        self.assertFalse(result['import_ready'])

    def test_missing_path(self):
        d=descriptor(); d['records'][0]['fields']['score']['path'][-1]='missing'
        with self.assertRaises(KeyError): observe(sample(),d)

    def test_container_as_scalar(self):
        d=descriptor(); d['records'][0]['fields']['score']['path']=['tracks']
        with self.assertRaises(ValueError): observe(sample(),d)

    def test_invalid_score_type(self):
        d=descriptor(); d['records'][0]['fields']['score']['path']=['tracks','sample','rating']
        with self.assertRaises(ValueError): observe(sample(),d)

    def test_width_change_rejected(self):
        d=descriptor(); d['records'][0]['fields']['score']['bson_type']='int64'
        with self.assertRaises(ValueError): observe(sample(),d)

    def test_no_protected_projection(self):
        d=descriptor(); d['records'][0]['kind']='identity'
        with self.assertRaises(ValueError): observe(sample(),d)

    def test_duplicate_record(self):
        d=descriptor(); d['records'].append(copy.deepcopy(d['records'][0]))
        with self.assertRaises(ValueError): observe(sample(),d)

    def test_no_implicit_semantic_promotion(self):
        d=descriptor(); d['records'][0]['semantic_status']='unverified'
        self.assertEqual(observe(sample(),d)['records'][0]['semantic_status'],'unverified')

    def test_corrupt_input(self):
        with self.assertRaises(ValueError): observe(sample()[:-1],descriptor())

    def test_nonfinite(self):
        d=descriptor(); d['records'][0]['fields']['extra']={'path':['bad'],'bson_type':'double'}
        raw=sample(); body=raw[4:-1]+bytes([1])+b'bad\0'+struct.pack('<d',float('inf'))+b'\0'
        with self.assertRaises(ValueError): observe(struct.pack('<i',len(body)+4)+body,d)
