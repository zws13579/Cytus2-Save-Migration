#!/usr/bin/env python3
"""Compare three already available local BSON copies: baseline, no-change repeat, action.
Reports field-level patterns, never values or unknown field names. Does not infer causality.
"""
import argparse
from collections import Counter
import json
import struct
from tools.review_bson import GROUPS, parse
from tools.export_adapter import load_file
from tools.review_bson import LIMIT

KNOWN = {k: group for group, keys in GROUPS.items() for k in keys}
ABSENT = object()
PATTERNS = ('unchanged', 'action_associated', 'repeat_only', 'repeat_and_action', 'returned_to_baseline')


def compare(baseline, repeat, action):
    a, b, c = (parse(raw) for raw in (baseline, repeat, action))
    groups = {g: {} for g in GROUPS}
    unknown = Counter()
    totals = Counter()
    for k in sorted(a.keys() | b.keys() | c.keys()):
        x, y, z = (d.get(k, ABSENT) for d in (a, b, c))
        if x == y == z:
            pattern = 'unchanged'
        elif x == y:
            pattern = 'action_associated'
        elif y == z:
            pattern = 'repeat_only'
        elif x == z:
            pattern = 'returned_to_baseline'
        else:
            pattern = 'repeat_and_action'
        types = [None if v is ABSENT else v[0] for v in (x, y, z)]
        totals[pattern] += 1
        if k in KNOWN:
            groups[KNOWN[k]][k] = {'pattern': pattern, 'types': types}
        else:
            unknown[pattern] += 1
    return {'status': 'patterns_observed',
            'sample_field_counts': [len(a), len(b), len(c)],
            'pattern_counts': {k: totals[k] for k in PATTERNS},
            'known_field_patterns': groups,
            'unknown_field_pattern_counts': {k: unknown[k] for k in PATTERNS},
            'baseline_repeat_equal': a == b,
            'repeat_action_equal': b == c,
            'causality_verified': False,
            'sample_provenance_verified': False,
            'import_ready': False, 'migration_performed': False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('baseline', 'repeat', 'action'):
        p.add_argument(name)
    a = p.parse_args()
    try:
        result = compare(*(load_file(getattr(a, k), LIMIT) for k in ('baseline', 'repeat', 'action')))
    except (OSError, ValueError, struct.error) as exc:
        print(json.dumps({'status': 'blocked_or_invalid', 'error_type': type(exc).__name__, 'migration_performed': False}))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
