"""potter_engineering second pass: detail renders for review evidence.

Groups: sections (true cuts), plans (cuts above each level), interiors (cameras in signature spaces),
glazing/entrance close-ups (exterior, ground at real grade z=0) and matched reference cameras (viewpoint_log.json).
Cycles CPU, same world/sun as scripts/second_pass/sp_render.py. Cuts are made with bmesh bisect on in-memory
single-user mesh copies. The asset is NEVER saved.

Usage (run_blender):  -- <asset.blend> --python render_details.py -- <out_dir> [--groups g1,g2] [--views v1,v2]
                       [--res 1100] [--samples 20] [--viewpoints <viewpoint_log.json>]
"""
import argparse
import hashlib
import json
from pathlib import Path
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

COLL = "Asset_potter_engineering"
Z1, Z2, Z3, ZB, ZM = 0.61, 4.88, 9.14, -4.06, -1.72

SECTIONS = {
    # cut axis, cut value, keep side (+1 keeps the greater side), camera location, look direction, ortho scale
    "section_y46p5_look_north": ("y", 46.5, +1, (29.6, -45.0, 6.0), (0, 1, 0), 70.0),
    "section_y27_look_north": ("y", 27.0, +1, (29.6, -45.0, 6.0), (0, 1, 0), 70.0),
    "section_x13_look_east": ("x", 13.0, +1, (-40.0, 25.6, 6.0), (1, 0, 0), 72.0),
    "section_x49_look_east": ("x", 49.0, +1, (-40.0, 25.6, 6.0), (1, 0, 0), 72.0),
}
PLANS = {  # r02: no basement/mezzanine cut (below grade, documented not modelled)
    "plan_F1_cut_2p0": Z1 + 1.4,
    "plan_F2_cut_6p3": Z2 + 1.4,
    "plan_F3_cut_10p6": Z3 + 1.45,
}
INTERIORS = {  # loc, target, lens (mm)
    "int_ksfu_room234_F2": ((42.0, 47.0, Z2 + 1.6), (31.6, 47.0, Z2 + 1.1), 16),
    "int_malott_commons_F1": ((48.9, 3.4, Z1 + 1.6), (55.2, 12.6, Z1 + 1.0), 16),  # r03: 1H01 -> open room 102
    "int_room141_potr_lab_F1": ((25.5, 24.2, Z1 + 1.75), (12.5, 33.0, Z1 + 0.84), 18),  # r03: SE part -> NW arena
    "int_room141_pool_arena_F1": ((16.6, 29.9, Z1 + 1.7), (10.8, 33.4, Z1 + 0.95), 16),  # r03: pool + arena, RA10 c
    "int_corridor_F1_east": ((49.6, 17.8, Z1 + 1.65), (49.6, 40.0, Z1 + 1.3), 20),  # r03c: corridor x 48.35-50.95
    "int_corridor_F1_north": ((47.2, 40.3, Z1 + 1.65), (19.0, 40.3, Z1 + 1.3), 20),  # r03c: corridor y 39.0-41.65
    "int_tower_SE_stair": ((51.2, 1.9, Z1 + 1.6), (51.2, -2.5, Z1 + 3.2), 14, 3.0),  # optional 4th item: exposure
    "int_tower_NE_stair": ((49.47, 52.66, Z1 + 1.52), (49.35, 55.88, Z1 + 1.73), 15, 2.40),
    "int_penthouse_4S04": ((20.70, 35.65, 14.98), (16.25, 33.9, 13.2), 18, 2.7),
    "int_room337_waffle": ((22.65, 27.6, Z3 + 1.44), (29.9, 31.8, Z3 + 1.45), 17, 2.5),
    "int_room254_waffle": ((35.82, 27.75, Z2 + 1.53), (34.2, 31.4, Z2 + 1.77), 16, 2.35),
    "int_room256_waffle": ((22.15, 27.8, Z2 + 1.45), (29.9, 31.8, Z2 + 1.65), 16, 2.35),
    "int_area160_workshop_F1": ((45.5, 3.6, Z1 + 1.65), (27.0, 9.5, Z1 + 1.0), 16),
    "int_room205_vignette_F2": ((47.5, 11.4, Z2 + 1.7), (41.0, 7.5, Z2 + 0.6), 16),
}
GLAZING = {  # loc, target, lens (mm)
    "glz_south_storefront": ((33.5, -5.0, 1.7), (36.5, 2.15, 2.4), 24),
    "glz_east_upper_rows": ((66.5, 21.0, 1.7), (58.3, 27.0, 7.5), 28),
    "glz_north_upper_rows": ((35.5, 61.5, 1.7), (37.0, 51.75, 7.5), 24),
    "glz_west_room141": ((5.6, 26.0, 2.25), (8.7, 28.0, 1.75), 20),  # standing on the plaza deck (top +0.6)
    "ent_NE_entrance": ((61.0, 60.5, 1.7), (55.5, 51.2, 2.6), 24),
    "ent_SE_entrance": ((63.2, -12.4, 1.75), (53.7, -1.0, 4.3), 23),
    "ent_South_Ramp": ((26.41, -8.08, 1.58), (30.4, -6.15, 0.45), 23),
    "ent_South_Ramp_Upper_Landing": ((34.55, -5.41, 2.01), (28.3, -6.40, 0.33), 22),
    "ent_South_Ramp_Approach_Overview": ((26.15, -10.6, 2.1), (30.5, -5.9, 0.3), 28),
    "nw_dock_approach": ((7.5, 52.8, 1.7), (12.8, 43.1, 2.45), 23),
    "north_archives_166": ((61.5, 74.7, 1.68), (49.9, 53.6, 6.0), 25),
    "south_terrace_panels": ((25.9, -7.9, 2.5), (37.8, 2.15, 6.8), 21),
    "north_panels_registration": ((31.7, 69.5, 2.5), (34.1, 51.7, 8.1), 22),
    "southeast_dscf1157": ((69.4, -17.5, 1.65), (57.1, -1.7, 6.0), 24),
}


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--groups", default="sections,plans,interiors,glazing,matched")
    ap.add_argument("--views", default="")
    ap.add_argument("--res", type=int, default=1100)
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--viewpoints", default="")
    ap.add_argument("--int-exposure", type=float, default=2.0)
    return ap.parse_args(argv)


