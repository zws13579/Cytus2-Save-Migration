#!/usr/bin/env python3
"""Release hygiene preflight. A clean scan is not proof of anonymity."""
import argparse
import json
import re
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = 'docs/public-files.json'
PATTERNS = {
    'private_case_label': re.compile(r'\bR\d{1,3}[A-Z]?\b'),
    'calendar_date': re.compile(r'\b20\d{2}[-_/]\d{2}[-_/]\d{2}\b|\b20\d{6}\b'),
    'uuid': re.compile(r'\b[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}\b'),
    'long_hex': re.compile(r'\b[0-9a-fA-F]{40,}\b'),
    'email': re.compile(r'\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b'),
    'absolute_personal_path': re.compile(r'[A-Za-z]:[\\/](?:Users|Documents|Downloads|Desktop)[\\/]|/(?:Users|home|mnt/data)/[^\s/]+', re.I),
    'private_key': re.compile(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
}
# Explicitly reviewed synthetic test strings only. Never exempt an entire file.
LITERAL_EXCEPTIONS = {
    'tests/test_v03.py': (r'C:\\Users\\example\\backup', '-----BEGIN ' + 'PRIVATE KEY-----'),
}


def manifest_names(data):
    files = data['files']
    if not isinstance(files, list) or not files or not all(isinstance(f, str) for f in files):
        raise ValueError('invalid manifest')
    seen, prefixes = set(), {}
    for f in files:
        p = PurePosixPath(f)
        if (p.is_absolute() or p.as_posix() != f or not p.parts or
                any(part.casefold() in {'.', '..', '.git', '__pycache__'} for part in p.parts) or
                f.casefold() in seen):
            raise ValueError('unsafe manifest path')
        for i, part in enumerate(p.parts):
            if (not re.fullmatch(r'[A-Za-z0-9._-]+', part) or part.endswith('.') or
                    re.fullmatch(r'(?:CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9])(?:\..*)?', part, re.I)):
                raise ValueError('nonportable manifest path')
            prefix = '/'.join(p.parts[:i+1])
            previous = prefixes.setdefault(prefix.casefold(), prefix)
            if previous != prefix:
                raise ValueError('case-colliding directory')
        seen.add(f.casefold())
    if any(any('/'.join(PurePosixPath(f).parts[:i]).casefold() in seen
               for i in range(1, len(PurePosixPath(f).parts))) for f in files):
        raise ValueError('file-directory collision')
    if MANIFEST not in files:
        raise ValueError('manifest missing itself')
    return sorted(files)


def load_manifest(root):
    path = Path(root) / MANIFEST
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError('symlink manifest')
    return manifest_names(json.loads(path.read_text(encoding='utf-8')))


def scan_text(rel, text):
    for token in LITERAL_EXCEPTIONS.get(rel, ()):
        text = text.replace(token, '[synthetic fixture literal]')
    return [label for label, pattern in PATTERNS.items()
            if pattern.search(text) or pattern.search(rel)]


def scan(root=ROOT):
    root = Path(root)
    try:
        expected = set(load_manifest(root))
    except (OSError, ValueError, TypeError, KeyError):
        return {'status': 'review_required', 'files_checked': 0,
                'issues': [{'path': MANIFEST, 'issue': 'invalid_manifest'}],
                'manual_review_required': True, 'anonymity_certified': False}
    actual, issues = set(), []
    for p in sorted(root.rglob('*')):
        rel = p.relative_to(root).as_posix()
        if any(x in {'.git', '__pycache__'} for x in p.relative_to(root).parts):
            continue  # ignored by scan, never included by allowlist packager
        if p.is_symlink():
            issues.append({'path': rel, 'issue': 'symlink'})
            continue
        if not p.is_file():
            continue
        actual.add(rel)
        if rel not in expected:
            continue
        try:
            text = p.read_text(encoding='utf-8')
        except (UnicodeError, OSError):
            issues.append({'path': rel, 'issue': 'unreadable_text'})
            continue
        for label in scan_text(rel, text):
            issues.append({'path': rel, 'issue': label})
    for rel in sorted(actual - expected):
        issues.append({'path': rel, 'issue': 'not_allowlisted'})
    for rel in sorted(expected - actual):
        issues.append({'path': rel, 'issue': 'missing_allowlisted_file'})
    return {'status': 'pass_preflight' if not issues else 'review_required',
            'files_checked': len(actual & expected), 'issues': issues,
            'manual_review_required': True, 'anonymity_certified': False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT)
    r = scan(p.parse_args().root)
    print(json.dumps(r, ensure_ascii=True, indent=2))
    return 0 if not r['issues'] else 2

if __name__ == '__main__':
    raise SystemExit(main())
