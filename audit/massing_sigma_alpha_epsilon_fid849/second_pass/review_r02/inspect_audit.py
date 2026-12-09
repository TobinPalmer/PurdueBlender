import bpy
import math
import os
import json
import time
import hashlib
from collections import defaultdict, deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BLEND_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_sigma_alpha_epsilon_fid849.blend"
OUT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap/audit/massing_sigma_alpha_epsilon_fid849/second_pass/review_r02"
REPORT_PATH = os.path.join(OUT_DIR, "inspection_report.json")
os.makedirs(OUT_DIR, exist_ok=True)

ASSET_ID = "massing_sigma_alpha_epsilon_fid849"
EXPECTED_SHA = "baf5195b5e484fc4823be1168b7103031b916f90db762264c986d4cc2cc627dc"
EXPECTED_SCENE = f"Building_{ASSET_ID}"
EXPECTED_COLL = f"Asset_{ASSET_ID}"
EXPECTED_ROOT = f"AssetRoot_{ASSET_ID}"

WORLD_RING = [
    (984.009338, 51.890934),
    (992.928589, 49.239552),
    (999.143616, 66.971291),
    (1004.175171, 65.587143),
    (1010.974548, 89.270668),
    (1014.176453, 88.348282),
    (1016.363525, 94.754707),
    (1000.468445, 99.252113),
    (998.396423, 93.188911),
    (991.763672, 94.919724),
    (989.804932, 88.283875),
    (992.320740, 87.591805),
    (991.399231, 84.617233),
    (996.773682, 83.003418),
    (994.586060, 76.368088),
    (992.070496, 77.174591),
]
OX, OY = WORLD_RING[0]
_dxv = WORLD_RING[15][0] - OX
_dyv = WORLD_RING[15][1] - OY
THETA_V = math.atan2(_dyv, _dxv)
THETA_U = THETA_V - math.pi * 0.5
CU, SU = math.cos(THETA_U), math.sin(THETA_U)


def world_to_uv(pt):
    rx, ry = pt.x - OX, pt.y - OY
    return (rx * CU + ry * SU, -rx * SU + ry * CU)


P_UV = [world_to_uv(Vector((x, y, 0.0))) for x, y in WORLD_RING]


def point_in_poly_2d(u, v, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if ((y1 > v) != (y2 > v)) and (u < (x2 - x1) * (v - y1) / (y2 - y1 + 1e-12) + x1):
            inside = not inside
    return inside


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def poly_area_2d(pts):
    if len(pts) < 3:
        return 0.0
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * abs(a)


def ensure_ccw(tri):
    (x1, y1), (x2, y2), (x3, y3) = tri
    if (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1) < 0:
        return [tri[0], tri[2], tri[1]]
    return list(tri)


def clip_poly_2d(subject, clip):
    out = list(subject)
    for i in range(len(clip)):
        if not out:
            return []
        ax, ay = clip[i]
        bx, by = clip[(i + 1) % len(clip)]
        ex, ey = bx - ax, by - ay
        inp = out
        out = []
        sx, sy = inp[-1]
        s_in = (ex * (sy - ay) - ey * (sx - ax)) >= -1e-9
        for px, py in inp:
            p_in = (ex * (py - ay) - ey * (px - ax)) >= -1e-9
            if p_in:
                if not s_in:
                    dx, dy = px - sx, py - sy
                    den = ex * dy - ey * dx
                    if abs(den) > 1e-12:
                        t = ((sx - ax) * dy - (sy - ay) * dx) / den
                        out.append((ax + t * ex, ay + t * ey))
                out.append((px, py))
            elif s_in:
                dx, dy = px - sx, py - sy
                den = ex * dy - ey * dx
                if abs(den) > 1e-12:
                    t = ((sx - ax) * dy - (sy - ay) * dx) / den
                    out.append((ax + t * ex, ay + t * ey))
            sx, sy, s_in = px, py, p_in
    return out


def tri_overlap_area_2d(t1, t2):
    if max(t1[0][0], t1[1][0], t1[2][0]) <= min(t2[0][0], t2[1][0], t2[2][0]) + 1e-6:
        return 0.0
    if max(t2[0][0], t2[1][0], t2[2][0]) <= min(t1[0][0], t1[1][0], t1[2][0]) + 1e-6:
        return 0.0
    if max(t1[0][1], t1[1][1], t1[2][1]) <= min(t2[0][1], t2[1][1], t2[2][1]) + 1e-6:
        return 0.0
    if max(t2[0][1], t2[1][1], t2[2][1]) <= min(t1[0][1], t1[1][1], t1[2][1]) + 1e-6:
        return 0.0
    return poly_area_2d(clip_poly_2d(ensure_ccw(t1), ensure_ccw(t2)))


def tangent_basis(n):
    if abs(n.z) < 0.9:
        u = Vector((-n.y, n.x, 0.0)).normalized()
    else:
        u = Vector((1.0, 0.0, 0.0))
        u = (u - n * u.dot(n)).normalized()
    return u, n.cross(u).normalized()


t0 = time.time()
actual_sha = sha256_file(BLEND_PATH)
bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
deps = bpy.context.evaluated_depsgraph_get()

scenes = [s.name for s in bpy.data.scenes]
collections = [c.name for c in bpy.data.collections]
scene = bpy.data.scenes[0]
stray_root_objs = [o.name for o in scene.collection.objects]
root_obj = bpy.data.objects.get(EXPECTED_ROOT)
root_ok = bool(
    root_obj and root_obj.type == "EMPTY"
    and root_obj.location.length < 1e-6
    and Vector(root_obj.rotation_euler).length < 1e-6
    and (Vector(root_obj.scale) - Vector((1, 1, 1))).length < 1e-6
)
unparented = [o.name for o in bpy.data.objects if o != root_obj and o.parent != root_obj]
cameras = [o.name for o in bpy.data.objects if o.type == "CAMERA"]
font_objs = [o.name for o in bpy.data.objects if o.type == "FONT"]
font_dbs = [f.name for f in bpy.data.fonts]
ext_libs = [l.filepath for l in bpy.data.libraries]
unpacked_imgs = [img.name for img in bpy.data.images if img.packed_file is None and img.source == "FILE"]
packed_imgs = [{"name": img.name, "size": list(img.size)} for img in bpy.data.images if img.packed_file is not None]

img_mats = set()
for m in bpy.data.materials:
    if m.node_tree and any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes):
        img_mats.add(m.name)

