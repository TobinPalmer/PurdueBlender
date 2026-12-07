"""Independent second-pass verification renderer & z-fighting/GIS checker for Stone Hall (r02)."""
import os
import sys
import json
import math
import hashlib
import bpy
from mathutils import Vector

ASSET_PATH = os.path.abspath("modular/buildings/massing_stone_hall_ston_d3f479a.blend")
GIS_PATH = os.path.abspath("audit/massing_stone_hall_ston_d3f479a/sources/purdue_building_gis_fid240_ston_4326.json")
OUT_DIR = os.path.abspath("audit/massing_stone_hall_ston_d3f479a/second_pass/review_r02/renders")
DIAG_JSON = os.path.abspath("audit/massing_stone_hall_ston_d3f479a/second_pass/review_r02/deep_diagnostics.json")
EXPECTED_COL = "Asset_massing_stone_hall_ston_d3f479a"

O_XY = (-170.251278, -332.801721)
U_HAT = (0.99976374, 0.02173619)
V_HAT = (-0.02173619, 0.99976374)


def uvz(u, v, z):
    return Vector((
        O_XY[0] + u * U_HAT[0] + v * V_HAT[0],
        O_XY[1] + u * U_HAT[1] + v * V_HAT[1],
        z,
    ))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def lonlat_to_campus(lon, lat):
    x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274))
    y = (lat - 40.4274) * 111040.0
    return (x, y)


def deep_check():
    gis_data = json.load(open(GIS_PATH))
    ring_ll = gis_data["features"][0]["geometry"]["rings"][0]
    gis_xy = [lonlat_to_campus(lon, lat) for lon, lat in ring_ll[:-1]]

    masonry = bpy.data.objects.get("STON_Exterior_Masonry")
    mw = masonry.matrix_world
    all_wall_xy = [( (mw @ v.co).x, (mw @ v.co).y ) for v in masonry.data.vertices]
    gis_errs = []
    for idx, (gx, gy) in enumerate(gis_xy):
        d = min(math.hypot(wx - gx, wy - gy) for wx, wy in all_wall_xy)
        gis_errs.append({"vertex": idx, "gis_xy": [round(gx, 3), round(gy, 3)], "nearest_masonry_m": round(d, 4)})

    # Classify real coplanar z-fighting: pairs of faces with SAME outward normal (dot > 0.999)
    # and plane distance < 0.002m and overlapping area > 0.05 m2, recording their materials!
    from collections import defaultdict, Counter
    col = bpy.data.collections[EXPECTED_COL]
    faces = []
    for o in col.all_objects:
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
        if (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1) > 120:
            continue
        for gx in range(x0, x1 + 1):
            for gy in range(y0, y1 + 1):
                for gz in range(z0, z1 + 1):
                    grid[(gx, gy, gz)].append(i)

    seen = set()
    same_norm_pairs = Counter()
    diff_mat_zfight = []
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
                dot = fi[4].dot(fj[4])
                if dot < 0.999:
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
                    if fi[2] != fj[2] and len(diff_mat_zfight) < 30:
                        diff_mat_zfight.append({
                            "a": f"{fi[0]}:{fi[2]}",
                            "b": f"{fj[0]}:{fj[2]}",
                            "plane_dist": round(dplane, 5),
                            "overlap": [round(ov[0], 3), round(ov[1], 3)],
                            "center_a": [round(v, 3) for v in fi[3]],
                        })

    # Check STON_Roof_Mansard_And_Decks ridge height (excluding equipment)
    roof = bpy.data.objects.get("STON_Roof_Mansard_And_Decks")
    rmw = roof.matrix_world
    roof_zs = [(rmw @ v.co).z for v in roof.data.vertices]

    out = {
        "sha256": sha256(ASSET_PATH),
        "gis_all_z_vertex_errors": gis_errs,
        "max_gis_all_z_error_m": max(e["nearest_masonry_m"] for e in gis_errs),
        "roof_z_min": round(min(roof_zs), 4),
        "roof_z_max": round(max(roof_zs), 4),
        "same_normal_coplanar_pair_counts": dict(same_norm_pairs.most_common(30)),
        "diff_material_zfight_samples": diff_mat_zfight,
    }
    with open(DIAG_JSON, "w") as f:
        json.dump(out, f, indent=2)
    print("Max GIS all-Z wall error:", out["max_gis_all_z_error_m"])
    print("Roof Z range:", out["roof_z_min"], "..", out["roof_z_max"])
    print("Same-normal coplanar pairs:", json.dumps(out["same_normal_coplanar_pair_counts"], indent=2))


