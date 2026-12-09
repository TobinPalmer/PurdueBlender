"""Lambertus Hall second pass: extra review renders (Cycles CPU only; never saves any .blend).

Groups: closeups, glazing, interior, matched, cutaways (x, y, z), plus 'probe' (no render: ray-casts every
camera and the CANDIDATES to find cameras that sit inside solids or face a nearby blocker).
Lighting matches scripts/second_pass/sp_render.py (sky 0.6, sun 2.6 at 50/0/35 deg, Standard, exposure -0.4);
interior views use a higher exposure, recorded per view in render_meta.json.

Run from the working-copy root with the asset opened first (absolute paths only):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building lambertus_hall -- <ABS asset.blend> \
      --python audit/lambertus_hall/second_pass/tools/render_extra.py -- --out <ABS dir> \
      [--groups closeups,glazing,interior,matched,cutaways,probe] [--only a,b] [--res 1100] [--samples 20]
Cutaways hide every object on the removed side and replace straddling meshes with temporary object copies that
carry a bisected copy of the mesh; after the render the copies are deleted and the originals unhidden (no file
reload: reloading inside a running script crashes Blender 5.2 here). Object extents come from the mesh vertices,
not bound_box, which goes stale after a data swap (that left the r01-test x14 oblique and L2/L4 plans uncut).
Nothing is saved.
"""
import bpy
import bmesh
import hashlib
import json
import math
import os
import sys
import time
from mathutils import Vector

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def opt(name, default):
    return ARGV[ARGV.index(name) + 1] if name in ARGV else default


OUT = os.path.abspath(opt("--out", ""))
GROUPS = opt("--groups", "closeups,glazing,interior,matched,cutaways").split(",")
ONLY = [s for s in opt("--only", "").split(",") if s]
RES = int(opt("--res", "1100"))
SAMPLES = int(opt("--samples", "20"))
# re-runs: keep PNGs written after this epoch time (seconds) and record them with the settings of the run that
# made them (--prior-res / --prior-samples); --reverse renders the list backwards (cutaways first) so a re-run can
# overlap a still-running first run without duplicating it; --clean removes sp_render's SP_* objects first (for a
# chained job that runs this script after sp_render.py in the same Blender process).
SKIP_AFTER = float(opt("--skip-existing-after", "0"))
PRIOR_RES = int(opt("--prior-res", "0"))
PRIOR_SAMPLES = int(opt("--prior-samples", "0"))
REVERSE = "--reverse" in ARGV
CLEAN = "--clean" in ARGV
COLL = "Asset_lambertus_hall"
ASSET = bpy.data.filepath
assert os.path.isabs(OUT) and OUT, "--out must be an absolute directory"

LV = [0.0, 4.4, 8.4, 12.4, 16.2]


def hd(x, y, z, h, dist=30.0, dz=0.0):
    """target from a heading in degrees clockwise from north"""
    return (x + math.sin(math.radians(h)) * dist, y + math.cos(math.radians(h)) * dist, z + dz)


def hp(x, y, z, h, pitch):
    """target from heading and pitch (degrees, + = up)"""
    c = math.cos(math.radians(pitch))
    return (x + math.sin(math.radians(h)) * c * 30, y + math.cos(math.radians(h)) * c * 30, z + math.sin(math.radians(pitch)) * 30)


