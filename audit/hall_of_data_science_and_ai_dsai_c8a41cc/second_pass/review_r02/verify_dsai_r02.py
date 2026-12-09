"""Independent verifier geometry, GIS, portability, clipping, and 100%-native interior renderer for DSAI (r02)."""
import os
import json
import math
import hashlib
from collections import defaultdict, Counter
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_PATH = os.path.abspath("modular/buildings/massing_hall_of_data_science_and_ai_dsai_c8a41cc.blend")
GIS_PATH = os.path.abspath("audit/massing_hall_of_data_science_and_ai_dsai_c8a41cc/second_pass/sources/purdue_arcgis_FID196.json")
OUT_DIR = os.path.abspath("audit/massing_hall_of_data_science_and_ai_dsai_c8a41cc/second_pass/review_r02/renders")
OUT_JSON = os.path.abspath("audit/massing_hall_of_data_science_and_ai_dsai_c8a41cc/second_pass/review_r02/geometry_inspection.json")
EXPECTED_COL = "Asset_massing_hall_of_data_science_and_ai_dsai_c8a41cc"

P0_X, P0_Y = -105.10555549211085, 139.66237598145653
UX, UY = 0.7648482493860583, 0.6442105514590712
VX, VY = -0.6442105514590712, 0.7648482493860583


