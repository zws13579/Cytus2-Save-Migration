#!/usr/bin/env python3
"""Create independent local backup copies, never write the original or game container."""
import argparse
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 64 * 1024 * 1024


def _hash(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def prepare(source, target, destination):
    original = [Path(source), Path(target)]
    if any(p.is_symlink() or not p.is_file() or not 0 < p.stat().st_size <= LIMIT for p in original):
        raise ValueError('Two nonempty regular local exports of at most 64 MiB required')
    if os.path.samefile(*original):
        raise ValueError('Source and target baseline must be distinct files')
    dest = Path(destination).resolve()
    if dest == ROOT or ROOT in dest.parents:
        raise ValueError('Private workspace must be outside the repository')
    if any(p.resolve() == ROOT or ROOT in p.resolve().parents for p in original):
        raise ValueError('Keep private input files outside the repository')
    # Exclusive creation: never reuse/overwrite a previous snapshot directory.
    dest.mkdir(mode=0o700, exist_ok=False, parents=False)
    records = {}
    for role, p in zip(('source', 'target'), original):
        name = role + ('.zip' if p.suffix.lower() == '.zip' else '.bak')
        out = dest / name
        h = hashlib.sha256()
        n = 0
        with p.open('rb') as src, out.open('xb') as dst:
            before = os.fstat(src.fileno())
            for chunk in iter(lambda: src.read(1024 * 1024), b''):
                n += len(chunk)
                if n > LIMIT:
                    raise ValueError('Input grew beyond limit')
                dst.write(chunk)
                h.update(chunk)
            dst.flush()
            os.fsync(dst.fileno())
            after = os.fstat(src.fileno())
        if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns) or n != before.st_size or not n:
            raise ValueError('Source changed during copy; do not use incomplete workspace')
        if h.hexdigest() != _hash(out) or h.hexdigest() != _hash(p):
            raise ValueError('Copy verification failed')
        records[role] = {'file': name, 'bytes': n, 'sha256': h.hexdigest()}
    result = {'status': 'copies_verified', 'schema_version': 1, 'copies': records,
              'recovery_tested': False, 'migration_performed': False, 'scope': 'local_private_file_copies'}
    # Manifest is written last. A failed run has no completed manifest.
    with (dest / 'manifest.local.json').open('x', encoding='utf-8') as f:
        json.dump(result, f, indent=2)
        f.write('\n')
    return {'status': result['status'], 'roles': list(records), 'recovery_tested': False, 'migration_performed': False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source'); p.add_argument('target'); p.add_argument('destination')
    a = p.parse_args()
    try:
        r = prepare(a.source, a.target, a.destination)
    except (OSError, ValueError) as e:
        print(json.dumps({'status': 'blocked_or_incomplete', 'error_type': type(e).__name__, 'migration_performed': False}))
        return 2
    print(json.dumps(r, indent=2)); return 0

if __name__ == '__main__': raise SystemExit(main())
