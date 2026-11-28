#!/usr/bin/env python3
"""Review two already available, authorized plaintext BSON exports. Never write a save."""
import argparse
import json
import struct
from pathlib import Path

LIMIT = 16 * 1024 * 1024
# These categories are historical observations, not an import allowlist.
GROUPS = {
    'progress_candidates': ('_songDic', '_IMPostDic', '_OSFileDic', '_BranchingOSFileDic',
                            '_storyEventDic', '_galleryObtainalbeItemDic', '_missionRecordDic',
                            '_objectAnalysisRecordDic', 'TotalBestScores', 'AllTotalBestScores',
                            'UnlockAchievementFullCombo', 'UnlockAchievementMillionMaster',
                            'UnlockAllSongClear', 'ShowedTutorial', 'IsExpansionPackIntroductionRead',
                            'IsTimelineTutorialRead', 'IMTopicRecordSet', 'BranchingOSSaveData'),
    'identity_version_settings': ('PlayerId', 'Version', 'IsCloudSaveOn', 'MusicVolume', 'SEVolume',
                                  'Calibration', 'LanguageType', 'NoteSize', 'LastDifficulty',
                                  'IsMaxMasterModeToggled', 'PopupType', 'TapFXType', 'IsTapticEffectOn'),
    'entitlement_related_review_only': ('_songPackDic',),
}
FIXED = {1:8, 7:12, 8:1, 9:8, 10:0, 16:4, 17:8, 18:8, 19:16, 6:0, 127:0, 255:0}


def parse(data):
    """Strict bounded subset of BSON; reject unsupported encodings instead of guessing."""
    if len(data) > LIMIT: raise ValueError('BSON exceeds local audit limit')
    count = 0
    def doc(start, end, depth, array=False):
        nonlocal count
        if depth > 64 or end-start < 5 or end > len(data) or data[end-1] != 0:
            raise ValueError('Invalid BSON document bounds')
        if struct.unpack_from('<i', data, start)[0] != end-start:
            raise ValueError('Invalid BSON document length')
        pos = start+4
        boundary = end-1
        result = {}
        def checked(n):
            if n < 0 or pos+n > boundary: raise ValueError('BSON element exceeds document')
        def int32():
            checked(4); return struct.unpack_from('<i',data,pos)[0]
        def cstr():
            q = data.find(b'\0',pos,boundary)
            if q < 0: raise ValueError('Missing BSON terminator')
            return q
        while pos < boundary:
            count += 1
            if count > 250000: raise ValueError('BSON element limit')
            tp = data[pos]; pos += 1
            q = cstr(); key = data[pos:q].decode('utf-8'); pos = q+1
            if key in result or (array and key != str(len(result))): raise ValueError('Ambiguous BSON key')
            begin = pos
            if tp in FIXED:
                n = FIXED[tp]; checked(n)
                if tp == 8 and data[pos] not in (0,1): raise ValueError('Invalid BSON boolean')
                pos += n
            elif tp in (2,13,14):
                n=int32(); checked(4+n)
                if n < 1 or data[pos+3+n] != 0: raise ValueError('Invalid BSON string')
                data[pos+4:pos+3+n].decode('utf-8'); pos += 4+n
            elif tp in (3,4):
                n=int32(); checked(n); doc(pos,pos+n,depth+1,tp==4); pos += n
            elif tp==5:
                n=int32(); checked(5+n)
                if n < 0: raise ValueError('Invalid BSON binary')
                if data[pos+4] == 2 and (n < 4 or struct.unpack_from('<i',data,pos+5)[0] != n-4):
                    raise ValueError('Invalid old binary subtype')
                pos += 5+n
            elif tp==11:
                for _ in range(2):
                    q=cstr(); data[pos:q].decode('utf-8'); pos=q+1
            else:
                raise ValueError('Unsupported BSON element type')
            # Store only top-level values; never serialize them into output.
            result[key] = (tp, memoryview(data)[begin:pos] if depth==0 else None)
        if pos != boundary: raise ValueError('Invalid BSON framing')
        return result
    return doc(0,len(data),0)


def review(a,b):
    a,b=parse(a),parse(b)
    def status(k):
        if k not in a: return 'only_second'
        if k not in b: return 'only_first'
        if a[k][0] != b[k][0]: return 'type_changed'
        return 'equal' if a[k][1] == b[k][1] else 'value_changed'
    known = {k for group in GROUPS.values() for k in group}
    groups = {g: {k:status(k) for k in keys if k in a or k in b} for g,keys in GROUPS.items()}
    unknown = [status(k) for k in (set(a)|set(b))-known]
    return {'status':'review_complete', 'first_field_count':len(a),'second_field_count':len(b),
            'known_field_comparisons':groups,
            'unknown_field_counts':{s:unknown.count(s) for s in ('equal','value_changed','type_changed','only_first','only_second')},
            'all_top_level_values_equal':a.keys()==b.keys() and all(status(k)=='equal' for k in a),
            'semantic_compatibility_verified':False,'cryptographic_verification':'not_performed',
            'import_ready':False,'migration_performed':False}


def load(path):
    p=Path(path)
    if not p.is_file() or p.stat().st_size>LIMIT: raise ValueError('Expected bounded local BSON file')
    with p.open('rb') as f: data=f.read(LIMIT+1)
    return data


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('first'); p.add_argument('second'); a=p.parse_args()
    try: r=review(load(a.first),load(a.second))
    except (OSError,ValueError,struct.error) as e:
        print(json.dumps({'status':'blocked_or_invalid','error_type':type(e).__name__,'migration_performed':False})); return 2
    print(json.dumps(r,indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())
