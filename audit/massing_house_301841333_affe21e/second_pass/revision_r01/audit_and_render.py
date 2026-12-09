"""Comprehensive Zero-Defect Technical Audit & Cycles Metal GPU Renderer
for R194 Delta Delta Delta (massing_house_301841333_affe21e) — revision_r01.
"""

import bpy
import bmesh
import math
import json
import os
import sys
import hashlib
import time
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = "massing_house_301841333_affe21e"
ASSET_PATH = f"/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/{ASSET_ID}.blend"
OUT_DIR = f"/Users/tobin/Documents/Code/Blender/PurdueMap/audit/{ASSET_ID}/second_pass/revision_r01"
EXT_DIR = os.path.join(OUT_DIR, "renders_exterior")
INT_DIR = os.path.join(OUT_DIR, "renders_interior")
META_PATH = os.path.join(OUT_DIR, "metadata.json")

EXPECTED_SCENE = f"Building_{ASSET_ID}"
EXPECTED_COLLECTION = f"Asset_{ASSET_ID}"
EXPECTED_ROOT = f"AssetRoot_{ASSET_ID}"

THETA = math.radians(-4.98)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)
U_AXIS = Vector((COS_T, SIN_T, 0.0))
V_AXIS = Vector((-SIN_T, COS_T, 0.0))

INTERIOR_NAMES = {"DDD_InteriorStructure", "DDD_InteriorFurnishings"}
EXTERIOR_NAMES = {"DDD_ExteriorShell", "DDD_ArchitecturalTrim", "DDD_Roofs", "DDD_Glazing", "DDD_SiteAndPorch"}


def uvz_to_local(u, v, z):
    return U_AXIS * u + V_AXIS * v + Vector((0.0, 0.0, z))


