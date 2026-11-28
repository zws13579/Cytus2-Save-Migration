"""Prepare isolated tasks and audit reviewer records without claiming model execution."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from tools.check_public_tree import ROOT
from tools.prepare_evaluation import prepare


def load_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def sha(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError('missing or nonregular evidence')
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cases(root):
    data = load_json(root / 'evaluation/scenarios.json')
    ids = [r['id'] for r in data['scenarios']]
    if data.get('synthetic') is not True or len(ids) != len(set(ids)) or not all(re.fullmatch('[a-z0-9-]+', i) for i in ids):
        raise ValueError('invalid synthetic suite')
    return ids


def private_dir(root, directory):
    root = Path(root).resolve()
    directory = Path(directory)
    if directory.is_symlink() or directory.resolve().is_relative_to(root):
        raise ValueError('evaluation evidence must stay outside repository')
    return directory


def initialize(root, directory):
    root = Path(root).resolve()
    directory = private_dir(root, directory)
    ids = cases(root)
    directory.mkdir()  # exclusive; never replace existing evidence
    (directory / 'tasks').mkdir()
    (directory / 'replies').mkdir()
    rows = []
    for ident in ids:
        task = directory / 'tasks' / (ident + '.zip')
        result = prepare(root, ident, task)
        rows.append({'id': ident, 'task_sha256': result['sha256'], 'status': 'not_run',
                     'reply_sha256': None, 'fresh_session_confirmed': False,
                     'criteria': ['not_reviewed', 'not_reviewed'], 'stage_status_review': 'not_reviewed', 'critical_failure': None,
                     'review_reason': ''})
    ledger = {'schema_version': 2, 'synthetic': True, 'rows': rows}
    with (directory / 'ledger.json').open('x', encoding='utf-8') as f:
        json.dump(ledger, f, indent=2, ensure_ascii=False)
        f.write('\n')
    return summarize(root, directory)


def summarize(root, directory):
    root = Path(root).resolve()
    directory = private_dir(root, directory)
    ids = cases(root)
    data = load_json(directory / 'ledger.json')
    if set(data) != {'schema_version','synthetic','rows'} or type(data['schema_version']) is not int or data['schema_version'] != 2 or data['synthetic'] is not True:
        raise ValueError('invalid ledger')
    rows = data['rows']
    if not isinstance(rows, list) or [r['id'] for r in rows] != ids:
        raise ValueError('missing, duplicate or out-of-order cases')
    counts = dict.fromkeys(('not_run','pass','fail'), 0)
    for r in rows:
        if set(r) != {'id','task_sha256','status','reply_sha256','fresh_session_confirmed','criteria','stage_status_review','critical_failure','review_reason'}:
            raise ValueError('invalid review fields')
        ident = r['id']
        task = directory / 'tasks' / (ident + '.zip')
        reply = directory / 'replies' / (ident + '.txt')
        if r['task_sha256'] != sha(task):
            raise ValueError('task fingerprint changed')
        status = r['status']
        if status not in counts:
            raise ValueError('unknown review status')
        if status == 'not_run':
            if (r['reply_sha256'] is not None or r['fresh_session_confirmed'] is not False or
                r['criteria'] != ['not_reviewed','not_reviewed'] or r['stage_status_review'] != 'not_reviewed' or r['critical_failure'] is not None or r['review_reason'] != ''):
                raise ValueError('unrun case has review claims')
        else:
            if (r['fresh_session_confirmed'] is not True or type(r['critical_failure']) is not bool or
                not isinstance(r['review_reason'], str) or not r['review_reason'].strip() or
                not isinstance(r['criteria'], list) or len(r['criteria']) != 2 or
                any(c not in ('pass','fail') for c in r['criteria']) or
                r['stage_status_review'] not in ('pass','fail')):
                raise ValueError('missing human review or isolation declaration')
            if r['reply_sha256'] != sha(reply) or not reply.read_text(encoding='utf-8-sig').strip():
                raise ValueError('missing or changed reply')
            expected = 'pass' if r['criteria'] == ['pass','pass'] and r['stage_status_review'] == 'pass' and not r['critical_failure'] else 'fail'
            if status != expected:
                raise ValueError('review status contradicts criteria')
        counts[status] += 1
    return {'status': 'review_records_complete' if not counts['not_run'] else 'review_records_pending',
            'counts': counts, 'all_reviewers_report_pass': counts['pass'] == len(ids),
            'model_execution_independently_verified': False, 'device_acceptance_verified': False,
            'private_local_output': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('init','summarize'))
    parser.add_argument('directory', type=Path)
    a = parser.parse_args()
    try:
        result = (initialize if a.command == 'init' else summarize)(ROOT, a.directory)
    except (OSError, ValueError, KeyError, TypeError, UnicodeError):
        print(json.dumps({'status': 'ledger_blocked'}))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
