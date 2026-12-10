"""
Independent Reviewer #1 (verifier-1) Forensic Audit & Cycles Probe Suite
R142 Veterinary Pathology Building (VPTH, 725 Harrison St) — review_r01
Asset: modular/buildings/massing_veterinary_pathology_building_48b5a5b.blend
STRICTLY READ-ONLY on .blend; writes ONLY under audit/<id>/second_pass/review_r01/.
"""
from __future__ import annotations

import hashlib
import json
import math
import time
from collections import Counter, defaultdict, deque
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_veterinary_pathology_building_48b5a5b"
REPO_ROOT = Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BLEND_PATH = REPO_ROOT / "modular" / "buildings" / f"{ASSET_ID}.blend"
REV_DIR = REPO_ROOT / "audit" / ASSET_ID / "second_pass" / "review_r01"
REND_DIR = REV_DIR / "renders"

CX0, CY0 = -2.450, +7.968
TH = -0.03120
COS_T, SIN_T = math.cos(TH), math.sin(TH)
Z_F01 = 1.35
Z_F02 = 5.42


def to_local3(u: float, v: float, z: float) -> Vector:
    return Vector((CX0 + u * COS_T - v * SIN_T, CY0 + u * SIN_T + v * COS_T, z))


def to_uv(x: float, y: float) -> tuple[float, float]:
    dx, dy = x - CX0, y - CY0
    return (dx * COS_T + dy * SIN_T, -dx * SIN_T + dy * COS_T)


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
    root_name = f"AssetRoot_{ASSET_ID}"
    root_obj = bpy.data.objects.get(root_name)
    report["root_present"] = root_obj is not None
    report["root_location"] = [round(c, 5) for c in root_obj.location] if root_obj else None
    report["unparented_objects"] = [o.name for o in bpy.data.objects if o.name != root_name and o.parent != root_obj]
    report["cameras_count"] = len(bpy.data.cameras)
    report["fonts_count"] = len(bpy.data.fonts)
    report["curves_count"] = len(bpy.data.curves)
    report["libraries_count"] = len(bpy.data.libraries)

    # Images & packed_files portability audit
    packed_imgs, unpacked_imgs, bad_paths, bad_packed_paths = [], [], [], []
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
            if p and (p.startswith("/") or "/Users/" in p or "/tmp/" in p or "/var/" in p or "\\" in p):
                bad_paths.append({"name": img.name, "path": p})
        for p in pfs:
            if p and not (p.startswith("//") or p == ""):
                bad_packed_paths.append({"name": img.name, "path": p})
    report["packed_images_count"] = len(packed_imgs)
    report["packed_images"] = packed_imgs
    report["unpacked_images"] = unpacked_imgs
    report["host_or_abs_image_paths"] = bad_paths
    report["non_portable_packed_filepaths"] = bad_packed_paths

    # Materials forensic audit
    flat_2node, obj_brick, wave_wood = [], [], []
    mat_summary = {}
    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.node_tree:
            flat_2node.append(mat.name)
            continue
        nodes = list(mat.node_tree.nodes)
        if len(nodes) <= 2:
            flat_2node.append(mat.name)
        bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        for n in nodes:
            if n.type == "TEX_BRICK":
                vec = n.inputs["Vector"]
                if vec.is_linked and vec.links[0].from_node.type == "TEX_COORD" and vec.links[0].from_socket.name == "Object":
                    obj_brick.append(mat.name)
            if n.type == "TEX_WAVE" and any(k in mat.name.lower() for k in ("wood", "oak", "walnut", "mahogany", "cherry", "plank")):
                wave_wood.append(mat.name)
        if bsdf:
            def inp_val(k):
                if k not in bsdf.inputs:
                    return None
                s = bsdf.inputs[k]
                if s.is_linked:
                    return f"linked:{s.links[0].from_node.type}"
                v = s.default_value
                return [round(float(x), 3) for x in v] if hasattr(v, "__len__") else round(float(v), 3)
            mat_summary[mat.name] = {
                "nodes": len(nodes),
                "Base Color": inp_val("Base Color"),
                "Metallic": inp_val("Metallic"),
                "Roughness": inp_val("Roughness"),
                "IOR": inp_val("IOR"),
                "Transmission Weight": inp_val("Transmission Weight"),
                "Alpha": inp_val("Alpha"),
                "Coat Weight": inp_val("Coat Weight"),
            }
    report["materials_total"] = len(bpy.data.materials)
    report["flat_2node_materials"] = flat_2node
    report["obj_coord_tex_brick"] = obj_brick
    report["wave_wood_shaders"] = wave_wood
    report["key_materials"] = {
        k: v for k, v in mat_summary.items()
        if any(t in k.lower() for t in ("roof", "glass", "brick", "stone", "oak", "wood", "steel", "chrome", "brass", "plaster", "drywall", "tile"))
    }

    # Lights audit
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    vis_lights = [o.name for o in lights if (o.visible_camera or o.visible_glossy or o.visible_transmission)]
    report["lights_total"] = len(lights)
    report["visible_lights"] = vis_lights

    # Geometry, non-manifold, inverted shells, islands, SAT, BFS floating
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
    m3a_north_materials = Counter()
    m4b_bounds_polys = 0
    m4b_mats = Counter()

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

        # Inspect M3a upper North face and M4b shed
        for f in bm.faces:
            fc = mw @ f.calc_center_median()
            u, v = to_uv(fc.x, fc.y)
            mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            if 8.0 <= u <= 15.0 and -13.5 <= v <= -7.5 and fc.z >= 11.5:
                wn = (mw.to_3x3() @ f.normal).normalized()
                if wn.y > 0.7:
                    m3a_north_materials[mn] += 1
            if 26.0 <= u <= 34.0 and -10.5 <= v <= -5.0:
                m4b_bounds_polys += 1
                m4b_mats[mn] += 1

        # Mirrored image UVs
        uv_layer = bm.loops.layers.uv.active
        if uv_layer:
            img_mats = set()
            for mat in me.materials:
                if mat and mat.use_nodes and mat.node_tree:
                    if any(n.type == "TEX_IMAGE" and n.image for n in mat.node_tree.nodes):
                        img_mats.add(mat.name)
            for f in bm.faces:
                mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else ""
                if mn not in img_mats:
                    continue
                if any(k in mn.lower() for k in ("plaque", "chalk", "histol", "exit", "sign")):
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
    report["mirrored_sign_uvs"] = mirrored_img_uvs
    report["m3a_north_upper_materials"] = dict(m3a_north_materials)
    report["m4b_shed_polys"] = m4b_bounds_polys
    report["m4b_shed_materials"] = dict(m4b_mats)

    # Exact BVH SAT 4mm & 6mm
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

    # Exact Component-Graph BFS Floating (>18 mm from Z <= 0.12 m)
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

    # Glazing blockage & frosted panes & interior brick reveal check
    ng_verts, ng_tris, ng_meta = [], [], []
    for obj in mesh_objs:
        if obj.name == "VPTH_Exterior_Glazing":
            continue
        me = obj.data
        mw = obj.matrix_world
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        for f in bm.faces:
            mn = me.materials[f.material_index].name if (0 <= f.material_index < len(me.materials) and me.materials[f.material_index]) else "None"
            b = len(ng_verts)
            for l in f.loops:
                ng_verts.append(mw @ l.vert.co)
            ng_tris.append((b, b + 1, b + 2))
            ng_meta.append((obj.name, mn))
        bm.free()
    ng_bvh = BVHTree.FromPolygons(ng_verts, ng_tris, all_triangles=True)
    glaz = bpy.data.objects["VPTH_Exterior_Glazing"]
    mw_g = glaz.matrix_world
    bm_g = bmesh.new()
    bm_g.from_mesh(glaz.data)
    blocked_struct = blocked_furn = frosted_panes = clear_panes = 0
    for f in bm_g.faces:
        mn = glaz.data.materials[f.material_index].name if (0 <= f.material_index < len(glaz.data.materials) and glaz.data.materials[f.material_index]) else ""
        if "frost" in mn.lower():
            frosted_panes += 1
        elif "glass" in mn.lower():
            clear_panes += 1
        else:
            continue
        c = mw_g @ f.calc_center_median()
        n = (mw_g.to_3x3() @ f.normal).normalized()
        for sign in (-1.0, 1.0):
            loc, _, idx, dist = ng_bvh.ray_cast(c + n * (sign * 0.02), n * sign, 0.55)
            if loc is not None and idx is not None:
                o_hit, m_hit = ng_meta[idx]
                if "furnish" in o_hit.lower() and dist <= 0.55:
                    blocked_furn += 1
                elif dist <= 0.25 and "frame" not in m_hit.lower() and "mullion" not in m_hit.lower() and "sill" not in m_hit.lower() and "brick" not in m_hit.lower():
                    blocked_struct += 1
    bm_g.free()
    report["clear_glass_faces"] = clear_panes
    report["frosted_glass_faces"] = frosted_panes
    report["blocked_glazing_structural"] = blocked_struct
    report["blocked_glazing_furniture"] = blocked_furn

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
    scene.view_settings.exposure = 0.28

    world = bpy.data.worlds.new("_ver_world")
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(-130.0)
    sky.air_density = 1.0
    bg.inputs["Strength"].default_value = 0.19
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    scene.world = world

    # Ground plane at Z = -0.004
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=220.0)
    for v in bm.verts:
        v.co.z = -0.004
    me = bpy.data.meshes.new("_ver_ground")
    bm.to_mesh(me)
    bm.free()
    obj_g = bpy.data.objects.new("_ver_ground", me)
    mat_g = bpy.data.materials.new("_ver_ground_mat")
    mat_g.use_nodes = True
    bsdf = mat_g.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.34, 0.36, 0.30, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(mat_g)
    scene.collection.objects.link(obj_g)
    return sky, bg


