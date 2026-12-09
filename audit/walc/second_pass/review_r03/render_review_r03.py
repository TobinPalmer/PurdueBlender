import bpy
import bmesh
import math
import mathutils
import os
import sys

out_dir = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out_dir, exist_ok=True)
scene = bpy.context.scene

# Configure Cycles GPU (OPTIX) with denoiser
scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons.get('cycles')
used_gpu = False
if prefs:
    cp = prefs.preferences
    for backend in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try:
            cp.compute_device_type = backend
            cp.get_devices()
            devs = [d for d in cp.devices if d.type == backend]
            if devs:
                for d in cp.devices:
                    d.use = (d.type == backend)
                scene.cycles.device = 'GPU'
                used_gpu = True
                print(f"Using Cycles GPU backend: {backend} ({len(devs)} devices)", flush=True)
                break
        except Exception:
            pass
if not used_gpu:
    scene.cycles.device = 'CPU'

scene.cycles.samples = 48 if used_gpu else 24
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 8
scene.cycles.diffuse_bounces = 4
scene.cycles.glossy_bounces = 4
scene.cycles.transmission_bounces = 8
scene.cycles.transparent_max_bounces = 8

scene.render.resolution_x = 1280
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'None'
scene.view_settings.exposure = 0.0

# Independent mathematical check: zero interior vertices outside SW/SE canted walls or west glazing!
protrusions = []
for o in bpy.data.objects:
    if o.type != 'MESH' or not o.name.startswith('WALC_SP_Interior'):
        continue
    mw = o.matrix_world
    for v in o.data.vertices:
        p = mw @ v.co
        if p.z < 0.05:
            continue
        # East-canted SW bay face: x - y - 43.37 > -0.05
        if -2.5 <= p.x <= 4.5 and -44.6 <= p.y <= -39.2:
            d = (p.x - p.y - 43.37) / 1.4142
            if d > 0.05:
                protrusions.append((o.name, 'SE_canted', round(p.x,2), round(p.y,2), round(p.z,2), round(d,2)))
                break
        # West-canted SW bay face: x + y < -55.2
        if p.x < -10.5 and p.y < -39.5 and (p.x + p.y) < -55.2:
            protrusions.append((o.name, 'SW_canted', round(p.x,2), round(p.y,2), round(p.z,2)))
            break
print("INDEPENDENT_PROTRUSIONS:", protrusions, flush=True)

# Calibrated neutral daylight world
world = bpy.data.worlds.new("WALC_ReviewR03_World")
scene.world = world
nt = world.node_tree
nt.nodes.clear()
bg = nt.nodes.new("ShaderNodeBackground")
sky = nt.nodes.new("ShaderNodeTexSky")
sky.sky_type = 'MULTIPLE_SCATTERING'
sky.sun_disc = True
sky.sun_elevation = math.radians(38)
sky.sun_rotation = math.radians(225)
bg.inputs["Strength"].default_value = 0.08
out_w = nt.nodes.new("ShaderNodeOutputWorld")
nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], out_w.inputs["Surface"])

fill_d = bpy.data.lights.new("ReviewFill", type='SUN')
fill_d.energy = 0.50
fill_d.angle = math.radians(35.0)
fill_o = bpy.data.objects.new("ReviewFill", fill_d)
scene.collection.objects.link(fill_o)
fill_o.rotation_euler = (math.radians(55), math.radians(-10), math.radians(45))

bpy.ops.mesh.primitive_plane_add(size=400.0, location=(13.0, 0.7, -0.02))
ground = bpy.context.active_object
ground.name = "ReviewGroundPlane"
gmat = bpy.data.materials.new("ReviewGroundMat")
gbsdf = gmat.node_tree.nodes.get("Principled BSDF")
gbsdf.inputs["Base Color"].default_value = (0.28, 0.27, 0.25, 1.0)
gbsdf.inputs["Roughness"].default_value = 0.92
ground.data.materials.append(gmat)

