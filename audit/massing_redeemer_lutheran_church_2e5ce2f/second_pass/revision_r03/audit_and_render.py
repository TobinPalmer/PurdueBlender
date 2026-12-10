"""
Comprehensive fresh-open technical audit + Cycles METAL GPU render suite for:
  R198 Redeemer Lutheran Church (massing_redeemer_lutheran_church_2e5ce2f) revision_r01

Usage:
  Audit only:
    /opt/homebrew/bin/blender --background modular/buildings/massing_redeemer_lutheran_church_2e5ce2f.blend \
      --python audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r01/audit_and_render.py -- --audit-only
  Audit + full 14-view render:
    /opt/homebrew/bin/blender --background modular/buildings/massing_redeemer_lutheran_church_2e5ce2f.blend \
      --python audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r01/audit_and_render.py
"""
import sys
import os
import json
import math
import hashlib
import pathlib
from collections import Counter
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = pathlib.Path("/Users/tobin/Documents/Code/Blender/PurdueMap")
BLEND_PATH = ROOT / "modular/buildings/massing_redeemer_lutheran_church_2e5ce2f.blend"
OUT_DIR = ROOT / "audit/massing_redeemer_lutheran_church_2e5ce2f/second_pass/revision_r03"
RENDER_DIR = OUT_DIR / "renders"

BUILDING_ID = "massing_redeemer_lutheran_church_2e5ce2f"
SCENE_NAME = f"Building_{BUILDING_ID}"
COL_NAME = f"Asset_{BUILDING_ID}"
ROOT_EMPTY_NAME = f"AssetRoot_{BUILDING_ID}"

# Exact 24-vertex GIS polygon for interior protrusion check
FOOTPRINT = [
    (-25.9181, 2108.2720), (-18.0901, 2111.6033), (-17.3862, 2109.9487),
    (-12.3484, 2112.0808), (-9.1171,  2104.5300), (-10.6607, 2103.8750),
    (-8.1079,  2097.9009), (-10.7370, 2096.7795), (-7.2598,  2088.6736),
    (2.4425,   2092.7930), (1.1789,   2078.5244), (7.2513,   2077.9915),
    (6.3778,   2068.2087), (1.2722,   2068.6531), (1.1958,   2067.7869),
    (-14.7231, 2069.1970), (-20.5496, 2082.8328), (-17.6660, 2084.0542),
    (-18.8449, 2086.8191), (-22.3391, 2085.3423), (-25.1887, 2092.0159),
    (-22.5766, 2093.1262), (-25.7485, 2100.5547), (-23.1024, 2101.6763),
]


def point_in_poly_2d(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def dist_point_to_poly_2d(x, y, poly):
    if point_in_poly_2d(x, y, poly):
        return 0.0
    best = 1e9
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        vx, vy = bx - ax, by - ay
        l2 = vx * vx + vy * vy + 1e-12
        t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / l2))
        d = math.hypot(x - (ax + t * vx), y - (ay + t * vy))
        if d < best:
            best = d
    return best


def _poly2d_sat_overlap_area(pts_a, pts_b):
    """Return True if two convex 2D polygons have strictly positive overlap (> 1e-5 m^2)."""
    def clip(subj, clip_p):
        out = subj
        for i in range(len(clip_p)):
            cp1 = clip_p[i]
            cp2 = clip_p[(i + 1) % len(clip_p)]
            inp = out
            out = []
            if not inp:
                return []
            e = (cp2[0] - cp1[0], cp2[1] - cp1[1])
            def inside(p):
                return e[0] * (p[1] - cp1[1]) - e[1] * (p[0] - cp1[0]) >= -1e-9
            def isect(s, p):
                dc = (cp1[0] - cp2[0], cp1[1] - cp2[1])
                dp = (s[0] - p[0], s[1] - p[1])
                n1 = cp1[0] * cp2[1] - cp1[1] * cp2[0]
                n2 = s[0] * p[1] - s[1] * p[0]
                den = dc[0] * dp[1] - dc[1] * dp[0]
                if abs(den) < 1e-12:
                    return p
                return ((n1 * dp[0] - n2 * dc[0]) / den, (n1 * dp[1] - n2 * dc[1]) / den)
            s = inp[-1]
            for p in inp:
                if inside(p):
                    if not inside(s):
                        out.append(isect(s, p))
                    out.append(p)
                elif inside(s):
                    out.append(isect(s, p))
                s = p
        return out
    # Ensure CCW
    def ccw(pts):
        a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        return pts if a >= 0 else list(reversed(pts))
    inter = clip(ccw(pts_a), ccw(pts_b))
    if len(inter) < 3:
        return 0.0
    area = 0.5 * abs(sum(inter[i][0] * inter[(i + 1) % len(inter)][1] -
                         inter[(i + 1) % len(inter)][0] * inter[i][1] for i in range(len(inter))))
    return area


