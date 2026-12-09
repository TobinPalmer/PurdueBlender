"""Independent verifier geometry, portability, true-2D coplanar overlap, glazing, and 100%-native interior renderer for PUSH (r04)."""
import os
import json
import math
import hashlib
from collections import defaultdict, Counter
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BUILDING_ID = "massing_student_health_center_push_1200c3b"
ASSET_PATH = os.path.abspath(f"modular/buildings/{BUILDING_ID}.blend")
OUT_DIR = os.path.abspath(f"audit/{BUILDING_ID}/second_pass/review_r04/renders")
OUT_JSON = os.path.abspath(f"audit/{BUILDING_ID}/second_pass/review_r04/geometry_inspection.json")
EXPECTED_COL = f"Asset_{BUILDING_ID}"

CX, CY = -205.40750336305015, 330.6138910190393
ROT_DEG = -50.65699509691183
ROT_RAD = math.radians(ROT_DEG)
COS_R = math.cos(ROT_RAD)
SIN_R = math.sin(ROT_RAD)


def uvz_to_xyz(u, v, z):
    return Vector((CX + u * COS_R - v * SIN_R, CY + u * SIN_R + v * COS_R, z))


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

    packed_images = [img.name for img in bpy.data.images if img.packed_file is not None]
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

    # Exterior glazing obstruction raycast (separating glass vs non-glass faces across all meshes)
    ext_wall_bm = bmesh.new()
    glass_polys = []
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        mats = [m.name if m else "" for m in o.data.materials]
        bm_tmp = bmesh.new()
        bm_tmp.from_mesh(o.data)
        bm_tmp.transform(mw)
        bm_tmp.faces.ensure_lookup_table()
        glass_faces = []
        for f in bm_tmp.faces:
            mname = mats[f.material_index] if f.material_index < len(mats) else ""
            ml = mname.lower()
            if ("glass" in ml or "glaz" in ml) and "block" not in ml:
                glass_faces.append(f)
                if f.calc_area() > 0.15 and abs(f.normal.z) < 0.3:
                    glass_polys.append((o.name, f.index, f.calc_center_median().copy(), f.normal.copy(), f.calc_area(), mname))
        if glass_faces:
            bmesh.ops.delete(bm_tmp, geom=glass_faces, context="FACES")
        if len(bm_tmp.faces) > 0:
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
    print("PUSH r04 SHA256:", digest)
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
    sc.view_settings.exposure = 0.05 if interior else 0.0

    w = bpy.data.worlds.new("VER_PUSH_W")
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.58, 0.68, 0.82, 1.0)
    bg.inputs[1].default_value = 0.85
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    for o in list(bpy.data.objects):
        if o.name.startswith("VER_"):
            bpy.data.objects.remove(o, do_unlink=True)

    sd = bpy.data.lights.new("VER_Sun", "SUN")
    sd.energy = 3.2; sd.angle = math.radians(2.0)
    sun = bpy.data.objects.new("VER_Sun", sd)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48.0), math.radians(10.0), math.radians(42.0))

    if not interior:
        bpy.ops.mesh.primitive_plane_add(size=240.0, location=(CX, CY, -0.015))
        g = bpy.context.active_object; g.name = "VER_Ground"
        gm = bpy.data.materials.new("VER_GM"); gm.use_nodes = True
        bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.34, 0.35, 0.33, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
        g.data.materials.append(gm)
    return sc, sun


