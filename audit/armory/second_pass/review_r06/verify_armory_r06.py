"""Independent second-pass geometry checker & verification renderer for Purdue Armory (r06)."""
import os
import json
import math
import hashlib
import bpy
import bmesh
from collections import defaultdict, Counter
from mathutils import Vector

ASSET_PATH = os.path.abspath("modular/buildings/armory.blend")
GIS_PATH = os.path.abspath("audit/armory/purdue_gis_feature_207.json")
REV_DIR = os.path.abspath("audit/armory/second_pass/review_r06")
OUT_DIR = os.path.join(REV_DIR, "renders")
OUT_JSON = os.path.join(REV_DIR, "geometry_inspection.json")
EXPECTED_COL = "Asset_armory"
PLACEMENT_ORIGIN = (-208.7750015258789, 68.34999656677246)

CX = -9.7972
X0, X1 = -35.2351, 15.6408
Y0, Y1 = -43.9673, 44.6450
Y_HH = Y0 + 13.80


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def lonlat_to_local(lon, lat):
    wx = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274))
    wy = (lat - 40.4274) * 111040.0
    return (wx - PLACEMENT_ORIGIN[0], wy - PLACEMENT_ORIGIN[1])


def merc_to_local(mx, my):
    lon = (mx / 20037508.34) * 180.0
    lat = math.degrees(2.0 * math.atan(math.exp((my / 20037508.34) * math.pi)) - math.pi / 2.0)
    return lonlat_to_local(lon, lat)