# name: (loc, target, lens, exposure[, extras])   (asset frame: +X east, +Y north, metres)
# extras: aspect (h/w), shift_y (lens shift, fraction of the larger side)
VIEWS = {
    "closeups": {
        "cu_west_S_letters": ((-20.0, -31.0, 2.0), (-4.3, -27.0, 6.5), 30, -0.4),
        "cu_west_M": ((-27.0, -1.0, 2.0), (-4.3, -1.0, 9.0), 26, -0.4),
        "cu_west_N": ((-24.0, 22.0, 2.0), (-4.3, 23.0, 9.0), 26, -0.4),
        "cu_nw_projection": ((-16.0, 47.0, 2.0), (1.5, 33.0, 5.5), 28, -0.4),
        "cu_north": ((10.0, 60.0, 2.5), (8.0, 34.0, 9.5), 26, -0.4),
        "cu_east_canopy": ((37.0, -9.0, 2.0), (22.0, 0.0, 3.5), 30, -0.4),
        "cu_east_notch_S": ((33.0, -12.5, 3.0), (20.5, -12.5, 9.0), 28, -0.4),
        "cu_east_notch_N": ((33.0, 11.4, 3.0), (20.5, 11.4, 9.0), 28, -0.4),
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
        "int_highbay_south_end": ((-3.0, -26.6, 2.2), (9.0, 2.0, 5.5), 16, 1.8),
        "int_highbay_ceiling": ((1.0, -12.0, 1.7), (6.0, 0.0, 7.6), 16, 1.8),
    "cu_catwalk_grating": ((8.4, -3.0, 6.2), (9.8, 1.5, 4.4), 24, 1.8),
    "int_highbay_catwalk": ((9.7, 25.5, 6.0), (5.5, -10.0, 3.0), 16, 1.8),
        "int_l1_corridor_glass": ((15.0, -1.5, 1.6), (5.0, -3.5, 2.2), 16, 1.8),
        "int_l1_nw_lounge": ((2.0, 27.0, 1.6), (-3.0, 32.0, 2.5), 16, 1.8),
        # r03: north lobby from its NW corner: benches, passage rail, maple slat wall and slatted soffit under the box
        "int_l1_north_lobby": ((0.5, 31.6, 1.6), (10.0, 26.8, 2.1), 16, 1.8),
        "int_l1_east_shop": ((17.05, 1.9, 1.7), (21.0, -6.0, 1.2), 16, 1.8),
        "int_l2_corridor": ((15.2, -24.0, 6.0), (15.2, 20.0, 5.7), 18, 1.8),
        "int_l2_office": ((13.4, 1.6, 6.0), (10.5, 4.5, 5.2), 16, 1.8),
        # r03: inside the L2 maple box (x 8.22-11.30) looking NW at the storefront over the lobby void
        "int_l2_meeting": ((11.05, 26.95, 6.0), (8.0, 31.6, 5.2), 16, 1.8),
        "int_l3_classroom": ((9.3, -16.0, 10.0), (-3.0, -31.0, 9.0), 16, 1.8),
        "int_l3_lounge_strip": ((15.6, 15.2, 10.0), (11.0, 30.0, 9.0), 16, 1.8),
        "int_l4_conference": ((14.3, 20.8, 14.0), (6.5, 27.0, 13.1), 16, 1.8),
        "int_l4_corridor": ((14.2, 28.5, 14.0), (-4.0, 28.5, 13.7), 18, 1.8),
        "int_l4_open_office": ((10.5, 2.8, 14.0), (0.0, 19.0, 13.2), 16, 1.8),
        "int_l5_nuclear_lab": ((9.0, 23.25, 18.6), (-3.0, 23.25, 16.6), 16, 1.8),
        "int_l5_corridor": ((15.0, -32.5, 17.8), (14.0, 20.0, 17.2), 18, 1.8),
        "int_ne_stair": ((17.4, 26.6, 10.0), (19.3, 30.4, 6.5), 16, 1.8),
        # r03: the L1 notch alcoves open to the corridor (the L2 corridor wall is solid, so the old L2 overlook is gone)
        "int_l1_alcove_N_open": ((15.0, 11.4, 1.6), (18.7, 12.6, 2.9), 16, 1.8),
        "int_l1_alcove_S": ((17.5, -10.0, 1.45), hd(17.5, -10.0, 1.45, 192, 30, 0.0), 16, 1.8, {"aspect": 1.4989, "shift_y": 0.14}),
    },
    "matched": {
        "m_purdue_dedication_2023": ((-27.0, -61.0, 1.5), hp(-27.0, -61.0, 1.5, 60, 24), 15, -0.4, {"aspect": 0.5625}),
        "m_ennead_ext_0007": ((-48.0, -46.5, 1.6), hd(-48.0, -46.5, 1.6, 90, 30, 0.0), 29, -0.4, {"aspect": 0.7495, "shift_y": 0.23}),
        "m_bsa_n266": ((4.0, -26.0, 1.6), hd(4.0, -26.0, 1.6, 0, 30, 2.5), 16, 1.8),
        "m_ennead_6866": ((9.7, 24.0, 6.0), hd(9.7, 24.0, 6.0, 186, 30, -2.5), 16, 1.8),
        "m_bsa_n248": ((10.2, -10.0, 6.2), hd(10.2, -10.0, 6.2, 350, 30, -2.0), 16, 1.8),
        # r03: research ANSWER 10/11 viewpoint: north lobby at (6.25, 31.8), eye 1.48, looking south through the glass
        "m_ennead_int0028": ((6.25, 31.8, 1.48), hd(6.25, 31.8, 1.48, 180, 30, 0.0), 22.5, 1.8, {"aspect": 0.6664, "shift_y": 0.086}),
        "m_bsa_n292": ((17.3, 11.2, 1.45), hd(17.3, 11.2, 1.45, 15, 30, 0.0), 16, 2.4, {"aspect": 1.4989, "shift_y": 0.14}),
        "m_ennead_dsc6339": ((7.0, -6.0, 13.9), hd(7.0, -6.0, 13.9, 248, 30, -1.0), 22, 1.8, {"aspect": 0.6414}),
    },
}