def uvz(u, v, z):
    return Vector((P0_X + UX * u + VX * v, P0_Y + UY * u + VY * v, z))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def lonlat_to_campus(lon, lat):
    x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274))
    y = (lat - 40.4274) * 111040.0
    return (x, y)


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
    ring = None
    if "geometry" in gis_data and "rings" in gis_data["geometry"]:
        ring = gis_data["geometry"]["rings"][0]
    elif gis_data.get("features"):
        ring = gis_data["features"][0]["geometry"]["rings"][0]
    gis_xy = []
    if ring and abs(ring[0][0]) < 180 and abs(ring[0][1]) < 90:
        gis_xy = [lonlat_to_campus(p[0], p[1]) for p in ring[:-1]]

    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    col = bpy.data.collections.get(EXPECTED_COL)
    objs = list(col.all_objects) if col else []
    leaked = [o.name for o in bpy.data.objects if o not in objs]
    mn, mx = get_world_bbox(objs)

    total_verts = 0
    total_faces = 0
    light_count = 0
    mesh_count = 0
    wall_xy = []
    obj_summary = []
    for o in objs:
        if o.type == "LIGHT":
            light_count += 1
            obj_summary.append({
                "name": o.name, "type": o.type, "light_type": o.data.type,
                "energy": round(o.data.energy, 2),
                "visible_camera": o.visible_camera, "visible_glossy": o.visible_glossy,
            })
            continue
        if o.type != "MESH":
            obj_summary.append({"name": o.name, "type": o.type})
            continue
        mesh_count += 1
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        mw = o.matrix_world
        bmn, bmx = get_world_bbox([o])
        obj_summary.append({
            "name": o.name, "verts": len(o.data.vertices), "faces": len(o.data.polygons),
            "bmin": [round(v, 3) for v in bmn], "bmax": [round(v, 3) for v in bmx],
        })
        if any(k in o.name.lower() for k in ("wall", "brick", "pier", "plinth", "porte", "ext")):
            for v in o.data.vertices:
                w = mw @ v.co
                if w.z <= 13.0:
                    wall_xy.append((w.x, w.y))

    gis_errs = []
    if gis_xy and wall_xy:
        for idx, (gx, gy) in enumerate(gis_xy):
            d = min(math.hypot(wx - gx, wy - gy) for wx, wy in wall_xy)
            gis_errs.append({"vertex": idx, "gis_xy": [round(gx, 3), round(gy, 3)], "nearest_m": round(d, 4)})

    packed_images = [img.name for img in bpy.data.images if img.packed_file is not None]
    unpacked_images = [
        {"name": img.name, "filepath": img.filepath}
        for img in bpy.data.images if img.source == "FILE" and img.packed_file is None
    ]
    libraries = [lib.filepath for lib in bpy.data.libraries]

    # Coplanar same-normal z-fighting check across all meshes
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
    diff_mat_zfight = []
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
                        if len(diff_mat_zfight) < 35:
                            diff_mat_zfight.append({
                                "a": f"{fi[0]}:{fi[2]}", "b": f"{fj[0]}:{fj[2]}",
                                "plane_dist": round(dplane, 5),
                                "overlap": [round(ov[0], 3), round(ov[1], 3)],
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
        is_wall_or_slab = any(k in o.name.lower() for k in ("wall", "slab", "floor", "brick", "partition", "core"))
        bm_tmp = bmesh.new()
        bm_tmp.from_mesh(o.data)
        bm_tmp.transform(mw)
        bm_tmp.faces.ensure_lookup_table()
        if has_glass and ("win" in o.name.lower() or "glass" in o.name.lower() or "glaz" in o.name.lower() or "ext" in o.name.lower()):
            for f in bm_tmp.faces:
                mname = mats[f.material_index] if f.material_index < len(mats) else ""
                if ("glass" in mname.lower() or "glaz" in mname.lower()) and f.calc_area() > 0.15 and abs(f.normal.z) < 0.3:
                    glass_polys.append((o.name, f.index, f.calc_center_median().copy(), f.normal.copy(), f.calc_area(), mname))
        if is_wall_or_slab and not ("glass" in o.name.lower() or "railing" in o.name.lower()):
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
            hit, hn, hidx, dist = bvh_w.ray_cast(c + n * (sign * 0.03), n * sign, 0.30)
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
        "leaked_objects": leaked,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "bounds_min": [round(v, 4) for v in mn],
        "bounds_max": [round(v, 4) for v in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "gis_vertex_count": len(gis_errs),
        "max_gis_error_m": max((e["nearest_m"] for e in gis_errs), default=None),
        "gis_errs_over_02m": [e for e in gis_errs if e["nearest_m"] > 0.2],
        "packed_images": packed_images,
        "unpacked_external_images": unpacked_images,
        "external_libraries": libraries,
        "same_normal_coplanar_total": sum(same_norm_pairs.values()),
        "same_normal_coplanar_top": dict(same_norm_pairs.most_common(25)),
        "diff_material_coplanar_total": diff_mat_total,
        "diff_material_zfight_samples": diff_mat_zfight,
        "glazing_checked": len(glass_polys),
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_sample": blocked[:25],
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("DSAI r02 SHA256:", digest)
    print("Collection:", col is not None, "Objects:", len(objs), "Meshes:", mesh_count, "Lights:", light_count, "Leaked:", len(leaked))
    print("Bounds:", report["bounds_min"], "..", report["bounds_max"], "Size:", report["size_m"])
    print("GIS vertices:", len(gis_errs), "Max GIS err:", report["max_gis_error_m"])
    print("Packed imgs:", packed_images, "Unpacked:", len(unpacked_images))
    print("Same-normal coplanar:", report["same_normal_coplanar_total"], "Diff-mat:", diff_mat_total)
    print("Glazing checked:", len(glass_polys), "Blocked:", len(blocked))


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
    sc.cycles.transparent_max_bounces = 4
    sc.cycles.use_light_tree = False
    sc.cycles.sample_clamp_indirect = 3.0
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.view_settings.view_transform = "AgX" if interior else "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.05 if interior else -0.35

    w = bpy.data.worlds.new("VER_DSAI_W")
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.64, 0.75, 0.88, 1.0)
    bg.inputs[1].default_value = 0.75
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    for o in list(bpy.data.objects):
        if o.name.startswith("VER_"):
            bpy.data.objects.remove(o, do_unlink=True)

    sd = bpy.data.lights.new("VER_Sun", "SUN")
    sd.energy = 2.8; sd.angle = math.radians(2.0)
    sun = bpy.data.objects.new("VER_Sun", sd)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48), 0.0, math.radians(-145))

    if not interior:
        pc = uvz(27.5, 23.5, -0.02)
        bpy.ops.mesh.primitive_plane_add(size=320.0, location=pc)
        g = bpy.context.active_object; g.name = "VER_Ground"
        gm = bpy.data.materials.new("VER_GM"); gm.use_nodes = True
        bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.34, 0.36, 0.32, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
        g.data.materials.append(gm)
    return sc


def render_cam(sc, fn, loc, tgt, lens=28.0, ortho=None, clip_start=0.08):
    for o in list(bpy.data.objects):
        if o.name.startswith("VER_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VER_Cam")
    cd.lens = lens; cd.clip_start = clip_start; cd.clip_end = 1000.0
    if ortho:
        cd.type = "ORTHO"; cd.ortho_scale = ortho
    c = bpy.data.objects.new("VER_Cam", cd)
    sc.collection.objects.link(c)
    c.location = loc
    c.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    sc.render.filepath = os.path.join(OUT_DIR, fn)
    bpy.ops.render.render(write_still=True)
    print("Rendered:", fn, flush=True)


