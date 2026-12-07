"""Locate which .blend blocks hold given byte strings (plain Python, no Blender).

usage: python blend_string_locator.py <file.blend> [needle ...]
Decompresses zstd/gzip if needed, walks the BHead list (old 12-byte and new 17-byte headers),
parses SDNA for struct names and prints, per hit: block code, struct name, owning ID (the
nearest preceding non-DATA block) and a short context snippet.
"""
import gzip
import struct
import sys

DEFAULT = [b'essentials_brushes', b'blender-4.5.15', b'OneDrive', b'workspaces.blend']


def load(p):
    raw = open(p, 'rb').read()
    if raw[:4] == b'\x28\xb5\x2f\xfd':
        from compression import zstd
        raw = zstd.decompress(raw)
    elif raw[:2] == b'\x1f\x8b':
        raw = gzip.decompress(raw)
    return raw


def blocks(d):
    assert d[:7] == b'BLENDER', d[:12]
    if d[7:9].isdigit():                      # new header: BLENDER17-01v0502, LargeBHead8
        off, fmt, size = int(d[7:9]), '<4siQqq', 32
        def unpack(o):
            c, s, old, ln, nr = struct.unpack_from(fmt, d, o)
            return c, s, ln, nr
    else:                                     # old header: BLENDER-v405, SmallBHead8
        off, fmt, size = 12, '<4siQii', 24
        def unpack(o):
            c, ln, old, s, nr = struct.unpack_from(fmt, d, o)
            return c, s, ln, nr
    out = []
    while off + size <= len(d):
        c, s, ln, nr = unpack(off)
        out.append((off, c, s, ln, off + size))
        if c == b'ENDB':
            break
        off += size + ln
    return out


def sdna(d, blk):
    o = blk[4]
    assert d[o:o + 8] == b'SDNANAME'
    o += 8

    def strings(o):
        n = struct.unpack_from('<i', d, o)[0]
        o += 4
        res = []
        for _ in range(n):
            e = d.index(b'\0', o)
            res.append(d[o:e].decode('latin1'))
            o = e + 1
        return res, (o + 3) & ~3
    names, o = strings(o)
    assert d[o:o + 4] == b'TYPE'
    types, o = strings(o + 4)
    assert d[o:o + 4] == b'TLEN'
    o += 4 + 2 * len(types)
    o = (o + 3) & ~3
    assert d[o:o + 4] == b'STRC'
    n = struct.unpack_from('<i', d, o + 4)[0]
    o += 8
    structs = []
    for _ in range(n):
        t, nf = struct.unpack_from('<hh', d, o)
        structs.append(types[t])
        o += 4 + 4 * nf
    return structs


def main():
    p = sys.argv[1]
    needles = [s.encode() for s in sys.argv[2:]] or DEFAULT
    d = load(p)
    bl = blocks(d)
    dna = next((b for b in bl if b[1] == b'DNA1'), None)
    structs = sdna(d, dna) if dna else []
    print('header', d[:17], 'blocks', len(bl), 'structs', len(structs))
    for nd in needles:
        start = 0
        while True:
            i = d.find(nd, start)
            if i < 0:
                break
            start = i + 1
            k = max(j for j, b in enumerate(bl) if b[0] <= i)
            off, code, s, ln, data0 = bl[k]
            owner = next((bl[j] for j in range(k, -1, -1) if bl[j][1] != b'DATA'), None)
            oname = ''
            if owner:
                seg = d[owner[4]:owner[4] + 400]
                tag = owner[1][:2]
                q = seg.find(tag)
                if q >= 0:
                    oname = seg[q:q + 64].split(b'\0')[0].decode('latin1', 'replace')
            a = max(i - 40, 0)
            ctx = d[a:i + 120].replace(b'\0', b'|')
            sname = structs[s] if 0 <= s < len(structs) else '?'
            print(f'{nd.decode()} @{i}: block {code} sdna {s} {sname} len {ln} '
                  f'owner {owner[1] if owner else None} {oname!r}\n   {ctx!r}')


if __name__ == '__main__':
    main()
