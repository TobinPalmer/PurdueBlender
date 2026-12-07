"""Independent second-pass geometry, portability, exact 2D SAT coplanar, glazing,
and Cycles neutral-daylight + 100%-native interior review for George A. Hawkins Hall (HAWK r02).
"""
import os
import json
import math
import hashlib
from collections import defaultdict, Counter
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BUILDING_ID = "massing_hawkins_hall_282335f"
ASSET_PATH = os.path.abspath(f"modular/buildings/{BUILDING_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{BUILDING_ID}/second_pass/review_r02/renders")
OUT_JSON = os.path.abspath(f"audit/{BUILDING_ID}/second_pass/review_r02/inspection_report.json")
EXPECTED_COL = f"Asset_{BUILDING_ID}"

CX = 175.40
CY = -500.00
THETA = math.radians(0.50)
UX, UY = math.cos(THETA), math.sin(THETA)
VX, VY = -UY, UX


def to_world(u, v, z):
    return Vector((CX + u * UX + v * VX, CY + u * UY + v * VY, z))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def get_world_bbox(objs):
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


def poly2d_overlap(verts_a, verts_b, n, eps=0.01):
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
            if min(maxa, maxb) - max(mina, minb) <= eps:
                return False
    return True


def run_geometry_inspection():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    digest = sha256(ASSET_PATH)

    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    col = bpy.data.collections.get(EXPECTED_COL)
    objs = list(col.all_objects) if col else []
    leaked = [o.name for o in bpy.data.objects if o not in objs]
    mn, mx = get_world_bbox(objs)

    total_verts = 0
    total_faces = 0
    mesh_count = 0
    light_count = 0
    bad_lights = []
    other_types = []
    for o in objs:
        if o.type == "LIGHT":
            light_count += 1
            vc = getattr(o, "visible_camera", True)
            vg = getattr(o, "visible_glossy", True)
            vt = getattr(o, "visible_transmission", True)
            if vc or vg or vt:
                bad_lights.append({
                    "name": o.name,
                    "visible_camera": vc,
                    "visible_glossy": vg,
                    "visible_transmission": vt,
                })
        elif o.type == "MESH":
            mesh_count += 1
            total_verts += len(o.data.vertices)
            total_faces += len(o.data.polygons)
        elif o.type == "EMPTY":
            pass
        else:
            other_types.append(f"{o.name}:{o.type}")

    packed_images = sorted([img.name for img in bpy.data.images if img.packed_file is not None])
    unpacked_images = [
        {"name": img.name, "filepath": img.filepath}
        for img in bpy.data.images if img.source == "FILE" and img.packed_file is None
    ]
    libraries = [lib.filepath for lib in bpy.data.libraries]

    # Strict true-2D in-plane SAT diff-material coplanar check (area >= 0.01 m2)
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
            xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
            mname = mats[p.material_index] if p.material_index < len(mats) else "None"
            faces.append((o.name, p.index, mname, c, n, verts, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))

    grid = defaultdict(list)
    for i, f in enumerate(faces):
        bb = f[6]
        x0, x1 = int(math.floor(bb[0] / 3.0)), int(math.floor(bb[1] / 3.0))
        y0, y1 = int(math.floor(bb[2] / 3.0)), int(math.floor(bb[3] / 3.0))
        z0, z1 = int(math.floor(bb[4] / 3.0)), int(math.floor(bb[5] / 3.0))
        if (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1) > 160:
            continue
        for gx in range(x0, x1 + 1):
            for gy in range(y0, y1 + 1):
                for gz in range(z0, z1 + 1):
                    grid[(gx, gy, gz)].append(i)

    seen = set()
    true_diff_pairs = Counter()
    true_diff_samples = []
    for idxs in grid.values():
        if len(idxs) < 2 or len(idxs) > 120:
            continue
        for a in range(len(idxs)):
            i = idxs[a]; fi = faces[i]
            for b in range(a + 1, len(idxs)):
                j = idxs[b]
                if (i, j) in seen:
                    continue
                seen.add((i, j))
                fj = faces[j]
                if fi[2] == fj[2]:
                    continue
                if fi[4].dot(fj[4]) < 0.998:
                    continue
                dplane = abs((fj[3] - fi[3]).dot(fi[4]))
                if dplane > 0.003:
                    continue
                if poly2d_overlap(fi[5], fj[5], fi[4], eps=0.01):
                    key = tuple(sorted([f"{fi[0]}:{fi[2]}", f"{fj[0]}:{fj[2]}"]))
                    true_diff_pairs[f"{key[0]} vs {key[1]}"] += 1
                    if len(true_diff_samples) < 25:
                        true_diff_samples.append({
                            "a": f"{fi[0]}:{fi[2]}", "b": f"{fj[0]}:{fj[2]}",
                            "plane_dist": round(dplane, 5),
                            "center_a": [round(v, 3) for v in fi[3]],
                        })

    # Glazing obstruction raycast
    ext_wall_bm = bmesh.new()
    glass_polys = []
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        mats = [m.name if m else "" for m in o.data.materials]
        has_glass = any("glass" in m.lower() or "glaz" in m.lower() for m in mats)
        is_opaque_struct = any(k in o.name.lower() for k in ("wall", "slab", "floor", "brick", "partition", "core", "shell", "roof", "plaster", "interior", "ext"))
        bm_tmp = bmesh.new()
        bm_tmp.from_mesh(o.data)
        bm_tmp.transform(mw)
        bm_tmp.faces.ensure_lookup_table()
        if has_glass:
            for f in bm_tmp.faces:
                mname = mats[f.material_index] if f.material_index < len(mats) else ""
                if ("glass" in mname.lower() or "glaz" in mname.lower()) and f.calc_area() > 0.15 and abs(f.normal.z) < 0.3:
                    glass_polys.append((o.name, f.index, f.calc_center_median().copy(), f.normal.copy(), f.calc_area(), mname))
        if is_opaque_struct and not ("glass" in o.name.lower() or "railing" in o.name.lower() or "window" in o.name.lower()):
            del_f = [f for f in bm_tmp.faces if "glass" in (mats[f.material_index] if f.material_index < len(mats) else "").lower()]
            if del_f:
                bmesh.ops.delete(bm_tmp, geom=del_f, context="FACES")
            me_tmp = bpy.data.meshes.new("_tmp_w")
            bm_tmp.to_mesh(me_tmp)
            ext_wall_bm.from_mesh(me_tmp)
            bpy.data.meshes.remove(me_tmp)
        bm_tmp.free()

    bvh_w = BVHTree.FromBMesh(ext_wall_bm)
    ext_wall_bm.free()

    blocked = []
    for oname, fidx, c, n, area, mname in glass_polys:
        for sign in (1.0, -1.0):
            hit, hn, hidx, dist = bvh_w.ray_cast(c + n * (sign * 0.03), n * sign, 0.25)
            if hit is not None:
                blocked.append({
                    "obj": oname, "face": fidx, "mat": mname, "area": round(area, 3),
                    "center": [round(v, 3) for v in c], "dir_sign": sign,
                    "hit_dist": round(dist, 4), "hit_loc": [round(v, 3) for v in hit],
                })

    report = {
        "asset_path": ASSET_PATH,
        "asset_sha256": digest,
        "scene": bpy.context.scene.name,
        "expected_collection": EXPECTED_COL,
        "collection_found": col is not None,
        "object_count": len(objs),
        "mesh_count": mesh_count,
        "light_count": light_count,
        "other_types": other_types,
        "bad_visible_lights": bad_lights,
        "leaked_objects": leaked,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "bounds_min": [round(v, 4) for v in mn],
        "bounds_max": [round(v, 4) for v in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "materials_count": len(bpy.data.materials),
        "packed_images": packed_images,
        "unpacked_external_images": unpacked_images,
        "external_libraries": libraries,
        "true_2d_diff_mat_coplanar_total": sum(true_diff_pairs.values()),
        "true_2d_diff_mat_coplanar_top": dict(true_diff_pairs.most_common(25)),
        "true_2d_diff_mat_samples": true_diff_samples,
        "glazing_checked": len(glass_polys),
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_sample": blocked[:20],
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("HAWK r02 INSPECTION:", json.dumps({
        "sha256": digest, "objs": len(objs), "meshes": mesh_count,
        "lights": light_count, "bad_lights": len(bad_lights), "leaked": len(leaked),
        "bounds_min": report["bounds_min"], "bounds_max": report["bounds_max"],
        "coplanar_total": report["true_2d_diff_mat_coplanar_total"],
        "glazing_checked": len(glass_polys), "blocked_glazing": len(blocked),
    }, indent=2), flush=True)


def setup_scene(rx, ry, samples, interior=False, sun_az_deg=215.0):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.05
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 3
    sc.cycles.transparent_max_bounces = 4
    sc.cycles.use_light_tree = False
    sc.cycles.sample_clamp_indirect = 6.0
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.25 if interior else 0.0

    w = bpy.data.worlds.new("VER3_HAWK_W")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    out = nt.nodes.new("ShaderNodeOutputWorld")

    if not interior:
        sky = nt.nodes.new("ShaderNodeTexSky")
        sky.sky_type = "MULTIPLE_SCATTERING"
        sky.sun_disc = True
        sky.sun_elevation = math.radians(38.0)
        sky.sun_rotation = math.radians(sun_az_deg)
        bg.inputs["Strength"].default_value = 0.16
        nt.links.new(sky.outputs[0], bg.inputs[0])
        nt.links.new(bg.outputs[0], out.inputs[0])
        sc.world = w
    else:
        bg.inputs[0].default_value = (0.58, 0.68, 0.84, 1.0)
        bg.inputs[1].default_value = 0.72
        nt.links.new(bg.outputs[0], out.inputs[0])
        sc.world = w

    for o in list(bpy.data.objects):
        if o.name.startswith("VER3_"):
            bpy.data.objects.remove(o, do_unlink=True)

    if interior:
        sd = bpy.data.lights.new("VER3_Sun", "SUN")
        sd.energy = 3.0; sd.angle = math.radians(1.2)
        sun = bpy.data.objects.new("VER3_Sun", sd)
        sc.collection.objects.link(sun)
        sun.rotation_euler = (math.radians(90.0 - 36.0), 0.0, math.radians(215.0))
    else:
        bpy.ops.mesh.primitive_plane_add(size=450.0, location=(CX, CY, -0.02))
        g = bpy.context.active_object; g.name = "VER3_Ground"
        gm = bpy.data.materials.new("VER3_GM"); gm.use_nodes = True
        bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.34, 0.35, 0.33, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
        g.data.materials.append(gm)
    return sc


def render_cam(sc, fn, pos_uvz, tgt_uvz, lens=26.0):
    for o in list(bpy.data.objects):
        if o.name.startswith("VER3_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VER3_Cam")
    cd.lens = lens; cd.clip_start = 0.08; cd.clip_end = 450.0
    c = bpy.data.objects.new("VER3_Cam", cd)
    sc.collection.objects.link(c)
    c.location = to_world(*pos_uvz)
    tgt = to_world(*tgt_uvz)
    c.rotation_euler = (tgt - c.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    sc.render.filepath = os.path.join(OUT_DIR, fn)
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", fn, flush=True)


def run_renders():
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. Neutral physical daylight exterior spot-checks (EXT-1 East/West brick + SW hero)
    import sys
    int_only = "--int-only" in sys.argv
    if not int_only:
        ext_shots = [
            ("ext_01_se_east_wing.png", (64.0, -82.0, 3.5), (15.0, -28.0, 20.0), 26.0, 145.0),
            ("ext_02_west_sheetz.png", (-74.0, 15.0, 4.0), (-24.5, 15.0, 17.0), 28.0, 255.0),
            ("ext_03_hero_sw.png", (-28.0, -52.0, 3.2), (2.0, -10.0, 21.0), 22.0, 215.0),
        ]
        bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
        for fn, pos, tgt, lens, az in ext_shots:
            sc = setup_scene(840, 540, 10, interior=False, sun_az_deg=az)
            render_cam(sc, fn, pos, tgt, lens=lens)

    # 2. 100%-native-lit interior spot-checks covering all review_r01 interior findings
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(820, 520, 10, interior=True)
    int_shots = [
        ("int_01_stairwell_sw1.png", (18.7, -50.4, 5.45), (22.0, -46.8, 6.20), 19.0),
        ("int_02_main_lobby.png", (5.2, -7.4, 1.75), (-5.5, 1.2, 1.45), 20.0),
        ("int_03_music_room.png", (-23.2, -4.8, 1.65), (-19.2, 3.5, 1.20), 20.0),
        ("int_04_rec_lounge.png", (10.0, -11.5, 1.80), (17.5, -26.0, 1.25), 19.0),
        ("int_05_f13_sky_lounge.png", (19.5, -54.5, 37.55), (11.5, -36.5, 37.15), 19.0),
        ("int_06_f2_restroom.png", (-8.8, -5.8, 5.55), (-12.6, -2.0, 5.10), 19.0),
    ]
    for fn, pos, tgt, lens in int_shots:
        render_cam(sc, fn, pos, tgt, lens=lens)
    print("HAWK r02 INDEPENDENT REVIEW COMPLETE!", flush=True)


if __name__ == "__main__":
    import sys
    if "--int-only" not in sys.argv:
        run_geometry_inspection()
    run_renders()
