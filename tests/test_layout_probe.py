import copy
import json
import tempfile
import unittest
from pathlib import Path
from tools.probe_layout import probe, local_reader, LIMIT

ROOT=Path(__file__).resolve().parents[1]

class LayoutProbeTests(unittest.TestCase):
    def setUp(self):
        self.case=json.loads((ROOT/'examples/layout-case.json').read_text(encoding='utf-8'))
        self.data={'normal-copy-a.bin':b'\xab'+b'0'*19,'normal-copy-b.bin':b'\xab'+b'0'*15,'synthetic-invalid.bin':b'\x00'+b'0'*19}
    def run_probe(self):
        return probe(self.case,lambda k:(len(self.data[k]),self.data[k][:16]))
    def test_distinguish_alignment(self):
        r=self.run_probe(); self.assertEqual(r['consistent_candidate_indices'],[0]); self.assertEqual(r['candidate_results'][1]['normal_fail'],1); self.assertFalse(r['import_ready'])
    def test_ambiguous(self):
        self.data['normal-copy-b.bin']=b'\xab'+b'0'*27
        self.assertEqual(self.run_probe()['status'],'ambiguous_candidates')
    def test_no_negative(self):
        self.case['samples'].pop(); self.assertEqual(self.run_probe()['candidate_results'][0]['assessment'],'consistent_no_negative_control')
    def test_negative_accepted(self):
        self.data['synthetic-invalid.bin']=self.data['normal-copy-a.bin']; self.assertEqual(self.run_probe()['status'],'no_consistent_candidate')
    def test_normal_prefix_mismatch(self):
        self.data['normal-copy-a.bin']=b'\x00'+b'0'*19; self.assertEqual(self.run_probe()['status'],'no_consistent_candidate')
    def test_duplicate_path(self):
        self.case['samples'].append(copy.deepcopy(self.case['samples'][0])); self.assertRaises(ValueError,self.run_probe)
    def test_no_normal(self):
        self.case['samples']=self.case['samples'][-1:]; self.assertRaises(ValueError,self.run_probe)
    def test_bad_prefix(self):
        self.case['candidates'][0]['prefix_hex']='aa bb'; self.assertRaises(ValueError,self.run_probe)
    def test_bad_alignment(self):
        for v in [0,-1,True,4097]:
            self.case['candidates'][0]['alignment']=v; self.assertRaises(ValueError,self.run_probe)
    def test_output_privacy(self):
        out=json.dumps(self.run_probe()); self.assertNotIn('normal-copy',out); self.assertNotIn('candidate_a',out); self.assertNotIn('prefix_hex',out)
    def test_reader(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); (p/'sample').write_bytes(b'x'*30); self.assertEqual(local_reader(p)('sample'),(30,b'x'*16))
    def test_reader_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertRaises(ValueError,local_reader(Path(tmp)),'missing')
    def test_size_bound(self):
        self.assertRaises(ValueError,probe,self.case,lambda k:(LIMIT+1,b'x'*16))

if __name__=='__main__': unittest.main()
