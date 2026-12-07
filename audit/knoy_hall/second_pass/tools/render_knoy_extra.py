"""Knoy Hall second pass: extra review renders (Cycles CPU only; never saves).

Run through the throttled wrapper; the script opens the asset itself:

  python audit/second_pass_rossen_next30/tools/run_blender.py --building knoy_hall -- \
      --python <abs>/render_knoy_extra.py -- <asset.blend> <ABS out_dir> \
      --viewfile <abs>/knoy_views.json [--views a,b] [--groups g1,g2] \
      [--res 1100] [--samples 24] [--format JPEG|PNG]

Lighting replicates scripts/second_pass/sp_render.py: uniform sky colour
(0.62, 0.72, 0.85) strength 0.6, sun 2.6 with 2 deg angle at rotation
(50, 0, 35) deg (elevation 40 deg, from the south-east), Standard view
transform, 4 bounces, OpenImageDenoise, grey ground plane at the asset's
lowest point.  Per-view exposure, resolution and aspect come from the view
file (exterior default exposure -0.4 as in sp_render).

Cutaways: a cut [n, p] removes every point x with (x - p) . n > 0 (world =
asset-local frame).  Objects fully on that side are hidden; crossing objects
get an unsaved single-user mesh copy (modifiers applied) that is cut with
bmesh.ops.bisect_plane(clear_outer=True).  The file is reopened before every
cut view, so cuts never accumulate and nothing is ever saved.

Writes <out>/render_meta.json (asset SHA-256, settings, every camera).
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys
import time

import bmesh
import bpy
from mathutils import Euler, Vector

LIGHTING = ("uniform sky (0.62,0.72,0.85) x0.6 + sun 2.6 (angle 2 deg) at rotation "
            "(50,0,35) deg = elevation 40 deg from azimuth 145 deg; Standard view; "
            "max_bounces 4; OIDN; ground (0.32,0.33,0.30) at asset min z - 0.02 (as sp_render.py)")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("blend")
    ap.add_argument("out")
    ap.add_argument("--viewfile", required=True)
    ap.add_argument("--views", default="")
    ap.add_argument("--groups", default="")
    ap.add_argument("--res", type=int, default=0)
    ap.add_argument("--samples", type=int, default=0)
    ap.add_argument("--format", default="JPEG")
    ap.add_argument("--collection", default="Asset_knoy_hall")
    return ap.parse_args(argv)


def world_bounds(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type not in {"MESH", "CURVE", "FONT"}:
            continue
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            w = oe.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    return mn, mx


def engine(sc):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 4
    sc.render.film_transparent = False
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"


def open_session(blend, coll_name):
    bpy.ops.wm.open_mainfile(filepath=blend)
    sc = bpy.context.scene
    col = bpy.data.collections.get(coll_name)
    objs = list(col.all_objects) if col else list(sc.objects)
    mn, mx = world_bounds(objs)
    for o in list(bpy.data.objects):
        if o.name.startswith("SP_"):
            bpy.data.objects.remove(o, do_unlink=True)
    w = bpy.data.worlds.new("SP_ReviewWorld")
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1.0)
    bg.inputs[1].default_value = 0.6
    wo = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], wo.inputs[0])
    sc.world = w
    sun_d = bpy.data.lights.new("SP_Sun", "SUN")
    sun_d.energy = 2.6
    sun_d.angle = math.radians(2)
    sun = bpy.data.objects.new("SP_Sun", sun_d)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), 0.0, math.radians(35))
    cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
    s = (max(mx.x - mn.x, mx.y - mn.y) * 4 + 50) / 2
    z = mn.z - 0.02
    me = bpy.data.meshes.new("SP_Ground")
    me.from_pydata([(cx - s, cy - s, z), (cx + s, cy - s, z), (cx + s, cy + s, z), (cx - s, cy + s, z)],
                   [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new("SP_GroundMat")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.33, 0.30, 1.0)
    me.materials.append(gm)
    g = bpy.data.objects.new("SP_Ground", me)
    sc.collection.objects.link(g)
    engine(sc)
    return sc, objs, mn, mx


def apply_cuts(sc, cuts, hide):
    """Hide objects matching `hide` regexes; cut the rest with the planes."""
    dg = bpy.context.evaluated_depsgraph_get()
    rx = [re.compile(h) for h in hide]
    planes = [(Vector(n).normalized(), Vector(p)) for n, p in cuts]
    st = {"hidden_regex": 0, "hidden_plane": 0, "cut": 0, "converted": 0}
    todo = []
    for o in list(sc.objects):
        if o.name.startswith("SP_"):
            continue
        if rx and any(r.search(o.name) for r in rx):
            todo.append(("hide_rx", o, None, None))
            continue
        if not planes or o.type not in {"MESH", "CURVE", "FONT"} or o.hide_render:
            continue
        oe = o.evaluated_get(dg)
        corners = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
        crossing = []
        gone = False
        for n, p in planes:
            s = [(c - p).dot(n) for c in corners]
            if min(s) > 1e-6:
                gone = True
                break
            if max(s) > 1e-6:
                crossing.append((n, p))
        if gone:
            todo.append(("hide_pl", o, None, None))
        elif crossing:
            me = bpy.data.meshes.new_from_object(oe, preserve_all_data_layers=True, depsgraph=dg)
            todo.append(("cut", o, me, (crossing, oe.matrix_world.copy())))
    for kind, o, me, extra in todo:
        if kind == "hide_rx":
            o.hide_render = True
            st["hidden_regex"] += 1
            continue
        if kind == "hide_pl":
            o.hide_render = True
            st["hidden_plane"] += 1
            continue
        crossing, M = extra
        if o.type == "MESH":
            o.modifiers.clear()
            o.data = me
        else:
            t = bpy.data.objects.new(o.name + "_cut", me)
            sc.collection.objects.link(t)
            t.matrix_world = M
            o.hide_render = True
            st["converted"] += 1
        A = M.to_3x3()
        Mi = M.inverted()
        bm = bmesh.new()
        bm.from_mesh(me)
        for n, p in crossing:
            nl = A.transposed() @ n
            pl = Mi @ p
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5,
                                   plane_co=pl, plane_no=nl, clear_outer=True, clear_inner=False)
        bm.to_mesh(me)
        bm.free()
        me.update()
        st["cut"] += 1
    return st


def set_view(sc, v, a, d):
    res = a.res or v.get("res") or d.get("res", 1100)
    aspect = v.get("aspect", d.get("aspect", 0.62))
    if aspect <= 1.0:
        rx, ry = res, int(round(res * aspect))
    else:
        rx, ry = int(round(res / aspect)), res
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.cycles.samples = a.samples or v.get("samples") or d.get("samples", 24)
    sc.view_settings.exposure = v.get("exposure", d.get("exposure", -0.4))
    for o in list(bpy.data.objects):
        if o.name.startswith("SP_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("SP_Cam")
    cd.clip_end = 5000.0
    cd.clip_start = v.get("clip_start", 0.1)
    if v.get("ortho"):
        cd.type = "ORTHO"
        cd.ortho_scale = v["ortho"]
    else:
        cd.lens = v.get("lens", 35)
    cd.shift_x = v.get("shift_x", 0.0)
    cd.shift_y = v.get("shift_y", 0.0)
    c = bpy.data.objects.new("SP_Cam", cd)
    sc.collection.objects.link(c)
    c.location = v["loc"]
    if "rot" in v:
        c.rotation_euler = Euler([math.radians(x) for x in v["rot"]], "XYZ")
    else:
        c.rotation_euler = (Vector(v["target"]) - Vector(v["loc"])).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    return rx, ry


def set_format(sc, fmt):
    ims = sc.render.image_settings
    try:
        ims.file_format = fmt
        ims.color_mode = "RGB"
        if fmt == "JPEG":
            ims.quality = 90
    except Exception as e:  # pragma: no cover
        print("format fallback to PNG:", e)
        ims.file_format = "PNG"
        ims.color_mode = "RGB"
    return ".jpg" if ims.file_format == "JPEG" else ".png"


def main():
    a = parse()
    with open(a.viewfile, "r", encoding="utf-8") as f:
        vf = json.load(f)
    d = vf.get("defaults", {})
    V = vf["views"]
    sel = [s for s in a.views.split(",") if s]
    groups = [g for g in a.groups.split(",") if g]
    if groups:
        sel += [k for k, v in V.items() if v.get("group") in groups and k not in sel]
    if not sel:
        sel = list(V)
    missing = [s for s in sel if s not in V]
    if missing:
        raise SystemExit("unknown views: %s" % missing)
    blend = os.path.abspath(a.blend)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    digest = sha256(blend)
    meta_p = os.path.join(out, "render_meta.json")
    meta = {}
    if os.path.exists(meta_p):
        with open(meta_p, "r", encoding="utf-8") as f:
            meta = json.load(f)
    if meta.get("asset_sha256") != digest:
        meta = {"views": {}}
    meta.update({"asset_path": blend, "asset_sha256": digest, "renderer": "Cycles CPU",
                 "blender": bpy.app.version_string, "lighting": LIGHTING,
                 "script": "audit/knoy_hall/second_pass/tools/render_knoy_extra.py",
                 "viewfile": os.path.basename(a.viewfile),
                 "cut_rule": "cut [n, p] removes points with (x - p).n > 0, asset-local frame"})
    meta.setdefault("views", {})

    def render(sc, name, v, stats):
        rx, ry = set_view(sc, v, a, d)
        ext = set_format(sc, a.format)
        path = os.path.join(out, name + ext)
        sc.render.filepath = path
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        dt = time.time() - t0
        rec = {k: v[k] for k in ("group", "loc", "target", "rot", "lens", "ortho", "aspect", "cuts",
                                 "hide", "ref", "note", "shift_x", "shift_y", "clip_start") if k in v}
        rec.update({"file": os.path.basename(path), "res": [rx, ry], "samples": sc.cycles.samples,
                    "exposure": sc.view_settings.exposure, "seconds": round(dt, 1)})
        if stats is not None:
            rec["cut_stats"] = stats
        meta["views"][name] = rec
        with open(meta_p, "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=1)
        print("rendered", name, rx, ry, round(dt, 1), "s", stats if stats else "")

    plain = [s for s in sel if not V[s].get("cuts") and not V[s].get("hide")]
    cut = [s for s in sel if s not in plain]
    if plain:
        sc, objs, mn, mx = open_session(blend, a.collection)
        print("session bounds", tuple(round(x, 3) for x in mn), tuple(round(x, 3) for x in mx), len(objs))
        for s in plain:
            render(sc, s, V[s], None)
    for s in cut:
        sc, objs, mn, mx = open_session(blend, a.collection)
        st = apply_cuts(sc, V[s].get("cuts", []), V[s].get("hide", []))
        render(sc, s, V[s], st)
    print("RENDER_KNOY_EXTRA DONE", len(sel), "views ->", out)


if __name__ == "__main__":
    main()
