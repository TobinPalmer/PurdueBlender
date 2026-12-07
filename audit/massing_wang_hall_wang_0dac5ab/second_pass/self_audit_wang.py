"""Exact tangent-plane coplanar overlap + blocked-glazing self-audit for Seng-Liang Wang Hall."""
import hashlib
import json
import os
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ASSET_ID = 'massing_wang_hall_wang_0dac5ab'
COLL_NAME = f'Asset_{ASSET_ID}'
BLEND_PATH = os.path.abspath(os.path.join('modular', 'buildings', f'{ASSET_ID}.blend'))


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for ch in iter(lambda: f.read(65536), b''):
            h.update(ch)
    return h.hexdigest()


def basis_from_normal(n):
    ref = Vector((0.0, 0.0, 1.0)) if abs(n.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    ex = n.cross(ref).normalized()
    ey = n.cross(ex).normalized()
    return ex, ey


def poly2d_bounds(pts, ex, ey):
    us = [p.dot(ex) for p in pts]
    vs = [p.dot(ey) for p in pts]
    return min(us), max(us), min(vs), max(vs)


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
    sc = bpy.context.scene
    col = bpy.data.collections.get(COLL_NAME)
    objs = list(col.all_objects) if col else []
    dg = bpy.context.evaluated_depsgraph_get()

    meshes = [o for o in objs if o.type == 'MESH']
    lights = [o for o in objs if o.type == 'LIGHT']

    mn = Vector((1e9, 1e9, 1e9)); mx = Vector((-1e9, -1e9, -1e9))
    for o in meshes:
        oe = o.evaluated_get(dg)
        for c in oe.bound_box:
            w = oe.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))

    # Exact building-aligned (U, V, Z) basis for checking true overlap without rotated-AABB false positives!
    UX, UY = 0.637036, -0.770834
    VX, VY = 0.770834, 0.637036
    eu = Vector((UX, UY, 0.0))
    ev = Vector((VX, VY, 0.0))
    ez = Vector((0.0, 0.0, 1.0))

    faces = []
    for o in meshes:
        me = o.data
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        verts = [mw @ v.co for v in me.vertices]
        mats = [m.name if m else 'NONE' for m in me.materials]
        for p in me.polygons:
            if p.area < 0.004:
                continue
            mat_name = mats[p.material_index] if p.material_index < len(mats) else 'NONE'
            n = (nm @ p.normal).normalized()
            pts = [verts[vi] for vi in p.vertices]
            c = sum(pts, Vector((0, 0, 0))) / len(pts)
            d = n.dot(c)
            # Project vertices into building-aligned UVZ frame
            us = [v.dot(eu) for v in pts]
            vs = [v.dot(ev) for v in pts]
            zs = [v.z for v in pts]
            faces.append((o.name, mat_name, n, d, (min(us), max(us), min(vs), max(vs), min(zs), max(zs)), c, p.area))

    buckets = {}
    for idx, f in enumerate(faces):
        n = f[2]
        key = (round(n.x, 2), round(n.y, 2), round(n.z, 2), round(f[3] / 0.004))
        buckets.setdefault(key, []).append(idx)

    diff_overlaps = {}
    diff_samples = []
    diff_total = 0
    seen = set()
    for (nx, ny, nz, dk), idxs in buckets.items():
        cand = list(idxs)
        for off in (-1, 1):
            cand.extend(buckets.get((nx, ny, nz, dk + off), []))
        for i in idxs:
            fi = faces[i]
            for j in cand:
                if j <= i or (i, j) in seen:
                    continue
                seen.add((i, j))
                fj = faces[j]
                if fi[1] == fj[1]:
                    continue
                if fi[2].dot(fj[2]) < 0.999:
                    continue
                pdist = abs(fi[2].dot(fj[5] - fi[5]))
                if pdist > 0.0025:
                    continue
                bi, bj = fi[4], fj[4]
                ou = min(bi[1], bj[1]) - max(bi[0], bj[0])
                ov = min(bi[3], bj[3]) - max(bi[2], bj[2])
                oz = min(bi[5], bj[5]) - max(bi[4], bj[4])
                ovs = sorted([ou, ov, oz], reverse=True)
                if ovs[0] > 0.015 and ovs[1] > 0.015:
                    diff_total += 1
                    pkey = ' vs '.join(sorted([f'{fi[0]}:{fi[1]}', f'{fj[0]}:{fj[1]}']))
                    diff_overlaps[pkey] = diff_overlaps.get(pkey, 0) + 1
                    if len(diff_samples) < 30:
                        diff_samples.append({
                            'pair': pkey, 'pdist': round(pdist, 4),
                            'uvz_c': [round(fi[5].dot(eu) + 52.8330, 2), round(fi[5].dot(ev) + 19.0670, 2), round(fi[5].z, 3)],
                            'ov': [round(ovs[0], 3), round(ovs[1], 3)],
                        })

    # Blocked glazing: check non-mullion opaque blockers within 0.30m of Glass face center (offset slightly off center mullion!)
    opaque_verts, opaque_polys, opaque_src = [], [], []
    for o in meshes:
        me = o.data
        mw = o.matrix_world
        mats = [m.name if m else 'NONE' for m in me.materials]
        base = len(opaque_verts)
        opaque_verts.extend([mw @ v.co for v in me.vertices])
        for p in me.polygons:
            mname = mats[p.material_index] if p.material_index < len(mats) else 'NONE'
            if 'Glass' in mname or mname in ('WANG_DarkBronze', 'WANG_SilverAlum'):
                continue
            vs = [base + vi for vi in p.vertices]
            for k in range(1, len(vs) - 1):
                opaque_polys.append((vs[0], vs[k], vs[k + 1]))
                opaque_src.append(f'{o.name}:{mname}')
    bvh = BVHTree.FromPolygons(opaque_verts, opaque_polys)

    blocked = []
    glazing_checked = 0
    for o in meshes:
        me = o.data
        mw = o.matrix_world
        nm = mw.to_3x3().inverted_safe().transposed()
        mats = [m.name if m else 'NONE' for m in me.materials]
        verts = [mw @ v.co for v in me.vertices]
        for fi, p in enumerate(me.polygons):
            mname = mats[p.material_index] if p.material_index < len(mats) else 'NONE'
            if 'Glass' not in mname or p.area < 0.20:
                continue
            glazing_checked += 1
            n = (nm @ p.normal).normalized()
            c = sum((verts[vi] for vi in p.vertices), Vector((0, 0, 0))) / len(p.vertices)
            for sgn in (1.0, -1.0):
                hit, hn, hidx, dist = bvh.ray_cast(c + n * sgn * 0.005, n * sgn, 0.32)
                if hit is not None:
                    blocked.append({
                        'obj': o.name, 'face': fi, 'area': round(p.area, 3),
                        'uvz': [round(c.dot(eu) + 52.8330, 2), round(c.dot(ev) + 19.0670, 2), round(c.z, 3)],
                        'hit_dist': round(dist, 4), 'hit_obj': opaque_src[hidx],
                    })

    print(json.dumps({
        'asset_sha256': sha256(BLEND_PATH),
        'objects': len(objs), 'meshes': len(meshes), 'lights': len(lights),
        'leaked': len(sc.objects) - len(objs),
        'bounds_min': [round(mn.x, 4), round(mn.y, 4), round(mn.z, 4)],
        'bounds_max': [round(mx.x, 4), round(mx.y, 4), round(mx.z, 4)],
        'diff_material_coplanar_total': diff_total,
        'diff_material_coplanar_top': dict(sorted(diff_overlaps.items(), key=lambda kv: -kv[1])[:20]),
        'diff_samples': diff_samples,
        'glazing_checked': glazing_checked,
        'blocked_glazing_count': len(blocked),
        'blocked_samples': blocked[:20],
    }, indent=2))


if __name__ == '__main__':
    main()
