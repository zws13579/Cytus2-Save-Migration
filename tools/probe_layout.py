#!/usr/bin/env python3
"""Compare declared outer-layout hypotheses on already exported local copies.
Structural compatibility is not decryption, authentication, or import readiness.
"""
import argparse
import json
from pathlib import Path
import re

LIMIT = 64 * 1024 * 1024
MAX_CASE = 64 * 1024
NAME = re.compile(r'[A-Za-z][A-Za-z0-9_-]{0,31}\Z')


def integer(value, lo, hi):
    return type(value) is int and lo <= value <= hi


def probe(case, read_sample):
    if not isinstance(case, dict) or set(case) != {'schema_version', 'candidates', 'samples'} or type(case['schema_version']) is not int or case['schema_version'] != 1:
        raise ValueError('Invalid case')
    candidates, samples = case['candidates'], case['samples']
    if not isinstance(candidates, list) or not 1 <= len(candidates) <= 32 or not isinstance(samples, list) or not 1 <= len(samples) <= 32:
        raise ValueError('Invalid list size')
    seen = set()
    for c in candidates:
        if not isinstance(c, dict) or set(c) != {'id','prefix_hex','header_bytes','trailer_bytes','alignment','min_payload_bytes'}:
            raise ValueError('Invalid candidate')
        if not isinstance(c['id'], str) or not NAME.fullmatch(c['id']) or c['id'] in seen:
            raise ValueError('Invalid candidate ID')
        seen.add(c['id'])
        prefix = c['prefix_hex']
        if not isinstance(prefix, str) or not re.fullmatch(r'(?:[0-9a-fA-F]{2}){0,16}', prefix):
            raise ValueError('Invalid prefix')
        if not integer(c['header_bytes'], 0, 4096) or len(prefix)//2 > c['header_bytes'] or not integer(c['trailer_bytes'],0,65536) or not integer(c['alignment'],1,4096) or not integer(c['min_payload_bytes'],1,LIMIT):
            raise ValueError('Invalid bounds')
    seen_paths = set()
    for s in samples:
        if not isinstance(s, dict) or set(s) != {'path','role'} or not isinstance(s['path'],str) or not s['path'] or s['role'] not in ('normal','structural_negative'):
            raise ValueError('Invalid sample')
        if s['path'] in seen_paths:
            raise ValueError('Duplicate sample path')
        seen_paths.add(s['path'])
    if not any(s['role']=='normal' for s in samples):
        raise ValueError('Normal sample required')
    rows = [dict(candidate_index=i, normal_pass=0, normal_fail=0, negative_rejected=0, negative_accepted=0, checks=[]) for i in range(len(candidates))]
    # Stream samples one at a time. Output neither paths, IDs nor file contents.
    for i, s in enumerate(samples):
        length, prefix = read_sample(s['path'])
        if not integer(length,0,LIMIT) or not isinstance(prefix,bytes) or len(prefix)!=min(length,16):
            raise ValueError('Invalid sample reader result')
        for c,r in zip(candidates,rows):
            payload = length-c['header_bytes']-c['trailer_bytes']
            checks = {'prefix':prefix.startswith(bytes.fromhex(c['prefix_hex'])),
                      'payload_minimum':payload>=c['min_payload_bytes'],
                      'payload_alignment':payload>=0 and payload%c['alignment']==0}
            match = all(checks.values())
            role = s['role']
            k = ('normal_pass' if match else 'normal_fail') if role=='normal' else ('negative_accepted' if match else 'negative_rejected')
            r[k]+=1
            r['checks'].append({'sample_index':i,'role':role,'matches':match,'failed_checks':[k for k,v in checks.items() if not v]})
    surviving = []
    for r in rows:
        if r['normal_fail'] or r['negative_accepted']:
            r['assessment']='contradicted_by_declared_samples'
        else:
            surviving.append(r['candidate_index'])
            r['assessment']='consistent_not_proven' if r['negative_rejected'] else 'consistent_no_negative_control'
    status = 'no_consistent_candidate' if not surviving else 'ambiguous_candidates' if len(surviving)>1 else 'one_consistent_candidate_not_proven'
    return {'status':status,'candidate_results':rows,'consistent_candidate_indices':surviving,'index_base':0,
            'sample_roles_independently_verified':False,'cryptographic_verification':'not_performed','import_ready':False,'migration_performed':False}


def local_reader(base):
    def read(name):
        p = base / name
        if not p.is_file() or p.is_symlink():
            raise ValueError('Expected regular file')
        with p.open('rb') as f:
            import os
            import stat
            st = os.fstat(f.fileno())
            if not stat.S_ISREG(st.st_mode) or st.st_size > LIMIT:
                raise ValueError('Invalid sample size')
            prefix = f.read(16)
        return st.st_size,prefix
    return read


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('case',type=Path)
    a=p.parse_args()
    try:
        with a.case.open('rb') as f:
            data=f.read(MAX_CASE+1)
        if len(data)>MAX_CASE: raise ValueError('Case too large')
        result=probe(json.loads(data.decode('utf-8-sig')),local_reader(a.case.absolute().parent))
    except (OSError,ValueError,TypeError,KeyError):
        print(json.dumps({'status':'invalid_input','import_ready':False,'migration_performed':False})); return 2
    print(json.dumps(result,indent=2)); return 0

if __name__=='__main__': raise SystemExit(main())
