"""Express-lane probe of the r03 builder changes that can run without the boolean wall wings (never saves).

run_blender.py --building massing_ralph_bettye_bailey_hall_406c4db -- <r01 cache .blend> \
    --python <this> -- <r01 cache .blend> <out.json> [suffix]
Execs the builder parts (geom, part2, part3, part4 + suffix; default the working copies) into a private
namespace, opens the r01 cache copy through sp_kit.Asset with the builder KEEP_REGEX and runs check_plan,
ensure_root, make_materials, carry_interior, build_infill (the south notch infill with the r03 flush F2 window
pockets; the MAIN / LR1 / WELL wings with their boolean openings are skipped), build_trims, build_details
(r03 AHU), build_site, build_roofs and cleanup. Reports per-object mesh checks, the infill pocket faces, the
AHU parts, and the brick material settings. Asset.save is replaced by a function that raises.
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
    raise RuntimeError('probe_r03_parts must never save the asset')


K.Asset.save = _no_save
BLD = os.path.join(REPO, 'modular', 'buildings')
ns = {'__name__': 'baly_probe_r03', 'os': os, 'sys': sys, 'BID': BID, 'ASSET': SRC, 'SUFFIX': SUF,
      'HERE': BLD, 'REPO': REPO}
for part in ('geom', 'part2', 'part3', 'part4'):
    f = os.path.join(BLD, 'second_pass', 'build_%s_second_pass_%s%s.py' % (BID, part, SUF))
    exec(compile(open(f, encoding='utf-8').read(), f, 'exec'), ns)

errs = ns['check_plan'](False)
if errs:
    raise RuntimeError('plan check failed: %s' % errs)
A = K.Asset(SRC, BID, keep_regex=ns['KEEP_REGEX'], prefix=ns['PFX'])
ns['ensure_root'](A)
ns['make_materials'](A)
mats = {}
for key in ('brick', 'soldier', 'buff', 'rtu', 'deck'):
    m = A.mat(key)
    p = m.node_tree.nodes['Principled BSDF']
    r = {'name': m.name, 'specular_ior_level': round(p.inputs['Specular IOR Level'].default_value, 4),
         'roughness': round(p.inputs['Roughness'].default_value, 4),
         'metallic': round(p.inputs['Metallic'].default_value, 4)}
    bt = [n for n in m.node_tree.nodes if n.type == 'TEX_BRICK']
    if bt:
        r['color1'] = [round(x, 4) for x in bt[0].inputs['Color1'].default_value[:3]]
        r['color2'] = [round(x, 4) for x in bt[0].inputs['Color2'].default_value[:3]]
        r['mortar'] = [round(x, 4) for x in bt[0].inputs['Mortar'].default_value[:3]]
    else:
        r['base_color'] = [round(x, 4) for x in p.inputs['Base Color'].default_value[:3]]
    mats[key] = r
for key in ('brick', 'soldier'):
    if abs(mats[key]['specular_ior_level'] - ns['BRICK_SPEC']) > 1e-6:
        raise RuntimeError('%s specular %s != BRICK_SPEC %s' % (key, mats[key]['specular_ior_level'], ns['BRICK_SPEC']))
interior = ns['carry_interior'](A)
infill = ns['build_infill'](A)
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
    r = {'verts': len(bm.verts), 'faces': len(bm.faces),
         'open_edges': sum(1 for e in bm.edges if len(e.link_faces) == 1),
         'nonmanifold_edges': sum(1 for e in bm.edges if len(e.link_faces) > 2),
         'tiny_faces': sum(1 for f in bm.faces if f.calc_area() < 1e-7),
         'materials': [m.name for m in ob.data.materials],
         'faces_per_material': [sum(1 for f in bm.faces if f.material_index == k) for k in range(len(ob.data.materials))],
         'min': [round(min(w[k] for w in ws), 4) for k in range(3)],
         'max': [round(max(w[k] for w in ws), 4) for k in range(3)]}
    bm.free()
    return r


def pocket_report(ob):
    """South-facing faces of the infill by plane y, and the pocket backs inside the F2 window band."""
    levels, backs = {}, []
    for p in ob.data.polygons:
        if p.normal.y < -0.9:
            levels.setdefault(round(p.center.y, 3), 0)
            levels[round(p.center.y, 3)] += 1
            zs = [ob.data.vertices[i].co.z for i in p.vertices]
            xs = [ob.data.vertices[i].co.x for i in p.vertices]
            if min(zs) > 6.30 and max(zs) < 7.86 and p.center.y > -16.60:
                backs.append({'x': [round(min(xs), 3), round(max(xs), 3)], 'z': [round(min(zs), 3), round(max(zs), 3)],
                              'y': round(p.center.y, 3), 'area': round(p.area, 4)})
    return {'south_facing_planes_y': {str(k): v for k, v in sorted(levels.items())}, 'pocket_backs': backs}


res = {'source': SRC, 'suffix': SUF, 'interior': interior.name, 'summary': info, 'materials': mats,
       'infill': pocket_report(infill), 'objects': {}}
for ob in sorted(A.col.all_objects, key=lambda o: o.name):
    if ob.type == 'MESH':
        res['objects'][ob.name] = stats(ob)
names = set(res['objects'])
res['checks'] = {'ahu_present': 'BALY_WellAHUAndDucts' in names,
                 'old_rtu_absent': 'BALY_RooftopUnits' not in names,
                 'no_tmp_objects': not any('tmp' in n for n in names),
                 'dup_material_names': [m.name for m in bpy.data.materials if '.0' in m.name[-4:]]}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, 'w', encoding='utf-8') as fh:
    json.dump(res, fh, indent=1)
short = {k: (v['verts'], v['faces'], v['open_edges'], v['nonmanifold_edges'], v['tiny_faces'])
         for k, v in res['objects'].items() if k in ('BALY_SouthRecessInfill', 'BALY_WellAHUAndDucts')}
print('PROBE_R03_RESULT objects %d bounds %s..%s %s pockets %d checks %s brick %s'
      % (info['objects'], info['bounds_min'], info['bounds_max'], json.dumps(short),
         len(res['infill']['pocket_backs']), json.dumps(res['checks']), json.dumps(mats['brick'])), flush=True)
