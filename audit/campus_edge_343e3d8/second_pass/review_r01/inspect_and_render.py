import bpy
import os
import json
import math
import hashlib
import time
from collections import defaultdict, Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_campus_edge_343e3d8"
BLEND_REL = f"modular/buildings/{ASSET_ID}.blend"
OUT_DIR_REL = f"audit/{ASSET_ID}/second_pass/review_r01"

SW_X, SW_Y = 392.0808, -579.3571
THETA = math.radians(0.5828)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uvz(u, v, z):
    return Vector((SW_X + u * COS_T - v * SIN_T, SW_Y + u * SIN_T + v * COS_T, z))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(subject, clip):
    def inside(p, cp1, cp2):
        return (cp2[0] - cp1[0]) * (p[1] - cp1[1]) - (cp2[1] - cp1[1]) * (p[0] - cp1[0]) >= -1e-9

    def intersect(cp1, cp2, s, e):
        dc = (cp1[0] - cp2[0], cp1[1] - cp2[1])
        dp = (s[0] - e[0], s[1] - e[1])
        n1 = cp1[0] * cp2[1] - cp1[1] * cp2[0]
        n2 = s[0] * e[1] - s[1] * e[0]
        denom = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(denom) < 1e-12:
            return e
        return ((n1 * dp[0] - n2 * dc[0]) / denom, (n1 * dp[1] - n2 * dc[1]) / denom)

    out = list(subject)
    cp1 = clip[-1]
    for cp2 in clip:
        inp = out
        out = []
        if not inp:
            return []
        s = inp[-1]
        for e in inp:
            if inside(e, cp1, cp2):
                if not inside(s, cp1, cp2):
                    out.append(intersect(cp1, cp2, s, e))
                out.append(e)
            elif inside(s, cp1, cp2):
                out.append(intersect(cp1, cp2, s, e))
            s = e
        cp1 = cp2
    return out


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        a += x1 * y2 - x2 * y1
    return abs(a) * 0.5


