import copy
import json
import unittest
from pathlib import Path
from tools.next_step import next_step, DOCUMENTS

ROOT = Path(__file__).resolve().parents[1]


def ready():
    s = json.loads((ROOT / 'examples/session.json').read_text(encoding='utf-8'))
    s.update(own_save=True, same_device=False, official_route='available',
             source_baseline='pass', target_baseline='pass', source_recovery='pass',
             target_recovery='pass', overwrite_confirmed=True, official_transfer='pass',
             local_progress='pass', restart='pass', self_save='pass', cloud_goal=False)
    s['source']['version'] = s['target']['version'] = '1.2.3'
    return s


class IntakeTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(next_step({})['missing_field'], 'incident')

    def test_incident_first(self):
        self.assertEqual(next_step({'incident': 'conflict'})['stage'], 'incident')

    def test_ownership(self):
        self.assertEqual(next_step({'incident': 'none'})['missing_field'], 'own_save')
        self.assertEqual(next_step({'incident': 'none', 'own_save': False})['status'], 'blocked')

    def test_partial_platform(self):
        s = {'incident': 'none', 'own_save': True, 'source': {'platform': 'android_play'}}
        self.assertEqual(next_step(s)['missing_field'], 'source.version')
        s['source']['version'] = 'unknown'
        self.assertEqual(next_step(s)['next_action'], 'guide_check_source_version')
        s['source']['version'] = '1.2.3'
        self.assertEqual(next_step(s)['missing_field'], 'target.platform')

    def test_null(self):
        s = ready(); s['same_device'] = None
        self.assertEqual(next_step(s)['missing_field'], 'same_device')

    def test_unavailable(self):
        s = ready(); s['official_route'] = 'unavailable'
        self.assertEqual(next_step(s)['next_action'], 'no_public_import_adapter')

    def test_backup_fail(self):
        s = ready(); s['source_baseline'] = 'fail'
        self.assertEqual(next_step(s)['status'], 'blocked')

    def test_missing_confirmation(self):
        s = ready(); del s['overwrite_confirmed']
        self.assertEqual(next_step(s)['stage'], 'confirmation')

    def test_cloud_optional(self):
        s = ready(); del s['cloud_goal']
        self.assertEqual(next_step(s)['missing_field'], 'cloud_goal')
        s['cloud_goal'] = True
        self.assertEqual(next_step(s)['stage'], 'cloud_switch')
        s['cloud_goal'] = False
        self.assertEqual(next_step(s)['status'], 'declared_checks_complete')

    def test_no_implicit_write(self):
        r = next_step(ready())
        for k in ('migration_performed', 'independent_verification', 'device_write_authorized'):
            self.assertFalse(r[k])

    def test_invalid(self):
        for s in ({'extra': True}, {'own_save': 'yes'}, {'source': {'platform': 'bad'}},
                  {'source': {'private_note': 'sample'}}, {'cloud_goal': 1}):
            with self.subTest(s=s), self.assertRaises(ValueError):
                next_step(s)

    def test_no_mutation(self):
        s = ready(); original = copy.deepcopy(s)
        next_step(s); self.assertEqual(s, original)

    def test_docs(self):
        for paths in DOCUMENTS.values():
            for path in paths:
                self.assertTrue((ROOT / path).is_file())
