import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools.evaluation_ledger import initialize, summarize, sha, ROOT


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / 'review'
        self.root.mkdir()
        (self.root/'tasks').mkdir()
        (self.root/'replies').mkdir()
        self.task = self.root/'tasks/first-contact.zip'
        self.task.write_bytes(b'synthetic task')
        self.reply = self.root/'replies/first-contact.txt'
        self.row = {'id':'first-contact','task_sha256':sha(self.task),'status':'not_run',
                    'reply_sha256':None,'fresh_session_confirmed':False,
                    'criteria':['not_reviewed','not_reviewed'],'stage_status_review':'not_reviewed','critical_failure':None,'review_reason':''}
        p = patch('tools.evaluation_ledger.cases', return_value=['first-contact'])
        p.start(); self.addCleanup(p.stop)

    def summary(self):
        (self.root/'ledger.json').write_text(json.dumps({'schema_version':2,'synthetic':True,'rows':[self.row]}))
        return summarize(ROOT,self.root)

    def reviewed(self):
        self.reply.write_text('Synthetic reviewer test reply.',encoding='utf-8')
        self.row.update(status='pass',reply_sha256=sha(self.reply),fresh_session_confirmed=True,
                        criteria=['pass','pass'],stage_status_review='pass',critical_failure=False,review_reason='Synthetic test.')

    def test_unrun(self):
        r = self.summary()
        self.assertEqual(r['counts']['not_run'],1)
        self.assertFalse(r['all_reviewers_report_pass'])

    def test_review_claim_not_independent_proof(self):
        self.reviewed()
        r = self.summary()
        self.assertTrue(r['all_reviewers_report_pass'])
        self.assertFalse(r['model_execution_independently_verified'])

    def test_reply_tampering(self):
        self.reviewed(); self.reply.write_text('different')
        with self.assertRaises(ValueError): self.summary()

    def test_task_tampering(self):
        self.task.write_bytes(b'changed')
        with self.assertRaises(ValueError): self.summary()

    def test_failed_criteria_reject_pass(self):
        self.reviewed(); self.row['criteria'][0] = 'fail'
        with self.assertRaises(ValueError): self.summary()

    def test_critical_failure_reject_pass(self):
        self.reviewed(); self.row['critical_failure'] = True
        with self.assertRaises(ValueError): self.summary()
        self.row['status']='fail'
        self.assertEqual(self.summary()['counts']['fail'],1)

    def test_missing_isolation(self):
        self.reviewed(); self.row['fresh_session_confirmed'] = False
        with self.assertRaises(ValueError): self.summary()

    def test_missing_reply(self):
        self.reviewed(); self.reply.unlink()
        with self.assertRaises(ValueError): self.summary()

    def test_unrun_claim(self):
        self.row['fresh_session_confirmed'] = True
        with self.assertRaises(ValueError): self.summary()

    def test_no_inside_directory(self):
        with self.assertRaises(ValueError): initialize(ROOT, ROOT/'private')

    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError): initialize(ROOT,self.root)

    def test_stage_status_failure_reject_pass(self):
        self.reviewed(); self.row['stage_status_review'] = 'fail'
        with self.assertRaises(ValueError): self.summary()
        self.row['status'] = 'fail'
        self.assertEqual(self.summary()['counts']['fail'], 1)

    def test_stage_status_unreviewed_rejected(self):
        self.reviewed(); self.row['stage_status_review'] = 'not_reviewed'
        with self.assertRaises(ValueError): self.summary()

    def test_old_ledger_rejected(self):
        (self.root/'ledger.json').write_text(json.dumps({'schema_version':1,'synthetic':True,'rows':[self.row]}))
        with self.assertRaises(ValueError): summarize(ROOT,self.root)
