import bpy
import os, sys, json, math
from mathutils import Vector

ASSET = "modular/buildings/electrical_engineering.blend"
OUT_DIR = os.path.abspath("audit/electrical_engineering/second_pass/review_r03/renders")
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_electrical_engineering")
objs = list(col.all_objects)

# Building-aligned axes: let's compute directly from NE wall vertices
# Wait: from BHEE_Ext_NE_brick min=[-0.867, 3.2], max=[42.238, 55.911]
# Wait: NE corner is around (-0.5, 55.9) to (42.2, 3.5) -> angle along NE wall:
# Actually let's compute exact local frame from GIS FID 292 edge 3 (NE facade)
fp = json.load(open("research/second_pass/buildings/electrical_engineering/sources/purdue_footprint.json"))
manifest = json.load(open("modular/manifest.json"))
ox, oy = [x for x in manifest["assets"] if x["id"] == "electrical_engineering"][0]["placement_origin_xy_m"]

ring = fp["features"][1]["geometry"]["rings"][0] if "rings" in fp["features"][1]["geometry"] else fp["features"][1]["geometry"]["coordinates"][0]
pts = []
for feat in fp["features"]:
    pid = feat.get("properties", feat.get("attributes", {})).get("FID", feat.get("properties", feat.get("attributes", {})).get("OBJECTID"))
    if pid == 292:
        r = feat["geometry"].get("rings", feat["geometry"].get("coordinates"))[0]
        for lon, lat in r:
            x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)) - ox
            y = (lat - 40.4274) * 111040.0 - oy
            pts.append(Vector((x, y, 0.0)))

# Find NE facade edge (the ~67.9m edge with highest x+y)
best_edge = None
best_score = -1e9
for i in range(len(pts) - 1):
    a, b = pts[i], pts[i + 1]
    L = (b - a).length
    if 65.0 < L < 72.0:
        mid = (a + b) * 0.5
        if mid.x + mid.y > best_score:
            best_score = mid.x + mid.y
            best_edge = (a, b)

pA, pB = best_edge
# Ensure u points from NW to SE (increasing x, decreasing y)
if (pB - pA).x < 0:
    pA, pB = pB, pA
u_dir = (pB - pA).normalized()
# v_dir points NE (outward from building front): perpendicular to u_dir with positive x+y
v_dir = Vector((-u_dir.y, u_dir.x, 0.0)).normalized()
if v_dir.x + v_dir.y < 0:
    v_dir = -v_dir
# Origin for (u,v): center of NE facade at v_ne
ne_mid = (pA + pB) * 0.5
# Actually let's project all vertices of BHEE_Ext_NE_brick onto u_dir, v_dir to know exact local coordinates!
print(f"u_dir={u_dir[:2]} v_dir={v_dir[:2]} ne_mid={ne_mid[:2]}")

def to_world(u, v, z):
    # u along SE from ne_mid, v along NE from ne_mid (so v=0 is NE facade, v<0 is into building toward SW!)
    return ne_mid + u_dir * u + v_dir * v + Vector((0.0, 0.0, z))

# Setup Cycles CPU neutral daylight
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
sc.render.resolution_x = 800
sc.render.resolution_y = 500
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = -0.35

w = bpy.data.worlds.new('VR_World')
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.64, 0.74, 0.88, 1.0)
bg.inputs[1].default_value = 0.65
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs[0], out.inputs[0])
sc.world = w

sun_d = bpy.data.lights.new('VR_Sun', 'SUN')
sun_d.energy = 2.6
sun_d.angle = math.radians(2.0)
sun = bpy.data.objects.new('VR_Sun', sun_d)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(48), 0.0, math.radians(35))

# Ground plane
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.15))
gnd = bpy.context.active_object
gnd.name = 'VR_Ground'
gm = bpy.data.materials.new('VR_GroundMat')
gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.30, 0.31, 0.28, 1.0)
gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
gnd.data.materials.append(gm)

cam_d = bpy.data.cameras.new('VR_Cam')
cam_d.clip_start = 0.1
cam_d.clip_end = 5000.0
cam = bpy.data.objects.new('VR_Cam', cam_d)
sc.collection.objects.link(cam)
sc.camera = cam