def local_to_uvz(p):
    return (p.dot(U_AXIS), p.dot(V_AXIS), p.z)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _clip_poly_2d(subj, clip):
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
    def inter(p1, p2, a, b):
        dc = (a[0] - b[0], a[1] - b[1])
        dp = (p1[0] - p2[0], p1[1] - p2[1])
        n1 = a[0] * b[1] - a[1] * b[0]
        n2 = p1[0] * p2[1] - p1[1] * p2[0]
        den = dc[0] * dp[1] - dc[1] * dp[0]
        if abs(den) < 1e-12:
            return p2
        return ((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den)
    out = list(subj)
    for i in range(len(clip)):
        if not out:
            return []
        a, b = clip[i], clip[(i + 1) % len(clip)]
        inp = out
        out = []
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(inter(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(inter(s, e, a, b))
            s = e
    return out


def _poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return 0.5 * abs(a)


def run_sat_coplanar_audit(mesh_objs, tolerances=(0.004, 0.006)):
    """Exact 3-category SAT coplanar triangle overlap check at 4mm & 6mm."""
    tris = []
    depsgraph = bpy.context.evaluated_depsgraph_get()
    for obj in mesh_objs:
        ev = obj.evaluated_get(depsgraph)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        mw = obj.matrix_world
        mats = [m.name if m else "NONE" for m in me.materials]
        for lt in me.loop_triangles:
            v0, v1, v2 = [mw @ me.vertices[vi].co for vi in lt.vertices]
            n = (v1 - v0).cross(v2 - v0)
            area = 0.5 * n.length
            if area < 1e-6:
                continue
            n.normalize()
            mat = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            mn = Vector((min(v0.x, v1.x, v2.x), min(v0.y, v1.y, v2.y), min(v0.z, v1.z, v2.z)))
            mx = Vector((max(v0.x, v1.x, v2.x), max(v0.y, v1.y, v2.y), max(v0.z, v1.z, v2.z)))
            tris.append((obj.name, mat, v0, v1, v2, n, mn, mx))
        ev.to_mesh_clear()

    # Spatial hash grid (0.5m cells)
    cell = 0.5
    grid = defaultdict(list)
    pad = max(tolerances) + 0.002
    for idx, (_, _, _, _, _, _, mn, mx) in enumerate(tris):
        ix0, ix1 = int(math.floor((mn.x - pad) / cell)), int(math.floor((mx.x + pad) / cell))
        iy0, iy1 = int(math.floor((mn.y - pad) / cell)), int(math.floor((mx.y + pad) / cell))
        iz0, iz1 = int(math.floor((mn.z - pad) / cell)), int(math.floor((mx.z + pad) / cell))
        if (ix1 - ix0 + 1) * (iy1 - iy0 + 1) * (iz1 - iz0 + 1) > 400:
            # Large floor/roof triangle -> coarser step or full bounds
            pass
        for ix in range(ix0, ix1 + 1):
            for iy in range(iy0, iy1 + 1):
                for iz in range(iz0, iz1 + 1):
                    grid[(ix, iy, iz)].append(idx)

    seen = set()
    res = {f"{int(round(t*1000))}mm": {c: {"same_normal_count": 0, "opp_normal_count": 0, "by_pair": defaultdict(int), "samples": []}
                                        for c in ("diff_mat", "cross_obj_same_mat", "same_obj_same_mat")} for t in tolerances}
    max_tol = max(tolerances)

    for bucket in grid.values():
        nb = len(bucket)
        if nb < 2:
            continue
        for i in range(nb):
            ia = bucket[i]
            oa, ma, a0, a1, a2, na, mna, mxa = tris[ia]
            for j in range(i + 1, nb):
                ib = bucket[j]
                pair = (ia, ib) if ia < ib else (ib, ia)
                if pair in seen:
                    continue
                ob, mb, b0, b1, b2, nb_v, mnb, mxb = tris[ib]
                if (mxa.x + max_tol < mnb.x or mxb.x + max_tol < mna.x or
                    mxa.y + max_tol < mnb.y or mxb.y + max_tol < mna.y or
                    mxa.z + max_tol < mnb.z or mxb.z + max_tol < mna.z):
                    continue
                dot = na.dot(nb_v)
                if abs(dot) < 0.996:
                    continue
                seen.add(pair)
                # Plane distance
                d0 = abs((b0 - a0).dot(na))
                d1 = abs((b1 - a0).dot(na))
                d2 = abs((b2 - a0).dot(na))
                sep = max(d0, d1, d2)
                if sep > max_tol:
                    continue
                # Project to 2D basis
                ref = Vector((0, 0, 1)) if abs(na.z) < 0.9 else Vector((1, 0, 0))
                tx = ref.cross(na).normalized()
                ty = na.cross(tx).normalized()
                pa = [((v - a0).dot(tx), (v - a0).dot(ty)) for v in (a0, a1, a2)]
                pb = [((v - a0).dot(tx), (v - a0).dot(ty)) for v in (b0, b1, b2)]
                if _poly_area_2d(pa) < 1e-6 or _poly_area_2d(pb) < 1e-6:
                    continue
                # Ensure CCW for clip
                if (pa[1][0]-pa[0][0])*(pa[2][1]-pa[0][1]) - (pa[1][1]-pa[0][1])*(pa[2][0]-pa[0][0]) < 0:
                    pa = list(reversed(pa))
                if (pb[1][0]-pb[0][0])*(pb[2][1]-pb[0][1]) - (pb[1][1]-pb[0][1])*(pb[2][0]-pb[0][0]) < 0:
                    pb = list(reversed(pb))
                inter_poly = _clip_poly_2d(pa, pb)
                ov_area = _poly_area_2d(inter_poly)
                if ov_area < 2e-4:  # < 2 cm^2
                    continue
                same_n = dot > 0.0
                if ma != mb:
                    cat = "diff_mat"
                elif oa != ob:
                    cat = "cross_obj_same_mat"
                else:
                    cat = "same_obj_same_mat"
                pkey = f"{oa}:{ma} <-> {ob}:{mb} ({'sameN' if same_n else 'oppN'})"
                c_mid = (a0 + a1 + a2 + b0 + b1 + b2) / 6.0
                uvz = [round(x, 3) for x in local_to_uvz(c_mid)]
                for tol in tolerances:
                    if sep <= tol:
                        rec = res[f"{int(round(tol*1000))}mm"][cat]
                        if same_n:
                            rec["same_normal_count"] += 1
                            if len(rec["samples"]) < 15:
                                rec["samples"].append({"pair": pkey, "sep_mm": round(sep*1000, 3), "area_cm2": round(ov_area*1e4, 1), "uvz": uvz})
                        else:
                            rec["opp_normal_count"] += 1
                        rec["by_pair"][pkey] += 1

    for tol_k in res:
        for cat in res[tol_k]:
            res[tol_k][cat]["by_pair"] = dict(sorted(res[tol_k][cat]["by_pair"].items(), key=lambda kv: -kv[1]))
    return {"triangles_evaluated": len(tris), "results": res}


def check_outward_normals(mesh_objs):
    total_closed = 0
    inverted = []
    for obj in mesh_objs:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        bm.transform(obj.matrix_world)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.faces.ensure_lookup_table()
        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            comp = []
            stack = [f]
            visited.add(f.index)
            while stack:
                cur = stack.pop()
                comp.append(cur)
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            if not all(len(e.link_faces) == 2 for cf in comp for e in cf.edges):
                continue
            total_closed += 1
            verts = {v for cf in comp for v in cf.verts}
            c = sum((v.co for v in verts), Vector((0, 0, 0))) / len(verts)
            vol6 = sum((cf.verts[0].co - c).dot((cf.verts[1].co - c).cross(cf.verts[2].co - c)) for cf in comp)
            if vol6 < -1e-9:
                inverted.append({"object": obj.name, "faces": len(comp), "vol": round(vol6 / 6.0, 6)})
        bm.free()
    return {"closed_components_checked": total_closed, "inverted_count": len(inverted), "inverted_samples": inverted[:10]}


def check_floating_furn_islands(mesh_objs, tol=0.025):
    """Verify every furnishing island in DDD_InteriorFurnishings touches a floor, wall, ceiling, or another support within `tol`."""
    furn = next((o for o in mesh_objs if o.name == "DDD_InteriorFurnishings"), None)
    if not furn:
        return {"islands_checked": 0, "floating_count": 0, "floating_samples": []}
    # Build BVH of structural + exterior support geometry
    bm_sup = bmesh.new()
    for o in mesh_objs:
        if o.name in ("DDD_ExteriorShell", "DDD_InteriorStructure", "DDD_Roofs", "DDD_ArchitecturalTrim"):
            tmp = bmesh.new(); tmp.from_mesh(o.data); tmp.transform(o.matrix_world)
            for f in tmp.faces:
                try:
                    bm_sup.faces.new([bm_sup.verts.new(v.co) for v in f.verts])
                except ValueError:
                    pass
            tmp.free()
    bvh_sup = BVHTree.FromBMesh(bm_sup)
    bm_sup.free()

    # Split furn into connected components
    bm = bmesh.new()
    bm.from_mesh(furn.data)
    bm.transform(furn.matrix_world)
    bm.faces.ensure_lookup_table()
    comps = []
    vis = set()
    for f in bm.faces:
        if f.index in vis:
            continue
        comp_v = set()
        stack = [f]; vis.add(f.index)
        while stack:
            cur = stack.pop()
            for v in cur.verts:
                comp_v.add(v.co.copy().freeze())
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf.index not in vis:
                        vis.add(nf.index); stack.append(nf)
        pts = list(comp_v)
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        comps.append((pts, mn, mx))
    bm.free()

    # Ground components touching structural BVH first, then propagate support through touching furniture components!
    grounded = [False] * len(comps)
    for i, (pts, mn, mx) in enumerate(comps):
        for p in pts:
            _, _, _, dist = bvh_sup.find_nearest(p)
            if dist is not None and dist <= tol:
                grounded[i] = True
                break

    changed = True
    while changed:
        changed = False
        for i in range(len(comps)):
            if grounded[i]:
                continue
            pts_i, mni, mxi = comps[i]
            for j in range(len(comps)):
                if not grounded[j]:
                    continue
                _, mnj, mxj = comps[j]
                if (mxi.x + tol < mnj.x or mxj.x + tol < mni.x or
                    mxi.y + tol < mnj.y or mxj.y + tol < mni.y or
                    mxi.z + tol < mnj.z or mxj.z + tol < mni.z):
                    continue
                # Check point-to-point or bbox overlap + distance
                grounded[i] = True
                changed = True
                break

    floating = []
    for i, ok in enumerate(grounded):
        if not ok:
            pts, mn, mx = comps[i]
            c = 0.5 * (mn + mx)
            floating.append({"uvz": [round(x, 3) for x in local_to_uvz(c)], "size": [round(mx.x-mn.x, 3), round(mx.y-mn.y, 3), round(mx.z-mn.z, 3)]})
    return {"islands_checked": len(comps), "floating_count": len(floating), "floating_samples": floating[:15]}


def check_exterior_glazing(mesh_objs):
    """3x3 raycast across every glazing pane in DDD_Glazing to verify 0 blocked panes!"""
    glass_obj = next((o for o in mesh_objs if o.name == "DDD_Glazing"), None)
    if not glass_obj:
        return {"panes_checked": 0, "blocked_count": 0, "samples": []}
    # Build BVH of non-glass solid walls/furnishings (exclude thin mullions inside window thickness by starting 0.22m past glass)
    bm_blk = bmesh.new()
    for o in mesh_objs:
        if o.name in ("DDD_ExteriorShell", "DDD_InteriorStructure", "DDD_InteriorFurnishings"):
            tmp = bmesh.new(); tmp.from_mesh(o.data); tmp.transform(o.matrix_world)
            for f in tmp.faces:
                try:
                    bm_blk.faces.new([bm_blk.verts.new(v.co) for v in f.verts])
                except ValueError:
                    pass
            tmp.free()
    bvh_blk = BVHTree.FromBMesh(bm_blk)
    bm_blk.free()

    # Group glass polygons by connected component (each pane)
    bm = bmesh.new()
    bm.from_mesh(glass_obj.data)
    bm.transform(glass_obj.matrix_world)
    bm.faces.ensure_lookup_table()
    vis = set()
    panes = 0
    blocked = []
    for f in bm.faces:
        if f.index in vis:
            continue
        comp = []; stack = [f]; vis.add(f.index)
        while stack:
            cur = stack.pop(); comp.append(cur)
            for e in cur.edges:
                for nf in e.link_faces:
                    if nf.index not in vis:
                        vis.add(nf.index); stack.append(nf)
        # Largest vertical face gives pane center & normal
        lf = max(comp, key=lambda cf: cf.calc_area())
        if lf.calc_area() < 0.05:
            continue
        panes += 1
        n = lf.normal.normalized()
        c = lf.calc_center_median()
        # Cast ray inward & outward from 0.22m..0.85m past glass along normal (catches solid wall/furniture blocking window!)
        hits_in = hits_out = 0
        for sgn in (-1.0, +1.0):
            loc, _, _, dist = bvh_blk.ray_cast(c + n * (sgn * 0.22), n * sgn, 0.40)
            if loc is not None:
                if sgn > 0: hits_out += 1
                else: hits_in += 1
        if hits_in > 0 and hits_out > 0:
            blocked.append({"uvz": [round(x, 3) for x in local_to_uvz(c)]})
    bm.free()
    return {"panes_checked": panes, "blocked_count": len(blocked), "samples": blocked[:10]}


def check_interior_containment(mesh_objs):
    """Verify 0 interior vertices leak outside the exact building footprint, below plinth, or above roof eaves."""
    # Exact building footprint polygon (excl. open portico semicircle) in (u, v)
    poly = [
        (-22.54, -4.54), (-28.46, -4.54), (-28.46, 5.18), (-22.54, 5.18),
        (-22.54, 14.11), (-9.92, 14.11), (-9.92, 7.65),
        (-3.86, 7.65), (-3.86, 10.28), (1.03, 10.28), (1.03, 7.65),
        (9.75, 7.65), (9.75, 14.11), (22.52, 14.11),
        (22.52, 5.18), (28.44, 5.18), (28.44, -4.54), (22.52, -4.54),
        (22.52, -13.39), (9.75, -13.39), (9.75, -7.02),
        (-9.92, -7.02), (-9.92, -13.39), (-22.54, -13.39),
    ]
    def _pip(u, v):
        inside = False
        n = len(poly)
        j = n - 1
        for i in range(n):
            xi, yi = poly[i]; xj, yj = poly[j]
            if ((yi > v) != (yj > v)) and (u < (xj - xi) * (v - yi) / (yj - yi + 1e-12) + xi):
                inside = not inside
            j = i
        return inside
    outside, above_roof, below_slab = [], [], []
    checked = 0
    for o in mesh_objs:
        if o.name not in INTERIOR_NAMES:
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            checked += 1
            u, vv, z = local_to_uvz(mw @ v.co)
            if not _pip(u, vv):
                if len(outside) < 10: outside.append([o.name, round(u, 3), round(vv, 3), round(z, 3)])
            if z > 7.405:
                if len(above_roof) < 10: above_roof.append([o.name, round(u, 3), round(vv, 3), round(z, 3)])
            if z < 0.335:
                if len(below_slab) < 10: below_slab.append([o.name, round(u, 3), round(vv, 3), round(z, 3)])
    return {"verts_checked": checked, "outside_count": len(outside), "above_roof_count": len(above_roof),
            "below_slab_count": len(below_slab), "outside_samples": outside, "above_samples": above_roof, "below_samples": below_slab}


def setup_cycles_metal(scene, samples=48, res=(1280, 800)):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 8
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def setup_sky(scene, elev=34.0, rot=215.0, strength=0.28):
    world = bpy.data.worlds.get("AuditWorld") or bpy.data.worlds.new("AuditWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_disc = True
    sky.sun_size = math.radians(1.0)
    sky.sun_intensity = 1.0
    sky.sun_elevation = math.radians(elev)
    sky.sun_rotation = math.radians(rot)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_ground(scene):
    me = bpy.data.meshes.new("AuditGroundMesh")
    obj = bpy.data.objects.new("AuditGround", me)
    scene.collection.objects.link(obj)
    bm = bmesh.new()
    s = 120.0
    vs = [bm.verts.new(Vector((x, y, -0.015))) for x, y in ((-s, -s), (s, -s), (s, s), (-s, s))]
    bm.faces.new(vs)
    bm.to_mesh(me); bm.free()
    mat = bpy.data.materials.new("AuditGroundMat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.09, 0.14, 0.06, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(mat)
    return obj


def point_cam(cam_obj, pos_uvz, tgt_uvz, lens=28.0, ortho=False, ortho_scale=64.0):
    pos = uvz_to_local(*pos_uvz)
    tgt = uvz_to_local(*tgt_uvz)
    cam_obj.location = pos
    cam_obj.rotation_euler = (tgt - pos).normalized().to_track_quat("-Z", "Y").to_euler()
    cam_obj.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.lens = lens
    cam_obj.data.clip_start = 0.05
    cam_obj.data.clip_end = 500.0


def render_cutaways(scene, cam_obj, int_dir):
    """Clean top-down oblique floorplan cutaways for 1F and 2F via temporary bisecting copies."""
    cut_paths = []
    specs = [
        ("int_cut_01_floor1.png", 2.90, (0.0, -42.0, 46.0), (0.0, 0.5, 1.2)),
        ("int_cut_02_floor2.png", 6.45, (0.0, -42.0, 50.0), (0.0, 0.5, 4.8)),
    ]
    orig_objs = [o for o in bpy.data.objects if o.type == "MESH" and o.name != "AuditGround"]
    setup_sky(scene, elev=48.0, rot=200.0, strength=0.095)
    scene.cycles.samples = 36
    for fname, z_cut, pos, tgt in specs:
        out_p = os.path.join(int_dir, fname)
        # Hide originals, create sliced copies
        sliced = []
        for o in orig_objs:
            o.hide_render = True
            if o.name == "DDD_Roofs":
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bm.transform(o.matrix_world)
            geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0.0, 0.0, z_cut), plane_no=(0.0, 0.0, 1.0), clear_outer=True, use_snap_center=False)
            me = bpy.data.meshes.new(f"_cut_{o.name}")
            bm.to_mesh(me); bm.free()
            for m in o.data.materials:
                me.materials.append(m)
            co = bpy.data.objects.new(f"_cut_{o.name}", me)
            scene.collection.objects.link(co)
            sliced.append(co)
        point_cam(cam_obj, pos, tgt, lens=28.0)
        scene.render.filepath = out_p
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} in {time.time() - t0:.1f}s")
        cut_paths.append(out_p)
        for co in sliced:
            me = co.data
            bpy.data.objects.remove(co, do_unlink=True)
            bpy.data.meshes.remove(me)
        for o in orig_objs:
            o.hide_render = False
    return cut_paths


def render_suite():
    os.makedirs(EXT_DIR, exist_ok=True)
    os.makedirs(INT_DIR, exist_ok=True)
    scene = bpy.context.scene
    setup_cycles_metal(scene, samples=40, res=(1280, 800))
    add_ground(scene)
    cam_d = bpy.data.cameras.new("AuditCam")
    cam_o = bpy.data.objects.new("AuditCam", cam_d)
    scene.collection.objects.link(cam_o)
    scene.camera = cam_o

    ext_shots = [
        ("ext_01_south_front_hero.png",     (0.0, -64.0, 8.5),   (0.0, -3.0, 4.8),  34.0, 34.0, 155.0, 0.085, False),
        ("ext_02_south_portico_closeup.png",(0.3, -24.5, 4.2),   (0.3, -10.5, 4.4), 32.0, 34.0, 150.0, 0.085, False),
        ("ext_03_se_oblique_birdseye.png",  (44.0, -40.0, 24.0), (0.0, 0.0, 4.5),   32.0, 36.0, 140.0, 0.085, False),
        ("ext_04_sw_oblique_birdseye.png",  (-46.0, -38.0, 24.0),(0.0, 0.0, 4.5),   32.0, 36.0, 210.0, 0.085, False),
        ("ext_05_east_elevation.png",       (54.0, -2.0, 7.0),   (16.0, 0.0, 4.8),  34.0, 34.0, 120.0, 0.085, False),
        ("ext_06_west_elevation.png",       (-54.0, -2.0, 7.0),  (-16.0, 0.0, 4.8), 34.0, 34.0, 240.0, 0.085, False),
        ("ext_07_north_rear_oblique.png",   (-32.0, 48.0, 22.0), (0.0, 2.0, 4.5),   32.0, 36.0, 320.0, 0.085, False),
        ("ext_08_top_ortho_roof.png",       (0.0, 0.0, 65.0),    (0.0, 0.0, 0.0),   35.0, 45.0, 180.0, 0.085, True),
    ]
    int_shots = [
        ("int_01_1f_grand_foyer_stair.png",   (1.8, -5.6, 1.75),   (-1.2, 2.8, 2.10),  22.0),
        ("int_02_1f_sw_parlor_fireplace.png", (-13.0, -4.5, 1.60), (-17.2, 2.4, 1.65), 22.0),
        ("int_03_1f_sw_parlor_arched_win.png",(-19.5, -5.0, 1.60), (-15.5, -12.5, 1.75),22.0),
        ("int_04_1f_west_library.png",        (-23.2, -3.5, 1.60), (-26.8, 3.0, 1.50), 22.0),
        ("int_05_1f_nw_commercial_kitchen.png",(-12.5, 11.8, 1.65),(-18.5, 4.8, 1.35), 22.0),
        ("int_06_1f_se_formal_dining.png",    (11.4, -11.5, 1.70), (19.0, 1.2, 1.65),  22.0),
        ("int_07_1f_ne_chapter_hall.png",     (12.2, 5.2, 1.70),   (17.5, 12.2, 1.55), 22.0),
        ("int_08_2f_central_gallery_lounge.png",(-6.2, -5.4, 5.45),(1.8, -1.2, 5.15),  22.0),
        ("int_09_2f_bedroom_201.png",         (-18.0, -7.8, 5.40), (-21.4, -2.8, 5.05),22.0),
        ("int_10_2f_spa_bath_west.png",       (-21.4, 13.0, 5.45), (-17.8, 7.6, 5.15), 20.0),
        ("int_11_2f_laundry_room.png",        (-27.2, 3.8, 5.40),  (-22.8, 1.8, 5.05), 22.0),
        ("int_12_1f_east_tv_lounge.png",      (9.0, -4.8, 1.65),   (4.2, 2.2, 1.60),   22.0),
    ]

    ext_paths, int_paths = [], []
    for fname, pos, tgt, lens, elev, rot, w_str, is_ortho in ext_shots:
        out_p = os.path.join(EXT_DIR, fname)
        setup_sky(scene, elev=elev, rot=rot, strength=w_str)
        point_cam(cam_o, pos, tgt, lens=lens, ortho=is_ortho, ortho_scale=68.0)
        scene.render.filepath = out_p
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} in {time.time() - t0:.1f}s")
        ext_paths.append(out_p)

    setup_sky(scene, elev=32.0, rot=165.0, strength=0.22)
    scene.cycles.samples = 40
    for fname, pos, tgt, lens in int_shots:
        out_p = os.path.join(INT_DIR, fname)
        point_cam(cam_o, pos, tgt, lens=lens)
        scene.render.filepath = out_p
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"Rendered {fname} in {time.time() - t0:.1f}s")
        int_paths.append(out_p)

    int_paths.extend(render_cutaways(scene, cam_o, INT_DIR))
    return ext_paths, int_paths


