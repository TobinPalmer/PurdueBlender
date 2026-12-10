"""
Independent Reviewer #1 (verifier-1) Forensic Audit & Cycles Probe Suite
R148 National Soil Erosion Research Laboratory (NSERL / SOIL) — review_r01
Asset: modular/buildings/national_soil_erosion_laboratory.blend
STRICTLY READ-ONLY on .blend; writes ONLY under audit/<id>/second_pass/review_r01/.
"""
from __future__ import annotations

import hashlib
import json
import math
import time
from collections import defaultdict, deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "national_soil_erosion_laboratory"
REPO_ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BLEND_PATH = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
REV_DIR = REPO_ROOT / "audit" / ASSET_ID / "second_pass" / "review_r01"
REND_DIR = REV_DIR / "renders"

THETA = math.radians(1.986699)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)


def uv_vec(u: float, v: float, z: float) -> Vector:
    return Vector((u * COS_T + v * SIN_T, -u * SIN_T + v * COS_T, z))


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def clip_poly_2d(poly, a, b):
    out = []
    if not poly:
        return out
    ex, ey = b[0] - a[0], b[1] - a[1]

    def side(p):
        return ex * (p[1] - a[1]) - ey * (p[0] - a[0])

    n = len(poly)
    for i in range(n):
        cur, nxt = poly[i], poly[(i + 1) % n]
        sc, sn = side(cur), side(nxt)
        if sc >= -1e-9:
            out.append(cur)
        if (sc > 1e-9 and sn < -1e-9) or (sc < -1e-9 and sn > 1e-9):
            t = sc / (sc - sn)
            out.append((cur[0] + t * (nxt[0] - cur[0]), cur[1] + t * (nxt[1] - cur[1])))
    return out


def tri_overlap_area_2d(t1, t2) -> float:
    poly = list(t1)
    for k in range(3):
        poly = clip_poly_2d(poly, t2[k], t2[(k + 1) % 3])
        if len(poly) < 3:
            return 0.0
    a = 0.0
    for k in range(len(poly)):
        x1, y1 = poly[k]
        x2, y2 = poly[(k + 1) % len(poly)]
        a += x1 * y2 - x2 * y1
    return abs(a) * 0.5