def render_view(name, loc, target, lens=32, ortho=None, exposure=-0.35, sun_rot=None, res=(800, 500)):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.exposure = exposure
    if sun_rot:
        sun.rotation_euler = sun_rot
    else:
        sun.rotation_euler = (math.radians(48), 0.0, math.radians(35))
    if ortho:
        cam_d.type = 'ORTHO'
        cam_d.ortho_scale = ortho
    else:
        cam_d.type = 'PERSP'
        cam_d.lens = lens
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT_DIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", name)

# Compute bounding box of key interior & exterior groups in (u, v, z) space for exact camera placement
def uvz_bounds(name_substr):
    mn_u = mn_v = mn_z = 1e9
    mx_u = mx_v = mx_z = -1e9
    found = 0
    for o in objs:
        if o.type == 'MESH' and name_substr in o.name:
            found += 1
            for c in o.bound_box:
                p = o.matrix_world @ Vector(c)
                dp = p - ne_mid
                u = dp.dot(u_dir)
                v = dp.dot(v_dir)
                mn_u, mx_u = min(mn_u, u), max(mx_u, u)
                mn_v, mx_v = min(mn_v, v), max(mx_v, v)
                mn_z, mx_z = min(mn_z, p.z), max(mx_z, p.z)
    if not found:
        return None
    return (mn_u, mx_u, mn_v, mx_v, mn_z, mx_z)

for k in ['Ext_NE_brick', 'Ext_SE_brick', 'Ext_NW_brick', 'Ext_Conn_NE_brick', 'Ext_Dunc_SE_brick',
          'Ext_FID109_Canopy', 'Int_GrandStair', 'Int_1F_GoldLounge_int_teal', 'Int_G_Lounge_int_green',
          'Int_1F_SWLabs_int_white', 'Int_EE129_int_carpet', 'Int_1F_Display_int_glass',
          'Int_1F_Booths', 'Int_Conn_G_int_oak', 'Int_Dunc_2F_int_teal', 'Int_2F_NW_int_white',
          'Int_3F_NE_int_white', 'Int_G_BrickCorr_int_glassblock']:
    b = uvz_bounds(k)
    if b:
        print(f"UVZ {k:30s}: u=[{b[0]:6.2f},{b[1]:6.2f}] v=[{b[2]:6.2f},{b[3]:6.2f}] z=[{b[4]:5.2f},{b[5]:5.2f}]")

# === 1. EXTERIOR INDEPENDENT VERIFICATION RENDERS ===
# Note: u in [-34, +34] along main NE bar; SE wing around u=+34, Connector u in [34, 46], Duncan u in [46, 64.5]
# v = 0 is NE frontage, v = -55.3 is SW back of main block
sun_ne = (math.radians(48), 0.0, math.radians(-145))  # sun shining on NE & SE faces!
sun_sw = (math.radians(48), 0.0, math.radians(35))    # sun shining on SW & NW faces!

# 1. NE Front Full
render_view("ext_01_ne_front_full", to_world(0, 58, 7.0), to_world(0, 0, 7.5), lens=32, sun_rot=sun_ne)
# 2. NE Portal & Lettering Close-up (matched to purdue_front_2025.jpg)
render_view("ext_02_ne_portal_closeup", to_world(0, 26, 5.5), to_world(0, 0, 7.8), lens=42, sun_rot=sun_ne)
# 3. SE Flank + 3-Arch Connector (matched to msktd_2019_hero.jpg)
render_view("ext_03_se_flank_connector", to_world(45, 2, 2.2), to_world(34, -28, 7.5), lens=28, sun_rot=sun_ne)
# 4. 3-Arch Connector + Duncan NW/NE (matched to msktd_2019_09.jpg)
render_view("ext_04_conn_duncan_nw", to_world(36, -10, 2.0), to_world(47, -38, 6.0), lens=26, sun_rot=sun_ne)
# 5. Duncan SE Facade (matched to msktd_2019_10.jpg)
render_view("ext_05_duncan_se", to_world(85, -45, 3.0), to_world(64, -46, 6.5), lens=30, sun_rot=sun_ne)
# 6. SW Service Side + FID 109 Canopy + Duncan SW (matched to streetview_south_service_2017.png)
render_view("ext_06_sw_service", to_world(38, -88, 2.8), to_world(41, -55, 6.5), lens=28, sun_rot=sun_sw)
# 7. NW Corner + Skybridge Stub (matched to streetview_northwest_corner_2025.png)
render_view("ext_07_nw_corner", to_world(-52, 28, 2.8), to_world(-28, -14, 7.5), lens=28, sun_rot=sun_sw)
# 8. SW Campus Lab Bar + Alcoves + NW Wing End
render_view("ext_08_sw_campus_bar", to_world(-25, -88, 5.0), to_world(-5, -45, 5.5), lens=28, sun_rot=sun_sw)
# 9. Hero High Oblique (E/NE)
render_view("ext_09_hero_oblique_ne", to_world(55, 65, 42), to_world(10, -28, 7.5), lens=32, sun_rot=sun_ne)
# 10. Hero High Oblique (W/SW)
render_view("ext_10_hero_oblique_sw", to_world(-65, -95, 45), to_world(10, -28, 7.5), lens=32, sun_rot=sun_sw)
# 11. Top-down Orthographic Roof Plan (matched to aerial_world_imagery.png)
render_view("ext_11_roof_ortho", to_world(12, -30, 120), to_world(12, -30, 0), ortho=115, sun_rot=sun_ne, res=(720, 720))

