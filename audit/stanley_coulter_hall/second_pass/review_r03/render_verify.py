import bpy
import os, sys, json, math
from mathutils import Vector

ASSET = "modular/buildings/stanley_coulter_hall.blend"
OUT_DIR = os.path.abspath("audit/stanley_coulter_hall/second_pass/review_r03/renders")
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_stanley_coulter_hall")
objs = list(col.all_objects)

# Building rotation +0.890453 deg CCW, center near (0.05, 2.2)
ang = math.radians(0.8904531075037848)
ux = Vector((math.cos(ang), math.sin(ang), 0.0))    # East
uy = Vector((-math.sin(ang), math.cos(ang), 0.0))   # North

def pt(x, y, z):
    return ux * x + uy * y + Vector((0.0, 0.0, z))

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
sc.view_settings.exposure = -0.35

w = bpy.data.worlds.new('VR_SC_World')
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.62, 0.74, 0.90, 1.0)
bg.inputs[1].default_value = 0.65
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs[0], out.inputs[0])
sc.world = w

sun_d = bpy.data.lights.new('VR_SC_Sun', 'SUN')
sun_d.energy = 2.7
sun_d.angle = math.radians(1.8)
sun = bpy.data.objects.new('VR_SC_Sun', sun_d)
sc.collection.objects.link(sun)

bpy.ops.mesh.primitive_plane_add(size=350, location=(0, 0, -0.20))
gnd = bpy.context.active_object
gnd.name = 'VR_SC_Ground'
gm = bpy.data.materials.new('VR_SC_GroundMat')
gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.30, 0.32, 0.28, 1.0)
gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
gnd.data.materials.append(gm)

cam_d = bpy.data.cameras.new('VR_SC_Cam')
cam_d.clip_start = 0.05
cam_d.clip_end = 1000.0
cam = bpy.data.objects.new('VR_SC_Cam', cam_d)
sc.collection.objects.link(cam)
sc.camera = cam

def render_view(name, loc, target, lens=32, ortho=None, exposure=-0.35, sun_rot=None, res=(800, 500), clip_start=0.05):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.exposure = exposure
    cam_d.clip_start = clip_start
    if sun_rot:
        sun.rotation_euler = sun_rot
    else:
        sun.rotation_euler = (math.radians(48), 0.0, math.radians(-35))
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

sun_s = (math.radians(46), 0.0, math.radians(-35))   # lights South & East
sun_n = (math.radians(46), 0.0, math.radians(145))   # lights North & West

# === EXTERIOR INDEPENDENT VIEWS ===
render_view("ext_01_south_frontal", pt(0, -82, 4.5), pt(0, -18, 6.8), lens=34, sun_rot=sun_s)
render_view("ext_02_south_portico_closeup", pt(5.5, -39.5, 2.2), pt(0.2, -21.5, 4.8), lens=30, sun_rot=sun_s)
render_view("ext_03_ne_corner", pt(46, 46, 3.2), pt(18, 22, 5.5), lens=28, sun_rot=sun_n)
render_view("ext_04_north_middle_service", pt(-14, 54, 2.6), pt(-8, 28, 4.8), lens=26, sun_rot=sun_n)
render_view("ext_05_east_full", pt(82, 2, 5.0), pt(22, 2, 6.5), lens=34, sun_rot=sun_s)
render_view("ext_06_west_full", pt(-82, 2, 5.0), pt(-22, 2, 6.5), lens=34, sun_rot=sun_n)
render_view("ext_07_se_hero_oblique", pt(62, -62, 28.0), pt(0, 2, 6.5), lens=32, sun_rot=sun_s)
render_view("ext_08_nw_hero_oblique", pt(-62, 66, 28.0), pt(0, 2, 6.5), lens=32, sun_rot=sun_n)
render_view("ext_09_courtyard_oblique", pt(26, 24, 26.0), pt(-2, 4, 4.0), lens=28, sun_rot=sun_s)
render_view("ext_10_roof_ortho", pt(0, 2, 100.0), pt(0, 2, 0.0), ortho=68.0, sun_rot=sun_s, res=(720, 720))