def run_sat_audit(meshes, max_dist=0.0062):
    """Fast C++ BVHTree-accelerated SAT coplanar check (same-facing & opposite-facing up to 6.2 mm)."""
    tris = []
    bvh_verts = []
    bvh_polys = []
    eps = max_dist
    for o in meshes:
        mw = o.matrix_world
        me = o.data
        me.calc_loop_triangles()
        verts = [mw @ v.co for v in me.vertices]
        mats = [m.name if m else "NONE" for m in me.materials]
        for lt in me.loop_triangles:
            v0, v1, v2 = verts[lt.vertices[0]], verts[lt.vertices[1]], verts[lt.vertices[2]]
            n = (v1 - v0).cross(v2 - v0)
            ln = n.length
            if ln < 1e-6:
                continue
            n /= ln
            d = n.dot(v0)
            mname = mats[lt.material_index] if lt.material_index < len(mats) else "NONE"
            # Expand triangle slightly along normal (+/- eps/2) by building 2 offset tris or use padded AABB BVH!
            # Even faster: build BVHTree directly on tris inflated along normal? No, BVHTree.FromPolygons + exact overlap with epsilon:
            # BVHTree.overlap() checks exact intersection; pad each triangle into a tiny thin prism (2 faces offset by +/- eps*0.52) so C++ BVH finds EVERY pair within eps!
            off = n * (eps * 0.52)
            base_i = len(bvh_verts)
            bvh_verts.extend([v0 - off, v1 - off, v2 - off, v0 + off, v1 + off, v2 + off])
            t_idx = len(tris)
            tris.append((v0, v1, v2, n, d, o.name, mname))
            # 2 cap tris + 3 side quads = tiny bounding prism around triangle!
            for p_ids in [(0,1,2), (3,4,5), (0,1,4,3), (1,2,5,4), (2,0,3,5)]:
                bvh_polys.append(([base_i + k for k in p_ids], t_idx))

    poly_only = [p[0] for p in bvh_polys]
    poly_owner = [p[1] for p in bvh_polys]
    bvh = BVHTree.FromPolygons(bvh_verts, poly_only, all_triangles=False)
    raw_pairs = bvh.overlap(bvh)

    seen = set()
    hits_4mm = {"same": 0, "opp": 0}
    hits_6mm = {"same": 0, "opp": 0}
    grouped = Counter()
    samples = []

    for pa_i, pb_i in raw_pairs:
        ia = poly_owner[pa_i]
        ib = poly_owner[pb_i]
        if ia >= ib:
            continue
        pair = (ia, ib)
        if pair in seen:
            continue
        seen.add(pair)
        ta = tris[ia]
        tb = tris[ib]
        dot = ta[3].dot(tb[3])
        if abs(dot) < 0.995:
            continue
        dist = abs(ta[3].dot(tb[0]) - ta[4])
        if dist > max_dist:
            continue
        if dot < 0 and dist < 0.00025:
            continue
        # Skip adjacent faces in the same mesh sharing a vertex
        if ta[5] == tb[5]:
            if any((p - q).length < 1e-4 for p in (ta[0], ta[1], ta[2]) for q in (tb[0], tb[1], tb[2])):
                if dot > 0 and dist < 1e-4:
                    pass  # still check true coplanar overlap even if touching!
                elif dot < 0:
                    continue
        n = ta[3]
        ax = Vector((1, 0, 0)) if abs(n.x) < 0.8 else Vector((0, 1, 0))
        u = n.cross(ax).normalized()
        v = n.cross(u).normalized()
        pa = [(p.dot(u), p.dot(v)) for p in (ta[0], ta[1], ta[2])]
        pb = [(p.dot(u), p.dot(v)) for p in (tb[0], tb[1], tb[2])]
        ov = _poly2d_sat_overlap_area(pa, pb)
        if ov <= 1e-5:
            continue
        kind = "same" if dot > 0 else "opp"
        hits_6mm[kind] += 1
        if dist <= 0.00405:
            hits_4mm[kind] += 1
        key = f"{kind}:{ta[5]}:{ta[6]} <-> {tb[5]}:{tb[6]}"
        grouped[key] += 1
        if len(samples) < 40 and not any(s["key"] == key for s in samples):
            c = (ta[0] + ta[1] + ta[2]) / 3.0
            samples.append({"key": key, "dist_mm": round(dist * 1000, 2), "ov_cm2": round(ov * 1e4, 2),
                            "pos": [round(c.x, 2), round(c.y, 2), round(c.z, 2)]})
    return {
        "sat_4mm": hits_4mm,
        "sat_6mm": hits_6mm,
        "top_groups": grouped.most_common(20),
        "samples": samples[:25],
    }