lights_info = []
bad_lights = []
for o in bpy.data.objects:
    if o.type == "LIGHT":
        if o.visible_camera or o.visible_glossy or o.visible_transmission:
            bad_lights.append(o.name)
        pos = o.matrix_world.translation
        u, v = world_to_uv(pos)
        lights_info.append({
            "name": o.name, "type": o.data.type, "energy": round(o.data.energy, 1),
            "pos": [round(pos.x, 3), round(pos.y, 3), round(pos.z, 3)],
            "uv": [round(u, 3), round(v, 3)],
            "is_ext": o.name.startswith("L_Ext") or "Ext" in o.name,
        })

all_min = Vector((1e9, 1e9, 1e9))
all_max = Vector((-1e9, -1e9, -1e9))
mesh_inv = []
tris = []
opaque_verts, opaque_polys, opaque_meta = [], [], []
all_verts_g, all_polys_g, all_meta_g = [], [], []
glazing_faces = []
textured_panels = []
int_protrusions = []

for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    eo = o.evaluated_get(deps)
    me = eo.to_mesh()
    mw = o.matrix_world
    nmat = mw.to_3x3().inverted_safe().transposed()
    mats = [m.name if m else "<None>" for m in o.data.materials]
    wverts = [mw @ v.co for v in me.vertices]
    if wverts:
        mn = Vector((min(v.x for v in wverts), min(v.y for v in wverts), min(v.z for v in wverts)))
        mx = Vector((max(v.x for v in wverts), max(v.y for v in wverts), max(v.z for v in wverts)))
        for k in range(3):
            all_min[k] = min(all_min[k], mn[k])
            all_max[k] = max(all_max[k], mx[k])
    else:
        mn = mx = Vector((0, 0, 0))
    mesh_inv.append({
        "name": o.name, "verts": len(me.vertices), "faces": len(me.polygons),
        "bounds": [[round(mn.x, 4), round(mx.x, 4)], [round(mn.y, 4), round(mx.y, 4)], [round(mn.z, 4), round(mx.z, 4)]],
        "mat_count": len(mats),
    })

    if o.name.startswith("Int_"):
        for w in wverts:
            u, vv = world_to_uv(w)
            if not point_in_poly_2d(u, vv, P_UV) or w.z < -0.01 or w.z > 9.86:
                if len(int_protrusions) < 20:
                    int_protrusions.append({"obj": o.name, "uv": [round(u, 3), round(vv, 3)], "z": round(w.z, 3)})

    uvl = me.uv_layers.active
    if uvl is not None:
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "<None>"
            if mname in img_mats and len(p.vertices) >= 3:
                loops = [me.loops[i] for i in p.loop_indices]
                P = [wverts[l.vertex_index] for l in loops]
                T = [Vector(uvl.data[i].uv) for i in p.loop_indices]
                pn = (nmat @ p.normal).normalized()
                pc = sum(P, Vector((0, 0, 0))) / len(P)
                textured_panels.append((o.name, p.index, mname, P, T, pn, pc))

    me.calc_loop_triangles()
    is_glass = ("Glass" in o.name)
    voff_g = len(all_verts_g)
    all_verts_g.extend(wverts)
    if not is_glass:
        voff_o = len(opaque_verts)
        opaque_verts.extend(wverts)

    for lt in me.loop_triangles:
        mname = mats[lt.material_index] if lt.material_index < len(mats) else "<None>"
        v0, v1, v2 = wverts[lt.vertices[0]], wverts[lt.vertices[1]], wverts[lt.vertices[2]]
        cr = (v1 - v0).cross(v2 - v0)
        area = 0.5 * cr.length
        if area < 1e-7:
            continue
        n = cr.normalized()
        c = (v0 + v1 + v2) / 3.0
        tris.append((o.name, mname, n, v0, v1, v2, c, area))
        all_polys_g.append((voff_g + lt.vertices[0], voff_g + lt.vertices[1], voff_g + lt.vertices[2]))
        all_meta_g.append((o.name, mname))
        if not is_glass:
            opaque_polys.append((voff_o + lt.vertices[0], voff_o + lt.vertices[1], voff_o + lt.vertices[2]))
            opaque_meta.append((o.name, mname))

    if o.name == "Ext_Glass":
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else "<None>"
            pverts = [wverts[i] for i in p.vertices]
            pn = (nmat @ p.normal).normalized()
            pc = sum(pverts, Vector((0, 0, 0))) / len(pverts)
            glazing_faces.append((o.name, mname, pverts, pn, pc, p.area))

    eo.to_mesh_clear()

