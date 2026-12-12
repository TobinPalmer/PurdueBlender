"""Reviewer r07 views for mechanical_engineering (Cycles CPU, never saves).
blender -b <copy.blend> --python rv_views_r05.py -- <ABS out_dir> [--views a,b] [--scale 1.0]
Lighting: flat sky 1.0 + sun 3.5 from the SW, 40 deg (same neutral daylight as the modeler's me_views, so
results are comparable); interiors raise film exposure by +1.5 EV (camera exposure, recorded in meta)."""
import hashlib, json, math, os, sys, time
from pathlib import Path
import bmesh, bpy
from mathutils import Vector

A = sys.argv[sys.argv.index("--") + 1:]
OUT = A[0]
META = A[A.index("--meta") + 1] if "--meta" in A else "rv_meta.json"
assert os.path.isabs(OUT)
def opt(n, d):
    return A[A.index(n) + 1] if n in A else d
ONLY = [v for v in opt("--views", "").split(",") if v]
SCALE = float(opt("--scale", "1.0"))
COLL = "Asset_mechanical_engineering"
O2 = Vector((-33.664155767518345, 13.689118456048618))
U2 = Vector((0.7733475922121757, 0.6339822565495271))
V2 = Vector((0.6339822565495271, -0.7733475922121757))
R2 = math.sqrt(2.0)
def uv(u, v, z=0.0):
    p = O2 + U2 * u + V2 * v
    return Vector((p.x, p.y, z))
def gf(a, b, z=0.0):
    return uv(-17.36 + (a - b) / R2, 13.47 + (a + b) / R2, z)
UD = Vector((U2.x, U2.y, 0)); VD = Vector((V2.x, V2.y, 0))
def W(x, y, z):  # world helper
    return Vector((x, y, z))

