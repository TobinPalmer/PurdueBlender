"""Express-lane probe of the r02 builder code paths that do not need the boolean wall build (never saves).

run_blender.py --building massing_ralph_bettye_bailey_hall_406c4db -- <r01 cache .blend> \
    --python <this> -- <r01 cache .blend> <out.json> [suffix]
Execs the builder parts (geom, part2, part3, part4 + suffix, default the working copies) into a private
namespace, opens the r01 cache copy through sp_kit.Asset with the r02 KEEP_REGEX, then runs check_plan,
ensure_root, make_materials, carry_interior (a second-pass file must take the keep path), build_trims,
build_details, build_site, build_roofs and cleanup. build_walls (the boolean wall build) is skipped.
Reports per-object counts, open / non-manifold edges, tiny faces, bounds, and membrane / drain heights.
Asset.save is replaced by a function that raises, so the probe can never write the file.
"""
import bpy
import bmesh
import json
import os
import sys

a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = a[0], a[1]
SUF = a[2] if len(a) > 2 else ''
BID = 'massing_ralph_bettye_bailey_hall_406c4db'
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'scripts', 'second_pass'))
import sp_kit as K  # noqa: E402


def _no_save(self):
    raise RuntimeError('probe_r02_part4 must never save the asset')


K.Asset.save = _no_save
BLD = os.path.join(REPO, 'modular', 'buildings')
ns = {'__name__': 'baly_probe_parts', 'os': os, 'sys': sys, 'BID': BID, 'ASSET': SRC, 'SUFFIX': SUF,
      'HERE': BLD, 'REPO': REPO}
for part in ('geom', 'part2', 'part3', 'part4'):
    f = os.path.join(BLD, 'second_pass', 'build_%s_second_pass_%s%s.py' % (BID, part, SUF))
    exec(compile(open(f, encoding='utf-8').read(), f, 'exec'), ns)

errs = ns['check_plan'](False)
if errs:
    raise RuntimeError('plan check failed: %s' % errs)
A = K.Asset(SRC, BID, keep_regex=ns['KEEP_REGEX'], prefix=ns['PFX'])
kept = sorted(o.name for o in A.col.all_objects)
ns['ensure_root'](A)
ns['make_materials'](A)
interior = ns['carry_interior'](A)
ns['build_trims'](A)
ns['build_details'](A)
site = ns['build_site'](A)
roofs = ns['build_roofs'](A)
ns['cleanup'](A)
info = ns['_summary'](A)


def stats(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    M = ob.matrix_world
    ws = [M @ v.co for v in bm.verts]
    open_e = sum(1 for e in bm.edges if len(e.link_faces) == 1)
    nonman = sum(1 for e in bm.edges if len(e.link_faces) > 2)
    tiny = sum(1 for f in bm.faces if f.calc_area() < 1e-7)
    top = [M @ v.co for f in bm.faces if f.normal.z > 0.5 for v in f.verts]
    r = {'verts': len(bm.verts), 'faces': len(bm.faces), 'open_edges': open_e, 'nonmanifold_edges': nonman,
         'tiny_faces': tiny, 'materials': [m.name for m in ob.data.materials],
         'min': [round(min(w[k] for w in ws), 4) for k in range(3)],
         'max': [round(max(w[k] for w in ws), 4) for k in range(3)]}
    if top:
        r['upfacing_z'] = [round(min(w.z for w in top), 4), round(max(w.z for w in top), 4)]
    bm.free()
    return r


res = {'source': SRC, 'suffix': SUF, 'kept_after_asset_purge': kept, 'interior': interior.name,
       'summary': info, 'objects': {}}
for ob in sorted(A.col.all_objects, key=lambda o: o.name):
    if ob.type == 'MESH':
        res['objects'][ob.name] = stats(ob)
res['new_r02_objects'] = [o.name for o in site + roofs]
res['dup_material_names'] = [m.name for m in bpy.data.materials if '.0' in m.name[-4:]]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as fh:
    json.dump(res, fh, indent=1)
short = {k: (v['verts'], v['faces'], v['open_edges'], v['nonmanifold_edges'], v['tiny_faces'])
         for k, v in res['objects'].items() if k in res['new_r02_objects'] or 'Parapet' in k or 'Paving' in k}
print('PROBE_R02_RESULT objects %d bounds %s..%s new %s dupmats %s'
      % (info['objects'], info['bounds_min'], info['bounds_max'], json.dumps(short), res['dup_material_names']),
      flush=True)
