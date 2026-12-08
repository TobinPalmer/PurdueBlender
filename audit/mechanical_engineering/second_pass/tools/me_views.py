"""Mechanical Engineering r03+ interior, cutaway and glazing views (Cycles CPU; never saves the .blend).

blender -b <asset.blend> --python me_views.py -- <ABSOLUTE out_dir> [--sets interior,cut,glaze] [--views a,b]
        [--scale 1.0] [--samples N]

Cutaways bisect copies of the meshes in memory (bmesh.ops.bisect_plane, clear_outer) and restore the original
mesh data afterwards; the file on disk is never written. Lighting: sky-coloured world + sun from the SW (40 deg
elevation); interior views raise the film exposure only (render setting, recorded in render_meta.json).
"""
import json
import math
import os
import sys
import time

import bmesh
import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
assert os.path.isabs(OUT), "out_dir must be absolute"


def opt(name, default):
    return ARGS[ARGS.index(name) + 1] if name in ARGS else default


SETS = opt("--sets", "interior,cut,glaze,match").split(",")
ONLY = [v for v in opt("--views", "").split(",") if v]
# r04: a views_override.txt beside out_dir (one comma-separated line) replaces --views, so a job that is already
# waiting in the Blender queue (its command line fixed) can render views added after it was queued
_OV = os.path.join(os.path.dirname(OUT.rstrip("\\/")), "views_override.txt")
if os.path.exists(_OV):
    ONLY = [v.strip() for v in open(_OV, encoding="utf-8").read().split(",") if v.strip()]
SCALE = float(opt("--scale", "1.0"))
SAMPLES = opt("--samples", None)
COLL = "Asset_mechanical_engineering"
HERE = os.path.dirname(os.path.abspath(__file__))
VOL = json.load(open(os.path.join(HERE, "..", "volumes.json")))
O2, U2, V2 = Vector(VOL["frame"]["O"]), Vector(VOL["frame"]["U"]), Vector(VOL["frame"]["V"])
R2 = math.sqrt(2.0)


def uv(u, v, z=0.0):
    p = O2 + U2 * u + V2 * v
    return Vector((p.x, p.y, z))


def gf(a, b, z=0.0):
    return uv(-17.36 + (a - b) / R2, 13.47 + (a + b) / R2, z)


UD = Vector((U2.x, U2.y, 0))
VD = Vector((V2.x, V2.y, 0))
AD = (UD + VD) / R2   # court-block a axis
BD = (VD - UD) / R2   # court-block b axis (south)

