"""Resume remaining 3 interior renders + 3 cutaways for PUSH r04."""
import os, math, bpy, bmesh
from mathutils import Vector

BUILDING_ID = "massing_student_health_center_push_1200c3b"
ASSET_PATH = os.path.abspath(f"modular/buildings/{BUILDING_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{BUILDING_ID}/second_pass/review_r04/renders")
EXPECTED_COL = f"Asset_{BUILDING_ID}"

CX, CY = -205.40750336305015, 330.6138910190393
ROT_DEG = -50.65699509691183
ROT_RAD = math.radians(ROT_DEG)
COS_R, SIN_R = math.cos(ROT_RAD), math.sin(ROT_RAD)

def uvz_to_xyz(u, v, z):
    return Vector((CX + u * COS_R - v * SIN_R, CY + u * SIN_R + v * COS_R, z))

def setup_scene(rx, ry, samples, interior=False):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = samples; sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 6
    sc.cycles.use_light_tree = False; sc.cycles.sample_clamp_indirect = 4.0
    sc.render.resolution_x = rx; sc.render.resolution_y = ry
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.05 if interior else -0.15
    w = bpy.data.worlds.new("VER_PUSH_W"); w.use_nodes = True; nt = w.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.58, 0.68, 0.82, 1.0); bg.inputs[1].default_value = 0.85
    out = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w
    for o in list(bpy.data.objects):
        if o.name.startswith("VER_"): bpy.data.objects.remove(o, do_unlink=True)
    sd = bpy.data.lights.new("VER_Sun", "SUN"); sd.energy = 3.2; sd.angle = math.radians(2.0)
    sun = bpy.data.objects.new("VER_Sun", sd); sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48.0), math.radians(10.0), math.radians(42.0))
    if not interior:
        bpy.ops.mesh.primitive_plane_add(size=240.0, location=(CX, CY, -0.015))
        g = bpy.context.active_object; g.name = "VER_Ground"
        gm = bpy.data.materials.new("VER_GM"); gm.use_nodes = True
        bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.34, 0.35, 0.33, 1.0); bsdf.inputs["Roughness"].default_value = 0.92
        g.data.materials.append(gm)
    return sc

def render_cam(sc, fn, loc, tgt, lens=28.0, ortho=None, rot_z=None):
    for o in list(bpy.data.objects):
        if o.name.startswith("VER_Cam"): bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VER_Cam"); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 500.0
    if ortho: cd.type = "ORTHO"; cd.ortho_scale = ortho
    c = bpy.data.objects.new("VER_Cam", cd); sc.collection.objects.link(c); c.location = loc
    c.rotation_euler = (0.0, 0.0, rot_z) if rot_z is not None else (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c; sc.render.filepath = os.path.join(OUT_DIR, fn)
    bpy.ops.render.render(write_still=True); print("Rendered:", fn, flush=True)

bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
sc = setup_scene(760, 540, 12, interior=True)
for fn, loc, tgt, lens in [
    ("int_nw_glassblock_stairwell.png", uvz_to_xyz(-23.5, +2.65, 6.62), uvz_to_xyz(-26.1, -2.35, 5.75), 22.0),
    ("int_f2_caps_lounge.png",          uvz_to_xyz(+17.4, +7.25, 6.65), uvz_to_xyz(+5.5,  +9.55, 6.30), 22.0),
    ("int_f3_boardroom.png",            uvz_to_xyz(+2.6,  +10.9, 10.25), uvz_to_xyz(-5.2, +7.95, 9.70), 22.0),
]:
    render_cam(sc, fn, loc, tgt, lens=lens)

bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
sc = setup_scene(900, 560, 10, interior=False)
col = bpy.data.collections.get(EXPECTED_COL)
for o in list(bpy.data.objects):
    if o.type == "LIGHT" and o.name != "VER_Sun": o.hide_render = True
for fl, z_cut in ((3, 11.15), (2, 7.55), (1, 3.95)):
    for o in list(col.all_objects):
        if o.type != "MESH": continue
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0.0,0.0,z_cut), plane_no=(0.0,0.0,1.0), clear_outer=True, clear_inner=False)
        bm.to_mesh(o.data); bm.free(); o.data.update()
    render_cam(sc, f"cutaway_floor_{fl}.png", uvz_to_xyz(-0.5, +0.5, 45.0), uvz_to_xyz(-0.5, +0.5, 0.0), ortho=78.0, rot_z=ROT_RAD)
