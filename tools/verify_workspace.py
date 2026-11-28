#!/usr/bin/env python3
"""Recheck existing private backup manifest and files without restoring them."""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path
from tools.prepare_backups import LIMIT
from tools.export_adapter import load_file


def check(directory):
    p=Path(directory)
    if p.is_symlink() or not p.is_dir(): raise ValueError('Expected private backup directory')
    m=json.loads(load_file(p/'manifest.local.json',65536).decode('utf-8-sig'))
    # Strictly permit only the names emitted by prepare_backups.
    if (not isinstance(m,dict) or m.get('status')!='copies_verified'
        or type(m.get('schema_version')) is not int or m['schema_version']!=1):
        raise ValueError('Invalid manifest')
    records=m.get('copies')
    if not isinstance(records,dict) or set(records)!={'source','target'}:
        raise ValueError('Invalid manifest records')
    results={}
    paths=[]
    for role,r in records.items():
        if not isinstance(r,dict): raise ValueError('Invalid record')
        name=r.get('file')
        if name not in (role+'.bak',role+'.zip'): raise ValueError('Invalid backup filename')
        if type(r.get('bytes')) is not int or not 0<r['bytes']<=LIMIT or not isinstance(r.get('sha256'),str) or not re.fullmatch(r'[0-9a-f]{64}',r['sha256']):
            raise ValueError('Invalid manifest length or hash')
        paths.append(p/name)
        data=load_file(p/name,LIMIT)
        results[role]={'bytes':len(data),'matches_manifest':len(data)==r.get('bytes') and hashlib.sha256(data).hexdigest()==r.get('sha256')}
    if os.path.samefile(*paths): raise ValueError('Independent files required')
    return {'status':'copies_match_manifest' if all(x['matches_manifest'] for x in results.values()) else 'backup_mismatch',
            'copies':results,'manifest_authenticity_verified':False,'restore_tested':False,'migration_performed':False}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory');a=p.parse_args()
    try:r=check(a.directory)
    except (OSError,ValueError,TypeError) as e:
        print(json.dumps({'status':'blocked_or_invalid','error_type':type(e).__name__}));return 2
    print(json.dumps(r,indent=2));return 0 if r['status']=='copies_match_manifest' else 1
if __name__=='__main__':raise SystemExit(main())
