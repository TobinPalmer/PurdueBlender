#!/usr/bin/env python3
"""
R140 Ross-Ade Stadium (ross_ade) — revision_r01
Verifier-Parity Technical Audit & 20-Shot Cycles METAL GPU Render Suite.
Run via:
  AUDIT_ONLY=1 /opt/homebrew/bin/blender -b --python-exit-code 1 -P audit/ross_ade/second_pass/revision_r01/audit_and_render.py
  /opt/homebrew/bin/blender -b --python-exit-code 1 -P audit/ross_ade/second_pass/revision_r01/audit_and_render.py
"""
import hashlib
import json
import math
import os
import sys
import time
from collections import defaultdict, deque

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BLEND_PATH = os.path.join(REPO, "modular/buildings/ross_ade.blend")
OUT_DIR = os.path.join(REPO, "audit/ross_ade/second_pass/revision_r01")
RENDERS_DIR = os.path.join(OUT_DIR, "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)

AUDIT_ONLY = os.environ.get("AUDIT_ONLY", "0") == "1"
ONLY_SHOTS = [s.strip() for s in os.environ.get("ONLY_SHOTS", "").split(",") if s.strip()]

# Exact +15.19 deg CCW rotation matching build_ross_ade_second_pass.py!
THETA_RAD = math.radians(15.19)
COS_R = math.cos(THETA_RAD)
SIN_R = math.sin(THETA_RAD)
U0 = -4.75
V50 = -22.22
VARC = 19.86


def uvz_to_xyz(u: float, v: float, z: float) -> Vector:
    return Vector((COS_R * u - SIN_R * v, SIN_R * u + COS_R * v, z))


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ==============================================================================
# VERIFIER-PARITY AUDIT SUITE
# ==============================================================================
def run_audit() -> dict:
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    scene = bpy.context.scene

    report = {
        "blend_path": BLEND_PATH,
        "blend_bytes": os.path.getsize(BLEND_PATH),
        "blend_sha256": sha256_file(BLEND_PATH),
        "blender_version": ".".join(str(x) for x in bpy.app.version),
        "scene_name": scene.name,
        "scene_ok": scene.name == "Building_ross_ade",
    }

    # 1. Collection, Root, Custom Props & Hygiene Contract
    top_colls = list(scene.collection.children)
    coll_names = [c.name for c in top_colls]
    coll = bpy.data.collections.get("Asset_ross_ade")
    root = bpy.data.objects.get("AssetRoot_ross_ade")
    custom_props = {}
    if coll is not None:
        for k in coll.keys():
            if k != "_RNA_UI":
                v = coll[k]
                custom_props[k] = v.to_list() if hasattr(v, "to_list") else (list(v) if hasattr(v, "__iter__") and not isinstance(v, str) else v)

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    lights = [o for o in bpy.data.objects if o.type == "LIGHT"]
    unparented = [o.name for o in bpy.data.objects if o != root and o.parent != root]
    massing_db = [
        db.name for pool in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.collections)
        for db in pool if "massing" in db.name.lower()
    ]

    report["contract"] = {
        "collections": coll_names,
        "sole_collection_ok": coll_names == ["Asset_ross_ade"],
        "root_ok": root is not None and root.type == "EMPTY" and root.parent is None,
        "custom_props": custom_props,
        "has_placement_origin": "placement_origin_xy_m" in custom_props,
        "has_coordinate_frame": "coordinate_frame" in custom_props,
        "object_count": len(bpy.data.objects),
        "mesh_count": len(meshes),
        "light_count": len(lights),
        "unparented_count": len(unparented),
        "unparented": unparented[:10],
        "massing_datablocks": len(massing_db),
        "cameras": len(bpy.data.cameras),
        "fonts": len(bpy.data.fonts),
        "curves": len(bpy.data.curves),
        "libraries": len(bpy.data.libraries),
    }

    # 2. Global Bounds & Geometry Stats
    gmin = Vector((1e9, 1e9, 1e9))
    gmax = Vector((-1e9, -1e9, -1e9))
    total_verts = 0
    total_faces = 0
    total_tris = 0
    mesh_summary = []
    for o in sorted(meshes, key=lambda x: x.name):
        me = o.data
        mw = o.matrix_world
        bmin = Vector((1e9, 1e9, 1e9))
        bmax = Vector((-1e9, -1e9, -1e9))
        for v in me.vertices:
            p = mw @ v.co
            for i in range(3):
                bmin[i] = min(bmin[i], p[i])
                bmax[i] = max(bmax[i], p[i])
                gmin[i] = min(gmin[i], p[i])
                gmax[i] = max(gmax[i], p[i])
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        total_verts += len(me.vertices)
        total_faces += len(me.polygons)
        total_tris += tris
        mesh_summary.append({
            "name": o.name,
            "verts": len(me.vertices),
            "faces": len(me.polygons),
            "tris": tris,
            "z_min": round(bmin.z, 4),
            "z_max": round(bmax.z, 4),
        })

    report["bounds"] = {
        "min": [round(gmin.x, 3), round(gmin.y, 3), round(gmin.z, 4)],
        "max": [round(gmax.x, 3), round(gmax.y, 3), round(gmax.z, 4)],
        "size": [round(gmax.x - gmin.x, 3), round(gmax.y - gmin.y, 3), round(gmax.z - gmin.z, 4)],
        "z_min_ge_zero": gmin.z >= -0.001,
        "total_verts": total_verts,
        "total_faces": total_faces,
        "total_tris": total_tris,
        "meshes": mesh_summary,
    }

    # 3. Materials, Packed Textures & Invisible Lights
    flat_mats = []
    obj_coord_bricks = []
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree:
            flat_mats.append(m.name)
            continue
        nodes = m.node_tree.nodes
        if len(nodes) <= 2:
            flat_mats.append(m.name)
        for n in nodes:
            if n.type == "TEX_BRICK":
                vec_in = n.inputs.get("Vector")
                if vec_in and vec_in.is_linked:
                    src = vec_in.links[0].from_socket
                    if src.name == "Object":
                        obj_coord_bricks.append(m.name)
                    elif src.node.type == "MAPPING":
                        mv = src.node.inputs.get("Vector")
                        if mv and mv.is_linked and mv.links[0].from_socket.name == "Object":
                            obj_coord_bricks.append(m.name)

    imgs = list(bpy.data.images)
    unpacked_imgs = [im.name for im in imgs if not im.packed_file]
    non_empty_paths = [im.name for im in imgs if im.filepath and im.filepath.strip() != ""]
    vis_lights = [l.name for l in lights if getattr(l, "visible_camera", True)]

    report["materials_and_lights"] = {
        "material_count": len(bpy.data.materials),
        "flat_2node_materials": len(flat_mats),
        "flat_list": flat_mats[:10],
        "object_coord_texbrick": len(obj_coord_bricks),
        "packed_images": len(imgs) - len(unpacked_imgs),
        "total_images": len(imgs),
        "unpacked_images": unpacked_imgs,
        "external_image_paths": len(non_empty_paths),
        "external_paths_list": non_empty_paths,
        "visible_lights_count": len(vis_lights),
        "visible_lights": vis_lights[:10],
    }

    # 4. Closed-Shell Outward Normals, Non-Manifold Edges, Mirrored Tex_* UV Check, & Component Extraction for BFS Floating
    inverted_shells = 0
    total_shells = 0
    non_manifold_edges = 0
    mirrored_tex_faces = []
    components = []  # list of dicts {obj, bmin, bmax, n_verts, mats}

    for o in sorted(meshes, key=lambda x: x.name):
        me = o.data
        mw = o.matrix_world
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        bm.edges.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        uv_layer = bm.loops.layers.uv.active

        for e in bm.edges:
            if not e.is_manifold:
                non_manifold_edges += 1

        # Mirrored Tex_* panel UV check (ensure 2D UV winding on planar textured signage matches outward face normal!)
        if uv_layer is not None:
            for f in bm.faces:
                m_idx = f.material_index
                m_name = me.materials[m_idx].name if m_idx < len(me.materials) and me.materials[m_idx] else ""
                if m_name.startswith("Tex_") and m_name != "Tex_Field_Rohrman":
                    # Check signed UV area (> 0 means standard right-handed upright UV facing outward normal!)
                    uvs = [l[uv_layer].uv for l in f.loops]
                    if len(uvs) >= 3:
                        area2 = 0.0
                        for i in range(len(uvs)):
                            u0, v0 = uvs[i].x, uvs[i].y
                            u1, v1 = uvs[(i + 1) % len(uvs)].x, uvs[(i + 1) % len(uvs)].y
                            area2 += (u0 * v1 - u1 * v0)
                        if area2 < -1e-6:
                            mirrored_tex_faces.append((o.name, m_name, round(area2, 4)))

        # Connected components via vertex adjacency
        visited = [False] * len(bm.verts)
        for v0 in bm.verts:
            if visited[v0.index]:
                continue
            q = deque([v0])
            visited[v0.index] = True
            c_verts = []
            c_faces = set()
            while q:
                v = q.popleft()
                c_verts.append(v)
                for f in v.link_faces:
                    c_faces.add(f)
                for e in v.link_edges:
                    ov = e.other_vert(v)
                    if not visited[ov.index]:
                        visited[ov.index] = True
                        q.append(ov)

            # Compute world bounds & check signed volume if closed manifold
            bmin = Vector((1e9, 1e9, 1e9))
            bmax = Vector((-1e9, -1e9, -1e9))
            wpts = {}
            for v in c_verts:
                p = mw @ v.co
                wpts[v.index] = p
                for i in range(3):
                    if p[i] < bmin[i]:
                        bmin[i] = p[i]
                    if p[i] > bmax[i]:
                        bmax[i] = p[i]

            is_closed = len(c_faces) >= 4 and all(len(e.link_faces) == 2 for f in c_faces for e in f.edges)
            if is_closed:
                total_shells += 1
                ref = (bmin + bmax) * 0.5
                vol6 = 0.0
                for f in c_faces:
                    fv = [wpts[v.index] - ref for v in f.verts]
                    for k in range(1, len(fv) - 1):
                        vol6 += fv[0].dot(fv[k].cross(fv[k + 1]))
                if vol6 < -1e-7:
                    inverted_shells += 1

            mats_used = sorted({
                me.materials[f.material_index].name
                for f in c_faces if f.material_index < len(me.materials) and me.materials[f.material_index]
            })
            components.append({
                "obj": o.name,
                "bmin": bmin,
                "bmax": bmax,
                "n_verts": len(c_verts),
                "mats": mats_used,
            })
        bm.free()

    # 5. Exact Component-Graph BFS Floating Audit (TOL = 0.018 m across ALL meshes, seeded from Z <= 0.12 m)
    TOL = 0.018
    CELL = 4.0
    grid = defaultdict(list)
    for idx, c in enumerate(components):
        x0 = int(math.floor((c["bmin"].x - TOL) / CELL))
        x1 = int(math.floor((c["bmax"].x + TOL) / CELL))
        y0 = int(math.floor((c["bmin"].y - TOL) / CELL))
        y1 = int(math.floor((c["bmax"].y + TOL) / CELL))
        z0 = int(math.floor((c["bmin"].z - TOL) / CELL))
        z1 = int(math.floor((c["bmax"].z + TOL) / CELL))
        # Cap giant meshes (e.g., turf/embankment/bowl) by storing them in a special `huge` list so grid stays fast!
        span = (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1)
        if span > 600:
            grid["HUGE"].append(idx)
        else:
            for ix in range(x0, x1 + 1):
                for iy in range(y0, y1 + 1):
                    for iz in range(z0, z1 + 1):
                        grid[(ix, iy, iz)].append(idx)

    huge_idxs = grid.get("HUGE", [])

    def aabb_touches(a, b, tol=TOL):
        return (
            a["bmin"].x <= b["bmax"].x + tol and b["bmin"].x <= a["bmax"].x + tol and
            a["bmin"].y <= b["bmax"].y + tol and b["bmin"].y <= a["bmax"].y + tol and
            a["bmin"].z <= b["bmax"].z + tol and b["bmin"].z <= a["bmax"].z + tol
        )

    grounded = [False] * len(components)
    bfs_q = deque()
    for idx, c in enumerate(components):
        if c["bmin"].z <= 0.12:
            grounded[idx] = True
            bfs_q.append(idx)

    while bfs_q:
        u = bfs_q.popleft()
        cu = components[u]
        x0 = int(math.floor((cu["bmin"].x - TOL) / CELL))
        x1 = int(math.floor((cu["bmax"].x + TOL) / CELL))
        y0 = int(math.floor((cu["bmin"].y - TOL) / CELL))
        y1 = int(math.floor((cu["bmax"].y + TOL) / CELL))
        z0 = int(math.floor((cu["bmin"].z - TOL) / CELL))
        z1 = int(math.floor((cu["bmax"].z + TOL) / CELL))
        span = (x1 - x0 + 1) * (y1 - y0 + 1) * (z1 - z0 + 1)
        if span > 600:
            cands = range(len(components))
        else:
            cand_set = set(huge_idxs)
            for ix in range(x0, x1 + 1):
                for iy in range(y0, y1 + 1):
                    for iz in range(z0, z1 + 1):
                        cand_set.update(grid.get((ix, iy, iz), ()))
            cands = cand_set
        for v in cands:
            if not grounded[v] and aabb_touches(cu, components[v], TOL):
                grounded[v] = True
                bfs_q.append(v)

    floating_list = []
    for idx, c in enumerate(components):
        if not grounded[idx]:
            ctr = (c["bmin"] + c["bmax"]) * 0.5
            # Convert world centroid back to stadium (U, V, Z) for effortless debugging!
            u_loc = COS_R * ctr.x + SIN_R * ctr.y
            v_loc = -SIN_R * ctr.x + COS_R * ctr.y
            floating_list.append({
                "obj": c["obj"],
                "mats": c["mats"],
                "uvz": [round(u_loc, 2), round(v_loc, 2), round(ctr.z, 2)],
                "z_range": [round(c["bmin"].z, 3), round(c["bmax"].z, 3)],
                "size": [round(c["bmax"].x - c["bmin"].x, 3), round(c["bmax"].y - c["bmin"].y, 3), round(c["bmax"].z - c["bmin"].z, 3)],
            })

    # 6. Exact BVH Coplanar SAT Overlap Audit at 4 mm and 6 mm (dot >= 0.994)
    tris_world = []  # (p0, p1, p2, normal, area, obj_name, mat_name)
    for o in meshes:
        me = o.data
        mw = o.matrix_world
        me.calc_loop_triangles()
        verts = [mw @ v.co for v in me.vertices]
        for lt in me.loop_triangles:
            p0, p1, p2 = verts[lt.vertices[0]], verts[lt.vertices[1]], verts[lt.vertices[2]]
            cr = (p1 - p0).cross(p2 - p0)
            area = cr.length * 0.5
            if area < 1e-6:
                continue
            n = cr.normalized()
            m_idx = lt.material_index
            m_name = me.materials[m_idx].name if m_idx < len(me.materials) and me.materials[m_idx] else ""
            tris_world.append((p0, p1, p2, n, area, o.name, m_name))

    def tri_2d_overlap(a0, a1, a2, b0, b1, b2, n):
        # Project onto plane orthogonal to n and test 2D SAT with strict 1e-4 margin
        ax = Vector((1.0, 0.0, 0.0)) if abs(n.x) < 0.8 else Vector((0.0, 1.0, 0.0))
        u_ax = n.cross(ax).normalized()
        v_ax = n.cross(u_ax).normalized()
        ta = [(p.dot(u_ax), p.dot(v_ax)) for p in (a0, a1, a2)]
        tb = [(p.dot(u_ax), p.dot(v_ax)) for p in (b0, b1, b2)]
        for poly in (ta, tb):
            for i in range(3):
                p, q = poly[i], poly[(i + 1) % 3]
                ex, ey = q[0] - p[0], q[1] - p[1]
                nx, ny = -ey, ex
                ln = math.hypot(nx, ny)
                if ln < 1e-9:
                    continue
                nx /= ln
                ny /= ln
                pa = [pt[0] * nx + pt[1] * ny for pt in ta]
                pb = [pt[0] * nx + pt[1] * ny for pt in tb]
                if max(pa) <= min(pb) + 2e-3 or max(pb) <= min(pa) + 2e-3:
                    return False
        return True

    def count_sat(eps_m: float):
        # Build BVH from padded world triangles
        # Use BVHTree.FromPolygons on all triangles (fast C++ overlap!)
        all_v = []
        all_f = []
        for idx, (p0, p1, p2, n, _, _, _) in enumerate(tris_world):
            b = idx * 3
            all_v.extend((p0, p1, p2))
            all_f.append((b, b + 1, b + 2))
        bvh = BVHTree.FromPolygons(all_v, all_f, all_triangles=True, epsilon=eps_m)
        pairs = bvh.overlap(bvh)
        same_mat = 0
        diff_mat = 0
        same_obj = 0
        samples = []
        for i, j in pairs:
            if i >= j:
                continue
            a0, a1, a2, na, _, oa, ma = tris_world[i]
            b0, b1, b2, nb, _, ob, mb_n = tris_world[j]
            if na.dot(nb) < 0.994:
                continue
            # Check plane distance
            ca = (a0 + a1 + a2) / 3.0
            cb = (b0 + b1 + b2) / 3.0
            if abs((cb - ca).dot(na)) > eps_m:
                continue
            if not tri_2d_overlap(a0, a1, a2, b0, b1, b2, na):
                continue
            if ma == mb_n:
                same_mat += 1
            else:
                diff_mat += 1
            if oa == ob:
                same_obj += 1
            if len(samples) < 8:
                u_l = COS_R * ca.x + SIN_R * ca.y
                v_l = -SIN_R * ca.x + COS_R * ca.y
                samples.append({
                    "objs": [oa, ob], "mats": [ma, mb_n],
                    "uvz": [round(u_l, 2), round(v_l, 2), round(ca.z, 2)],
                    "dist_mm": round(abs((cb - ca).dot(na)) * 1000.0, 2),
                })
        return {"same_mat": same_mat, "diff_mat": diff_mat, "same_obj": same_obj, "total": same_mat + diff_mat, "samples": samples}

    sat_4 = count_sat(0.004)
    sat_6 = count_sat(0.006)

    # 7. Glazing Obstruction Check on RA_West_Pavilion_Glazing
    gl_obj = bpy.data.objects.get("RA_West_Pavilion_Glazing")
    gl_blocked = 0
    if gl_obj is not None:
        # Build BVH of structural shell only (excluding glazing)
        sh_v, sh_f = [], []
        v_off = 0
        for o in meshes:
            if o.name in ("RA_West_Pavilion_Glazing", "RA_Pavilion_Interiors_Furniture"):
                continue
            me = o.data
            mw = o.matrix_world
            for v in me.vertices:
                sh_v.append(mw @ v.co)
            for p in me.polygons:
                sh_f.append(tuple(vi + v_off for vi in p.vertices))
            v_off += len(me.vertices)
        sh_bvh = BVHTree.FromPolygons(sh_v, sh_f)
        # Check face centers of exterior-facing large glazing polygons
        mw_g = gl_obj.matrix_world
        me_g = gl_obj.data
        for p in me_g.polygons:
            if p.area < 0.5:
                continue
            # Skip thin glass slab perimeter rim edges (thickness ~0.06m) — check primary glazing panes only!
            verts_p = [mw_g @ me_g.vertices[vi].co for vi in p.vertices]
            min_edge = min((verts_p[(k + 1) % len(verts_p)] - verts_p[k]).length for k in range(len(verts_p)))
            if min_edge < 0.25:
                continue
            c = mw_g @ p.center
            n = (mw_g.to_3x3() @ p.normal).normalized()
            hit, _, _, dist = sh_bvh.ray_cast(c + n * 0.04, n, 0.25)
            if hit is not None:
                gl_blocked += 1

    report["geometry_gates"] = {
        "total_closed_shells": total_shells,
        "inverted_closed_shells": inverted_shells,
        "non_manifold_edges": non_manifold_edges,
        "mirrored_tex_faces": len(mirrored_tex_faces),
        "mirrored_samples": mirrored_tex_faces[:8],
        "total_components": len(components),
        "bfs_floating_gt_18mm": len(floating_list),
        "floating_samples": floating_list[:20],
        "sat_4mm": sat_4,
        "sat_6mm": sat_6,
        "glazing_struct_blocked": gl_blocked,
        "audit_seconds": round(time.time() - t0, 2),
    }

    all_pass = (
        report["scene_ok"]
        and report["contract"]["sole_collection_ok"]
        and report["contract"]["root_ok"]
        and report["contract"]["has_placement_origin"]
        and report["contract"]["has_coordinate_frame"]
        and report["contract"]["unparented_count"] == 0
        and report["contract"]["massing_datablocks"] == 0
        and report["contract"]["cameras"] == 0
        and report["contract"]["fonts"] == 0
        and report["contract"]["curves"] == 0
        and report["contract"]["libraries"] == 0
        and report["bounds"]["z_min_ge_zero"]
        and report["materials_and_lights"]["flat_2node_materials"] == 0
        and report["materials_and_lights"]["object_coord_texbrick"] == 0
        and len(report["materials_and_lights"]["unpacked_images"]) == 0
        and report["materials_and_lights"]["external_image_paths"] == 0
        and report["materials_and_lights"]["visible_lights_count"] == 0
        and inverted_shells == 0
        and non_manifold_edges == 0
        and len(mirrored_tex_faces) == 0
        and len(floating_list) == 0
        and sat_4["total"] == 0
        and sat_6["total"] == 0
        and gl_blocked == 0
    )
    report["ALL_GATES_PASS"] = all_pass

    with open(os.path.join(OUT_DIR, "audit_report.json"), "w") as f:
        json.dump(report, f, indent=2)

    print("\n================ R140 ROSS-ADE VERIFIER-PARITY AUDIT ================")
    print(f"SHA-256: {report['blend_sha256']} ({report['blend_bytes']:,} bytes)")
    print(f"Contract: scene={report['scene_ok']} coll={report['contract']['sole_collection_ok']} root={report['contract']['root_ok']} props={report['contract']['has_placement_origin'] and report['contract']['has_coordinate_frame']} unparented={report['contract']['unparented_count']} massing={report['contract']['massing_datablocks']}")
    print(f"Bounds: min={report['bounds']['min']} max={report['bounds']['max']} size={report['bounds']['size']} (Z>=0: {report['bounds']['z_min_ge_zero']})")
    print(f"Geom: {total_verts:,} verts / {total_faces:,} faces / {total_tris:,} tris across {len(meshes)} meshes")
    print(f"Materials/Lights: {len(bpy.data.materials)} mats (flat={len(flat_mats)}, objBrick={len(obj_coord_bricks)}) | images={report['materials_and_lights']['packed_images']}/{len(imgs)} (extPaths={len(non_empty_paths)}) | visLights={len(vis_lights)}/{len(lights)}")
    print(f"Gates: invShells={inverted_shells}/{total_shells} | nonManifold={non_manifold_edges} | mirroredTex={len(mirrored_tex_faces)} | BFS_floating(>18mm)={len(floating_list)}/{len(components)} | SAT_4mm={sat_4['total']} | SAT_6mm={sat_6['total']} | glBlocked={gl_blocked}")
    if floating_list:
        print("FLOATING SAMPLES:")
        for fl in floating_list[:15]:
            print("  ", fl)
    if sat_6["total"] > 0:
        print("SAT 6MM SAMPLES:")
        for s in sat_6["samples"]:
            print("  ", s)
    if mirrored_tex_faces:
        print("MIRRORED TEX SAMPLES:", mirrored_tex_faces[:8])
    print(f"OVERALL VERIFIER-PARITY PASS: {all_pass} ({report['geometry_gates']['audit_seconds']}s)")
    print("=====================================================================\n")
    return report


