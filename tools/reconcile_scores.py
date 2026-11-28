#!/usr/bin/env python3
"""Reconcile observed score samples using explicitly confirmed chart mappings.
Outputs a neutral evidence plan, not an importable save or a game-specific adapter.
"""
import argparse
import json
from pathlib import Path
from tools.compare_progress import index


def key(x):
    if not isinstance(x, dict) or set(x) != {'chart','difficulty'}:
        raise ValueError('Mapping endpoint must identify one chart/difficulty')
    return next(iter(index({'scores':[dict(x, score=0)]})))


def reconcile(source, target, mapping):
    a, b = index(source), index(target)
    if not isinstance(mapping, dict) or set(mapping) != {'mappings'} or not isinstance(mapping['mappings'], list) or len(mapping['mappings']) > 10000:
        raise ValueError('Expected explicit mapping list')
    a_index, b_index = {k:i for i,k in enumerate(a)}, {k:i for i,k in enumerate(b)}
    used_source, used_target = set(), set()
    rows = []
    for r in mapping['mappings']:
        if not isinstance(r,dict) or set(r) != {'source','target','relationship'} or r['relationship'] not in ('confirmed_same_chart','unverified'):
            raise ValueError('Invalid mapping record')
        s, t = key(r['source']), key(r['target'])
        if s not in a or s in used_source or t in used_target:
            raise ValueError('Missing source or ambiguous mapping')
        used_source.add(s); used_target.add(t)
        if r['relationship'] == 'unverified': action = 'review_mapping'
        elif t not in b: action = 'review_target_chart_availability'
        elif a[s] > b[t]: action = 'source_score_higher'
        elif a[s] < b[t]: action = 'preserve_higher_target'
        else: action = 'equal'
        # Indexes refer to local observations; no account/identity data.
        rows.append({'source_index': a_index[s], 'target_index': b_index.get(t),
                     'action': action})
    counts = {name: sum(x['action']==name for x in rows) for name in ('review_mapping','review_target_chart_availability','source_score_higher','preserve_higher_target','equal')}
    missing = len(a)-len(used_source)
    return {'status': 'not_tested' if not a else 'review_required' if missing or counts['review_mapping'] or counts['review_target_chart_availability'] else 'sample_plan_complete',
            'source_count':len(a), 'target_count':len(b), 'unmapped_source_count':missing,
            'unmapped_source_indices':[i for i,s in enumerate(a) if s not in used_source],
            'unmapped_target_count':len(b.keys()-used_target), 'counts':counts, 'rows':rows,
            'scope':'explicitly_mapped_observed_score_subset_only', 'index_base':0,
            'mapping_independently_verified':False, 'import_ready':False, 'migration_performed':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('source','target','mapping'): p.add_argument(n)
    a=p.parse_args()
    def load(x):
        with Path(x).open('rb') as f: data=f.read(8*1024*1024+1)
        if len(data)>8*1024*1024: raise ValueError('Input too large')
        return json.loads(data.decode('utf-8-sig'))
    try: r=reconcile(*map(load,(a.source,a.target,a.mapping)))
    except (OSError,ValueError,TypeError) as e:
        print(json.dumps({'status':'invalid_input','error_type':type(e).__name__})); return 2
    print(json.dumps(r,indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())
