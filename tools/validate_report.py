#!/usr/bin/env python3
"""Check report schema, evidence consistency and obvious privacy leaks; not fact verification."""
import argparse
import json
import re
from pathlib import Path

PLATFORMS={'android_taptap','android_play','ios_sideload','ios_appstore'}
STATES={'pass','fail','blocked','not_tested','not_applicable'}
EVIDENCE={'observed','reported','synthetic','hypothesis','not_tested'}
CHECKS={'backup','structure','local_progress','restart','self_save','cloud_switch','cloud_upload','cloud_asset_identity','cross_device_restore'}
VERSION=re.compile(r'unknown|[0-9]+(?:\.[0-9]+){1,3}')
SUSPECT=re.compile(r'[A-Za-z]:[\\/]|/(?:Users|home|private|var|mnt)/|-----BEGIN |\b[0-9a-fA-F]{32,}\b|\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b|\b[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}\b|https?://')


def validate(report):
    errors=[]
    def err(code): errors.append(code)
    if not isinstance(report,dict) or set(report)!={'schema_version','source','target','same_device','checks','overall_status'}:
        return {'status':'invalid','errors':['report_fields'],'independent_verification':False}
    if type(report['schema_version']) is not int or report['schema_version']!=1: err('schema_version')
    if type(report['same_device']) is not bool: err('same_device')
    for side in ('source','target'):
        r=report[side]
        if not isinstance(r,dict) or not {'platform','version'}<=set(r)<= {'platform','version','os_major'}:
            err(side+'_fields'); continue
        if not isinstance(r['platform'],str) or r['platform'] not in PLATFORMS: err(side+'_platform')
        if not isinstance(r['version'],str) or not VERSION.fullmatch(r['version']): err(side+'_version')
        if 'os_major' in r and (not isinstance(r['os_major'],str) or not re.fullmatch(r'unknown|[0-9]{1,3}',r['os_major'])): err(side+'_os_major')
    overall=report['overall_status']
    if not isinstance(overall,str) or overall not in STATES: err('overall_status')
    c=report['checks']
    if not isinstance(c,dict) or set(c)!=CHECKS:
        err('check_fields'); return {'status':'invalid','errors':errors,'independent_verification':False}
    for k,r in c.items():
        if not isinstance(r,dict) or set(r)!={'status','evidence','note'}:
            err(k+'_fields'); continue
        st,ev,n=r['status'],r['evidence'],r['note']
        if not isinstance(st,str) or st not in STATES: err(k+'_status'); continue
        if not isinstance(ev,str) or ev not in EVIDENCE: err(k+'_evidence'); continue
        if not isinstance(n,str) or len(n)>1000: err(k+'_note'); continue
        if SUSPECT.search(n): err(k+'_possible_private_data')
        if st=='pass' and (ev not in ('observed','reported') or not n.strip()): err(k+'_pass_needs_real_evidence')
    if not errors:
        def passed(k): return c[k]['status']=='pass'
        if overall=='pass' and not all(passed(k) for k in ('backup','local_progress','restart','self_save')):
            err('overall_pass_missing_local_evidence')
        if overall=='pass' and c['structure']['status']=='fail': err('overall_pass_structure_failed')
        if passed('cloud_asset_identity') and not passed('cloud_upload'): err('asset_identity_without_upload_evidence')
        if passed('cloud_upload') and not passed('cloud_switch'): err('upload_without_cloud_state_evidence')
        if overall=='pass' and any(report[s]['version']=='unknown' for s in ('source','target')): err('overall_pass_unknown_version')
    return {'status':'valid_format_and_consistency' if not errors else 'invalid','errors':errors,
            'independent_verification':False,'privacy_review_complete':False,'migration_performed':False}


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('report'); a=p.parse_args()
    try:
        path=Path(a.report)
        if path.stat().st_size>65536: raise ValueError('Report too large')
        r=validate(json.loads(path.read_text(encoding='utf-8-sig')))
    except (OSError,ValueError,TypeError): r={'status':'invalid','errors':['input_error'],'independent_verification':False}
    print(json.dumps(r,indent=2)); return 0 if r['status']=='valid_format_and_consistency' else 2
if __name__=='__main__': raise SystemExit(main())