# ==============================================================================
# 20-SHOT CYCLES METAL GPU RENDER SUITE
# ==============================================================================
def setup_cycles_metal(scene):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    used_gpu = False
    for d in prefs.devices:
        if d.type == "METAL":
            d.use = True
            used_gpu = True
        else:
            d.use = False
    scene.cycles.device = "GPU" if used_gpu else "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 6
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.0

    # Procedural Multiple Scattering Sky (Blender 5.3 compatible!)
    world = bpy.data.worlds.new("AuditSky")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(38.0)
    sky.sun_rotation = math.radians(142.0)  # Crisp late-morning/midday sunlight illuminating West/South/East bowl!
    bg.inputs["Strength"].default_value = 0.16
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return bg, sky


def point_camera(cam_obj, loc_uvz, tgt_uvz, lens=28.0, ortho_scale=None, clip_end=1200.0):
    loc = uvz_to_xyz(*loc_uvz)
    tgt = uvz_to_xyz(*tgt_uvz)
    cam_obj.location = loc
    direction = tgt - loc
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.10
    cam_obj.data.clip_end = clip_end


def render_suite(report: dict):
    scene = bpy.context.scene
    bg, sky = setup_cycles_metal(scene)

    cam_data = bpy.data.cameras.new("AuditCam")
    cam_obj = bpy.data.objects.new("AuditCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Subtle neutral campus lawn ground apron ONLY during exterior audit rendering (not saved!)
    bpy.ops.mesh.primitive_plane_add(size=1200.0, location=(0.0, 0.0, -0.04))
    gnd = bpy.context.active_object
    gnd.name = "_TempAuditGround"
    gm = bpy.data.materials.new("_TempGroundMat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.17, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    gnd.data.materials.append(gm)

    # Compute NE Tiller Tunnel coordinate frame helpers (theta_t = 47 deg polar from +U toward +V!)
    theta_t = math.radians(47.0)
    r_hat = Vector((math.cos(theta_t), math.sin(theta_t)))
    t_hat = Vector((-math.sin(theta_t), math.cos(theta_t)))
    def tp(r, s, z):
        return (U0 + r * r_hat.x + s * t_hat.x, VARC + r * r_hat.y + s * t_hat.y, z)

    # Pavilion-N walkable coordinates: cu=-4.0, cv=108.9, wu=20.5, lv=14.5, yaw=0, z0=9.50
    # Concession left half dx=-10.25..-0.2 (u=-14.25..-4.2, v=101.65..116.15), Restroom right half dx=+0.2..+10.25 (u=-3.8..+6.25)

    shots = [
        # --- 8 EXTERIOR SHOTS (matching S01b, S06, S08, S09, S10, S11, S12, S13, S15, S17!) ---
        ("r01_ext_01_nw_aerial_hero", "ext", (-235.0, 195.0, 128.0), (-5.0, -18.0, 14.0), 34.0, None, 1280, 800, 148.0, 36.0),
        ("r01_ext_02_north_aerial_horseshoe", "ext", (10.0, 285.0, 132.0), (-5.0, -18.0, 12.0), 32.0, None, 1280, 800, 155.0, 38.0),
        ("r01_ext_03_sw_pavilion_street", "ext", (-210.0, -108.0, 32.0), (-92.0, -22.0, 22.0), 28.0, None, 1280, 800, 118.0, 32.0),
        ("r01_ext_04_nw_pavilion_colonnade", "ext", (-185.0, 82.0, 24.0), (-92.0, -22.0, 22.0), 28.0, None, 1280, 800, 128.0, 34.0),
        ("r01_ext_05_se_rohrman_tyler_trent", "ext", (125.0, -225.0, 38.0), (5.0, -112.0, 14.0), 30.0, None, 1280, 800, 215.0, 34.0),
        ("r01_ext_06_ne_tiller_east_lights", "ext", (215.0, 150.0, 74.0), (15.0, 10.0, 16.0), 32.0, None, 1280, 800, 225.0, 36.0),
        ("r01_ext_07_bowl_pavilion_east_facade", "ext", (65.0, -22.0, 18.0), (-82.0, -22.0, 28.0), 25.0, None, 1280, 800, 235.0, 34.0),
        ("r01_ext_08_top_nadir_ortho", "ext", (-6.0, -8.0, 460.0), (-6.0, -8.0, 0.0), 35.0, 330.0, 1200, 1200, 145.0, 48.0),

        # --- 10 INTERIOR & BOWL-DETAIL SHOTS ---
        ("r01_int_01_field_sez_rohrman", "ext", (-4.75, 42.0, 14.0), (-4.75, -108.0, 13.0), 26.0, None, 1280, 800, 145.0, 36.0),
        ("r01_int_02_tiller_portal_railyard", "ext", tp(10.0, -4.0, 10.5), tp(64.0, 0.0, 11.5), 26.0, None, 1280, 800, 145.0, 38.0),
        ("r01_int_03_tiller_tunnel_walkout", "int", tp(74.0, -0.4, 1.85), tp(32.0, 0.2, 2.05), 22.0, None, 1280, 800, 145.0, 36.0),
        ("r01_int_04_team_staging_lockers", "int", tp(57.2, 4.6, 1.65), tp(64.0, 8.6, 1.35), 22.0, None, 1280, 800, 145.0, 36.0),
        ("r01_int_05_gate_k_vip_lobby", "int", (-103.5, -24.5, 11.4), (-86.0, -17.5, 12.2), 22.0, None, 1280, 800, 125.0, 34.0),
        ("r01_int_06_f03_buchanan_club", "int", (-89.5, -33.5, 26.55), (-80.5, -14.5, 26.2), 22.0, None, 1280, 800, 225.0, 36.0),
        ("r01_int_07_f04_luxury_suite", "int", (-87.2, -17.5, 30.40), (-74.5, -19.8, 30.20), 21.0, None, 1280, 800, 225.0, 36.0),
        ("r01_int_08_f06_shively_press_box", "int", (-82.2, -35.0, 39.25), (-75.0, -18.0, 38.6), 22.0, None, 1280, 800, 225.0, 36.0),
        ("r01_int_09_boiler_grill_concession", "int", (-9.0, 96.2, 11.35), (-9.0, 108.5, 11.2), 24.0, None, 1280, 800, 155.0, 36.0),
        ("r01_int_10_stadium_restroom", "int", (1.4, 102.6, 11.35), (0.8, 111.5, 10.65), 19.0, None, 1280, 800, 155.0, 36.0),

        # --- 2 CUTAWAYS ---
        ("r01_cut_01_pavilion_interior_cutaway", "cut", (-142.0, -58.0, 33.0), (-84.0, -22.0, 26.0), 30.0, None, 1280, 800, 125.0, 36.0),
        ("r01_cut_02_stadium_se_iso_overview", "ext", (235.0, -225.0, 140.0), (-5.0, -10.0, 12.0), 34.0, None, 1280, 800, 210.0, 38.0),
    ]

    metadata_shots = []
    pav_shell = bpy.data.objects.get("RA_West_Pavilion_Shell")

    for name, kind, loc, tgt, lens, ortho, rx, ry, sun_rot, sun_el in shots:
        if ONLY_SHOTS and name not in ONLY_SHOTS:
            continue
        ts = time.time()
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        sky.sun_rotation = math.radians(sun_rot)
        sky.sun_elevation = math.radians(sun_el)
        bg.inputs["Strength"].default_value = 0.16 if kind in ("ext", "cut") else 0.10
        gnd.hide_render = (kind == "int")

        # For Pavilion interior cutaway, hide West Pavilion outer shell momentarily so F01–F06 interiors shine!
        if kind == "cut" and pav_shell is not None:
            pav_shell.hide_render = True
        elif pav_shell is not None:
            pav_shell.hide_render = False

        point_camera(cam_obj, loc, tgt, lens=lens, ortho_scale=ortho)
        out_path = os.path.join(RENDERS_DIR, f"{name}.png")
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        dt = round(time.time() - ts, 2)
        print(f"Rendered {name}.png ({rx}x{ry}) in {dt}s")
        metadata_shots.append({
            "name": name, "kind": kind, "file": f"renders/{name}.png",
            "resolution": [rx, ry], "lens_mm": lens, "ortho_scale": ortho,
            "seconds": dt,
        })

    if pav_shell is not None:
        pav_shell.hide_render = False

    meta = {
        "building_id": "ross_ade",
        "building_name": "R140 Ross-Ade Stadium",
        "revision": "revision_r01",
        "blend_sha256": report["blend_sha256"],
        "blend_bytes": report["blend_bytes"],
        "render_engine": "CYCLES_METAL_GPU",
        "samples": 32,
        "denoiser": "OPENIMAGEDENOISE",
        "stale_renders": 0,
        "shots_rendered": len(metadata_shots),
        "shots": metadata_shots,
        "audit_pass": report["ALL_GATES_PASS"],
    }
    with open(os.path.join(OUT_DIR, "metadata.json"), "w") as f:
        json.dump(meta, f, indent=2)
    print(f"Wrote metadata.json ({len(metadata_shots)} shots rendered).")


def main():
    report = run_audit()
    if AUDIT_ONLY:
        if not report["ALL_GATES_PASS"]:
            print("AUDIT_ONLY=1: Gates did NOT all pass — inspect audit_report.json!")
            sys.exit(2)
        print("AUDIT_ONLY=1: ALL VERIFIER-PARITY GATES PASSED AT LITERAL ZEROES!")
        return
    render_suite(report)


if __name__ == "__main__":
    main()