# ---- views: (name, set, eye, target, lens, exposure, samples, (w, h))
IV = [
    ("int_atrium_clock", uv(-8.875, 16.30, 1.6), uv(7.1, 35.8, 9.8), 18),
    ("int_atrium_f2_balcony", uv(10.0, 26.4, 9.5), uv(-8.0, 24.0, 9.0), 18),
    ("int_atrium_clock_close", uv(-1.0, 26.4, 9.6), uv(7.1, 35.8, 9.8), 35),
    ("int_classroom_1130", uv(18.6, 21.2, 2.6), uv(18.6, 39.4, 3.0), 18),
    ("int_portal_hall", uv(55.0, 8.0, 1.65), uv(54.0, 0.3, 2.2), 18),
    ("int_portal_stair", uv(55.2, 9.6, 5.1), uv(53.6, 0.5, 5.0), 18),
    ("int_bar_elev_f1", uv(40.0, 9.6, 5.1), uv(58.0, 10.4, 4.6), 20),
    ("int_bar_corridor_f2", uv(4.0, 10.15, 9.5), uv(60.0, 10.15, 9.3), 24),
    ("int_1929_shop", uv(39.4, 26.3, 2.9), uv(46.5, 55.0, 1.6), 18),
    ("int_1942_hall", uv(68.6, 41.3, 1.95), uv(60.0, 41.3, 3.0), 18),   # r04: hall re-centred on the v 41.3 entrance
    ("int_g1_lab1164", uv(-5.0, 5.7, 3.0), uv(-20.0, 5.7, 3.5), 18),
    ("int_g3_f1", gf(2.0, 2.0, 1.8), gf(30.0, 2.0, 1.8), 20),
    ("int_g3_f3_lab", gf(3.0, 15.0, 14.2), gf(30.0, 5.0, 13.5), 18),
    ("int_east_f1", uv(0.0, 46.0, 1.8), uv(20.0, 48.0, 2.0), 18),
    # r04 corridor features (poses near the photo viewpoints, estimates): I38 history wall (bar G), I40 donor wall
    # (bar F1), I32 room 1057, I28 1929 F1 corridor, I31 pod 1034, I35 1929 G corridor
    ("int_bar_history_wall_g", uv(36.0, 9.6, 1.65), uv(16.0, 11.0, 1.9), 18),
    ("int_bar_f1_donor", uv(59.4, 9.3, 5.05), uv(50.0, 13.8, 4.7), 18),   # REQ 12g: I40 camera near u 58.5
    ("int_bar_1057_collab", uv(57.4, 8.3, 5.05), uv(57.4, 0.5, 4.8), 16),
    ("int_1929_f1_corridor", uv(47.2, 40.9, 6.55), uv(38.7, 55.6, 6.35), 17),   # I28: axis ~30 deg left of centre
    ("int_1929_pod_1034", uv(44.05, 35.0, 6.5), uv(44.05, 43.0, 6.0), 16),
    ("int_1929_g_corridor", uv(37.2, 50.0, 2.8), uv(37.6, 30.0, 2.6), 18),
]
GV = [
    ("glz_gw_mall", uv(-12.2, -9.0, 1.7), uv(-12.2, 2.3, 6.0), 28),
    ("glz_bar_mall", uv(30.0, -8.0, 1.7), uv(30.0, 0.0, 6.5), 30),
    ("glz_g3_south", gf(10.0, 30.0, 1.7), gf(10.0, 19.1, 6.0), 28),
    ("glz_1942_east", uv(80.0, 40.0, 1.7), uv(69.42, 40.0, 4.0), 28),
]
# matched views for the key references (poses ESTIMATED from the photos): (name, eye, target, lens, (w, h), kind)
MV = [
    ("match_m01_old_portal", uv(49.5, -8.5, 1.4), uv(54.5, 0.0, 8.0), 18, (1350, 900), "ext"),
    ("match_m11_old_portal", uv(55.0, -14.0, 1.7), uv(54.0, 0.0, 3.4), 22, (1600, 800), "ext"),
    ("match_m02_gatewood", uv(-33.0, -7.0, 1.5), uv(-10.0, 2.3, 8.5), 20, (1500, 1000), "ext"),
    ("match_ne_corner_2015", uv(84.0, -16.0, 1.7), uv(40.0, 2.0, 8.0), 24, (1500, 900), "ext"),
    ("match_m13_aerial", uv(48.0, -62.0, 78.0), uv(30.0, 26.0, 0.0), 30, (1600, 1100), "ext"),
    ("match_i14_atrium", uv(-10.5, 17.6, 9.5), uv(7.1, 35.8, 9.0), 20, (1280, 1024), "int"),
    ("match_i15_classroom", uv(14.5, 23.0, 3.2), uv(21.0, 38.0, 2.0), 16, (1280, 800), "int"),
    ("match_i25_clock", uv(4.8, 26.4, 9.2), uv(7.24, 35.66, 8.93), 67, (900, 1350), "int"),
    ("match_i27_portal_stair", uv(55.2, 9.6, 5.1), uv(53.6, 0.5, 5.0), 22, (1280, 960), "int"),
]
C_UV = uv(14.5, 33.5)
# cutaways: (name, plane point, plane normal (removed side), camera direction, ortho scale, (w, h), centre)
CV = [
    ("cut_plan_z02_6", Vector((0, 0, 2.6)), Vector((0, 0, 1)), None, 118, (1800, 1150), C_UV),
    ("cut_plan_z05_8", Vector((0, 0, 5.8)), Vector((0, 0, 1)), None, 118, (1800, 1150), C_UV),
    ("cut_plan_z10_0", Vector((0, 0, 10.0)), Vector((0, 0, 1)), None, 118, (1800, 1150), C_UV),
    ("cut_plan_z14_0", Vector((0, 0, 14.0)), Vector((0, 0, 1)), None, 118, (1800, 1150), C_UV),
    ("cut_sec_bar_v9_8", uv(0, 9.8), -VD, VD, 118, (1800, 640), uv(14.5, 9.8, 10.5)),
    ("cut_sec_atrium_v30", uv(0, 30.0), VD, -VD, 118, (1800, 640), uv(14.5, 30.0, 10.5)),
    ("cut_sec_u33", uv(33.0, 0), UD, -UD, 75, (1500, 640), uv(33.0, 33.5, 10.5)),
    ("cut_sec_u_m14", uv(-14.0, 0), UD, -UD, 75, (1500, 640), uv(-14.0, 25.0, 10.5)),
    ("cut_sec_g3_a17", gf(17.0, 0), -AD, AD, 75, (1500, 700), gf(17.0, 9.5, 11.0)),
]


