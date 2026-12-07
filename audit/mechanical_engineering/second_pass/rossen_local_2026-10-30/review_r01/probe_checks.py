"""Reviewer r01 targeted probes (read-only, never saves).
blender -b mechanical_engineering.blend --python probe_checks.py -- <out.json>
1. external images / libraries; 2. glass hidden behind pavilion skin (1932) and above the Gatewood portal;
3. ray tests from outside toward the expected window centres (hit material tells if the window is visible);
4. east-entry door covered by stone; 5. lettering offset from name panel."""
import bpy, sys, json, os
from mathutils import Vector
out = sys.argv[sys.argv.index('--') + 1]
F = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'volumes.json')))['frame']
O, U, V = Vector(F['O']), Vector(F['U']), Vector(F['V'])
def P(u, v, z):
    p = O + U * u + V * v
    return Vector((p.x, p.y, z))
res = dict(images=[(i.name, i.filepath, bool(i.packed_file)) for i in bpy.data.images],
           libraries=[l.filepath for l in bpy.data.libraries])
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if all(c.name != 'Asset_mechanical_engineering' for c in o.users_collection):
        o.hide_set(True); o.hide_viewport = True
dg.update()
sc = bpy.context.scene
def ray(origin, target):
    d = (target - origin).normalized()
    hit, loc, n, idx, ob, mw = sc.ray_cast(dg, origin, d)
    if not hit:
        return None
    mat = ob.material_slots[ob.data.polygons[idx].material_index].material.name if ob.type == 'MESH' and ob.material_slots else None
    return dict(obj=ob.name, mat=mat, dist=round((loc - origin).length, 3))
probes = {}
# 1932 pavilion flanking narrow windows: centres at s = 15.66 +/- 2.85 from the NE corner, rows 1 and 2
for side, s in (('NE', 15.66 - 2.85), ('SW', 15.66 + 2.85)):
    u = 69.73 - s
    for row, z in (('row1', 6.0), ('row2', 10.5), ('basement', 1.3)):
        probes[f'1932_pavilion_narrow_{side}_{row}'] = ray(P(u, -20, z), P(u, 0.5, z))
# Gatewood portal bay (u -25.87..-20.91): floor 2 (z 7.5) and floor 3 (z 11.8) at bay centre and right/left thirds
for k, u in (('centre', -23.39), ('NEthird', -21.9), ('SWthird', -24.9)):
    for row, z in (('F2', 7.5), ('F3', 11.8)):
        probes[f'gw_portal_bay_{k}_{row}'] = ray(P(u, -20, z), P(u, 3.0, z))
# Gatewood corner stub (u -28.61..-26.09) floor 2/3 and the bay_upper (u -20.71..-18.27)
for k, u in (('corner_stub', -27.35), ('bay_upper', -19.49)):
    for row, z in (('F2', 7.5), ('F3', 11.8), ('F1', 2.5)):
        probes[f'gw_{k}_{row}'] = ray(P(u, -20, z), P(u, 3.0, z))
# 1932 SW end face (u = 0) above the low connector / in front of Gatewood (v 0.5..4.5)
for v in (1.2, 3.0):
    for z in (6.0, 10.5, 14.0):
        probes[f'1932_SW_end_v{v}_z{z}'] = ray(P(-12, v, z), P(0.5, v, z))
# 1942 east entry: ray toward the door centre on the NE face
res['probes'] = probes
# east entry: find door_glass faces of the east wing and test from outside
ob = bpy.data.objects.get('ME_SP_1942_1948_East_Wing_door_glass')
if ob:
    c = sum((ob.matrix_world @ v.co for v in ob.data.vertices), Vector()) / len(ob.data.vertices)
    d = c.to_2d() - O
    res['east_door_centre_uvz'] = [round(d.dot(U), 2), round(d.dot(V), 2), round(c.z, 2)]
    res['east_door_ray'] = ray(c + U.to_3d() * 15, c)
# lettering offset
for k in range(2):
    t = bpy.data.objects.get(f'ME_SP_Entrance_Name_{k}')
    if t:
        d = t.matrix_world.translation.to_2d() - O
        res[f'name_{k}_uvz'] = [round(d.dot(U), 3), round(d.dot(V), 3), round(t.matrix_world.translation.z, 3)]
json.dump(res, open(out, 'w'), indent=1)
print('PROBE done')
