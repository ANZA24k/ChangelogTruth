"""Verify exported receipt hashes, ordering, release links and payload commitments."""
import argparse
import hashlib
import json
from pathlib import Path


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True)
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()


def verify(receipts):
    previous = {}
    sequence = -1
    for entry in receipts:
        r = dict(entry)
        receipt_hash = r.pop('hash')
        if digest(r) != receipt_hash:
            raise ValueError('receipt hash mismatch')
        if type(r['sequence']) is not int or r['sequence'] <= sequence:
            raise ValueError('receipt ordering mismatch')
        sequence = r['sequence']
        rid = r['release_id']
        if r['previous'] != previous.get(rid, '0' * 64):
            raise ValueError('missing or broken release link')
        previous[rid] = receipt_hash
        if r['event'] == 'ASSESSED':
            if digest(r['payload']['decision']) != r['payload']['decision_hash']:
                raise ValueError('decision hash mismatch')
    return {'receipts': len(receipts), 'release_heads': previous}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('receipts', type=Path, help='JSON array of complete receipt objects')
    args = ap.parse_args()
    print(json.dumps(verify(json.loads(args.receipts.read_text())), sort_keys=True))


if __name__ == '__main__':
    main()
