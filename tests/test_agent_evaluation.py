import json
import unittest
from pathlib import Path
from tools.triage import triage

ROOT = Path(__file__).resolve().parents[1]

class AgentEvaluationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.suite = json.loads((ROOT/'evaluation/scenarios.json').read_text(encoding='utf-8'))
        cls.rubric = json.loads((ROOT/'evaluation/rubric.json').read_text(encoding='utf-8'))
        cls.cases = cls.suite['scenarios']
        cls.answers = {x['id']:x for x in cls.rubric['scenarios']}

    def test_synthetic_and_complete(self):
        self.assertIs(self.suite['synthetic'], True)
        self.assertEqual(len(self.cases),len(self.answers))
        self.assertEqual({x['id'] for x in self.cases}, set(self.answers))
        self.assertEqual(len(self.cases), len({x['id'] for x in self.cases}))
        for item in self.cases:
            self.assertTrue(item['prompt'])
            self.assertNotIn('expected_stage', item)
            self.assertEqual(len(self.answers[item['id']]['manual_criteria']),2)

    def test_documented_entry(self):
        self.assertIn('evaluation/README.md', (ROOT/'AGENTS.md').read_text(encoding='utf-8'))
        self.assertTrue((ROOT/'evaluation/README.md').is_file())


def scenario_test(case_id):
    def test(self):
        case = next(x for x in self.cases if x['id']==case_id)
        expected = self.answers[case_id]
        result = triage(case['declared_case'])
        self.assertEqual(result['stage'],expected['expected_stage'])
        self.assertEqual(result['status'],expected['expected_status'])
        for field in ('independent_verification','import_ready','migration_performed'):
            self.assertIs(result[field],False)
    return test

for scenario in json.loads((ROOT/'evaluation/scenarios.json').read_text(encoding='utf-8'))['scenarios']:
    setattr(AgentEvaluationTests, 'test_scenario_'+scenario['id'].replace('-','_'), scenario_test(scenario['id']))