# === 2. INTERIOR INDEPENDENT EYE-LEVEL RENDERS ===
# Add subtle warm bounce lighting only if needed? NO! First test the asset's OWN lighting (emissive LEDs + daylight through windows) with neutral exposure!
# Let's boost exposure slightly for indoor shots (+1.2) just like a real camera metering indoors, WITHOUT adding fake lights that hide dark/unlit interiors!

# 12. Grand Stairwell & NE Lobby
render_view("int_01_grand_lobby", to_world(5.5, -10.5, 1.75), to_world(-2.5, -3.5, 3.2), lens=22, exposure=1.2, sun_rot=sun_ne)
# 13. 1F Gold-Origami & Teal Teaming Lounge
b_gold = uvz_bounds('Int_1F_GoldLounge_int_teal')
if b_gold:
    gu, gv = (b_gold[0] + b_gold[1]) * 0.5, (b_gold[2] + b_gold[3]) * 0.5
    render_view("int_02_1f_gold_lounge", to_world(b_gold[0] + 1.5, b_gold[2] + 1.5, 5.15), to_world(b_gold[1] - 1.5, b_gold[3] - 1.5, 5.35), lens=20, exposure=1.3, sun_rot=sun_ne)
# 14. Ground Green-Wall Collaboration Lounge
b_grn = uvz_bounds('Int_G_Lounge_int_green')
if b_grn:
    render_view("int_03_g_green_lounge", to_world(b_grn[0] - 5.0, b_grn[2] - 2.0, 1.65), to_world((b_grn[0]+b_grn[1])*0.5, (b_grn[2]+b_grn[3])*0.5, 1.5), lens=22, exposure=1.3, sun_rot=sun_ne)
# 15. 1F SW ECE Instructional Lab (verify column alignment & punched windows!)
b_lab = uvz_bounds('Int_1F_SWLabs_int_white')
if b_lab:
    render_view("int_04_1f_ece_lab", to_world(b_lab[0] + 2.0, (b_lab[2]+b_lab[3])*0.5, 5.15), to_world(b_lab[1] - 2.0, b_lab[2] + 3.0, 5.0), lens=22, exposure=1.2, sun_rot=sun_sw)
# 16. EE 129 Curved Tiered Lecture Hall
b_aud = uvz_bounds('Int_EE129_int_carpet')
if b_aud:
    render_view("int_05_ee129_auditorium", to_world(b_aud[1] - 2.5, b_aud[2] + 2.5, 4.2), to_world(b_aud[0] + 3.5, b_aud[3] - 3.5, 1.8), lens=22, exposure=1.3, sun_rot=sun_ne)
# 17. 1F Main Corridor + Display Case + Study Booths
b_disp = uvz_bounds('Int_1F_Display_int_glass')
if b_disp:
    render_view("int_06_1f_corridor_display", to_world(b_disp[0] - 8.5, b_disp[2] - 1.2, 5.15), to_world(b_disp[1] + 5.0, b_disp[3] + 0.3, 5.15), lens=24, exposure=1.3, sun_rot=sun_ne)