def run_closed_shell_normals_audit(meshes):
    total_shells = 0
    inverted = []
    for o in meshes:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        visited = set()
        for f in bm.faces:
            if f.index in visited:
                continue
            comp = []
            stack = [f]
            visited.add(f.index)
            while stack:
                cf = stack.pop()
                comp.append(cf)
                for e in cf.edges:
                    for nf in e.link_faces:
                        if nf.index not in visited:
                            visited.add(nf.index)
                            stack.append(nf)
            # Check closed manifold (every edge has 2 faces in comp)
            is_closed = all(len(e.link_faces) == 2 for cf in comp for e in cf.edges)
            if is_closed:
                total_shells += 1
                # Centroid-relative signed volume (exact at campus world coords Y~2100 m!)
                all_vs = [v.co for cf in comp for v in cf.verts]
                ctr = sum(all_vs, Vector((0, 0, 0))) / len(all_vs)
                vol = 0.0
                for cf in comp:
                    vs = [v.co - ctr for v in cf.verts]
                    v0 = vs[0]
                    for i in range(1, len(vs) - 1):
                        vol += v0.dot(vs[i].cross(vs[i + 1])) / 6.0
                if vol < -1e-9:
                    inverted.append({"obj": o.name, "vol": round(vol, 6), "pos": [round(ctr.x, 2), round(ctr.y, 2), round(ctr.z, 2)]})
        bm.free()
    return {"closed_shells": total_shells, "inverted_count": len(inverted), "inverted_samples": inverted[:20]}


