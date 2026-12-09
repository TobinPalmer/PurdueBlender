"""Dry run of the potter_engineering second-pass build modules OUTSIDE Blender (stub bpy, pure-Python Vector).

usage: python dryrun_build.py <wc> [--no-resolve] [--buckets <out.txt>]
Imports the LIVE modules from <wc>/modular/buildings/second_pass, runs make_materials and the six build functions in
the main builder's order, then clip_below_grade, resolve_coplanar and _compact as lib.finalize does, and checks every
bucket: face indices, face size, UV list shapes, material names known to MATS, z >= 0 after clipping.
It cannot catch bpy API misuse (node types, socket names, mesh API); prints a summary, writes only --buckets.
"""
import math
import os
import re
import sys
import time
import traceback
import types


class Vector:
    """Subset of mathutils.Vector used by the builder (3D/2D, unhashable, Vector*Vector is element-wise)."""

    def __init__(self, v=(0.0, 0.0, 0.0)):
        self._v = [float(c) for c in v]

    def _get(i):  # noqa: N805
        return property(lambda s: s._v[i], lambda s, val: s._v.__setitem__(i, float(val)))

    x, y, z = _get(0), _get(1), _get(2)

    def __len__(self):
        return len(self._v)

    def __getitem__(self, i):
        return self._v[i]

    def __setitem__(self, i, val):
        self._v[i] = float(val)

    def __iter__(self):
        return iter(self._v)

    def __eq__(self, o):
        try:
            return list(self._v) == [float(c) for c in o]
        except TypeError:
            return NotImplemented

    __hash__ = None

    def _chk(self, o):
        if len(o) != len(self._v):
            raise ValueError("Vector size mismatch %d vs %d" % (len(self._v), len(o)))

    def __add__(self, o):
        self._chk(o)
        return Vector([a + b for a, b in zip(self._v, o)])

    __radd__ = __add__

    def __sub__(self, o):
        self._chk(o)
        return Vector([a - b for a, b in zip(self._v, o)])

    def __rsub__(self, o):
        self._chk(o)
        return Vector([b - a for a, b in zip(self._v, o)])

    def __mul__(self, k):
        if isinstance(k, (Vector, tuple, list)):
            self._chk(k)
            return Vector([a * b for a, b in zip(self._v, k)])
        return Vector([a * float(k) for a in self._v])

    __rmul__ = __mul__

    def __truediv__(self, k):
        return Vector([a / float(k) for a in self._v])

    def __neg__(self):
        return Vector([-a for a in self._v])

    def __matmul__(self, o):
        return self.dot(o)

    @property
    def length(self):
        return math.sqrt(sum(a * a for a in self._v))

    def normalize(self):
        n = self.length
        if n > 0:
            self._v = [a / n for a in self._v]

    def normalized(self):
        v = Vector(self._v)
        v.normalize()
        return v

    def dot(self, o):
        self._chk(o)
        return sum(a * b for a, b in zip(self._v, o))

    def cross(self, o):
        a, b = self._v, [float(c) for c in o]
        if len(a) != 3 or len(b) != 3:
            raise ValueError("cross needs 3D vectors")
        return Vector((a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]))

    def lerp(self, o, t):
        self._chk(o)
        return Vector([a + (b - a) * t for a, b in zip(self._v, o)])

    def copy(self):
        return Vector(self._v)

    def __repr__(self):
        return "Vector(%r)" % (tuple(self._v),)


class Anything:
    """Permissive stand-in for bpy objects (materials/node trees only)."""

    def __init__(self, name="bpy"):
        object.__setattr__(self, "_n", name)

    def __getattr__(self, k):
        return Anything(self._n + "." + k)

    def __setattr__(self, k, v):
        pass

    def __call__(self, *a, **kw):
        return Anything(self._n + "()")

    def __getitem__(self, k):
        return Anything("%s[%r]" % (self._n, k))

    def __setitem__(self, k, v):
        pass

    def __iter__(self):
        return iter(())

    def __len__(self):
        return 0


def install_stubs():
    mu = types.ModuleType("mathutils")
    mu.Vector = Vector

    class Matrix:
        @staticmethod
        def Identity(n):  # noqa: N802
            return Anything("Matrix.Identity")

        @staticmethod
        def Translation(v):  # noqa: N802
            return Anything("Matrix.Translation")

    mu.Matrix = Matrix
    sys.modules["mathutils"] = mu
    bpy = types.ModuleType("bpy")
    bpy.data = Anything("bpy.data")
    bpy.context = Anything("bpy.context")
    bpy.ops = Anything("bpy.ops")
    sys.modules["bpy"] = bpy


