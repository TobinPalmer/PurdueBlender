"""PGSC matched / close-up views (headless bpy, Cycles CPU).  Never saves the blend.

  blender -b --python pgsc_views.py -- --blend X.blend --outdir ABS_DIR [--views a,b]
          [--res 700] [--samples 8] [--light sp|photo]

Opens the saved asset fresh and renders named views with the lighting of
scripts/second_pass/sp_render.py (sky 0.6, sun 2.6 at elev 40 / az 145, Standard,
exposure -0.4) unless --light photo (sun from the SW, for diagnosing the SW facade).
ref01 / ref02 are the research lead's solved cameras for the 2025 photos (solved_cameras.json,
36 mm-equivalent lens, frame aspect of the photo).  Other views are framed in the facade frame
(u_SE, v_NE) of the builder.  Writes <outdir>/<view>.png and views.json (blend SHA-256).
Unknown keys are ignored, so it can share argv with the builder.
"""
import bpy
import hashlib
import json
import math
import os
import sys
from mathutils import Vector

EU, EN = (0.6455, -0.7638), (0.7638, 0.6455)


def L(u, v, z):
    return (EU[0] * u + EN[0] * v, EU[1] * u + EN[1] * v, z)


VIEWS = {  # loc, target, lens (36 mm width), aspect h/w[, (shift_x, shift_y)[, clip_start]]
    "ref01": ((-26.162, -13.986, 1.432), (-12.393, 0.463, 2.722), 17.63, 900 / 1600),
    # REF-01 solved by the modeler (cache cam_solve2, f fixed at 900 px of 1920, level camera,
    # principal point free): camera u = P2 NW + 5.498, v -27.877, z 0.988, heading 125.66 deg
    "ref01b": (L(3.108, -27.877, 0.988), L(3.108 - 0.5830, -27.877 + 0.8125, 0.988), 16.870,
               1080 / 1920, (0.0121, 0.0376)),
    "ref02": ((-18.876, -2.726, 2.0), (0.704, -6.248, 4.059), 21.1, 523 / 900),
    "sw_eye": (L(-1.5, -27.0, 1.6), L(-1.5, -12.5, 2.2), 24, 0.5625),
    "nw_portal": (L(-19.0, -9.5, 1.6), L(-9.5, -10.3, 1.8), 24, 0.5625),
    "sign_close": (L(-6.75, -20.5, 2.6), L(-6.75, -13.555, 3.05), 32, 0.5625),
    "storefront_close": (L(-4.9, -19.0, 1.6), L(-4.9, -11.8, 1.4), 24, 0.5625),
    "bay2_close": (L(2.2, -21.0, 1.6), L(2.2, -13.0, 1.8), 22, 0.5625),
    "se_end": (L(14.0, -20.0, 1.7), L(6.0, -12.5, 2.0), 24, 0.5625),
    "aerial_sw": (L(-8.0, -42.0, 26.0), L(3.0, -2.0, 0.0), 32, 0.5625),
    # cheap interior cutaways, one per main axis: the camera near plane (clip_start) cuts through the
    # walls (S: v -11.6, past the storefront and Bay 2 wall; W: u -7.0, past the lobby NW glazing;
    # top: z 2.55, under the roof slab).  Cut views add an interior fill light (PV_CutFill).
    "cut_s": (L(2.0, -30.0, 1.5), L(2.0, 0.0, 1.5), 18, 0.5625, (0.0, 0.0), 18.4),
    "cut_w": (L(-30.0, 0.0, 1.5), L(0.0, 0.0, 1.5), 18, 0.5625, (0.0, 0.0), 23.0),
    "cut_top": (L(0.0, -1.0, 40.0), L(0.0, -0.99, 0.0), 35, 0.75, (0.0, 0.0), 37.45),
}


def cut_fill(sc):
    """Area light under the roof slab over the whole footprint, for the cutaway views only."""
    ld = bpy.data.lights.new("PV_CutFill", "AREA")
    ld.shape, ld.size, ld.size_y, ld.energy = "RECTANGLE", 32.0, 28.0, 2500.0
    ob = bpy.data.objects.new("PV_CutFill", ld)
    sc.collection.objects.link(ob)
    ob.location = L(5.0, 0.2, 2.55)
    ob.rotation_euler = (0.0, 0.0, math.atan2(EU[1], EU[0]))
    try:
        ob.visible_camera = False
    except Exception:
        pass
    return ob


