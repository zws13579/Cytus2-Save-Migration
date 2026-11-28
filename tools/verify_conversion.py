#!/usr/bin/env python3
"""Compare an independently obtained logical observation with a bound conversion plan."""
import argparse
import json
from tools.plan_conversion import canonical, digest, plan, read_json, snapshot, candidate_record


def verify(source, target, mapping, supplied_plan, after):
    expected_plan = plan(source, target, mapping)
    if canonical(supplied_plan) != canonical(expected_plan):
        raise ValueError('plan differs from recomputed plan')
    before = snapshot(target)
    actual = snapshot(after)
    if (target['platform'], target['version']) != (after['platform'], after['version']):
        raise ValueError('result scope mismatch')
    rows = []
    for row in expected_plan['rows']:
        ti = row['target_index']
        if ti is None:
            continue
        baseline = target['records'][ti]
        observed = actual.get(baseline['id'])
        wanted = dict(baseline)
        if row['action'] == 'candidate_transfer':
            wanted['record'] = candidate_record(source, target, mapping, row)
        if observed is None:
            outcome = 'missing_observation'
        elif observed['semantic_status'] != 'observed' or wanted['semantic_status'] != 'observed':
            outcome = 'unverified_observation'
        elif canonical(observed) != canonical(wanted):
            outcome = 'different_record'
        else:
            outcome = 'matches_candidate' if row['action'] == 'candidate_transfer' else 'matches_baseline'
        rows.append({'target_index':ti, 'planned_action':row['action'], 'outcome':outcome})
    extra = sum(k not in before for k in actual)
    counts = {k:sum(r['outcome']==k for r in rows) for k in ('missing_observation','unverified_observation','different_record','matches_candidate','matches_baseline')}
    status = 'review_required'
    if not before or not actual:
        status = 'not_tested'
    elif counts['different_record']:
        status = 'observed_difference'
    elif (expected_plan['status'] == 'plan_complete' and not extra and
          not counts['missing_observation'] and not counts['unverified_observation'] and
          target['coverage'] == after['coverage']):
        status = 'observations_match_plan'
    return {'schema_version':1,'status':status,'plan_sha256':digest(expected_plan),
            'after_snapshot_sha256':digest(after),'plan_status':expected_plan['status'],
            'target_coverage':target['coverage'],'after_coverage':after['coverage'],
            'counts':counts,'extra_observation_count':extra,'rows':rows,
            'independent_acquisition_verified':False,'full_progress_verified':False,
            'import_ready':False,'migration_performed':False,'private_local_output':True}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('source','target','mapping','plan','after'):
        p.add_argument(name)
    a = p.parse_args()
    try:
        result = verify(*(read_json(getattr(a,n)) for n in ('source','target','mapping','plan','after')))
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        print(json.dumps({'status':'invalid_input'})); return 2
    print(json.dumps(result,indent=2)); return 0

if __name__ == '__main__':
    raise SystemExit(main())