def get_world_bbox(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type not in {"MESH", "CURVE", "FONT"}:
            continue
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            w = oe.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    return mn, mx


def run_inspection():
    digest = sha256(ASSET_PATH)
    gis_data = json.load(open(GIS_PATH))
    feats = gis_data.get("query_response", gis_data).get("features", [])
    gis_xy = [merc_to_local(p[0], p[1]) for p in feats[0]["geometry"]["rings"][0][:-1]]

    col = bpy.data.collections.get(EXPECTED_COL)
    objs = list(col.all_objects) if col else []
    leaked = [o.name for o in bpy.data.objects if o not in objs]
    mn, mx = get_world_bbox(objs)

    total_verts = 0; total_faces = 0
    mesh_objs = []; light_objs = []; other_objs = []
    ext_xy = []
    for o in objs:
        if o.type == "MESH":
            mesh_objs.append(o.name)
            total_verts += len(o.data.vertices)
            total_faces += len(o.data.polygons)
            mw = o.matrix_world
            for v in o.data.vertices:
                w = mw @ v.co
                ext_xy.append((w.x, w.y))
        elif o.type == "LIGHT":
            light_objs.append(o.name)
        else:
            other_objs.append({"name": o.name, "type": o.type})

    gis_errs = []
    for idx, (gx, gy) in enumerate(gis_xy):
        d = min(math.hypot(wx - gx, wy - gy) for wx, wy in ext_xy)
        gis_errs.append({"vertex": idx, "gis_local_xy": [round(gx, 3), round(gy, 3)], "nearest_m": round(d, 4)})

    unpacked = [{"name": i.name, "filepath": i.filepath} for i in bpy.data.images if i.source == "FILE" and i.packed_file is None]
    libs = [l.filepath for l in bpy.data.libraries]

    # Coplanar same-normal z-fighting check (strictly different materials OR overlapping >0.05m2)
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
    same_norm = Counter()
    diff_mat = []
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
                    same_norm[f"{key[0][0]}:{key[0][1]} vs {key[1][0]}:{key[1][1]}"] += 1
                    if fi[2] != fj[2] and len(diff_mat) < 30:
                        diff_mat.append({
                            "a": f"{fi[0]}:{fi[2]}", "b": f"{fj[0]}:{fj[2]}",
                            "plane_dist": round(dplane, 5),
                            "overlap": [round(ov[0], 3), round(ov[1], 3)],
                            "center_a": [round(v, 3) for v in fi[3]],
                        })

    report = {
        "asset_path": ASSET_PATH,
        "asset_sha256": digest,
        "collection_found": col is not None,
        "object_count": len(objs),
        "mesh_objects": mesh_objs,
        "light_count": len(light_objs),
        "other_objects": other_objs,
        "leaked_objects": leaked,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "bounds_min": [round(v, 4) for v in mn],
        "bounds_max": [round(v, 4) for v in mx],
        "size_m": [round(mx[i] - mn[i], 4) for i in range(3)],
        "gis_vertex_errors": gis_errs,
        "max_gis_error_m": max(e["nearest_m"] for e in gis_errs),
        "unpacked_external_images": unpacked,
        "external_libraries": libs,
        "same_normal_coplanar_total": sum(same_norm.values()),
        "same_normal_coplanar_top": dict(same_norm.most_common(25)),
        "diff_material_zfight_count": sum(v for k, v in same_norm.items() if k.split(" vs ")[0].split(":")[1] != k.split(" vs ")[1].split(":")[1]),
        "diff_material_zfight_samples": diff_mat,
    }
    with open(OUT_JSON, "w") as f:
        json.dump(report, f, indent=2)
    print("Armory r06 SHA256:", digest)
    print("Objects:", len(objs), "Meshes:", len(mesh_objs), "Lights:", len(light_objs), "Leaked:", len(leaked))
    print("Diff-mat z-fight pairs:", report["diff_material_zfight_count"], "Total same-norm:", report["same_normal_coplanar_total"])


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
    sc.cycles.transmission_bounces = 4
    sc.render.resolution_x = rx
    sc.render.resolution_y = ry
    sc.view_settings.view_transform = "AgX" if interior else "Standard"
    sc.view_settings.exposure = -0.25 if interior else -0.35

    w = bpy.data.worlds.new("VER_AR6_W")
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.66, 0.76, 0.88, 1.0)
    bg.inputs[1].default_value = 0.70 if interior else 0.65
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
    sun.rotation_euler = (math.radians(48), 0.0, math.radians(32))

    if not interior:
        bpy.ops.mesh.primitive_plane_add(size=300.0, location=(CX, 0.0, -0.02))
        g = bpy.context.active_object; g.name = "VER_Ground"
        gm = bpy.data.materials.new("VER_GM")
        bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (0.31, 0.33, 0.30, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.92
        g.data.materials.append(gm)
    return sc


def render_cam(sc, fn, loc, tgt, lens=30.0, ortho=None, clip_start=0.08):
    for o in list(bpy.data.objects):
        if o.name.startswith("VER_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VER_Cam")
    cd.lens = lens; cd.clip_start = clip_start; cd.clip_end = 1000.0
    if ortho:
        cd.type = "ORTHO"; cd.ortho_scale = ortho
    c = bpy.data.objects.new("VER_Cam", cd)
    sc.collection.objects.link(c)
    c.location = Vector(loc)
    c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c
    sc.render.filepath = os.path.join(OUT_DIR, fn)
    bpy.ops.render.render(write_still=True)
    print("Rendered:", fn)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    run_inspection()

    # 1. Exterior verification views (checking EVERY EXT-1..EXT-5 fix!)
    sc = setup_scene(780, 500, 10, interior=False)
    ext_shots = [
        ("ext_match_south_sw.png", (X0 - 26.0, Y0 - 30.0, 2.2), (CX + 2.0, Y0 + 6.0, 6.2), 28.0, None),
        ("ext_detail_south_portal.png", (CX, Y0 - 16.0, 2.2), (CX, Y0, 4.8), 34.0, None),
        ("ext_detail_west_bay1_junction.png", (X0 - 14.0, Y_HH + 10.0, 2.0), (X0, Y_HH - 4.0, 4.5), 32.0, None),
        ("ext_detail_west_mid_banners.png", (X0 - 15.0, 2.0, 2.0), (X0, 2.0, 3.0), 34.0, None),
        ("ext_match_nw_northface.png", (X0 - 22.0, Y1 + 26.0, 2.5), (CX + 2.0, Y1, 7.5), 28.0, None),
        ("ext_detail_east_mid.png", (X1 + 26.0, 4.0, 2.5), (X1, 4.0, 6.5), 32.0, None),
        ("ext_roof_ortho.png", (CX, 0.0, 120.0), (CX, 0.0, 0.0), 35.0, 98.0),
    ]
    for fn, loc, tgt, lens, ortho in ext_shots:
        render_cam(sc, fn, loc, tgt, lens=lens, ortho=ortho)

    # 2. Interior verification views — 100% NATIVE ASSET LIGHTING (ZERO injected interior fill lights!)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(760, 490, 12, interior=True)
    int_shots = [
        ("int_native_drill_hall.png", (CX - 11.5, Y_HH + 6.5, 2.2), (CX + 3.0, 34.0, 6.2), 20.0),
        ("int_drill_hall_north_end.png", (CX - 8.0, 12.0, 2.2), (CX, Y1, 6.0), 22.0),
        ("int_drill_hall_south_balcony.png", (CX + 9.5, 18.0, 2.4), (CX - 1.5, Y_HH + 1.0, 6.5), 22.0),
        ("int_main_lobby.png", (CX - 0.6, Y0 + 3.1, 2.6), (CX + 0.8, Y_HH + 6.0, 2.4), 21.0),
        ("int_l1_corridor_west.png", (CX - 4.0, Y_HH - 3.0, 2.6), (X0 + 1.5, Y_HH - 3.0, 2.5), 24.0),
        ("int_west_stairwell.png", (X0 + 4.4, Y_HH - 3.0, 2.6), (X0 + 1.2, Y_HH - 1.2, 4.2), 20.0),
        ("int_l2_foyer_balcony.png", (CX - 1.8, Y0 + 1.6, 6.65), (CX + 1.2, Y_HH + 14.0, 6.4), 21.0),
        ("int_l2_wardroom_windows.png", (X1 - 8.5, Y_HH - 5.2, 6.65), (X1 - 1.5, Y0 + 1.8, 6.4), 21.0),
        ("int_classroom_101.png", (X0 + 1.4, Y_HH - 5.2, 2.55), (X0 + 8.5, Y0 + 1.8, 2.2), 21.0),
    ]
    for fn, loc, tgt, lens in int_shots:
        render_cam(sc, fn, loc, tgt, lens=lens)

    # 3. Cutaway floor plans L1 & L2
    sc.render.resolution_x = 760; sc.render.resolution_y = 540
    render_cam(sc, "cutaway_l1.png", (CX, Y0 + 7.5, 35.0), (CX, Y0 + 7.5, 0.0), ortho=54.0, clip_start=35.0 - 4.10)
    render_cam(sc, "cutaway_l2.png", (CX, Y0 + 8.5, 35.0), (CX, Y0 + 8.5, 0.0), ortho=54.0, clip_start=35.0 - 8.40)


if __name__ == "__main__":
    main()