def run_renders():
    os.makedirs(OUT_DIR, exist_ok=True)

    # 1. Exterior independent views
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(780, 500, 12, interior=False)
    ext_shots = [
        ("ext_match_west_corner.png", uvz(-22.0, 52.0, 2.2), uvz(14.0, 22.0, 6.2), 28.0, None),
        ("ext_detail_sw_portal.png", uvz(-10.5, 19.2, 2.3), uvz(0.0, 19.2, 3.6), 34.0, None),
        ("ext_match_nw_junction.png", uvz(24.0, 58.0, 2.0), uvz(39.0, 41.0, 6.2), 28.0, None),
        ("ext_match_se_canopy.png", uvz(28.0, -14.0, 2.2), uvz(22.0, 12.0, 6.0), 28.0, None),
        ("ext_match_greenroof.png", uvz(20.5, 9.5, 6.6), uvz(38.0, 12.2, 7.6), 24.0, None),
        ("ext_match_ne_1929.png", uvz(80.0, 24.0, 5.5), uvz(52.0, 25.5, 6.5), 30.0, None),
        ("ext_roof_ortho.png", uvz(27.5, 23.5, 90.0), uvz(27.5, 23.5, 0.0), 35.0, 82.0),
    ]
    for fn, loc, tgt, lens, ortho in ext_shots:
        render_cam(sc, fn, loc, tgt, lens=lens, ortho=ortho)

    # 2. Interior eye-level views — 100% NATIVE ASSET LIGHTING (ZERO injected fill lights!)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(760, 480, 12, interior=True)
    int_shots = [
        ("int_native_lobby.png", uvz(21.5, 8.6, 2.05), uvz(20.8, 17.5, 1.55), 22.0),
        ("int_amphitheater_stair.png", uvz(17.4, 15.6, 2.05), uvz(21.4, 24.5, 2.75), 21.0),
        ("int_colloquium_doors.png", uvz(27.0, 17.2, 2.10), uvz(30.2, 10.5, 1.80), 22.0),
        ("int_datacenter_l1.png", uvz(42.8, 34.0, 2.00), uvz(43.2, 41.2, 1.72), 20.0),
        ("int_greenroof_lounge.png", uvz(28.8, 17.4, 6.75), uvz(22.5, 11.8, 6.25), 21.0),
        ("int_neighborhood_l2.png", uvz(9.6, 23.2, 6.75), uvz(4.8, 32.5, 6.35), 22.0),
        ("int_work_cafe_l3.png", uvz(27.4, 16.8, 10.75), uvz(21.0, 22.8, 10.25), 22.0),
        ("int_east_stair_l3.png", uvz(40.1, 23.6, 10.85), uvz(44.5, 26.4, 11.40), 20.0),
    ]
    for fn, loc, tgt, lens in int_shots:
        render_cam(sc, fn, loc, tgt, lens=lens)

    # 3. Independent orthographic floor cutaways (L3 -> L2 -> L1)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(820, 700, 10, interior=False)
    sc.view_settings.exposure = -0.25
    col = bpy.data.collections.get(EXPECTED_COL)
    for o in list(bpy.data.objects):
        if o.type == "LIGHT" and o.name != "VER_Sun":
            o.hide_render = True
    plan_center = uvz(27.5, 23.5, 0.0)
    for fn, z_slice in [("cutaway_l3.png", 11.45), ("cutaway_l2.png", 7.65), ("cutaway_l1.png", 3.45)]:
        for o in list(col.all_objects):
            if o.type != "MESH":
                continue
            if any(o.name.startswith(p) for p in ("DSAI_ExtRoof_TileRoof", "DSAI_ExtRoof_FlatRoof", "DSAI_ExtRoof_DarkBronze", "DSAI_IntCeil")):
                o.hide_render = True
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.bisect_plane(
                bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                plane_co=(0.0, 0.0, z_slice), plane_no=(0.0, 0.0, 1.0),
                clear_outer=True, clear_inner=False
            )
            bm.to_mesh(o.data)
            bm.free()
            o.data.update()
        render_cam(sc, fn, Vector((plan_center.x, plan_center.y, 42.0)), Vector((plan_center.x, plan_center.y, 0.0)), ortho=78.0)


if __name__ == "__main__":
    run_geometry_inspection()
    run_renders()