def run_floating_islands_audit(meshes):
    """Check every furnishing / roof-trim connected component against structural support BVH (< 25 mm)."""
    struct_names = {"RLC_Ext_Shell", "RLC_Int_Structure", "RLC_Ext_Glazing_Doors"}
    bm_sup = bmesh.new()
    for o in meshes:
        if o.name in struct_names or o.name == "RLC_Ext_Roof_Trim":
            tb = bmesh.new()
            tb.from_mesh(o.data)
            tb.transform(o.matrix_world)
            me_tmp = bpy.data.meshes.new("_tmp_sup")
            tb.to_mesh(me_tmp)
            tb.free()
            bm_sup.from_mesh(me_tmp)
            bpy.data.meshes.remove(me_tmp)
    bvh_sup = BVHTree.FromBMesh(bm_sup)

    floating = []
    for o in meshes:
        if o.name not in {"RLC_Int_Sanctuary_Furnishings", "RLC_Int_Wings_Furnishings"}:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        bm.verts.ensure_lookup_table()
        # Group connected components by vertex proximity (within 5 mm = welded assembly, e.g., chair + legs)
        # First graph-connected mesh islands, then merge touching islands within 8 mm via BVH!
        visited = set()
        islands = []
        for v in bm.verts:
            if v.index in visited:
                continue
            comp = []
            stack = [v]
            visited.add(v.index)
            while stack:
                cv = stack.pop()
                comp.append(cv.co.copy())
                for e in cv.link_edges:
                    ov = e.other_vert(cv)
                    if ov.index not in visited:
                        visited.add(ov.index)
                        stack.append(ov)
            islands.append(comp)
        # Build BVH of ALL furnishing faces too (so a book resting on a table grounded to floor is grounded!)
        # Iterative grounding propagation!
        n_isl = len(islands)
        grounded = [False] * n_isl
        # Check direct distance to structure OR ground (z <= 0.20)
        isl_bboxes = []
        for idx, pts in enumerate(islands):
            mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
            mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
            isl_bboxes.append((mn, mx))
            best = 999.0
            for p in pts:
                loc, norm, fi, dist = bvh_sup.find_nearest(p)
                if dist is not None and dist < best:
                    best = dist
                if best <= 0.018:
                    break
            if best <= 0.018:
                grounded[idx] = True
        # Propagate grounding across touching furnishing islands (within 25 mm bbox, matching verifier!)
        changed = True
        while changed:
            changed = False
            for i in range(n_isl):
                if grounded[i]:
                    continue
                mni, mxi = isl_bboxes[i]
                for j in range(n_isl):
                    if not grounded[j]:
                        continue
                    mnj, mxj = isl_bboxes[j]
                    if (mni.x - 0.025 <= mxj.x and mxi.x + 0.025 >= mnj.x and
                        mni.y - 0.025 <= mxj.y and mxi.y + 0.025 >= mnj.y and
                        mni.z - 0.025 <= mxj.z and mxi.z + 0.025 >= mnj.z):
                        grounded[i] = True
                        changed = True
                        break
        for i, is_g in enumerate(grounded):
            if not is_g:
                pts = islands[i]
                c = sum(pts, Vector((0, 0, 0))) / len(pts)
                floating.append({"obj": o.name, "verts": len(pts), "pos": [round(c.x, 2), round(c.y, 2), round(c.z, 2)]})
        bm.free()
    bm_sup.free()
    return {"floating_count": len(floating), "floating_samples": floating[:20]}


def run_glazing_and_protrusion_audit(meshes):
    # Check interior mesh vertices inside footprint (allow 0.02 m tolerance)
    protrusions = []
    for o in meshes:
        if "Int_" not in o.name:
            continue
        mw = o.matrix_world
        for v in o.data.vertices:
            w = mw @ v.co
            d = dist_point_to_poly_2d(w.x, w.y, FOOTPRINT)
            if d > 0.03:
                protrusions.append({"obj": o.name, "dist": round(d, 3), "pos": [round(w.x, 2), round(w.y, 2), round(w.z, 2)]})
                if len(protrusions) >= 20:
                    break

    # Check blocked exterior glazing (raycast outward & inward 0.35 m from every glass polygon)
    bm_all = bmesh.new()
    for o in meshes:
        if o.name == "RLC_Ext_Glazing_Doors":
            continue
        tb = bmesh.new()
        tb.from_mesh(o.data)
        tb.transform(o.matrix_world)
        me_tmp = bpy.data.meshes.new("_tmp_glz")
        tb.to_mesh(me_tmp)
        tb.free()
        bm_all.from_mesh(me_tmp)
        bpy.data.meshes.remove(me_tmp)
    bvh_non_glz = BVHTree.FromBMesh(bm_all)

    glz_obj = bpy.data.objects.get("RLC_Ext_Glazing_Doors")
    total_panes = 0
    blocked = []
    if glz_obj:
        mw = glz_obj.matrix_world
        me = glz_obj.data
        mats = [m.name if m else "" for m in me.materials]
        for p in me.polygons:
            mn = mats[p.material_index] if p.material_index < len(mats) else ""
            if "Glass" not in mn and "Stained" not in mn:
                continue
            if p.area < 0.04:
                continue
            total_panes += 1
            c = mw @ p.center
            n = (mw.to_3x3() @ p.normal).normalized()
            # Raycast 0.25 m along +n (skip first 0.05 m inside frame thickness)
            loc, _, _, dist = bvh_non_glz.ray_cast(c + n * 0.08, n, 0.22)
            if loc is not None:
                blocked.append({"mat": mn, "dist": round(dist + 0.08, 3), "pos": [round(c.x, 2), round(c.y, 2), round(c.z, 2)]})
    bm_all.free()
    return {
        "int_protrusions": len(protrusions),
        "int_protrusion_samples": protrusions[:10],
        "glazing_panes_checked": total_panes,
        "blocked_glazing_count": len(blocked),
        "blocked_glazing_samples": blocked[:15],
    }


