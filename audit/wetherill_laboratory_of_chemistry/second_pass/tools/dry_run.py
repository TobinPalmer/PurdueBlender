"""Wetherill builder dry run WITHOUT Blender (no slot needed).

Stubs bpy/mathutils/bmesh, executes the assembled builder (main() is guarded), then runs the pure-Python
geometry steps into the builder's own accumulators. Catches Python errors in builder edits before a Blender
slot is spent, and can list the faces inside a box (material, normal, centroid) to debug geometry.
It proves nothing about materials, lighting or the saved file; only a Blender build + fresh-open check does.

  python audit/wetherill_laboratory_of_chemistry/second_pass/tools/dry_run.py [--builder path]
         [--probe x0,y0,z0,x1,y1,z1 [--probe-max 80]] [--only name_prefix]
"""
import argparse, math, os, sys, time, traceback, types

WC = r'C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30'
DEF = os.path.join(WC, 'modular', 'buildings', 'build_wetherill_laboratory_of_chemistry_second_pass.py')


class _Any:
    def __getattr__(self, n):
        if n.startswith('__'):
            raise AttributeError(n)
        return _Any()

    def __call__(self, *a, **k):
        return _Any()

    def __iter__(self):
        return iter(())

    def __getitem__(self, k):
        return _Any()

    def __len__(self):
        return 0


class Vector(list):
    """Minimal mutable stand-in for mathutils.Vector (what the builder's geometry code uses)."""
    def __init__(self, it=(0.0, 0.0, 0.0)):
        list.__init__(self, [float(c) for c in it])
    x = property(lambda s: s[0])
    y = property(lambda s: s[1])
    z = property(lambda s: s[2] if len(s) > 2 else 0.0)

    def normalize(s):
        L = s.length
        if L > 0:
            s[:] = [a / L for a in s]

    def __add__(s, o):
        return Vector(a + b for a, b in zip(s, o))

    def __sub__(s, o):
        return Vector(a - b for a, b in zip(s, o))

    def __iadd__(s, o):
        return Vector(a + b for a, b in zip(s, o))

    def __isub__(s, o):
        return Vector(a - b for a, b in zip(s, o))

    def __mul__(s, k):
        if isinstance(k, (tuple, list)):
            return sum(a * b for a, b in zip(s, k))
        return Vector(a * k for a in s)
    __rmul__ = __mul__

    def __truediv__(s, k):
        return Vector(a / k for a in s)

    def __neg__(s):
        return Vector(-a for a in s)

    def dot(s, o):
        return sum(a * b for a, b in zip(s, o))

    def cross(s, o):
        return Vector((s[1] * o[2] - s[2] * o[1], s[2] * o[0] - s[0] * o[2], s[0] * o[1] - s[1] * o[0]))

    @property
    def length(s):
        return math.sqrt(sum(a * a for a in s))

    def normalized(s):
        L = s.length
        return Vector(a / L for a in s) if L > 0 else Vector(s)

    def copy(s):
        return Vector(s)

    def to_tuple(s, *a):
        return tuple(s)


def stub_modules():
    bpy = types.ModuleType('bpy')
    bpy.__getattr__ = lambda n: _Any()
    mu = types.ModuleType('mathutils')
    mu.Vector = Vector
    mu.Matrix = _Any()
    mu.Euler = _Any()
    mu.Quaternion = _Any()
    bm = types.ModuleType('bmesh')
    bm.__getattr__ = lambda n: _Any()
    sys.modules.update(bpy=bpy, mathutils=mu, bmesh=bm)


STEPS = [('exterior faces', 'build_exterior_faces'), ('pavilion', 'build_pavilion'), ('roof and courts', 'build_roof'),
         ('slabs', 'build_slabs'), ('stairs and cores', 'build_stairs_and_cores'), ('partitions', 'build_partitions'),
         ('lobby', 'build_lobby'), ('WTHR 200', 'build_hall200'), ('room 120', 'build_room120'),
         ('Leighty Commons', 'build_commons'), ('281 lounge', 'build_commons_west'),
         ('Mellon Library', 'build_mellon_library'), ('labs', 'build_labs'),
         ('ceilings and lights', 'build_ceilings_and_lights'), ('corridor trim', 'build_corridor_trim')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--builder', default=DEF)
    ap.add_argument('--probe', default='')
    ap.add_argument('--probe-max', type=int, default=80)
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    stub_modules()
    g = {'__name__': 'dry_run', '__file__': a.builder}
    src = open(a.builder, encoding='utf-8').read()
    exec(compile(src, a.builder, 'exec'), g)
    B = g['Builder'](None, None)
    fails = 0
    for label, fn in STEPS:
        t = time.time()
        try:
            g[fn](B)
            print('step %-20s OK   %.1fs' % (label, time.time() - t))
        except Exception:
            fails += 1
            print('step %-20s FAIL' % label)
            traceback.print_exc(limit=6)
    nf = nv = bad = 0
    zmin, zmax = 1e9, -1e9
    mats = set()
    for name in B.order:
        acc = B.accs[name]
        nf += len(acc.f)
        nv += len(acc.v)
        mats.update(acc.fm)
        for p in acc.v:
            if any(c != c or abs(c) > 1e4 for c in p):
                bad += 1
            zmin, zmax = min(zmin, p[2]), max(zmax, p[2])
        for f in acc.f:
            if len(set(f)) != len(f):
                bad += 1
    print('accumulators %d | faces %d | verts %d | z %.3f..%.3f | materials %d | bad verts/faces %d'
          % (len(B.order), nf, nv, zmin, zmax, len(mats), bad))
    unknown = sorted(m for m in mats if m not in g['MATDEF'])
    print('materials missing from MATDEF:', unknown)
    if a.probe:
        x0, y0, z0, x1, y1, z1 = [float(v) for v in a.probe.split(',')]
        rows = []
        for name in B.order:
            if a.only and not name.startswith(a.only):
                continue
            acc = B.accs[name]
            for f, m in zip(acc.f, acc.fm):
                pts = [acc.v[i] for i in f]
                c = [sum(p[k] for p in pts) / len(pts) for k in range(3)]
                if x0 <= c[0] <= x1 and y0 <= c[1] <= y1 and z0 <= c[2] <= z1:
                    nx, ny, nz = g['newell'](pts)
                    L = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
                    rows.append((round(c[2], 3), name, m, (round(nx / L, 2), round(ny / L, 2), round(nz / L, 2)),
                                 tuple(round(v, 2) for v in c), round(L / 2, 3)))
        rows.sort()
        print('probe faces (centroid inside box): %d' % len(rows))
        for r in rows[:a.probe_max]:
            print('  z %-7s %-34s %-12s n %-18s c %-24s area %s' % r)
    print('DRY RUN', 'FAILED (%d steps)' % fails if fails else 'OK')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
