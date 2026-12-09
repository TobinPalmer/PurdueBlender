"""Fast UVZ-aligned geometric self-audit for Pi Kappa Phi (massing_pi_kappa_phi_50e4645).

Checks:
1. Export collection, scene name, leaked objects, external image dependencies.
2. Exact world-space bounds (verifying bounds_min.z == 0.0000 and GIS FID 799 footprint).
3. Different-material coplanar polygon overlaps along U, V, and Z axes (tolerance 0.004 m).
4. Exterior window glazing obstruction audit (checks if any opaque wall/partition blocks glass).
"""
import hashlib
import os
import sys
import bpy
from mathutils import Vector

ASSET_ID = 'massing_pi_kappa_phi_50e4645'
COLL_NAME = f'Asset_{ASSET_ID}'
BLEND_PATH = os.path.join('modular', 'buildings', f'{ASSET_ID}.blend')

OX, OY = 301.1946, -89.0919
UX, UY = 0.999953, 0.009645
VX, VY = -0.009645, 0.999953


def world_to_uvz(p):
    dx, dy = p.x - OX, p.y - OY
    return (dx * UX + dy * UY, dx * VX + dy * VY, p.z)


def main():
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(BLEND_PATH))
    h = hashlib.sha256(open(BLEND_PATH, 'rb').read()).hexdigest()
    coll = bpy.data.collections.get(COLL_NAME)
    assert coll is not None, f'Missing collection {COLL_NAME}'

    all_objs = set(bpy.data.objects)
    coll_objs = set(coll.all_objects)
    leaked = all_objs - coll_objs
    ext_imgs = [im.filepath for im in bpy.data.images if not im.packed_file and im.filepath]

    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    uv_mn = [1e9, 1e9, 1e9]
    uv_mx = [-1e9, -1e9, -1e9]

    # Collect axis-aligned planar faces in UVZ space for coplanar overlap audit
    # axes: 0=U, 1=V, 2=Z
    planes = {0: [], 1: [], 2: []}
    glass_boxes = []
    wall_boxes = []
    mesh_count = 0
    light_count = 0
    total_polys = 0

    for ob in coll.all_objects:
        if ob.type == 'LIGHT':
            light_count += 1
            continue
        if ob.type != 'MESH':
            continue
        mesh_count += 1
        me = ob.data
        mw = ob.matrix_world
        mat_name = me.materials[0].name if me.materials and me.materials[0] else 'NONE'
        verts_w = [mw @ v.co for v in me.vertices]
        verts_uv = [world_to_uvz(v) for v in verts_w]
        for vw, vu in zip(verts_w, verts_uv):
            for k in range(3):
                mn[k] = min(mn[k], vw[k]); mx[k] = max(mx[k], vw[k])
                uv_mn[k] = min(uv_mn[k], vu[k]); uv_mx[k] = max(uv_mx[k], vu[k])

        total_polys += len(me.polygons)
        for poly in me.polygons:
            pts = [verts_uv[vi] for vi in poly.vertices]
            us = [p[0] for p in pts]; vs = [p[1] for p in pts]; zs = [p[2] for p in pts]
            u0, u1 = min(us), max(us)
            v0, v1 = min(vs), max(vs)
            z0, z1 = min(zs), max(zs)
            if u1 - u0 < 0.002 and (v1 - v0) > 0.02 and (z1 - z0) > 0.02:
                planes[0].append((0.5 * (u0 + u1), v0, v1, z0, z1, ob.name, mat_name))
            elif v1 - v0 < 0.002 and (u1 - u0) > 0.02 and (z1 - z0) > 0.02:
                planes[1].append((0.5 * (v0 + v1), u0, u1, z0, z1, ob.name, mat_name))
            elif z1 - z0 < 0.002 and (u1 - u0) > 0.02 and (v1 - v0) > 0.02:
                planes[2].append((0.5 * (z0 + z1), u0, u1, v0, v1, ob.name, mat_name))

            if mat_name == 'PKP_Glass':
                if u1 - u0 < 0.02 and (v1 - v0) > 0.25 and (z1 - z0) > 0.25:
                    glass_boxes.append(('U', 0.5 * (u0 + u1), v0, v1, z0, z1))
                elif v1 - v0 < 0.02 and (u1 - u0) > 0.25 and (z1 - z0) > 0.25:
                    glass_boxes.append(('V', 0.5 * (v0 + v1), u0, u1, z0, z1))
            elif ob.name.startswith(('PKP_IntWall', 'PKP_ExtWall')) and mat_name in ('PKP_Plaster', 'PKP_AshlarStone'):
                wall_boxes.append((u0, u1, v0, v1, z0, z1, ob.name))

    # 1. Check different-material coplanar overlaps!
    overlaps = []
    axis_names = {0: 'U', 1: 'V', 2: 'Z'}
    for ax in (0, 1, 2):
        arr = sorted(planes[ax], key=lambda x: x[0])
        n = len(arr)
        for i in range(n):
            c_i, a0_i, a1_i, b0_i, b1_i, ob_i, m_i = arr[i]
            for j in range(i + 1, n):
                c_j, a0_j, a1_j, b0_j, b1_j, ob_j, m_j = arr[j]
                if c_j - c_i > 0.004:
                    break
                if m_i == m_j:
                    continue
                oa = min(a1_i, a1_j) - max(a0_i, a0_j)
                ob_ov = min(b1_i, b1_j) - max(b0_i, b0_j)
                if oa > 0.015 and ob_ov > 0.015:
                    overlaps.append((axis_names[ax], round(c_i, 4), ob_i, m_i, ob_j, m_j, round(oa * ob_ov, 4),
                                     (round(max(a0_i, a0_j), 3), round(min(a1_i, a1_j), 3),
                                      round(max(b0_i, b0_j), 3), round(min(b1_i, b1_j), 3))))

    # 2. Check blocked exterior windows (an interior plaster wall crossing directly behind an exterior glass pane!)
    # Deduplicate glass panes (front/back faces of same glass box)
    dedup_glass = []
    for g in glass_boxes:
        if not any(g[0] == d[0] and abs(g[1] - d[1]) < 0.03 and abs(g[2] - d[2]) < 0.05 and abs(g[4] - d[4]) < 0.05 for d in dedup_glass):
            dedup_glass.append(g)
    blocked = []
    for ax, gc, s0, s1, z0, z1 in dedup_glass:
        # Check interior side 0.15..0.55m inward from glass plane
        for wu0, wu1, wv0, wv1, wz0, wz1, wname in wall_boxes:
            if not wname.startswith('PKP_IntWall'):
                continue
            ov_z = min(z1 - 0.08, wz1) - max(z0 + 0.08, wz0)
            if ov_z < 0.10:
                continue
            if ax == 'U':
                # Wall touching glass plane inward on V span (strictly inside window opening!)
                if (wu1 > gc - 0.55 and wu0 < gc + 0.55) and (wu1 - wu0 > 0.08):
                    ov_s = min(s1 - 0.08, wv1) - max(s0 + 0.08, wv0)
                    if ov_s > 0.05:
                        blocked.append((ax, round(gc, 2), round(s0, 2), round(s1, 2), round(z0, 2), round(z1, 2), wname,
                                        (round(wu0, 2), round(wu1, 2), round(wv0, 2), round(wv1, 2))))
            else:
                if (wv1 > gc - 0.55 and wv0 < gc + 0.55) and (wv1 - wv0 > 0.08):
                    ov_s = min(s1 - 0.08, wu1) - max(s0 + 0.08, wu0)
                    if ov_s > 0.05:
                        blocked.append((ax, round(gc, 2), round(s0, 2), round(s1, 2), round(z0, 2), round(z1, 2), wname,
                                        (round(wu0, 2), round(wu1, 2), round(wv0, 2), round(wv1, 2))))

    print(f'=== SELF AUDIT: {ASSET_ID} ===')
    print(f'SHA256          : {h}')
    print(f'Collection      : {COLL_NAME} | meshes={mesh_count} | lights={light_count} | polys={total_polys}')
    print(f'Leaked objects  : {len(leaked)} | External images: {len(ext_imgs)}')
    print(f'World Bounds    : X=[{mn.x:.3f}, {mx.x:.3f}] Y=[{mn.y:.3f}, {mx.y:.3f}] Z=[{mn.z:.4f}, {mx.z:.3f}]')
    print(f'UVZ Bounds      : U=[{uv_mn[0]:.3f}, {uv_mx[0]:.3f}] V=[{uv_mn[1]:.3f}, {uv_mx[1]:.3f}] Z=[{uv_mn[2]:.4f}, {uv_mx[2]:.3f}]')
    print(f'Diff-Mat Coplanar Overlaps: {len(overlaps)}')
    for ov in overlaps[:30]:
        print('  COPLANAR:', ov)
    print(f'Exterior Glass Panes: {len(dedup_glass)} | Blocked by IntWall: {len(blocked)}')
    for bl in blocked[:20]:
        print('  BLOCKED:', bl)
    if len(overlaps) > 0 or len(blocked) > 0 or len(leaked) > 0 or abs(mn.z) > 0.002:
        sys.exit(2)


if __name__ == '__main__':
    main()
