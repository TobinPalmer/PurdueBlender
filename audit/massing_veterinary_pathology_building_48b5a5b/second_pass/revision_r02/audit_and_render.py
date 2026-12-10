"""
Fresh-open verification audit + 27-view Cycles METAL GPU render suite for:
R142 Veterinary Pathology Building (VPTH, 725 Harrison Street) — revision_r02
Asset: modular/buildings/massing_veterinary_pathology_building_48b5a5b.blend
"""
from __future__ import annotations

import hashlib
import json
import math
import time
from collections import defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_veterinary_pathology_building_48b5a5b"
REPO_ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BLEND_PATH = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
OUT_DIR = REPO_ROOT / "audit" / ASSET_ID / "second_pass" / "revision_r02"
EXT_DIR = OUT_DIR / "renders_exterior"
INT_DIR = OUT_DIR / "renders_interior"

# Exact VPTH centroid-local frame transform (matching builder!)
CX0, CY0 = -2.450, +7.968
TH = -0.03120
COS_T, SIN_T = math.cos(TH), math.sin(TH)

Z_F01 = 1.35
Z_F02 = 5.42


def to_local3(u: float, v: float, z: float) -> Vector:
    return Vector((CX0 + u * COS_T - v * SIN_T, CY0 + u * SIN_T + v * COS_T, z))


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
    def side(p): return ex * (p[1] - a[1]) - ey * (p[0] - a[0])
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


def tri_overlap_area_2d(t1, t2):
    def area2(p):
        return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
    p1, p2 = list(t1), list(t2)
    if area2(p1) < 0: p1.reverse()
    if area2(p2) < 0: p2.reverse()
    poly = p1
    for i in range(3):
        poly = clip_poly_2d(poly, p2[i], p2[(i + 1) % 3])
        if len(poly) < 3:
            return 0.0
    return abs(area2(poly)) * 0.5