# Exact SAT coplanar check (same-facing 4mm & 6mm)
t_sat = time.time()
normal_clusters = []
for idx, tr in enumerate(tris):
    n = tr[2]
    placed = False
    for cl in normal_clusters:
        if cl[0].dot(n) > 0.9995:
            cl[1].append(idx)
            placed = True
            break
    if not placed:
        normal_clusters.append([n, [idx]])

sat_counts = {
    "diff_mat_4mm": 0, "diff_mat_6mm": 0,
    "cross_obj_same_mat_4mm": 0, "cross_obj_same_mat_6mm": 0,
    "same_obj_same_mat_4mm": 0, "same_obj_same_mat_6mm": 0,
}
sat_samples = {"diff_mat": [], "cross_obj_same_mat": [], "same_obj_same_mat": []}

for rep_n, idxs in normal_clusters:
    if len(idxs) < 2:
        continue
    tu, tv = tangent_basis(rep_n)
    items = []
    for idx in idxs:
        obj, mat, n, v0, v1, v2, c, area = tris[idx]
        d = rep_n.dot(c)
        p0, p1, p2 = (tu.dot(v0), tv.dot(v0)), (tu.dot(v1), tv.dot(v1)), (tu.dot(v2), tv.dot(v2))
        items.append((d, idx, obj, mat, (p0, p1, p2), min(p0[0], p1[0], p2[0]), max(p0[0], p1[0], p2[0]), min(p0[1], p1[1], p2[1]), max(p0[1], p1[1], p2[1])))
    items.sort(key=lambda x: x[0])
    n_it = len(items)
    for i in range(n_it):
        di, idxi, obji, mati, ti2d, minui, maxui, minvi, maxvi = items[i]
        for j in range(i + 1, n_it):
            dj, idxj, objj, matj, tj2d, minuj, maxuj, minvj, maxvj = items[j]
            sep = dj - di
            if sep > 0.006:
                break
            if maxui <= minuj + 1e-5 or maxuj <= minui + 1e-5 or maxvi <= minvj + 1e-5 or maxvj <= minvi + 1e-5:
                continue
            ni, ci = tris[idxi][2], tris[idxi][6]
            v0j, v1j, v2j = tris[idxj][3], tris[idxj][4], tris[idxj][5]
            max_vsep = max(abs(ni.dot(v0j - ci)), abs(ni.dot(v1j - ci)), abs(ni.dot(v2j - ci)))
            if max_vsep > 0.0065:
                continue
            ov = tri_overlap_area_2d(ti2d, tj2d)
            if ov > 1e-5:
                cat = "diff_mat" if mati != matj else ("cross_obj_same_mat" if obji != objj else "same_obj_same_mat")
                sat_counts[f"{cat}_6mm"] += 1
                if sep <= 0.004 and max_vsep <= 0.0045:
                    sat_counts[f"{cat}_4mm"] += 1
                if len(sat_samples[cat]) < 10:
                    sat_samples[cat].append({"obj1": obji, "mat1": mati, "obj2": objj, "mat2": matj, "sep_mm": round(sep * 1000, 2), "cm2": round(ov * 1e4, 2)})

