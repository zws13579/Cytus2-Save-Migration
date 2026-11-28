#!/usr/bin/env python3
"""Read-only local backup audit. No decryption, signature validation or import."""
import argparse
import hashlib
import io
import stat
import json
from pathlib import Path, PurePosixPath
import zipfile

LIMIT = 64 * 1024 * 1024


def structure(data):
    n = len(data)
    ciphertext = n - 4 - 16 - 256
    return {'bytes': n, 'sha256': hashlib.sha256(data).hexdigest(),
            'version_header_hex': data[:4].hex(),
            'matches_observed_outer_layout': n >= 292 and data[:4] == b'\x01\x00\x00\x00' and ciphertext > 0 and ciphertext % 16 == 0,
            'cryptographic_verification': 'not_performed'}


def audit(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file():
        raise ValueError('Expected one regular non-symlink file')
    with path.open('rb') as f:
        raw = f.read(LIMIT + 1)
    if not raw or len(raw) > LIMIT:
        raise ValueError('Expected one nonempty file no larger than 64 MiB')
    result = {'input_bytes': len(raw), 'input_sha256': hashlib.sha256(raw).hexdigest(),
              'mode': 'read_only', 'migration_performed': False}
    if not zipfile.is_zipfile(io.BytesIO(raw)):
        if raw.startswith(b'PK'):
            raise ValueError('Damaged ZIP')
        result.update(kind='raw_candidate', files=[structure(raw)]); return result
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries = z.infolist()
        if len(entries) > 5000 or sum(i.file_size for i in entries) > LIMIT:
            raise ValueError('ZIP exceeds preview audit limits')
        seen, candidates, main_paths, backup_paths = set(), [], [], []
        for i in entries:
            name = i.filename.replace('\\', '/')
            member = PurePosixPath(name)
            if not member.parts or member.is_absolute() or ':' in name or '..' in member.parts:
                raise ValueError('Unsafe archive member path')
            key = '/'.join(member.parts).casefold()
            if key in seen:
                raise ValueError('Ambiguous duplicate normalized member')
            seen.add(key)
            mode = stat.S_IFMT(i.external_attr >> 16)
            if i.flag_bits & 1 or mode not in (0, stat.S_IFREG, stat.S_IFDIR):
                raise ValueError('Unsupported archive member')
            if i.is_dir():
                continue
            if member.name == 'save_data_00':
                role = 'main'
                main_paths.append(member)
            elif len(member.parts) >= 2 and member.parts[-2] == 'SaveBackups':
                role = 'backup'
                backup_paths.append(member)
            else:
                continue
            rec = structure(z.read(i))
            rec['role'] = role
            candidates.append(rec)
        if len(main_paths) == 1 and any(p.parent.parent != main_paths[0].parent for p in backup_paths):
            raise ValueError('Backup not in same container export')
        if z.testzip() is not None:
            raise ValueError('ZIP CRC failure')
        mains = [r for r in candidates if r['role'] == 'main']
        backups = [r for r in candidates if r['role'] == 'backup']
        result.update(kind='zip', zip_crc_pass=True, files=candidates,
                      main_count=len(mains), backup_count=len(backups),
                      main_backup_equal=(all(b['sha256'] == mains[0]['sha256'] for b in backups) if len(mains)==1 and backups else None))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path')
    args = parser.parse_args()
    try:
        r = audit(args.path)
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile, NotImplementedError) as e:
        print(json.dumps({'status': 'blocked_or_failed', 'error_type': type(e).__name__, 'migration_performed': False}))
        return 2
    print(json.dumps(r, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