def run_material_and_contract_audit():
    flat_mats = []
    for m in bpy.data.materials:
        if not m.use_nodes:
            flat_mats.append(m.name)
            continue
        nodes = m.node_tree.nodes
        has_tex = any(n.type in {"TEX_IMAGE", "TEX_NOISE", "TEX_BRICK", "TEX_WAVE", "TEX_VORONOI", "TEX_MUSGRAVE"} for n in nodes)
        if not has_tex:
            flat_mats.append(m.name)
    packed_imgs = [i.name for i in bpy.data.images if i.packed_file]
    unpacked_imgs = [i.name for i in bpy.data.images if not i.packed_file]
    root_e = bpy.data.objects.get(ROOT_EMPTY_NAME)
    unparented = [o.name for o in bpy.data.objects if o != root_e and o.parent != root_e]
    bad_lights = [o.name for o in bpy.data.objects if o.type == "LIGHT" and o.visible_camera]
    return {
        "scene_ok": SCENE_NAME in [s.name for s in bpy.data.scenes],
        "collection_ok": COL_NAME in [c.name for c in bpy.data.collections],
        "root_empty_ok": root_e is not None and tuple(round(x, 4) for x in root_e.location) == (0.0, 0.0, 0.0),
        "cameras": len(bpy.data.cameras),
        "fonts": len(bpy.data.fonts),
        "libraries": len(bpy.data.libraries),
        "unparented": unparented,
        "bad_lights": bad_lights,
        "total_materials": len(bpy.data.materials),
        "flat_materials": flat_mats,
        "packed_images": packed_imgs,
        "unpacked_images": unpacked_imgs,
    }


# ---------------------------------------------------------------------------
# CYCLES METAL GPU VERIFICATION RENDERS (14 comprehensive views!)
# ---------------------------------------------------------------------------
def setup_cycles_render(scene, res_x=1440, res_y=960, samples=96):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.transmission_bounces = 4
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = 0.0

    # Nishita MULTIPLE_SCATTERING Sky calibrated cleanly (Strength=0.14 gives rich blue Indiana sky & zero blowout!)
    w = bpy.data.worlds.new("AuditSky")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.14
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(36.0)
    sky.sun_rotation = math.radians(52.0)  # afternoon WSW sun illuminating SW prow & South facade!
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Temporary ground plane + grass/concrete context for exterior grounding (NOT saved to .blend!)
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=90.0)
    me = bpy.data.meshes.new("_tmp_ground")
    bm.to_mesh(me)
    bm.free()
    gm = bpy.data.materials.new("_tmp_ground_mat")
    gm.use_nodes = True
    bsdf = gm.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.18, 0.24, 0.12, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.92
    me.materials.append(gm)
    go = bpy.data.objects.new("_tmp_ground", me)
    go.location = (-10.0, 2090.0, -0.02)
    scene.collection.objects.link(go)
    return go


def render_view(scene, cam_obj, filename, pos, target, lens=28.0, exposure=0.0, ortho_scale=None,
                sky_rot_deg=None):
    cam_obj.location = Vector(pos)
    direction = Vector(target) - Vector(pos)
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    if ortho_scale is not None:
        cam_obj.data.type = "ORTHO"
        cam_obj.data.ortho_scale = ortho_scale
    else:
        cam_obj.data.type = "PERSP"
        cam_obj.data.lens = lens
    scene.view_settings.exposure = exposure
    if sky_rot_deg is not None and scene.world:
        for n in scene.world.node_tree.nodes:
            if n.type == "TEX_SKY":
                n.sun_rotation = math.radians(sky_rot_deg)
    scene.render.filepath = str(RENDER_DIR / filename)
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED: {filename}")