# probe-only candidate cameras (never rendered): name: (loc, target, lens)
CANDIDATES = {
    "hb_old": ((2.0, -27.0, 1.6), (4.0, 5.0, 4.5), 16), "hb_b": ((4.0, -25.0, 1.6), (4.0, 10.0, 4.0), 16),
    "hb_c": ((8.5, -26.0, 1.6), (0.0, 5.0, 5.0), 16),
    "nwl_old": ((9.0, 27.2, 1.6), (-3.0, 33.0, 1.8), 16), "nwl_b": ((-3.2, 26.8, 1.6), (2.5, 32.0, 2.2), 16),
    "nwl_c": ((0.0, 31.8, 1.6), (0.0, 26.5, 2.0), 16), "nwl_d": ((6.0, 28.5, 1.6), (-3.0, 31.0, 2.0), 16),
    "nuc_old": ((9.3, 14.7, 17.8), (-3.4, 20.2, 17.0), 16), "nuc_b": ((8.0, 31.6, 17.8), (-3.0, 15.5, 17.0), 16),
    "nuc_c": ((-3.0, 15.0, 17.8), (8.0, 31.0, 17.0), 16),
    "ne_old": ((19.6, 26.3, 10.3), (17.2, 30.6, 7.0), 16), "ne_a": ((18.35, 25.6, 14.0), (18.35, 30.0, 9.5), 16),
    "ne_c": ((19.3, 30.4, 11.8), (17.4, 26.4, 8.4), 16), "ne_d": ((17.4, 26.6, 13.9), (19.3, 30.4, 10.5), 16),
    "i28_old": ((15.0, 5.0, 1.6), hd(15.0, 5.0, 1.6, 270, 30, 0.5), 18), "i28_b": ((14.2, 2.0, 1.6), hd(14.2, 2.0, 1.6, 285, 30, 0.5), 18),
    "i28_c": ((16.0, 5.0, 1.6), hd(16.0, 5.0, 1.6, 262, 30, 0.5), 18),
}