def aim(cam_obj, loc_uvz, tgt_uvz, lens=26.0):
    loc = to_local3(*loc_uvz)
    tgt = to_local3(*tgt_uvz)
    cam_obj.location = loc
    cam_obj.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.type = "PERSP"
    cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.06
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
        "blocked_struct": report["blocked_glazing_structural"],
        "blocked_furn": report["blocked_glazing_furniture"],
        "sky_leaks": report["sky_leaks_count"],
        "bad_paths": len(report["host_or_abs_image_paths"]),
        "m3a_north_mats": report["m3a_north_upper_materials"],
        "m4b_mats": report["m4b_shed_materials"],
    }))

    scene = bpy.context.scene
    sky, bg = setup_cycles(scene)
    cam_data = bpy.data.cameras.new("_ver_cam")
    cam_obj = bpy.data.objects.new("_ver_cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    probes = [
        # Exterior probes
        ("r01_v_ext_01_north_portal_dormers.png", (+8.5, +24.5, 9.2), (-0.5, +9.2, 6.8), 32.0, -130.0, 0.19, 0.28),
        ("r01_v_ext_02_m2_west_arches_chimney.png", (-22.0, -21.0, 3.8), (-8.8, -20.5, 3.6), 30.0, +110.0, 0.19, 0.28),
        ("r01_v_ext_03_m3a_m3b_m4b_east.png", (+25.0, -4.0, 6.8), (+12.5, -10.5, 6.8), 28.0, -60.0, 0.19, 0.28),
        # Interior probes
        ("r01_v_int_01_restroom_105_stalls.png", (-10.0, -7.8, Z_F01 + 1.55), (-7.8, -3.5, Z_F01 + 1.00), 20.0, -135.0, 0.17, 0.35),
        ("r01_v_int_02_stair_1s01_flights.png", (-10.4, +0.2, Z_F01 + 1.70), (-15.6, -0.3, Z_F01 + 0.65), 20.0, -135.0, 0.17, 0.35),
        ("r01_v_int_03_m2_1h04_south_loft.png", (0.0, -23.0, Z_F01 + 1.65), (0.0, -31.5, Z_F01 + 1.10), 22.0, -135.0, 0.17, 0.35),
        ("r01_v_int_04_f02_office_201.png", (-10.2, +2.8, Z_F02 + 1.65), (-14.8, +7.6, Z_F02 + 1.15), 20.0, -135.0, 0.17, 0.35),
    ]
    for fname, loc, tgt, lens, sun_rot, bg_s, exp in probes:
        sky.sun_rotation = math.radians(sun_rot)
        bg.inputs["Strength"].default_value = bg_s
        scene.view_settings.exposure = exp
        aim(cam_obj, loc, tgt, lens=lens)
        scene.render.filepath = str(REND_DIR / fname)
        bpy.ops.render.render(write_still=True)

    print(f"VERIFIER_PROBES_DONE in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