def run_fresh_open_audit() -> dict:
    bpy.ops.wm.open_mainfile(filepath=str(BLEND_PATH))
    report = {}
    report["asset_id"] = ASSET_ID
    report["revision"] = "revision_r02"
    report["blend_path"] = str(BLEND_PATH.relative_to(REPO_ROOT))
    report["sha256"] = sha256_file(BLEND_PATH)
    report["size_bytes"] = BLEND_PATH.stat().st_size
    report["blender_version"] = bpy.app.version_string
    report["scenes"] = [s.name for s in bpy.data.scenes]
    report["collections"] = [c.name for c in bpy.data.collections]
    root = bpy.data.objects.get(f"AssetRoot_{ASSET_ID}")
    report["root_present"] = root is not None
    report["unparented_objects"] = [o.name for o in bpy.data.objects if o != root and o.parent != root]
    report["cameras_count"] = len(bpy.data.cameras)
    report["fonts_count"] = len(bpy.data.fonts)
    report["curves_count"] = len(bpy.data.curves)
    report["libraries_count"] = len(bpy.data.libraries)

    packed_imgs, unpacked_imgs, bad_host_paths = [], [], []
    for img in bpy.data.images:
        if img.name in ("Render Result", "Viewer Node"):
            continue
        for p in [img.filepath] + [pf.filepath for pf in img.packed_files]:
            if any(tok in p for tok in ("/Users/", "/tmp/", "/var/folders/")):
                bad_host_paths.append({"name": img.name, "filepath": p})
        if img.packed_file is None:
            unpacked_imgs.append(img.name)
        else:
            packed_imgs.append({"name": img.name, "size": list(img.size), "channels": img.channels, "filepath": img.filepath})
    report["packed_images_count"] = len(packed_imgs)
    report["packed_images"] = packed_imgs
    report["unpacked_images"] = unpacked_imgs
    report["non_empty_image_paths"] = bad_host_paths

    flat_2node, img_mats, obj_coord_brick, wave_wood = [], set(), [], []
    for m in bpy.data.materials:
        if m.node_tree is None or len(m.node_tree.nodes) <= 2:
            flat_2node.append(m.name)
        else:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE" and n.image:
                    img_mats.add(m.name)
                if n.type == "TEX_BRICK":
                    for lnk in m.node_tree.links:
                        if lnk.to_node == n and lnk.from_socket.name == "Object":
                            obj_coord_brick.append(m.name)
                if n.type == "TEX_WAVE" and any(k in m.name.lower() for k in ("wood", "oak", "walnut")):
                    wave_wood.append(m.name)
    report["materials_total"] = len(bpy.data.materials)
    report["flat_2node_materials"] = flat_2node
    report["obj_coord_tex_brick"] = obj_coord_brick
    report["wave_wood_shaders"] = wave_wood

    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    report["lights_total"] = len(lights)
    report["visible_lights"] = [l.name for l in lights if (l.visible_camera or l.visible_glossy or l.visible_transmission)]

    mesh_objs = [o for o in bpy.data.objects if o.type == "MESH"]
    all_verts, all_tris, tri_meta = [], [], []
    inverted_shells, islands_info, mirrored_img_uvs = [], [], []
    total_verts = total_polys = islands_total = closed_islands = non_manifold_edges = 0
    non_manifold_by_obj = {}
    g_min = Vector((1e9, 1e9, 1e9))
    g_max = Vector((-1e9, -1e9, -1e9))

    for obj in mesh_objs:
        me = obj.data; mw = obj.matrix_world
        total_verts += len(me.vertices); total_polys += len(me.polygons)
        bm = bmesh.new(); bm.from_mesh(me)
        bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        nm = sum(1 for e in bm.edges if len(e.link_faces) != 2)
        if nm:
            non_manifold_edges += nm
            non_manifold_by_obj[obj.name] = nm
        uv_layer = bm.loops.layers.uv.active
        wcoords = [mw @ v.co for v in bm.verts]
        for p in wcoords:
            g_min.x = min(g_min.x, p.x); g_min.y = min(g_min.y, p.y); g_min.z = min(g_min.z, p.z)
            g_max.x = max(g_max.x, p.x); g_max.y = max(g_max.y, p.y); g_max.z = max(g_max.z, p.z)
        if uv_layer is not None:
            for f in bm.faces:
                mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else ""
                if mn not in img_mats:
                    continue
                uvs = [l[uv_layer].uv for l in f.loops]
                a2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
                if a2 < -1e-6:
                    mirrored_img_uvs.append({"obj": obj.name, "mat": mn, "area2": round(a2, 5)})
        visited = [False] * len(bm.verts)
        for v in bm.verts:
            if visited[v.index]:
                continue
            comp_verts, comp_faces = [], set()
            q = deque([v]); visited[v.index] = True
            while q:
                cur = q.popleft(); comp_verts.append(cur.index)
                for e in cur.link_edges:
                    ov = e.other_vert(cur)
                    if not visited[ov.index]:
                        visited[ov.index] = True; q.append(ov)
                for f in cur.link_faces:
                    comp_faces.add(f)
            islands_total += 1
            is_closed = len(comp_faces) >= 4 and all(len(e.link_faces) == 2 for f in comp_faces for e in f.edges)
            pts = [wcoords[vi] for vi in comp_verts]
            if is_closed:
                closed_islands += 1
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
            islands_info.append({"id": islands_total - 1, "obj": obj.name, "mn": mn, "mx": mx, "pts": pts,
                                 "faces": [[wcoords[l.vert.index] for l in f.loops] for f in comp_faces]})
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
        base_idx = len(all_verts)
        for v in bm.verts: all_verts.append(mw @ v.co)
        for f in bm.faces:
            mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            idxs = (base_idx + f.verts[0].index, base_idx + f.verts[1].index, base_idx + f.verts[2].index)
            p0, p1, p2 = all_verts[idxs[0]], all_verts[idxs[1]], all_verts[idxs[2]]
            cr = (p1 - p0).cross(p2 - p0)
            area = cr.length * 0.5
            if area < 1e-8:
                continue
            n = cr.normalized()
            all_tris.append(idxs); tri_meta.append((obj.name, mn, n, n.dot(p0), (p0, p1, p2), area))
        bm.free()

    report["mesh_objects"] = [o.name for o in mesh_objs]
    report["bounds_min"] = [round(x, 4) for x in g_min]
    report["bounds_max"] = [round(x, 4) for x in g_max]
    report["total_verts"] = total_verts; report["total_polys"] = total_polys
    report["islands_total"] = islands_total; report["closed_islands"] = closed_islands
    report["non_manifold_edges"] = non_manifold_edges
    report["non_manifold_by_obj"] = non_manifold_by_obj
    report["inverted_closed_shells"] = len(inverted_shells)
    report["mirrored_img_uvs_count"] = len(mirrored_img_uvs)

    # Exact BVH SAT 4mm & 6mm
    bvh_sat = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True, epsilon=0.0065)
    pairs = bvh_sat.overlap(bvh_sat)
    sat4 = {"diff_mat": 0, "cross_obj_same_mat": 0, "same_obj_same_mat": 0}
    sat6 = {"diff_mat": 0, "cross_obj_same_mat": 0, "same_obj_same_mat": 0}
    seen = set()
    for i, j in pairs:
        if i >= j or (i, j) in seen: continue
        seen.add((i, j))
        o1, m1, n1, d1, v1, _ = tri_meta[i]; o2, m2, n2, d2, v2, _ = tri_meta[j]
        if n1.dot(n2) < 0.994: continue
        c2 = (v2[0] + v2[1] + v2[2]) / 3.0
        dist = abs(n1.dot(c2) - d1)
        if dist > 0.006: continue
        up = Vector((0, 0, 1)) if abs(n1.z) < 0.9 else Vector((1, 0, 0))
        ux = n1.cross(up).normalized(); vx = n1.cross(ux).normalized()
        if tri_overlap_area_2d([(p.dot(ux), p.dot(vx)) for p in v1], [(p.dot(ux), p.dot(vx)) for p in v2]) < 1e-4:
            continue
        cat = "diff_mat" if m1 != m2 else ("cross_obj_same_mat" if o1 != o2 else "same_obj_same_mat")
        sat6[cat] += 1
        if dist <= 0.004: sat4[cat] += 1
    report["sat_4mm"] = sat4
    report["sat_6mm"] = sat6

    # Exact BFS floating check from Z <= 0.12 m (tol = 18 mm)
    TOL = 0.018; cell = 1.2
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
                b = len(vs); vs.extend(fp)
                for k in range(1, len(fp) - 1): fs.append((b, b + k, b + k + 1))
            isl_bvhs[idx] = BVHTree.FromPolygons(vs, fs, all_triangles=True)
        return isl_bvhs[idx]
    def aabb_le(a, b, tol):
        return (a["mn"].x <= b["mx"].x + tol and b["mn"].x <= a["mx"].x + tol and
                a["mn"].y <= b["mx"].y + tol and b["mn"].y <= a["mx"].y + tol and
                a["mn"].z <= b["mx"].z + tol and b["mn"].z <= a["mx"].z + tol)
    def isl_touch(i, j, tol):
        b1, b2 = get_bvh(i), get_bvh(j)
        if b1.overlap(b2): return True
        for p in islands_info[i]["pts"]:
            loc, _, _, d = b2.find_nearest(p, tol)
            if loc is not None and d <= tol: return True
        for p in islands_info[j]["pts"]:
            loc, _, _, d = b1.find_nearest(p, tol)
            if loc is not None and d <= tol: return True
        for face in islands_info[i]["faces"]:
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b2.find_nearest(c, tol)
            if loc is not None and d <= tol: return True
        for face in islands_info[j]["faces"]:
            c = sum(face, Vector((0, 0, 0))) / len(face)
            loc, _, _, d = b1.find_nearest(c, tol)
            if loc is not None and d <= tol: return True
        return False

    grounded = [False] * len(islands_info)
    q = deque()
    for idx, isl in enumerate(islands_info):
        if isl["mn"].z <= 0.12:
            grounded[idx] = True; q.append(idx)
    while q:
        cur = q.popleft(); isl = islands_info[cur]; mn, mx = isl["mn"], isl["mx"]
        cands = set()
        for ix in range(int(math.floor((mn.x - TOL) / cell)), int(math.floor((mx.x + TOL) / cell)) + 1):
            for iy in range(int(math.floor((mn.y - TOL) / cell)), int(math.floor((mx.y + TOL) / cell)) + 1):
                for iz in range(int(math.floor((mn.z - TOL) / cell)), int(math.floor((mx.z + TOL) / cell)) + 1):
                    for nb in grid[(ix, iy, iz)]:
                        if not grounded[nb]: cands.add(nb)
        for nb in cands:
            if aabb_le(isl, islands_info[nb], TOL) and isl_touch(cur, nb, TOL):
                grounded[nb] = True; q.append(nb)
    report["floating_gt_18mm_count"] = sum(1 for g in grounded if not g)

    # Glazing blockage + frosted panes
    ng_verts, ng_tris, ng_meta = [], [], []
    for obj in mesh_objs:
        if obj.name == "VPTH_Exterior_Glazing": continue
        me = obj.data; mw = obj.matrix_world
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:])
        for f in bm.faces:
            mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            b = len(ng_verts)
            for l in f.loops: ng_verts.append(mw @ l.vert.co)
            ng_tris.append((b, b + 1, b + 2)); ng_meta.append((obj.name, mn))
        bm.free()
    ng_bvh = BVHTree.FromPolygons(ng_verts, ng_tris, all_triangles=True)
    glaz = bpy.data.objects["VPTH_Exterior_Glazing"]; mw_g = glaz.matrix_world
    bm_g = bmesh.new(); bm_g.from_mesh(glaz.data)
    blocked_struct = blocked_furn = frosted_panes = 0
    for f in bm_g.faces:
        mn = glaz.data.materials[f.material_index].name if (0 <= f.material_index < len(glaz.data.materials) and glaz.data.materials[f.material_index]) else ""
        if "frost" in mn.lower(): frosted_panes += 1
        if f.calc_area() < 0.08: continue
        pts = [mw_g @ l.vert.co for l in f.loops]
        fc = sum(pts, Vector((0, 0, 0))) / len(pts)
        n_in = -(mw_g.to_3x3() @ f.normal).normalized()
        spts = [fc] + [fc.lerp(p, 0.65) for p in pts[:4]]
        hs = hf = False
        for sp in spts:
            hp, _, ip, _ = ng_bvh.ray_cast(sp + n_in * 0.02, n_in, 0.25)
            hm, _, im, _ = ng_bvh.ray_cast(sp - n_in * 0.02, -n_in, 0.25)
            if hp is not None and "Furn" not in ng_meta[ip][0] and "Trim" not in ng_meta[ip][0]: hs = True
            elif hm is not None and "Furn" not in ng_meta[im][0] and "Trim" not in ng_meta[im][0]: hs = True
            hf_p, _, ifu, _ = ng_bvh.ray_cast(sp + n_in * 0.02, n_in, 0.55)
            if hf_p is not None and "Furn" in ng_meta[ifu][0]: hf = True
        if hs: blocked_struct += 1
        if hf: blocked_furn += 1
    bm_g.free()
    report["frosted_glass_faces"] = frosted_panes
    report["blocked_glazing_structural_count"] = blocked_struct
    report["window_blocked_by_furniture_count"] = blocked_furn

    # Direct sky leaks
    full_bvh = BVHTree.FromPolygons(all_verts, all_tris, all_triangles=True)
    sky_leaks = 0
    golden = math.pi * (3.0 - math.sqrt(5.0))
    for l in lights:
        orig = l.matrix_world.translation
        for k in range(64):
            z_dir = 0.08 + 0.92 * (k + 0.5) / 64.0
            r = math.sqrt(max(0.0, 1.0 - z_dir * z_dir)); th = golden * k
            dvec = Vector((r * math.cos(th), r * math.sin(th), z_dir)).normalized()
            if full_bvh.ray_cast(orig, dvec, 60.0)[0] is None:
                sky_leaks += 1; break
    report["sky_leaks_count"] = sky_leaks
    return report