def render_cam(sc, fn, loc, tgt, lens=28.0, ortho=None, rot_z=None, rx=None, ry=None):
    for o in list(bpy.data.objects):
        if o.name.startswith("VER_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    if rx: sc.render.resolution_x = rx
    if ry: sc.render.resolution_y = ry
    cd = bpy.data.cameras.new("VER_Cam")
    cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 500.0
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
    sc.render.filepath = os.path.join(OUT_DIR, fn)
    bpy.ops.render.render(write_still=True)
    print("Rendered:", fn, flush=True)


def run_renders():
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. Exterior independent views matching Purdue Today 2020, IGIO 2023 & April 2026 GSV
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc, sun = setup_scene(780, 560, 12, interior=False)
    ext_shots = [
        ("ext_ne_entrance_plaza.png", uvz_to_xyz(+47.5, +31.5, 3.0), uvz_to_xyz(+15.5, +11.2, 5.2), 30.0, None, None, 780, 560),
        ("ext_sw_tower_facade.png",   uvz_to_xyz(-44.0, -30.0, 2.5), uvz_to_xyz(-11.0, -2.5,  6.5), 32.0, None, None, 780, 560),
        ("ext_sw_ramp_se_wing.png",   uvz_to_xyz(+2.5,  -25.5, 2.4), uvz_to_xyz(+21.0, -7.2,  3.2), 34.0, None, None, 780, 560),
        ("ext_nw_end_oblique.png",    uvz_to_xyz(-52.5, +17.0, 2.8), uvz_to_xyz(-29.5, +4.8,  6.2), 34.0, None, None, 780, 560),
        ("ext_se_oblique_full.png",   uvz_to_xyz(+58.0, -24.0, 14.0), uvz_to_xyz(+10.0, +0.0, 6.0), 30.0, None, None, 780, 560),
        ("ext_roof_ortho.png",        Vector((CX + 1.5, CY - 1.0, 58.0)), Vector((CX + 1.5, CY - 1.0, 0.0)), 35.0, 82.0, 0.0, 720, 720),
    ]
    for fn, loc, tgt, lens, ortho, rz, rx, ry in ext_shots:
        render_cam(sc, fn, loc, tgt, lens=lens, ortho=ortho, rot_z=rz, rx=rx, ry=ry)

    # 2. Interior eye-level views — 100% NATIVE LIGHTING (ZERO injected studio lights!)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc, sun = setup_scene(760, 540, 12, interior=True)
    int_shots = [
        ("int_se_main_lobby.png",           uvz_to_xyz(+19.0, +13.1, 2.15), uvz_to_xyz(+30.5, +9.4,  1.65), 22.0),
        ("int_f1_spine_corridor.png",       uvz_to_xyz(-20.0, +4.75, 3.05), uvz_to_xyz(+22.0, +4.75, 2.90), 24.0),
        ("int_f1_exam_room.png",            uvz_to_xyz(-1.3,  +10.9, 3.02), uvz_to_xyz(-4.7,  +7.3,  2.40), 22.0),
        ("int_se_radiology_xray.png",       uvz_to_xyz(+27.5, -14.6, 3.12), uvz_to_xyz(+23.3, -9.2,  2.55), 22.0),
        ("int_se_labcorp_pharmacy.png",     uvz_to_xyz(+28.8, -14.2, 3.05), uvz_to_xyz(+32.3, -4.5,  2.60), 22.0),
        ("int_nw_glassblock_stairwell.png", uvz_to_xyz(-23.5, +2.65, 6.62), uvz_to_xyz(-26.1, -2.35, 5.75), 22.0),
        ("int_f2_caps_lounge.png",          uvz_to_xyz(+17.4, +7.25, 6.65), uvz_to_xyz(+5.5,  +9.55, 6.30), 22.0),
        ("int_f3_boardroom.png",            uvz_to_xyz(+2.6,  +10.9, 10.25), uvz_to_xyz(-5.2, +7.95, 9.70), 22.0),
    ]
    for fn, loc, tgt, lens in int_shots:
        render_cam(sc, fn, loc, tgt, lens=lens)

    # 3. Independent bisected orthographic floor cutaways (F3 -> F2 -> F1)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc, sun = setup_scene(900, 560, 10, interior=False)
    sc.view_settings.exposure = -0.15
    col = bpy.data.collections.get(EXPECTED_COL)
    for o in list(bpy.data.objects):
        if o.type == "LIGHT" and o.name != "VER_Sun":
            o.hide_render = True
    for fl, z_cut in ((3, 11.15), (2, 7.55), (1, 3.95)):
        for o in list(col.all_objects):
            if o.type != "MESH":
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.bisect_plane(
                bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0),
                clear_outer=True, clear_inner=False
            )
            bm.to_mesh(o.data)
            bm.free()
            o.data.update()
        render_cam(sc, f"cutaway_floor_{fl}.png", uvz_to_xyz(-0.5, +0.5, 45.0), uvz_to_xyz(-0.5, +0.5, 0.0), ortho=78.0, rot_z=ROT_RAD)


if __name__ == "__main__":
    run_geometry_inspection()
    run_renders()
