import bpy
import os, sys, json, math
from mathutils import Vector

ASSET = "modular/buildings/university_hall.blend"
OUT_DIR = os.path.abspath("audit/university_hall/second_pass/review_r03/renders")
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(ASSET))
sc = bpy.context.scene
col = bpy.data.collections.get("Asset_university_hall")
objs = list(col.all_objects)

# Local building center (-7.530, +0.390), +1.12 deg CCW
cx, cy = -7.530, 0.390
ang = math.radians(1.12)
ux = Vector((math.cos(ang), math.sin(ang), 0.0))    # East
uy = Vector((-math.sin(ang), math.cos(ang), 0.0))   # North

def pt(x, y, z):
    return Vector((cx, cy, 0.0)) + ux * x + uy * y + Vector((0.0, 0.0, z))

# Setup neutral daylight Cycles CPU (12 samples + OIDN for fast crisp independent audit)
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

w = bpy.data.worlds.new('VR_UH_World')
w.use_nodes = True
nt = w.node_tree
nt.nodes.clear()
bg = nt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = (0.62, 0.74, 0.90, 1.0)
bg.inputs[1].default_value = 0.65
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs[0], out.inputs[0])
sc.world = w

sun_d = bpy.data.lights.new('VR_UH_Sun', 'SUN')
sun_d.energy = 2.7
sun_d.angle = math.radians(1.8)
sun = bpy.data.objects.new('VR_UH_Sun', sun_d)
sc.collection.objects.link(sun)

bpy.ops.mesh.primitive_plane_add(size=300, location=(cx, cy, -0.02))
gnd = bpy.context.active_object
gnd.name = 'VR_UH_Ground'
gm = bpy.data.materials.new('VR_UH_GroundMat')
gm.use_nodes = True
gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.30, 0.32, 0.28, 1.0)
gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
gnd.data.materials.append(gm)

cam_d = bpy.data.cameras.new('VR_UH_Cam')
cam_d.clip_start = 0.05
cam_d.clip_end = 1000.0
cam = bpy.data.objects.new('VR_UH_Cam', cam_d)
sc.collection.objects.link(cam)
sc.camera = cam

def render_view(name, loc, target, lens=32, ortho=None, exposure=-0.35, sun_rot=None, res=(800, 520), clip_start=0.05):
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.exposure = exposure
    cam_d.clip_start = clip_start
    if sun_rot:
        sun.rotation_euler = sun_rot
    else:
        sun.rotation_euler = (math.radians(48), 0.0, math.radians(-125))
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

sun_e = (math.radians(46), 0.0, math.radians(-125))   # lights East & North/South
sun_w = (math.radians(46), 0.0, math.radians(55))     # lights West & North/South

# === EXTERIOR INDEPENDENT VERIFICATION RENDERS ===
render_view("ext_01_ne_oblique", pt(36, 30, 2.8), pt(0, 2, 11.5), lens=30, sun_rot=sun_e)
render_view("ext_02_se_oblique", pt(34, -28, 2.8), pt(0, -3, 13.0), lens=28, sun_rot=sun_e)
render_view("ext_03_east_frontal", pt(48, 0, 4.5), pt(0, 0, 12.5), lens=30, sun_rot=sun_e)
render_view("ext_04_west_frontal", pt(-48, 0, 4.5), pt(0, 0, 12.5), lens=30, sun_rot=sun_w)
render_view("ext_05_north_end", pt(0, 50, 5.5), pt(0, 10, 11.0), lens=34, sun_rot=sun_e)
render_view("ext_06_south_end", pt(0, -50, 5.5), pt(0, -10, 11.0), lens=34, sun_rot=sun_w)
render_view("ext_07_detail_spire_tower", pt(24, -22, 11.5), pt(7.5, -9.0, 21.5), lens=44, sun_rot=sun_e, res=(720, 640))
render_view("ext_08_detail_ne_portal", pt(22, 16, 2.2), pt(10.5, 9.0, 6.0), lens=36, sun_rot=sun_e)
render_view("ext_09_hero_high_nw", pt(-42, 34, 28.0), pt(0, 0, 10.0), lens=30, sun_rot=sun_w)
render_view("ext_10_roof_ortho", pt(0, 0, 90.0), pt(0, 0, 0.0), ortho=52.0, sun_rot=sun_e, res=(680, 680))

