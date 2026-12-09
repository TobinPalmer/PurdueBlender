"""Independent verifier geometry, portability, true-2D coplanar overlap, glazing, and 100%-native interior renderer for Hampton Hall (HAMP r04)."""
import os
import json
import math
import hashlib
from collections import defaultdict, Counter
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BUILDING_ID = "massing_hampton_hall_of_civil_engineering_hamp_9715f0e"
ASSET_PATH = os.path.abspath(f"modular/buildings/{BUILDING_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{BUILDING_ID}/second_pass/review_r04/renders")
OUT_JSON = os.path.abspath(f"audit/{BUILDING_ID}/second_pass/review_r04/geometry_inspection.json")
EXPECTED_COL = f"Asset_{BUILDING_ID}"

CX = -94.5281
CY = 317.6418
THETA = math.radians(39.3064)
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

    # True 2D in-plane SAT coplanar overlap check
    faces = []
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "None" for m in o.data.materials]
        for p in o.data.polygons:
            if p.area < 0.05:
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
                if dplane > 0.002:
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
        is_opaque_struct = any(k in o.name.lower() for k in ("wall", "slab", "floor", "brick", "partition", "core", "masonry", "shell", "roof", "plaster", "interior", "ext"))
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
    print("HAMP r04 SHA256:", digest)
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
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.cycles.use_light_tree = False
    sc.cycles.sample_clamp_indirect = 4.0
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.25 if interior else 0.0

    w = bpy.data.worlds.new("VER_HAMP_W")
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.56, 0.66, 0.82, 1.0)
    bg.inputs[1].default_value = 0.80
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    for o in list(bpy.data.objects):
        if o.name.startswith("VER_"):
            bpy.data.objects.remove(o, do_unlink=True)

    sd = bpy.data.lights.new("VER_Sun", "SUN")
    sd.energy = 3.4; sd.angle = math.radians(1.5)
    sun = bpy.data.objects.new("VER_Sun", sd)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(90.0 - 38.0), 0.0, math.radians(225.0))

    if not interior:
        bpy.ops.mesh.primitive_plane_add(size=450.0, location=(CX, CY, -0.02))
        g = bpy.context.active_object; g.name = "VER_Ground"
        gm = bpy.data.materials.new("VER_GM"); gm.use_nodes = True
        bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.34, 0.35, 0.33, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
        g.data.materials.append(gm)
    return sc, sun


def render_cam(sc, fn, loc, tgt, lens=28.0, ortho=None, rot_z=None, clip_start=0.08, clip_end=500.0):
    out_path = os.path.join(OUT_DIR, fn)
    if os.environ.get("SKIP_EXISTING") == "1" and os.path.exists(out_path) and os.path.getsize(out_path) > 10000:
        print("Skipping existing:", fn, flush=True)
        return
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
    sc, sun = setup_scene(780, 520, 12, interior=False)
    ext_shots = [
        ("ext_match_H1_sw_portal.png", to_world(-47.0, -21.5, 2.6), to_world(-26.5, -5.0, 7.6), 28.0, None, None, 230.0),
        ("ext_match_H2_portal_closeup.png", to_world(-43.5, -6.2, 3.2), to_world(-27.6, -6.2, 6.8), 32.0, None, None, 230.0),
        ("ext_match_CE_back_ne_gable.png", to_world(52.0, 22.0, 3.8), to_world(24.0, 32.0, 9.5), 26.0, None, None, 60.0),
        ("ext_green_roof_courtyard.png", to_world(42.0, -30.0, 26.0), to_world(8.0, -10.0, 8.5), 28.0, None, None, 210.0),
        ("ext_se_lwing_corner.png", to_world(-44.0, -74.0, 5.0), to_world(-8.0, -42.0, 9.5), 28.0, None, None, 185.0),
        ("ext_nw_wing_oblique.png", to_world(-52.0, 56.0, 18.0), to_world(-4.0, 26.0, 9.0), 28.0, None, None, 315.0),
        ("ext_roof_ortho.png", Vector((CX + 3.0 * UX + 2.0 * VX, CY + 3.0 * UY + 2.0 * VY, 130.0)), to_world(3.0, 2.0, 0.0), 35.0, 124.0, THETA, 210.0),
    ]
    for fn, loc, tgt, lens, ortho, rz, sun_az in ext_shots:
        sun.rotation_euler = (math.radians(90.0 - 38.0), 0.0, math.radians(sun_az))
        render_cam(sc, fn, loc, tgt, lens=lens, ortho=ortho, rot_z=rz)

    # 2. Interior eye-level views — 100% NATIVE LIGHTING
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc, sun = setup_scene(760, 480, 12, interior=True)
    sun.rotation_euler = (math.radians(90.0 - 36.0), 0.0, math.radians(225.0))
    int_shots = [
        ("int_wood_commons_atrium.png", to_world(-12.5, -10.5, 2.2), to_world(-24.5, -4.0, 3.2), 20.0),
        ("int_wood_commons_stair.png", to_world(-24.5, -2.5, 2.0), to_world(-12.5, -9.5, 2.8), 20.0),
        ("int_highbay_crane_lab3.png", to_world(15.2, -14.2, 2.4), to_world(27.5, -6.5, 3.2), 18.0),
        ("int_conner_lab2.png", to_world(7.0, -4.2, 1.75), to_world(10.5, -16.5, 1.5), 20.0),
        ("int_lab1_seminar.png", to_world(-3.8, -5.0, 1.70), to_world(3.5, 0.8, 1.4), 20.0),
        ("int_swanlund_curved_vestibule.png", to_world(3.8, -14.5, 1.65), to_world(-2.8, -9.5, 1.4), 20.0),
        ("int_hamp1144_auditorium.png", to_world(-23.5, -31.2, 2.65), to_world(-15.5, -17.5, 1.5), 18.0),
        ("int_hamp3144_itap_lab.png", to_world(-24.2, -32.0, 9.85), to_world(-14.5, -20.0, 9.0), 20.0),
        ("int_greenroof_lounge_f2.png", to_world(3.5, 10.8, 9.65), to_world(7.5, -3.5, 9.1), 22.0),
        ("int_ne_glazed_stairwell.png", to_world(24.0, 27.6, 5.65), to_world(27.8, 30.8, 6.4), 19.0),
    ]
    for fn, loc, tgt, lens in int_shots:
        render_cam(sc, fn, loc, tgt, lens=lens)

    # 3. Orthographic cutaway floor plans (Ground, F1, F2, F3) via camera clip_start
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc, sun = setup_scene(780, 780, 10, interior=False)
    sun.rotation_euler = (math.radians(90.0 - 68.0), 0.0, math.radians(205.0))
    sc.view_settings.exposure = -0.15
    cam_z = 90.0
    center_xy = to_world(3.0, 2.0, 0.0)
    for fl, fn in ((0, "cutaway_ground.png"), (1, "cutaway_f1.png"), (2, "cutaway_f2.png"), (3, "cutaway_f3.png")):
        cut_z = fl * 4.00 + 2.75
        render_cam(
            sc, fn,
            Vector((center_xy.x, center_xy.y, cam_z)),
            center_xy,
            ortho=118.0,
            rot_z=THETA,
            clip_start=cam_z - cut_z,
            clip_end=cam_z + 10.0,
        )


if __name__ == "__main__":
    if os.environ.get("SKIP_INSPECT") != "1":
        run_geometry_inspection()
    run_renders()
