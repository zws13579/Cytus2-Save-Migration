#!/usr/bin/env python3
"""Evaluate declared migration checkpoints; no device actions or writes."""
import argparse
import json
import re
from pathlib import Path
from tools.plan import plan

PLATFORMS = ('android_taptap', 'android_play', 'ios_sideload', 'ios_appstore')
FIELDS = {
    'source', 'target', 'own_save', 'same_device', 'official_route',
    'source_baseline', 'target_baseline', 'source_recovery', 'target_recovery',
    'overwrite_confirmed', 'official_transfer', 'local_progress', 'restart',
    'self_save', 'cloud_goal', 'cloud_switch', 'cloud_upload', 'incident'
}
CHECKS = ('source_baseline', 'target_baseline', 'source_recovery', 'target_recovery',
          'official_transfer', 'local_progress', 'restart', 'self_save', 'cloud_switch', 'cloud_upload')
STATES = ('pass', 'fail', 'unknown')

def evaluate(s):
    if not isinstance(s, dict) or set(s) != FIELDS:
        raise ValueError('Session fields must exactly match examples/session.json')
    for k in ('own_save', 'same_device', 'overwrite_confirmed', 'cloud_goal'):
        if type(s[k]) is not bool:
            raise ValueError(f'{k} must be boolean')
    for k in ('source', 'target'):
        p = s[k]
        if not isinstance(p, dict) or set(p) != {'platform', 'version'} or p['platform'] not in PLATFORMS:
            raise ValueError(f'Invalid {k} platform record')
        if not isinstance(p['version'], str) or not re.fullmatch(r'unknown|[0-9]+(?:\.[0-9]+){1,3}', p['version']):
            raise ValueError(f'Invalid {k} version')
    for k in CHECKS:
        if s[k] not in STATES:
            raise ValueError(f'Invalid {k} state')
    if s['official_route'] not in ('available', 'unavailable', 'unknown') or s['incident'] not in ('none', 'cloud_auth', 'conflict', 'empty_save', 'other'):
        raise ValueError('Invalid route or incident')
    route = plan(s['source']['platform'], s['target']['platform'], s['source']['version'], s['target']['version'])
    def result(stage, status, next_action):
        return {'stage': stage, 'status': status, 'next_action': next_action,
                'route': route, 'basis': 'user_or_agent_declared_checkpoints',
                'independent_verification': False, 'migration_performed': False}
    if not s['own_save']:
        return result('scope', 'blocked', 'confirm_player_ownership')
    if s['incident'] != 'none':
        return result('incident', 'blocked', 'preserve_current_state_and_investigate')
    if 'unknown' in (s['source']['version'], s['target']['version']):
        return result('environment', 'pending', 'identify_exact_game_versions')
    if s['official_route'] == 'unknown':
        return result('official_route', 'pending', 'check_actual_in_game_transfer_and_account')
    for k in ('source_baseline', 'target_baseline', 'source_recovery', 'target_recovery'):
        if s[k] != 'pass':
            return result('backup', 'blocked' if s[k]=='fail' else 'pending', 'verify_'+k)
    if s['official_route'] == 'unavailable':
        return result('manual_import', 'blocked', 'no_public_import_adapter')
    if not s['overwrite_confirmed']:
        return result('confirmation', 'pending', 'show_direction_and_get_specific_confirmation')
    for k in ('official_transfer', 'local_progress', 'restart', 'self_save'):
        if s[k] != 'pass':
            return result(k, 'blocked' if s[k]=='fail' else 'pending', 'verify_'+k)
    if s['cloud_goal']:
        for k in ('cloud_switch', 'cloud_upload'):
            if s[k] != 'pass':
                return result(k, 'blocked' if s[k]=='fail' else 'pending', 'verify_'+k)
    return result('closeout', 'declared_checks_complete', 'write_acceptance_report_with_unverified_items')

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('session'); a=p.parse_args()
    try:
        data=json.loads(Path(a.session).read_text(encoding='utf-8-sig'))
        r=evaluate(data)
    except (OSError, ValueError, TypeError, KeyError) as e:
        print(json.dumps({'status':'invalid_input','error_type':type(e).__name__})); return 2
    print(json.dumps(r,ensure_ascii=True,indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())