def setup(samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    w = bpy.data.worlds.new("SPD_World")
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.62, 0.72, 0.85, 1)
    bg.inputs[1].default_value = 0.6
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w
    sd = bpy.data.lights.new("SPD_Sun", "SUN")
    sd.energy = 2.6
    sd.angle = math.radians(2)
    sun = bpy.data.objects.new("SPD_Sun", sd)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), 0, math.radians(35))
    return sc


def add_ground(sc):
    me = bpy.data.meshes.new("SPD_Ground")
    s = 400.0
    me.from_pydata([(-s, -s, -0.02), (s, -s, -0.02), (s, s, -0.02), (-s, s, -0.02)], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("SPD_GroundMat")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.33, 0.3, 1)
    me.materials.append(m)
    g = bpy.data.objects.new("SPD_Ground", me)
    sc.collection.objects.link(g)
    return g


def mesh_objects(sc):
    return [o for o in sc.objects if o.type == "MESH"]


def world_bb(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return [min(p[i] for p in pts) for i in range(3)], [max(p[i] for p in pts) for i in range(3)]


def cut(sc, axis, value, keep):
    """Remove all geometry on the non-kept side of the plane <axis> = value (keep=+1 keeps the greater side)."""
    ai = "xyz".index(axis)
    n_w = Vector((0, 0, 0))
    n_w[ai] = 1.0 if keep > 0 else -1.0
    p_w = Vector((0, 0, 0))
    p_w[ai] = value
    for o in mesh_objects(sc):
        if o.hide_render:
            continue
        mn, mx = world_bb(o)
        if (keep > 0 and mx[ai] <= value) or (keep < 0 and mn[ai] >= value):
            o.hide_render = True
            continue
        if (keep > 0 and mn[ai] >= value) or (keep < 0 and mx[ai] <= value):
            continue
        o.data = o.data.copy()
        mw = o.matrix_world
        co = mw.inverted() @ p_w
        no = (mw.to_3x3().transposed() @ n_w).normalized()
        bm = bmesh.new()
        bm.from_mesh(o.data)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=co, plane_no=no, clear_inner=True)
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()


