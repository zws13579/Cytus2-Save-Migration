#!/usr/bin/env python3
"""Diagnostic RSA public-key check for the observed version-1 save layout; no signing."""
import argparse
import base64
import hashlib
import hmac
import json
from pathlib import Path
from tools.audit_save import structure, LIMIT


def tlv(data, offset, tag):
    if offset+2>len(data) or data[offset]!=tag: raise ValueError('Unexpected DER tag')
    size=data[offset+1]; pos=offset+2
    if size&128:
        n=size&127
        if not 1<=n<=4 or pos+n>len(data) or data[pos]==0: raise ValueError('Invalid DER length')
        size=int.from_bytes(data[pos:pos+n],'big'); pos+=n
        if size<128: raise ValueError('Noncanonical DER length')
    end=pos+size
    if end>len(data): raise ValueError('Truncated DER')
    return data[pos:end],end


def one(data,tag):
    v,end=tlv(data,0,tag)
    if end!=len(data): raise ValueError('Trailing DER data')
    return v


def integer(raw):
    if not raw or raw[0]&128 or (len(raw)>1 and raw[0]==0 and not raw[1]&128): raise ValueError('Invalid public integer')
    return int.from_bytes(raw,'big')


def public_numbers(pem):
    lines=pem.strip().splitlines()
    if len(pem)>8192 or len(lines)<3: raise ValueError('Invalid public PEM')
    if lines[0]==b'-----BEGIN PUBLIC KEY-----' and lines[-1]==b'-----END PUBLIC KEY-----':
        der=base64.b64decode(b''.join(lines[1:-1]),validate=True)
        outer=one(der,48); alg,pos=tlv(outer,0,48)
        if alg!=bytes.fromhex('06092a864886f70d0101010500'): raise ValueError('Expected RSA SPKI')
        bits,end=tlv(outer,pos,3)
        if end!=len(outer) or not bits or bits[0]!=0: raise ValueError('Invalid SPKI bit string')
        rsa=one(bits[1:],48)
    elif lines[0]==b'-----BEGIN RSA PUBLIC KEY-----' and lines[-1]==b'-----END RSA PUBLIC KEY-----':
        rsa=one(base64.b64decode(b''.join(lines[1:-1]),validate=True),48)
    else: raise ValueError('Only public RSA PEM is supported')
    a,pos=tlv(rsa,0,2); b,end=tlv(rsa,pos,2)
    n,e=integer(a),integer(b)
    if end!=len(rsa) or n.bit_length()!=2048 or not n&1 or not 3<=e<=0xffffffff or not e&1:
        raise ValueError('Expected a 2048-bit RSA public key')
    return n,e


def verify(data,pem):
    if not structure(data)['matches_observed_outer_layout']:
        raise ValueError('Unsupported outer save layout')
    n,e=public_numbers(pem)
    sig=int.from_bytes(data[-256:],'big')
    # Historical format uses SHA-1. This is a compatibility check only,
    # not a recommendation of SHA-1 for new cryptographic systems.
    digestinfo=bytes.fromhex('3021300906052b0e03021a05000414')+hashlib.sha1(data[4:-256]).digest()
    expected=b'\x00\x01'+b'\xff'*(256-len(digestinfo)-3)+b'\x00'+digestinfo
    ok=sig<n and hmac.compare_digest(pow(sig,e,n).to_bytes(256,'big'),expected)
    return {'status':'signature_valid' if ok else 'signature_mismatch', 'algorithm':'RSA-2048 PKCS1v15 SHA-1',
            'scope':'observed_v1_payload_and_supplied_public_key_only', 'key_origin_verified':False,
            'game_acceptance_verified':False, 'migration_performed':False}


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('raw_save'); p.add_argument('public_pem'); a=p.parse_args()
    try:
        raw,key=Path(a.raw_save),Path(a.public_pem)
        if raw.stat().st_size>LIMIT or key.stat().st_size>8192: raise ValueError('Input limit exceeded')
        r=verify(raw.read_bytes(),key.read_bytes())
    except (OSError,ValueError) as e:
        print(json.dumps({'status':'blocked_or_invalid','error_type':type(e).__name__,'migration_performed':False})); return 2
    print(json.dumps(r,indent=2)); return 0 if r['status']=='signature_valid' else 1
if __name__=='__main__': raise SystemExit(main())
