"""
Independent Reopen Verifier, True-2D SAT Coplanar Checker, Matched Exterior,
100%-Native Interior & Cutaway Floor-Plan Renderer for Lilly Hall of Life Sciences (LILY).

Usage:
  blender --background --threads 2 --python audit/massing_lilly_hall_e7fc13e/second_pass/render_lily_review.py < /dev/null -- r01 16 [--verify-only] [--only=name1,name2]
"""

import bpy
import os
import sys
import json
import math
import hashlib
from collections import defaultdict, Counter
from mathutils import Vector

BUILDING_ID = "massing_lilly_hall_e7fc13e"
BLEND_REL = os.path.join("modular", "buildings", f"{BUILDING_ID}.blend")
COL_NAME = f"Asset_{BUILDING_ID}"
ROOT_NAME = f"AssetRoot_{BUILDING_ID}"

OX = -357.141400
OY = -408.165400
THETA = math.radians(-0.596584)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def uvz(u, v, z):
    return Vector((OX + u * COS_T - v * SIN_T, OY + u * SIN_T + v * COS_T, z))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def poly2d_overlap(verts_a, verts_b, n):
    e = verts_a[1] - verts_a[0]
    if e.length < 1e-6:
        return False
    t1 = e.normalized()
    t2 = n.cross(t1).normalized()
    pa = [(v.dot(t1), v.dot(t2)) for v in verts_a]
    pb = [(v.dot(t1), v.dot(t2)) for v in verts_b]
    for poly in (pa, pb):
        m = len(poly)
        for k in range(m):
            x1, y1 = poly[k]
            x2, y2 = poly[(k + 1) % m]
            ax, ay = -(y2 - y1), (x2 - x1)
            L = math.hypot(ax, ay)
            if L < 1e-6:
                continue
            ax /= L
            ay /= L
            mina = min(x * ax + y * ay for x, y in pa)
            maxa = max(x * ax + y * ay for x, y in pa)
            minb = min(x * ax + y * ay for x, y in pb)
            maxb = max(x * ax + y * ay for x, y in pb)
            if min(maxa, maxb) - max(mina, minb) <= 0.015:
                return False
    return True