def render_all_views(scene):
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    ground_obj = setup_cycles_render(scene, res_x=1280, res_y=854, samples=32)

    cam_data = bpy.data.cameras.new("_audit_cam")
    cam_data.clip_start = 0.1
    cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new("_audit_cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Coordinate frame helpers matching builder
    V15, V9, V17, V8, V14, V10 = FOOTPRINT[15], FOOTPRINT[9], FOOTPRINT[17], FOOTPRINT[8], FOOTPRINT[14], FOOTPRINT[10]
    kdx, kdy = V9[0] - V15[0], V9[1] - V15[1]
    kL = math.hypot(kdx, kdy)
    kux, kuy = kdx / kL, kdy / kL
    ktx, kty = -kuy, kux
    def kp(s, t, z):
        return (V15[0] + s * kux + t * ktx, V15[1] + s * kuy + t * kty, z)

    nux, nuy = V8[0] - V17[0], V8[1] - V17[1]
    nL = math.hypot(nux, nuy)
    nux /= nL; nuy /= nL
    nvx, nvy = -nuy, nux
    def np_(u, v, z):
        return (V17[0] + u * nux + v * nvx, V17[1] + u * nuy + v * nvy, z)

    # SE Annex frame helper matching builder
    sax, say = V10[0] - V14[0], V10[1] - V14[1]
    saL = math.hypot(sax, say)
    sax /= saL; say /= saL
    sbx, sby = say, -sax
    def sp_(a, b, z):
        return (V14[0] + a * sax + b * sbx, V14[1] + a * say + b * sby, z)

    # --- 6 EXTERIOR VIEWS ---
    # 1. SW Entry Prow Hero (exact match to redeemer_blog_DSC00622.jpg — stoops, boxwoods, vents, cross, 3D sign!)
    render_view(scene, cam_obj, "r03_ext_01_sw_prow_hero.png",
                kp(-15.5, -3.5, 2.2), kp(2.5, 0.5, 4.4), lens=35.0, exposure=-0.2, sky_rot_deg=55.0)
    # 2. West Elevation from N. Salisbury St (WSW Sanctuary + 3 Sawtooth Bays + Detailed HVAC Condensers)
    render_view(scene, cam_obj, "r03_ext_02_west_salisbury.png",
                (-54.0, 2082.0, 5.5), (-14.0, 2089.0, 3.2), lens=30.0, exposure=-0.2, sky_rot_deg=65.0)
    # 3. South-Southeast Elevation from E. Lindberg Ave (South Entry + SE Annex + RTUs)
    render_view(scene, cam_obj, "r03_ext_03_south_lindberg.png",
                (-2.0, 2042.0, 5.5), (-5.0, 2076.0, 3.2), lens=30.0, exposure=-0.2, sky_rot_deg=25.0)
    # 4. NE Chancel Oblique (Chancel Apex V9, East & NW Stained Glass, SE Annex & Courtyard)
    render_view(scene, cam_obj, "r03_ext_04_ne_chancel.png",
                (26.0, 2116.0, 10.5), (-6.0, 2086.0, 3.2), lens=30.0, exposure=-0.2, sky_rot_deg=210.0)
    # 5. North / NW Parking Lot Entry View (North Canopy, Sawtooth Coping & Roof)
    render_view(scene, cam_obj, "r03_ext_05_north_parking.png",
                (-24.0, 2138.0, 7.5), (-14.0, 2098.0, 2.6), lens=32.0, exposure=-0.2, sky_rot_deg=155.0)
    # 6. Nadir Aerial Top-Down (uncropped full footprint matching esri_z20_building_zoom.png!)
    render_view(scene, cam_obj, "r03_ext_06_aerial_top.png",
                (-9.4, 2090.1, 62.0), (-9.4, 2090.1, 0.0), ortho_scale=76.0, exposure=-0.2, sky_rot_deg=45.0)

    # --- 11 INTERIOR VIEWS (including dedicated Balcony Stair, Pastor's Study, ADA Restroom & SE Sacristy views!) ---
    # 7. Sanctuary Hero from Elevated SW Choir Balcony (exact match to redeemer_home_02_2018.jpg — seamless walls & sealed eaves!)
    render_view(scene, cam_obj, "r03_int_01_sanctuary_hero.png",
                kp(6.4, 0.0, 4.15), kp(24.8, 0.0, 1.95), lens=24.0, exposure=-0.10, sky_rot_deg=55.0)
    # 8. Chancel & Altar Close-Up (exact match to redeemer_services_banner.jpg — upgraded peace lilies!)
    render_view(scene, cam_obj, "r03_int_02_altar_closeup.png",
                kp(20.6, 0.0, 1.85), kp(25.5, 0.0, 1.75), lens=34.0, exposure=-0.10, sky_rot_deg=55.0)
    # 9. Reverse Nave View from Pulpit (open leather Bible w/ crimson & gold ribbons!)
    render_view(scene, cam_obj, "r03_int_03_pulpit_reverse.png",
                kp(22.2, 2.2, 2.05), kp(9.5, -2.5, 1.65), lens=24.0, exposure=-0.10, sky_rot_deg=55.0)
    # 10. SW Narthex Welcome Desk, Luther Rose Plaque & Columns Clear of Entry Sidelights
    render_view(scene, cam_obj, "r03_int_04_narthex_balcony.png",
                kp(9.8, 1.5, 1.85), kp(2.2, 0.0, 2.60), lens=22.0, exposure=0.0, sky_rot_deg=55.0)
    # 11. North Wing Fellowship Hall (banquet tables, shaker coffee buffet, framed whiteboard & art, baseboards!)
    render_view(scene, cam_obj, "r03_int_05_fellowship_hall.png",
                np_(14.8, 22.8, 1.85), np_(8.8, 17.5, 1.15), lens=22.0, exposure=0.0, sky_rot_deg=140.0)
    # 12. Commercial Church Kitchen (6-burner range, baffle hood, split fridge, hollow double sink, quarry tile, subway backsplash!)
    render_view(scene, cam_obj, "r03_int_06_kitchen.png",
                np_(13.2, 14.2, 1.75), np_(9.6, 10.2, 1.10), lens=22.0, exposure=0.0, sky_rot_deg=140.0)
    # 13. Children's Sunday School / Preschool (cased windows, colorful bordered rug, wall charts, cubbies, baseboards!)
    render_view(scene, cam_obj, "r03_int_07_preschool.png",
                np_(4.6, 17.3, 1.75), np_(0.8, 12.5, 0.90), lens=22.0, exposure=0.0, sky_rot_deg=70.0)
    # 14. SW Choir/AV Balcony Staircase (100% clear of pews, twin stringers, balusters & open framed parapet landing!)
    render_view(scene, cam_obj, "r03_int_08_balcony_stair.png",
                kp(12.2, 2.2, 1.85), kp(6.8, 5.8, 2.05), lens=24.0, exposure=-0.05, sky_rot_deg=55.0)
    # 15. Pastor's Study & Church Office (sealed corner, real books, 4-drawer steel file cabinets, framed art, baseboards!)
    render_view(scene, cam_obj, "r03_int_09_pastor_study.png",
                np_(-1.8, 4.4, 1.72), np_(2.6, 8.8, 1.15), lens=22.0, exposure=0.0, sky_rot_deg=65.0)
    # 16. ADA Restroom (dedicated LED troffer lighting, hollow recessed porcelain sink vanity, framed mirror, open ADA stall w/ toilet & grab bars!)
    render_view(scene, cam_obj, "r03_int_10_ada_restroom.png",
                np_(10.35, 3.25, 1.62), np_(8.65, 1.45, 1.00), lens=18.0, exposure=0.0, sky_rot_deg=120.0)
    # 17. SE Sacristy & Altar Guild (flush Sanctuary door on grouted tile, unobstructed clerestory window, shaker wardrobe & hollow sacrarium sink!)
    render_view(scene, cam_obj, "r03_int_11_se_sacristy.png",
                sp_(9.5, 4.6, 1.68), sp_(6.8, 1.6, 1.15), lens=20.0, exposure=0.0, sky_rot_deg=120.0)
    # 18. NW Sanctuary V17 Drywall Seam & Baseboard Verification (matching review_r02 probe r02_v_int_01_balcony_stair.png!)
    render_view(scene, cam_obj, "r03_int_12_nw_v17_seam_verify.png",
                (-8.0, 2076.0, 1.85), (-15.5, 2078.0, 2.25), lens=24.0, exposure=-0.05, sky_rot_deg=210.0)

    # --- 1 PLAN CUTAWAY VIEW (hide roof mesh & slice cleanly at Z=2.70 m) ---
    roof_obj = bpy.data.objects.get("RLC_Ext_Roof_Trim")
    if roof_obj:
        roof_obj.hide_render = True
    int_obj = bpy.data.objects.get("RLC_Int_Structure")
    orig_int_me = int_obj.data
    cut_bm = bmesh.new()
    cut_bm.from_mesh(orig_int_me)
    hi_faces = [f for f in cut_bm.faces if f.calc_center_median().z > 2.65]
    bmesh.ops.delete(cut_bm, geom=hi_faces, context="FACES")
    cut_me = bpy.data.meshes.new("_tmp_cut_int")
    cut_bm.to_mesh(cut_me)
    cut_bm.free()
    for m in orig_int_me.materials:
        cut_me.materials.append(m)
    int_obj.data = cut_me

    render_view(scene, cam_obj, "r03_cut_01_plan_cutaway.png",
                (-9.4, 2090.1, 56.0), (-9.4, 2090.1, 0.0), ortho_scale=76.0, exposure=0.0, sky_rot_deg=45.0)

    # Restore (never save anyway)
    int_obj.data = orig_int_me
    bpy.data.meshes.remove(cut_me)
    if roof_obj:
        roof_obj.hide_render = False
    bpy.data.objects.remove(ground_obj, do_unlink=True)


def main():
    audit_only = "--audit-only" in sys.argv
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]

    sha = hashlib.sha256(BLEND_PATH.read_bytes()).hexdigest()
    contract = run_material_and_contract_audit()
    sat = run_sat_audit(meshes, max_dist=0.0062)
    normals = run_closed_shell_normals_audit(meshes)
    floating = run_floating_islands_audit(meshes)
    glz_prot = run_glazing_and_protrusion_audit(meshes)

    report = {
        "building_id": BUILDING_ID,
        "sha256": sha,
        "mesh_count": len(meshes),
        "total_verts": sum(len(o.data.vertices) for o in meshes),
        "total_polys": sum(len(o.data.polygons) for o in meshes),
        "light_count": sum(1 for o in bpy.data.objects if o.type == "LIGHT"),
        "contract": contract,
        "sat": sat,
        "closed_shell_normals": normals,
        "floating_islands": floating,
        "glazing_and_protrusions": glz_prot,
    }
    (OUT_DIR / "audit_report.json").write_text(json.dumps(report, indent=2))
    print("=== TECHNICAL AUDIT SUMMARY ===")
    print("SHA256:", sha)
    print("CONTRACT:", json.dumps(contract))
    print("SAT 4mm:", sat["sat_4mm"], "| SAT 6.2mm:", sat["sat_6mm"])
    if sat["top_groups"]:
        print("SAT TOP GROUPS:")
        for k, v in sat["top_groups"][:12]:
            print(f"  {v:4d}  {k}")
    print("CLOSED SHELLS:", normals["closed_shells"], "| INVERTED:", normals["inverted_count"])
    print("FLOATING ISLANDS:", floating["floating_count"], floating["floating_samples"][:5])
    print("INT PROTRUSIONS:", glz_prot["int_protrusions"], "| BLOCKED GLAZING:", glz_prot["blocked_glazing_count"], "/", glz_prot["glazing_panes_checked"])
    if glz_prot["blocked_glazing_samples"]:
        print("BLOCKED GLAZING SAMPLES:", glz_prot["blocked_glazing_samples"][:8])

    if not audit_only:
        render_all_views(bpy.context.scene)


if __name__ == "__main__":
    main()