def run_audit() -> dict:
    report: dict = {}
    report["asset_id"] = ASSET_ID
    report["blend_path"] = str(BLEND_PATH.relative_to(REPO_ROOT))
    report["sha256"] = sha256_file(BLEND_PATH)
    report["size_bytes"] = BLEND_PATH.stat().st_size
    report["blender_version"] = bpy.app.version_string

    report["scenes"] = [s.name for s in bpy.data.scenes]
    report["collections"] = [c.name for c in bpy.data.collections]
    root_obj = bpy.data.objects.get("AssetRoot") or bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")
    report["root_name"] = root_obj.name if root_obj else None
    report["root_location"] = [round(c, 5) for c in root_obj.location] if root_obj else None
    report["unparented_objects"] = [o.name for o in bpy.data.objects if root_obj and o != root_obj and o.parent != root_obj]
    report["cameras_count"] = len(bpy.data.cameras)
    report["fonts_count"] = len(bpy.data.fonts)
    report["curves_count"] = len(bpy.data.curves)
    report["libraries_count"] = len(bpy.data.libraries)

    # Check massing datablocks
    massing_hits = []
    for coll_name in ("scenes", "collections", "objects", "meshes", "materials", "images", "lights"):
        for db in getattr(bpy.data, coll_name):
            if "massing" in db.name.lower():
                massing_hits.append(f"{coll_name}:{db.name}")
    report["massing_datablocks"] = massing_hits

    # Portable packed images audit
    packed_imgs, unpacked_imgs, bad_paths = [], [], []
    for img in bpy.data.images:
        if img.name == "Render Result":
            continue
        pfs = [pf.filepath for pf in getattr(img, "packed_files", [])]
        if img.packed_file is None:
            unpacked_imgs.append(img.name)
        else:
            packed_imgs.append({
                "name": img.name,
                "size": list(img.size),
                "channels": img.channels,
                "filepath": img.filepath,
                "packed_filepaths": pfs,
            })
        for p in [img.filepath] + pfs:
            if p and not p.startswith("//"):
                bad_paths.append({"name": img.name, "path": p})
            if p and any(tok in p for tok in ("/Users/", "/tmp/", "/var/", "\\")):
                bad_paths.append({"name": img.name, "path": p})
    report["packed_images_count"] = len(packed_imgs)
    report["packed_images"] = packed_imgs
    report["unpacked_images"] = unpacked_imgs
    report["non_portable_image_paths"] = bad_paths

    # Materials audit
    flat_2node, obj_brick, wave_wood = [], [], []
    for mat in bpy.data.materials:
        if not mat.node_tree:
            flat_2node.append(mat.name)
            continue
        nodes = list(mat.node_tree.nodes)
        if len(nodes) <= 2:
            flat_2node.append(mat.name)
        for n in nodes:
            if n.type == "TEX_BRICK":
                vec = n.inputs["Vector"]
                if vec.is_linked and vec.links[0].from_node.type == "TEX_COORD" and vec.links[0].from_socket.name == "Object":
                    obj_brick.append(mat.name)
            if n.type == "TEX_WAVE" and any(k in mat.name.lower() for k in ("wood", "oak", "walnut", "cherry", "plank")):
                wave_wood.append(mat.name)
    report["materials_total"] = len(bpy.data.materials)
    report["flat_2node_materials"] = flat_2node
    report["obj_coord_tex_brick"] = obj_brick
    report["wave_wood_shaders"] = wave_wood

    # Lights audit
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    vis_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    report["lights_total"] = len(lights)
    report["visible_lights"] = vis_lights

    # Geometry, non-manifold, inverted shells, islands, mirrored UVs, SAT, BFS floating
    mesh_objs = sorted([o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: o.name)
    report["mesh_objects"] = [o.name for o in mesh_objs]

    g_min = Vector((1e9, 1e9, 1e9))
    g_max = Vector((-1e9, -1e9, -1e9))
    total_verts = total_polys = total_tris = 0
    non_manifold_edges = 0
    non_manifold_by_obj = {}
    islands_info = []
    inverted_shells = []
    mirrored_img_uvs = []
    all_verts, all_tris, tri_meta = [], [], []

    for obj in mesh_objs:
        me = obj.data
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()

        total_verts += len(bm.verts)
        total_polys += len(bm.faces)
        nm = sum(1 for e in bm.edges if not e.is_manifold)
        non_manifold_edges += nm
        if nm > 0:
            non_manifold_by_obj[obj.name] = nm

        wcoords = [mw @ v.co for v in bm.verts]
        for p in wcoords:
            g_min.x = min(g_min.x, p.x); g_min.y = min(g_min.y, p.y); g_min.z = min(g_min.z, p.z)
            g_max.x = max(g_max.x, p.x); g_max.y = max(g_max.y, p.y); g_max.z = max(g_max.z, p.z)

        # Mirrored image UVs on textured graphic surfaces
        uv_layer = bm.loops.layers.uv.active
        if uv_layer:
            img_mats = set()
            for mat in me.materials:
                if mat and mat.node_tree:
                    if any(n.type == "TEX_IMAGE" and n.image for n in mat.node_tree.nodes):
                        img_mats.add(mat.name)
            for f in bm.faces:
                mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else ""
                if mn not in img_mats:
                    continue
                uvs = [l[uv_layer].uv for l in f.loops]
                a2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
                if a2 < -1e-6:
                    mirrored_img_uvs.append({"obj": obj.name, "mat": mn, "area2": round(a2, 5)})

        # Islands & signed volume
        visited = [False] * len(bm.verts)
        for v in bm.verts:
            if visited[v.index]:
                continue
            comp_verts, comp_faces = [], set()
            q = deque([v])
            visited[v.index] = True
            while q:
                cur = q.popleft()
                comp_verts.append(cur.index)
                for e in cur.link_edges:
                    ov = e.other_vert(cur)
                    if not visited[ov.index]:
                        visited[ov.index] = True
                        q.append(ov)
                for f in cur.link_faces:
                    comp_faces.add(f)
            is_closed = len(comp_faces) >= 4 and all(len(e.link_faces) == 2 for f in comp_faces for e in f.edges)
            pts = [wcoords[vi] for vi in comp_verts]
            if is_closed:
                cent = sum(pts, Vector((0, 0, 0))) / len(pts)
                vol = 0.0
                for f in comp_faces:
                    vs = [wcoords[l.vert.index] - cent for l in f.loops]
                    for i in range(1, len(vs) - 1):
                        vol += vs[0].dot(vs[i].cross(vs[i + 1])) / 6.0
                if vol < -1e-7:
                    inverted_shells.append({"obj": obj.name, "vol": round(vol, 7)})
            mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            islands_info.append({
                "obj": obj.name,
                "closed": is_closed,
                "mn": mn,
                "mx": mx,
                "pts": pts,
                "faces": [[wcoords[l.vert.index] for l in f.loops] for f in comp_faces],
            })

        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        base_idx = len(all_verts)
        for v in bm.verts:
            all_verts.append(mw @ v.co)
        for f in bm.faces:
            total_tris += 1
            mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            idxs = (base_idx + f.verts[0].index, base_idx + f.verts[1].index, base_idx + f.verts[2].index)
            p0, p1, p2 = all_verts[idxs[0]], all_verts[idxs[1]], all_verts[idxs[2]]
            cr = (p1 - p0).cross(p2 - p0)
            area = cr.length * 0.5
            if area < 1e-8:
                continue
            n = cr.normalized()
            all_tris.append(idxs)
            tri_meta.append((obj.name, mn, n, n.dot(p0), (p0, p1, p2), area))
        bm.free()

    report["bounds_min"] = [round(x, 4) for x in g_min]
    report["bounds_max"] = [round(x, 4) for x in g_max]
    report["total_verts"] = total_verts
    report["total_polys"] = total_polys
    report["total_tris"] = total_tris
    report["non_manifold_edges"] = non_manifold_edges
    report["non_manifold_by_obj"] = non_manifold_by_obj
    report["islands_total"] = len(islands_info)
    report["closed_islands"] = sum(1 for i in islands_info if i["closed"])
    report["inverted_closed_shells"] = len(inverted_shells)
    report["mirrored_img_uvs_count"] = len(mirrored_img_uvs)

    # Exact BVH SAT 4mm & 6mm (same-facing)
    bvh_sat = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True, epsilon=0.0065)
    pairs = bvh_sat.overlap(bvh_sat)
    sat4 = {"diff_mat": 0, "cross_obj_same_mat": 0, "same_obj_same_mat": 0}
    sat6 = {"diff_mat": 0, "cross_obj_same_mat": 0, "same_obj_same_mat": 0}
    seen = set()
    for i, j in pairs:
        if i >= j or (i, j) in seen:
            continue
        seen.add((i, j))
        o1, m1, n1, d1, v1, _ = tri_meta[i]
        o2, m2, n2, d2, v2, _ = tri_meta[j]
        if n1.dot(n2) < 0.994:
            continue
        c2 = (v2[0] + v2[1] + v2[2]) / 3.0
        dist = abs(n1.dot(c2) - d1)
        if dist > 0.006:
            continue
        up = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
        ux = n1.cross(up).normalized()
        vx = n1.cross(ux).normalized()
        if tri_overlap_area_2d([(p.dot(ux), p.dot(vx)) for p in v1], [(p.dot(ux), p.dot(vx)) for p in v2]) < 1e-4:
            continue
        cat = "diff_mat" if m1 != m2 else ("cross_obj_same_mat" if o1 != o2 else "same_obj_same_mat")
        sat6[cat] += 1
        if dist <= 0.004:
            sat4[cat] += 1
    report["sat_4mm"] = sat4
    report["sat_6mm"] = sat6

    # Symmetric Component-Graph BFS Floating (>18 mm from Z <= 0.12 m)
    TOL = 0.018
    cell = 1.2
    grid = defaultdict(list)
    for idx, isl in enumerate(islands_info):
        mn, mx = isl["mn"], isl["mx"]
        for ix in range(int(math.floor((mn.x - TOL) / cell)), int(math.floor((mx.x + TOL) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - TOL) / cell)), int(math.floor((mx.y + TOL) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - TOL) / cell)), int(math.floor((mx.z + TOL) / cell)) + 1):
                    grid[(ix, iy, iz)].append(idx)
    isl_bvhs = {}

    def get_bvh(idx):
        if idx not in isl_bvhs:
            vs, fs = [], []
            for fp in islands_info[idx]["faces"]:
                b = len(vs)
                vs.extend(fp)
                for k in range(1, len(fp) - 1):
                    fs.append((b, b + k, b + k + 1))
            isl_bvhs[idx] = BVHTree.FromPolygons(vs, fs, all_triangles=True)
        return isl_bvhs[idx]

    def aabb_le(a, b, tol):
        return (a["mn"].x <= b["mx"].x + tol and b["mn"].x <= a["mx"].x + tol and
                a["mn"].y <= b["mx"].y + tol and b["mn"].y <= a["mx"].y + tol and
                a["mn"].z <= b["mx"].z + tol and b["mn"].z <= a["mx"].z + tol)

    def isl_touch(i, j, tol):
        b1, b2 = get_bvh(i), get_bvh(j)
        if b1.overlap(b2):
            return True
        for p in islands_info[i]["pts"]:
            loc, _, _, d = b2.find_nearest(p, tol)
            if loc is not None and d <= tol:
                return True
        for p in islands_info[j]["pts"]:
            loc, _, _, d = b1.find_nearest(p, tol)
            if loc is not None and d <= tol:
                return True
        for face in islands_info[i]["faces"]:
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b2.find_nearest(c, tol)
            if loc is not None and d <= tol:
                return True
        for face in islands_info[j]["faces"]:
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b1.find_nearest(c, tol)
            if loc is not None and d <= tol:
                return True
        return False

    grounded = [False] * len(islands_info)
    q = deque()
    for idx, isl in enumerate(islands_info):
        if isl["mn"].z <= 0.12:
            grounded[idx] = True
            q.append(idx)
    while q:
        cur = q.popleft()
        isl = islands_info[cur]
        mn, mx = isl["mn"], isl["mx"]
        cands = set()
        for ix in range(int(math.floor((mn.x - TOL) / cell)), int(math.floor((mx.x + TOL) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - TOL) / cell)), int(math.floor((mx.y + TOL) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - TOL) / cell)), int(math.floor((mx.z + TOL) / cell)) + 1):
                    for nb in grid[(ix, iy, iz)]:
                        if not grounded[nb]:
                            cands.add(nb)
        for nb in cands:
            if aabb_le(isl, islands_info[nb], TOL) and isl_touch(cur, nb, TOL):
                grounded[nb] = True
                q.append(nb)
    report["floating_gt_18mm_count"] = sum(1 for g in grounded if not g)

    # Sky leaks check (64 rays x all lights)
    all_bvh = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True)
    rays = []
    for k in range(64):
        z = (k + 0.5) / 64.0
        r = math.sqrt(max(0.0, 1.0 - z * z))
        phi = k * 2.399963229728653
        rays.append(Vector((r * math.cos(phi), r * math.sin(phi), z)))
    sky_leaks = 0
    for lo in lights:
        pos = lo.matrix_world.translation
        for d in rays:
            loc, _, _, _ = all_bvh.ray_cast(pos, d, 80.0)
            if loc is None:
                sky_leaks += 1
                break
    report["sky_leaks_count"] = sky_leaks
    return report