# Glazing clearance check (3x3 raycast 0.35m)
bvh_opaque = BVHTree.FromPolygons(opaque_verts, opaque_polys)
blocked_glazing = []
panes_checked = 0
for obj_name, mat_name, pverts, pn, pc, area in glazing_faces:
    if area < 0.08 or abs(pn.z) > 0.5:
        continue
    panes_checked += 1
    tu, tv = tangent_basis(pn)
    us = [tu.dot(v - pc) for v in pverts]
    vs = [tv.dot(v - pc) for v in pverts]
    umin, umax, vmin, vmax = min(us), max(us), min(vs), max(vs)
    hits = []
    for fu in (0.2, 0.5, 0.8):
        for fv in (0.2, 0.5, 0.8):
            pt = pc + tu * (umin + fu * (umax - umin)) + tv * (vmin + fv * (vmax - vmin))
            for sign in (1.0, -1.0):
                loc, norm, fidx, dist = bvh_opaque.ray_cast(pt + pn * (0.025 * sign), pn * sign, 0.35)
                if loc is not None:
                    hobj, hmat = opaque_meta[fidx]
                    hits.append({"dist": round(dist, 3), "hit_obj": hobj, "hit_mat": hmat})
    if hits:
        u, v = world_to_uv(pc)
        blocked_glazing.append({"uv": [round(u, 2), round(v, 2), round(pc.z, 2)], "hits": len(hits), "sample": hits[0]})

# Mirrored-UV audit
mirrored_panels = []
panels_checked = 0
for on, pi, nm, P, T, pn, c in textured_panels:
    e1, e2 = P[1] - P[0], P[2] - P[0]
    du1, du2 = T[1] - T[0], T[2] - T[0]
    det = du1.x * du2.y - du1.y * du2.x
    if abs(det) < 1e-9:
        continue
    dPdu = (e1 * du2.y - e2 * du1.y) / det
    dPdv = (e2 * du1.x - e1 * du2.x) / det
    uv_n = dPdu.cross(dPdv)
    if uv_n.length < 1e-9:
        continue
    uv_n.normalize()
    panels_checked += 1
    hp = bvh_opaque.ray_cast(c + uv_n * 0.015, uv_n, 6.0)
    hm = bvh_opaque.ray_cast(c - uv_n * 0.015, -uv_n, 6.0)
    dp = hp[3] if hp[0] is not None else 6.0
    dm = hm[3] if hm[0] is not None else 6.0
    up_ok = (dPdv.z > 0.0) if abs(uv_n.z) < 0.3 else True
    if dp < dm or not up_ok:
        u, v = world_to_uv(c)
        mirrored_panels.append({"obj": on, "mat": nm, "uvz": [round(u, 2), round(v, 2), round(c.z, 2)], "dp": round(dp, 2), "dm": round(dm, 2), "up_ok": up_ok})

# Exposed exterior materials indoors + sky leaks (128 rays per interior light)
bvh_all = BVHTree.FromPolygons(all_verts_g, all_polys_g)
fib_dirs = []
N_RAYS = 128
golden = math.pi * (3.0 - math.sqrt(5.0))
for i in range(N_RAYS):
    y = 1.0 - (i / float(N_RAYS - 1)) * 2.0
    r = math.sqrt(max(0.0, 1.0 - y * y))
    th = golden * i
    fib_dirs.append(Vector((math.cos(th) * r, math.sin(th) * r, y)).normalized())

