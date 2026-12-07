"""Lambertus Hall second pass: extra review renders (Cycles CPU only; never saves any .blend).

Close-ups, glazing close-ups, interior views, matched reference cameras and cutaways (x, y, z).
Lighting matches scripts/second_pass/sp_render.py (sky 0.6, sun 2.6 at 50/0/35 deg, Standard,
exposure -0.4); interior views use a higher exposure, recorded per view in render_meta.json.

Run from the working-copy root with the asset opened first (absolute paths only):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building lambertus_hall -- <ABS asset.blend> \
      --python audit/lambertus_hall/second_pass/tools/render_extra.py -- --out <ABS dir> \
      [--groups closeups,glazing,interior,matched,cutaways] [--only a,b] [--res 1100] [--samples 20]
Cutaways bisect the meshes of an in-memory copy and reload the file afterwards; nothing is saved.
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
from mathutils import Vector, Matrix

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def opt(name, default):
    return ARGV[ARGV.index(name) + 1] if name in ARGV else default


OUT = os.path.abspath(opt("--out", ""))
GROUPS = opt("--groups", "closeups,glazing,interior,matched,cutaways").split(",")
ONLY = [s for s in opt("--only", "").split(",") if s]
RES = int(opt("--res", "1100"))
SAMPLES = int(opt("--samples", "20"))
COLL = "Asset_lambertus_hall"
ASSET = bpy.data.filepath
assert os.path.isabs(OUT) and OUT, "--out must be an absolute directory"

LV = [0.0, 4.4, 8.4, 12.4, 16.2]
E = 1.6  # eye height


def hd(x, y, z, h, dist=30.0, dz=0.0):
    """target from a heading in degrees clockwise from north"""
    return (x + math.sin(math.radians(h)) * dist, y + math.cos(math.radians(h)) * dist, z + dz)


# name: (loc, target, lens, exposure)   (asset frame: +X east, +Y north, metres)
VIEWS = {
    "closeups": {
        "cu_west_S_letters": ((-20.0, -31.0, 2.0), (-4.3, -27.0, 6.5), 30, -0.4),
        "cu_west_M": ((-27.0, -1.0, 2.0), (-4.3, -1.0, 9.0), 26, -0.4),
        "cu_west_N": ((-24.0, 22.0, 2.0), (-4.3, 23.0, 9.0), 26, -0.4),
        "cu_nw_projection": ((-16.0, 47.0, 2.0), (1.5, 33.0, 5.5), 28, -0.4),
        "cu_north": ((10.0, 60.0, 2.5), (8.0, 34.0, 9.5), 26, -0.4),
        "cu_east_canopy": ((37.0, -9.0, 2.0), (22.0, 0.0, 3.5), 30, -0.4),
        "cu_east_notch_S": ((33.0, -12.5, 3.0), (20.5, -12.5, 9.0), 28, -0.4),
        "cu_east_N_stair": ((35.0, 36.0, 3.0), (20.5, 29.0, 9.5), 28, -0.4),
        "cu_south_hinge": ((6.0, -62.0, 3.0), (9.0, -34.0, 9.0), 30, -0.4),
        "cu_roof_sw": ((-38.0, -72.0, 58.0), (9.0, 0.0, 17.0), 35, -0.4),
        "cu_roof_ne": ((52.0, 62.0, 52.0), (9.0, 0.0, 17.0), 35, -0.4),
    },
    "glazing": {
        "gl_west_M_bay": ((-11.0, -2.5, 5.0), (-3.5, 0.5, 6.0), 26, -0.4),
        "gl_west_S_bay": ((-11.0, -24.0, 4.0), (-3.5, -21.5, 6.5), 26, -0.4),
        "gl_west_L5_ribbon": ((-13.0, 1.0, 15.0), (-4.0, 0.0, 17.8), 30, -0.4),
        "gl_east_windows": ((29.0, 13.0, 7.0), (21.0, 11.0, 7.5), 30, -0.4),
        "gl_north_slot": ((14.5, 45.0, 3.0), (14.0, 35.0, 9.0), 28, -0.4),
    },
    "interior": {
        "int_highbay_south_end": ((2.0, -27.0, 1.6), (4.0, 5.0, 4.5), 16, 0.4),
        "int_highbay_catwalk": ((9.7, 25.5, 6.0), (5.5, -10.0, 3.0), 16, 0.4),
        "int_l1_corridor_glass": ((15.0, 5.0, 1.6), (5.0, 3.0, 2.2), 16, 0.4),
        "int_l1_nw_lounge": ((9.0, 27.2, 1.6), (-3.0, 33.0, 1.8), 16, 0.4),
        "int_l1_east_shop": ((17.2, -9.2, 1.6), (21.0, -4.2, 1.4), 16, 0.4),
        "int_l2_corridor": ((15.2, -24.0, 6.0), (15.2, 20.0, 5.7), 18, 0.4),
        "int_l2_office": ((13.4, 1.6, 6.0), (10.5, 4.5, 5.2), 16, 0.4),
        "int_l2_meeting": ((12.1, 28.0, 6.0), (8.0, 32.2, 5.1), 16, 0.4),
        "int_l3_classroom": ((9.3, -16.0, 10.0), (-3.0, -31.0, 9.0), 16, 0.4),
        "int_l3_lounge_north": ((15.8, 28.2, 10.0), (10.4, 32.2, 9.2), 16, 0.4),
        "int_l4_conference": ((9.4, 22.0, 14.0), (1.6, 25.9, 13.1), 16, 0.4),
        "int_l4_corridor": ((9.6, 26.95, 14.0), (-4.0, 26.95, 13.7), 18, 0.4),
        "int_l5_nuclear_lab": ((9.3, 14.7, 17.8), (-3.4, 20.2, 17.0), 16, 0.4),
        "int_l5_study_benches": ((14.6, -32.5, 17.8), (11.5, -4.0, 17.2), 18, 0.4),
        "int_ne_stair": ((19.6, 26.3, 10.3), (17.2, 30.6, 7.0), 16, 0.4),
    },
    "matched": {
        "m_purdue_dedication_2023": ((-28.0, -58.0, 1.5), hd(-28.0, -58.0, 1.5, 30, 30, 5.5), 16, -0.4),
        "m_ennead_ext_0007": ((-50.0, -45.0, 1.6), hd(-50.0, -45.0, 1.6, 80, 30, 3.0), 28, -0.4),
        "m_bsa_n266": ((4.0, -26.0, 1.6), hd(4.0, -26.0, 1.6, 0, 30, 2.5), 16, 0.4),
        "m_ennead_6866": ((9.7, 24.0, 6.0), hd(9.7, 24.0, 6.0, 186, 30, -2.5), 16, 0.4),
        "m_bsa_n248": ((10.2, -10.0, 6.2), hd(10.2, -10.0, 6.2, 350, 30, -2.0), 16, 0.4),
        "m_ennead_int0028": ((15.0, 5.0, 1.6), hd(15.0, 5.0, 1.6, 270, 30, 0.5), 18, 0.4),
    },
}

# cutaways: name: (plane_co, plane_normal (side removed), camera loc, target, lens or None, ortho, rotz)
CUTS = {
    "cut_y0_section": ((0, 0.0, 0), (0, -1, 0), (8.5, -60.0, 10.5), (8.5, 0.0, 10.5), None, 34.0, None),
    "cut_y29_section": ((0, 29.0, 0), (0, -1, 0), (8.5, -40.0, 10.5), (8.5, 29.0, 10.5), None, 34.0, None),
    "cut_x14_section": ((14.4, 0, 0), (1, 0, 0), (70.0, 0.0, 10.5), (0.0, 0.0, 10.5), None, 74.0, None),
    "cut_x14_oblique": ((14.4, 0, 0), (1, 0, 0), (52.0, -38.0, 26.0), (6.0, 0.0, 6.0), 30, None, None),
}
for i, z in enumerate(LV):
    CUTS["cut_z_L%d_plan" % (i + 1)] = ((0, 0, z + 1.75), (0, 0, 1), (8.6, 0.6, 120.0), None, None, 74.0, math.pi / 2)
CUTS["cut_z_L3_oblique"] = ((0, 0, 10.15), (0, 0, 1), (-32.0, -52.0, 46.0), (8.0, 0.0, 6.0), 30, None, None)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def setup():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.render.resolution_x = RES
    sc.render.resolution_y = int(RES * 0.62)
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    w = bpy.data.worlds.new("RX_World")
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
    sd = bpy.data.lights.new("RX_Sun", "SUN")
    sd.energy = 2.6
    sd.angle = math.radians(2)
    sun = bpy.data.objects.new("RX_Sun", sd)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), 0, math.radians(35))
    me = bpy.data.meshes.new("RX_Ground")
    s = 400.0
    me.from_pydata([(-s, -s, -0.02), (s, -s, -0.02), (s, s, -0.02), (-s, s, -0.02)], [], [(0, 1, 2, 3)])
    gm = bpy.data.materials.new("RX_GroundMat")
    gm.diffuse_color = (0.32, 0.33, 0.30, 1)
    gm.use_nodes = True
    bsdf = [n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]
    bsdf.inputs["Base Color"].default_value = (0.32, 0.33, 0.30, 1)
    me.materials.append(gm)
    g = bpy.data.objects.new("RX_Ground", me)
    sc.collection.objects.link(g)
    return sc


def camera(sc, loc, target, lens=None, ortho=None, rotz=None):
    cd = bpy.data.cameras.new("RX_Cam")
    cd.clip_start = 0.05
    cd.clip_end = 2000
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    else:
        cd.lens = lens
    c = bpy.data.objects.new("RX_Cam", cd)
    sc.collection.objects.link(c)
    c.location = loc
    if target is None:
        c.rotation_euler = (0.0, 0.0, rotz or 0.0)
    else:
        c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    return c


def render(sc, group, name):
    d = os.path.join(OUT, group)
    os.makedirs(d, exist_ok=True)
    sc.render.filepath = os.path.join(d, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RX rendered", group, name, flush=True)


def clear_cams():
    for o in list(bpy.data.objects):
        if o.name.startswith("RX_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)


def cut(co, no):
    """bisect unique meshes at the plane (removing the +normal side); hide shared-mesh instances there"""
    co, no = Vector(co), Vector(no).normalized()
    col = bpy.data.collections[COLL]
    hidden = 0
    for ob in col.all_objects:
        if ob.type != "MESH":
            continue
        if ob.data.users > 1:
            c = ob.matrix_world @ (sum((Vector(b) for b in ob.bound_box), Vector()) / 8.0)
            if (c - co).dot(no) > 0:
                ob.hide_render = True
                hidden += 1
            continue
        mi = ob.matrix_world.inverted()
        lco = mi @ co
        lno = ob.matrix_world.to_3x3().transposed() @ no   # plane normal into object space (A^T n)
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=lco, plane_no=lno, clear_outer=True)
        bm.to_mesh(ob.data)
        bm.free()
    return hidden


def main():
    meta_p = os.path.join(OUT, "render_meta.json")
    meta = json.load(open(meta_p)) if os.path.exists(meta_p) else {}
    meta.update({"asset": ASSET, "asset_sha256": sha256(ASSET), "engine": "CYCLES CPU", "samples": SAMPLES,
                 "res": [RES, int(RES * 0.62)], "world": "uniform sky (0.62,0.72,0.85) x0.6 + sun 2.6 @ rot (50,0,35) deg, Standard view",
                 "frame": "asset local frame, metres, +X east, +Y north", "script": "audit/lambertus_hall/second_pass/tools/render_extra.py"})
    views = meta.setdefault("views", {})
    sc = setup()
    for g in ("closeups", "glazing", "interior", "matched"):
        if g not in GROUPS:
            continue
        for name, (loc, tgt, lens, ex) in VIEWS[g].items():
            if ONLY and name not in ONLY:
                continue
            clear_cams()
            sc.view_settings.exposure = ex
            camera(sc, loc, tgt, lens)
            render(sc, g, name)
            views[name] = {"group": g, "loc": list(loc), "target": list(tgt), "lens_mm": lens, "exposure": ex}
    if "cutaways" in GROUPS:
        for name, (co, no, loc, tgt, lens, ortho, rotz) in CUTS.items():
            if ONLY and name not in ONLY:
                continue
            bpy.ops.wm.open_mainfile(filepath=ASSET)
            sc = setup()
            sc.view_settings.exposure = -0.1
            hidden = cut(co, no)
            camera(sc, loc, tgt, lens, ortho, rotz)
            render(sc, "cutaways", name)
            views[name] = {"group": "cutaways", "plane_co": list(co), "plane_normal_removed_side": list(no), "loc": list(loc),
                           "target": list(tgt) if tgt else None, "lens_mm": lens, "ortho_scale": ortho, "rot_z": rotz,
                           "exposure": -0.1, "instances_hidden": hidden,
                           "method": "in-memory bmesh bisect of unique meshes; shared furniture meshes beyond the plane hidden; file reloaded, never saved"}
    json.dump(meta, open(meta_p, "w"), indent=1)
    print("RX done", len(views), flush=True)


main()
