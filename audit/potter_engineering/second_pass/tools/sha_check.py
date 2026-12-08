"""Compare the sha256 values listed in a builder snapshot header with the live files.

usage: python sha_check.py <wc> <snapshot.py>
Prints one line per listed file and exits 1 on any mismatch or missing entry.
"""
import hashlib
import os
import re
import sys

wc, snap = sys.argv[1], sys.argv[2]
head = open(snap, encoding="utf-8").read(6000)
pairs = re.findall(r"^\s+(modular/\S+\.py)\s+sha256 ([0-9a-f]{64})", head, re.M)
bad = 0
if len(pairs) < 7:
    print(f"only {len(pairs)} sha entries found in the header")
    bad = 1
for rel, want in pairs:
    p = os.path.join(wc, rel.replace("/", os.sep))
    got = hashlib.sha256(open(p, "rb").read()).hexdigest()
    ok = got == want
    bad |= not ok
    print(f"{'OK ' if ok else 'BAD'} {rel} {got[:12]} (header {want[:12]})")
print("ALL MATCH" if not bad else "MISMATCH")
sys.exit(1 if bad else 0)