# === INTERIOR INDEPENDENT VERIFICATION RENDERS (USING ASSET'S NATIVE LIGHTS ONLY!) ===
# Floor datums from inspection: Ground=0.05..2.50, F1=2.68..6.7, F2=6.8..10.8, F3=11.0..15.0
# 1. 2F Academy Overlook looking across 2-story Student Commons + Book Art Wall + East/West windows (v12)
render_view("int_01_gallery_overlook", pt(6.0, -5.2, 8.6), pt(-4.5, 3.5, 6.2), lens=20, exposure=0.5, sun_rot=sun_e)
# 2. 1F Student Commons eye-level looking toward Book Art Wall & East study bar (v16)
render_view("int_02_student_commons", pt(5.5, -5.0, 4.35), pt(-1.5, 5.2, 5.4), lens=20, exposure=0.5, sun_rot=sun_e)
# 3. Ground Floor Student Services Reception & 1877 Cast-Iron Columns (v13)
render_view("int_03_ground_reception", pt(0.5, -3.5, 1.55), pt(4.5, 5.5, 1.4), lens=22, exposure=0.6, sun_rot=sun_e)
# 4. 2F Corridor + Mosaic Tile + Portrait + Seminar 245 Glass Storefront (v14)
render_view("int_04_seminar_245_corridor", pt(-0.8, 9.0, 8.4), pt(8.5, 9.0, 8.4), lens=24, exposure=0.6, sun_rot=sun_e)
# 5. 1F Renovated Classroom (NE F1, v110)
render_view("int_05_classroom_1f", pt(6.8, 19.2, 4.3), pt(0.8, 13.8, 4.2), lens=22, exposure=0.5, sun_rot=sun_e)
# 6. South Stairwell + 1877 Cast-Iron Column + West Glazed Oak Entry Door (v111-1)
render_view("int_06_south_stairwell", pt(-4.5, -7.2, 4.6), pt(-8.5, -9.8, 3.2), lens=20, exposure=0.6, sun_rot=sun_w)
# 7. 3F Dean's Conference Room 345 (v213)
render_view("int_07_deans_conference_345", pt(6.5, -4.5, 12.6), pt(5.5, 5.2, 12.6), lens=22, exposure=0.5, sun_rot=sun_e)
# 8. 3F Dean's Suite Reception (v19-1)
render_view("int_08_deans_reception_3f", pt(0.2, 11.5, 12.6), pt(3.5, 5.0, 12.4), lens=22, exposure=0.5, sun_rot=sun_e)
# 9. Spot-check: 1F NW Classroom / South Wing walkthrough check
render_view("int_09_nw_classroom_spot", pt(-7.0, 19.2, 4.3), pt(-1.5, 13.8, 4.2), lens=22, exposure=0.5, sun_rot=sun_w)

# === 4 ORTHOGRAPHIC CUTAWAY FLOOR PLANS ===
# Add subtle overhead fill for cutaway readability
fill_d = bpy.data.lights.new('VR_UH_CutFill', 'SUN')
fill_d.energy = 1.6
fill = bpy.data.objects.new('VR_UH_CutFill', fill_d)
sc.collection.objects.link(fill)
fill.rotation_euler = (math.radians(15), 0.0, 0.0)

roof_names = {'Ext_RoofsSlate', 'Ext_RoofDiamonds', 'Ext_RoofMembrane', 'Ext_DormersSlate', 'Ext_DormersTrim', 'Ext_TowerBrick', 'Ext_TowerTrim', 'Int_AtticInterior', 'Ext_Cornice'}
for pname, cz in [("plan_00_ground", 2.15), ("plan_01_first", 6.2), ("plan_02_second", 10.2), ("plan_03_third", 14.3)]:
    hidden = []
    for o in objs:
        if o.type == 'MESH':
            zs = [(o.matrix_world @ Vector(c)).z for c in o.bound_box]
            if o.name in roof_names or min(zs) >= cz - 0.05:
                o.hide_render = True
                hidden.append(o)
    render_view(pname, pt(0, 0, 80.0), pt(0, 0, 0.0), ortho=48.0, exposure=0.3, res=(640, 680), clip_start=80.0 - cz, sun_rot=(math.radians(20), 0.0, math.radians(-125)))
    for o in hidden:
        o.hide_render = False

print("UNIVERSITY HALL INDEPENDENT VERIFICATION RENDERS COMPLETE!")