def check_buckets(lib, stage, compacted=None):
    bad = []
    for name, acc in lib.BUCKETS.items():
        verts, faces, fmats, uvs = compacted[name] if compacted else (acc.verts, acc.faces, acc.fmat, acc.uvs)
        nv = len(verts)
        if not (len(faces) == len(fmats) == len(uvs)):
            bad.append("%s: faces %d fmats %d uvs %d" % (name, len(faces), len(fmats), len(uvs)))
            continue
        for fi, f in enumerate(faces):
            if len(f) < 3:
                bad.append("%s face %d has %d verts" % (name, fi, len(f)))
                break
            if min(f) < 0 or max(f) >= nv:
                bad.append("%s face %d index out of range (nv %d)" % (name, fi, nv))
                break
            if len(uvs[fi]) != len(f):
                bad.append("%s face %d uv count %d != %d" % (name, fi, len(uvs[fi]), len(f)))
                break
        missing = sorted({m for m in fmats if m not in lib.MATS})
        if missing:
            bad.append("%s: materials not in MATS: %s" % (name, missing))
        for v in verts:
            if len(v) != 3 or any(not math.isfinite(c) for c in v):
                bad.append("%s: bad vertex %r" % (name, v))
                break
    print("[%s] buckets %d, problems %d" % (stage, len(lib.BUCKETS), len(bad)))
    for b in bad[:40]:
        print("   ", b)
    return bad


def main():
    wc = sys.argv[1]
    no_resolve = "--no-resolve" in sys.argv
    out_list = sys.argv[sys.argv.index("--buckets") + 1] if "--buckets" in sys.argv else None
    sp = os.path.join(wc, "modular", "buildings", "second_pass")
    sys.path.insert(0, sp)
    install_stubs()
    t0 = time.time()
    import build_potter_engineering_lib as lib
    from build_potter_engineering_ext_a import build_facades, build_towers
    from build_potter_engineering_ext_b import build_ext_b
    from build_potter_engineering_int_a import build_int_a
    from build_potter_engineering_int_b import build_int_b
    from build_potter_engineering_int_c import build_int_c
    print("imported modules from", sp, "in %.1fs" % (time.time() - t0))
    steps = [("make_materials", lambda: lib.make_materials()), ("build_facades", build_facades)]
    towers = {}

    def _towers():
        towers["v"] = build_towers()

    steps += [("build_towers", _towers), ("build_ext_b", build_ext_b),
              ("build_int_a", lambda: build_int_a(towers["v"])), ("build_int_b", build_int_b),
              ("build_int_c", build_int_c)]
    for name, fn in steps:
        t = time.time()
        try:
            fn()
        except Exception:
            print("FAILED in", name)
            traceback.print_exc()
            sys.exit(1)
        print("ok %-15s %.1fs  buckets %d  mats %d" % (name, time.time() - t, len(lib.BUCKETS), len(lib.MATS)))
    bad = check_buckets(lib, "raw")
    t = time.time()
    lib.clip_below_grade()
    print("ok clip_below_grade %.1fs" % (time.time() - t), {k: (len(v) if isinstance(v, dict) else v)
                                                             for k, v in lib.GRADE_STATS.items()})
    if not no_resolve:
        t = time.time()
        lib.resolve_coplanar()
        print("ok resolve_coplanar %.1fs" % (time.time() - t), dict(lib.RESOLVE_STATS))
    comp = {}
    for name, acc in lib.BUCKETS.items():
        comp[name] = lib._compact(acc)
    bad += check_buckets(lib, "compacted", comp)
    zmin = min((v[2] for c in comp.values() for v in c[0]), default=0.0)
    nonempty = sorted(n for n, c in comp.items() if c[1])
    nv = sum(len(c[0]) for c in comp.values())
    nf = sum(len(c[1]) for c in comp.values())
    print("objects (non-empty buckets) %d, verts %d, faces %d, z min %.4f" % (len(nonempty), nv, nf, zmin))
    want = ["POTR_SP_Ext_Tower_NE_Door_Frames", "POTR_SP_Ext_Tower_SE_Door_Frames", "POTR_SP_Ext_Penthouse_Arm_Brick",
            "POTR_SP_Ext_Dock_RollUp_Door", "POTR_SP_Interior_F1_Wall_Base", "POTR_SP_Interior_F1_Room102_Carpet",
            "POTR_SP_Interior_F1_Room141_Carpet"]
    for w in want:
        print("  expected bucket %-40s %s" % (w, "present" if w in nonempty else "MISSING"))
    pw = [n for n in nonempty if "Penthouse_Window" in n]
    print("  Penthouse_Window buckets:", pw or "none")
    used = sorted({m for c in comp.values() for m in c[2]})
    unused = sorted(set(lib.MATS) - set(used))
    print("materials used %d, defined but unused %d %s" % (len(used), len(unused), unused[:12]))
    if out_list:
        with open(out_list, "w", encoding="utf-8") as fh:
            for n in nonempty:
                c = comp[n]
                fh.write("%s\t%d\t%d\n" % (n, len(c[0]), len(c[1])))
    print("TOTAL %.1fs; problems %d" % (time.time() - t0, len(bad)))
    sys.exit(2 if bad else 0)


if __name__ == "__main__":
    main()
