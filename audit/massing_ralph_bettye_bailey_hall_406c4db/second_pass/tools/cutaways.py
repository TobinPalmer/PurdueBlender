# Interior-status cutaways (brief 1.6). Read-only: never saves the .blend.
# Usage (via run_blender): -- <asset.blend> --python cutaways.py -- <ABS out_dir> <prefix> <collection> [plan_z_list e.g. 2.5,6.5]
# Renders orthographic cutaways with camera clip_start at the section plane, Cycles CPU, cheap settings.
import bpy, sys, math, os, json
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out_dir, prefix, coll_name = argv[0], argv[1], argv[2]
plan_z = [float(v) for v in argv[3].split(',')] if len(argv) > 3 else [2.5]
os.makedirs(out_dir, exist_ok=True)

coll = bpy.data.collections[coll_name]
scene = None
for sc in bpy.data.scenes:
    if coll.name in [c.name for c in sc.collection.children_recursive]:
        scene = sc
        break
if scene is None:
    raise RuntimeError('collection %s not linked to any scene' % coll_name)

# object/collection inventory for the interior-status record
inv = []
for ob in coll.all_objects:
    rec = {'name': ob.name, 'type': ob.type, 'parent': ob.parent.name if ob.parent else None,
           'collections': [c.name for c in ob.users_collection], 'hide_render': ob.hide_render}
    if ob.type == 'MESH':
        rec['verts'] = len(ob.data.vertices)
        rec['faces'] = len(ob.data.polygons)
        rec['materials'] = [s.material.name if s.material else None for s in ob.material_slots]
        ws = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        rec['bounds'] = [[round(min(v[i] for v in ws), 3), round(max(v[i] for v in ws), 3)] for i in range(3)]
    inv.append(rec)

pts = []
for ob in coll.all_objects:
    if ob.type == 'MESH' and not ob.hide_render:
        pts += [ob.matrix_world @ Vector(c) for c in ob.bound_box]
mn = [min(p[i] for p in pts) for i in range(3)]
mx = [max(p[i] for p in pts) for i in range(3)]
cx, cy, cz = [(mn[i] + mx[i]) / 2 for i in range(3)]
dx, dy, dz = [mx[i] - mn[i] for i in range(3)]

# render settings (Cycles CPU only)
r = scene.render
r.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 16
scene.cycles.use_denoising = True
r.resolution_percentage = 100
r.film_transparent = False
r.image_settings.file_format = 'JPEG'
r.image_settings.quality = 88

world = bpy.data.worlds.new('CUT_World')
world.use_nodes = True
bg = world.node_tree.nodes.get('Background')
bg.inputs[0].default_value = (0.75, 0.8, 0.88, 1.0)
bg.inputs[1].default_value = 0.8
scene.world = world

helpers = []
def add_obj(name, data):
    ob = bpy.data.objects.new(name, data)
    scene.collection.objects.link(ob)
    helpers.append(ob)
    return ob

sun = bpy.data.lights.new('CUT_Sun', 'SUN')
sun.energy = 2.5
add_obj('CUT_Sun', sun).rotation_euler = (math.radians(50), 0, math.radians(30))

def area_light(name, loc, rot, sx, sy, energy):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.shape = 'RECTANGLE'
    ld.size, ld.size_y, ld.energy = sx, sy, energy
    ob = add_obj(name, ld)
    ob.location, ob.rotation_euler = loc, rot
    return ob

def render_view(tag, cam_loc, cam_rot, clip_start, horiz, vert, light):
    cd = bpy.data.cameras.new('CUT_Cam_' + tag)
    cd.type = 'ORTHO'
    pad = 4.0
    cd.ortho_scale = max(horiz, vert) + pad
    cd.clip_start = clip_start
    cd.clip_end = clip_start + 200.0
    cam = add_obj('CUT_Cam_' + tag, cd)
    cam.location, cam.rotation_euler = cam_loc, cam_rot
    scene.camera = cam
    if horiz >= vert:
        r.resolution_x = 1100
        r.resolution_y = max(240, int(1100 * (vert + pad) / (horiz + pad)))
    else:
        r.resolution_y = 1100
        r.resolution_x = max(240, int(1100 * (horiz + pad) / (vert + pad)))
    for h in helpers:
        if h.type == 'LIGHT' and h.data.type == 'AREA':
            h.hide_render = (h is not light)
    path = os.path.join(out_dir, '%s_%s.jpg' % (prefix, tag))
    r.filepath = path
    bpy.ops.render.render(write_still=True, scene=scene.name)
    return path

out = []
# E-W section looking north (cut at cy), camera south
L = area_light('CUT_L_N', (cx, cy - 0.15, cz), (math.radians(90), 0, 0), dx + 2, dz + 2, 4000)
out.append(render_view('section_looking_north', (cx, mn[1] - 30, cz), (math.radians(90), 0, 0),
                       (cy - (mn[1] - 30)), dx, dz, L))
# N-S section looking east (cut at cx), camera west
L = area_light('CUT_L_E', (cx - 0.15, cy, cz), (0, math.radians(-90), 0), dz + 2, dy + 2, 4000)
out.append(render_view('section_looking_east', (mn[0] - 30, cy, cz), (math.radians(90), 0, math.radians(-90)),
                       (cx - (mn[0] - 30)), dy, dz, L))
# plan cuts looking down
for z in plan_z:
    L = area_light('CUT_L_P%.1f' % z, (cx, cy, z - 0.15), (0, 0, 0), dx + 2, dy + 2, 4000)
    out.append(render_view('plan_cut_z%.1f' % z, (cx, cy, mx[2] + 30), (0, 0, 0),
                           (mx[2] + 30 - z), dx, dy, L))

with open(os.path.join(out_dir, '%s_inventory.json' % prefix), 'w') as f:
    json.dump({'collection': coll_name, 'scene': scene.name, 'bounds_min': mn, 'bounds_max': mx,
               'section_planes': {'x': cx, 'y': cy, 'plan_z': plan_z}, 'renders': out, 'objects': inv}, f, indent=1)
print('CUTAWAYS_DONE', out)
