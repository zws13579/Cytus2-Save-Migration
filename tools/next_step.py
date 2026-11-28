#!/usr/bin/env python3
"""Read a partial private session and select one next action; never writes files."""
import argparse
import json
from pathlib import Path
from tools.session import evaluate, FIELDS, CHECKS

DEFAULTS = {**dict.fromkeys(CHECKS, 'unknown'),
            'source': {'platform': 'android_play', 'version': 'unknown'},
            'target': {'platform': 'android_play', 'version': 'unknown'},
            'own_save': False, 'same_device': False, 'overwrite_confirmed': False,
            'cloud_goal': False, 'official_route': 'unknown', 'incident': 'none'}

# These are validation placeholders, not observations. No action uses a placeholder
# for a missing fact when the fact is required at that checkpoint.
DOCUMENTS = {
    'scope': ['workflows/quick-start.md'],
    'incident': ['workflows/troubleshooting.md'],
    'environment': ['workflows/platform-notes.md'],
    'official_route': ['workflows/session.md', 'workflows/platform-notes.md'],
    'backup': ['workflows/local-tools.md', 'workflows/session.md'],
    'manual_import': ['knowledge/methodology/README.md', 'knowledge/technical/index.json'],
    'confirmation': ['workflows/session.md'],
    'official_transfer': ['workflows/session.md'],
    'local_progress': ['knowledge/acceptance.md'],
    'restart': ['knowledge/acceptance.md'],
    'self_save': ['knowledge/acceptance.md'],
    'cloud_goal': ['workflows/quick-start.md'],
    'cloud_switch': ['knowledge/technical/cloud-evidence.md'],
    'cloud_upload': ['knowledge/technical/cloud-evidence.md'],
    'closeout': ['knowledge/acceptance.md', 'schemas/acceptance.schema.json'],
}


def next_step(partial):
    if not isinstance(partial, dict) or not set(partial) <= FIELDS:
        raise ValueError('Invalid partial session fields')
    given = {k: v for k, v in partial.items() if v is not None}
    # Partial platform records are allowed. Validate all provided values first.
    projected = {**DEFAULTS, **given}
    for side in ('source', 'target'):
        if side in given:
            value = given[side]
            if not isinstance(value, dict) or not set(value) <= {'platform', 'version'}:
                raise ValueError('Invalid partial platform record')
            projected[side] = {**DEFAULTS[side], **{k: v for k, v in value.items() if v is not None}}
    checked = evaluate(projected)

    def result(stage, status, action, field=None):
        return {'stage': stage, 'status': status, 'next_action': action,
                'missing_field': field, 'read_next': DOCUMENTS[stage],
                'basis': 'declared_checkpoints_only', 'independent_verification': False,
                'migration_performed': False, 'device_write_authorized': False}

    # An ongoing incident takes precedence over intake; no further transfer actions.
    if given.get('incident', 'none') != 'none':
        return result('incident', 'blocked', 'preserve_current_state_and_investigate')
    if 'incident' not in given:
        return result('incident', 'pending', 'ask_if_current_incident', 'incident')
    if 'own_save' not in given:
        return result('scope', 'pending', 'ask_player_ownership', 'own_save')
    if not given['own_save']:
        return result('scope', 'blocked', 'confirm_player_ownership')
    for side in ('source', 'target'):
        for key in ('platform', 'version'):
            value = given.get(side, {}).get(key)
            if value is None:
                return result('environment', 'pending', 'ask_'+side+'_'+key, side+'.'+key)
            if key == 'version' and value == 'unknown':
                return result('environment', 'pending', 'guide_check_'+side+'_version', side+'.version')
    if 'same_device' not in given:
        return result('environment', 'pending', 'ask_same_device', 'same_device')
    # Once the local path is done, ask about cloud only if not already answered.
    if checked['stage'] == 'closeout' and 'cloud_goal' not in given:
        return result('cloud_goal', 'pending', 'ask_cloud_goal', 'cloud_goal')
    return result(checked['stage'], checked['status'], checked['next_action'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('session', type=Path)
    args = parser.parse_args()
    try:
        result = next_step(json.loads(args.session.read_text(encoding='utf-8-sig')))
    except (OSError, ValueError, TypeError, KeyError):
        print(json.dumps({'status': 'invalid_input'}))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