def make_basis(n):
    up = Vector((0.0, 0.0, 1.0)) if abs(n.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    u = n.cross(up).normalized()
    v = n.cross(u).normalized()
    return u, v


def ensure_ccw(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return pts if a >= 0 else list(reversed(pts))


def run_sat_coplanar(meshes, max_dist=0.006, min_area=0.004):
    polys = []
    for obj in meshes:
        if obj.hide_render:
            continue
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = obj.data
        mats = me.materials
        verts = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            if p.area < min_area * 0.5:
                continue
            n = (nm @ p.normal)
            if n.length < 1e-8:
                continue
            n.normalize()
            pts = [verts[vi] for vi in p.vertices]
            c = sum(pts, Vector()) / len(pts)
            # skip ground slab faces (z <= -0.15)
            if abs(n.z) > 0.95 and c.z <= -0.15:
                continue
            xs = [v.x for v in pts]
            ys = [v.y for v in pts]
            zs = [v.z for v in pts]
            mat_name = mats[p.material_index].name if (0 <= p.material_index < len(mats) and mats[p.material_index]) else "<None>"
            polys.append({
                "obj": obj.name,
                "mat": mat_name,
                "n": n,
                "c": c,
                "pts": pts,
                "bb": (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)),
                "area": p.area,
            })

    cell = 1.5
    grid = defaultdict(list)
    for idx, p in enumerate(polys):
        nx = int(round(p["n"].x * 10))
        ny = int(round(p["n"].y * 10))
        nz = int(round(p["n"].z * 10))
        x0, x1, y0, y1, z0, z1 = p["bb"]
        for ix in range(int(math.floor((x0 - max_dist) / cell)), int(math.floor((x1 + max_dist) / cell)) + 1):
            for iy in range(int(math.floor((y0 - max_dist) / cell)), int(math.floor((y1 + max_dist) / cell)) + 1):
                for iz in range(int(math.floor((z0 - max_dist) / cell)), int(math.floor((z1 + max_dist) / cell)) + 1):
                    grid[(nx, ny, nz, ix, iy, iz)].append(idx)

    seen = set()
    diff_hits = []
    same_hits = []
    for bucket in grid.values():
        m = len(bucket)
        if m < 2:
            continue
        for a_i in range(m):
            ia = bucket[a_i]
            pa = polys[ia]
            ba = pa["bb"]
            for b_i in range(a_i + 1, m):
                ib = bucket[b_i]
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in seen:
                    continue
                seen.add(pair)
                pb = polys[ib]
                bb = pb["bb"]
                if (ba[1] + max_dist < bb[0] or bb[1] + max_dist < ba[0] or
                    ba[3] + max_dist < bb[2] or bb[3] + max_dist < ba[2] or
                    ba[5] + max_dist < bb[4] or bb[5] + max_dist < ba[4]):
                    continue
                if pa["n"].dot(pb["n"]) < 0.995:
                    continue
                dist = abs((pb["c"] - pa["c"]).dot(pa["n"]))
                if dist > max_dist:
                    continue
                # Shared center-relative 2D basis
                u, v = make_basis(pa["n"])
                o = pa["c"]
                p2a = ensure_ccw([((pt - o).dot(u), (pt - o).dot(v)) for pt in pa["pts"]])
                p2b = ensure_ccw([((pt - o).dot(u), (pt - o).dot(v)) for pt in pb["pts"]])
                inter = clip_poly_2d(p2a, p2b)
                area = poly_area_2d(inter)
                if area >= min_area:
                    rec = {
                        "obj_a": pa["obj"],
                        "mat_a": pa["mat"],
                        "obj_b": pb["obj"],
                        "mat_b": pb["mat"],
                        "dist_mm": round(dist * 1000.0, 3),
                        "area_m2": round(area, 5),
                        "center": [round(pa["c"].x, 3), round(pa["c"].y, 3), round(pa["c"].z, 3)],
                    }
                    if pa["mat"] != pb["mat"]:
                        diff_hits.append(rec)
                    else:
                        same_hits.append(rec)
    diff_hits.sort(key=lambda r: -r["area_m2"])
    same_hits.sort(key=lambda r: -r["area_m2"])
    return len(polys), diff_hits, same_hits


def run_glazing_raycast(meshes, probe_dist=0.45):
    # Build BVH of non-glass solid meshes
    glass_kw = ("glass", "glazing", "window_pane", "acrylic", "mirror", "water")
    solid_verts = []
    solid_tris = []
    solid_mats = []
    v_off = 0
    glass_faces = []

    for obj in meshes:
        if obj.hide_render:
            continue
        mw = obj.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        me = obj.data
        mats = me.materials
        wverts = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            mat_name = mats[p.material_index].name if (0 <= p.material_index < len(mats) and mats[p.material_index]) else ""
            low = mat_name.lower()
            is_glass = any(k in low for k in glass_kw)
            if is_glass and "glass" in low and "balcony" not in low and "railing" not in low and "shower" not in low and "guard" not in low and "partition" not in low and "interior" not in low:
                n = (nm @ p.normal).normalized()
                if abs(n.z) < 0.35 and p.area > 0.15:
                    pts = [wverts[vi] for vi in p.vertices]
                    c = sum(pts, Vector()) / len(pts)
                    glass_faces.append((obj.name, mat_name, n, c, pts, p.area))
            elif not is_glass:
                vs = [wverts[vi] for vi in p.vertices]
                for vi in range(1, len(vs) - 1):
                    solid_verts.extend([vs[0], vs[vi], vs[vi + 1]])
                    solid_tris.append((v_off, v_off + 1, v_off + 2))
                    solid_mats.append((obj.name, mat_name))
                    v_off += 3

    bvh = BVHTree.FromPolygons(solid_verts, solid_tris, all_triangles=True)
    blocked = []
    for oname, mname, n, c, pts, area in glass_faces:
        u, v = make_basis(n)
        us = [(pt - c).dot(u) for pt in pts]
        vs = [(pt - c).dot(v) for pt in pts]
        du = (max(us) - min(us)) * 0.28
        dv = (max(vs) - min(vs)) * 0.28
        sample_pts = [
            c,
            c + u * du + v * dv,
            c - u * du + v * dv,
            c + u * du - v * dv,
            c - u * du - v * dv,
        ]
        # Check both +n and -n (exterior face normals may point outward)
        blocked_plus = 0
        blocked_minus = 0
        blocker_ex = None
        for sp in sample_pts:
            h1 = bvh.ray_cast(sp + n * 0.03, n, probe_dist)
            if h1[0] is not None:
                blocked_plus += 1
                blocker_ex = solid_mats[h1[2]]
            h2 = bvh.ray_cast(sp - n * 0.03, -n, probe_dist)
            if h2[0] is not None:
                blocked_minus += 1
                if blocker_ex is None:
                    blocker_ex = solid_mats[h2[2]]
        if blocked_plus >= 3 and blocked_minus >= 3:
            blocked.append({
                "obj": oname,
                "mat": mname,
                "center": [round(c.x, 2), round(c.y, 2), round(c.z, 2)],
                "area": round(area, 2),
                "blocker": list(blocker_ex) if blocker_ex else None,
            })
    return len(glass_faces), blocked


def setup_neutral_world(sc, strength=0.16, sun_rot_deg=138.0, sun_elev_deg=38.0):
    w = bpy.data.worlds.new("V3_Neutral_World")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(sun_elev_deg)
    sky.sun_rotation = math.radians(sun_rot_deg)
    bg.inputs["Strength"].default_value = strength
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return sky, bg


def aim_cam(cam, loc, tgt, lens=24.0, ortho_scale=None):
    cam.location = loc
    d = tgt - loc
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    if ortho_scale is not None:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho_scale
    else:
        cam.data.type = 'PERSP'
        cam.data.lens = lens


def main():
    t0 = time.time()
    blend_abs = os.path.abspath(BLEND_REL)
    out_abs = os.path.abspath(OUT_DIR_REL)
    renders_abs = os.path.join(out_abs, "renders")
    os.makedirs(renders_abs, exist_ok=True)

    sha = sha256_file(blend_abs)
    bpy.ops.wm.open_mainfile(filepath=blend_abs)

    sc = bpy.context.scene
    all_objs = list(bpy.data.objects)
    meshes = [o for o in all_objs if o.type == 'MESH']
    lights = [o for o in all_objs if o.type == 'LIGHT']
    cams = [o for o in all_objs if o.type == 'CAMERA']
    empties = [o for o in all_objs if o.type == 'EMPTY']

    # Collection check
    asset_col = bpy.data.collections.get(f"Asset_{ASSET_ID}")
    col_objs = set(o.name for o in asset_col.all_objects) if asset_col else set()
    stray = [o.name for o in all_objs if o.name not in col_objs]

    # Bounds
    mn = [1e9, 1e9, 1e9]
    mx = [-1e9, -1e9, -1e9]
    total_verts = 0
    total_faces = 0
    for o in meshes:
        total_verts += len(o.data.vertices)
        total_faces += len(o.data.polygons)
        for corner in o.bound_box:
            wc = o.matrix_world @ Vector(corner)
            for i in range(3):
                mn[i] = min(mn[i], wc[i])
                mx[i] = max(mx[i], wc[i])

    # Lights audit
    bad_lights = []
    light_z_bands = Counter()
    for lo in lights:
        vc = bool(lo.visible_camera)
        vg = bool(lo.visible_glossy)
        vt = bool(lo.visible_transmission)
        if vc or vg or vt:
            bad_lights.append({"name": lo.name, "camera": vc, "glossy": vg, "transmission": vt})
        z = lo.matrix_world.translation.z
        if z < 3.8:
            light_z_bands["L1_0_3.8"] += 1
        elif z < 6.9:
            light_z_bands["L2_3.8_6.9"] += 1
        elif z < 10.0:
            light_z_bands["L3_6.9_10.0"] += 1
        elif z < 13.5:
            light_z_bands["L4_10.0_13.5"] += 1
        else:
            fl = 5 + int((z - 13.5) // 3.15)
            light_z_bands[f"L{fl}"] += 1

    # Floor-by-floor mesh summary
    floor_mesh_counts = defaultdict(list)
    for o in meshes:
        zs = [(o.matrix_world @ Vector(c)).z for c in o.bound_box]
        zmin, zmax = min(zs), max(zs)
        floor_mesh_counts["objects"].append({
            "name": o.name,
            "verts": len(o.data.vertices),
            "faces": len(o.data.polygons),
            "zmin": round(zmin, 2),
            "zmax": round(zmax, 2),
        })

    # Count mesh faces in L2 (4.0..6.5) and L3 (7.1..9.6) inside building core (U in 2..38, V in 2..88)
    floor_interior_faces = Counter()
    for o in meshes:
        mw = o.matrix_world
        me = o.data
        verts = [mw @ v.co for v in me.vertices]
        for p in me.polygons:
            c = sum((verts[vi] for vi in p.vertices), Vector()) / len(p.vertices)
            du = (c.x - SW_X) * COS_T + (c.y - SW_Y) * SIN_T
            dv = -(c.x - SW_X) * SIN_T + (c.y - SW_Y) * COS_T
            if 2.0 < du < 38.0 and 2.0 < dv < 85.0:
                if 0.2 < c.z < 3.5:
                    floor_interior_faces["L1_int"] += 1
                elif 4.1 < c.z < 6.6:
                    floor_interior_faces["L2_int"] += 1
                elif 7.2 < c.z < 9.7:
                    floor_interior_faces["L3_int"] += 1
                elif 10.2 < c.z < 13.2:
                    floor_interior_faces["L4_int"] += 1
                elif 13.7 < c.z < 16.4:
                    floor_interior_faces["L5_int"] += 1
                elif 29.4 < c.z < 32.1:
                    floor_interior_faces["L10_int"] += 1

    # Images / external deps
    packed_imgs = []
    unpacked_imgs = []
    for img in bpy.data.images:
        if img.name == "Render Result":
            continue
        if img.packed_file is not None:
            packed_imgs.append({"name": img.name, "size": list(img.size)})
        else:
            unpacked_imgs.append({"name": img.name, "filepath": img.filepath})

    ext_libs = [l.filepath for l in bpy.data.libraries]
    ext_fonts = [f.filepath for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>"]

    # Glass shader audit
    glass_mats = {}
    for m in bpy.data.materials:
        low = m.name.lower()
        if any(k in low for k in ("glass", "acrylic", "water", "window")):
            nt = m.node_tree if m.use_nodes else None
            nodes = [n.type for n in nt.nodes] if nt else []
            glass_mats[m.name] = {
                "has_bsdf_glass": "BSDF_GLASS" in nodes,
                "has_transparent": "BSDF_TRANSPARENT" in nodes,
                "has_glossy": "BSDF_GLOSSY" in nodes,
                "has_principled": "BSDF_PRINCIPLED" in nodes,
                "node_types": sorted(set(nodes)),
            }

    # SAT & Glazing raycast
    t_sat = time.time()
    n_polys, diff_hits, same_hits = run_sat_coplanar(meshes, max_dist=0.006, min_area=0.004)
    sat_sec = round(time.time() - t_sat, 2)

    t_ray = time.time()
    n_glass, blocked_glass = run_glazing_raycast(meshes, probe_dist=0.45)
    ray_sec = round(time.time() - t_ray, 2)

    report = {
        "asset_id": ASSET_ID,
        "blend_path": BLEND_REL,
        "asset_sha256": sha,
        "collections": [c.name for c in bpy.data.collections],
        "asset_collection_present": asset_col is not None,
        "stray_objects": stray,
        "counts": {
            "total_objects": len(all_objs),
            "meshes": len(meshes),
            "lights": len(lights),
            "cameras": len(cams),
            "empties": len(empties),
            "total_verts": total_verts,
            "total_faces": total_faces,
        },
        "bounds": {
            "min": [round(x, 4) for x in mn],
            "max": [round(x, 4) for x in mx],
            "size": [round(mx[i] - mn[i], 4) for i in range(3)],
        },
        "lights_audit": {
            "total": len(lights),
            "bad_visibility_count": len(bad_lights),
            "bad_lights": bad_lights[:20],
            "by_floor_band": dict(sorted(light_z_bands.items())),
        },
        "floor_interior_face_counts": dict(floor_interior_faces),
        "images": {
            "packed_count": len(packed_imgs),
            "unpacked_count": len(unpacked_imgs),
            "packed": packed_imgs,
            "unpacked": unpacked_imgs,
        },
        "external_libraries": ext_libs,
        "external_fonts": ext_fonts,
        "glass_materials": glass_mats,
        "sat_coplanar_6mm_004m2": {
            "polygons_checked": n_polys,
            "diff_mat_count": len(diff_hits),
            "same_mat_count": len(same_hits),
            "diff_mat_top20": diff_hits[:20],
            "same_mat_top20": same_hits[:20],
            "elapsed_sec": sat_sec,
        },
        "glazing_raycast_45cm": {
            "panes_checked": n_glass,
            "blocked_count": len(blocked_glass),
            "blocked_top20": blocked_glass[:20],
            "elapsed_sec": ray_sec,
        },
        "mesh_objects": floor_mesh_counts["objects"],
    }

    rep_path = os.path.join(out_abs, "inspection_report.json")
    with open(rep_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"Wrote {rep_path} in {round(time.time()-t0, 2)}s | diff6={len(diff_hits)} same6={len(same_hits)} bad_lights={len(bad_lights)} blocked={len(blocked_glass)}/{n_glass}")

    # Setup strict neutral AgX Cycles renderer (exposure=0.0, look="None", 0 added lights)
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 6
    sc.render.resolution_x = 840
    sc.render.resolution_y = 540
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0

    sky, bg = setup_neutral_world(sc, strength=0.16, sun_rot_deg=138.0)

    # Neutral context ground below Z=-0.16
    bpy.ops.mesh.primitive_plane_add(size=450, location=uvz(20.0, 45.0, -0.16))
    gnd = bpy.context.active_object
    gm = bpy.data.materials.new("V3_CtxGround")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.34, 0.30, 1.0)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gm)

    cd = bpy.data.cameras.new("V3_Cam")
    cd.clip_start = 0.08
    cd.clip_end = 600.0
    cam = bpy.data.objects.new("V3_Cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam

    probes = [
        # (name, cam_uvz, tgt_uvz, lens, ortho_scale, sun_rot, bg_strength, samples, slice_z)
        ("ext_p01_west_south_sv02",     (-22.0,  14.0,  4.0), (  6.0,  16.0, 17.0), 22.0, None, 130.0, 0.16, 14, None),
        ("ext_p02_nw_north_sv05",       (-24.0, 118.0,  6.0), ( 18.0,  78.0, 19.0), 24.0, None,  50.0, 0.16, 14, None),
        ("ext_p03_pool_acrylic_close",  ( -9.5,  55.5, 11.4), (  5.0,  55.5, 10.6), 34.0, None, 125.0, 0.16, 14, None),
        ("plan_p01_l2_podium",          ( 20.0,  45.0, 120.0),( 20.0,  45.0,  4.0), 35.0, 102.0, 140.0, 0.16, 14, 6.45),
        ("int_p01_l2_podium_interior",  (  4.5,  22.0,  5.3), ( 18.0,  36.0,  5.0), 22.0, None, 135.0, 0.10, 16, None),
        ("int_p02_l1_south_bay",        (  4.5,   8.0,  1.8), ( 18.0,  18.0,  1.5), 22.0, None, 135.0, 0.10, 16, None),
        ("int_p03_l4_study_pods",       ( 32.8,  48.5, 11.8), ( 35.8,  58.5, 11.4), 22.0, None, 130.0, 0.10, 16, None),
        ("int_p04_l5_mid_west_unit",    (  2.5,  37.0, 15.1), ( 13.0,  41.0, 14.8), 22.0, None, 135.0, 0.10, 16, None),
    ]

    for name, c_uvz, t_uvz, lens, oscale, srot, bgs, smp, slice_z in probes:
        sc.cycles.samples = smp
        sky.sun_rotation = math.radians(srot)
        bg.inputs["Strength"].default_value = bgs
        aim_cam(cam, uvz(*c_uvz), uvz(*t_uvz), lens=lens, ortho_scale=oscale)
        cd.clip_start = max(0.05, c_uvz[2] - slice_z) if slice_z is not None else 0.08
        sc.render.filepath = os.path.join(renders_abs, f"{name}.png")
        tp = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {name}.png in {round(time.time()-tp, 1)}s")

    print(f"ALL DONE in {round(time.time()-t0, 1)}s")


if __name__ == "__main__":
    main()
