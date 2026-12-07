import bpy, os, sys, json, math
from mathutils import Vector

BLEND_PATH = "modular/buildings/purdue_memorial_union.blend"
OUT_DIR = os.path.abspath("audit/purdue_memorial_union/second_pass/review_r02/renders")
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_purdue_memorial_union")
asset_objs = list(col.all_objects) if col else list(sc.objects)

for o in list(sc.objects):
    if o not in asset_objs:
        bpy.data.objects.remove(o, do_unlink=True)

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 14
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
sc.cycles.max_bounces = 5
sc.render.resolution_x = 800
sc.render.resolution_y = 500
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = -0.35

w = bpy.data.worlds.new('PMU_V2_World')
w.use_nodes = True
nt = w.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1.0)
bg.inputs[1].default_value = 0.65
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs[0], out.inputs[0])
sc.world = w

sun_d = bpy.data.lights.new('PMU_V2_Sun', 'SUN')
sun_d.energy = 2.6; sun_d.angle = math.radians(2)
sun = bpy.data.objects.new('PMU_V2_Sun', sun_d)
sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(48), 0, math.radians(38))

bpy.ops.mesh.primitive_plane_add(size=500, location=(10, 8, -0.02))
g = bpy.context.active_object; g.name = 'PMU_V2_Ground'
gm = bpy.data.materials.new('PMU_V2_GroundMat'); gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.32, 0.34, 0.31, 1)
g.data.materials.append(gm)

def set_cam(loc, target, lens=35, ortho=None, clip_start=0.1):
    for o in list(sc.objects):
        if o.name.startswith('PMU_V2_Cam'):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new('PMU_V2_Cam')
    cd.lens = lens; cd.clip_start = clip_start; cd.clip_end = 2000
    if ortho:
        cd.type = 'ORTHO'; cd.ortho_scale = ortho
    c = bpy.data.objects.new('PMU_V2_Cam', cd)
    sc.collection.objects.link(c)
    c.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = c
    return c

def render(name):
    fp = os.path.join(OUT_DIR, name + ".png")
    sc.render.filepath = fp
    bpy.ops.render.render(write_still=True)
    print("PMU_RENDERED:", name)

# --- EXTERIOR INDEPENDENT VERIFICATION VIEWS ---
# Full uncropped roof plan
set_cam((10.0, 8.0, 160.0), (10.0, 8.0, 0.0), ortho=132.0)
render("ext_roof_full")

# South Tower frontal closeup (comparing to purdue_2025_RJR6756-1 & dd_02)
set_cam((14.15, -72.0, 8.5), (14.15, -42.0, 10.5), lens=38)
render("ext_south_tower_closeup")

# East Terrace 5-bay wing + SE Gable (comparing to rea_main)
set_cam((34.0, -68.0, 6.0), (34.0, -34.0, 6.5), lens=34)
render("ext_east_terrace_closeup")

# SW Oblique (comparing to rea_gallery2 & purdue_32)
set_cam((-54.0, -76.0, 9.0), (-12.0, -38.0, 7.5), lens=32)
render("ext_sw_oblique_closeup")

# East Courtyard & Hotel-separation side (NE oblique into courtyard!)
set_cam((68.0, 26.0, 26.0), (18.0, 2.0, 6.0), lens=32)
render("ext_east_courtyard_oblique")

# NW Oblique (checking West Tower, Oriel, North Ballroom, North Vestibule)
set_cam((-78.0, 78.0, 24.0), (-14.0, 24.0, 7.5), lens=32)
render("ext_nw_oblique")

# --- INTERIOR INDEPENDENT PROBE VIEWS (using ONLY asset's native lights & daylight!) ---
sc.view_settings.exposure = 0.0
sc.cycles.samples = 16

# 1. Great Hall looking NE toward the right arch / mezzanine gap we spotted!
set_cam((12.0, -39.0, 5.8), (18.5, -24.0, 7.2), lens=26)
render("probe_great_hall_ne_gap")

# 2. Grand Double Staircase & Mezzanine Overlook (comparing to dd_05)
set_cam((14.15, -18.5, 9.5), (14.15, -34.0, 7.5), lens=24)
render("probe_grand_stair_mezzanine")

# 3. East Main Lounge (#10) looking West/South
set_cam((4.0, -34.0, 5.4), (-10.0, -39.0, 5.5), lens=24)
render("probe_east_main_lounge")

# 4. Ground Floor Fireside Lounge & Marketplace (comparing to workshop_09 & workshop_14)
set_cam((6.0, -14.0, 1.65), (18.0, -8.0, 1.6), lens=24)
render("probe_ground_fireside_market")

# 5. Ground Floor Hail Purdue Stage & West Wing
set_cam((-20.0, -24.0, 1.65), (-35.0, -24.0, 1.6), lens=24)
render("probe_ground_hail_purdue")

# 6. First Floor North Ballroom (#1)
set_cam((-16.0, 51.0, 5.6), (16.0, 51.0, 6.2), lens=24)
render("probe_north_ballroom")

# 7. First Floor 8Eleven Bistro & Boiler Up Bar (East Wing)
set_cam((44.0, -36.0, 5.4), (56.0, -24.0, 5.5), lens=24)
render("probe_8eleven_boiler_bar")

# 8. Second Floor Degas Art Gallery & Corridor
set_cam((-8.0, -20.0, 9.7), (8.0, -12.0, 9.7), lens=24)
render("probe_f2_degas_corridor")

# 9. Third Floor South Tower Room 320
set_cam((14.15, -29.5, 14.5), (14.15, -41.5, 15.0), lens=24)
render("probe_f3_tower_room320")

# 10. Ground Floor Northwest empty / meeting rooms check
set_cam((-32.0, 38.0, 1.65), (-32.0, 15.0, 1.6), lens=24)
render("probe_ground_nw_rooms")

print("PMU_ALL_INDEPENDENT_RENDERS_DONE")
