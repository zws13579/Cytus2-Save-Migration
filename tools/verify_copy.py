#!/usr/bin/env python3
"""Compare two distinct local files, without modifying them or exposing paths."""
import argparse
import hashlib
import json
import os
from pathlib import Path


def compare(original, copy):
    paths = [Path(original), Path(copy)]
    if any(not p.is_file() or p.is_symlink() for p in paths):
        raise ValueError('Expected two regular, non-symlink files')
    if os.path.samefile(*paths):
        raise ValueError('A second independent file is required')
    def inspect(p):
        h=hashlib.sha256(); n=0
        with p.open('rb') as f:
            before=os.fstat(f.fileno())
            for block in iter(lambda:f.read(1024*1024), b''):
                h.update(block); n+=len(block)
            after=os.fstat(f.fileno())
        if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns) or n!=before.st_size:
            raise ValueError('File changed during read')
        return (n,h.hexdigest())
    a,b=map(inspect,paths)
    return {'original_bytes':a[0], 'copy_bytes':b[0], 'same_sha256':a==b,
            'status':'pass' if a==b and a[0]>0 else 'fail',
            'scope':'file_copy_only', 'restore_tested':False, 'migration_performed':False}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('original'); p.add_argument('copy'); a=p.parse_args()
    try: r=compare(a.original,a.copy)
    except (OSError, ValueError) as e:
        print(json.dumps({'status':'blocked','error_type':type(e).__name__})); return 2
    print(json.dumps(r,indent=2)); return 0 if r['status']=='pass' else 1
if __name__=='__main__': raise SystemExit(main())