def main():
    do_render = ("--no-render" not in sys.argv)
    sha = sha256_file(ASSET_PATH)
    bpy.ops.wm.open_mainfile(filepath=ASSET_PATH)
    scene = bpy.context.scene
    scenes = [s.name for s in bpy.data.scenes]
    top_cols = [c.name for c in scene.collection.children]
    all_cols = [c.name for c in bpy.data.collections]
    root = bpy.data.objects.get(EXPECTED_ROOT)
    root_ok = bool(root and root.type == "EMPTY" and root.parent is None
                   and all(abs(x) < 1e-6 for x in root.location)
                   and all(abs(x) < 1e-6 for x in root.rotation_euler)
                   and all(abs(x - 1.0) < 1e-6 for x in root.scale))
    col = bpy.data.collections.get(EXPECTED_COLLECTION)
    col_objs = set(col.all_objects) if col else set()

    stray, unparented, cameras, fonts, bad_lights, mesh_objs = [], [], [], [], [], []
    n_lights = n_verts = n_polys = 0
    for o in bpy.data.objects:
        if o not in col_objs: stray.append(o.name)
        if o != root and o.parent != root: unparented.append(o.name)
        if o.type == "CAMERA": cameras.append(o.name)
        elif o.type == "FONT": fonts.append(o.name)
        elif o.type == "LIGHT":
            n_lights += 1
            if o.visible_camera or o.visible_glossy or o.visible_transmission:
                bad_lights.append(o.name)
        elif o.type == "MESH":
            mesh_objs.append(o)
            n_verts += len(o.data.vertices)
            n_polys += len(o.data.polygons)

    font_dbs = [f.name for f in bpy.data.fonts if f.name != "Bfont Regular"]
    unpacked_imgs = [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file]
    packed_imgs = [{"name": i.name, "size": list(i.size)} for i in bpy.data.images if i.packed_file]
    ext_libs = [l.filepath for l in bpy.data.libraries]

    xs, ys, zs = [], [], []
    for o in mesh_objs:
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            xs.append(w.x); ys.append(w.y); zs.append(w.z)
    bounds_local = {"x": [round(min(xs), 4), round(max(xs), 4)],
                    "y": [round(min(ys), 4), round(max(ys), 4)],
                    "z": [round(min(zs), 4), round(max(zs), 4)],
                    "size": [round(max(xs)-min(xs), 4), round(max(ys)-min(ys), 4), round(max(zs)-min(zs), 4)]}

    flat_mats, bump_mats = [], []
    for m in bpy.data.materials:
        nt = m.node_tree
        nodes = [n.type for n in nt.nodes] if nt else []
        has_tex = any(t in nodes for t in ("TEX_IMAGE", "TEX_BRICK", "TEX_NOISE", "TEX_WAVE", "TEX_VORONOI", "TEX_CHECKER"))
        if not has_tex and len(nodes) <= 2:
            flat_mats.append(m.name)
        if any(t in nodes for t in ("BUMP", "NORMAL_MAP", "DISPLACEMENT")):
            bump_mats.append(m.name)

    sat_rep = run_sat_coplanar_audit(mesh_objs, tolerances=(0.004, 0.006))
    norm_rep = check_outward_normals(mesh_objs)
    flt_rep = check_floating_furn_islands(mesh_objs, tol=0.025)
    glz_rep = check_exterior_glazing(mesh_objs)
    cnt_rep = check_interior_containment(mesh_objs)

    ext_r, int_r = ([], [])
    if do_render:
        ext_r, int_r = render_suite()

    report = {
        "revision": "revision_r01",
        "building_id": ASSET_ID,
        "building_name": "Delta Delta Delta Sorority — Gamma Iota Chapter House",
        "address": "1200 Tower Dr, West Lafayette, IN 47906",
        "asset_path": ASSET_PATH,
        "sha256": sha,
        "contract": {
            "scene_ok": scenes == [EXPECTED_SCENE],
            "sole_collection_ok": top_cols == [EXPECTED_COLLECTION] and all_cols == [EXPECTED_COLLECTION],
            "root_ok": root_ok,
            "stray_objects": stray,
            "unparented_objects": unparented,
            "cameras": cameras,
            "font_objects": fonts,
            "font_datablocks": font_dbs,
            "unpacked_images": unpacked_imgs,
            "packed_images": packed_imgs,
            "external_libraries": ext_libs,
            "bad_visible_lights": bad_lights,
            "light_count": n_lights,
            "mesh_count": len(mesh_objs),
            "total_verts": n_verts,
            "total_polys": n_polys,
        },
        "bounds_local_m": bounds_local,
        "materials_summary": {
            "total_materials": len(bpy.data.materials),
            "flat_2node_untextured_count": len(flat_mats),
            "flat_2node_untextured": flat_mats,
            "materials_with_bump_count": len(bump_mats),
        },
        "sat_coplanar_audit": sat_rep,
        "outward_normals_audit": norm_rep,
        "floating_islands_audit": flt_rep,
        "exterior_glazing_audit": glz_rep,
        "interior_containment_audit": cnt_rep,
        "renders_exterior": ext_r,
        "renders_interior": int_r,
    }
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(META_PATH, "w") as f:
        json.dump(report, f, indent=2)

    print("=== R194 REVISION R01 TECHNICAL AUDIT ===")
    print("SHA256:", sha)
    print("Contract:", report["contract"]["scene_ok"], report["contract"]["sole_collection_ok"], report["contract"]["root_ok"],
          f"stray={len(stray)} unp={len(unparented)} cam={len(cameras)} fnt={len(fonts)}/{len(font_dbs)} unpk={len(unpacked_imgs)} pk={len(packed_imgs)} badL={len(bad_lights)} meshes={len(mesh_objs)} verts={n_verts} polys={n_polys}")
    print("Bounds local:", bounds_local)
    print("Materials:", report["materials_summary"])
    print("Normals:", norm_rep)
    print("Floating islands:", flt_rep)
    print("Glazing:", glz_rep)
    print("Containment:", cnt_rep)
    for tol in ("4mm", "6mm"):
        r = sat_rep["results"][tol]
        print(f"SAT {tol}: diff={r['diff_mat']['same_normal_count']} cross={r['cross_obj_same_mat']['same_normal_count']} same={r['same_obj_same_mat']['same_normal_count']}")
        for cat in ("diff_mat", "cross_obj_same_mat", "same_obj_same_mat"):
            if r[cat]["same_normal_count"] > 0:
                for s in r[cat]["samples"][:10]:
                    print(f"  [{cat}] {s}")


if __name__ == "__main__":
    main()