exposed_ext = []
sky_leaks = []
for li in lights_info:
    if li["is_ext"]:
        continue
    orig = Vector(li["pos"]) + Vector((0, 0, -0.05))
    ext_hit = None
    sky_hit = False
    for d in fib_dirs:
        loc, norm, fidx, dist = bvh_all.ray_cast(orig, d, 60.0)
        if loc is None:
            sky_hit = True
        else:
            hobj, hmat = all_meta_g[fidx]
            if hobj in ("Ext_Shell", "Ext_Roof") and "Glass" not in hmat and "Trim" not in hmat:
                if ext_hit is None:
                    ext_hit = {"light": li["name"], "hit_obj": hobj, "hit_mat": hmat, "dist": round(dist, 2)}
    if ext_hit:
        exposed_ext.append(ext_hit)
    if sky_hit:
        sky_leaks.append(li["name"])

# Floating islands check on Int_Furnishings (>= 2.5cm from all other geometry)
furn_obj = bpy.data.objects.get("Int_Furnishings")
floating_islands = []
if furn_obj:
    me = furn_obj.data
    mw = furn_obj.matrix_world
    mats = [m.name if m else "<None>" for m in me.materials]
    wverts = [mw @ v.co for v in me.vertices]
    n = len(wverts)
    adj = [[] for _ in range(n)]
    for p in me.polygons:
        vs = list(p.vertices)
        for k in range(len(vs)):
            a, b = vs[k], vs[(k + 1) % len(vs)]
            adj[a].append(b); adj[b].append(a)
    comp = [-1] * n
    cid = 0
    for i in range(n):
        if comp[i] != -1:
            continue
        q = deque([i]); comp[i] = cid
        while q:
            cur = q.popleft()
            for nb in adj[cur]:
                if comp[nb] == -1:
                    comp[nb] = cid; q.append(nb)
        cid += 1
    iverts = [[] for _ in range(cid)]
    imats = [set() for _ in range(cid)]
    for i, w in enumerate(wverts):
        iverts[comp[i]].append(w)
    for p in me.polygons:
        c = comp[p.vertices[0]]
        imats[c].add(mats[p.material_index] if p.material_index < len(mats) else "<None>")
    # Build shell BVH (everything except Int_Furnishings)
    sh_v, sh_p = [], []
    for o in bpy.data.objects:
        if o.type != "MESH" or o.name == "Int_Furnishings":
            continue
        ome = o.data; omw = o.matrix_world
        b = len(sh_v)
        sh_v.extend(omw @ v.co for v in ome.vertices)
        for p in ome.polygons:
            vs = list(p.vertices)
            for k in range(1, len(vs) - 1):
                sh_p.append((b + vs[0], b + vs[k], b + vs[k + 1]))
    bvh_sh = BVHTree.FromPolygons(sh_v, sh_p)
    # Build spatial grid of island AABBs for fast neighbor distance
    aabbs = []
    for c in range(cid):
        vs = iverts[c]
        mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        aabbs.append((mn, mx))
    grid = defaultdict(list)
    CELL = 1.0
    for c, (mn, mx) in enumerate(aabbs):
        for gx in range(int(math.floor(mn.x / CELL)) - 1, int(math.floor(mx.x / CELL)) + 2):
            for gy in range(int(math.floor(mn.y / CELL)) - 1, int(math.floor(mx.y / CELL)) + 2):
                grid[(gx, gy)].append(c)
    for c, (mn, mx) in enumerate(aabbs):
        gx, gy = int(math.floor(0.5 * (mn.x + mx.x) / CELL)), int(math.floor(0.5 * (mn.y + mx.y) / CELL))
        min_d = 1e9
        for c2 in grid[(gx, gy)]:
            if c2 == c:
                continue
            mn2, mx2 = aabbs[c2]
            dx = max(0.0, max(mn.x - mx2.x, mn2.x - mx.x))
            dy = max(0.0, max(mn.y - mx2.y, mn2.y - mx.y))
            dz = max(0.0, max(mn.z - mx2.z, mn2.z - mx.z))
            d = math.sqrt(dx * dx + dy * dy + dz * dz)
            if d < min_d:
                min_d = d
                if min_d < 0.025:
                    break
        if min_d < 0.025:
            continue
        pts = [mn, mx, (mn + mx) * 0.5, Vector((mn.x, mn.y, mx.z)), Vector((mx.x, mx.y, mn.z)), Vector((mn.x, mx.y, mn.z)), Vector((mx.x, mn.y, mx.z))]
        sh_d = 1e9
        for pt in pts:
            loc, _, _, dist = bvh_sh.find_nearest(pt)
            if loc is not None and dist < sh_d:
                sh_d = dist
                if sh_d < 0.025:
                    break
        eff = min(min_d, sh_d)
        if eff >= 0.025:
            u0, v0 = world_to_uv(mn)
            u1, v1 = world_to_uv(mx)
            floating_islands.append({
                "gap_cm": round(eff * 100, 1),
                "u": [round(min(u0, u1), 2), round(max(u0, u1), 2)],
                "v": [round(min(v0, v1), 2), round(max(v0, v1), 2)],
                "z": [round(mn.z, 2), round(mx.z, 2)],
                "mats": sorted(imats[c]),
            })
    floating_islands.sort(key=lambda x: -x["gap_cm"])

