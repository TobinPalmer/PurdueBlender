"""Mirrored-panel audit (review_r02 F01): for every textured panel (Tex_* materials) compute the viewer-facing
normal implied by its UV tangents (right x up) and verify the open room side is that side.
Run: blender --background <blend> --python mirror_audit.py"""
import bpy, json, pathlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT = pathlib.Path(__file__).with_name("mirror_audit.json")
verts, polys, owner = [], [], []
panels = []
for o in bpy.data.objects:
    if o.type != "MESH":
        continue
    me = o.data
    mw = o.matrix_world
    base = len(verts)
    verts.extend(mw @ v.co for v in me.vertices)
    uvl = me.uv_layers.active
    for p in me.polygons:
        polys.append(tuple(base + i for i in p.vertices))
        owner.append((o.name, p.index))
        nm = o.material_slots[p.material_index].name if p.material_index < len(o.material_slots) else ""
        if nm.startswith("Tex_") and uvl is not None and len(p.vertices) >= 3:
            loops = [me.loops[i] for i in p.loop_indices]
            P = [mw @ me.vertices[l.vertex_index].co for l in loops]
            T = [Vector(uvl.data[i].uv) for i in p.loop_indices]
            panels.append((o.name, p.index, nm, P, T, sum(P, Vector()) / len(P)))
bvh = BVHTree.FromPolygons(verts, polys)
res = []
bad = []
for on, pi, nm, P, T, c in panels:
    e1, e2 = P[1] - P[0], P[2] - P[0]
    du1, du2 = T[1] - T[0], T[2] - T[0]
    det = du1.x * du2.y - du1.y * du2.x
    if abs(det) < 1e-9:
        continue
    dPdu = (e1 * du2.y - e2 * du1.y) / det
    dPdv = (e2 * du1.x - e1 * du2.x) / det
    n = dPdu.cross(dPdv)
    if n.length < 1e-9:
        continue
    n.normalize()
    def dist(sign):
        hit = bvh.ray_cast(c + n * sign * 0.012, n * sign, 6.0)
        return hit[3] if hit[0] is not None else 6.0
    dp, dm = dist(+1), dist(-1)
    ok = dp >= dm
    res.append({"obj": on, "poly": pi, "mat": nm, "center": [round(x, 3) for x in c], "front_clear_m": round(dp, 3), "back_clear_m": round(dm, 3), "ok": ok})
    if not ok:
        bad.append(res[-1])
json.dump({"panels_checked": len(res), "mirrored_suspects": len(bad), "suspects": bad, "all": res}, open(OUT, "w"), indent=1)
print("MIRROR_AUDIT panels", len(res), "suspects", len(bad))
for b in bad:
    print("  SUSPECT", b)