def camera(sc, loc, target=None, direction=None, lens=35, ortho=None, vfov=None, hfov=None):
    for o in list(bpy.data.objects):
        if o.name.startswith("SPD_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("SPD_Cam")
    cd.clip_start = 0.05
    cd.clip_end = 5000
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    elif vfov:
        cd.sensor_fit = "VERTICAL"
        cd.angle_y = math.radians(vfov)
    elif hfov:
        cd.sensor_fit = "HORIZONTAL"
        cd.angle_x = math.radians(hfov)
    else:
        cd.lens = lens
    c = bpy.data.objects.new("SPD_Cam", cd)
    sc.collection.objects.link(c)
    c.location = loc
    d = Vector(direction) if direction is not None else Vector(target) - Vector(loc)
    up = "Y" if abs(d.normalized().z) < 0.99 else "Y"
    c.rotation_euler = d.to_track_quat("-Z", up).to_euler()
    sc.camera = c
    return c


def render(sc, out, name, rx, ry, exposure, meta, info):
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.view_settings.exposure = exposure
    sc.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
    c = sc.camera
    meta["views"][name] = dict(info, res=[rx, ry], exposure=exposure, cam_loc=[round(v, 3) for v in c.location],
                               cam_rot_deg=[round(math.degrees(v), 2) for v in c.rotation_euler],
                               lens_mm=round(c.data.lens, 2), type=c.data.type,
                               ortho_scale=c.data.ortho_scale if c.data.type == "ORTHO" else None)
    print("rendered", name, flush=True)


def reopen(asset, samples):
    bpy.ops.wm.open_mainfile(filepath=asset)
    sc = setup(samples)
    add_ground(sc)
    return sc


def main():
    a = parse()
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    groups = set(a.groups.split(","))
    only = set(v for v in a.views.split(",") if v)
    asset = bpy.data.filepath
    sc = setup(a.samples)
    meta = {"asset": asset, "asset_sha256": hashlib.sha256(Path(asset).read_bytes()).hexdigest(), "engine": "CYCLES CPU", "samples": a.samples, "denoiser": "OpenImageDenoise",
            "world": "uniform sky 0.6 + sun 2.6 (as sp_render), Standard view", "ground": "plane at z=-0.02 (real grade)",
            "never_saved": True, "views": {}}
    R = a.res

    def want(n):
        return (not only) or (n in only)

    ground = add_ground(sc)
    if "interiors" in groups:
        for n, spec in INTERIORS.items():
            if want(n):
                loc, tgt, lens = spec[:3]
                # below-grade cameras (basement/mezzanine): the review ground plane at z=-0.02 would cut the room
                # and block its ceiling lights, so it is hidden for those views only
                ground.hide_render = loc[2] < Z1
                camera(sc, loc, tgt, lens=lens)
                render(sc, out, n, R, int(R * 0.62), spec[3] if len(spec) > 3 else a.int_exposure, meta,
                       {"group": "interior", "target": tgt, "ground_plane_hidden": ground.hide_render})
        ground.hide_render = False
    if "glazing" in groups:
        for n, (loc, tgt, lens) in GLAZING.items():
            if want(n):
                camera(sc, loc, tgt, lens=lens)
                render(sc, out, n, R, int(R * 0.62), -0.4, meta, {"group": "glazing/entrance", "target": tgt})
    if "matched" in groups and a.viewpoints:
        vps = json.load(open(a.viewpoints, encoding="utf-8"))["viewpoints"]
        for v in vps:
            vp = v.get("viewpoint") or {}
            if not vp.get("local_xy_m") or vp.get("heading_deg") is None:
                continue
            n = "match_" + v["id"]
            if not want(n):
                continue
            x, y = vp["local_xy_m"]
            h = math.radians(vp["heading_deg"])
            p = math.radians(vp.get("pitch_deg", 3.0))
            d = (math.sin(h), math.cos(h), math.tan(p))
            sv = v["id"].startswith("sv_")
            vf = vp.get("vertical_fov_deg") or (75.0 if sv else None)
            camera(sc, (x, y, vp.get("eye_height_m", 1.6)), direction=d, vfov=vf, hfov=None if vf else 62.0)
            rx, ry = (R, round(R * 720 / 1280)) if sv else (R, round(R * 800 / 1200))
            render(sc, out, n, rx, ry, -0.4, meta, {"group": "matched", "viewpoint": vp,
                                                   "fov_note": ("vertical %s deg" % vf) if vf else "horizontal 62 deg (estimate)"})
    if "plans" in groups:
        todo = [(n, zc) for n, zc in sorted(PLANS.items(), key=lambda kv: -kv[1]) if want(n)]
        for n, zc in todo:  # descending cuts on the same scene: each cut only removes more
            cut(sc, "z", zc, -1)
            camera(sc, (29.6, 25.65, 80.0), direction=(0, 0.0001, -1), ortho=72.0)
            render(sc, out, n, R, R, -0.4, meta, {"group": "plan", "cut_z": zc,
                                                 "note": "everything above z=%.2f removed (in memory)" % zc})
    if "sections" in groups:
        for n, (ax, val, keep, loc, d, osc) in SECTIONS.items():
            if not want(n):
                continue
            sc = reopen(asset, a.samples)
            cut(sc, ax, val, keep)
            camera(sc, loc, direction=d, ortho=osc)
            render(sc, out, n, int(R * 1.27), int(R * 0.635), -0.4, meta,
                   {"group": "section", "cut": "%s=%.2f" % (ax, val), "note": "geometry on the camera side removed (in memory)"})
    mp = os.path.join(out, "render_meta.json")
    prev = {}
    if os.path.exists(mp):
        try:
            prev = json.load(open(mp, encoding="utf-8")).get("views", {})
        except Exception:
            prev = {}
    prev.update(meta["views"])
    meta["views"] = prev
    json.dump(meta, open(mp, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
