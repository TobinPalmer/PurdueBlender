"""Independent verifier geometry, portability, true-2D SAT coplanar, glazing, and 100%-native interior renderer for Pi Kappa Phi (PKP r01)."""
import os
import json
import math
import hashlib
from collections import defaultdict, Counter
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BUILDING_ID = "massing_pi_kappa_phi_50e4645"
ASSET_PATH = os.path.abspath(f"modular/buildings/{BUILDING_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{BUILDING_ID}/second_pass/review_r01/renders")
OUT_JSON = os.path.abspath(f"audit/{BUILDING_ID}/second_pass/review_r01/geometry_inspection.json")
EXPECTED_COL = f"Asset_{BUILDING_ID}"

OX, OY = 301.1946, -89.0919
UX, UY = 0.999953, 0.009645
VX, VY = -0.009645, 0.999953
ANG_U = math.atan2(UY, UX)


def uvz(u, v, z):
    return Vector((OX + u * UX + v * VX, OY + u * UY + v * VY, z))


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
    visible_lights = []
    other_types = []
    for o in objs:
        if o.type == "LIGHT":
            light_count += 1
            if getattr(o, "visible_camera", True) or getattr(o, "visible_glossy", True):
                visible_lights.append({
                    "name": o.name,
                    "visible_camera": getattr(o, "visible_camera", None),
                    "visible_glossy": getattr(o, "visible_glossy", None),
                })
        elif o.type == "MESH":
            mesh_count += 1
            total_verts += len(o.data.vertices)
            total_faces += len(o.data.polygons)
        else:
            other_types.append(f"{o.name}:{o.type}")

    packed_images = sorted([img.name for img in bpy.data.images if img.packed_file is not None])
    unpacked_images = [
        {"name": img.name, "filepath": img.filepath}
        for img in bpy.data.images if img.source == "FILE" and img.packed_file is None
    ]
    libraries = [lib.filepath for lib in bpy.data.libraries]

    # True 2D in-plane SAT coplanar overlap check (diff materials, non-ground z > 0.01)
    faces = []
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "None" for m in o.data.materials]
        for p in o.data.polygons:
            if p.area < 0.03:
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
        x0, x1 = int(math.floor(bb[0] / 2.0)), int(math.floor(bb[1] / 2.0))
        y0, y1 = int(math.floor(bb[2] / 2.0)), int(math.floor(bb[3] / 2.0))
        z0, z1 = int(math.floor(bb[4] / 2.0)), int(math.floor(bb[5] / 2.0))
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
                if fi[4].dot(fj[4]) < 0.999:
                    continue
                dplane = abs((fj[3] - fi[3]).dot(fi[4]))
                if dplane > 0.004:
                    continue
                if fi[3].z < 0.01 and fj[3].z < 0.01 and abs(fi[4].z) > 0.99:
                    continue
                if poly2d_overlap(fi[5], fj[5], fi[4]):
                    key = tuple(sorted([f"{fi[0]}:{fi[2]}", f"{fj[0]}:{fj[2]}"]))
                    true_diff_pairs[f"{key[0]} vs {key[1]}"] += 1
                    if len(true_diff_samples) < 35:
                        true_diff_samples.append({
                            "a": f"{fi[0]}:{fi[2]}", "b": f"{fj[0]}:{fj[2]}",
                            "plane_dist": round(dplane, 5),
                            "center_a": [round(v, 3) for v in fi[3]],
                        })

    # Exterior glazing obstruction raycast
    ext_wall_bm = bmesh.new()
    glass_polys = []
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        mats = [m.name if m else "" for m in o.data.materials]
        has_glass = any("glass" in m.lower() or "glaz" in m.lower() for m in mats)
        is_opaque_struct = any(k in o.name.lower() for k in ("wall", "slab", "floor", "stone", "brick", "partition", "core", "shell", "roof", "plaster", "interior", "ext", "gable", "dormer"))
        bm_tmp = bmesh.new()
        bm_tmp.from_mesh(o.data)
        bm_tmp.transform(mw)
        bm_tmp.faces.ensure_lookup_table()
        if has_glass:
            for f in bm_tmp.faces:
                mname = mats[f.material_index] if f.material_index < len(mats) else ""
                if ("glass" in mname.lower() or "glaz" in mname.lower()) and f.calc_area() > 0.08 and abs(f.normal.z) < 0.3:
                    glass_polys.append((o.name, f.index, f.calc_center_median().copy(), f.normal.copy(), f.calc_area(), mname))
        if is_opaque_struct and not ("glass" in o.name.lower() or "window" in o.name.lower() or "railing" in o.name.lower()):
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
            hit, hn, hidx, dist = bvh_w.ray_cast(c + n * (sign * 0.03), n * sign, 0.22)
            if hit is not None:
                blocked.append({
                    "obj": oname, "face": fidx, "mat": mname, "area": round(area, 3),
                    "center": [round(v, 3) for v in c], "dir_sign": sign,
                    "hit_dist": round(dist, 4), "hit_loc": [round(v, 3) for v in hit],
                })

    report = {
        "asset_path": ASSET_PATH,
        "asset_sha256": digest,
        "expected_collection": EXPECTED_COL,
        "collection_found": col is not None,
        "object_count": len(objs),
        "mesh_count": mesh_count,
        "light_count": light_count,
        "other_types": other_types,
        "visible_lights": visible_lights,
        "leaked_objects": leaked,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "bounds_min": [round(v, 4) for v in mn],
        "bounds_max": [round(v, 4) for v in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "packed_images": packed_images,
        "unpacked_external_images": unpacked_images,
        "external_libraries": libraries,
        "true_2d_diff_mat_coplanar_total": sum(true_diff_pairs.values()),
        "true_2d_diff_mat_coplanar_top": dict(true_diff_pairs.most_common(25)),
        "true_2d_diff_mat_samples": true_diff_samples,
        "glazing_checked": len(glass_polys),
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_sample": blocked[:25],
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("PKP r01 SHA256:", digest)
    print("Collection:", col is not None, "Objects:", len(objs), "Meshes:", mesh_count, "Lights:", light_count, "VisLights:", len(visible_lights), "Leaked:", len(leaked))
    print("Bounds:", report["bounds_min"], "..", report["bounds_max"], "Size:", report["size_m"])
    print("Packed imgs:", packed_images, "Unpacked:", len(unpacked_images))
    print("True 2D Diff-mat coplanar:", report["true_2d_diff_mat_coplanar_total"])
    print("Glazing checked:", len(glass_polys), "Blocked:", len(blocked), flush=True)


def setup_scene(rx, ry, samples, interior=False):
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
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 5
    sc.cycles.transparent_max_bounces = 6
    sc.cycles.sample_clamp_indirect = 4.0
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.20 if interior else 0.0

    w = bpy.data.worlds.new("VER_PKP_W")
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.62, 0.72, 0.86, 1.0)
    bg.inputs[1].default_value = 0.45 if not interior else 0.55
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    for o in list(bpy.data.objects):
        if o.name.startswith("VER_"):
            bpy.data.objects.remove(o, do_unlink=True)

    sd = bpy.data.lights.new("VER_Sun", "SUN")
    sd.energy = 3.5; sd.angle = math.radians(1.5)
    sun = bpy.data.objects.new("VER_Sun", sd)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(46.0), math.radians(16.0), math.radians(-128.0))

    if not interior:
        bpy.ops.mesh.primitive_plane_add(size=180.0, location=uvz(8.0, 11.55, -0.02))
        g = bpy.context.active_object; g.name = "VER_Ground"
        gm = bpy.data.materials.new("VER_GM"); gm.use_nodes = True
        bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.28, 0.31, 0.25, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
        g.data.materials.append(gm)
    return sc, sun


