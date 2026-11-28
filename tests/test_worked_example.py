import copy
import unittest
from pathlib import Path
from tools.plan_conversion import plan, read_json
from tools.verify_conversion import verify

ROOT = Path(__file__).resolve().parents[1]


class WorkedExampleTests(unittest.TestCase):
    def setUp(self):
        self.source, self.target, self.mapping, self.after = [read_json(ROOT / 'examples' / ('conversion-' + name + '.json')) for name in ('source', 'target', 'mapping', 'after')]
        self.plan = plan(self.source, self.target, self.mapping)

    def check(self):
        return verify(self.source, self.target, self.mapping, self.plan, self.after)

    def test_published_example(self):
        self.assertEqual(self.plan['status'], 'plan_complete')
        result = self.check()
        self.assertEqual(result['status'], 'observations_match_plan')
        self.assertEqual(result['counts']['matches_candidate'], 1)
        self.assertEqual(result['counts']['matches_baseline'], 1)
        self.assertFalse(result['import_ready'])
        self.assertFalse(result['independent_acquisition_verified'])

    def test_protected_observation_changed(self):
        self.after['records'][1]['record']['opaque'] = 'changed'
        self.assertEqual(self.check()['status'], 'observed_difference')

    def test_missing_observation(self):
        self.after['records'].pop()
        self.assertEqual(self.check()['status'], 'review_required')

    def test_stale_plan(self):
        self.source['records'][0]['record']['score'] += 1
        with self.assertRaises(ValueError):
            self.check()
