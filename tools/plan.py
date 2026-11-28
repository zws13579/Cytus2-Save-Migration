#!/usr/bin/env python3
"""Read-only historical route lookup; never performs migration."""
import argparse
import json
from pathlib import Path


def plan(source, target, source_version=None, target_version=None):
    matrix = json.loads((Path(__file__).resolve().parents[1] / 'compatibility.json').read_text(encoding='utf-8'))
    platforms = matrix['platforms']
    if source not in platforms or target not in platforms:
        raise ValueError('Unknown platform; use a channel identifier from compatibility.json')
    route = next(r for r in matrix['routes'] if r['source'] == source and r['target'] == target)
    def version_state(actual, historical):
        if not actual or actual == 'unknown' or not historical:
            return 'unknown'
        return 'matches_historical' if actual == historical else 'different'
    chain = next((c for c in matrix['historical_chains'] if c['platforms'][0] == source and c['platforms'][-1] == target), None)
    return {'route': route, 'historical_chain': chain['platforms'] if chain else [],
            'historical_chain_evidence': chain,
            'chain_target_version_status': version_state(target_version, chain['target_version']) if chain else 'not_applicable',
            'source_version_status': version_state(source_version, route['source_version']),
            'target_version_status': version_state(target_version, route['target_version']),
            'official_transfer': 'check_app_and_account',
            'manual_import': 'blocked_no_public_adapter',
            'next_step': 'collect_environment_and_verify_official_transfer_then_backup',
            'migration_performed': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('target')
    parser.add_argument('--source-version')
    parser.add_argument('--target-version')
    args = parser.parse_args()
    try:
        result = plan(args.source, args.target, args.source_version, args.target_version)
    except ValueError as e:
        parser.error(str(e))
    print(json.dumps(result, ensure_ascii=True, indent=2))

if __name__ == '__main__':
    main()
