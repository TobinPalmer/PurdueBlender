import bpy
import os, sys, json, math, hashlib
from mathutils import Vector

ASSET = "modular/buildings/bell_tower.blend"
BASE_OUT = os.path.abspath("audit/bell_tower/second_pass/review_r05")
OUT_DIR = os.path.join(BASE_OUT, "renders")
os.makedirs(OUT_DIR, exist_ok=True)

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

digest = sha256_file(ASSET)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_bell_tower")
objs = list(col.all_objects) if col else []
dg = bpy.context.evaluated_depsgraph_get()

# 1. Metadata & Portability Inspection
mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
mesh_objs = []; cameras_or_lights = []; missing_mat = []; total_verts = 0; total_faces = 0; mats_used = set()
for o in objs:
    if o.type in {'CAMERA', 'LIGHT'}:
        cameras_or_lights.append({"name": o.name, "type": o.type})
    elif o.type == 'MESH':
        mesh_objs.append(o)
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        total_verts += len(me.vertices); total_faces += len(me.polygons)
        for v in me.vertices:
            w = oe.matrix_world @ v.co
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
        oe.to_mesh_clear()
        ms = [m.name for m in o.data.materials if m is not None]
        if not ms: missing_mat.append(o.name)
        mats_used.update(ms)

unpacked = [img.name for img in bpy.data.images if img.source in {'FILE', 'SEQUENCE', 'MOVIE'} and img.packed_file is None]
ext_libs = [l.name for l in bpy.data.libraries]
texts = [t.name for t in bpy.data.texts]
stray = [o.name for o in bpy.data.objects if col and o.name not in {x.name for x in col.all_objects}]
root_obj = bpy.data.objects.get("AssetRoot_bell_tower")

insp = {
    "asset_path": ASSET, "asset_sha256": digest,
    "scenes": [s.name for s in bpy.data.scenes], "active_scene": sc.name,
    "collections": [c.name for c in bpy.data.collections],
    "expected_collection_present": col is not None,
    "stray_objects_outside_collection": stray,
    "asset_root": {"name": root_obj.name, "loc": [round(x, 4) for x in root_obj.location], "rot_deg": [round(math.degrees(x), 4) for x in root_obj.rotation_euler], "scale": [round(x, 4) for x in root_obj.scale]} if root_obj else None,
    "object_count": len(objs), "mesh_object_count": len(mesh_objs),
    "cameras_or_lights_in_asset": cameras_or_lights,
    "total_verts": total_verts, "total_faces": total_faces,
    "bounds_min": [round(x, 4) for x in mn], "bounds_max": [round(x, 4) for x in mx],
    "size_m": [round(x, 4) for x in (mx - mn)],
    "unpacked_images": unpacked, "external_libraries": ext_libs, "text_scripts": texts,
    "missing_material_objs": missing_mat, "materials_count": len(mats_used),
}
with open(os.path.join(BASE_OUT, "inspection_report.json"), "w") as f:
    json.dump(insp, f, indent=2)
print("BELL TOWER r05 INSPECTION:", json.dumps(insp, indent=2))

# 2. Independent Verification Renders (100% NATIVE INTERIOR LIGHTING!)
ang = math.radians(39.36098161999598)
u_dir = Vector((math.cos(ang), math.sin(ang), 0.0))
v_dir = Vector((-math.sin(ang), math.cos(ang), 0.0))
def pt(u, v, z): return u_dir * u + v_dir * v + Vector((0.0, 0.0, z))

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 14
sc.cycles.use_denoising = True
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 4
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'

w = bpy.data.worlds.new('VR_BT5_World')
w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.62, 0.74, 0.90, 1.0); bg.inputs[1].default_value = 0.65
out = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0], out.inputs[0])
sc.world = w

sun_d = bpy.data.lights.new('VR_BT5_Sun', 'SUN'); sun_d.energy = 2.8; sun_d.angle = math.radians(1.5)
sun = bpy.data.objects.new('VR_BT5_Sun', sun_d); sc.collection.objects.link(sun)

bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.02))
gnd = bpy.context.active_object; gnd.name = 'VR_BT5_Ground'
gm = bpy.data.materials.new('VR_BT5_GroundMat'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.33, 0.30, 1.0)
gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
gnd.data.materials.append(gm)