def kv():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    d = {"--views": "", "--res": "700", "--samples": "8", "--light": "sp", "--blend": "", "--outdir": ""}
    for k, v in zip(a[::2], a[1::2]):
        if k in d:
            d[k] = v
    if not d["--blend"]:
        d["--blend"] = dict(zip(a[::2], a[1::2])).get("--out", "")
    return d


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def setup(light):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 4
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = -0.4
    w = bpy.data.worlds.new("PV_World")
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1)
    bg.inputs[1].default_value = 0.6 if light == "sp" else 0.8
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w
    sd = bpy.data.lights.new("PV_Sun", "SUN")
    sd.energy, sd.angle = (2.6, math.radians(2)) if light == "sp" else (3.0, math.radians(2))
    sun = bpy.data.objects.new("PV_Sun", sd)
    sc.collection.objects.link(sun)
    # rot (90 - elev, 0, 180 - az): sp (50, 0, 35) = sun at az 145 / elev 40; photo = az 215 / elev 45
    sun.rotation_euler = (math.radians(50), 0, math.radians(35)) if light == "sp" else \
        (math.radians(45), 0, math.radians(-35))
    return sc


def bounds(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    pts = [o.evaluated_get(dg).matrix_world @ Vector(c) for o in objs
           if o.type in {"MESH", "CURVE", "FONT"} for c in o.evaluated_get(dg).bound_box]
    return (Vector([min(p[i] for p in pts) for i in range(3)]),
            Vector([max(p[i] for p in pts) for i in range(3)]))


def main():
    a = kv()
    blend, outdir = os.path.abspath(a["--blend"]), os.path.abspath(a["--outdir"])
    os.makedirs(outdir, exist_ok=True)
    digest = sha256(blend)
    bpy.ops.wm.open_mainfile(filepath=blend)
    col = next((c for c in bpy.data.collections if c.name.startswith("Asset_")), None)
    objs = list(col.all_objects) if col else list(bpy.context.scene.objects)
    mn, mx = bounds(objs)
    sc = setup(a["--light"])
    sc.cycles.samples = int(a["--samples"])
    res = int(a["--res"])
    bpy.ops.mesh.primitive_plane_add(size=200, location=((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z - 0.02))
    g = bpy.context.active_object
    g.name = "PV_Ground"
    gm = bpy.data.materials.new("PV_GroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.33, 0.3, 1)
    g.data.materials.append(gm)
    sel = [v for v in a["--views"].split(",") if v] or list(VIEWS)
    fill = cut_fill(sc)
    meta = {"blend": blend, "asset_sha256": digest, "samples": sc.cycles.samples, "light": a["--light"],
            "bounds_min": list(mn), "bounds_max": list(mx), "views": {}}
    for nm in sel:
        loc, tgt, lens, asp = VIEWS[nm][:4]
        shift = VIEWS[nm][4] if len(VIEWS[nm]) > 4 else (0.0, 0.0)
        clip = VIEWS[nm][5] if len(VIEWS[nm]) > 5 else 0.05
        fill.hide_render = clip <= 1.0
        for o in [o for o in bpy.data.objects if o.name.startswith("PV_Cam")]:
            bpy.data.objects.remove(o, do_unlink=True)
        cd = bpy.data.cameras.new("PV_Cam")
        cd.lens, cd.sensor_width, cd.sensor_fit, cd.clip_start, cd.clip_end = lens, 36.0, "HORIZONTAL", clip, 2000
        cd.shift_x, cd.shift_y = shift
        cam = bpy.data.objects.new("PV_Cam", cd)
        sc.collection.objects.link(cam)
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        sc.camera = cam
        sc.render.resolution_x, sc.render.resolution_y = res, int(round(res * asp))
        sc.render.resolution_percentage = 100
        sc.render.filepath = os.path.join(outdir, nm + ".png")
        bpy.ops.render.render(write_still=True)
        meta["views"][nm] = {"loc": list(loc), "target": list(tgt), "lens_36mm": lens, "shift": list(shift),
                             "clip_start": clip, "res": [sc.render.resolution_x, sc.render.resolution_y]}
        print("PGSC_VIEW_RENDERED", nm, flush=True)
    with open(os.path.join(outdir, "views.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1)


if __name__ == "__main__":
    main()