def setup():
    sc = bpy.context.scene
    coll = bpy.data.collections[COLL]
    if coll.name not in [c.name for c in sc.collection.children_recursive]:
        sc.collection.children.link(coll)
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.use_persistent_data = True   # r04: keep the synced scene between the many camera-only renders
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 8
    sc.cycles.transparent_max_bounces = 32
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = "AgX"
    except Exception:
        sc.view_settings.view_transform = "Filmic"
    w = bpy.data.worlds.new("ME_Views_World")
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes.get("Background") or nt.nodes.new("ShaderNodeBackground")
    wo = nt.nodes.get("World Output") or nt.nodes.new("ShaderNodeOutputWorld")
    if not bg.outputs[0].links:
        nt.links.new(bg.outputs[0], wo.inputs[0])
    bg.inputs[0].default_value = (0.58, 0.68, 0.85, 1)
    bg.inputs[1].default_value = 1.0
    sc.world = w
    sun = bpy.data.objects.new("ME_Views_Sun", bpy.data.lights.new("ME_Views_Sun", "SUN"))
    sun.data.energy = 3.5
    sun.data.angle = math.radians(1.0)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-45))
    sc.collection.objects.link(sun)
    me = bpy.data.meshes.new("ME_Views_Ground")
    me.from_pydata([(-400, -400, -0.02), (400, -400, -0.02), (400, 400, -0.02), (-400, 400, -0.02)], [],
                   [(0, 1, 2, 3)])
    gm = bpy.data.materials.new("ME_Views_Ground_Mat")
    gm.diffuse_color = (0.25, 0.27, 0.22, 1)
    gm.use_nodes = True
    pb = gm.node_tree.nodes.get("Principled BSDF") if gm.node_tree else None
    if pb is not None:
        pb.inputs["Base Color"].default_value = (0.22, 0.24, 0.19, 1)
    me.materials.append(gm)
    g = bpy.data.objects.new("ME_Views_Ground", me)
    sc.collection.objects.link(g)
    cam = bpy.data.objects.new("ME_Views_Cam", bpy.data.cameras.new("ME_Views_Cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, coll, cam, g


def aim(cam, eye, target, level=False):
    """Point the camera at target. level=True keeps verticals vertical: horizontal view axis, with the pitch
    taken up by a vertical lens shift (tan(pitch) * lens / sensor width, clamped to +-0.6)."""
    eye, target = Vector(eye), Vector(target)
    d = target - eye
    cam.data.shift_x = 0.0
    cam.data.shift_y = 0.0
    if level:
        h = Vector((d.x, d.y, 0.0))
        pitch = math.atan2(d.z, h.length)
        cam.data.shift_y = max(-0.6, min(0.6, math.tan(pitch) * cam.data.lens / cam.data.sensor_width))
        d = h
    cam.location = eye
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return cam.data.shift_y


def render(sc, name, w, h, samples, exposure):
    sc.render.resolution_x = int(w * SCALE)
    sc.render.resolution_y = int(h * SCALE)
    sc.render.resolution_percentage = 100
    sc.cycles.samples = int(SAMPLES) if SAMPLES else samples
    sc.view_settings.exposure = exposure
    sc.render.filepath = os.path.join(OUT, name + ".png")
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"ME_VIEWS rendered {name} {time.time() - t:.1f}s", flush=True)
    return sc.cycles.samples


def cut_meshes(coll, co, no):
    saved = []
    for ob in coll.all_objects:
        if ob.type != "MESH" or ob.hide_render:
            continue
        me0 = ob.data
        me = me0.copy()
        bm = bmesh.new()
        bm.from_mesh(me)
        inv = ob.matrix_world.inverted()
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5,
                               plane_co=inv @ co, plane_no=(inv.to_3x3() @ no).normalized(), clear_outer=True)
        bm.to_mesh(me)
        bm.free()
        ob.data = me
        saved.append((ob, me0, me))
    return saved