def setup_cycles_render(scene: bpy.types.Scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    scene.cycles.device = "GPU"
    scene.cycles.samples = 20
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.030
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 854
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.28

    # Physical Nishita MULTIPLE_SCATTERING sky (calibrated for Blender 5.3 AgX!)
    w = bpy.data.worlds.new("VPTH_Render_World")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(-135.0)
    sky.air_density = 1.15
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 0.90
    bg.inputs["Strength"].default_value = 0.19
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Temporary non-saved landscaped ground context plane at Z=-0.015 m (never saved to .blend!)
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((-140, -140, -0.015), (140, -140, -0.015), (140, 140, -0.015), (-140, 140, -0.015))]
    bm.faces.new(vs)
    me = bpy.data.meshes.new("_temp_ground")
    bm.to_mesh(me); bm.free()
    mat_g = bpy.data.materials.new("_temp_ground_mat")
    mat_g.use_nodes = True
    g_nt = mat_g.node_tree
    bsdf = g_nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.20, 0.10, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(mat_g)
    obj_g = bpy.data.objects.new("_temp_ground", me)
    scene.collection.objects.link(obj_g)
    return sky, bg, obj_g


def aim_camera(cam_obj: bpy.types.Object, loc_uvz: tuple[float, float, float], tgt_uvz: tuple[float, float, float],
               lens: float = 32.0, ortho_scale: float | None = None):
    loc = to_local3(*loc_uvz)
    tgt = to_local3(*tgt_uvz)
    cam_obj.location = loc
    direction = tgt - loc
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.08
    cam_obj.data.clip_end = 400.0