# PBR check
pbr = {"total": 0, "pbr_or_textured": 0, "flat": 0, "flat_names": []}
for m in bpy.data.materials:
    pbr["total"] += 1
    if not m.node_tree:
        pbr["flat"] += 1; pbr["flat_names"].append(m.name); continue
    nodes = m.node_tree.nodes
    bsdf = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
    has_tex = any("TEX_" in n.type for n in nodes)
    em_or_glass = any(n.type == "EMISSION" for n in nodes) or (bsdf and (bsdf.inputs["Transmission Weight"].default_value > 0.2 or bsdf.inputs["Emission Strength"].default_value > 0.05 or bsdf.inputs["Metallic"].default_value > 0.7))
    linked = bool(bsdf and (bsdf.inputs["Base Color"].is_linked or bsdf.inputs["Roughness"].is_linked or bsdf.inputs["Normal"].is_linked))
    if has_tex or em_or_glass or linked:
        pbr["pbr_or_textured"] += 1
    else:
        pbr["flat"] += 1; pbr["flat_names"].append(m.name)

report = {
    "asset_id": ASSET_ID,
    "revision": "revision_r02",
    "blend_sha256": actual_sha,
    "sha256_match": actual_sha == EXPECTED_SHA,
    "blender_version": bpy.app.version_string,
    "scene_ok": scenes == [EXPECTED_SCENE],
    "collection_ok": collections == [EXPECTED_COLL],
    "root_empty_ok": root_ok,
    "stray_root_objects": stray_root_objs,
    "unparented_objects": unparented,
    "cameras": cameras,
    "font_objects": font_objs,
    "font_datablocks": font_dbs,
    "external_libraries": ext_libs,
    "unpacked_images": unpacked_imgs,
    "packed_images": packed_imgs,
    "light_count": len(lights_info),
    "bad_visible_lights": bad_lights,
    "bounds_world_m": [[round(all_min.x, 4), round(all_max.x, 4)], [round(all_min.y, 4), round(all_max.y, 4)], [round(all_min.z, 4), round(all_max.z, 4)]],
    "mesh_inventory": mesh_inv,
    "sat_overlaps": sat_counts,
    "sat_samples": sat_samples,
    "sat_seconds": round(time.time() - t_sat, 2),
    "int_protrusions_count": len(int_protrusions),
    "int_protrusions_samples": int_protrusions,
    "ext_glazing_panes_checked": panes_checked,
    "blocked_glazing_count": len(blocked_glazing),
    "blocked_glazing_samples": blocked_glazing[:15],
    "mirrored_panels_checked": panels_checked,
    "mirrored_panels_count": len(mirrored_panels),
    "mirrored_panels_samples": mirrored_panels[:15],
    "exposed_ext_indoors_count": len(exposed_ext),
    "exposed_ext_indoors_samples": exposed_ext[:10],
    "direct_sky_leaks_count": len(sky_leaks),
    "direct_sky_leaks": sky_leaks,
    "floating_furn_islands_25mm_count": len(floating_islands),
    "floating_furn_islands_25mm": floating_islands[:25],
    "pbr_summary": pbr,
    "audit_seconds": round(time.time() - t0, 2),
}

with open(REPORT_PATH, "w") as f:
    json.dump(report, f, indent=2)
print("[DONE] R186 independent audit in", report["audit_seconds"], "s")
print("SUMMARY:", json.dumps({
    "sha256_match": report["sha256_match"],
    "scene_ok": report["scene_ok"],
    "collection_ok": report["collection_ok"],
    "root_empty_ok": report["root_empty_ok"],
    "unpacked_images": len(unpacked_imgs),
    "packed_images": len(packed_imgs),
    "sat_overlaps": sat_counts,
    "int_protrusions": len(int_protrusions),
    "blocked_glazing": len(blocked_glazing),
    "mirrored_panels": len(mirrored_panels),
    "exposed_ext_indoors": len(exposed_ext),
    "sky_leaks": len(sky_leaks),
    "floating_furn_25mm": len(floating_islands),
    "flat_mats": pbr["flat"],
}, indent=2))