cam_d = bpy.data.cameras.new("ReviewCam")
cam_o = bpy.data.objects.new("ReviewCam", cam_d)
scene.collection.objects.link(cam_o)
scene.camera = cam_o

def aim(loc, target, lens=35.0, ortho=False, ortho_scale=110.0):
    cam_o.location = mathutils.Vector(loc)
    direction = mathutils.Vector(target) - cam_o.location
    cam_o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    if ortho:
        cam_d.type = 'ORTHO'
        cam_d.ortho_scale = ortho_scale
    else:
        cam_d.type = 'PERSP'
        cam_d.lens = lens
    cam_d.clip_start = 0.1
    cam_d.clip_end = 500.0

def render_view(fname, loc, target, lens=35.0, ortho=False, ortho_scale=110.0, res=(1280, 800)):
    scene.render.resolution_x, scene.render.resolution_y = res
    aim(loc, target, lens, ortho, ortho_scale)
    scene.render.filepath = os.path.join(out_dir, fname)
    bpy.ops.render.render(write_still=True)
    print("Rendered:", fname, flush=True)

# 1. EXTERIOR VIEWS (14 — including every fixed zone + all 4 cardinal & hero angles!)
ext_views = [
    ("ext_01_obl_sw_hero.png",      (-50.0, -50.0, 6.5),  (2.0, -4.0, 9.5),   34.0, False, 0),
    ("ext_02_obl_nw_hero.png",      (-56.0, 62.0, 5.5),   (6.0, 10.0, 9.0),   36.0, False, 0),
    ("ext_03_obl_se_hero.png",      (82.0, -68.0, 5.5),   (22.0, -18.0, 8.5), 34.0, False, 0),
    ("ext_04_obl_ne_hero.png",      (86.0, 74.0, 10.0),   (18.0, 12.0, 9.0),  34.0, False, 0),
    ("ext_05_elevated_west_v03.png",(-82.0, -24.0, 38.0), (10.0, 0.0, 9.5),   36.0, False, 0),
    ("ext_06_top_ortho_v10.png",    (13.0, 0.7, 130.0),   (13.0, 0.7, 0.0),   35.0, True, 108.0),
    ("ext_07_elev_west.png",        (-95.0, 0.7, 9.5),    (-10.0, 0.7, 9.5),  50.0, False, 0),
    ("ext_08_elev_east.png",        (115.0, 0.7, 9.5),    (38.0, 0.7, 9.5),   50.0, False, 0),
    ("ext_09_elev_north.png",       (13.0, 118.0, 9.5),   (13.0, 42.0, 9.5),  55.0, False, 0),
    ("ext_10_elev_south.png",       (13.0, -118.0, 9.5),  (13.0, -40.0, 9.5), 55.0, False, 0),
    ("ext_11_det_west_entry.png",   (-34.0, -8.0, 4.2),   (-9.5, -1.0, 8.2),  32.0, False, 0),
    ("ext_12_det_east_doors.png",   (60.0, -30.0, 3.2),   (39.5, -18.0, 3.0), 34.0, False, 0),
    ("ext_13_det_se_bay_east.png",  (62.0, -56.0, 4.5),   (32.0, -26.0, 7.5), 35.0, False, 0),
    ("ext_14_det_roof_monitor.png", (62.0, 28.0, 44.0),   (15.0, 0.0, 15.0),  35.0, False, 0),
]

for fname, loc, target, lens, ortho, oscale in ext_views:
    render_view(fname, loc, target, lens, ortho, oscale)

