import json
import unittest
from pathlib import Path
from tools.triage import CHECKS, ROOT, triage

class TriageTests(unittest.TestCase):
    def case(self):
        return {'schema_version': 1, 'goal': 'plan', 'official_route': 'unavailable',
                'transfer_observed': False, 'checks': dict.fromkeys(CHECKS, 'pass')}

    def test_environment_precedes_route(self):
        c = self.case(); c['checks']['environment'] = 'unknown'
        self.assertEqual(triage(c)['stage'], 'environment')

    def test_official_route_unknown(self):
        c = self.case(); c['official_route'] = 'unknown'
        self.assertEqual(triage(c)['stage'], 'official_route')

    def test_official_does_not_require_plaintext(self):
        c = self.case(); c['official_route'] = 'available'; c['checks']['content'] = 'unavailable'
        self.assertEqual(triage(c)['status'], 'use_official_workflow')
        self.assertFalse(triage(c)['import_ready'])

    def test_backup_before_official_workflow(self):
        c = self.case(); c['official_route'] = 'available'; c['checks']['export_recovery'] = 'unknown'
        self.assertEqual(triage(c)['stage'], 'export_recovery')

    def test_runtime_before_format(self):
        c = self.case(); c['checks'].update(tool_runtime='fail', framing='fail')
        self.assertEqual(triage(c)['stage'], 'tool_runtime')

    def test_unavailable_public_key_not_pass(self):
        c = self.case(); c['checks']['public_integrity'] = 'unavailable'
        result = triage(c)
        self.assertIn('public_integrity', result['skipped_optional_checks'])
        self.assertEqual(result['stage'], 'target_interface')

    def test_failed_signature_not_skipped(self):
        c = self.case(); c['checks']['public_integrity'] = 'fail'
        self.assertEqual(triage(c)['stage'], 'public_integrity')

    def test_missing_content_blocked(self):
        c = self.case(); c['checks']['content'] = 'unavailable'
        self.assertEqual(triage(c)['status'], 'blocked_missing_input')

    def test_all_pass_does_not_authorize_import(self):
        r = triage(self.case())
        self.assertEqual(r['status'], 'requires_independent_interface_review')
        self.assertFalse(r['import_ready']); self.assertFalse(r['migration_performed'])

    def test_cloud_goal_requires_local_acceptance(self):
        c = self.case(); c.update(goal='cloud_identity', transfer_observed=True)
        c['checks'].update(local_acceptance='unknown', cloud_identity='fail')
        self.assertEqual(triage(c)['stage'], 'local_acceptance')

    def test_cloud_upload_does_not_claim_identity(self):
        c = self.case(); c.update(goal='cloud_upload', transfer_observed=True)
        c['checks']['cloud_identity'] = 'unknown'
        r = triage(c)
        self.assertEqual(r['status'], 'declared_goal_checks_complete')
        self.assertFalse(r['independent_verification'])

    def test_restore_not_implied_by_upload(self):
        c = self.case(); c.update(goal='restore', transfer_observed=True)
        c['checks']['cross_device_restore'] = 'unknown'
        self.assertEqual(triage(c)['stage'], 'cross_device_restore')

    def test_no_post_transfer_diagnosis_without_observation(self):
        c = self.case(); c['goal'] = 'restore'
        self.assertEqual(triage(c)['stage'], 'target_interface')

    def test_no_private_extra_fields(self):
        c = self.case(); c['note'] = 'private'
        with self.assertRaises(ValueError): triage(c)
        c = self.case(); c['checks']['environment'] = 'other'
        with self.assertRaises(ValueError): triage(c)

    def test_references_exist(self):
        directory = ROOT / 'knowledge/methodology'
        rules = json.loads((directory/'triage-rules.json').read_text(encoding='utf-8'))['rules']
        for rule in rules.values():
            self.assertTrue((directory / rule['reference']).is_file())

    def test_example(self):
        c = json.loads((ROOT/'examples/revalidation-case.json').read_text(encoding='utf-8'))
        self.assertEqual(triage(c)['stage'], 'environment')
