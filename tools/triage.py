#!/usr/bin/env python3
"""Select the next read-only diagnostic from declared observations, not device actions."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKS = ('environment', 'export_recovery', 'tool_runtime', 'framing',
          'public_integrity', 'content', 'mapping', 'target_interface',
          'local_acceptance', 'cloud_upload', 'cloud_identity', 'cross_device_restore')
STATES = ('unknown', 'pass', 'fail', 'unavailable')
GOALS = {'plan': 7, 'local': 8, 'cloud_upload': 9, 'cloud_identity': 10, 'restore': 11}


def triage(case):
    if not isinstance(case, dict) or set(case) != {'schema_version', 'goal', 'official_route', 'transfer_observed', 'checks'}:
        raise ValueError('Invalid case fields')
    if type(case['schema_version']) is not int or case['schema_version'] != 1:
        raise ValueError('Unsupported case version')
    if case['goal'] not in GOALS or case['official_route'] not in ('unknown', 'available', 'unavailable'):
        raise ValueError('Invalid goal or official route')
    if type(case['transfer_observed']) is not bool:
        raise ValueError('Invalid transfer observation')
    checks = case['checks']
    if not isinstance(checks, dict) or set(checks) != set(CHECKS) or any(v not in STATES for v in checks.values()):
        raise ValueError('Invalid check states')
    playbook = json.loads((ROOT / 'knowledge/methodology/triage-rules.json').read_text(encoding='utf-8'))
    def result(status, stage, state, skipped=()):
        rule = playbook['rules'].get(stage)
        return {'status': status, 'stage': stage, 'declared_state': state,
                'diagnostic': rule, 'skipped_optional_checks': list(skipped),
                'basis': 'declared_observations_only', 'independent_verification': False,
                'import_ready': False, 'migration_performed': False}
    # Environment is required even for a supported in-game route. Official routes
    # do not depend on plaintext or access to private application data.
    if checks['environment'] != 'pass':
        return result('investigate', 'environment', checks['environment'])
    if case['official_route'] == 'unknown':
        return result('investigate', 'official_route', 'unknown')
    if checks['export_recovery'] != 'pass':
        return result('investigate', 'export_recovery', checks['export_recovery'])
    if case['goal'] != 'plan' and case['transfer_observed']:
        # A prior transfer observation allows post-transfer diagnosis, not authorization.
        for stage in CHECKS[8:GOALS[case['goal']]+1]:
            state = checks[stage]
            if state != 'pass':
                return result('blocked_missing_input' if state == 'unavailable' else 'investigate', stage, state, CHECKS[2:8])
        return result('declared_goal_checks_complete', 'acceptance_review', 'pass', CHECKS[2:8])
    if case['official_route'] == 'available':
        # A declaration never authorizes a transfer. Delegate confirmation to session.
        return result('use_official_workflow', 'official_workflow', 'available', CHECKS[2:8])
    skipped = []
    for stage in CHECKS[2:8]:
        state = checks[stage]
        if stage == 'public_integrity' and state == 'unavailable':
            skipped.append(stage)
            continue
        if state != 'pass':
            return result('blocked_missing_input' if state == 'unavailable' else 'investigate', stage, state, skipped)
        if stage == 'target_interface':
            # Even a positive declaration cannot bypass the missing implementation.
            return result('requires_independent_interface_review', stage, state, skipped)
    return result('review_required', 'target_interface', checks['target_interface'], skipped)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('case', type=Path)
    a = p.parse_args()
    try:
        with a.case.open('rb') as f:
            raw = f.read(65537)
        if len(raw) > 65536:
            raise ValueError('Case too large')
        result = triage(json.loads(raw.decode('utf-8-sig')))
    except (OSError, ValueError, TypeError, KeyError):
        print(json.dumps({'status': 'invalid_input', 'import_ready': False, 'migration_performed': False}))
        return 2
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
