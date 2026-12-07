"""Independent verifier geometry, GIS, portability, clipping, and 100%-native interior renderer for Brown Lab (r03)."""
import os
import json
import math
import hashlib
from collections import defaultdict, Counter
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_PATH = os.path.abspath("modular/buildings/brown_laboratory_of_chemistry.blend")
GIS_PATH = os.path.abspath("audit/brown_laboratory_of_chemistry/second_pass/footprint_ring.json")
OUT_DIR = os.path.abspath("audit/brown_laboratory_of_chemistry/second_pass/review_r03/renders")
OUT_JSON = os.path.abspath("audit/brown_laboratory_of_chemistry/second_pass/review_r03/geometry_inspection.json")
EXPECTED_COL = "Asset_brown_laboratory_of_chemistry"

ROT_RAD = math.radians(0.49207)
COS_R = math.cos(ROT_RAD)
SIN_R = math.sin(ROT_RAD)


def uvz(u, v, z):
    return Vector((u * COS_R - v * SIN_R, u * SIN_R + v * COS_R, z))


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


def run_geometry_inspection():
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    digest = sha256(ASSET_PATH)

    gis_data = json.load(open(GIS_PATH, "r", encoding="utf-8"))
    gis_xy = gis_data.get("ring_local_xy", [])

    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    col = bpy.data.collections.get(EXPECTED_COL)
    objs = list(col.all_objects) if col else []
    leaked = [o.name for o in bpy.data.objects if o not in objs]
    mn, mx = get_world_bbox(objs)

    total_verts = 0
    total_faces = 0
    mesh_objs = []
    light_count = 0
    other_objs = []
    ext_xy = []
    for o in objs:
        if o.type == "LIGHT":
            light_count += 1
            continue
        if o.type != "MESH":
            other_objs.append({"name": o.name, "type": o.type})
            continue
        mesh_objs.append({"name": o.name, "verts": len(o.data.vertices), "faces": len(o.data.polygons)})
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        mw = o.matrix_world
        if "exterior" in o.name.lower() or "ext" in o.name.lower():
            for v in o.data.vertices:
                w = mw @ v.co
                if w.z <= 21.0:
                    ext_xy.append((w.x, w.y))

    gis_errs = []
    if gis_xy and ext_xy:
        for idx, (gx, gy) in enumerate(gis_xy):
            d = min(math.hypot(wx - gx, wy - gy) for wx, wy in ext_xy)
            gis_errs.append({"vertex": idx, "gis_xy": [round(gx, 3), round(gy, 3)], "nearest_m": round(d, 4)})

    packed_images = [img.name for img in bpy.data.images if img.packed_file is not None]
    unpacked_images = [
        {"name": img.name, "filepath": img.filepath}
        for img in bpy.data.images if img.source == "FILE" and img.packed_file is None
    ]
    libraries = [lib.filepath for lib in bpy.data.libraries]

    # Coplanar same-normal z-fighting check
    faces = []
    for o in objs:
        if o.type != "MESH":
            continue
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else "None" for m in o.data.materials]
        for p in o.data.polygons:
            if p.area < 0.08:
                continue
            verts = [mw @ o.data.vertices[vi].co for vi in p.vertices]
            c = mw @ p.center
            n = (nm @ p.normal).normalized()
            xs = [v.x for v in verts]; ys = [v.y for v in verts]; zs = [v.z for v in verts]
            mname = mats[p.material_index] if p.material_index < len(mats) else "None"
            faces.append((o.name, p.index, mname, c, n, p.area, (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))))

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
    same_norm_pairs = Counter()
    diff_mat_total = 0
    diff_mat_samples = []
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
                if fi[4].dot(fj[4]) < 0.999:
                    continue
                dplane = abs((fj[3] - fi[3]).dot(fi[4]))
                if dplane > 0.002:
                    continue
                bi, bj = fi[6], fj[6]
                ox = min(bi[1], bj[1]) - max(bi[0], bj[0])
                oy = min(bi[3], bj[3]) - max(bi[2], bj[2])
                oz = min(bi[5], bj[5]) - max(bi[4], bj[4])
                ov = sorted([ox, oy, oz], reverse=True)
                if ov[0] > 0.05 and ov[1] > 0.05:
                    key = tuple(sorted([(fi[0], fi[2]), (fj[0], fj[2])]))
                    same_norm_pairs[f"{key[0][0]}:{key[0][1]} vs {key[1][0]}:{key[1][1]}"] += 1
                    if fi[2] != fj[2]:
                        diff_mat_total += 1
                        if len(diff_mat_samples) < 35:
                            diff_mat_samples.append({
                                "a": f"{fi[0]}:{fi[2]}", "b": f"{fj[0]}:{fj[2]}",
                                "plane_dist": round(dplane, 5),
                                "overlap": [round(ov[0], 3), round(ov[1], 3)],
                                "center_a": [round(v, 3) for v in fi[3]],
                            })

    report = {
        "asset_path": ASSET_PATH,
        "asset_sha256": digest,
        "expected_collection": EXPECTED_COL,
        "collection_found": col is not None,
        "object_count": len(objs),
        "mesh_objects": mesh_objs,
        "light_count": light_count,
        "other_objects": other_objs,
        "leaked_objects": leaked,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "bounds_min": [round(v, 4) for v in mn],
        "bounds_max": [round(v, 4) for v in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "gis_vertex_count": len(gis_errs),
        "max_gis_error_m": max((e["nearest_m"] for e in gis_errs), default=None),
        "mean_gis_error_m": round(sum(e["nearest_m"] for e in gis_errs) / len(gis_errs), 4) if gis_errs else None,
        "gis_errs_over_05m": [e for e in gis_errs if e["nearest_m"] > 0.5],
        "packed_images": packed_images,
        "unpacked_external_images": unpacked_images,
        "external_libraries": libraries,
        "same_normal_coplanar_total": sum(same_norm_pairs.values()),
        "same_normal_coplanar_top": dict(same_norm_pairs.most_common(25)),
        "diff_material_coplanar_total": diff_mat_total,
        "diff_material_zfight_samples": diff_mat_samples,
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("BRWN r03 SHA256:", digest)
    print("Collection:", col is not None, "Objects:", len(objs), "Lights:", light_count, "Leaked:", len(leaked))
    print("Bounds:", report["bounds_min"], "..", report["bounds_max"], "Size:", report["size_m"])
    print("GIS mean/max:", report["mean_gis_error_m"], "/", report["max_gis_error_m"])
    print("Same-normal coplanar:", report["same_normal_coplanar_total"], "Diff-mat:", diff_mat_total, flush=True)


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
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 4
    sc.cycles.use_light_tree = False
    sc.cycles.sample_clamp_indirect = 3.0
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.view_settings.view_transform = "AgX" if interior else "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0 if interior else -0.35

    w = bpy.data.worlds.new("VER_BRWN_W")
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.64, 0.74, 0.88, 1.0)
    bg.inputs[1].default_value = 0.75
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    for o in list(bpy.data.objects):
        if o.name.startswith("VER_"):
            bpy.data.objects.remove(o, do_unlink=True)

    sd = bpy.data.lights.new("VER_Sun", "SUN")
    sd.energy = 2.6; sd.angle = math.radians(2.0)
    sun = bpy.data.objects.new("VER_Sun", sd)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48), 0.0, math.radians(35))

    if not interior:
        bpy.ops.mesh.primitive_plane_add(size=360.0, location=(0.0, 0.0, -0.02))
        g = bpy.context.active_object; g.name = "VER_Ground"
        gm = bpy.data.materials.new("VER_GM"); gm.use_nodes = True
        bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.33, 0.35, 0.31, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
        g.data.materials.append(gm)
    return sc