cam_d = bpy.data.cameras.new('VR_BT5_Cam'); cam_d.clip_start = 0.05; cam_d.clip_end = 1000.0
cam = bpy.data.objects.new('VR_BT5_Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam

def render_view(name, loc, target, lens=35, ortho=None, exposure=-0.35, sun_rot=None, res=(720, 900), clip_start=0.05):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.exposure = exposure
    cam_d.clip_start = clip_start
    sun.rotation_euler = sun_rot if sun_rot else (math.radians(52), 0.0, math.radians(-110))
    if ortho:
        cam_d.type = 'ORTHO'; cam_d.ortho_scale = ortho
    else:
        cam_d.type = 'PERSP'; cam_d.lens = lens
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", name)

sun_ob = (math.radians(52), 0.0, math.radians(-110))
sun_fr = (math.radians(48), 0.0, math.radians(-145))

# Exterior views matching all r03 findings + full coverage
render_view("ext_01_full_oblique", pt(36, 32, 8.0), pt(0, 0, 24.5), lens=38, res=(600, 960), sun_rot=sun_ob)
render_view("ext_02_base_arch_frontal", pt(11.5, 0.0, 1.8), pt(0, 0, 3.2), lens=34, res=(840, 560), sun_rot=sun_fr)
render_view("ext_03_base_upward_vault", pt(5.6, 0.0, 1.3), pt(0, 0, 10.5), lens=22, res=(640, 900), sun_rot=sun_fr)
render_view("ext_04_belfry_clock_oblique", pt(16.5, 15.5, 31.0), pt(0, 0, 39.2), lens=50, res=(600, 960), sun_rot=sun_ob)
render_view("ext_05_clock_closeup", pt(8.5, 2.5, 33.0), pt(2.4, 0.0, 33.4), lens=56, res=(800, 640), sun_rot=sun_ob)
render_view("ext_06_four_bells_close", pt(7.8, 0.4, 37.8), pt(0, 0, 39.0), lens=65, res=(720, 720), sun_rot=sun_ob)
render_view("ext_07_roof_top_ortho", pt(0, 0, 80.0), pt(0, 0, 0.0), ortho=12.0, res=(640, 640), sun_rot=sun_ob)

# Interior views (100% NATIVE LIGHTING!)
render_view("int_01_pavilion_plaque", pt(3.2, -0.4, 1.65), pt(-0.8, 0.3, 1.1), lens=24, exposure=0.4, res=(800, 560), sun_rot=sun_fr)
render_view("int_02_plaque_closeup", pt(0.0, -0.3, 2.2), pt(0.0, 0.0, 0.03), lens=45, exposure=0.5, res=(640, 640), sun_rot=sun_fr)
render_view("int_03_lower_service_deck", pt(1.5, -1.5, 9.1), pt(-1.2, 1.2, 8.6), lens=18, exposure=1.0, res=(800, 560))
render_view("int_04_shaft_stairs", pt(1.6, 1.5, 14.8), pt(-0.8, -0.8, 19.5), lens=18, exposure=1.0, res=(720, 840))
render_view("int_05_clock_chamber", pt(-1.7, -1.6, 33.1), pt(1.2, 1.1, 33.4), lens=18, exposure=0.9, res=(840, 560))
render_view("int_06_clock_chamber_se_bench", pt(-1.4, 1.4, 33.2), pt(1.4, -1.4, 32.3), lens=20, exposure=0.9, res=(800, 560))
render_view("int_07_belfry_interior", pt(1.65, 1.65, 36.8), pt(-0.6, -0.6, 40.8), lens=20, exposure=0.4, res=(720, 840), sun_rot=sun_ob)

# Sections & Plans
render_view("int_08_full_section", pt(35.0, 0.0, 24.4), pt(0.0, 0.0, 24.4), ortho=51.0, exposure=0.6, res=(540, 1080), clip_start=35.0, sun_rot=(math.radians(30), 0.0, math.radians(-110)))
render_view("int_09_upper_section", pt(25.0, 0.0, 38.5), pt(0.0, 0.0, 38.5), ortho=21.5, exposure=0.6, res=(640, 960), clip_start=25.0, sun_rot=(math.radians(30), 0.0, math.radians(-110)))

for pname, cz in [("plan_01_pavilion", 3.2), ("plan_02_service_deck", 10.2), ("plan_03_clock_chamber", 34.8)]:
    hidden = []
    for o in objs:
        if o.type == 'MESH':
            zs = [(o.matrix_world @ Vector(c)).z for c in o.bound_box]
            if min(zs) >= cz - 0.05:
                o.hide_render = True; hidden.append(o)
    render_view(pname, pt(0, 0, 70.0), pt(0, 0, 0.0), ortho=7.5, exposure=0.9, res=(600, 600), clip_start=70.0 - cz, sun_rot=(math.radians(15), 0.0, math.radians(-120)))
    for o in hidden: o.hide_render = False

print("BELL TOWER r05 INDEPENDENT VERIFICATION RENDERS COMPLETE!")
