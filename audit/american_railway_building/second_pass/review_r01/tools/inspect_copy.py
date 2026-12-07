# Reviewer inspection of the UNSAVED cache copy (never saves). Usage: blender -b copy.blend --python inspect_copy.py -- out.json
import bpy, json, math, sys, hashlib
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0]
ORG = Vector((-0.4781, -0.6579, 0.0)); ROT = math.radians(39.3718); L = 15.85466; W = 8.28212
MB = (Matrix.Translation(ORG) @ Matrix.Rotation(ROT, 4, 'Z')).inverted()
COLN = 'Asset_american_railway_building'; SCN = 'Building_american_railway_building'
R = {}
R['blender'] = bpy.app.version_string
R['file'] = bpy.data.filepath
h = hashlib.sha256(open(bpy.data.filepath, 'rb').read()).hexdigest(); R['file_sha256'] = h
R['scenes'] = [s.name for s in bpy.data.scenes]
R['libraries'] = [l.filepath for l in bpy.data.libraries]
R['images'] = [{'name': i.name, 'filepath': i.filepath, 'packed': bool(i.packed_file), 'source': i.source, 'users': i.users} for i in bpy.data.images]
R['fonts'] = [{'name': f.name, 'filepath': f.filepath, 'packed': bool(f.packed_file)} for f in bpy.data.fonts]
R['linked_ids'] = sum(1 for cc in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.collections, bpy.data.node_groups, bpy.data.images) for i in cc if i.library)
col = bpy.data.collections.get(COLN)
R['collection_found'] = col is not None
sc = bpy.data.scenes.get(SCN)
R['scene_found'] = sc is not None
if sc and col:
    R['collection_in_scene'] = col.name in [c.name for c in sc.collection.children_recursive]
objs = list(col.all_objects) if col else []
R['object_count'] = len(objs)
R['types'] = {}
for o in objs:
    R['types'][o.type] = R['types'].get(o.type, 0) + 1
roots = [o for o in objs if 'assetroot' in o.name.lower()]
R['asset_roots'] = []
for r in roots:
    ident = all(abs(r.matrix_world[i][j] - (1.0 if i == j else 0.0)) < 1e-6 for i in range(4) for j in range(4))
    desc = 0
    for o in objs:
        p = o.parent
        while p is not None:
            if p == r:
                desc += 1; break
            p = p.parent
    R['asset_roots'].append({'name': r.name, 'type': r.type, 'identity': ident, 'descendants': desc, 'parent': r.parent.name if r.parent else None})
R['unparented_non_root'] = [o.name for o in objs if o.parent is None and o not in roots][:40]
R['other_scene_objects'] = [o.name for o in (sc.objects if sc else []) if o not in objs][:40]
dg = bpy.context.evaluated_depsgraph_get()

def bframe(v):
    p = MB @ v
    return p

mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
mats_used = {}
ext = []; inter = []
GL = ('glass', 'glaz', 'pane')
gl_comps = []
noms = []
for o in objs:
    if o.type not in {'MESH', 'CURVE', 'FONT'}:
        continue
    oe = o.evaluated_get(dg)
    try:
        me = oe.to_mesh()
    except Exception:
        continue
    mw = oe.matrix_world
    ws = [mw @ v.co for v in me.vertices]
    if not ws:
        oe.to_mesh_clear(); continue
    bs = [bframe(w) for w in ws]
    for w in ws:
        mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    bx = [round(min(b.x for b in bs), 3), round(max(b.x for b in bs), 3)]
    by = [round(min(b.y for b in bs), 3), round(max(b.y for b in bs), 3)]
    bz = [round(min(b.z for b in bs), 3), round(max(b.z for b in bs), 3)]
    mnames = [s.material.name if s.material else None for s in o.material_slots]
    if not any(mnames):
        noms.append(o.name)
    for m in mnames:
        if m:
            mats_used[m] = mats_used.get(m, 0) + 1
    rec = {'n': o.name, 't': o.type, 'v': len(me.vertices), 'f': len(me.polygons), 'mats': mnames, 'xb': bx, 'yb': by, 'z': bz}
    if o.name.startswith('RAIL_'):
        inter.append(rec)
    else:
        ext.append(rec)
    # glazing components
    gidx = {i for i, m in enumerate(mnames) if m and any(k in m.lower() for k in GL)}
    if gidx:
        par = list(range(len(me.vertices)))
        def find(a):
            while par[a] != a:
                par[a] = par[par[a]]; a = par[a]
            return a
        used = set()
        for p in me.polygons:
            if p.material_index in gidx:
                vs = list(p.vertices); used.update(vs)
                for a in vs[1:]:
                    ra, rb = find(vs[0]), find(a)
                    if ra != rb:
                        par[ra] = rb
        comps = {}
        for vi in used:
            comps.setdefault(find(vi), []).append(vi)
        for k, vl in comps.items():
            pts = [bs[i] for i in vl]
            x0, x1 = min(p.x for p in pts), max(p.x for p in pts)
            y0, y1 = min(p.y for p in pts), max(p.y for p in pts)
            z0, z1 = min(p.z for p in pts), max(p.z for p in pts)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            d = {'SE': abs(cy + W / 2), 'NW': abs(cy - W / 2), 'SW': abs(cx + L / 2), 'NE': abs(cx - L / 2)}
            f = min(d, key=d.get)
            if d[f] > 1.0:
                f = 'interior'
            if f == 'SE':
                u0, u1 = x0 + L / 2, x1 + L / 2
            elif f == 'NW':
                u0, u1 = L / 2 - x1, L / 2 - x0
            elif f == 'SW':
                u0, u1 = W / 2 - y1, W / 2 - y0
            elif f == 'NE':
                u0, u1 = y0 + W / 2, y1 + W / 2
            else:
                u0, u1 = x0, x1
            gl_comps.append({'obj': o.name, 'face': f, 'uc': round((u0 + u1) / 2, 3), 'w': round(u1 - u0, 3), 'z0': round(z0, 3), 'z1': round(z1, 3), 'depth': round(d.get(f, 0) if f != 'interior' else min(d.values()), 3)})
    oe.to_mesh_clear()