def setup_cycles(scene: bpy.types.Scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = True
    scene.cycles.device = "GPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 8
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 854
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.35

    world = bpy.data.worlds.new("_ver_world")
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(34.0)
    sky.sun_rotation = math.radians(125.0)
    sky.air_density = 1.0
    bg.inputs["Strength"].default_value = 0.085
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = world

    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=180.0)
    for v in bm.verts:
        v.co.z = -0.005
    me = bpy.data.meshes.new("_ver_ground")
    bm.to_mesh(me)
    bm.free()
    obj_g = bpy.data.objects.new("_ver_ground", me)
    mat_g = bpy.data.materials.new("_ver_ground_mat")
    bsdf = mat_g.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.16, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(mat_g)
    scene.collection.objects.link(obj_g)
    return sky, bg


def aim(cam_obj, pos_uv, tgt_uv, lens=26.0):
    p = uv_vec(*pos_uv)
    t = uv_vec(*tgt_uv)
    cam_obj.location = p
    cam_obj.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.type = "PERSP"
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 400.0


def main():
    REV_DIR.mkdir(parents=True, exist_ok=True)
    REND_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    report = run_audit()
    with open(REV_DIR / "inspection_report.json", "w") as f:
        json.dump(report, f, indent=2)
    print("INDEPENDENT_AUDIT_SUMMARY:", json.dumps({
        "sha256": report["sha256"],
        "non_manifold": report["non_manifold_edges"],
        "inverted": report["inverted_closed_shells"],
        "sat4": report["sat_4mm"],
        "sat6": report["sat_6mm"],
        "floating_18mm": report["floating_gt_18mm_count"],
        "sky_leaks": report["sky_leaks_count"],
        "mirrored_uvs": report["mirrored_img_uvs_count"],
        "bad_paths": len(report["non_portable_image_paths"]),
    }))

    scene = bpy.context.scene
    sky, bg = setup_cycles(scene)
    cam_data = bpy.data.cameras.new("_ver_cam")
    cam_obj = bpy.data.objects.new("_ver_cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    probes = [
        # Exterior probes
        ("r01_v_ext_01_north_nd1_droptower.png",     (5.5, 29.0, 4.2),    (-9.5, 14.5, 4.0),  30.0, 32.0, 55.0,  -0.35),
        ("r01_v_ext_02_south_sd1_step_s3.png",       (-9.0, -37.0, 3.2),  (-11.0, -24.5, 2.8),30.0, 34.0, 160.0, -0.35),
        # Interior probes
        ("r01_v_int_01_break_room_corner.png",       (11.6, -18.8, 1.55), (14.2, -24.1, 1.45),25.0, 34.0, 125.0, 0.08),
        ("r01_v_int_02_restroom_ada_stall.png",      (17.8, -19.2, 1.35), (20.4, -21.8, 0.85),22.0, 34.0, 125.0, 0.08),
        ("r01_v_int_03_water_chem_fume_shower.png",  (4.0, 11.2, 1.55),   (-6.5, 13.8, 1.25), 22.0, 34.0, 125.0, 0.08),
        ("r01_v_int_04_mezz_stair_side.png",         (-16.2, -16.2, 1.85),(-10.5, -13.0, 1.65),22.0, 34.0, 125.0, 0.08),
        ("r01_v_int_05_main_spine_corridor.png",     (19.5, 6.9, 1.55),   (-9.0, 6.9, 1.45),  24.0, 34.0, 125.0, 0.08),
    ]
    for fname, pos, tgt, lens, elev, rot, exp in probes:
        sky.sun_elevation = math.radians(elev)
        sky.sun_rotation = math.radians(rot)
        scene.view_settings.exposure = exp
        aim(cam_obj, pos, tgt, lens=lens)
        scene.render.filepath = str(REND_DIR / fname)
        bpy.ops.render.render(write_still=True)

    print(f"VERIFIER_PROBES_DONE in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