# cutaways: name: (plane_co, plane_normal (side removed), camera loc, target, lens or None, ortho, rotz)
CUTS = {
    "cut_y0_section": ((0, 0.0, 0), (0, -1, 0), (8.5, -60.0, 10.5), (8.5, 0.0, 10.5), None, 34.0, None),
    "cut_y29_section": ((0, 29.0, 0), (0, -1, 0), (8.5, -40.0, 10.5), (8.5, 29.0, 10.5), None, 34.0, None),
    "cut_x14_section": ((14.4, 0, 0), (1, 0, 0), (70.0, 0.0, 10.5), (0.0, 0.0, 10.5), None, 74.0, None),
    "cut_x14_oblique": ((14.4, 0, 0), (1, 0, 0), (52.0, -38.0, 26.0), (6.0, 0.0, 6.0), 30, None, None),
    # r03: east elevations of the two notch alcoves seen from the west with everything west of x 17.05 removed
    "cut_x17_alcove_N": ((17.05, 0, 0), (-1, 0, 0), (-40.0, 11.4, 4.3), (17.05, 11.4, 4.3), None, 14.5, None),
    "cut_x17_alcove_S": ((17.05, 0, 0), (-1, 0, 0), (-40.0, -12.45, 4.3), (17.05, -12.45, 4.3), None, 14.5, None),
    # r03: north lobby plans (north up), x -4.7..14.7, y 23.3..35.3: L1 open lobby under the box, L2 maple box
    "cut_z_L1_north_lobby": ((0, 0, 1.75), (0, 0, 1), (5.0, 29.3, 60.0), None, None, 19.5, 0.0),
    "cut_z_L2_north_box": ((0, 0, 6.15), (0, 0, 1), (5.0, 29.3, 60.0), None, None, 19.5, 0.0),
}
for i, z in enumerate(LV):
    CUTS["cut_z_L%d_plan" % (i + 1)] = ((0, 0, z + 1.75), (0, 0, 1), (8.6, 0.6, 120.0), None, None, 74.0, math.pi / 2)
CUTS["cut_z_L3_oblique"] = ((0, 0, 10.15), (0, 0, 1), (-32.0, -52.0, 46.0), (8.0, 0.0, 6.0), 30, None, None)
# r03: whole-roof top view framed exactly like the plan cuts (the plane at z 60 is above everything, so nothing is
# removed); make_comparisons pairs it with the registered aerial crop
CUTS["cut_roof_top"] = ((0, 0, 60.0), (0, 0, 1), (8.6, 0.6, 120.0), None, None, 74.0, math.pi / 2)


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
    gm.use_nodes = True
    bsdf = [n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]
    bsdf.inputs["Base Color"].default_value = (0.32, 0.33, 0.30, 1)
    me.materials.append(gm)
    g = bpy.data.objects.new("RX_Ground", me)
    sc.collection.objects.link(g)
    return sc


def camera(sc, loc, target, lens=None, ortho=None, rotz=None, extras=None):
    ex = extras or {}
    sc.render.resolution_x = RES
    sc.render.resolution_y = int(RES * ex.get("aspect", 0.62))
    cd = bpy.data.cameras.new("RX_Cam")
    cd.clip_start = 0.05
    cd.clip_end = 2000
    cd.shift_y = ex.get("shift_y", 0.0)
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


def wbox(ob):
    pts = [ob.matrix_world @ Vector(b) for b in ob.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])


def span(ob, no):
    """min and max of no.p over the object's mesh vertices in world space (bound_box only for non-mesh objects)"""
    mw = ob.matrix_world
    if ob.type == "MESH" and len(ob.data.vertices):
        import numpy as np
        n = len(ob.data.vertices)
        v = np.empty(n * 3)
        ob.data.vertices.foreach_get("co", v)
        m = np.array([list(r) for r in mw])
        w = v.reshape(n, 3) @ m[:3, :3].T + m[:3, 3]
        d = w @ np.array(list(no))
        return float(d.min()), float(d.max())
    d = [(mw @ Vector(b)).dot(no) for b in ob.bound_box]
    return min(d), max(d)


