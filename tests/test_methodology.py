import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METHOD = ROOT / 'knowledge' / 'methodology'

class MethodologyTests(unittest.TestCase):
    def test_playbook_documents_exist(self):
        data = json.loads((METHOD / 'revalidation-playbook.json').read_text(encoding='utf-8'))
        self.assertTrue((ROOT / data['entry']).is_file())
        for trigger in data['triggers']:
            self.assertTrue((METHOD / trigger['first']).is_file(), trigger['id'])
        for key in ['report', 'historical_context']:
            self.assertTrue((METHOD / data[key]).is_file())
    def test_playbook_preserves_gates(self):
        data = json.loads((METHOD / 'revalidation-playbook.json').read_text(encoding='utf-8'))
        self.assertFalse(data['grants_import_capability'])
        self.assertFalse(data['may_promote_compatibility_without_device_evidence'])
        self.assertTrue(data['changes_require_regression'])
    def test_methodology_markdown_links(self):
        for file in METHOD.glob('*.md'):
            for dest in re.findall(r'\]\(([^)]+)\)', file.read_text(encoding='utf-8')):
                if '://' not in dest and not dest.startswith('#'):
                    self.assertTrue((file.parent / dest.split('#')[0]).exists(), (file.name, dest))
    def test_agent_entrypoints_reference_methodology(self):
        for rel in ['AGENTS.md', 'README.md', 'README_EN.md', 'skills/cytus2-migration/SKILL.md']:
            self.assertIn('knowledge/methodology/README.md', (ROOT / rel).read_text(encoding='utf-8'))

if __name__ == '__main__':
    unittest.main()
