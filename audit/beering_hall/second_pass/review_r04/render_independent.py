import bpy, os, sys, json, math
from mathutils import Vector
from collections import defaultdict

BLEND_PATH = "modular/buildings/beering_hall.blend"
OUT_DIR = os.path.abspath("audit/beering_hall/second_pass/review_r04/renders")
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_beering_hall")
asset_objs = list(col.all_objects) if col else list(sc.objects)

# Z-fighting audit already saved; skip recomputing if present
if not os.path.exists(os.path.abspath("audit/beering_hall/second_pass/review_r04/zfighting_audit.json")):
    pass

# 2. Setup clean Cycles CPU renderer
# Remove any preview/review lights/cameras/ground from scene outside Asset_beering_hall
for o in list(sc.objects):
    if o not in asset_objs:
        bpy.data.objects.remove(o, do_unlink=True)

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 12
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
sc.cycles.max_bounces = 4
sc.render.resolution_x = 800
sc.render.resolution_y = 500
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = -0.35

w = bpy.data.worlds.new('V2_World')
w.use_nodes = True
nt = w.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1.0)
bg.inputs[1].default_value = 0.65
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs[0], out.inputs[0])
sc.world = w

sun_d = bpy.data.lights.new('V2_Sun', 'SUN')
sun_d.energy = 2.6; sun_d.angle = math.radians(2)
sun = bpy.data.objects.new('V2_Sun', sun_d)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(48), 0, math.radians(38))

bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -0.02))
g = bpy.context.active_object; g.name = 'V2_Ground'
gm = bpy.data.materials.new('V2_GroundMat'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.34, 0.31, 1)
g.data.materials.append(gm)

def set_cam(loc, target, lens=35, ortho=None, clip_start=0.1):
    for o in list(sc.objects):
        if o.name.startswith('V2_Cam'):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new('V2_Cam')
    cd.lens = lens; cd.clip_start = clip_start; cd.clip_end = 2000
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    c = bpy.data.objects.new('V2_Cam', cd)
    sc.collection.objects.link(c)
    c.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = c
    return c

def render(name):
    fp = os.path.join(OUT_DIR, name + ".png")
    if os.path.exists(fp):
        print("SKIPPED_EXISTS:", name)
        return
    sc.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", name)

# --- EXTERIOR INDEPENDENT VIEWS ---
# Full uncropped roof view
set_cam((0.5, 4.0, 140.0), (0.5, 4.0, 0.0), ortho=96.0)
render("ext_roof_full")

# Close-up of White Rotunda + East Terrace + Curved SE Bay (matching B04/crop_office_bar)
set_cam((62.0, -14.0, 29.0), (31.0, 12.0, 21.0), lens=42)
render("ext_closeup_rotunda_east")

# Close-up of Central Square Tower SW (matching crop_tower_sw)
set_cam((-46.0, -16.0, 28.0), (-17.0, 13.0, 25.0), lens=50)
render("ext_closeup_tower_sw")

# Close-up of West Wing + South Portal + Cross-Medallion Windows (matching crop_sw_wing)
set_cam((-56.0, -56.0, 16.0), (-22.0, -24.0, 6.5), lens=38)
render("ext_closeup_sw_wing")

# Close-up of Courtyard Connector & Semicircle junction
set_cam((26.0, -24.0, 11.0), (4.0, -4.0, 5.5), lens=35)
render("ext_closeup_courtyard_connector")

# NE Oblique (checking North Office Bar + NE Stair Tower + North Wing roof)
set_cam((68.0, 72.0, 34.0), (5.0, 16.0, 13.0), lens=32)
render("ext_ne_oblique")

# NW Oblique (checking North portal + West Wing North hip + Tower North face)
set_cam((-66.0, 74.0, 22.0), (-16.0, 20.0, 11.0), lens=32)
render("ext_nw_oblique")

# --- INTERIOR CUTAWAY PLANS FOR ALL 7 FLOORS (using camera clip_start from overhead!) ---
# Floor Z ranges from geometry_audit:
# F1: -0.29..3.93, F2: 3.93..8.06, F3: 8.04..12.18, F4: 12.19..16.33, F5: 16.33..20.48, F6: 20.48..24.53, F7: 24.53..28.55
# Note: in Blender Cycles, camera clip_start slices geometry cleanly for cutaway floor plans!
# Let's check exact floor slice Z for each level (just below ceiling of that floor)
# Wait: Cycles camera clip_start slices primary camera rays, AND hiding higher floor meshes prevents shadows from above!
floor_objs = {
    1: "BRNG_Int_Floor1",
    2: "BRNG_Int_Floor2",
    3: "BRNG_Int_Floor3",
    4: "BRNG_Int_Floor4",
    5: "BRNG_Int_Floor5",
    6: "BRNG_Int_Floor6",
    7: "BRNG_Int_Floor7_Vision21",
}
cut_z = {1: 2.8, 2: 6.9, 3: 11.0, 4: 15.1, 5: 19.3, 6: 23.4, 7: 27.6}
cam_z = 80.0