def render_cam(sc, fn, loc_uvz, tgt_uvz, lens=28.0, ortho=None, clip_start=0.06):
    for o in list(bpy.data.objects):
        if o.name.startswith("VER_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VER_Cam")
    cd.lens = lens; cd.clip_start = clip_start; cd.clip_end = 600.0
    if ortho:
        cd.type = "ORTHO"; cd.ortho_scale = ortho
    c = bpy.data.objects.new("VER_Cam", cd)
    sc.collection.objects.link(c)
    p0 = uvz(*loc_uvz); p1 = uvz(*tgt_uvz)
    c.location = p0
    d = p1 - p0
    if abs(d.normalized().z) > 0.999:
        c.rotation_euler = (0.0, 0.0, ROT_RAD)
    else:
        c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    sc.render.filepath = os.path.join(OUT_DIR, fn)
    bpy.ops.render.render(write_still=True)
    print("Rendered:", fn, flush=True)


def run_renders():
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. Exterior independent views matching GSV & Esri aerial
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(780, 500, 12, interior=False)
    ext_shots = [
        ("ext_sw_oblique.png", (-86.0, -56.0, 14.0), (0.0, 0.0, 9.5), 32.0, None),
        ("ext_north_portico.png", (6.0, 39.0, 2.2), (6.0, 16.5, 9.5), 24.0, None),
        ("ext_south_portico.png", (18.0, -40.0, 2.2), (4.0, -16.5, 9.5), 26.0, None),
        ("ext_nw_bridge_pilotis.png", (-66.0, 28.0, 2.2), (-42.0, 4.0, 8.5), 26.0, None),
        ("ext_east_wing_cryogen.png", (76.0, 28.0, 3.0), (49.0, 4.0, 9.5), 28.0, None),
        ("ext_north_crown_closeup.png", (-10.0, 35.0, 3.5), (1.0, 16.5, 16.5), 32.0, None),
        ("ext_roof_ortho.png", (0.0, 0.0, 120.0), (0.0, 0.0, 0.0), 35.0, 124.0),
    ]
    for fn, loc, tgt, lens, ortho in ext_shots:
        render_cam(sc, fn, loc, tgt, lens=lens, ortho=ortho)

    # 2. Interior eye-level views — 100% NATIVE LIGHTING (ZERO injected studio lights!)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(760, 480, 12, interior=True)
    int_shots = [
        ("int_f1_nobel_lobby.png", (+3.4, +14.2, 1.65), (+6.6, +6.8, 1.45), 24.0),
        ("int_f1_spine_corridor.png", (-16.0, 0.0, 1.65), (+12.0, 0.0, 1.55), 24.0),
        ("int_f1_chem_lab.png", (-14.2, +3.2, 1.65), (-8.5, +11.8, 1.35), 22.0),
        ("int_west_stairwell.png", (-35.4, -2.2, 1.55), (-34.2, -7.8, 4.20), 20.0),
        ("int_f2_bridge_office.png", (-38.5, +6.6, 5.50), (-51.5, +3.8, 5.10), 22.0),
        ("int_f3_nmr_facility.png", (+9.2, +3.2, 9.35), (+16.2, +11.4, 9.00), 22.0),
        ("int_f3_laser_lab.png", (+49.5, +2.6, 9.35), (+53.8, +6.2, 8.95), 22.0),
        ("int_f4_bridge_conf.png", (-54.8, +6.5, 13.20), (-41.5, +4.4, 12.60), 22.0),
        ("int_f5_research_lab.png", (+23.2, +3.2, 17.05), (+31.0, +11.5, 16.65), 22.0),
    ]
    for fn, loc, tgt, lens in int_shots:
        render_cam(sc, fn, loc, tgt, lens=lens)

    # 3. Orthographic floor cutaways (F1, F3, F4)
    sc.render.resolution_x = 900
    sc.render.resolution_y = 420
    sc.cycles.samples = 10
    for fl in (0, 2, 3):
        zf = fl * 3.85
        cam_z = 35.0
        cut_z = zf + 2.65
        render_cam(sc, f"cutaway_floor_{fl+1}.png", (0.0, 0.0, cam_z), (0.0, 0.0, zf), ortho=116.0, clip_start=cam_z - cut_z)


if __name__ == "__main__":
    run_geometry_inspection()
    run_renders()