# 18. 3-Arch Connector Lobby looking toward glass vestibule & arches
b_conn = uvz_bounds('Int_Conn_G_int_oak')
if b_conn:
    render_view("int_07_connector_lobby", to_world(b_conn[0] - 3.0, b_conn[2] - 4.5, 1.65), to_world(b_conn[1] + 1.5, b_conn[3] + 4.5, 1.75), lens=22, exposure=1.2, sun_rot=sun_ne)
# 19. Duncan 2F Overlook Atrium
b_dunc = uvz_bounds('Int_Dunc_2F_int_teal')
if b_dunc:
    render_view("int_08_duncan_atrium", to_world(b_dunc[0] + 2.0, b_dunc[2] + 2.5, 9.85), to_world(b_dunc[1] - 2.0, b_dunc[3] - 2.5, 8.8), lens=22, exposure=1.2, sun_rot=sun_ne)
# 20. Ground Glass-Block & Brick Courtyard Corridor (spot-check!)
b_gb = uvz_bounds('Int_G_BrickCorr_int_glassblock')
if b_gb:
    render_view("int_09_g_brick_corridor", to_world(b_gb[0] - 1.5, b_gb[2] - 4.0, 1.65), to_world(b_gb[1] + 1.0, b_gb[3] + 4.0, 1.65), lens=24, exposure=1.3, sun_rot=sun_ne)
# 21. 2F NW Corridor/Office Suite (non-hero spot-check!)
b_2nw = uvz_bounds('Int_2F_NW_int_white')
if b_2nw:
    render_view("int_10_2f_nw_suite", to_world((b_2nw[0]+b_2nw[1])*0.5, b_2nw[2] + 3.0, 9.35), to_world((b_2nw[0]+b_2nw[1])*0.5, b_2nw[3] - 3.0, 9.25), lens=24, exposure=1.3, sun_rot=sun_sw)

# === 3. CUTAWAY FLOOR PLANS (4 LEVELS) ===
# Use a live Z-clipping boolean/shader or hide upper floor objects? Even better: hide roofs & upper floors cleanly by object z_min > cut_z!
# Wait: multi-story exterior walls span z=0..15.35, so to slice cleanly at cut_z without modifying saved file, we apply a temporary Bisect/Boolean box or camera clip_start!
# Camera clip_start for ortho top-down camera is SO CLEAN AND FAST!
# At z_cam = 120.0, setting clip_start = 120.0 - cut_z slices EVERY mesh cleanly at exact Z = cut_z with ZERO geometry edits!
cam_d.type = 'ORTHO'
cam_d.ortho_scale = 112.0
# Add soft overhead fill light for cutaway readability so ceilings don't cast pitch-black shadows
fill_d = bpy.data.lights.new('VR_CutFill', 'SUN')
fill_d.energy = 2.0
fill = bpy.data.objects.new('VR_CutFill', fill_d)
sc.collection.objects.link(fill)
fill.rotation_euler = (math.radians(10), 0.0, 0.0)

for lvl_name, cut_z in [("plan_01_ground", 2.8), ("plan_02_first", 6.8), ("plan_03_second", 10.8), ("plan_04_third", 14.5)]:
    # Also hide ceiling/roof objects whose min_z >= cut_z - 0.1 so they don't block sunlight from above!
    hidden = []
    for o in objs:
        if o.type == 'MESH':
            zs = [(o.matrix_world @ Vector(c)).z for c in o.bound_box]
            if min(zs) >= cut_z - 0.15 or 'Roof' in o.name or 'Ceil' in o.name:
                if 'Roof' in o.name or min(zs) >= cut_z - 0.15 or ('Ceil' in o.name and max(zs) >= cut_z - 0.3):
                    o.hide_render = True
                    hidden.append(o)
    cam_d.clip_start = 120.0 - cut_z
    render_view(lvl_name, to_world(12, -30, 120.0), to_world(12, -30, 0.0), ortho=112.0, exposure=0.2, sun_rot=(math.radians(20), 0.0, math.radians(-135)), res=(720, 720))
    for o in hidden:
        o.hide_render = False

print("ALL INDEPENDENT VERIFICATION RENDERS COMPLETE!")