def render_cutaway(scene: bpy.types.Scene, cam_obj: bpy.types.Object, z_cut: float, out_path: Path):
    """Temporary horizontal boolean-free mesh-slice cutaway (never saved to .blend!)."""
    backups = []
    for obj in [o for o in bpy.data.objects if o.type == "MESH" and not o.name.startswith("_temp")]:
        orig_me = obj.data
        dup_me = orig_me.copy()
        bm = bmesh.new(); bm.from_mesh(dup_me)
        mw = obj.matrix_world
        del_faces = [f for f in bm.faces if min((mw @ v.co).z for v in f.verts) > z_cut]
        if del_faces:
            bmesh.ops.delete(bm, geom=del_faces, context="FACES")
        del_faces2 = [f for f in bm.faces if (mw @ f.calc_center_median()).z > z_cut - 0.05]
        if del_faces2:
            bmesh.ops.delete(bm, geom=del_faces2, context="FACES")
        bm.to_mesh(dup_me); bm.free()
        obj.data = dup_me
        backups.append((obj, orig_me, dup_me))

    aim_camera(cam_obj, (+8.5, -10.5, 52.0), (+8.5, -10.5, 0.0), ortho_scale=68.0)
    cam_obj.rotation_euler = (0.0, 0.0, TH)
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)

    for obj, orig_me, dup_me in backups:
        obj.data = orig_me
        bpy.data.meshes.remove(dup_me)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    EXT_DIR.mkdir(parents=True, exist_ok=True)
    INT_DIR.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    audit = run_fresh_open_audit()
    with open(OUT_DIR / "fresh_open_check.json", "w") as f:
        json.dump(audit, f, indent=2)
    print("FRESH_OPEN_AUDIT_OK:", json.dumps({
        "sha256": audit["sha256"],
        "non_manifold_edges": audit["non_manifold_edges"],
        "sat4": audit["sat_4mm"],
        "sat6": audit["sat_6mm"],
        "floating_18mm": audit["floating_gt_18mm_count"],
        "inverted": audit["inverted_closed_shells"],
        "blocked_struct": audit["blocked_glazing_structural_count"],
        "blocked_furn": audit["window_blocked_by_furniture_count"],
        "sky_leaks": audit["sky_leaks_count"],
        "bad_host_paths": len(audit["non_empty_image_paths"]),
    }))

    scene = bpy.context.scene
    sky, bg, obj_g = setup_cycles_render(scene)
    cam_data = bpy.data.cameras.new("_temp_cam")
    cam_obj = bpy.data.objects.new("_temp_cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    ext_shots = [
        ("ext_01_ne_hero_s07.png",               (+30.0, +20.0, 5.5), (+6.0, +2.0, 6.2),   35.0, -125.0),
        ("ext_02_west_panorama_s08.png",         (-37.0, -10.0, 5.0), (-8.0, -10.0, 5.2),  30.0, +115.0),
        ("ext_03_north_harrison_portal_s10.png", (-0.2, +26.5, 4.2),  (-0.2, +9.2, 5.6),   32.0, -145.0),
        ("ext_04_se_curved_corridor_s12.png",    (+34.0, -28.0, 5.5), (+13.0, -9.5, 5.5),  32.0, -55.0),
        ("ext_05_south_m2_gable_s13.png",        (-0.5, -49.0, 5.0),  (+0.0, -24.0, 5.2),  35.0, -35.0),
        ("ext_06_nw_oblique_s11.png",            (-31.0, +24.0, 8.5), (-4.0, +1.0, 5.8),   32.0, +145.0),
        ("ext_07_aerial_nadir_s01.png",          (+8.5, -12.0, 88.0), (+8.5, -10.0, 4.0),  34.0, -135.0),
        ("ext_08_east_m4_vestibule_shed.png",    (+38.0, +16.0, 8.0), (+22.0, -3.5, 3.8),  32.0, -125.0),
        ("ext_09_m2_west_blind_arches_s08.png",  (-21.5, -24.0, 4.2), (-9.0, -25.0, 4.0),  36.0, +105.0),
    ]
    renders_meta = []
    for fname, loc, tgt, lens, sun_rot in ext_shots:
        sky.sun_rotation = math.radians(sun_rot)
        bg.inputs["Strength"].default_value = 0.19
        scene.view_settings.exposure = 0.28
        aim_camera(cam_obj, loc, tgt, lens=lens)
        out_p = EXT_DIR / fname
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        renders_meta.append({"file": str(out_p.relative_to(OUT_DIR)), "category": "exterior", "blend_sha256": audit["sha256"]})

    # Interior shots (crisp natural daylight + native warm/lab Cycles AREA lights!)
    sky.sun_rotation = math.radians(-135.0)
    bg.inputs["Strength"].default_value = 0.17
    scene.view_settings.exposure = 0.35
    int_shots = [
        ("int_01_f01_classroom_112_s14.png",       (+13.8, +7.6, Z_F01 + 2.25), (+2.6, +4.8, Z_F01 + 1.35),   22.0),
        ("int_02_f01_north_lobby_corridor.png",    (-0.2, +8.35, Z_F01 + 1.65), (-0.2, -5.0, Z_F01 + 1.45),   21.0),
        ("int_03_f01_cpb_office_101.png",          (-3.1, +2.7, Z_F01 + 1.65),  (-7.4, +5.6, Z_F01 + 1.15),   22.0),
        ("int_04_f01_conference_109.png",          (+7.9, -2.7, Z_F01 + 1.70),  (+2.4, -6.5, Z_F01 + 1.25),   22.0),
        ("int_05_f01_restroom_105_frosted.png",    (-9.2, -2.55, Z_F01 + 1.65), (-9.4, -7.8, Z_F01 + 1.15),   21.0),
        ("int_06_m2_necropsy_lab_122.png",         (-2.4, -10.1, Z_F01 + 1.70), (-5.8, -14.8, Z_F01 + 1.15),  22.0),
        ("int_07_m2_histopathology_lab_121.png",   (+2.4, -10.2, Z_F01 + 1.70), (+5.6, -14.8, Z_F01 + 1.25),  22.0),
        ("int_08_m4_curved_corridor.png",          (+19.8, -1.8, 1.55),         (+24.2, -8.2, 1.40),          22.0),
        ("int_09_f02_microscopy_lab_212.png",      (+14.8, +7.9, Z_F02 + 1.75), (+4.2, +4.4, Z_F02 + 1.20),   22.0),
        ("int_10_f02_molecular_core_205.png",      (+1.5, -2.8, Z_F02 + 1.70),  (+5.8, -7.2, Z_F02 + 1.20),   22.0),
        ("int_11_f02_east_stair_1s02.png",         (+9.6, +0.2, Z_F02 + 1.65),  (+15.6, -0.1, Z_F02 + 2.65),  20.0),
        ("int_12_f02_balconette_alcove.png",       (-0.2, +2.6, Z_F02 + 1.65),  (-0.2, +8.6, Z_F02 + 1.45),   21.0),
        # Dedicated review_r01 finding-proof interior probes (R01-F03, R01-F04, R01-F05, R01-F06!)
        ("int_13_f01_west_stair_1s01.png",         (-9.2, -0.2, Z_F01 + 1.70),  (-15.5, +0.1, Z_F01 + 1.20),  20.0),
        ("int_14_m2_1h04_south_guardrail.png",     (-0.6, -24.0, Z_F01 + 1.65), (+0.6, -30.5, Z_F01 + 0.90),  22.0),
        ("int_15_f02_office_201.png",              (-15.2, +2.8, Z_F02 + 1.65), (-11.2, +6.6, Z_F02 + 1.15),  22.0),
        ("int_16_f01_restroom_105_ajar_stall.png", (-9.95, -4.65, Z_F01 + 1.48), (-7.35, -4.75, Z_F01 + 0.72),   22.0),
    ]
    for fname, loc, tgt, lens in int_shots:
        aim_camera(cam_obj, loc, tgt, lens=lens)
        out_p = INT_DIR / fname
        scene.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        renders_meta.append({"file": str(out_p.relative_to(OUT_DIR)), "category": "interior", "blend_sha256": audit["sha256"]})

    # Uncropped architectural floorplan cutaways (F01 & F02!)
    bg.inputs["Strength"].default_value = 0.24
    scene.view_settings.exposure = 0.25
    for fname, z_cut in (("cut_01_f01_plan.png", Z_F01 + 2.35), ("cut_02_f02_plan.png", Z_F02 + 2.35)):
        out_p = INT_DIR / fname
        render_cutaway(scene, cam_obj, z_cut, out_p)
        renders_meta.append({"file": str(out_p.relative_to(OUT_DIR)), "category": "cutaway", "blend_sha256": audit["sha256"]})

    meta = {
        "asset_id": ASSET_ID,
        "revision": "revision_r02",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "blend_path": str(BLEND_PATH.relative_to(REPO_ROOT)),
        "blend_sha256": audit["sha256"],
        "blend_size_bytes": audit["size_bytes"],
        "blender_version": bpy.app.version_string,
        "render_engine": "CYCLES_METAL_GPU",
        "render_samples": 20,
        "render_resolution": [1280, 854],
        "renders_count": len(renders_meta),
        "stale_renders": 0,
        "elapsed_seconds": round(time.time() - t0, 1),
        "technical_gates": {
            "non_manifold_edges": audit["non_manifold_edges"],
            "sat_4mm": audit["sat_4mm"],
            "sat_6mm": audit["sat_6mm"],
            "floating_gt_18mm_count": audit["floating_gt_18mm_count"],
            "inverted_closed_shells": audit["inverted_closed_shells"],
            "mirrored_img_uvs_count": audit["mirrored_img_uvs_count"],
            "blocked_glazing_structural_count": audit["blocked_glazing_structural_count"],
            "window_blocked_by_furniture_count": audit["window_blocked_by_furniture_count"],
            "frosted_glass_faces": audit["frosted_glass_faces"],
            "sky_leaks_count": audit["sky_leaks_count"],
            "flat_2node_materials": len(audit["flat_2node_materials"]),
            "obj_coord_tex_brick": len(audit["obj_coord_tex_brick"]),
            "wave_wood_shaders": len(audit["wave_wood_shaders"]),
            "non_empty_image_paths": len(audit["non_empty_image_paths"]),
            "visible_lights": len(audit["visible_lights"]),
            "bounds_min": audit["bounds_min"],
            "bounds_max": audit["bounds_max"],
        },
        "renders": renders_meta,
    }
    with open(OUT_DIR / "metadata.json", "w") as f:
        json.dump(meta, f, indent=2)
    print(f"VPTH_R02_RENDER_COMPLETE: {len(renders_meta)} PNGs, stale=0, elapsed={meta['elapsed_seconds']}s, sha256={audit['sha256']}")


if __name__ == "__main__":
    main()
