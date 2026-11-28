#!/usr/bin/env python3
"""Project explicit, locally confirmed scalar paths from an existing BSON export.

Produces private normalized observations, never game-save bytes.
"""
import argparse
import json
import math
import struct
from tools.plan_conversion import exact, token, read_json, snapshot, canonical, PROGRESS, PLATFORMS
from tools.review_bson import parse, load

MAX_RECORDS = 10000
MAX_FIELDS = 32
MAX_DEPTH = 16
TYPES = {"double":1,"string":2,"bool":8,"int32":16,"int64":18}
MAX_OUTPUT = 8 * 1024 * 1024


def scalar(tp, raw):
    if tp == 16:
        return struct.unpack('<i', raw)[0]
    if tp == 18:
        return struct.unpack('<q', raw)[0]
    if tp == 1:
        value = struct.unpack('<d', raw)[0]
        if not math.isfinite(value):
            raise ValueError('non-finite scalar')
        return value
    if tp == 8:
        return bool(raw[0])
    if tp == 2:
        return bytes(raw[4:-1]).decode('utf-8')
    raise ValueError('unsupported scalar type')


def observe(data, descriptor):
    if not isinstance(descriptor, dict) or type(descriptor.get('schema_version')) is not int:
        raise ValueError('descriptor version')
    version = descriptor['schema_version']
    if version not in (1, 2):
        raise ValueError('descriptor version')
    exact(descriptor, {'schema_version','platform','version', 'records' if version == 1 else 'collections'})
    if descriptor['platform'] not in PLATFORMS:
        raise ValueError('platform')
    token(descriptor['version'])
    root = parse(data)
    cache = {():root}

    def path_tuple(path):
        if not isinstance(path, list) or not 0 < len(path) <= MAX_DEPTH:
            raise ValueError('invalid path')
        return tuple(token(k) for k in path)

    def container(path):
        parent = ()
        for key in path:
            nxt = parent + (key,)
            if nxt not in cache:
                tp, raw = cache[parent][key]
                if tp not in (3,4):
                    raise ValueError('non-container path')
                cache[nxt] = parse(bytes(raw))
            parent = nxt
        return cache[parent]

    def resolve(field, base=()):
        exact(field, {'path','bson_type'})
        path = base + path_tuple(field['path'])
        if len(path) > MAX_DEPTH:
            raise ValueError('invalid path depth')
        expected = TYPES[field['bson_type']]
        tp, raw = container(path[:-1])[path[-1]]
        if tp != expected:
            raise ValueError('BSON type mismatch')
        return scalar(tp, raw)

    records, seen = [], set()
    output_bytes = 0

    def emit(ident, kind, status, fields, base=()):
        nonlocal output_bytes
        token(ident)
        if ident in seen or len(records) >= MAX_RECORDS:
            raise ValueError('duplicate or excessive observations')
        if kind not in PROGRESS or status not in ('observed','unverified'):
            raise ValueError('only progress observations supported')
        if not isinstance(fields, dict) or not 0 < len(fields) <= MAX_FIELDS:
            raise ValueError('invalid fields')
        record = {}
        for name, field in fields.items():
            value = resolve(field, base)
            output_bytes += len(json.dumps(value, ensure_ascii=True, allow_nan=False)) + len(token(name)) + 16
            if output_bytes > MAX_OUTPUT:
                raise ValueError('observation output limit')
            record[name] = value
        records.append({'id':ident,'kind':kind,'semantic_status':status,'record':record})
        seen.add(ident)

    if version == 1:
        rules = descriptor['records']
        if not isinstance(rules, list) or not 0 < len(rules) <= MAX_RECORDS:
            raise ValueError('records')
        for rule in rules:
            exact(rule, {'id','kind','semantic_status','fields'})
            emit(rule['id'], rule['kind'], rule['semantic_status'], rule['fields'])
    else:
        rules = descriptor['collections']
        if not isinstance(rules, list) or not 0 < len(rules) <= MAX_FIELDS:
            raise ValueError('collections')
        for rule in rules:
            exact(rule, {'path','container_type','id_prefix','identity','kind','semantic_status','fields'})
            base = path_tuple(rule['path'])
            prefix = token(rule['id_prefix'])
            if rule['container_type'] not in ('document','array'):
                raise ValueError('collection type')
            expected = 3 if rule['container_type'] == 'document' else 4
            tp, _ = container(base[:-1])[base[-1]]
            if tp != expected:
                raise ValueError('collection type mismatch')
            identity = rule['identity']
            if not isinstance(identity, dict):
                raise ValueError('identity rule')
            mode = identity.get('mode')
            if mode == 'key':
                exact(identity, {'mode'})
                if expected != 3:
                    raise ValueError('array index is not a stable identity')
            elif mode == 'field':
                exact(identity, {'mode','path'})
                path_tuple(identity['path'])
            else:
                raise ValueError('identity rule')
            items = container(base)
            if not items or len(items) + len(records) > MAX_RECORDS:
                raise ValueError('empty or excessive collection')
            for key, (kind, _) in items.items():
                if kind != 3:
                    raise ValueError('collection item must be a document')
                row = base + (token(key),)
                stable_id = key if mode == 'key' else resolve({'path':identity['path'],'bson_type':'string'}, row)
                emit(prefix + ':' + token(stable_id), rule['kind'], rule['semantic_status'], rule['fields'], row)
    result = {'schema_version':1,'platform':descriptor['platform'],'version':descriptor['version'],
              'coverage':'observed_subset','records':records}
    snapshot(result)
    if len(canonical(result)) > MAX_OUTPUT:
        raise ValueError('observation output limit')
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('plaintext_bson')
    p.add_argument('descriptor')
    a = p.parse_args()
    try:
        result = observe(load(a.plaintext_bson), read_json(a.descriptor))
    except (OSError, ValueError, KeyError, TypeError, struct.error, RecursionError):
        print(json.dumps({'status':'invalid_or_missing_input'}))
        return 2
    print(canonical(result).decode("ascii"))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
