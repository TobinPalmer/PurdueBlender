"""Freeze the current second-pass builder as a per-revision copy (brief section 5).

usage: python audit/massing_union_club_hotel_0d22460/second_pass/tools/snapshot_builder.py rNN
Copies modular/buildings/build_<id>_second_pass.py -> modular/buildings/build_<id>_rNN.py and
modular/buildings/second_pass/build_<id>_{lib,partA,partB,partC,partD}.py -> ..._rNN_{part}.py, with
the module imports in the main copy pointed at the frozen parts. Prints SHA-256 of each copy.
"""
import hashlib
import os
import sys

BID = 'massing_union_club_hotel_0d22460'
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
PARTS = ['lib', 'partA', 'partB', 'partC', 'partD']


def main():
    rev = sys.argv[1]
    assert rev.startswith('r') and rev[1:].isdigit(), rev
    sp = os.path.join(REPO, 'modular', 'buildings', 'second_pass')
    for part in PARTS:
        src = os.path.join(sp, f'build_{BID}_{part}.py')
        dst = os.path.join(sp, f'build_{BID}_{rev}_{part}.py')
        txt = open(src, encoding='utf-8').read()
        open(dst, 'w', encoding='utf-8', newline='\n').write(
            f'# Frozen copy of build_{BID}_{part}.py used for revision {rev}.\n' + txt)
        print(dst, hashlib.sha256(open(dst, 'rb').read()).hexdigest())
    src = os.path.join(REPO, 'modular', 'buildings', f'build_{BID}_second_pass.py')
    dst = os.path.join(REPO, 'modular', 'buildings', f'build_{BID}_{rev}.py')
    txt = open(src, encoding='utf-8').read()
    for part in PARTS:
        txt = txt.replace(f"'build_{BID}_{part}'", f"'build_{BID}_{rev}_{part}'")
    open(dst, 'w', encoding='utf-8', newline='\n').write(
        f'# Frozen copy of build_{BID}_second_pass.py used for revision {rev}.\n' + txt)
    print(dst, hashlib.sha256(open(dst, 'rb').read()).hexdigest())


if __name__ == '__main__':
    main()