# === INTERIOR INDEPENDENT VIEWS (NATIVE ASSET LIGHTING ONLY!) ===
# Floor datums: Basement G: 0.00-2.38, F1: 2.55-6.18, F2: 6.36-10.12
# 1. South Entry Lobby 1H02 (looking from lobby toward South portico & steps)
render_view("int_01_lobby_1h02", pt(0.3, -12.0, 4.2), pt(0.3, -21.5, 3.6), lens=22, exposure=0.4, sun_rot=sun_s)
# 2. 2F Sunlit South Gallery 2H01 behind monumental 3-light windows
render_view("int_02_south_gallery_2h01", pt(-13.0, -19.5, 8.0), pt(11.0, -19.5, 7.9), lens=22, exposure=0.4, sun_rot=sun_s)
# 3. 2F SC 239 Tiered Lecture & Film Screening Auditorium (east-center south block)
render_view("int_03_lecture_sc239", pt(11.5, -15.0, 8.8), pt(3.0, -4.5, 7.4), lens=20, exposure=0.5, sun_rot=sun_s)
# 4. 2F SC 231 60-Station Computer Lab (west-center south block)
render_view("int_04_lab_sc231", pt(-11.5, -14.8, 8.0), pt(-3.5, -5.0, 7.5), lens=20, exposure=0.5, sun_rot=sun_s)
# 5. 1F SC 136 English Dept Lounge (east of 1H02 lobby)
render_view("int_05_sc136_lounge", pt(4.2, -14.5, 4.15), pt(9.2, -20.0, 3.8), lens=22, exposure=0.5, sun_rot=sun_s)
# 6. Basement Circular Rotunda beneath open courtyard skylight
render_view("int_06_basement_rotunda", pt(-5.5, 2.0, 1.55), pt(1.5, 8.0, 1.8), lens=20, exposure=0.5, sun_rot=sun_s)
# 7. Independent Spot-Check: 1F North Wing Computer Lab 179 (x~12.5, y~18.7)
render_view("int_07_north_lab_179", pt(6.5, 16.0, 4.2), pt(15.5, 21.0, 3.8), lens=22, exposure=0.5, sun_rot=sun_n)

# === 3 ORTHOGRAPHIC CUTAWAY FLOOR PLANS ===
fill_d = bpy.data.lights.new('VR_SC_CutFill', 'SUN')
fill_d.energy = 1.6
fill = bpy.data.objects.new('VR_SC_CutFill', fill_d)
sc.collection.objects.link(fill)
fill.rotation_euler = (math.radians(15), 0.0, 0.0)

# Hide upper level objects cleanly for each floor plan + camera clip_start
plan_specs = [
    ("plan_00_basement", 2.15, {'SC_Roof_Assembly', 'SC_Ceiling_Floor2', 'SC_Interior_Floor2_Level', 'SC_Slab_Floor2_Base', 'SC_Interior_Floor1_Level'}),
    ("plan_01_floor1", 5.80, {'SC_Roof_Assembly', 'SC_Ceiling_Floor2', 'SC_Interior_Floor2_Level', 'SC_Slab_Floor2_Base'}),
    ("plan_02_floor2", 9.65, {'SC_Roof_Assembly', 'SC_Ceiling_Floor2'}),
]
for pname, cz, hide_names in plan_specs:
    hidden = []
    for o in objs:
        if o.type == 'MESH' and o.name in hide_names:
            o.hide_render = True
            hidden.append(o)
    render_view(pname, pt(0, 2, 90.0), pt(0, 2, 0.0), ortho=64.0, exposure=0.25, res=(700, 700), clip_start=90.0 - cz, sun_rot=(math.radians(20), 0.0, math.radians(-35)))
    for o in hidden:
        o.hide_render = False

print("STANLEY COULTER INDEPENDENT VERIFICATION RENDERS COMPLETE!")
