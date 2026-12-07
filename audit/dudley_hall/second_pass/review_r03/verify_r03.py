import bpy, os, json, math, hashlib
from mathutils import Vector

BLEND_PATH = "modular/buildings/dudley_hall.blend"
OUT_DIR = os.path.abspath("audit/dudley_hall/second_pass/review_r03")
REND_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(REND_DIR, exist_ok=True)

def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

digest = sha256(BLEND_PATH)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_dudley_hall")
all_objs = list(bpy.data.objects)
col_objs = list(col.all_objects) if col else []

dg = bpy.context.evaluated_depsgraph_get()
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
total_verts = 0; total_faces = 0
for o in col_objs:
    if o.type == 'MESH':
        oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world
        for v in me.vertices:
            w = mw @ v.co
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        total_verts += len(me.vertices); total_faces += len(me.polygons)
        oe.to_mesh_clear()

audit = {
    "asset_path": BLEND_PATH,
    "asset_sha256": digest,
    "scene_name": sc.name,
    "collection_name": col.name if col else None,
    "total_scene_objects": len(all_objs),
    "objects_in_collection": len(col_objs),
    "objects_outside_collection": [o.name for o in all_objs if o not in col_objs],
    "cameras_in_asset": [o.name for o in col_objs if o.type == 'CAMERA'],
    "lights_in_asset": [o.name for o in col_objs if o.type == 'LIGHT'],
    "total_verts": total_verts,
    "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn],
    "bounds_max": [round(x, 4) for x in mx],
    "external_libraries": [l.filepath for l in bpy.data.libraries],
    "images": [{"name": i.name, "packed": bool(i.packed_file)} for i in bpy.data.images],
    "texts": [t.name for t in bpy.data.texts]
}
with open(os.path.join(OUT_DIR, "geometry_audit.json"), "w") as f:
    json.dump(audit, f, indent=2)
print("DUDLEY_R03_AUDIT:", digest, "OBJS:", len(all_objs), len(col_objs))

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 16
sc.cycles.use_denoising = True
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.cycles.max_bounces = 4
sc.render.resolution_x = 800
sc.render.resolution_y = 500
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = -0.35

w = bpy.data.worlds.new('DUDL_V2_World'); w.use_nodes = True
nt = w.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1.0); bg.inputs[1].default_value = 0.65
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs[0], out.inputs[0])
sc.world = w

sun_d = bpy.data.lights.new('DUDL_V2_Sun', 'SUN')
sun_d.energy = 2.6; sun_d.angle = math.radians(2)
sun = bpy.data.objects.new('DUDL_V2_Sun', sun_d)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(48), 0, math.radians(38))

bpy.ops.mesh.primitive_plane_add(size=500, location=(208, -27, -0.02))
g = bpy.context.active_object; g.name = 'DUDL_V2_Ground'
gm = bpy.data.materials.new('DUDL_V2_GroundMat'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.34, 0.31, 1)
g.data.materials.append(gm)

def set_cam(loc, target, lens=32):
    for o in list(sc.objects):
        if o.name.startswith('DUDL_V2_Cam'): bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new('DUDL_V2_Cam'); cd.lens = lens; cd.clip_start = 0.1; cd.clip_end = 2000
    c = bpy.data.objects.new('DUDL_V2_Cam', cd); sc.collection.objects.link(c)
    c.location = Vector(loc)
    c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = c

def render(name):
    sc.render.filepath = os.path.join(REND_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("DUDLEY_R03_RENDERED:", name)

# Exterior North regression check
set_cam((284.0, 18.0, 18.0), (218.0, -20.0, 11.0), lens=32)
render("ext_ne_oblique")

# 3 Interior 100%-native verification probes
sc.view_settings.exposure = 0.0
set_cam((190.0, -20.5, 14.0), (218.0, -20.5, 13.8), lens=24)
render("probe_f4_learning_factory")

set_cam((196.5, -21.2, 13.8), (199.5, -18.5, 13.5), lens=34)
render("probe_f4_cnc_closeup")

set_cam((194.0, -24.0, 2.2), (214.0, -17.0, 3.0), lens=24)
render("probe_highbay_north_reveals")

print("DUDLEY_R03_ALL_DONE")
