"""Post-build check for the Union Club Hotel asset: SHA-256, decompressed byte scan for
machine-specific library/brush paths, and a cache copy named r<NN>_<sha12>.blend.

usage: python post_build_check.py <revision tag, e.g. r01>
"""
import hashlib
import os
import shutil
import sys

BID = 'massing_union_club_hotel_0d22460'
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
ASSET = os.path.join(REPO, 'modular', 'buildings', BID + '.blend')
CACHE = os.path.abspath(os.path.join(REPO, '..', 'cache', BID, 'assets'))
NEEDLES = [b'essentials_brushes', b'datafiles\\assets', b'datafiles/assets', b'blender-4.5', b'C:\\Users',
           b'.blend\x00']


def raw_bytes(p):
    data = open(p, 'rb').read()
    if data[:4] == b'\x28\xb5\x2f\xfd':
        from compression import zstd
        return zstd.decompress(data), 'zstd'
    if data[:2] == b'\x1f\x8b':
        import gzip
        return gzip.decompress(data), 'gzip'
    return data, 'none'


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else 'rXX'
    data = open(ASSET, 'rb').read()
    sha = hashlib.sha256(data).hexdigest()
    raw, comp = raw_bytes(ASSET)
    print(f'ASSET {ASSET}\nSIZE {len(data)} COMPRESSION {comp} RAW {len(raw)}\nSHA256 {sha}')
    for nd in NEEDLES:
        hits = []
        start = 0
        while len(hits) < 5:
            k = raw.find(nd, start)
            if k < 0:
                break
            s = raw[max(0, k - 60):k + 80]
            hits.append(s.decode('latin-1').replace('\x00', '|'))
            start = k + 1
        print(f'SCAN {nd!r}: {len(hits)} hit(s)')
        for h in hits:
            print('   ', h)
    os.makedirs(CACHE, exist_ok=True)
    dst = os.path.join(CACHE, f'{tag}_{sha[:12]}.blend')
    shutil.copyfile(ASSET, dst)
    print('CACHED', dst)


main()