# (name, eye, target, lens, (w,h), exposure, samples, level)
EXT = [
    ("rv_m16_aerial_nnw", uv(42, -78, 92), uv(22, 28, 0), 32, (1500, 1000), 0.0, 24, False),
    ("rv_m18_aerial_sw", uv(-115, 30, 62), uv(-5, 25, 5), 32, (1500, 1000), 0.0, 24, False),
    ("rv_aerial_se", uv(95, 110, 70), uv(25, 25, 5), 30, (1500, 1000), 0.0, 24, False),
    ("rv_m21_portal_frontal", uv(54.2, -15.0, 1.7), uv(54.2, 0.0, 6.5), 30, (1200, 900), 0.0, 24, True),
    ("rv_m20_portal_up", uv(51.0, -3.2, 1.5), uv(55.0, 0.0, 10.0), 22, (1000, 1200), 0.0, 24, False),
    ("rv_m02_gatewood", uv(-31.0, -8.0, 1.6), uv(-8.0, 1.5, 7.0), 24, (1200, 900), 0.0, 24, False),
    ("rv_gw_portal_frontal", uv(-12.2, -14.0, 1.7), uv(-12.2, 2.3, 6.5), 30, (1200, 900), 0.0, 24, True),
    ("rv_m24_gw_sw_corner", uv(-58.0, -10.0, 1.7), uv(-30.0, 12.0, 7.0), 26, (1200, 900), 0.0, 24, True),
    ("rv_m24_return_matched", uv(-39, -29, 1.7), uv(-19, 5, 5.5), 33, (1200, 900), 0.0, 24, False),
    ("rv_m05_ne_corner", uv(86.0, -18.0, 1.7), uv(55.0, 4.0, 8.0), 26, (1200, 900), 0.0, 24, True),
    ("rv_east_1942", uv(98.0, 42.0, 1.7), uv(69.4, 42.0, 5.0), 26, (1200, 800), 0.0, 24, True),
    ("rv_south_rear", uv(55.0, 100.0, 1.7), uv(30.0, 45.0, 6.0), 24, (1300, 800), 0.0, 24, True),
    ("rv_gw_south", gf(8.0, 48.0, 1.7), gf(8.0, 19.0, 7.0), 24, (1200, 800), 0.0, 24, True),
    ("rv_m25_far_wnw", uv(-25.0, -125.0, 1.7), uv(15.0, 5.0, 9.0), 45, (1500, 800), 0.0, 24, True),
    ("rv_bar_windows", uv(30.0, -11.0, 7.0), uv(30.0, 0.0, 8.0), 35, (1200, 900), 0.0, 24, True),
    ("rv_gw_windows", uv(-24.0, -9.0, 8.0), uv(-24.0, 2.3, 9.0), 35, (1200, 900), 0.0, 24, True),
    ("rv_roof_1929_close", uv(30.0, 5.0, 48.0), uv(38.0, 40.0, 14.0), 30, (1400, 900), 0.0, 24, False),
]
INT = [
    ("rv_1023_up_steps", uv(43.02, 10.5, 4.85), uv(43.02, 21, 5.3), 19, (1200, 900), 1.5, 40, False),
    ("rv_1023_down_steps", uv(43.02, 21, 6.55), uv(43.02, 10.8, 4.25), 19, (1200, 900), 1.5, 40, False),
    ("rv_int_atrium", uv(-6.0, 19.0, 1.7), uv(7.1, 35.8, 8.0), 18, (1200, 800), 1.5, 40, True),
    ("rv_int_atrium_f2", uv(8.0, 22.0, 9.6), uv(-10.0, 30.0, 8.5), 18, (1200, 800), 1.5, 40, True),
    ("rv_int_classroom", uv(22.0, 23.0, 3.4), uv(16.0, 38.0, 2.0), 18, (1200, 800), 1.5, 40, True),
    ("rv_int_portal_stair", uv(54.5, 7.5, 2.0), uv(54.0, 0.8, 6.0), 18, (1000, 1000), 1.5, 40, False),
    ("rv_stair_open", uv(52.8, 7.15, 2.7), uv(52.6, 1.6, 3.9), 18, (1200, 800), 1.5, 40, False),
    ("rv_atrium_f2_matched", uv(-10.5, 17.6, 9.5), uv(7.1, 35.8, 9.0), 20, (1280, 1024), 1.5, 40, False),
    ("rv_stair_landing_matched", uv(55.2, 9.6, 5.1), uv(53.6, 0.5, 5.0), 22, (1280, 960), 1.5, 40, False),
    ("rv_atrium_storefront", uv(2.6, 32.5, 2.1), uv(7.3, 24.5, 3.8), 18, (1200, 800), 1.5, 40, False),
    ("rv_int_bar_f1", uv(12.0, 10.15, 5.7), uv(60.0, 10.15, 5.5), 24, (1200, 800), 1.5, 40, True),
    ("rv_i28_1929_corridor", uv(47.2, 40.9, 6.55), uv(38.7, 55.6, 6.35), 17, (1200, 800), 1.5, 40, False),
    ("rv_int_1929_shop", uv(46.0, 28.0, 2.6), uv(38.0, 55.0, 2.0), 18, (1200, 800), 1.5, 40, True),
    ("rv_int_1942", uv(66.0, 50.0, 2.0), uv(60.0, 30.0, 2.5), 18, (1200, 800), 1.5, 40, True),
]
GLZ = [
    ("rv_glz_bar_portal", uv(46.0, -6.0, 1.7), uv(46.0, 0.0, 6.0), 28, (1200, 800), 0.0, 32, True),
    ("rv_glz_gw_south", gf(-4.0, 30.0, 1.7), gf(-4.0, 19.1, 5.0), 28, (1200, 800), 0.0, 32, True),
    ("rv_glz_1929_ne", uv(60.0, 34.0, 1.7), uv(48.0, 34.0, 5.0), 26, (1200, 800), 0.0, 32, True),
]
C_UV = uv(14.5, 33.5)
CUT = [
    ("rv_cut_ground", Vector((0, 0, 2.6)), Vector((0, 0, 1)), None, 120, (1600, 1000), C_UV),
    ("rv_cut_second", Vector((0, 0, 10.0)), Vector((0, 0, 1)), None, 120, (1600, 1000), C_UV),
    ("rv_cut_third", Vector((0, 0, 14.0)), Vector((0, 0, 1)), None, 120, (1600, 1000), C_UV),
    ("rv_cut_plan_z6_5", Vector((0, 0, 6.5)), Vector((0, 0, 1)), None, 120, (1800, 1150), C_UV),
    ("rv_cut_sec_bar_v6", uv(0, 6.0), -VD, VD, 120, (1800, 640), uv(14.5, 6.0, 10.5)),
    ("rv_cut_sec_u40", uv(40.0, 0), UD, -UD, 80, (1500, 640), uv(40.0, 30.0, 10.5)),
    ("rv_cut_sec_u_m8", uv(-8.0, 0), -UD, UD, 80, (1500, 640), uv(-8.0, 25.0, 10.5)),
]