R['world_bounds'] = {'min': [round(c, 3) for c in mn], 'max': [round(c, 3) for c in mx]}
R['objects_without_material'] = noms[:60]
R['n_objects_without_material'] = len(noms)
R['exterior_objects'] = ext
R['interior_objects_compact'] = ['%s|%s|z%.2f-%.2f|xb%.2f..%.2f|yb%.2f..%.2f' % (r['n'], ','.join([m for m in r['mats'] if m][:2]), r['z'][0], r['z'][1], r['xb'][0], r['xb'][1], r['yb'][0], r['yb'][1]) for r in inter]
gl_comps.sort(key=lambda g: (g['face'], g['z0'] > 2.5, g['uc']))
R['glazing_components'] = gl_comps
# materials
mats = {}
for mname in mats_used:
    m = bpy.data.materials.get(mname)
    info = {'users_objs': mats_used[mname], 'viewport': [round(c, 3) for c in m.diffuse_color]}
    if m.use_nodes and m.node_tree:
        info['nodes'] = sorted({n.bl_idname.replace('ShaderNode', '') for n in m.node_tree.nodes})
        for n in m.node_tree.nodes:
            if n.bl_idname == 'ShaderNodeBsdfPrincipled':
                bc = n.inputs['Base Color']
                info['base'] = 'linked' if bc.is_linked else [round(c, 3) for c in bc.default_value[:3]]
                info['rough'] = round(n.inputs['Roughness'].default_value, 3)
                for key in ('Transmission Weight', 'Transmission'):
                    if key in n.inputs:
                        info['transm'] = round(n.inputs[key].default_value, 3)
                        break
                info['alpha'] = round(n.inputs['Alpha'].default_value, 3)
            if n.bl_idname == 'ShaderNodeTexBrick':
                info['brick'] = {'c1': [round(c, 3) for c in n.inputs['Color1'].default_value[:3]], 'c2': [round(c, 3) for c in n.inputs['Color2'].default_value[:3]],
                                 'mortar': [round(c, 3) for c in n.inputs['Mortar'].default_value[:3]], 'scale': round(n.inputs['Scale'].default_value, 3),
                                 'mortar_size': round(n.inputs['Mortar Size'].default_value, 4), 'bw': round(n.inputs['Brick Width'].default_value, 3), 'rh': round(n.inputs['Row Height'].default_value, 3),
                                 'offset': round(n.offset, 3), 'squash': round(n.squash, 3)}
            if n.bl_idname == 'ShaderNodeValToRGB':
                info.setdefault('ramps', []).append([[round(e.position, 3)] + [round(c, 3) for c in e.color[:3]] for e in n.color_ramp.elements])
            if n.bl_idname == 'ShaderNodeRGB':
                info.setdefault('rgb', []).append([round(c, 3) for c in n.outputs[0].default_value[:3]])
            if n.bl_idname == 'ShaderNodeTexImage':
                info.setdefault('images', []).append(n.image.name if n.image else None)
    mats[mname] = info
R['materials'] = mats
R['cameras_lights'] = [o.name + ':' + o.type for o in objs if o.type in {'CAMERA', 'LIGHT'}]
R['custom_props_root'] = {k: str(roots[0][k])[:200] for k in roots[0].keys()} if roots else {}
json.dump(R, open(OUT, 'w'), indent=1)
print('INSPECT_DONE', OUT, len(objs), len(gl_comps))
