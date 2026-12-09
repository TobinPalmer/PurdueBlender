import bpy
import math
from collections import deque
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BLEND_PATH = "/Users/tobin/Documents/Code/Blender/PurdueMap/modular/buildings/massing_utility_plant_office_facility_e219ef5.blend"
SW_X, SW_Y = 95.6748, -1064.2407
THETA = math.radians(0.3147)
COS_T, SIN_T = math.cos(THETA), math.sin(THETA)

def world_to_uv(pt):
    dx = pt.x - SW_X
    dy = pt.y - SW_Y
    return dx * COS_T + dy * SIN_T, -dx * SIN_T + dy * COS_T

bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
deps = bpy.context.evaluated_depsgraph_get()

# Build BVH of structural/architectural shell (walls, floors, ceilings, partitions, doors, trim, roofs)
SHELL_OBJS = [
    "UPOF_Exterior_Walls", "UPOF_Exterior_Trim_Frames", "UPOF_Roofs_And_HVAC",
    "UPOF_Structural_Slabs_And_Floors", "UPOF_Interior_Partitions",
    "UPOF_Interior_Perimeter_Drywall", "UPOF_Interior_Doors_And_Trim",
    "UPOF_Interior_Window_Casings", "UPOF_Ceiling_F1", "UPOF_Ceiling_F2",
    "UPOF_Stairwell",
]

# Also check floating islands in Furniture_F1 and Furniture_F2 against BOTH shell AND other islands in same object
all_verts = []
all_polys = []
poly_owner = []  # (obj_name, island_id)

obj_islands = {}  # obj_name -> list of (island_id, verts_world, mats, bbox)

for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    me = o.data
    mw = o.matrix_world
    mats = [m.name if m else "<None>" for m in me.materials]
    wverts = [mw @ v.co for v in me.vertices]
    if o.name in ("UPOF_Furniture_F1", "UPOF_Furniture_F2"):
        # Find connected components (by shared vertices)
        n = len(wverts)
        adj = [[] for _ in range(n)]
        for p in me.polygons:
            vs = list(p.vertices)
            for k in range(len(vs)):
                a, b = vs[k], vs[(k + 1) % len(vs)]
                adj[a].append(b)
                adj[b].append(a)
        comp_id = [-1] * n
        cid = 0
        for i in range(n):
            if comp_id[i] != -1:
                continue
            q = deque([i])
            comp_id[i] = cid
            while q:
                cur = q.popleft()
                for nb in adj[cur]:
                    if comp_id[nb] == -1:
                        comp_id[nb] = cid
                        q.append(nb)
            cid += 1
        # Collect per-island data
        isl_verts = [[] for _ in range(cid)]
        isl_mats = [set() for _ in range(cid)]
        base = len(all_verts)
        all_verts.extend(wverts)
        for i, v in enumerate(wverts):
            isl_verts[comp_id[i]].append(v)
        for p in me.polygons:
            c = comp_id[p.vertices[0]]
            mname = mats[p.material_index] if p.material_index < len(mats) else "<None>"
            isl_mats[c].add(mname)
            # triangulate fan
            vs = list(p.vertices)
            for k in range(1, len(vs) - 1):
                all_polys.append((base + vs[0], base + vs[k], base + vs[k + 1]))
                poly_owner.append((o.name, c))
        obj_islands[o.name] = []
        for c in range(cid):
            vs = isl_verts[c]
            mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
            mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
            obj_islands[o.name].append((c, vs, sorted(isl_mats[c]), mn, mx))
    elif o.name in SHELL_OBJS:
        base = len(all_verts)
        all_verts.extend(wverts)
        for p in me.polygons:
            vs = list(p.vertices)
            for k in range(1, len(vs) - 1):
                all_polys.append((base + vs[0], base + vs[k], base + vs[k + 1]))
                poly_owner.append((o.name, -1))

# For each furniture island, find nearest point on ANY OTHER geometry (different island or shell)
# To do this cleanly without self-hit, build a BVH per furniture object? Even simpler:
# Test 6 axial rays + nearest-point? Actually build BVH of shell + check pairwise AABB distance to other islands in same object!
bvh_shell = BVHTree.FromPolygons(
    all_verts,
    [p for p, ow in zip(all_polys, poly_owner) if ow[1] == -1],
)

def aabb_dist(mn1, mx1, mn2, mx2):
    dx = max(0.0, max(mn1.x - mx2.x, mn2.x - mx1.x))
    dy = max(0.0, max(mn1.y - mx2.y, mn2.y - mx1.y))
    dz = max(0.0, max(mn1.z - mx2.z, mn2.z - mx1.z))
    return math.sqrt(dx * dx + dy * dy + dz * dz)

floating = []
for oname, isls in obj_islands.items():
    for idx, (c, vs, ms, mn, mx) in enumerate(isls):
        # First check min AABB distance to any OTHER island in same object
        min_d = 1e9
        for jdx, (c2, _, _, mn2, mx2) in enumerate(isls):
            if jdx == idx:
                continue
            d = aabb_dist(mn, mx, mn2, mx2)
            if d < min_d:
                min_d = d
                if min_d < 0.015:
                    break
        if min_d < 0.015:
            continue
        # Check distance to shell using vertices + bbox corners/face-centers
        pts = vs if len(vs) <= 32 else [
            mn, mx, (mn + mx) * 0.5,
            Vector((mn.x, mn.y, mx.z)), Vector((mx.x, mx.y, mn.z)),
            Vector((mn.x, mx.y, mn.z)), Vector((mx.x, mn.y, mx.z)),
            Vector((mn.x, mx.y, mx.z)), Vector((mx.x, mn.y, mn.z)),
        ]
        shell_d = 1e9
        for pt in pts:
            loc, norm, fidx, dist = bvh_shell.find_nearest(pt)
            if loc is not None and dist < shell_d:
                shell_d = dist
                if shell_d < 0.015:
                    break
        eff_d = min(min_d, shell_d)
        if eff_d >= 0.018:  # >= 1.8 cm gap to EVERYTHING!
            u0, v0 = world_to_uv(mn)
            u1, v1 = world_to_uv(mx)
            floating.append((eff_d, oname, c, ms, [round(u0,3), round(u1,3)], [round(v0,3), round(v1,3)], [round(mn.z,3), round(mx.z,3)]))

floating.sort(reverse=True)
print(f"FLOATING ISLANDS (>= 1.8cm gap to all other geometry): {len(floating)}")
for eff_d, oname, c, ms, ur, vr, zr in floating[:40]:
    print(f"  gap={eff_d*100:.1f}cm | {oname}#{c} | u={ur} v={vr} z={zr} | mats={ms}")