def restore(saved):
    for ob, me0, me in saved:
        ob.data = me0
        bpy.data.meshes.remove(me)


def main():
    os.makedirs(OUT, exist_ok=True)
    sc, coll, cam, ground = setup()
    meta = {"engine": "CYCLES", "device": "CPU", "denoiser": "OPENIMAGEDENOISE", "view_transform":
            sc.view_settings.view_transform, "sun": "3.5, 40 deg elevation from SW", "world": "flat sky 1.0",
            "scale": SCALE, "views": []}
    fonts = [o for o in coll.all_objects if o.type == "FONT"]
    todo = []
    if "interior" in SETS:
        todo += [("persp", n, e, t, l, 2.0, 48, (1280, 800), True) for n, e, t, l in IV]
    if "glaze" in SETS:
        todo += [("persp", n, e, t, l, 0.0, 32, (1280, 800), True) for n, e, t, l in GV]
    if "match" in SETS:
        todo += [("persp", n, e, t, l, 2.0 if k == "int" else 0.0, 48 if k == "int" else 32, wh, k == "int")
                 for n, e, t, l, wh, k in MV]
    if "cut" in SETS:
        todo += [("cut",) + c for c in CV]
    for item in todo:
        name = item[1]
        if ONLY and name not in ONLY:
            continue
        if item[0] == "persp":
            _, n, eye, tgt, lens, expo, smp, (w, h), lev = item
            cam.data.type = "PERSP"
            cam.data.lens = lens
            cam.data.clip_start = 0.05
            cam.data.clip_end = 1000
            sy = aim(cam, eye, tgt, level=lev)
            s = render(sc, n, w, h, smp, expo)
            meta["views"].append({"name": n, "type": "perspective", "eye": list(eye), "target": list(tgt),
                                  "lens_mm": lens, "exposure": expo, "samples": s, "level_camera": lev,
                                  "shift_y": round(sy, 4), "res": [int(w * SCALE), int(h * SCALE)]})
            continue
        _, n, co, no, cdir, osc, (w, h), ctr = item
        for f in fonts:
            f.hide_render = True
        saved = cut_meshes(coll, co, no)
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = osc
        cam.data.clip_start = 0.1
        cam.data.clip_end = 2000
        if cdir is None:  # plan: u to the right, the mall (-v) up
            cam.data.shift_x = 0.0
            cam.data.shift_y = 0.0
            cam.location = Vector((ctr.x, ctr.y, 120.0))
            cam.rotation_euler = (0, 0, math.atan2(U2.y, U2.x))
        else:
            eye = Vector(ctr) - Vector(cdir).normalized() * 300
            aim(cam, eye, ctr)
        s = render(sc, n, w, h, 16, 0.0)
        restore(saved)
        for f in fonts:
            f.hide_render = False
        meta["views"].append({"name": n, "type": "cutaway_ortho", "plane_point": list(co), "removed_side_normal":
                              list(no), "camera_dir": list(cdir) if cdir is not None else "top", "ortho_scale": osc,
                              "samples": s, "res": [int(w * SCALE), int(h * SCALE)]})
    mp = os.path.join(OUT, "render_meta_views.json")
    old = json.load(open(mp)) if os.path.exists(mp) else {"views": []}
    keep = [v for v in old.get("views", []) if v["name"] not in {x["name"] for x in meta["views"]}]
    meta["views"] = keep + meta["views"]
    json.dump(meta, open(mp, "w"), indent=1)
    print("ME_VIEWS DONE", len(meta["views"]))


main()
