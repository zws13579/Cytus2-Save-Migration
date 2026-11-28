#!/usr/bin/env python3
"""Inspect a user-provided raw save or ZIP and optionally check a trusted public key.
No extraction to a game directory, decryption, signing or import.
"""
import argparse
import io
import json
import stat
from pathlib import Path, PurePosixPath
import zipfile
from tools.audit_save import LIMIT, structure
from tools.verify_signature import verify


def load_file(path, limit=LIMIT):
    p = Path(path)
    if p.is_symlink() or not p.is_file():
        raise ValueError('Expected regular non-symlink file')
    with p.open('rb') as f:
        data = f.read(limit + 1)
    if not data or len(data) > limit:
        raise ValueError('Input size outside allowed range')
    return data


def read_export(data):
    if not data or len(data) > LIMIT:
        raise ValueError('Input size outside allowed range')
    if not zipfile.is_zipfile(io.BytesIO(data)):
        # A damaged ZIP must not silently be interpreted as a raw save.
        if data.startswith(b'PK'):
            raise ValueError('Damaged ZIP')
        return data, [], 'raw'
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        entries = z.infolist()
        if len(entries) > 5000 or sum(i.file_size for i in entries) > LIMIT:
            raise ValueError('Archive exceeds limits')
        seen = set()
        mains, backups = [], []
        for info in entries:
            name = info.filename.replace('\\', '/')
            p = PurePosixPath(name)
            # No extraction, but reject ambiguous paths and nonregular members.
            if not name or p.is_absolute() or ':' in name or '..' in p.parts or not p.parts:
                raise ValueError('Unsafe archive member path')
            key = '/'.join(p.parts).casefold()
            if key in seen:
                raise ValueError('Ambiguous duplicate normalized member')
            seen.add(key)
            mode = stat.S_IFMT(info.external_attr >> 16)
            if info.flag_bits & 1 or mode not in (0, stat.S_IFREG, stat.S_IFDIR):
                raise ValueError('Unsupported archive member')
            if info.is_dir():
                continue
            if p.name == 'save_data_00':
                mains.append((p, info))
            elif len(p.parts) >= 2 and p.parts[-2] == 'SaveBackups':
                backups.append((p, info))
        if len(mains) != 1:
            raise ValueError('Expected exactly one main save')
        main_path, main_info = mains[0]
        if any(p.parent.parent != main_path.parent for p, _ in backups):
            raise ValueError('Backup not in same container export')
        if z.testzip() is not None:
            raise ValueError('ZIP CRC failure')
        return z.read(main_info), [(p.name, z.read(i)) for p, i in backups], 'zip'


def inspect(data, public_pem=None):
    main, backups, kind = read_export(data)
    main_layout = structure(main)['matches_observed_outer_layout']
    rows = []
    for _, raw in backups:
        row = {'bytes': len(raw), 'equal_to_main': raw == main,
               'observed_layout': structure(raw)['matches_observed_outer_layout']}
        rows.append(row)
    signature = 'not_tested'
    if public_pem is not None and main_layout:
        signature = verify(main, public_pem)['status']
    return {'status': 'layout_reviewed' if main_layout else 'unrecognized_layout',
            'input_kind': kind, 'main_bytes': len(main), 'main_layout_matches': main_layout,
            'backup_count': len(rows), 'backups': rows,
            'main_signature': signature, 'public_key_origin_verified': False,
            'import_ready': False, 'migration_performed': False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('export'); p.add_argument('--public-pem'); a = p.parse_args()
    try:
        r = inspect(load_file(a.export), load_file(a.public_pem, 8192) if a.public_pem else None)
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, NotImplementedError) as e:
        print(json.dumps({'status':'blocked_or_invalid','error_type':type(e).__name__,'migration_performed':False})); return 2
    print(json.dumps(r, indent=2))
    return 1 if r['status'] != 'layout_reviewed' or r['main_signature'] == 'signature_mismatch' else 0

if __name__ == '__main__': raise SystemExit(main())
