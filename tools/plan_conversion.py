#!/usr/bin/env python3
"""Plan a conversion of normalized progress observations, not game save bytes."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

LIMIT = 8 * 1024 * 1024
PLATFORMS = {'android_taptap', 'android_play', 'ios_sideload', 'ios_appstore'}
PROGRESS = {'chart_score', 'character_progress', 'story_progress'}
PROTECTED = {'identity', 'settings', 'entitlement', 'currency', 'platform', 'unknown', 'statistic'}


def exact(obj, fields):
    if not isinstance(obj, dict) or set(obj) != set(fields):
        raise ValueError('invalid object fields')


def token(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 256 or any(ord(c) < 32 for c in value):
        raise ValueError('invalid local identifier')
    return value


def unique_pairs(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError('duplicate JSON member')
        result[k] = v
    return result


def reject_constant(_):
    raise ValueError('non-finite JSON number')


def canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('ascii')


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def read_json(path):
    with Path(path).open('rb') as f:
        data = f.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError('input too large')
    return json.loads(data.decode('utf-8-sig'), object_pairs_hook=unique_pairs, parse_constant=reject_constant)


def snapshot(value):
    exact(value, {'schema_version','platform','version','coverage','records'})
    if type(value['schema_version']) is not int or value['schema_version'] != 1 or value['platform'] not in PLATFORMS:
        raise ValueError('invalid snapshot version or platform')
    token(value['version'])
    if value['coverage'] not in ('observed_subset', 'declared_complete'):
        raise ValueError('invalid coverage')
    records = value['records']
    if not isinstance(records, list) or len(records) > 10000:
        raise ValueError('invalid records')
    result = {}
    for r in records:
        exact(r, {'id','kind','semantic_status','record'})
        ident = token(r['id'])
        if ident in result or r['kind'] not in PROGRESS | PROTECTED or r['semantic_status'] not in ('observed','unverified'):
            raise ValueError('invalid or duplicate record')
        if not isinstance(r['record'], dict):
            raise ValueError('record must be object')
        if r['kind'] == 'chart_score':
            score = r['record'].get('score')
            if type(score) is not int or not 0 <= score <= 2**31-1:
                raise ValueError('invalid score')
        canonical(r)
        result[ident] = r
    return result


def compatible_record_shape(source, target):
    """Conservative logical shape comparison, not a raw BSON schema proof."""
    if type(source) is not type(target):
        return False
    if isinstance(source, dict):
        return source.keys() == target.keys() and all(
            compatible_record_shape(source[k], target[k]) for k in source)
    if isinstance(source, list):
        return len(source) == len(target) and all(
            compatible_record_shape(a, b) for a, b in zip(source, target))
    return True


def field_path(value):
    if not isinstance(value, list) or not 1 <= len(value) <= 16:
        raise ValueError('invalid field path')
    return tuple(token(part) for part in value)


def leaf(record, path):
    for key in path:
        if not isinstance(record, dict) or key not in record:
            raise ValueError('field path missing or traverses non-object')
        record = record[key]
    if type(record) not in (str, int, float, bool):
        raise ValueError('field must be a non-null scalar')
    return record


def field_projection(source, target, pairs, kind):
    """Project explicitly mapped scalar observations onto an independent target copy."""
    if not isinstance(pairs, list) or not 1 <= len(pairs) <= 128:
        raise ValueError('invalid field pairs')
    used_s, used_t = set(), set()
    result = copy.deepcopy(target)
    score_pair = False
    for pair in pairs:
        exact(pair, {'source_path', 'target_path', 'semantics'})
        a, b = field_path(pair['source_path']), field_path(pair['target_path'])
        if a in used_s or b in used_t:
            raise ValueError('duplicate field mapping')
        used_s.add(a); used_t.add(b)
        if pair['semantics'] != 'confirmed':
            raise ValueError('field semantics unconfirmed')
        if kind == 'chart_score':
            if (a == ('score',)) != (b == ('score',)):
                raise ValueError('score must map to score')
            score_pair |= a == b == ('score',)
        x, y = leaf(source, a), leaf(target, b)
        if type(x) is not type(y):
            raise ValueError('field scalar type mismatch')
        cursor = result
        for key in b[:-1]:
            cursor = cursor[key]
        cursor[b[-1]] = x
    if kind == 'chart_score' and not score_pair:
        raise ValueError('missing score mapping')
    return result


def candidate_record(source, target, mapping, row):
    """Reconstruct the expected logical candidate; never generate a save."""
    x = source['records'][row['source_index']]
    y = target['records'][row['target_index']]
    if row['reason'] == 'field_projection_candidate':
        m = next(m for m in mapping['mappings'] if m['target_id'] == y['id'])
        return field_projection(x['record'], y['record'], m['field_pairs'], x['kind'])
    return x['record']


def plan(source, target, mapping):
    s, t = snapshot(source), snapshot(target)
    exact(mapping, {'schema_version','source_platform','target_platform','source_version','target_version','mappings'})
    if type(mapping['schema_version']) is not int or mapping['schema_version'] not in (1, 2):
        raise ValueError('invalid mapping version')
    for key, value in [('source_platform',source['platform']),('target_platform',target['platform']),('source_version',source['version']),('target_version',target['version'])]:
        if mapping[key] != value:
            raise ValueError('mapping scope mismatch')
    entries = mapping['mappings']
    if not isinstance(entries, list) or len(entries) > 10000:
        raise ValueError('invalid mappings')
    used_s, used_t, rows = set(), set(), []
    si, ti = {k:i for i,k in enumerate(s)}, {k:i for i,k in enumerate(t)}
    known_version = all(x['version'].strip().lower() != 'unknown' for x in (source,target))
    for m in entries:
        fields = {'source_id','target_id','relationship','semantics','dependencies','choice'}
        if mapping['schema_version'] == 2:
            fields.add('field_pairs')
        exact(m, fields)
        pairs = m.get('field_pairs')
        if pairs is not None and (not isinstance(pairs, list) or not 1 <= len(pairs) <= 128):
            raise ValueError('invalid field pairs')
        a, b = token(m['source_id']), token(m['target_id'])
        if a not in s or b not in t or a in used_s or b in used_t:
            raise ValueError('missing endpoint or ambiguous mapping')
        if (m['relationship'] not in ('confirmed','unverified') or m['semantics'] not in ('confirmed','unverified') or
                m['dependencies'] not in ('satisfied','unverified') or m['choice'] not in ('review','prefer_source','preserve_target')):
            raise ValueError('invalid mapping assertion')
        used_s.add(a); used_t.add(b)
        x, y = s[a], t[b]
        action, reason = 'preserve_target', 'protected_or_unknown'
        if x['kind'] in PROGRESS and y['kind'] in PROTECTED:
            action, reason = 'review_required', 'protected_target_mapping'
        elif x['kind'] in PROGRESS and y['kind'] in PROGRESS:
            if x['kind'] != y['kind']:
                action, reason = 'review_required', 'kind_mismatch'
            elif not known_version:
                action, reason = 'review_required', 'unknown_version'
            elif (m['relationship'] != 'confirmed' or m['semantics'] != 'confirmed' or m['dependencies'] != 'satisfied' or
                    x['semantic_status'] != 'observed' or y['semantic_status'] != 'observed'):
                action, reason = 'review_required', 'missing_semantic_evidence'
            elif canonical(x['record']) == canonical(y['record']):
                action, reason = 'preserve_target', 'equal_record'
            elif m['choice'] == 'preserve_target':
                action, reason = 'preserve_target', 'explicit_target_choice'
            elif x['kind'] == 'chart_score' and x['record']['score'] < y['record']['score']:
                action, reason = 'preserve_target', 'higher_target_score'
            elif x['kind'] == 'chart_score' and x['record']['score'] == y['record']['score']:
                action, reason = 'review_required', 'equal_score_different_record'
            elif m['choice'] == 'prefer_source':
                if pairs is not None:
                    try:
                        projected = field_projection(x['record'], y['record'], pairs, x['kind'])
                    except ValueError:
                        action, reason = 'review_required', 'field_mapping_needs_review'
                    else:
                        if canonical(projected) == canonical(y['record']):
                            action, reason = 'preserve_target', 'equal_projection'
                        else:
                            action, reason = 'candidate_transfer', 'field_projection_candidate'
                elif not compatible_record_shape(x['record'], y['record']):
                    action, reason = 'review_required', 'record_shape_mismatch'
                else:
                    action, reason = 'candidate_transfer', 'whole_record_candidate'
            else:
                action, reason = 'review_required', 'conflict_needs_choice'
        rows.append({'source_index':si[a], 'target_index':ti[b], 'action':action, 'reason':reason})
    for a in s:
        if a not in used_s:
            rows.append({'source_index':si[a], 'target_index':None, 'action':'unmapped' if s[a]['kind'] in PROGRESS else 'excluded_source', 'reason':'no_mapping'})
    for b in t:
        if b not in used_t:
            rows.append({'source_index':None, 'target_index':ti[b], 'action':'preserve_target', 'reason':'target_only'})
    counts = {k:sum(r['action']==k for r in rows) for k in ('preserve_target','candidate_transfer','review_required','unmapped','excluded_source')}
    return {'schema_version':1,'status':'not_tested' if not s or not t else 'review_required' if not known_version or counts['review_required'] or counts['unmapped'] else 'plan_complete',
            'source_snapshot_sha256':digest(source),'target_snapshot_sha256':digest(target),'mapping_sha256':digest(mapping),
            'source_coverage':source['coverage'],'target_coverage':target['coverage'],'index_base':0,'counts':counts,'rows':rows,
            'assertions_independently_verified':False,'full_progress_verified':False,'import_ready':False,'migration_performed':False,
            'private_local_output':True}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ('source','target','mapping'):
        p.add_argument(n)
    a = p.parse_args()
    try:
        result = plan(*(read_json(x) for x in (a.source,a.target,a.mapping)))
    except (OSError,ValueError,TypeError,KeyError,RecursionError):
        print(json.dumps({'status':'invalid_input'})); return 2
    print(json.dumps(result,indent=2)); return 0

if __name__ == '__main__':
    raise SystemExit(main())