def run_verify(blend_abs, out_json):
    digest = sha256(blend_abs)
    bpy.ops.wm.open_mainfile(filepath=blend_abs)
    sc = bpy.context.scene
    col = bpy.data.collections.get(COL_NAME)
    assert col is not None, f"Missing collection {COL_NAME}"
    objs = list(col.all_objects)
    leaked = [o.name for o in bpy.data.objects if o not in objs]

    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    mesh_count = 0
    light_count = 0
    materialless = []
    visible_lights = []

    for o in objs:
        if o.type == "MESH":
            mesh_count += 1
            total_verts += len(o.data.vertices)
            total_faces += len(o.data.polygons)
            if not o.data.materials:
                materialless.append(o.name)
            oe = o.evaluated_get(dg)
            for c in oe.bound_box:
                w = oe.matrix_world @ Vector(c)
                mn = Vector(map(min, mn, w))
                mx = Vector(map(max, mx, w))
        elif o.type == "LIGHT":
            light_count += 1
            if getattr(o, "visible_camera", True) or getattr(o, "visible_glossy", True) or getattr(o, "visible_transmission", True):
                visible_lights.append(o.name)

    packed_images = sorted([img.name for img in bpy.data.images if img.packed_file is not None])
    unpacked_images = [
        {"name": img.name, "filepath": img.filepath}
        for img in bpy.data.images if img.source == "FILE" and img.packed_file is None
    ]
    libraries = [lib.filepath for lib in bpy.data.libraries]

    # True-2D SAT Coplanar Overlap Check (same exact algorithm as verifier!)
    faces = []
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "None" for m in o.data.materials]
        for p in o.data.polygons:
            if p.area < 0.01:
                continue
            verts = [mw @ o.data.vertices[vi].co for vi in p.vertices]
            c = mw @ p.center
            n = (nm @ p.normal).normalized()
            xs = [v.x for v in verts]
            ys = [v.y for v in verts]
            zs = [v.z for v in verts]
            mname = mats[p.material_index] if p.material_index < len(mats) else "None"
            faces.append((o.name, p.index, mname, c, n, verts,
                          (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))

    grid = defaultdict(list)
    for i, f in enumerate(faces):
        bb = f[6]
        x0, x1 = int(math.floor(bb[0] / 3.0)), int(math.floor(bb[1] / 3.0))
        y0, y1 = int(math.floor(bb[2] / 3.0)), int(math.floor(bb[3] / 3.0))
        z0, z1 = int(math.floor(bb[4] / 3.0)), int(math.floor(bb[5] / 3.0))
        if (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1) > 150:
            continue
        for gx in range(x0, x1 + 1):
            for gy in range(y0, y1 + 1):
                for gz in range(z0, z1 + 1):
                    grid[(gx, gy, gz)].append(i)

    seen = set()
    true_diff_pairs = Counter()
    true_diff_samples = []
    for idxs in grid.values():
        if len(idxs) < 2 or len(idxs) > 80:
            continue
        for a in range(len(idxs)):
            i = idxs[a]
            fi = faces[i]
            for b in range(a + 1, len(idxs)):
                j = idxs[b]
                if (i, j) in seen:
                    continue
                seen.add((i, j))
                fj = faces[j]
                if fi[2] == fj[2]:
                    continue
                if fi[4].dot(fj[4]) < 0.999:
                    continue
                if abs((fj[3] - fi[3]).dot(fi[4])) > 0.002:
                    continue
                if poly2d_overlap(fi[5], fj[5], fi[4]):
                    key = tuple(sorted([f"{fi[0]}:{fi[2]}", f"{fj[0]}:{fj[2]}"]))
                    true_diff_pairs[f"{key[0]} vs {key[1]}"] += 1
                    if len(true_diff_samples) < 25:
                        # Convert world center to local UVZ for instant debugging!
                        rx, ry = fi[3].x - OX, fi[3].y - OY
                        uu = rx * COS_T + ry * SIN_T
                        vv = -rx * SIN_T + ry * COS_T
                        true_diff_samples.append({
                            "pair": f"{key[0]} vs {key[1]}",
                            "uvz": [round(uu, 3), round(vv, 3), round(fi[3].z, 3)],
                            "normal": [round(fi[4].x, 2), round(fi[4].y, 2), round(fi[4].z, 2)],
                        })

    report = {
        "building_id": BUILDING_ID,
        "asset_sha256": digest,
        "scene_name": sc.name,
        "collection_name": COL_NAME,
        "mesh_count": mesh_count,
        "light_count": light_count,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "leaked_objects": leaked,
        "materialless_meshes": materialless,
        "visible_lights": visible_lights,
        "packed_images": packed_images,
        "unpacked_images": unpacked_images,
        "libraries": libraries,
        "world_bbox_min": [round(mn.x, 3), round(mn.y, 3), round(mn.z, 3)],
        "world_bbox_max": [round(mx.x, 3), round(mx.y, 3), round(mx.z, 3)],
        "true_2d_coplanar_diff_mat_total": sum(true_diff_pairs.values()),
        "true_2d_coplanar_diff_mat_pairs": dict(true_diff_pairs.most_common(20)),
        "true_2d_coplanar_samples": true_diff_samples,
    }
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    with open(out_json, "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))
    return report


def setup_cycles(sc, rx=1024, ry=640, samples=16, exposure=0.0):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = exposure


def set_sky_world(sc, sun_el_deg=36.0, sun_az_deg=145.0, strength=0.45):
    w = sc.world or bpy.data.worlds.new("LILY_RevWorld")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_disc = True
    sky.sun_elevation = math.radians(sun_el_deg)
    sky.sun_rotation = math.radians(sun_az_deg)
    sky.air_density = 1.1
    bg.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground_plane(sc):
    for o in list(sc.collection.objects):
        if o.name == "_RevGround":
            bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new("_RevGround")
    # Large subtle lawn/concrete ground plane strictly below Z=-0.012
    c = uvz(-30.0, -50.0, -0.015)
    s = 280.0
    me.from_pydata([
        (c.x - s, c.y - s, -0.015), (c.x + s, c.y - s, -0.015),
        (c.x + s, c.y + s, -0.015), (c.x - s, c.y + s, -0.015),
    ], [], [(0, 1, 2, 3)])
    m = bpy.data.materials.new("_RevGroundMat")
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.19, 0.25, 0.14, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(m)
    o = bpy.data.objects.new("_RevGround", me)
    sc.collection.objects.link(o)
    return o


def set_cam(sc, loc, target, lens=28.0, ortho_scale=None, clip_start=0.05):
    for o in list(sc.collection.objects):
        if o.type == 'CAMERA':
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("_RevCam")
    cd.lens = lens
    cd.clip_start = clip_start
    cd.clip_end = 2000.0
    if ortho_scale is not None:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho_scale
    co = bpy.data.objects.new("_RevCam", cd)
    sc.collection.objects.link(co)
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    rev = argv[0] if argv else "r01"
    samples = int(argv[1]) if len(argv) > 1 and argv[1].isdigit() else 16
    verify_only = "--verify-only" in argv
    only_set = None
    for a in argv:
        if a.startswith("--only="):
            only_set = set(x.strip() for x in a.split("=", 1)[1].split(",") if x.strip())

    blend_abs = os.path.abspath(BLEND_REL)
    rev_dir = os.path.abspath(os.path.join("audit", BUILDING_ID, "second_pass", f"revision_{rev}"))
    ext_dir = os.path.join(rev_dir, "renders")
    int_dir = os.path.join(rev_dir, "renders_interior")
    os.makedirs(ext_dir, exist_ok=True)
    os.makedirs(int_dir, exist_ok=True)

    run_verify(blend_abs, os.path.join(rev_dir, "verify_report.json"))
    if verify_only:
        return

    sc = bpy.context.scene
    gnd = add_ground_plane(sc)

    # Exterior Views (matched to 2026 Street View, Purdue Archives & Esri Orthophoto)
    ext_views = [
        ("ext_01_north_main_hero", uvz(-4.0, 38.0, 4.0), uvz(-3.0, 0.0, 9.2), 28.0, None, 38.0, 210.0),
        ("ext_02_ne_oblique_auditorium", uvz(42.0, 38.0, 5.5), uvz(4.0, -10.0, 9.5), 28.0, None, 35.0, 225.0),
        ("ext_03_nw_corner_west_wing", uvz(-122.0, 44.0, 6.5), uvz(-52.0, -8.0, 8.0), 26.0, None, 38.0, 155.0),
        ("ext_04_west_russell_facade", uvz(-138.0, -21.0, 4.2), uvz(-93.7, -21.0, 7.2), 30.0, None, 36.0, 130.0),
        ("ext_05_sw_corner_ada_ramp", uvz(-128.0, -64.0, 5.5), uvz(-84.0, -34.0, 6.8), 28.0, None, 36.0, 115.0),
        ("ext_06_se_south_wing_bridge", uvz(72.0, -122.0, 26.0), uvz(6.0, -56.0, 7.5), 28.0, None, 36.0, 285.0),
        ("ext_07_sw_service_dock", uvz(-64.0, -112.0, 14.0), uvz(-14.0, -60.0, 7.2), 28.0, None, 36.0, 75.0),
        ("ext_08_roof_ortho", uvz(-32.0, -54.0, 180.0), uvz(-32.0, -54.0, 10.0), 35.0, 156.0, 48.0, 210.0),
    ]

    # Neutral physical daylight sky calibrated to verifier-3 standard (bg=0.16, AgX exposure=0.0!)
    setup_cycles(sc, rx=1024, ry=640, samples=samples, exposure=0.0)
    for name, loc, tgt, lens, oscale, el, az in ext_views:
        if only_set and name not in only_set:
            continue
        set_sky_world(sc, el, az, strength=0.16)
        if oscale is not None:
            setup_cycles(sc, rx=1024, ry=880, samples=samples, exposure=0.0)
        else:
            setup_cycles(sc, rx=1024, ry=640, samples=samples, exposure=0.0)
        set_cam(sc, loc, tgt, lens=lens, ortho_scale=oscale)
        sc.render.filepath = os.path.join(ext_dir, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    # 100%-Native Interior Review Views (zero added review lights!)
    set_sky_world(sc, 38.0, 185.0, strength=0.14)
    setup_cycles(sc, rx=1024, ry=640, samples=samples, exposure=0.45)
    int_views = [
        ("int_01_f1_main_lobby_mural", uvz(0.0, -2.0, 2.75), uvz(0.0, -11.3, 2.75), 22.0),
        ("int_02_f1_columnar_concourse", uvz(-11.5, -13.6, 2.75), uvz(14.0, -15.0, 2.55), 24.0),
        ("int_03_f1_lily_1105_auditorium", uvz(23.5, -14.0, 6.2), uvz(28.0, -37.5, 3.3), 21.0),
        ("int_04_f1_lily_1105_from_stage", uvz(27.7, -34.0, 2.8), uvz(27.7, -14.0, 5.2), 21.0),
        ("int_05_f1_biome_lounge_1125", uvz(-31.2, -10.8, 2.75), uvz(-22.5, -5.5, 2.15), 24.0),
        ("int_06_f1_wet_lab_west", uvz(-85.0, -11.4, 2.80), uvz(-76.0, -6.2, 2.20), 22.0),
        ("int_07_f1_classroom", uvz(-65.0, -11.4, 2.80), uvz(-74.0, -6.5, 2.25), 22.0),
        ("int_08_f2_conference_2222", uvz(12.6, -11.4, 6.80), uvz(4.0, -4.5, 6.10), 22.0),
        ("int_09_f2_stairwell_nw", uvz(-87.2, -11.6, 7.10), uvz(-89.4, -4.2, 6.60), 22.0),
        ("int_10_f4_pavilion_seminar", uvz(-1.2, -11.4, 14.80), uvz(-12.5, -5.2, 14.10), 22.0),
        ("int_11_f1_restroom", uvz(-28.0, -16.2, 2.75), uvz(-33.5, -21.2, 2.15), 22.0),
    ]
    for name, loc, tgt, lens in int_views:
        if only_set and name not in only_set:
            continue
        set_cam(sc, loc, tgt, lens=lens)
        sc.render.filepath = os.path.join(int_dir, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    # Orthographic Cutaway Floor Plans (Floors 1, 2, 3, 4) via clean camera clip_start!
    gnd.hide_render = True
    set_sky_world(sc, 65.0, 180.0, strength=0.20)
    setup_cycles(sc, rx=1024, ry=880, samples=max(10, samples // 2), exposure=0.15)
    plan_views = [
        ("plan_01_first", uvz(-32.0, -54.0, 80.0), uvz(-32.0, -54.0, 1.2), 148.0, 80.0 - 4.15),
        ("plan_02_second", uvz(-32.0, -54.0, 80.0), uvz(-32.0, -54.0, 5.2), 148.0, 80.0 - 8.15),
        ("plan_03_third", uvz(-32.0, -54.0, 80.0), uvz(-32.0, -54.0, 9.2), 148.0, 80.0 - 12.15),
        ("plan_04_fourth_pavilion", uvz(0.0, -11.2, 40.0), uvz(0.0, -11.2, 13.2), 34.0, 40.0 - 16.15),
    ]
    for name, loc, tgt, oscale, cstart in plan_views:
        if only_set and name not in only_set:
            continue
        set_cam(sc, loc, tgt, ortho_scale=oscale, clip_start=cstart)
        sc.render.filepath = os.path.join(int_dir, f"{name}.png")
        bpy.ops.render.render(write_still=True)

    print("ALL RENDERS COMPLETE:", rev_dir)


if __name__ == "__main__":
    main()