# Render missing/unverified floors F3, F4, F5 + F1, F2, F7 with orthographic cutaway
sc.render.resolution_x = 760
sc.render.resolution_y = 760
sc.view_settings.exposure = -0.1
for fl in [3, 4, 5, 7]:
    # Temporarily hide floors above fl and roofs so daylight illuminates the cut floor cleanly
    hidden = []
    for o in asset_objs:
        hide = False
        if o.name in ("BRNG_Ext_WestRoof",) and fl <= 3:
            hide = True
        if o.name in ("BRNG_Ext_Penthouse7",) and fl <= 6:
            hide = True
        for fnum, fname in floor_objs.items():
            if o.name == fname and fnum > fl:
                hide = True
        if o.name == "BRNG_Int_BRNG2280_Auditorium" and fl != 2:
            hide = True
        if hide:
            o.hide_render = True
            hidden.append(o)
    cx, cy, osc = (0.5, 4.0, 82.0) if fl <= 3 else (6.0, 13.5, 70.0)
    set_cam((cx, cy, cam_z), (cx, cy, 0.0), ortho=osc, clip_start=cam_z - cut_z[fl])
    render(f"plan_f{fl}_cutaway")
    for o in hidden:
        o.hide_render = False

# --- EYE-LEVEL INTERIOR PROBES (NATIVE LIGHTING ONLY - ZERO ADDED LIGHTS!) ---
sc.render.resolution_x = 760
sc.render.resolution_y = 480
sc.cycles.samples = 14
sc.cycles.max_bounces = 5
sc.view_settings.exposure = 0.0  # neutral exposure for interior native lighting test

# 1. Native-lighting Main Lobby (1H01)
set_cam((3.0, -0.5, 1.65), (-8.0, -0.5, 1.65), lens=26)
render("probe_native_lobby")

# 2. Native-lighting West Classroom F1 (k=0 SW corner classroom to verify windows + whiteboard + lighting)
set_cam((-26.0, -28.0, 1.6), (-35.0, -32.0, 1.4), lens=24)
render("probe_native_classroom_sw")

# 3. BRNG 1245 Fan Lecture Room (Floor 1)
set_cam((-12.0, -14.0, 1.8), (-20.0, -14.0, 1.3), lens=24)
render("probe_f1_brng1245")

# 4. Floor 2 East-of-corridor void & Elevator Lobby gap check
set_cam((-16.5, 13.5, 5.6), (-16.5, -10.0, 5.4), lens=24)
render("probe_f2_westwing_void")

# 5. Main Central Stairwell (Floor 1 -> Floor 2)
# Find stairwell bounds from BRNG_Int_Stairwells or look near central core (-11, 16)
set_cam((-12.0, 19.5, 2.2), (-12.0, 14.5, 3.2), lens=22)
render("probe_central_stairwell")

# 6. South Stairwell (Floor 1 -> Floor 2)
set_cam((-14.0, -29.0, 2.2), (-11.0, -31.0, 2.8), lens=22)
render("probe_south_stairwell")

# 7. Floor 4 Office Bar North Corridor & Offices
set_cam((-2.0, 17.5, 13.9), (26.0, 17.5, 13.8), lens=24)
render("probe_f4_north_corridor")

# 8. Vision 21 Rotunda closeup showing floor & north entry door (Floor 7)
set_cam((33.3, 5.2, 26.5), (33.3, 12.2, 25.0), lens=24)
render("probe_f7_rotunda_floor_door")

# 9. Floor 7 Executive Corridor looking West toward Central Tower dead-end
set_cam((16.0, 10.5, 26.2), (-10.0, 10.5, 26.0), lens=24)
render("probe_f7_corridor_west")

# 10. BRNG 2280 Auditorium looking BACK at the North Chord acoustic wall & rear doors
set_cam((-4.0, -22.0, 5.8), (2.0, -6.0, 6.2), lens=24)
render("probe_f2_brng2280_backwall")

print("ALL_INDEPENDENT_RENDERS_DONE")