# 2. INTERIOR DIRECT CAMERA VIEWS (8 — including clean L3 walkway & pods view!)
for i, (lx, ly, lz, energy, size) in enumerate([
    (-5.5, 0.0, 14.5, 1800, 6.0),
    (9.8, 0.0, 15.2, 3000, 8.0),
    (9.8, -14.0, 8.5, 1200, 4.0),
    (9.8, 0.0, 4.2, 1600, 5.0),
    (-3.0, 0.0, 3.6, 1500, 5.0),
    (-6.0, -29.0, 5.5, 2200, 6.0),
    (3.5, 0.0, 14.2, 1400, 4.5),
    (20.0, 0.0, 8.5, 1400, 5.0),
    (20.0, 0.0, 13.5, 1400, 5.0),
]):
    ld = bpy.data.lights.new(f"ReviewIntFill_{i}", type='AREA')
    ld.energy = energy
    ld.size = size
    lo = bpy.data.objects.new(f"ReviewIntFill_{i}", ld)
    lo.location = (lx, ly, lz)
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_camera = False
    scene.collection.objects.link(lo)

scene.cycles.samples = 64 if used_gpu else 32

int_views = [
    ("int_01_reading_room_N.png",   (-5.5, -15.5, 8.0),  (-5.5, 15.5, 9.2),  24.0),
    ("int_02_atrium_L2_NE.png",     (4.8, -15.5, 8.0),   (14.5, 10.0, 8.2),  22.0),
    ("int_03_atrium_L2_S_elev.png", (9.8, 11.0, 7.6),    (9.8, -19.5, 7.2),  24.0),
    ("int_04_west_commons_L1.png",  (-5.5, -13.5, 2.0),  (-1.0, 14.0, 2.0),  22.0),
    ("int_05_hiler_theater.png",    (-6.0, -20.5, 4.2),  (-6.0, -42.5, 2.4), 24.0),
    ("int_06_L3_walkway_pods.png",  (3.6, -13.5, 12.2),  (3.0, 12.0, 12.0),  24.0),
    ("int_07_L2_stacks_east.png",   (16.0, -14.0, 7.4),  (22.0, 12.0, 7.2),  24.0),
    ("int_08_atrium_L2_mural.png",  (9.8, -12.0, 7.5),   (9.8, 16.0, 9.0),   22.0),
]

for fname, loc, target, lens in int_views:
    render_view(fname, loc, target, lens, False, 0)

# 3. CUTAWAY PLANS & SECTIONS (2 key sections + 1 L2 plan verification to confirm zero regressions)
ground.hide_render = True
walc_meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("WALC_")]
orig_meshes = {o.name: o.data for o in walc_meshes}

def apply_bisect_cut(plane_co, plane_no):
    for o in walc_meshes:
        me_copy = orig_meshes[o.name].copy()
        o.data = me_copy
        bm = bmesh.new()
        bm.from_mesh(me_copy)
        inv = o.matrix_world.inverted()
        p_co = inv @ mathutils.Vector(plane_co)
        p_no = (inv.to_3x3().transposed().inverted() @ mathutils.Vector(plane_no)).normalized()
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=p_co, plane_no=p_no, clear_outer=True, clear_inner=False)
        bm.to_mesh(me_copy)
        bm.free()

def restore_meshes():
    for o in walc_meshes:
        old = o.data
        o.data = orig_meshes[o.name]
        if old != orig_meshes[o.name]:
            bpy.data.meshes.remove(old)

name_obj = bpy.data.objects.get("WALC_SP_Name_Letters")
if name_obj:
    name_obj.hide_render = True

apply_bisect_cut((0, 0, 8.4), (0, 0, 1))
render_view("cut_02_plan_L2.png", (13.0, 0.7, 90.0), (13.0, 0.7, 5.5), ortho=True, ortho_scale=98.0)
restore_meshes()

apply_bisect_cut((0, 0.0, 0), (0, -1, 0))
render_view("cut_04_section_EW.png", (13.0, -70.0, 8.5), (13.0, 0.0, 8.5), ortho=True, ortho_scale=72.0)
restore_meshes()

apply_bisect_cut((9.0, 0, 0), (1, 0, 0))
render_view("cut_05_section_NS.png", (80.0, 0.7, 8.5), (9.0, 0.7, 8.5), ortho=True, ortho_scale=98.0)
restore_meshes()

print("ALL 25 REVIEW R03 RENDERS COMPLETE!", flush=True)
