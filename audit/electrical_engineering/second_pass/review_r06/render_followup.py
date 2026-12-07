import bpy, bmesh, os, json, math
from mathutils import Vector

ASSET = "modular/buildings/electrical_engineering.blend"
OUT_DIR = os.path.abspath("audit/electrical_engineering/second_pass/review_r06/renders")
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_electrical_engineering")
objs = list(col.all_objects)

# Exact same GIS-derived building frame as render_verify.py
fp = json.load(open("research/second_pass/buildings/electrical_engineering/sources/purdue_footprint.json"))
manifest = json.load(open("modular/manifest.json"))
ox, oy = [x for x in manifest["assets"] if x["id"] == "electrical_engineering"][0]["placement_origin_xy_m"]

pts = []
for feat in fp["features"]:
    pid = feat.get("properties", feat.get("attributes", {})).get("FID", feat.get("properties", feat.get("attributes", {})).get("OBJECTID"))
    if pid == 292:
        r = feat["geometry"].get("rings", feat["geometry"].get("coordinates"))[0]
        for lon, lat in r:
            x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)) - ox
            y = (lat - 40.4274) * 111040.0 - oy
            pts.append(Vector((x, y, 0.0)))

best_edge = None; best_score = -1e9
for i in range(len(pts) - 1):
    a, b = pts[i], pts[i + 1]
    if 65.0 < (b - a).length < 72.0:
        mid = (a + b) * 0.5
        if mid.x + mid.y > best_score:
            best_score = mid.x + mid.y; best_edge = (a, b)
pA, pB = best_edge
if (pB - pA).x < 0: pA, pB = pB, pA
u_dir = (pB - pA).normalized()
v_dir = Vector((-u_dir.y, u_dir.x, 0.0)).normalized()
if v_dir.x + v_dir.y < 0: v_dir = -v_dir
ne_mid = (pA + pB) * 0.5

def to_world(u, v, z):
    # u, v relative to NE center (builder's uvz has ne_mid at (-9.8, 34.9))
    return ne_mid + u_dir * u + v_dir * v + Vector((0.0, 0.0, z))

def b_uvz(bu, bv, bz):
    return to_world(bu + 9.8, bv - 34.9, bz)

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 12
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 4
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'

w = bpy.data.worlds.new('VR_EE6F_World')
w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.64, 0.74, 0.88, 1.0)
bg.inputs[1].default_value = 0.65
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs[0], out.inputs[0])
sc.world = w

sun_d = bpy.data.lights.new('VR_EE6F_Sun', 'SUN')
sun_d.energy = 2.6; sun_d.angle = math.radians(2.0)
sun = bpy.data.objects.new('VR_EE6F_Sun', sun_d)
sc.collection.objects.link(sun)

bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.15))
gnd = bpy.context.active_object; gnd.name = 'VR_EE6F_Ground'
gm = bpy.data.materials.new('VR_EE6F_GroundMat'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.30, 0.31, 0.28, 1.0)
gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
gnd.data.materials.append(gm)

cam_d = bpy.data.cameras.new('VR_EE6F_Cam')
cam_d.clip_start = 0.08; cam_d.clip_end = 5000.0
cam = bpy.data.objects.new('VR_EE6F_Cam', cam_d)
sc.collection.objects.link(cam)
sc.camera = cam

def render_view(name, loc, target, lens=24, ortho=None, exposure=1.2, sun_rot=None, res=(800, 500)):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.exposure = exposure
    sun.rotation_euler = sun_rot if sun_rot else (math.radians(48), 0.0, math.radians(-145))
    if ortho:
        cam_d.type = 'ORTHO'; cam_d.ortho_scale = ortho
    else:
        cam_d.type = 'PERSP'; cam_d.lens = lens
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", name)

sun_ne = (math.radians(48), 0.0, math.radians(-145))

