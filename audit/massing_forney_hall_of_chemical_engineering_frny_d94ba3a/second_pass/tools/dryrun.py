"""Dry-run the Forney second-pass builder outside Blender (bpy/bmesh/mathutils stubbed with MagicMock).

Catches Python-level errors (NameError, TypeError, bad helper signatures, index errors) in the pure-geometry
code before a builder is frozen for a real (queued) Blender build. It does NOT validate Blender API usage.

usage: python dryrun.py [builder.py] [--probe x0 x1 y0 y1 z0 z1] [--bounds PREFIX ...]
Prints OK + per-mesh-accumulator face counts and local-frame bounds (x', y', z) for names matching PREFIX.
--probe also lists, per accumulator, the faces whose centroid lies inside the building-frame box.
"""
import sys, os, runpy, math, traceback, types
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
BID = 'massing_forney_hall_of_chemical_engineering_frny_d94ba3a'
args = sys.argv[1:]
builder = os.path.join(WC, 'modular', 'buildings', 'second_pass', 'build_%s_second_pass.py' % BID)
prefixes = []
probe = None
if args and not args[0].startswith('--'):
    builder = os.path.abspath(args.pop(0))
if args and args[0] == '--probe':
    probe = [float(x) for x in args[1:7]]
    args = args[7:]
if args and args[0] == '--bounds':
    prefixes = args[1:]

class FakeNodes(list):
    """node_tree.nodes stand-in: iterable with typed nodes, plus new/get/remove and str indexing."""
    def new(self, *a, **k):
        n = mock.MagicMock(); n.type = (a[0] if a else k.get('type', 'NODE')); self.append(n); return n

    def get(self, *a, **k):
        return mock.MagicMock()

    def remove(self, *a, **k):
        return None

    def __getitem__(self, key):
        if isinstance(key, (int, slice)):
            return list.__getitem__(self, key)
        return mock.MagicMock()


def make_mat(*a, **k):
    m = mock.MagicMock()
    nodes = FakeNodes()
    for t in ('OUTPUT_MATERIAL', 'BSDF_PRINCIPLED', 'EMISSION', 'MIX_SHADER', 'BSDF_TRANSPARENT', 'BSDF_GLASS',
              'TEX_COORD', 'LIGHT_PATH', 'ADD_SHADER', 'BSDF_DIFFUSE', 'MAPPING'):
        n = mock.MagicMock(); n.type = t; nodes.append(n)
    m.node_tree.nodes = nodes
    return m


for name in ('bpy', 'bmesh', 'mathutils', 'bpy.types', 'bpy.props'):
    sys.modules[name] = mock.MagicMock(name=name)
sys.modules['bpy'].data.materials.new.side_effect = make_mat
sys.argv = ['blender', '--', os.path.join(os.environ.get('TEMP', '.'), 'frny_dryrun_out.blend')]
try:
    g = runpy.run_path(builder, run_name='__main__')
except SystemExit as e:
    print('SystemExit', e); sys.exit(2)
except Exception:
    traceback.print_exc(); print('DRYRUN FAILED'); sys.exit(1)

SX, SY, EX, EY = g['SX'], g['SY'], g['EX'], g['EY']
L = math.hypot(EX - SX, EY - SY); CC, SS = (EX - SX) / L, (EY - SY) / L


def loc(v):          # MB accumulators store building-frame (x', y', z) vertices; W3() is applied at build time
    return (v[0], v[1], v[2])


MBc = g['MB']
mbs = [(k, v) for k, v in g.items() if isinstance(v, MBc)]
for d in list(g.values()):
    if isinstance(d, dict):
        mbs += [('%s' % kk, vv) for kk, vv in d.items() if isinstance(vv, MBc)]
seen = set(); tot_f = 0
rows = []
for k, mb in mbs:
    if id(mb) in seen:
        continue
    seen.add(id(mb))
    tot_f += len(mb.f)
    if prefixes and not any(mb.name.startswith(p) for p in prefixes):
        continue
    if not mb.v:
        rows.append('%-44s faces=%6d (empty)' % (mb.name, len(mb.f))); continue
    if getattr(mb, 'local', False):
        rows.append('%-44s faces=%6d (local proto)' % (mb.name, len(mb.f))); continue
    P = [loc(v) for v in mb.v]
    rows.append('%-44s faces=%6d x\' %.2f..%.2f y\' %.2f..%.2f z %.2f..%.2f' % (
        mb.name, len(mb.f), min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P),
        min(p[2] for p in P), max(p[2] for p in P)))
print('\n'.join(sorted(rows)))
if probe:
    x0, x1, y0, y1, z0, z1 = probe
    for k, mb in mbs:
        if getattr(mb, 'local', False) or not mb.v:
            continue
        hit = 0; zt = -1e9
        for f in mb.f:
            idx = f[0] if isinstance(f, tuple) and f and isinstance(f[0], (list, tuple)) else f
            pts = [mb.v[i] for i in idx]
            cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
            cz = sum(p[2] for p in pts) / len(pts)
            if x0 <= cx <= x1 and y0 <= cy <= y1 and z0 <= cz <= z1:
                hit += 1; zt = max(zt, max(p[2] for p in pts))
        if hit:
            print('PROBE %-44s faces=%5d zmax %.2f' % (mb.name, hit, zt))
print('DRYRUN OK accumulators=%d faces=%d builder=%s' % (len(seen), tot_f, os.path.basename(builder)))