def setup_scene(res_x, res_y, samples, interior=False):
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
    sc.cycles.transparent_max_bounces = 4
    sc.render.resolution_x = res_x
    sc.render.resolution_y = res_y
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX" if interior else "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.25 if interior else -0.35

    w = bpy.data.worlds.new("VER_World")
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (0.64, 0.74, 0.88, 1.0)
    bg.inputs[1].default_value = 0.75 if interior else 0.65
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs[0], out.inputs[0])
    sc.world = w

    for o in list(bpy.data.objects):
        if o.name.startswith("VER_"):
            bpy.data.objects.remove(o, do_unlink=True)

    sd = bpy.data.lights.new("VER_Sun", "SUN")
    sd.energy = 2.8
    sd.angle = math.radians(2.0)
    sun = bpy.data.objects.new("VER_Sun", sd)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(48), 0.0, math.radians(32))

    bpy.ops.mesh.primitive_plane_add(size=280.0, location=uvz(28.0, 28.0, -0.02))
    g = bpy.context.active_object
    g.name = "VER_Ground"
    gm = bpy.data.materials.new("VER_GroundMat")
    bsdf = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.31, 0.34, 0.29, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    g.data.materials.append(gm)
    return sc


def render_cam(sc, fname, loc, tgt, lens=32.0, ortho=None, clip_start=0.08):
    for o in list(bpy.data.objects):
        if o.name.startswith("VER_Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new("VER_Cam")
    cd.lens = lens
    cd.clip_start = clip_start
    cd.clip_end = 2000.0
    if ortho is not None:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    cam = bpy.data.objects.new("VER_Cam", cd)
    sc.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.filepath = os.path.join(OUT_DIR, fname)
    bpy.ops.render.render(write_still=True)
    print("Rendered:", fname)


def add_area(sc, name, loc, energy=180.0, size=2.4):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.size = size
    ld.color = (1.0, 0.97, 0.92)
    lo = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(lo)
    lo.location = loc
    return lo


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)

    # 1. Exterior views (elevations, roof, matched archive angles, unseen side closeups)
    sc = setup_scene(840, 540, 12, interior=False)
    ext_views = [
        ("ext_south.png", uvz(28.0, -76.0, 7.0), uvz(28.0, 0.0, 6.2), 45.0, None),
        ("ext_east.png", uvz(132.0, 28.0, 7.0), uvz(56.0, 28.0, 6.2), 45.0, None),
        ("ext_north.png", uvz(38.0, 128.0, 7.0), uvz(38.0, 56.0, 6.2), 45.0, None),
        ("ext_west.png", uvz(-72.0, 28.0, 7.0), uvz(12.0, 28.0, 6.2), 42.0, None),
        ("ext_roof_ortho.png", uvz(28.0, 29.0, 90.0), uvz(28.0, 29.0, 0.0), 35.0, 72.0),
        ("match_1371_east.png", uvz(112.0, 16.0, 2.5), uvz(52.0, 32.0, 6.4), 40.0, None),
        ("match_1372_se.png", uvz(86.0, -34.0, 2.2), uvz(36.0, 14.0, 6.2), 34.0, None),
        ("match_1373_portal.png", uvz(36.2, -16.5, 1.8), uvz(36.2, 0.0, 4.4), 36.0, None),
        ("match_1374_south_oblique.png", uvz(58.0, -14.0, 1.8), uvz(28.0, 0.0, 5.8), 28.0, None),
        ("match_1376_portal_window.png", uvz(33.2, -11.5, 2.1), uvz(33.8, 0.0, 3.6), 44.0, None),
        ("detail_east_stairwell.png", uvz(72.0, 6.5, 2.2), uvz(55.8, 10.0, 5.0), 38.0, None),
        ("detail_nw_annex_dock.png", uvz(-14.0, 66.0, 13.0), uvz(28.0, 34.0, 5.5), 32.0, None),
        ("detail_inner_crook_sw.png", uvz(-18.0, 40.0, 15.0), uvz(26.0, 22.0, 5.0), 30.0, None),
    ]
    for fn, loc, tgt, lens, ortho in ext_views:
        render_cam(sc, fn, loc, tgt, lens=lens, ortho=ortho)

    # 2. Interior eye-level views — test asset's OWN lighting + full well-lit inspection
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(820, 520, 12, interior=True)
    render_cam(sc, "int_native_lighting_ston215.png", uvz(16.4, 6.8, 6.50), uvz(6.0, 3.2, 6.10), lens=24.0)

    for idx, (u, v, z, en) in enumerate([
        (36.2, 5.5, 4.10, 280), (36.2, 9.8, 4.10, 240), (32.5, 4.5, 4.10, 180), (39.8, 4.5, 4.10, 180),
        (16.0, 4.2, 4.10, 240), (22.0, 4.2, 4.10, 240), (27.0, 5.2, 4.10, 220),
        (31.5, 31.8, 4.10, 240), (31.5, 35.5, 4.10, 220), (46.8, 22.0, 4.10, 220), (46.8, 38.0, 4.10, 220),
        (11.0, 4.2, 7.75, 260), (14.5, 4.2, 7.75, 240), (23.0, 4.2, 7.75, 260),
        (15.0, 9.9, 7.75, 210), (24.0, 9.9, 7.75, 210), (32.0, 9.9, 7.75, 210), (53.2, 9.9, 7.75, 220),
        (46.8, 28.0, 7.75, 240), (32.0, 40.0, 7.75, 240),
        (15.0, 9.9, 10.90, 210), (25.0, 9.9, 10.90, 210), (36.0, 4.2, 10.90, 240),
        (46.8, 24.0, 10.90, 210), (46.8, 34.0, 10.90, 210), (53.2, 9.9, 4.10, 240),
    ]):
        add_area(sc, f"VER_IntLight_{idx}", uvz(u, v, z), energy=en)

    int_views = [
        ("int_lobby_north.png", uvz(36.2, 1.8, 2.75), uvz(36.2, 11.4, 2.65), 24.0),
        ("int_lobby_south_out.png", uvz(36.2, 10.2, 2.75), uvz(36.2, 0.0, 2.60), 24.0),
        ("int_ston122_lounge.png", uvz(28.5, 7.3, 2.80), uvz(15.5, 1.8, 2.45), 24.0),
        ("int_window_wall_closeup.png", uvz(22.0, 5.0, 2.70), uvz(18.5, 0.2, 2.60), 32.0),
        ("int_kitchen.png", uvz(26.6, 28.0, 2.85), uvz(35.0, 34.5, 2.35), 24.0),
        ("int_ston215_classroom.png", uvz(16.4, 6.8, 6.50), uvz(6.0, 3.2, 6.10), 24.0),
        ("int_f2_corridor.png", uvz(8.0, 9.7, 6.45), uvz(32.0, 10.4, 6.35), 24.0),
        ("int_f3_corridor.png", uvz(6.5, 10.0, 10.05), uvz(30.0, 9.2, 9.95), 24.0),
        ("int_east_stairwell.png", uvz(49.2, 9.8, 2.85), uvz(55.0, 10.0, 4.40), 24.0),
    ]
    for fn, loc, tgt, lens in int_views:
        render_cam(sc, fn, loc, tgt, lens=lens)

    # 3. Cutaway floor plans (F1, F2, F3, F4 Attic)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    sc = setup_scene(840, 720, 12, interior=False)
    sc.view_settings.exposure = 0.05
    for hname in ("STON_Roof_Mansard_And_Decks", "STON_Roof_Mechanical_Equipment", "STON_Interior_Ceilings_Lights"):
        ob = bpy.data.objects.get(hname)
        if ob:
            ob.hide_render = True
    for fn, z_cut, z_tgt in [
        ("cutaway_f1.png", 3.90, 1.8),
        ("cutaway_f2.png", 7.55, 5.5),
        ("cutaway_f3.png", 10.75, 9.0),
        ("cutaway_f4_attic.png", 13.5, 11.6),
    ]:
        for o in list(bpy.data.objects):
            if o.name.startswith("VER_PlanLight"):
                bpy.data.objects.remove(o, do_unlink=True)
        for idx, (lu, lv) in enumerate([(14, 9), (32, 9), (48, 9), (48, 28), (48, 45), (32, 34), (32, 48), (30, 22)]):
            add_area(sc, f"VER_PlanLight_{idx}", uvz(lu, lv, z_cut - 0.12), energy=2000.0, size=12.0)
        render_cam(sc, fn, uvz(28.0, 29.0, 75.0), uvz(28.0, 29.0, z_tgt), ortho=68.0, clip_start=75.0 - z_cut)


if __name__ == "__main__":
    main()
