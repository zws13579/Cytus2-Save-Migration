#!/usr/bin/env python3
"""Compare manually observed scores; not a save parser or an import tool."""
import argparse
import json
from pathlib import Path


def index(data):
    if not isinstance(data, dict) or set(data) != {'scores'} or not isinstance(data['scores'],list) or len(data['scores'])>10000:
        raise ValueError('Expected scores list')
    result={}
    for r in data['scores']:
        if not isinstance(r,dict) or set(r)!={'chart','difficulty','score'}:
            raise ValueError('Invalid score record')
        chart,difficulty,score=r['chart'],r['difficulty'],r['score']
        if not isinstance(chart,str) or not chart.strip() or len(chart)>200 or not isinstance(difficulty,str) or not difficulty.strip() or len(difficulty)>40 or type(score) is not int or not 0<=score<=1000000:
            raise ValueError('Invalid score value')
        key=(chart,difficulty)
        if key in result: raise ValueError('Duplicate chart and difficulty')
        result[key]=score
    return result

def compare(source,target):
    a,b=index(source),index(target)
    missing=[]; lower=[]; equal=0; higher=0
    for k,v in a.items():
        if k not in b: missing.append(k)
        elif b[k]<v: lower.append(k)
        elif b[k]==v: equal+=1
        else: higher+=1
    return {'source_count':len(a),'target_count':len(b),'equal':equal,'higher':higher,
            'lower':len(lower),'missing':len(missing),'target_only':len(b.keys()-a.keys()),
            'status':'not_tested' if not a else 'differences' if lower or missing else 'sample_preserved',
            'scope':'manually_observed_score_subset','mapping_verified':False,'migration_performed':False}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('source'); p.add_argument('target'); a=p.parse_args()
    try: r=compare(*[json.loads(Path(x).read_text(encoding='utf-8-sig')) for x in (a.source,a.target)])
    except (OSError,ValueError,TypeError) as e:
        print(json.dumps({'status':'invalid_input','error_type':type(e).__name__})); return 2
    print(json.dumps(r,indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())