# 1. Centered full Duncan SE facade (8 coupled pilasters, broken pediment, lattice transom)
render_view("ext_12_duncan_se_full", b_uvz(82.0, 4.0, 3.5), b_uvz(54.1, 4.0, 6.8), lens=26, exposure=-0.35, sun_rot=sun_ne)

# 2. Unobstructed 100% NATIVE interior views!
render_view("int_12_1f_gold_lounge_clean", b_uvz(-3.5, 28.8, 5.15), b_uvz(12.5, 31.8, 5.55), lens=20, exposure=1.3, sun_rot=sun_ne)
render_view("int_13_ee129_inside", b_uvz(-18.5, 15.5, 5.1), b_uvz(-9.8, -4.5, 2.2), lens=22, exposure=1.3, sun_rot=sun_ne)
render_view("int_14_connector_inside", b_uvz(25.2, -9.5, 1.65), b_uvz(30.5, -1.0, 1.75), lens=22, exposure=1.2, sun_rot=sun_ne)
render_view("int_15_duncan_atrium_clean", b_uvz(37.2, -2.5, 9.9), b_uvz(44.5, 10.0, 8.6), lens=22, exposure=1.2, sun_rot=sun_ne)
render_view("int_16_duncan_1f_stair_up", b_uvz(37.5, -2.5, 5.4), b_uvz(44.5, 8.0, 8.0), lens=20, exposure=1.2, sun_rot=sun_ne)
render_view("int_17_g_brick_corr_clean", b_uvz(11.2, -3.5, 1.65), b_uvz(8.6, 11.5, 1.65), lens=24, exposure=1.3, sun_rot=sun_ne)
render_view("int_18_2f_nw_suite_clean", b_uvz(-37.8, 0.2, 9.35), b_uvz(-39.2, 8.2, 9.25), lens=24, exposure=1.3, sun_rot=sun_ne)

# 3. Clean bisected orthographic cutaway floor plans (Ground, 1F, 2F) — reload blend per level so bisect is exact!
for pname, z_cut in [("plan_01_ground_clean", 2.95), ("plan_02_first_clean", 6.85), ("plan_03_second_clean", 10.75)]:
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = -0.1
    w2 = bpy.data.worlds.new('W_CUT'); w2.use_nodes = True
    nt2 = w2.node_tree; nt2.nodes.clear()
    bg2 = nt2.nodes.new('ShaderNodeBackground'); bg2.inputs[0].default_value = (0.78, 0.82, 0.88, 1.0); bg2.inputs[1].default_value = 0.85
    out2 = nt2.nodes.new('ShaderNodeOutputWorld'); nt2.links.new(bg2.outputs[0], out2.inputs[0]); sc.world = w2
    sd2 = bpy.data.lights.new('S_CUT', 'SUN'); sd2.energy = 2.0
    s2 = bpy.data.objects.new('S_CUT', sd2); sc.collection.objects.link(s2); s2.rotation_euler = (math.radians(15), 0.0, math.radians(-135))
    cd2 = bpy.data.cameras.new('C_CUT'); cd2.type = 'ORTHO'; cd2.ortho_scale = 112.0
    c2 = bpy.data.objects.new('C_CUT', cd2); sc.collection.objects.link(c2); sc.camera = c2
    col2 = bpy.data.collections["Asset_electrical_engineering"]
    plane_co = Vector((0, 0, z_cut)); plane_no = Vector((0, 0, 1))
    for ob in list(col2.all_objects):
        if ob.type != 'MESH': continue
        bm = bmesh.new(); bm.from_mesh(ob.data)
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=plane_co, plane_no=plane_no, clear_outer=True, clear_inner=False)
        bm.to_mesh(ob.data); bm.free(); ob.data.update()
    c2.location = to_world(12, -30, 120.0)
    c2.rotation_euler = (to_world(12, -30, 0.0) - c2.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = (720, 720)
    sc.render.filepath = os.path.join(OUT_DIR, pname + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", pname)

print("ELECTRICAL ENGINEERING r06 FOLLOWUP COMPLETE!")
