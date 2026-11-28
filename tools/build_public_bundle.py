#!/usr/bin/env python3
"""Build an allowlisted, reproducible review bundle; never push to GitHub."""
import argparse
import hashlib
import io
import json
import zipfile
from pathlib import Path
from tools.check_public_tree import ROOT, MANIFEST, load_manifest, manifest_names, scan, scan_text


def bundle_bytes(root):
    root = Path(root).resolve()
    if scan(root)['issues']:
        raise ValueError('publication preflight failed')
    files = load_manifest(root)
    data = io.BytesIO()
    with zipfile.ZipFile(data, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in files:
            path = root / name
            if any(p.is_symlink() for p in (path, *path.parents) if p != root and root in p.parents):
                raise ValueError('symlink in bundle')
            info = zipfile.ZipInfo(name, date_time=(2000, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            if not path.is_file():
                raise ValueError('nonregular publication file')
            raw = path.read_bytes()
            # Check the actual bytes selected for publication, not only an earlier read.
            if scan_text(name, raw.decode('utf-8')):
                raise ValueError('publication content check failed')
            if name == MANIFEST and manifest_names(json.loads(raw)) != files:
                raise ValueError('manifest changed during build')
            z.writestr(info, raw, compresslevel=9)
    payload = data.getvalue()
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        if z.namelist() != files or z.testzip() is not None:
            raise ValueError('bundle verification failed')
    return payload


def build(root, output):
    root = Path(root).resolve()
    output = Path(output)
    if output.is_symlink() or output.resolve().is_relative_to(root):
        raise ValueError('output must be outside publication tree')
    payload = bundle_bytes(root)
    # Exclusive creation; do not overwrite an existing artifact.
    with output.open('xb') as f:
        f.write(payload)
    return {'status': 'review_bundle_created', 'bytes': len(payload),
            'sha256': hashlib.sha256(payload).hexdigest(), 'manual_review_required': True,
            'published': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        result = build(ROOT, args.output)
    except (OSError, ValueError, TypeError, KeyError):
        print(json.dumps({'status': 'bundle_blocked'}))
        return 2
    print(json.dumps(result, indent=2))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