def cut(co, no, names):
    """remove the +normal side: hide objects there; hide straddling meshes and add temporary bisected copies"""
    co, no = Vector(co), Vector(no).normalized()
    off = co.dot(no)
    sc = bpy.context.scene
    hidden, temps = [], []
    for nm in names:
        ob = bpy.data.objects.get(nm)
        if ob is None or ob.hide_render or ob.type not in {"MESH", "CURVE", "FONT", "SURFACE", "META"}:
            continue
        lo, hi = span(ob, no)
        lo, hi = lo - off, hi - off
        if hi <= 1e-5:
            continue
        ob.hide_render = True
        hidden.append(ob)
        if lo >= -1e-5 or ob.type != "MESH":
            continue
        cp = ob.data.copy()
        lco = ob.matrix_world.inverted() @ co
        lno = ob.matrix_world.to_3x3().transposed() @ no
        bm = bmesh.new()
        bm.from_mesh(cp)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=lco, plane_no=lno, clear_outer=True)
        bm.to_mesh(cp)
        bm.free()
        t = ob.copy()
        t.data = cp
        t.hide_render = False
        sc.collection.objects.link(t)
        temps.append(t)
    bpy.context.view_layer.update()
    return hidden, temps


def uncut(hidden, temps):
    for t in temps:
        me = t.data
        bpy.data.objects.remove(t, do_unlink=True)
        bpy.data.meshes.remove(me)
    for ob in hidden:
        ob.hide_render = False
    bpy.context.view_layer.update()


