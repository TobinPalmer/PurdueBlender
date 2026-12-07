"""List the block codes of a (zstd-compressed) Blender 5.x .blend file (plain Python 3.14).

Walks the file-block headers and counts block codes, so linked libraries (code 'LI') and
other blocks can be checked without opening Blender. Also searches for the strings given.

python audit/lambertus_hall/second_pass/tools/blend_blocks.py <file.blend> [string ...]
"""
import re
import struct
import sys


def load(p):
    raw = open(p, "rb").read()
    if raw[:4] == b"\x28\xb5\x2f\xfd":
        from compression import zstd
        raw = zstd.decompress(raw)
    return raw


def walk(raw):
    if not raw.startswith(b"BLENDER"):
        raise ValueError("not a .blend")
    if raw[7:9] == b"17":                 # Blender 5.x header 'BLENDER17-01v0502' (17 bytes)
        off, big = 17, True
    else:                                 # legacy 12-byte header
        off, big = 12, False
        ptr8 = raw[7:8] == b"-"
    codes = {}
    names = []
    while off < len(raw):
        code = raw[off:off + 4]
        if big:
            sdna, old, ln, nr = struct.unpack_from("<iQqq", raw, off + 4)
            data = off + 32
        else:
            if ptr8:
                ln, old, sdna, nr = struct.unpack_from("<iQii", raw, off + 4)
                data = off + 24
            else:
                ln, old, sdna, nr = struct.unpack_from("<iIii", raw, off + 4)
                data = off + 20
        if ln < 0 or data + ln > len(raw) or not all(32 <= c < 127 or c == 0 for c in code):
            raise ValueError("block walk failed at offset %d (code %r)" % (off, code))
        k = code.rstrip(b"\x00").decode("ascii", "replace")
        codes[k] = codes.get(k, 0) + 1
        if k in ("LI", "IM", "BR"):
            names.append((k, off))
        if k == "ENDB":
            break
        off = data + ln
    return codes, names


def main():
    raw = load(sys.argv[1])
    codes, names = walk(raw)
    print("header", raw[:17], "bytes", len(raw))
    print("block codes:", dict(sorted(codes.items())))
    print("library blocks (LI):", codes.get("LI", 0), " image blocks (IM):", codes.get("IM", 0),
          " brush blocks (BR):", codes.get("BR", 0))
    for s in sys.argv[2:]:
        n = len(re.findall(re.escape(s.encode()), raw))
        print("string %r: %d occurrence(s)" % (s, n))


if __name__ == "__main__":
    main()
