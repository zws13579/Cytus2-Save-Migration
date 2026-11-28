import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from tools.prepare_evaluation import prepare, EXCLUDED
from tools.check_public_tree import scan, load_manifest

ROOT = Path(__file__).resolve().parents[1]

class EvaluationBundleTests(unittest.TestCase):
    def test_all_cases_isolated(self):
        suite = json.loads((ROOT / "evaluation/scenarios.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as d:
            for case in suite["scenarios"]:
                path = Path(d) / (case["id"] + ".zip")
                result = prepare(ROOT, case["id"], path)
                self.assertEqual(result["status"], "prepared_not_run")
                self.assertFalse(result["independent_agent_run"])
                with zipfile.ZipFile(path) as z:
                    self.assertIsNone(z.testzip())
                    names = set(z.namelist())
                    self.assertEqual(names, {"TASK.json"} | {"workspace/"+f for f in load_manifest(ROOT) if f not in EXCLUDED})
                    task = json.loads(z.read("TASK.json"))
                    self.assertEqual(task["prompt"], case["prompt"])
                    self.assertEqual(task["declared_case"], case["declared_case"])
                    self.assertNotIn("expected_stage", task)
                    self.assertNotIn("expected_status", task)
                    self.assertNotIn("manual_criteria", task)
                    if case == suite["scenarios"][0]:
                        z.extractall(Path(d) / "check")
            self.assertFalse(scan(Path(d) / "check/workspace")["issues"])

    def test_unknown_case_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "test.zip"
            with self.assertRaises(ValueError):
                prepare(ROOT, "not-a-case", output)
            self.assertFalse(output.exists())

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "test.zip"
            output.write_bytes(b"keep")
            with self.assertRaises(FileExistsError):
                prepare(ROOT, "first-contact", output)
            self.assertEqual(output.read_bytes(), b"keep")

    def test_no_inside_output(self):
        with self.assertRaises(ValueError):
            prepare(ROOT, "first-contact", ROOT / "test.zip")

    def test_reproducible(self):
        with tempfile.TemporaryDirectory() as d:
            a = Path(d) / "a.zip"
            b = Path(d) / "b.zip"
            self.assertEqual(prepare(ROOT, "first-contact", a), prepare(ROOT, "first-contact", b))
            self.assertEqual(a.read_bytes(), b.read_bytes())