def render_cam(sc, fn, loc, tgt, lens=30.0, ortho=None, rot_z=None, clip_start=0.08, clip_end=300.0):
    out_path = os.path.join(OUT_DIR, fn)
    for o in list(bpy.data.objects):
        if o.name.startswith("VER_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VER_Cam")
    cd.lens = lens; cd.clip_start = clip_start; cd.clip_end = clip_end
    if ortho:
        cd.type = "ORTHO"; cd.ortho_scale = ortho
    c = bpy.data.objects.new("VER_Cam", cd)
    sc.collection.objects.link(c)
    c.location = loc
    if rot_z is not None:
        c.rotation_euler = (0.0, 0.0, rot_z)
    else:
        c.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    sc.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print("Rendered:", fn, flush=True)


def run_renders():
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. Exterior independent views
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc, sun = setup_scene(840, 600, 18, interior=False)
    ext_shots = [
        ("ext_match_V2_west_front.png", uvz(-22.5, 11.55, 2.6), uvz(1.5, 11.55, 5.2), 36.0, None, None, (-128.0)),
        ("ext_match_V1_entry_closeup.png", uvz(-10.8, 9.20, 2.0), uvz(0.5, 11.55, 4.2), 30.0, None, None, (-128.0)),
        ("ext_match_V4_sw_oblique.png", uvz(-14.5, -14.5, 2.8), uvz(5.0, 8.50, 5.0), 34.0, None, None, (-135.0)),
        ("ext_nw_oblique.png", uvz(-14.5, 36.0, 4.2), uvz(6.0, 14.0, 4.8), 34.0, None, None, (-60.0)),
        ("ext_ne_rear_oblique.png", uvz(32.0, 32.0, 5.5), uvz(10.0, 13.0, 4.8), 34.0, None, None, (45.0)),
        ("ext_se_rear_oblique.png", uvz(32.0, -8.0, 5.0), uvz(10.5, 10.5, 4.8), 34.0, None, None, (135.0)),
        ("ext_roof_ortho.png", uvz(8.2, 11.55, 40.0), uvz(8.2, 11.55, 5.0), 35.0, 29.0, ANG_U, (-128.0)),
    ]
    for fn, loc, tgt, lens, ortho, rz, sun_z in ext_shots:
        sun.rotation_euler = (math.radians(46.0), math.radians(12.0), math.radians(sun_z))
        render_cam(sc, fn, loc, tgt, lens=lens, ortho=ortho, rot_z=rz)

    # 2. Interior eye-level views — 100% NATIVE LIGHTING
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc, sun = setup_scene(800, 580, 20, interior=True)
    sun.rotation_euler = (math.radians(46.0), math.radians(16.0), math.radians(-128.0))
    int_shots = [
        ("int_L1_foyer_stair.png", uvz(2.35, 11.00, 1.65), uvz(7.80, 13.40, 1.90), 22.0),
        ("int_L1_chapter_great_room.png", uvz(1.50, 2.00, 1.65), uvz(9.60, 4.65, 1.50), 22.0),
        ("int_L1_study_library.png", uvz(1.55, 21.35, 1.65), uvz(8.90, 17.50, 1.45), 22.0),
        ("int_L1_rec_game_room.png", uvz(15.20, 9.55, 1.65), uvz(12.00, 5.60, 1.10), 22.0),
        ("int_L1_dining_room.png", uvz(10.85, 13.35, 1.65), uvz(14.80, 15.80, 1.25), 22.0),
        ("int_L1_commercial_kitchen.png", uvz(15.30, 16.75, 1.65), uvz(11.20, 18.45, 1.25), 22.0),
        ("int_L2_dorm_suite.png", uvz(4.65, 5.65, 4.95), uvz(1.15, 4.10, 4.55), 22.0),
        ("int_L2_gang_bathroom.png", uvz(12.60, 11.55, 4.95), uvz(15.40, 11.45, 4.75), 21.0),
        ("int_L3_barrel_dormer_suite.png", uvz(4.90, 12.15, 8.05), uvz(0.35, 11.55, 7.90), 21.0),
    ]
    for fn, loc, tgt, lens in int_shots:
        render_cam(sc, fn, loc, tgt, lens=lens)

    # 3. Orthographic floor-plan cutaways via camera clip_start
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc, sun = setup_scene(780, 920, 14, interior=False)
    sun.rotation_euler = (math.radians(22.0), 0.0, math.radians(-128.0))
    sc.view_settings.exposure = 0.0
    cam_z = 50.0
    center = uvz(8.15, 11.55, 0.0)
    for fn, cut_z in (("cutaway_L1.png", 2.80), ("cutaway_L2.png", 5.90), ("cutaway_L3.png", 8.80)):
        render_cam(
            sc, fn,
            Vector((center.x, center.y, cam_z)),
            center,
            ortho=27.0,
            rot_z=ANG_U,
            clip_start=cam_z - cut_z,
            clip_end=cam_z + 10.0,
        )


if __name__ == "__main__":
    run_geometry_inspection()
    run_renders()
