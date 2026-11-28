import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class TechnicalReferenceTests(unittest.TestCase):
    def setUp(self):
        self.index = json.loads((ROOT / 'knowledge/technical/index.json').read_text(encoding='utf-8'))

    def test_index_documents(self):
        self.assertTrue((ROOT / self.index['entry']).is_file())
        ids = [m['id'] for m in self.index['modules']]
        self.assertEqual(len(ids), len(set(ids)))
        for m in self.index['modules']:
            self.assertTrue((ROOT / m['path']).is_file())
            self.assertTrue(m['triggers'])

    def test_no_capability_promotion(self):
        for key in ['version_guarantee', 'grants_import_capability', 'includes_private_cases']:
            self.assertIs(self.index[key], False)
        c = json.loads((ROOT / 'adapters/contracts.json').read_text(encoding='utf-8'))
        self.assertTrue(all(p['public_import_implemented'] is False for p in c['platforms'].values()))

    def test_links_resolve(self):
        paths = list((ROOT / 'knowledge/technical').glob('*.md')) + [ROOT / 'adapters/conversion-plan.md']
        for p in paths:
            for link in re.findall(r'\]\(([^)]+)\)', p.read_text(encoding='utf-8')):
                if '://' not in link and not link.startswith('#'):
                    self.assertTrue((p.parent / link.split('#')[0]).exists(), (p.name, link))

    def test_agent_entrypoints_route_reference(self):
        for p in ['AGENTS.md','README.md','README_EN.md','skills/cytus2-migration/SKILL.md']:
            text = (ROOT / p).read_text(encoding='utf-8')
            self.assertIn('knowledge/technical/index.json', text)
            self.assertIn('adapters/conversion-plan.md', text)
