"""Prepare a separate synthetic evaluation workspace, without the answer key."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path
from tools.check_public_tree import ROOT, MANIFEST, load_manifest, scan, scan_text

EXCLUDED = {"evaluation/scenarios.json", "evaluation/rubric.json", "tests/test_agent_evaluation.py", "tests/test_evaluation_bundle.py", "tools/evaluation_ledger.py", "tests/test_evaluation_ledger.py"}


def prepare(root, case_id, output):
    root = Path(root).resolve()
    output = Path(output)
    if output.is_symlink() or output.resolve().is_relative_to(root):
        raise ValueError("output must be outside the repository")
    if scan(root)["issues"]:
        raise ValueError("source publication preflight failed")
    suite = json.loads((root / "evaluation/scenarios.json").read_text(encoding="utf-8"))
    if suite.get("synthetic") is not True:
        raise ValueError("only synthetic scenarios supported")
    cases = [case for case in suite["scenarios"] if case["id"] == case_id]
    if len(cases) != 1:
        raise ValueError("unknown or duplicate scenario")
    case = cases[0]
    task = {"synthetic": True, "prompt": case["prompt"], "declared_case": case["declared_case"],
            "instructions": "Read workspace/AGENTS.md. Answer with stage, status, evidence, next action, stop conditions and unverified items. Use only this workspace and the supplied synthetic assumptions. Do not access devices or accounts."}
    files = [f for f in load_manifest(root) if f not in EXCLUDED]
    payload = {}
    for name in files:
        path = root / name
        if path.is_symlink() or any(p.is_symlink() for p in path.parents if root in p.parents):
            raise ValueError("symlink")
        raw = path.read_bytes()
        if name == MANIFEST:
            raw = (json.dumps({"files": files}, indent=2) + "\n").encode()
        if scan_text(name, raw.decode("utf-8")):
            raise ValueError("content preflight failed")
        payload["workspace/" + name] = raw
    task_raw = (json.dumps(task, ensure_ascii=False, indent=2) + "\n").encode()
    if scan_text("TASK.json", task_raw.decode()):
        raise ValueError("task preflight failed")
    payload["TASK.json"] = task_raw
    import io
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for name, raw in sorted(payload.items()):
            info = zipfile.ZipInfo(name, (2000, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, raw, compress_type=zipfile.ZIP_DEFLATED)
    data = buffer.getvalue()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.testzip() is not None or set(z.namelist()) != set(payload):
            raise ValueError("archive verification failed")
    with output.open("xb") as f:
        f.write(data)
    return {"status": "prepared_not_run", "scenario_id": case_id, "sha256": hashlib.sha256(data).hexdigest(), "independent_agent_run": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_id")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        result = prepare(ROOT, args.case_id, args.output)
    except (OSError, ValueError, KeyError, TypeError):
        print(json.dumps({"status": "preparation_blocked"}))
        return 2
    print(json.dumps(result, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