def probe(sc):
    dg = bpy.context.evaluated_depsgraph_get()
    cams = {}
    for g in ("interior", "matched", "glazing"):
        for name, v in VIEWS[g].items():
            cams[name] = (v[0], v[1], v[2])
    cams.update(CANDIDATES)
    objs = [o for o in bpy.data.collections[COLL].all_objects if o.type == "MESH"]
    res, lines = {}, []
    for name, (loc, tgt, lens) in cams.items():
        if ONLY and name not in ONLY:
            continue
        o = Vector(loc)
        fwd = (Vector(tgt) - o).normalized()
        q = fwd.to_track_quat("-Z", "Y")
        right, up = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
        th, tv = 18.0 / lens * 0.9, 18.0 * 0.62 / lens * 0.9
        grid = []
        for iy in (1, 0, -1):
            for ix in (-2, -1, 0, 1, 2):
                d = (fwd + right * th * ix / 2.0 + up * tv * iy).normalized()
                ok, p, n, fi, ob, mx = sc.ray_cast(dg, o, d, distance=500.0)
                grid.append([round((p - o).length, 2), ob.name[:60], n.dot(d) > 0] if ok else None)
        back = 0
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            ok, p, n, fi, ob, mx = sc.ray_cast(dg, o, Vector(d), distance=200.0)
            back += 1 if (ok and n.dot(Vector(d)) > 0) else 0
        inside = []
        for ob in objs:
            lo, hi = wbox(ob)
            if all(lo[i] - 0.02 <= o[i] <= hi[i] + 0.02 for i in range(3)):
                inside.append((ob.name[:60], round((hi - lo).x * (hi - lo).y * (hi - lo).z, 1)))
        inside.sort(key=lambda t: t[1])
        near = sorted({h[1] for h in grid if h and h[0] < 1.2})
        res[name] = {"loc": list(loc), "center_hit": grid[7], "near_lt_1.2m": near, "backface_dirs_of_6": back,
                     "inside_bbox_smallest": inside[:5], "grid_rows_top_to_bottom": grid}
        lines.append("%-24s back=%d center=%s near=%s in=%s" % (name, back, grid[7], near[:4], [t[0] for t in inside[:3]]))
        print("RXP " + lines[-1], flush=True)
    json.dump(res, open(os.path.join(OUT, "probe.json"), "w"), indent=1)
    open(os.path.join(OUT, "probe.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")


def utc(t=None):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


def save_meta(meta_p, meta):
    with open(meta_p + ".tmp", "w") as f:
        json.dump(meta, f, indent=1)
    os.replace(meta_p + ".tmp", meta_p)


def view_meta(g, name, v, res, samples, when):
    if g == "cutaways":
        co, no, loc, tgt, lens, ortho, rotz = v
        return {"group": g, "plane_co": list(co), "plane_normal_removed_side": list(no), "loc": list(loc),
                "target": list(tgt) if tgt else None, "lens_mm": lens, "ortho_scale": ortho, "rot_z": rotz,
                "exposure": -0.1, "res": res, "samples": samples, "rendered_at": when,
                "method": "originals on the removed side hidden; straddling meshes replaced by temporary bisected copies; restored after the render; never saved"}
    loc, tgt, lens, ex = v[:4]
    extras = v[4] if len(v) > 4 else {}
    return {"group": g, "loc": list(loc), "target": [round(t, 3) for t in tgt], "lens_mm": lens, "exposure": ex,
            "res": res, "samples": samples, "rendered_at": when, **extras}


def main():
    os.makedirs(OUT, exist_ok=True)
    meta_p = os.path.join(OUT, "render_meta.json")
    meta = json.load(open(meta_p)) if os.path.exists(meta_p) else {}
    meta.update({"asset": ASSET, "asset_sha256": sha256(ASSET), "engine": "CYCLES CPU", "samples": SAMPLES, "res_x": RES,
                 "world": "uniform sky (0.62,0.72,0.85) x0.6 + sun 2.6 @ rot (50,0,35) deg, Standard view",
                 "frame": "asset local frame, metres, +X east, +Y north", "script": "audit/lambertus_hall/second_pass/tools/render_extra.py",
                 "note": "top-level samples/res_x are the last run's; each view records its own res, samples and rendered_at"})
    meta.setdefault("runs", []).append({"started": utc(), "samples": SAMPLES, "res_x": RES, "groups": GROUPS, "only": ONLY,
                                        "skip_existing_after": utc(SKIP_AFTER) if SKIP_AFTER else None,
                                        "prior_res": PRIOR_RES or None, "prior_samples": PRIOR_SAMPLES or None})
    views = meta.setdefault("views", {})
    if CLEAN:
        for o in list(bpy.data.objects):
            if o.name.startswith("SP_"):
                bpy.data.objects.remove(o, do_unlink=True)
    sc = setup()
    if "probe" in GROUPS:
        probe(sc)
    tasks = [(g, name, v) for g in ("closeups", "glazing", "interior", "matched") if g in GROUPS
             for name, v in VIEWS[g].items() if not ONLY or name in ONLY]
    if "cutaways" in GROUPS:
        tasks += [("cutaways", name, v) for name, v in CUTS.items() if not ONLY or name in ONLY]
    if REVERSE:
        tasks.reverse()
    names = [o.name for o in bpy.data.collections[COLL].all_objects if o is not None]
    for g, name, v in tasks:
        png = os.path.join(OUT, g, name + ".png")
        if SKIP_AFTER and os.path.exists(png) and os.path.getmtime(png) >= SKIP_AFTER:
            if name not in views:
                aspect = v[4].get("aspect", 0.62) if g != "cutaways" and len(v) > 4 else 0.62
                views[name] = view_meta(g, name, v, [PRIOR_RES, int(PRIOR_RES * aspect)] if PRIOR_RES else None,
                                        PRIOR_SAMPLES or None, utc(os.path.getmtime(png)))
                views[name]["note"] = "kept from an earlier run of this script (file time = rendered_at)"
            print("RX kept", g, name, flush=True)
            continue
        clear_cams()
        if g == "cutaways":
            co, no, loc, tgt, lens, ortho, rotz = v
            sc.view_settings.exposure = -0.1
            hidden, swapped = cut(co, no, names)
            camera(sc, loc, tgt, lens, ortho, rotz)
            render(sc, g, name)
            uncut(hidden, swapped)
        else:
            loc, tgt, lens, ex = v[:4]
            sc.view_settings.exposure = ex
            camera(sc, loc, tgt, lens, extras=v[4] if len(v) > 4 else {})
            render(sc, g, name)
        views[name] = view_meta(g, name, v, [sc.render.resolution_x, sc.render.resolution_y], SAMPLES, utc())
        if g == "cutaways":
            views[name].update({"objects_hidden": len(hidden), "meshes_bisected": len(swapped)})
        save_meta(meta_p, meta)
    save_meta(meta_p, meta)
    print("RX done", len(views), flush=True)


main()
