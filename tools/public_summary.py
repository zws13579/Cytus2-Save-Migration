#!/usr/bin/env python3
"""Project a local acceptance report onto a minimal, review-only public summary."""
import argparse
import json
from pathlib import Path
from tools.validate_report import validate, CHECKS


def project(report, include_route=False):
    # Validate shape and consistency without propagating private note text.
    if not isinstance(report, dict) or not isinstance(report.get('checks'), dict):
        raise ValueError('invalid local report')
    clean = dict(report)
    clean['checks'] = {}
    for name, check in report['checks'].items():
        if not isinstance(check, dict) or not isinstance(check.get('note'), str):
            raise ValueError('invalid local check')
        note = check['note']
        if len(note) > 1000 or (check.get('status') == 'pass' and not note.strip()):
            raise ValueError('invalid local note')
        clean['checks'][name] = dict(check, note='Local evidence withheld.' if note.strip() else '')
    if validate(clean)['status'] != 'valid_format_and_consistency':
        raise ValueError('invalid local report')
    result = {
        'summary_version': 1,
        'overall_status': clean['overall_status'],
        'checks': {name: {'status': clean['checks'][name]['status'],
                         'evidence': ('reported' if clean['checks'][name]['evidence'] == 'observed'
                                      else clean['checks'][name]['evidence'])}
                   for name in sorted(CHECKS)},
        'independent_verification': False,
        'manual_review_required': True,
    }
    if include_route:
        result['route'] = {side: clean[side]['platform'] for side in ('source', 'target')}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report', type=Path)
    parser.add_argument('--include-route', action='store_true', help='Opt in to platform pair only; still review before sharing.')
    args = parser.parse_args()
    try:
        if args.report.stat().st_size > 65536:
            raise ValueError('report too large')
        result = project(json.loads(args.report.read_text(encoding='utf-8-sig')), args.include_route)
    except (OSError, ValueError, TypeError, KeyError):
        # Do not echo input data, file paths, or exceptions containing them.
        print(json.dumps({'status': 'invalid_local_report'}))
        return 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