def setup():
    sc = bpy.context.scene
    coll = bpy.data.collections[COLL]
    if coll.name not in [c.name for c in sc.collection.children_recursive]:
        sc.collection.children.link(coll)
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.render.use_persistent_data = True
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception as e:
        print("denoiser", e)
    sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 4; sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 8; sc.cycles.transparent_max_bounces = 32
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    w = bpy.data.worlds.new("RV_World"); w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get("Background") or nt.nodes.new("ShaderNodeBackground")
    wo = nt.nodes.get("World Output") or nt.nodes.new("ShaderNodeOutputWorld")
    if not bg.outputs[0].links:
        nt.links.new(bg.outputs[0], wo.inputs[0])
    bg.inputs[0].default_value = (0.58, 0.68, 0.85, 1); bg.inputs[1].default_value = 1.0
    sc.world = w
    sun = bpy.data.objects.new("RV_Sun", bpy.data.lights.new("RV_Sun", "SUN"))
    sun.data.energy = 3.5; sun.data.angle = math.radians(1.0)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-45))
    sc.collection.objects.link(sun)
    me = bpy.data.meshes.new("RV_Ground")
    me.from_pydata([(-400, -400, -0.02), (400, -400, -0.02), (400, 400, -0.02), (-400, 400, -0.02)], [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new("RV_Ground_Mat"); gm.use_nodes = True
    pb = gm.node_tree.nodes.get("Principled BSDF")
    pb.inputs["Base Color"].default_value = (0.22, 0.24, 0.19, 1)
    me.materials.append(gm)
    sc.collection.objects.link(bpy.data.objects.new("RV_Ground", me))
    cam = bpy.data.objects.new("RV_Cam", bpy.data.cameras.new("RV_Cam"))
    sc.collection.objects.link(cam); sc.camera = cam
    return sc, coll, cam

def aim(cam, eye, tgt, level):
    d = Vector(tgt) - Vector(eye)
    cam.data.shift_x = 0.0; cam.data.shift_y = 0.0
    if level:
        h = Vector((d.x, d.y, 0.0))
        pitch = math.atan2(d.z, h.length)
        cam.data.shift_y = max(-0.6, min(0.6, math.tan(pitch) * cam.data.lens / cam.data.sensor_width))
        d = h
    cam.location = eye
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def render(sc, name, w, h, smp, expo):
    sc.render.resolution_x = int(w * SCALE); sc.render.resolution_y = int(h * SCALE)
    sc.render.resolution_percentage = 100
    sc.cycles.samples = min(smp, 10); sc.view_settings.exposure = expo
    sc.render.filepath = os.path.join(OUT, name + ".png")
    t = time.time(); bpy.ops.render.render(write_still=True)
    print(f"RV rendered {name} {time.time() - t:.1f}s", flush=True)

def cut_meshes(coll, co, no):
    saved = []
    for ob in coll.all_objects:
        if ob.type != "MESH" or ob.hide_render:
            continue
        me0 = ob.data; me = me0.copy()
        bm = bmesh.new(); bm.from_mesh(me)
        inv = ob.matrix_world.inverted()
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=inv @ co,
                               plane_no=(inv.to_3x3() @ no).normalized(), clear_outer=True)
        bm.to_mesh(me); bm.free(); ob.data = me
        saved.append((ob, me0, me))
    return saved

def main():
    os.makedirs(OUT, exist_ok=True)
    sc, coll, cam = setup()
    meta = {"asset_sha256": hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(), "engine": "CYCLES CPU", "denoiser": "OIDN", "view_transform": "AgX", "views": []}
    for n, e, t, l, (w, h), ex, smp, lev in EXT + INT + GLZ:
        if ONLY and n not in ONLY:
            continue
        cam.data.type = "PERSP"; cam.data.lens = l; cam.data.clip_start = 0.05; cam.data.clip_end = 2000
        aim(cam, e, t, lev); render(sc, n, w, h, smp, ex)
        meta["views"].append({"name": n, "eye": list(e), "target": list(t), "lens": l, "exposure": ex, "samples": min(smp, 10)})
    fonts = [o for o in coll.all_objects if o.type == "FONT"]
    for n, co, no, cdir, osc, (w, h), ctr in CUT:
        if ONLY and n not in ONLY:
            continue
        for f in fonts:
            f.hide_render = True
        saved = cut_meshes(coll, co, no)
        cam.data.type = "ORTHO"; cam.data.ortho_scale = osc; cam.data.clip_start = 0.1; cam.data.clip_end = 2000
        if cdir is None:
            cam.data.shift_x = 0.0; cam.data.shift_y = 0.0
            cam.location = Vector((ctr.x, ctr.y, 120.0)); cam.rotation_euler = (0, 0, math.atan2(U2.y, U2.x))
        else:
            aim(cam, Vector(ctr) - Vector(cdir).normalized() * 300, ctr, False)
        render(sc, n, w, h, 10, 0.0)
        for ob, me0, me in saved:
            ob.data = me0; bpy.data.meshes.remove(me)
        for f in fonts:
            f.hide_render = False
        meta["views"].append({"name": n, "cut_point": list(co), "removed_normal": list(no), "ortho": osc})
    json.dump(meta, open(os.path.join(OUT, META), "w"), indent=1)
    print("RV DONE", len(meta["views"]))

main()
