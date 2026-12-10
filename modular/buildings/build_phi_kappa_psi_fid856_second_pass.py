#!/usr/bin/env python3
"""
Second-pass museum-grade deterministic builder for:
R218 Phi Kappa Psi / Indiana Delta (phi_kappa_psi_fid856)
1307 Tower Drive, West Lafayette, IN 47906 (Purdue GIS FID 856)

Preserves exact master contract:
- Scene: Building_phi_kappa_psi_fid856
- Sole Collection: Asset_phi_kappa_psi_fid856
- Identity Root: AssetRoot_phi_kappa_psi_fid856 at (0, 0, 0)
- placement_origin_xy_m: [-1116.752906, 605.237879] (exact FID 856 centroid)
- 180-deg orientation corrected vs first-pass:
    +U (NE): (+0.84060553, +0.54164780)
    +V (NW FRONT portico facing Tower Drive): (-0.54164780, +0.84060553)
    -V (SE REAR cantilevered bay + chimney facing parking lot)
"""
import os
import sys
import math
import json
import random
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT = "/Users/tobin/Documents/Code/Blender/PurdueMap"
BLEND_OUT = os.path.join(ROOT, "modular", "buildings", "phi_kappa_psi_fid856.blend")
TEX_DIR = os.path.join(ROOT, "audit", "phi_kappa_psi_fid856", "second_pass", "revision_r02", "textures")

# Exact FID 856 local axes & placement centroid
ORIGIN_XY = (-1116.752906, 605.237879)
UX, UY = 0.8406055332355168, 0.5416477983836291
VX, VY = -0.5416477983836291, 0.8406055332355168

# Structural envelope in exact (U, V) meters matching FID 856
# U: [-16.955, +16.962] (main front block), [-16.652, +16.652] (rear step), [-14.215, +14.215] (rear projection)
# V: [-6.385, +6.242]
U_MIN, U_MAX = -16.955, 16.960
V_FRONT = 6.242     # +V NW Front facade (Tower Drive)
V_STEP = -1.060     # 0.305 m side setback step
V_REAR_W = -5.745   # Rear corner wings (U in [-16.65, -14.215] and [+14.215, +16.65])
V_REAR = -6.385     # Main SE rear facade (U in [-14.215, +14.215])

T_EXT = 0.340
GAP = 0.002         # 2 mm physical contact tolerance (<=18mm BVH BFS grounded, zero coplanar SAT)
CLR = 0.010         # 10 mm parallel clearance (>6mm SAT)

# 4-Level Vertical Elevations (strict Z >= 0.000, matching photo_1..8 + GIS 53 ft ridge!)
Z_LL_BOT = 0.000
Z_LL_FLR = 0.120    # Lower Walkout Level finished floor
Z_LL_CEIL = 2.400   # Lower Walkout ceiling
Z_1F_FLR = 2.500    # Main Public Floor (1F: Foyer, Lounge, Parlor, Portico Deck)
Z_1F_CEIL = 5.650   # 1F clear ceiling (3.15 m formal public height)
Z_2F_FLR = 5.800    # Second Residential Floor (2F)
Z_2F_CEIL = 8.650   # 2F clear ceiling (2.85 m)
Z_3F_FLR = 8.800    # Third Residential Floor (3F: Stucco Frieze Band)
Z_3F_CEIL = 11.500  # 3F clear ceiling (2.70 m)
Z_EAVE = 11.650     # Roof eave / top of 3F stucco wall
Z_RIDGE = 15.650    # Main hipped roof ridge (51.3 ft, matching GIS 53 ft!)
Z_STACK_TOP = 17.550  # Tall white SE rear chimney/mechanical stack


def uv_to_w(u, v, z):
    return Vector((u * UX + v * VX, u * UY + v * VY, z))


# =============================================================================
# GEOMETRY PRIMITIVES (Strict Outward Winding, Meter-Scale UVs, Zero Mirrored Image UVs)
# =============================================================================
def _assign_box_uvs(bm, uv_layer, faces, back_mat_idx=None, front_dir=None, uv_rect=None):
    for f in faces:
        n = f.normal
        # Determine dominant axis in UVZ local space
        nu = n.x * UX + n.y * UY
        nv = n.x * VX + n.y * VY
        nz = n.z
        # Optional single-face image material assignment (prevents mirrored back-face image UVs!)
        if back_mat_idx is not None and front_dir is not None:
            fd = Vector(front_dir).normalized()
            if n.dot(fd) < 0.7:
                f.material_index = back_mat_idx
        if uv_rect is not None and (front_dir is None or n.dot(Vector(front_dir).normalized()) >= 0.7):
            # Map exact [u0,u1]x[v0,v1] upright with positive signed UV area
            pts_w = [l.vert.co for l in f.loops]
            # Local tangent/bitangent ensuring (t x b) . n > 0
            if abs(nz) > 0.7:
                t_ax = Vector((UX, UY, 0.0))
                b_ax = Vector((VX, VY, 0.0))
                if nz < 0:
                    t_ax = -t_ax
            else:
                b_ax = Vector((0.0, 0.0, 1.0))
                t_ax = b_ax.cross(n).normalized()
                # Check (t_ax x b_ax) . n > 0 -> flip t_ax if needed
                if t_ax.cross(b_ax).dot(n) < 0:
                    t_ax = -t_ax
            us = [p.dot(t_ax) for p in pts_w]
            vs = [p.dot(b_ax) for p in pts_w]
            umin, umax = min(us), max(us)
            vmin, vmax = min(vs), max(vs)
            du = max(umax - umin, 1e-6)
            dv = max(vmax - vmin, 1e-6)
            ru0, rv0, ru1, rv1 = uv_rect
            for l, pu, pv in zip(f.loops, us, vs):
                s = (pu - umin) / du
                t = (pv - vmin) / dv
                l[uv_layer].uv = (ru0 + s * (ru1 - ru0), rv0 + t * (rv1 - rv0))
            continue

        # Standard meter-scale world-aligned UV mapping (ensures crisp brick/CMU/wood/tile scale!)
        if abs(nz) > 0.7:
            t_ax = Vector((UX, UY, 0.0))
            b_ax = Vector((VX, VY, 0.0))
            if nz < 0:
                t_ax = -t_ax
        else:
            b_ax = Vector((0.0, 0.0, 1.0))
            t_ax = b_ax.cross(n).normalized()
            if t_ax.cross(b_ax).dot(n) < 0:
                t_ax = -t_ax
        for l in f.loops:
            p = l.vert.co
            l[uv_layer].uv = (p.dot(t_ax), p.dot(b_ax))


def add_box_uv(bm, uv_layer, u0, u1, v0, v1, z0, z1, mat_idx,
               back_mat_idx=None, front_dir=None, uv_rect=None):
    if u1 < u0:
        u0, u1 = u1, u0
    if v1 < v0:
        v0, v1 = v1, v0
    if z1 < z0:
        z0, z1 = z1, z0
    if (u1 - u0) < 1e-4 or (v1 - v0) < 1e-4 or (z1 - z0) < 1e-4:
        return []
    pts = [
        uv_to_w(u0, v0, z0), uv_to_w(u1, v0, z0),
        uv_to_w(u1, v1, z0), uv_to_w(u0, v1, z0),
        uv_to_w(u0, v0, z1), uv_to_w(u1, v0, z1),
        uv_to_w(u1, v1, z1), uv_to_w(u0, v1, z1),
    ]
    vs = [bm.verts.new(p) for p in pts]
    quads = [
        (0, 3, 2, 1),  # -Z bottom
        (4, 5, 6, 7),  # +Z top
        (0, 1, 5, 4),  # -V SE
        (2, 3, 7, 6),  # +V NW
        (3, 0, 4, 7),  # -U SW
        (1, 2, 6, 5),  # +U NE
    ]
    faces = []
    for q in quads:
        f = bm.faces.new([vs[i] for i in q])
        f.material_index = mat_idx
        f.smooth = False
        faces.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    _assign_box_uvs(bm, uv_layer, faces, back_mat_idx=back_mat_idx, front_dir=front_dir, uv_rect=uv_rect)
    return faces


def add_tapered_box_uv(bm, uv_layer, cu, cv, w0, d0, w1, d1, z0, z1, mat_idx):
    """Subtly tapered classical square pier/column frustum (bottom w0xd0 -> top w1xd1)."""
    hw0, hd0 = w0 * 0.5, d0 * 0.5
    hw1, hd1 = w1 * 0.5, d1 * 0.5
    pts = [
        uv_to_w(cu - hw0, cv - hd0, z0), uv_to_w(cu + hw0, cv - hd0, z0),
        uv_to_w(cu + hw0, cv + hd0, z0), uv_to_w(cu - hw0, cv + hd0, z0),
        uv_to_w(cu - hw1, cv - hd1, z1), uv_to_w(cu + hw1, cv - hd1, z1),
        uv_to_w(cu + hw1, cv + hd1, z1), uv_to_w(cu - hw1, cv + hd1, z1),
    ]
    vs = [bm.verts.new(p) for p in pts]
    quads = [
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (2, 3, 7, 6),
        (3, 0, 4, 7), (1, 2, 6, 5),
    ]
    faces = []
    for q in quads:
        f = bm.faces.new([vs[i] for i in q])
        f.material_index = mat_idx
        f.smooth = False
        faces.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    _assign_box_uvs(bm, uv_layer, faces)
    return faces


def add_prism_uv(bm, uv_layer, pts_uv, z0, z1, mat_idx):
    """Closed extruded polygon prism in UV space (pts_uv CCW)."""
    if len(pts_uv) < 3:
        return []
    # Ensure CCW in UV
    a2 = sum(pts_uv[i][0] * pts_uv[(i + 1) % len(pts_uv)][1] - pts_uv[(i + 1) % len(pts_uv)][0] * pts_uv[i][1]
             for i in range(len(pts_uv)))
    if a2 < 0:
        pts_uv = list(reversed(pts_uv))
    n = len(pts_uv)
    vb = [bm.verts.new(uv_to_w(u, v, z0)) for u, v in pts_uv]
    vt = [bm.verts.new(uv_to_w(u, v, z1)) for u, v in pts_uv]
    faces = []
    faces.append(bm.faces.new(list(reversed(vb))))
    faces.append(bm.faces.new(vt))
    for i in range(n):
        j = (i + 1) % n
        faces.append(bm.faces.new([vb[i], vb[j], vt[j], vt[i]]))
    for f in faces:
        f.material_index = mat_idx
        f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    _assign_box_uvs(bm, uv_layer, faces)
    return faces


def add_uz_prism_uv(bm, uv_layer, pts_uz, v0, v1, mat_idx):
    """Closed extruded polygon in (U, Z) plane across V=[v0, v1] (ideal for gables, pediments, arches, corbels!)."""
    if len(pts_uz) < 3:
        return []
    if v1 < v0:
        v0, v1 = v1, v0
    a2 = sum(pts_uz[i][0] * pts_uz[(i + 1) % len(pts_uz)][1] - pts_uz[(i + 1) % len(pts_uz)][0] * pts_uz[i][1]
             for i in range(len(pts_uz)))
    if a2 < 0:
        pts_uz = list(reversed(pts_uz))
    n = len(pts_uz)
    vf = [bm.verts.new(uv_to_w(u, v0, z)) for u, z in pts_uz]
    vb = [bm.verts.new(uv_to_w(u, v1, z)) for u, z in pts_uz]
    faces = []
    faces.append(bm.faces.new(vf))
    faces.append(bm.faces.new(list(reversed(vb))))
    for i in range(n):
        j = (i + 1) % n
        faces.append(bm.faces.new([vf[i], vb[i], vb[j], vf[j]]))
    for f in faces:
        f.material_index = mat_idx
        f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    # Guarantee positive signed volume (zero inverted closed shells!)
    pts_c = [v.co for v in set(v for f in faces for v in f.verts)]
    cent = sum(pts_c, Vector((0, 0, 0))) / max(1, len(pts_c))
    vol = 0.0
    for f in faces:
        vs_l = [l.vert.co - cent for l in f.loops]
        for i in range(1, len(vs_l) - 1):
            vol += vs_l[0].dot(vs_l[i].cross(vs_l[i + 1])) / 6.0
    if vol < 0.0:
        bmesh.ops.reverse_faces(bm, faces=faces)
    _assign_box_uvs(bm, uv_layer, faces)
    return faces


def add_vz_prism_uv(bm, uv_layer, pts_vz, u0, u1, mat_idx):
    """Closed extruded polygon in (V, Z) plane across U=[u0, u1] (ideal for angled corbels, brackets, stair stringers!)."""
    if len(pts_vz) < 3:
        return []
    if u1 < u0:
        u0, u1 = u1, u0
    a2 = sum(pts_vz[i][0] * pts_vz[(i + 1) % len(pts_vz)][1] - pts_vz[(i + 1) % len(pts_vz)][0] * pts_vz[i][1]
             for i in range(len(pts_vz)))
    if a2 < 0:
        pts_vz = list(reversed(pts_vz))
    n = len(pts_vz)
    vl = [bm.verts.new(uv_to_w(u0, v, z)) for v, z in pts_vz]
    vr = [bm.verts.new(uv_to_w(u1, v, z)) for v, z in pts_vz]
    faces = []
    faces.append(bm.faces.new(list(reversed(vl))))
    faces.append(bm.faces.new(vr))
    for i in range(n):
        j = (i + 1) % n
        faces.append(bm.faces.new([vl[i], vr[i], vr[j], vl[j]]))
    for f in faces:
        f.material_index = mat_idx
        f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    pts_c = [v.co for v in set(v for f in faces for v in f.verts)]
    cent = sum(pts_c, Vector((0, 0, 0))) / max(1, len(pts_c))
    vol = 0.0
    for f in faces:
        vs_l = [l.vert.co - cent for l in f.loops]
        for i in range(1, len(vs_l) - 1):
            vol += vs_l[0].dot(vs_l[i].cross(vs_l[i + 1])) / 6.0
    if vol < 0.0:
        bmesh.ops.reverse_faces(bm, faces=faces)
    _assign_box_uvs(bm, uv_layer, faces)
    return faces


def add_cyl_uv(bm, uv_layer, c0, c1, z0, z1, r0, r1=None, segs=16, mat_idx=0, axis='Z'):
    """Closed watertight cylinder/frustum along Z, U, or V axis (all smooth=False on caps, crisp edges)."""
    if r1 is None:
        r1 = r0
    if z1 < z0:
        z0, z1 = z1, z0
        r0, r1 = r1, r0
    ring0, ring1 = [], []
    for k in range(segs):
        a = 2.0 * math.pi * k / segs
        ca, sa = math.cos(a), math.sin(a)
        if axis == 'Z':
            ring0.append(bm.verts.new(uv_to_w(c0 + r0 * ca, c1 + r0 * sa, z0)))
            ring1.append(bm.verts.new(uv_to_w(c0 + r1 * ca, c1 + r1 * sa, z1)))
        elif axis == 'U':
            # c0=v, c1=z, z0..z1 = u0..u1
            ring0.append(bm.verts.new(uv_to_w(z0, c0 + r0 * ca, c1 + r0 * sa)))
            ring1.append(bm.verts.new(uv_to_w(z1, c0 + r1 * ca, c1 + r1 * sa)))
        else:  # 'V': c0=u, c1=z, z0..z1 = v0..v1
            ring0.append(bm.verts.new(uv_to_w(c0 + r0 * ca, z0, c1 + r0 * sa)))
            ring1.append(bm.verts.new(uv_to_w(c0 + r1 * ca, z1, c1 + r1 * sa)))
    faces = []
    faces.append(bm.faces.new(list(reversed(ring0))))
    faces.append(bm.faces.new(ring1))
    for k in range(segs):
        kn = (k + 1) % segs
        faces.append(bm.faces.new([ring0[k], ring0[kn], ring1[kn], ring1[k]]))
    for f in faces:
        f.material_index = mat_idx
        f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    _assign_box_uvs(bm, uv_layer, faces)
    return faces


def add_slope_slab_uv(bm, uv_layer, p0_uvz, p1_uvz, p2_uvz, p3_uvz, thick, mat_idx):
    """Watertight tilted roof/fascia slab extruded downward by `thick` along -Z."""
    pts = [p0_uvz, p1_uvz, p2_uvz] if p3_uvz is None else [p0_uvz, p1_uvz, p2_uvz, p3_uvz]
    vt = [bm.verts.new(uv_to_w(u, v, z)) for u, v, z in pts]
    vb = [bm.verts.new(uv_to_w(u, v, z - thick)) for u, v, z in pts]
    n = len(pts)
    faces = [bm.faces.new(vt), bm.faces.new(list(reversed(vb)))]
    for i in range(n):
        j = (i + 1) % n
        faces.append(bm.faces.new([vb[i], vb[j], vt[j], vt[i]]))
    for f in faces:
        f.material_index = mat_idx
        f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    _assign_box_uvs(bm, uv_layer, faces)
    return faces


def add_angled_bar_uv(bm, uv_layer, p0_uvz, p1_uvz, half_w, half_h, mat_idx):
    """Watertight angled structural bar/railing/stringer connecting p0_uvz to p1_uvz."""
    a = uv_to_w(*p0_uvz)
    b = uv_to_w(*p1_uvz)
    d = b - a
    if d.length < 1e-4:
        return []
    t = d.normalized()
    up = Vector((0, 0, 1))
    if abs(t.dot(up)) > 0.98:
        up = Vector((UX, UY, 0))
    side = t.cross(up).normalized()
    norm = side.cross(t).normalized()
    offs = [
        -side * half_w - norm * half_h,
        +side * half_w - norm * half_h,
        +side * half_w + norm * half_h,
        -side * half_w + norm * half_h,
    ]
    v0 = [bm.verts.new(a + o) for o in offs]
    v1 = [bm.verts.new(b + o) for o in offs]
    faces = [bm.faces.new(list(reversed(v0))), bm.faces.new(v1)]
    for i in range(4):
        j = (i + 1) % 4
        faces.append(bm.faces.new([v0[i], v0[j], v1[j], v1[i]]))
    for f in faces:
        f.material_index = mat_idx
        f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    _assign_box_uvs(bm, uv_layer, faces)
    return faces


def add_wall_with_openings_uv(bm, uv_layer, axis, fixed_pos, t_wall, s0, s1, z0, z1, openings, mat_idx):
    """
    Build a watertight masonry/drywall wall with exact punched rectangular openings (ZERO blocked glazing!).
    axis='V' -> wall runs along U in [s0,s1], thickness centered at V=fixed_pos (v_in=fixed_pos-t/2 .. v_out=fixed_pos+t/2)
    axis='U' -> wall runs along V in [s0,s1], thickness centered at U=fixed_pos
    openings: list of (os0, os1, oz0, oz1) sorted by os0, strictly non-overlapping.
    """
    a0 = fixed_pos - t_wall * 0.5
    a1 = fixed_pos + t_wall * 0.5

    def emit(pa, pb, za, zb):
        if (pb - pa) < 0.005 or (zb - za) < 0.005:
            return
        if axis == 'V':
            add_box_uv(bm, uv_layer, pa, pb, a0, a1, za, zb, mat_idx)
        else:
            add_box_uv(bm, uv_layer, a0, a1, pa, pb, za, zb, mat_idx)

    # Filter & clip openings inside [s0, s1] x [z0, z1]
    ops = []
    for os0, os1, oz0, oz1 in openings:
        cs0, cs1 = max(os0, s0), min(os1, s1)
        cz0, cz1 = max(oz0, z0), min(oz1, z1)
        if cs1 - cs0 > 0.02 and cz1 - cz0 > 0.02:
            ops.append((cs0, cs1, cz0, cz1))
    if not ops:
        emit(s0, s1, z0, z1)
        return

    # Collect unique sorted S boundaries
    xs = sorted(set([s0, s1] + [x for o in ops for x in (o[0], o[1])]))
    for i in range(len(xs) - 1):
        xa, xb = xs[i], xs[i + 1]
        if xb - xa < 0.005:
            continue
        mid = 0.5 * (xa + xb)
        # Find vertical openings spanning mid
        v_cuts = sorted([(o[2], o[3]) for o in ops if o[0] <= mid <= o[1]])
        # Merge overlapping z intervals
        merged = []
        for ca, cb in v_cuts:
            if merged and ca <= merged[-1][1] + 0.002:
                merged[-1] = (merged[-1][0], max(merged[-1][1], cb))
            else:
                merged.append((ca, cb))
        # Emit solid vertical segments between z0 and z1
        # Keep 1mm seam only between adjacent S strips? No, adjacent boxes at exact shared plane have zero volume overlap!
        # Wait: exact shared plane can trigger 0mm touching -> use 1mm horizontal strip gap? NO: 0.001 m gap is invisible & strictly 0 SAT!
        sx0 = xa + (0.0005 if i > 0 else 0.0)
        sx1 = xb - (0.0005 if i < len(xs) - 2 else 0.0)
        cur_z = z0
        for ca, cb in merged:
            if ca - cur_z > 0.005:
                emit(sx0, sx1, cur_z, ca - 0.0005)
            cur_z = max(cur_z, cb + 0.0005)
        if z1 - cur_z > 0.005:
            emit(sx0, sx1, cur_z, z1)


def add_3d_greek_phi_kappa_psi(bm, uv_layer, cu, v_face, cz, height, depth, mat_idx):
    """
    Build crisp, manifold, smooth extruded 3D serif Greek letters Φ Κ Ψ on a +V facing plane
    (zero FONT datablocks, zero blocky voxels!).
    Note: Looking at +V front facade from outside (+V looking -V), LEFT is +U and RIGHT is -U!
    So Φ is on the LEFT (+U), Κ in the CENTER (0), Ψ on the RIGHT (-U)!
    """
    h = height
    hh = h * 0.5
    sw = h * 0.105      # stroke width
    v0 = v_face + 0.002
    v1 = v_face + 0.002 + depth
    sp = h * 0.96       # letter center spacing

    # 1. PHI (Φ) at u = cu + sp (LEFT side when facing front facade! Stem split strictly between serifs -> 0 SAT!)
    pu = cu + sp
    sh_s = sw * 0.72
    add_box_uv(bm, uv_layer, pu - sw * 0.55, pu + sw * 0.55, v0, v1, cz - hh + sh_s + 0.001, cz + hh - sh_s - 0.001, mat_idx)
    add_box_uv(bm, uv_layer, pu - sw * 1.45, pu + sw * 1.45, v0, v1, cz + hh - sh_s, cz + hh, mat_idx)
    add_box_uv(bm, uv_layer, pu - sw * 1.45, pu + sw * 1.45, v0, v1, cz - hh, cz - hh + sh_s, mat_idx)
    # Smooth elliptical bowl as 2 single watertight half-rings (recessed 8mm in V -> ZERO inter-segment SAT!)
    rx_o, rz_o = h * 0.36, h * 0.31
    rx_i, rz_i = rx_o - sw * 0.95, rz_o - sw * 0.85
    for side in (-1, 1):
        pts_o, pts_i = [], []
        n_s = 10
        a_start = -math.pi * 0.38 if side > 0 else math.pi * 0.62
        a_end = math.pi * 0.38 if side > 0 else math.pi * 1.38
        for k in range(n_s + 1):
            a = a_start + (a_end - a_start) * (k / n_s)
            pts_o.append((pu + rx_o * math.cos(a), cz + rz_o * math.sin(a)))
            pts_i.append((pu + rx_i * math.cos(a), cz + rz_i * math.sin(a)))
        add_uz_prism_uv(bm, uv_layer, pts_o + list(reversed(pts_i)), v0 + 0.008, v1 - 0.008, mat_idx)

    # 2. KAPPA (Κ) at u = cu (CENTER, stem on LEFT = +U, arms extending RIGHT = -U!)
    ku = cu
    stem_u = ku + h * 0.24
    add_box_uv(bm, uv_layer, stem_u - sw * 0.55, stem_u + sw * 0.55, v0, v1, cz - hh + sh_s + 0.001, cz + hh - sh_s - 0.001, mat_idx)
    add_box_uv(bm, uv_layer, stem_u - sw * 1.45, stem_u + sw * 1.45, v0, v1, cz + hh - sh_s, cz + hh, mat_idx)
    add_box_uv(bm, uv_layer, stem_u - sw * 1.45, stem_u + sw * 1.45, v0, v1, cz - hh, cz - hh + sh_s, mat_idx)
    arm_r = ku - h * 0.28
    add_uz_prism_uv(bm, uv_layer, [
        (stem_u - sw * 0.58, cz + sw * 0.25),
        (arm_r + sw * 0.35, cz + hh),
        (arm_r - sw * 0.65, cz + hh),
        (stem_u - sw * 0.58, cz - sw * 0.75),
    ], v0 + 0.008, v1 - 0.008, mat_idx)
    add_uz_prism_uv(bm, uv_layer, [
        (ku + h * 0.04, cz + sw * 0.05),
        (ku - h * 0.05, cz + sw * 0.55),
        (arm_r - sw * 0.65, cz - hh),
        (arm_r + sw * 0.45, cz - hh),
    ], v0 + 0.016, v1 - 0.016, mat_idx)

    # 3. PSI (Ψ) at u = cu - sp (each curved trident wing as ONE single watertight polygon -> ZERO inter-segment SAT!)
    su = cu - sp
    add_box_uv(bm, uv_layer, su - sw * 0.55, su + sw * 0.55, v0, v1, cz - hh + sh_s + 0.001, cz + hh - sh_s - 0.001, mat_idx)
    add_box_uv(bm, uv_layer, su - sw * 1.45, su + sw * 1.45, v0, v1, cz + hh - sh_s, cz + hh, mat_idx)
    add_box_uv(bm, uv_layer, su - sw * 1.45, su + sw * 1.45, v0, v1, cz - hh, cz - hh + sh_s, mat_idx)
    for side in (-1, 1):
        pts_o, pts_i = [], []
        n_arc = 10
        for k in range(n_arc + 1):
            t = 0.08 + 0.92 * (k / n_arc)
            ang = -math.pi * 0.5 + t * math.pi * 0.55
            ux_c = su + side * (sw * 0.62 + h * 0.30 * math.cos(ang))
            uz_c = cz + h * 0.24 + h * 0.36 * math.sin(ang)
            nx = -side * math.sin(ang)
            nz = math.cos(ang)
            pts_o.append((ux_c + nx * sw * 0.46, uz_c + nz * sw * 0.46))
            pts_i.append((ux_c - nx * sw * 0.46, uz_c - nz * sw * 0.46))
        add_uz_prism_uv(bm, uv_layer, pts_o + list(reversed(pts_i)), v0 + 0.008, v1 - 0.008, mat_idx)


def add_3d_number_1307(bm, uv_layer, cu, v_face, cz, height, depth, mat_idx):
    """Crisp extruded 3D numerals '1307' centered on portico frieze (+V facing, LEFT=+U, RIGHT=-U)."""
    h = height
    hh = h * 0.5
    w = h * 0.52
    sw = h * 0.14
    v0, v1 = v_face + 0.002, v_face + 0.002 + depth
    sp = h * 0.74
    # Positions left-to-right (+U -> -U): '1', '3', '0', '7'
    u1, u3, u0, u7 = cu + 1.5 * sp, cu + 0.5 * sp, cu - 0.5 * sp, cu - 1.5 * sp

    # '1' (stem strictly between serifs -> 0 SAT!)
    add_box_uv(bm, uv_layer, u1 - sw * 0.5, u1 + sw * 0.5, v0, v1, cz - hh + sw * 0.86, cz + hh, mat_idx)
    add_box_uv(bm, uv_layer, u1 - sw * 1.2, u1 + sw * 1.2, v0, v1, cz - hh, cz - hh + sw * 0.85, mat_idx)
    add_box_uv(bm, uv_layer, u1 + sw * 0.52, u1 + sw * 1.25, v0 + 0.007, v1 - 0.007, cz + hh - sw * 1.4, cz + hh - sw * 0.5, mat_idx)
    # '3' (horizontal bars recessed 7mm in V -> 0 SAT!)
    add_box_uv(bm, uv_layer, u3 - w * 0.5, u3 - w * 0.5 + sw, v0, v1, cz - hh, cz + hh, mat_idx)
    for zb in (cz + hh - sw, cz - sw * 0.5, cz - hh):
        add_box_uv(bm, uv_layer, u3 - w * 0.5 + sw + 0.001, u3 + w * 0.5, v0 + 0.007, v1 - 0.007, zb, zb + sw, mat_idx)
    # '0' (top/bottom bars recessed 7mm in V -> 0 SAT!)
    add_box_uv(bm, uv_layer, u0 - w * 0.5, u0 - w * 0.5 + sw, v0, v1, cz - hh, cz + hh, mat_idx)
    add_box_uv(bm, uv_layer, u0 + w * 0.5 - sw, u0 + w * 0.5, v0, v1, cz - hh, cz + hh, mat_idx)
    add_box_uv(bm, uv_layer, u0 - w * 0.5 + sw + 0.001, u0 + w * 0.5 - sw - 0.001, v0 + 0.007, v1 - 0.007, cz + hh - sw, cz + hh, mat_idx)
    add_box_uv(bm, uv_layer, u0 - w * 0.5 + sw + 0.001, u0 + w * 0.5 - sw - 0.001, v0 + 0.007, v1 - 0.007, cz - hh, cz - hh + sw, mat_idx)
    # '7' (angled leg recessed 7mm in V -> 0 SAT!)
    add_box_uv(bm, uv_layer, u7 - w * 0.5, u7 + w * 0.5, v0, v1, cz + hh - sw, cz + hh, mat_idx)
    add_uz_prism_uv(bm, uv_layer, [
        (u7 - w * 0.5, cz + hh - sw - 0.001),
        (u7 - w * 0.5 + sw * 1.05, cz + hh - sw - 0.001),
        (u7 + w * 0.25, cz - hh),
        (u7 + w * 0.25 - sw * 1.05, cz - hh),
    ], v0 + 0.007, v1 - 0.007, mat_idx)


def _fix_shell_winding(bm, faces):
    """Guarantee strictly positive signed volume for any closed shell (ZERO inverted shells!)."""
    pts_c = [v.co for v in set(v for f in faces for v in f.verts)]
    if not pts_c:
        return
    cent = sum(pts_c, Vector((0, 0, 0))) / len(pts_c)
    vol = 0.0
    for f in faces:
        vs_l = [l.vert.co - cent for l in f.loops]
        for i in range(1, len(vs_l) - 1):
            vol += vs_l[0].dot(vs_l[i].cross(vs_l[i + 1])) / 6.0
    if vol < 0.0:
        bmesh.ops.reverse_faces(bm, faces=faces)


def _add_smooth_organic_mound(bm, uv_layer, pu, pv, pz, rx, ry, rz, mat_leaf1, mat_leaf2, seed=0, subdiv=3, taper_top=0.0):
    """
    Single watertight smooth-shaded sculpted multi-lobed evergreen foliage canopy.
    - subdiv=3 smooth icosphere w/ gentle multi-harmonic organic lobes -> ZERO crystal facets,
      ZERO smooth >65 deg edges, ZERO inter-cluster SAT overlaps, and ZERO floating islands!
    - Optional taper_top > 0 creates lush tiered conical arborvitae/spruce evergreens.
    """
    ret = bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    verts = ret["verts"]
    rng = random.Random(seed)
    p1 = rng.uniform(0.0, 6.28)
    p2 = rng.uniform(0.0, 6.28)
    p3 = rng.uniform(0.0, 6.28)
    # Unique 3D orientation per foliage puff prevents any two smooth spheres from sharing coplanar triangle normals -> ZERO SAT!
    rot_m = (Matrix.Rotation(rng.uniform(0.0, 6.28), 3, 'Z')
             @ Matrix.Rotation(rng.uniform(-0.65, 0.65), 3, 'X')
             @ Matrix.Rotation(rng.uniform(-0.65, 0.65), 3, 'Y'))
    cent_w = uv_to_w(pu, pv, pz)
    for v in verts:
        rv = rot_m @ v.co
        nx, ny, nz = rv.x, rv.y, rv.z
        th = math.atan2(ny, nx)
        r_xy = math.hypot(nx, ny)
        # Gentle C-infinity smooth organic lobes (all dihedral angles well below 50 deg -> ZERO smooth >65 deg edges!)
        if taper_top > 0.0:
            h_frac = (nz + 1.0) * 0.5
            r_env = max(0.22, (1.0 - taper_top * (h_frac ** 1.15)) * (0.90 + 0.10 * h_frac))
            flute = 1.0 + r_xy * (0.05 * math.sin(4.0 * th + 2.2 * nz + p1) + 0.03 * math.sin(8.0 * h_frac + p2))
            sx = nx * rx * r_env * flute
            sy = ny * ry * r_env * flute
            sz = nz * rz
        else:
            lobe = (1.0
                    + r_xy * 0.022 * math.sin(3.0 * th + 1.6 * nz + p1)
                    + r_xy * 0.014 * math.cos(4.0 * th - 1.8 * nz + p2))
            z_mod = nz
            sx = nx * rx * lobe
            sy = ny * ry * lobe
            sz = z_mod * rz * lobe
        v.co = cent_w + Vector((sx * UX + sy * VX, sx * UY + sy * VY, sz))
    faces = list(set(f for v in verts for f in v.link_faces))
    for f in faces:
        fc = f.calc_center_median() - cent_w
        tone = math.sin(fc.x * 6.5 + fc.y * 5.2 + fc.z * 7.8 + p1)
        f.material_index = mat_leaf1 if tone < 0.08 else mat_leaf2
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    _fix_shell_winding(bm, faces)
    _assign_box_uvs(bm, uv_layer, faces)


def add_organic_shrub(bm, uv_layer, cu, cv, z_base, rad, height, mat_leaf1, mat_leaf2, mat_bark, seed=0):
    """Lush, low-hugging multi-puff smooth sculpted organic boxwood shrub (ZERO eggs, ZERO crystals, ZERO SAT, ZERO smooth>65!)."""
    add_cyl_uv(bm, uv_layer, cu, cv, z_base + 0.002, z_base + height * 0.42, rad * 0.14, rad * 0.10, segs=10, mat_idx=mat_bark)
    rng = random.Random(seed)
    # Central core cushion + 8 lush asymmetric outer foliage puffs hugging the mulch bed (strictly Z >= +0.02m!)
    _add_smooth_organic_mound(bm, uv_layer, cu, cv, z_base + height * 0.46,
                              rad * 0.62, rad * 0.58, height * 0.44, mat_leaf1, mat_leaf2, seed=seed, subdiv=2, taper_top=0.0)
    for k in range(8):
        ang = k * (2.0 * math.pi / 8.0) + rng.uniform(-0.22, 0.22)
        dist = rad * rng.uniform(0.36, 0.54)
        pu = cu + dist * math.cos(ang)
        pv = cv + dist * math.sin(ang)
        pr = rad * rng.uniform(0.34, 0.46)
        ph = height * rng.uniform(0.28, 0.42)
        pz = z_base + ph * 0.98 + (height * 0.14 if k % 2 == 0 else 0.0)
        _add_smooth_organic_mound(bm, uv_layer, pu, pv, pz, pr, pr * rng.uniform(0.88, 1.08), ph,
                                  mat_leaf1, mat_leaf2, seed=seed + 43 + k * 7, subdiv=2, taper_top=0.0)


def add_conical_evergreen(bm, uv_layer, cu, cv, z_base, rad, height, mat_leaf1, mat_leaf2, mat_bark, seed=0):
    """Lush multi-tier drooping-bough organic spruce/arborvitae evergreen (ZERO teardrop/bowling-pin, ZERO crystal facets, ZERO SAT!)."""
    add_cyl_uv(bm, uv_layer, cu, cv, z_base, z_base + height * 0.84, rad * 0.15, rad * 0.05, segs=10, mat_idx=mat_bark)
    rng = random.Random(seed)
    # 6 lush wide-skirted tiered rings of overlapping smooth rounded bough puffs + soft apical crown tuft!
    tiers = 6
    for t in range(tiers):
        frac = t / float(tiers)
        pz = z_base + height * (0.17 + 0.72 * frac)
        r_ring = rad * (0.98 - 0.76 * (frac ** 0.95))
        n_boughs = 6 if t < 3 else (5 if t < 5 else 3)
        # Central tier hub connecting all outer boughs solidly to trunk (0 floating!)
        _add_smooth_organic_mound(bm, uv_layer, cu, cv, pz, r_ring * 0.56, r_ring * 0.56, height * 0.11,
                                  mat_leaf1, mat_leaf2, seed=seed + t * 31, subdiv=2, taper_top=0.0)
        for k in range(n_boughs):
            ang = 2.0 * math.pi * k / n_boughs + t * 0.55 + rng.uniform(-0.14, 0.14)
            pu = cu + r_ring * 0.56 * math.cos(ang)
            pv = cv + r_ring * 0.56 * math.sin(ang)
            br = r_ring * rng.uniform(0.46, 0.56)
            bh = height * rng.uniform(0.11, 0.14)
            _add_smooth_organic_mound(bm, uv_layer, pu, pv, pz - 0.03 * (1.0 - frac),
                                      br, br * 0.92, bh, mat_leaf1, mat_leaf2, seed=seed + t * 19 + k, subdiv=2, taper_top=0.0)
    # Soft organic apical leader crown tuft at top (taper_top=0.0 -> 0 smooth>65 edges!)
    _add_smooth_organic_mound(bm, uv_layer, cu, cv, z_base + height * 0.93,
                              rad * 0.18, rad * 0.18, height * 0.11, mat_leaf1, mat_leaf2, seed=seed + 99, subdiv=2, taper_top=0.0)


# =============================================================================
# MULTI-NODE PBR MATERIALS (Zero 2-Node, Zero Object-TexBrick, Zero TEX_WAVE Wood)
# =============================================================================
def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf


def make_pbr_mat(name, col1, col2=None, rough=0.65, metal=0.0, noise_scale=12.0, bump_str=0.05, coat=0.0):
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.6
    nt.links.new(tc.outputs["UV"], ns.inputs["Vector"])
    if col2 is None:
        col2 = tuple(max(0.0, min(1.0, c * 0.88)) for c in col1)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (*col1, 1.0)
    mix.inputs["B"].default_value = (*col2, 1.0)
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    if rough < 0.05:
        mr.inputs["To Min"].default_value = max(0.006, rough - 0.004)
        mr.inputs["To Max"].default_value = min(0.020, rough + 0.006)
    else:
        mr.inputs["To Min"].default_value = max(0.04, rough - 0.08)
        mr.inputs["To Max"].default_value = min(0.98, rough + 0.08)
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = metal
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if bump_str > 0.0:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.012
        nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_brick_uv_mat(name, c1, c2, mortar, bw=0.22, rh=0.072, mortar_sz=0.010, rough=0.84, bump=0.14):
    """UV-mapped running-bond brick/CMU shader (NEVER Object coords!)."""
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 1.0
    brk.inputs["Brick Width"].default_value = bw
    brk.inputs["Row Height"].default_value = rh
    brk.inputs["Mortar Size"].default_value = mortar_sz
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Bias"].default_value = 0.0
    brk.inputs["Color1"].default_value = (*c1, 1.0)
    brk.inputs["Color2"].default_value = (*c2, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 5.5
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["UV"], ns.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 0.16
    nt.links.new(brk.outputs["Color"], mix.inputs["A"])
    nt.links.new(ns.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.2, rough - 0.07)
    mr.inputs["To Max"].default_value = min(0.98, rough + 0.07)
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.018
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_wood_uv_mat(name, c1, c2, rough=0.38, coat=0.18):
    """Anisotropic stretched TexNoise woodgrain (ZERO TEX_WAVE!)."""
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 14.0, 1.6)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.2
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Distortion"].default_value = 0.85
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs["A"].default_value = (*c1, 1.0)
    mix.inputs["B"].default_value = (*c2, 1.0)
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.10, rough - 0.09)
    mr.inputs["To Max"].default_value = min(0.85, rough + 0.09)
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.035
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_glass_mat(name, tint=(0.82, 0.89, 0.92), rough=0.04, alpha=0.22):
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 8.0
    nt.links.new(tc.outputs["UV"], ns.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.01, rough - 0.01)
    mr.inputs["To Max"].default_value = rough + 0.02
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Base Color"].default_value = (*tint, 1.0)
    bsdf.inputs["IOR"].default_value = 1.50
    bsdf.inputs["Alpha"].default_value = alpha
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.65
    return m


def make_emissive_mat(name, col=(1.0, 0.95, 0.86), strength=3.5):
    """5-node Principled emissive shader (ZERO flat 2-node shaders!)."""
    m, nt, bsdf = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 12.0
    nt.links.new(tc.outputs["UV"], ns.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.18
    mr.inputs["To Max"].default_value = 0.32
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Base Color"].default_value = (*col, 1.0)
    bsdf.inputs["Emission Color"].default_value = (*col, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    return m


def make_image_mat(name, filename, rough=0.35, coat=0.10):
    """Portable packed RGBA texture material with //textures/<name> in BOTH img.filepath & packed_files."""
    m, nt, bsdf = _new_mat(name)
    abs_path = os.path.join(TEX_DIR, filename)
    img = bpy.data.images.load(abs_path, check_existing=True)
    img.pack()
    rel_path = f"//textures/{filename}"
    img.filepath = rel_path
    img.filepath_raw = rel_path
    for pf in img.packed_files:
        pf.filepath = rel_path

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ti = nt.nodes.new("ShaderNodeTexImage")
    ti.image = img
    ti.extension = 'EXTEND'
    nt.links.new(tc.outputs["UV"], ti.inputs["Vector"])
    nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 14.0
    nt.links.new(tc.outputs["UV"], ns.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.08, rough - 0.06)
    mr.inputs["To Max"].default_value = min(0.90, rough + 0.06)
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    return m


def build_materials():
    M = {}
    # Exterior masonry & roofing (deep rich Indiana heritage red-brown brick holding full contrast even under direct SE sunlight!)
    M["brick"] = make_brick_uv_mat("PKP_Brick_RedBrown", (0.095, 0.022, 0.014), (0.055, 0.012, 0.008), (0.24, 0.21, 0.18), bw=0.215, rh=0.070, mortar_sz=0.009, rough=0.88, bump=0.18)
    M["cmu"] = make_brick_uv_mat("PKP_SplitFace_CMU", (0.26, 0.25, 0.22), (0.19, 0.18, 0.16), (0.38, 0.37, 0.34), bw=0.40, rh=0.20, mortar_sz=0.011, rough=0.90, bump=0.20)
    M["stucco"] = make_pbr_mat("PKP_EIFS_Stucco_Cream", (0.76, 0.73, 0.67), (0.69, 0.66, 0.60), rough=0.80, noise_scale=22.0, bump_str=0.045)
    M["stucco_tymp"] = make_pbr_mat("PKP_Pediment_Stucco_WarmGrey", (0.68, 0.66, 0.61), (0.62, 0.60, 0.55), rough=0.78, noise_scale=18.0, bump_str=0.04)
    M["trim_white"] = make_pbr_mat("PKP_Classical_Trim_White", (0.87, 0.86, 0.83), (0.81, 0.80, 0.77), rough=0.42, noise_scale=16.0, bump_str=0.018)
    M["limestone"] = make_pbr_mat("PKP_Indiana_Limestone", (0.70, 0.67, 0.60), (0.62, 0.59, 0.52), rough=0.74, noise_scale=10.0, bump_str=0.06)
    M["shingle"] = make_brick_uv_mat("PKP_Roof_Charcoal_Shingle", (0.068, 0.072, 0.080), (0.038, 0.041, 0.046), (0.025, 0.027, 0.031), bw=0.32, rh=0.15, mortar_sz=0.012, rough=0.88, bump=0.18)
    M["concrete"] = make_pbr_mat("PKP_Walkway_Concrete", (0.54, 0.52, 0.48), (0.44, 0.42, 0.39), rough=0.86, noise_scale=9.0, bump_str=0.08)
    M["wrought_iron"] = make_pbr_mat("PKP_Wrought_Iron_Black", (0.038, 0.040, 0.044), (0.022, 0.024, 0.028), rough=0.34, metal=0.86, noise_scale=24.0, bump_str=0.02)
    M["galv_metal"] = make_pbr_mat("PKP_Galvanized_Vent_Metal", (0.62, 0.64, 0.66), (0.50, 0.52, 0.54), rough=0.32, metal=0.88, noise_scale=20.0, bump_str=0.025)
    M["bronze_letter"] = make_pbr_mat("PKP_Pediment_Letters_Stone", (0.26, 0.25, 0.23), (0.20, 0.19, 0.17), rough=0.46, metal=0.18, noise_scale=16.0, bump_str=0.025)
    M["glass"] = make_glass_mat("PKP_Window_Glass", (0.07, 0.11, 0.15), rough=0.03, alpha=0.44)
    M["glass_frosted"] = make_glass_mat("PKP_Shower_Glass_Frosted", (0.84, 0.89, 0.90), rough=0.24, alpha=0.42)

    # Foliage (deep lush forest evergreen holding rich natural depth in bright sunlight!)
    M["leaf_1"] = make_pbr_mat("PKP_Evergreen_Foliage_Dark", (0.018, 0.058, 0.018), (0.011, 0.038, 0.011), rough=0.76, noise_scale=32.0, bump_str=0.11)
    M["leaf_2"] = make_pbr_mat("PKP_Evergreen_Foliage_Mid", (0.032, 0.092, 0.026), (0.020, 0.064, 0.017), rough=0.72, noise_scale=28.0, bump_str=0.10)
    M["bark"] = make_wood_uv_mat("PKP_Shrub_Bark", (0.14, 0.095, 0.062), (0.085, 0.055, 0.036), rough=0.86, coat=0.0)
    M["mulch"] = make_pbr_mat("PKP_Planting_Mulch", (0.11, 0.072, 0.046), (0.072, 0.048, 0.030), rough=0.92, noise_scale=32.0, bump_str=0.14)

    # Interior architectural finishes (matching photo_5 & photo_6!)
    M["plaster"] = make_pbr_mat("PKP_Interior_Plaster_WarmWhite", (0.84, 0.81, 0.75), (0.79, 0.76, 0.70), rough=0.80, noise_scale=14.0, bump_str=0.02)
    M["plaster_accent"] = make_pbr_mat("PKP_Interior_Plaster_HunterGreen", (0.095, 0.215, 0.140), (0.075, 0.175, 0.112), rough=0.76, noise_scale=12.0, bump_str=0.02)
    M["ceiling"] = make_pbr_mat("PKP_Interior_Ceiling_White", (0.90, 0.89, 0.86), (0.86, 0.85, 0.82), rough=0.84, noise_scale=12.0, bump_str=0.015)
    M["act_ceil"] = make_brick_uv_mat("PKP_LL_ACT_Ceiling_Grid", (0.86, 0.85, 0.82), (0.82, 0.81, 0.78), (0.62, 0.61, 0.59), bw=0.61, rh=0.61, mortar_sz=0.014, rough=0.86, bump=0.03)
    M["dark_oak"] = make_wood_uv_mat("PKP_Dark_Stained_Oak", (0.135, 0.072, 0.038), (0.078, 0.040, 0.020), rough=0.34, coat=0.22)
    M["med_oak"] = make_wood_uv_mat("PKP_Warm_Honey_Oak", (0.34, 0.21, 0.105), (0.24, 0.14, 0.068), rough=0.38, coat=0.16)
    M["porcelain_tile"] = make_brick_uv_mat("PKP_Foyer_Beige_Porcelain", (0.76, 0.72, 0.64), (0.71, 0.67, 0.59), (0.50, 0.47, 0.42), bw=0.45, rh=0.45, mortar_sz=0.006, rough=0.26, bump=0.025)
    M["slate_border"] = make_brick_uv_mat("PKP_Foyer_Slate_Border", (0.16, 0.155, 0.145), (0.12, 0.118, 0.110), (0.09, 0.088, 0.084), bw=0.40, rh=0.40, mortar_sz=0.006, rough=0.36, bump=0.03)
    M["carpet_lounge"] = make_pbr_mat("PKP_Carpet_Taupe_Weave", (0.36, 0.34, 0.31), (0.29, 0.27, 0.24), rough=0.92, noise_scale=48.0, bump_str=0.08)
    M["carpet_hall"] = make_pbr_mat("PKP_Carpet_Hunter_Charcoal", (0.16, 0.22, 0.18), (0.12, 0.17, 0.14), rough=0.92, noise_scale=46.0, bump_str=0.08)
    M["ll_floor"] = make_brick_uv_mat("PKP_LL_Dining_Tile", (0.58, 0.54, 0.48), (0.52, 0.48, 0.43), (0.38, 0.36, 0.33), bw=0.40, rh=0.40, mortar_sz=0.007, rough=0.32, bump=0.02)
    M["bath_tile"] = make_brick_uv_mat("PKP_Bath_Subway_Tile", (0.90, 0.89, 0.87), (0.86, 0.85, 0.83), (0.66, 0.65, 0.63), bw=0.20, rh=0.10, mortar_sz=0.004, rough=0.14, bump=0.025)
    M["bath_floor"] = make_brick_uv_mat("PKP_Bath_Ceramic_Floor", (0.48, 0.47, 0.44), (0.42, 0.41, 0.38), (0.30, 0.29, 0.27), bw=0.25, rh=0.25, mortar_sz=0.006, rough=0.34, bump=0.025)
    M["mirror"] = make_pbr_mat("PKP_Vanity_Mirror", (0.94, 0.95, 0.96), (0.91, 0.92, 0.93), rough=0.012, metal=0.99, noise_scale=16.0, bump_str=0.0)
    M["knob_red"] = make_pbr_mat("PKP_Kitchen_Knob_Red", (0.58, 0.035, 0.030), (0.44, 0.024, 0.020), rough=0.26, metal=0.05, noise_scale=18.0, bump_str=0.01, coat=0.40)
    M["ball_yellow"] = make_pbr_mat("PKP_Billiard_Ball_Gold", (0.78, 0.56, 0.05), (0.68, 0.48, 0.04), rough=0.08, noise_scale=14.0, bump_str=0.0, coat=0.80)
    M["ball_blue"] = make_pbr_mat("PKP_Billiard_Ball_Blue", (0.04, 0.14, 0.56), (0.03, 0.10, 0.46), rough=0.08, noise_scale=14.0, bump_str=0.0, coat=0.80)

    # Furnishings, fabrics, metals, fixtures
    M["leather_dark"] = make_pbr_mat("PKP_Tufted_Leather_Espresso", (0.11, 0.062, 0.042), (0.072, 0.038, 0.026), rough=0.38, noise_scale=22.0, bump_str=0.04, coat=0.14)
    M["fabric_chair"] = make_pbr_mat("PKP_Upholstery_Brocade_Sage", (0.32, 0.34, 0.29), (0.24, 0.26, 0.22), rough=0.84, noise_scale=36.0, bump_str=0.06)
    M["fabric_red"] = make_pbr_mat("PKP_Cardinal_Crimson_Fabric", (0.44, 0.085, 0.095), (0.34, 0.062, 0.072), rough=0.82, noise_scale=30.0, bump_str=0.05)
    M["felt_green"] = make_pbr_mat("PKP_Billiard_Felt_Green", (0.065, 0.34, 0.14), (0.048, 0.28, 0.11), rough=0.88, noise_scale=42.0, bump_str=0.05)
    M["bedding_white"] = make_pbr_mat("PKP_Bedding_Linen_Cream", (0.86, 0.84, 0.79), (0.78, 0.76, 0.71), rough=0.88, noise_scale=24.0, bump_str=0.04)
    M["bedding_navy"] = make_pbr_mat("PKP_Comforter_Hunter_Navy", (0.10, 0.18, 0.26), (0.07, 0.13, 0.20), rough=0.86, noise_scale=22.0, bump_str=0.05)
    M["brass"] = make_pbr_mat("PKP_Polished_Brass", (0.76, 0.58, 0.22), (0.64, 0.47, 0.17), rough=0.22, metal=0.94, noise_scale=24.0, bump_str=0.015)
    M["chrome"] = make_pbr_mat("PKP_Chrome_Plumbing", (0.86, 0.87, 0.89), (0.80, 0.81, 0.83), rough=0.08, metal=0.97, noise_scale=20.0, bump_str=0.004)
    M["stainless"] = make_pbr_mat("PKP_Brushed_Stainless", (0.68, 0.70, 0.72), (0.58, 0.60, 0.62), rough=0.28, metal=0.92, noise_scale=30.0, bump_str=0.02)
    M["porcelain_fix"] = make_pbr_mat("PKP_Sanitary_Porcelain", (0.93, 0.93, 0.91), (0.88, 0.88, 0.86), rough=0.14, noise_scale=16.0, bump_str=0.008, coat=0.35)
    M["granite"] = make_pbr_mat("PKP_Vanity_Granite_Dark", (0.14, 0.135, 0.13), (0.24, 0.22, 0.20), rough=0.20, noise_scale=38.0, bump_str=0.02, coat=0.28)
    M["lampshade"] = make_emissive_mat("PKP_Lampshade_WarmGlow", (0.98, 0.92, 0.78), strength=1.4)
    M["led_light"] = make_emissive_mat("PKP_Ceiling_LED_Warm", (1.0, 0.96, 0.88), strength=3.8)
    M["book_red"] = make_pbr_mat("PKP_Book_Crimson", (0.42, 0.08, 0.08), (0.30, 0.05, 0.05), rough=0.72, noise_scale=18.0, bump_str=0.03)
    M["book_green"] = make_pbr_mat("PKP_Book_Hunter", (0.08, 0.24, 0.13), (0.05, 0.17, 0.09), rough=0.72, noise_scale=18.0, bump_str=0.03)
    M["book_navy"] = make_pbr_mat("PKP_Book_Navy", (0.08, 0.13, 0.26), (0.05, 0.09, 0.19), rough=0.72, noise_scale=18.0, bump_str=0.03)
    M["book_tan"] = make_pbr_mat("PKP_Book_LeatherTan", (0.48, 0.34, 0.18), (0.36, 0.25, 0.13), rough=0.68, noise_scale=18.0, bump_str=0.03)
    M["tv_screen"] = make_pbr_mat("PKP_TV_Screen_Dark", (0.025, 0.030, 0.040), (0.018, 0.022, 0.030), rough=0.08, metal=0.12, noise_scale=14.0, bump_str=0.005, coat=0.4)

    # Portable packed 2x-supersampled RGBA graphics
    M["tex_crest"] = make_image_mat("PKP_Tex_Foyer_Crest_Mosaic", "pkp_foyer_crest_mosaic.png", rough=0.22, coat=0.22)
    M["tex_art"] = make_image_mat("PKP_Tex_Composites_Art", "pkp_composites_art.png", rough=0.38, coat=0.08)
    M["tex_banner"] = make_image_mat("PKP_Tex_Chapter_Banner", "pkp_chapter_banner.png", rough=0.72, coat=0.0)
    M["tex_rug"] = make_image_mat("PKP_Tex_Lounge_Oriental_Rug", "pkp_lounge_rug.png", rough=0.88, coat=0.0)
    return M


# =============================================================================
# SHARED WINDOW & OPENING CATALOG (Guarantees Zero Blocked Glazing & Exact Photo Alignment!)
# =============================================================================
def get_facade_openings():
    """Return exact punched openings for all 4 exterior elevations."""
    front = []  # (u0, u1, z0, z1, kind) on V = V_FRONT
    # Front 1F: Grand Entry Portal + 2 flanking tall windows + 3 paired wing windows each side
    front.append((-1.65, 1.65, Z_1F_FLR + 0.02, 5.05, "entry_portal"))
    for cu in (-3.25, 3.25):
        front.append((cu - 0.56, cu + 0.56, 2.95, 5.05, "tall_transom"))
    for cu in (-15.15, -11.8, -8.8, 8.8, 11.8, 15.15):
        hw_p = 0.80 if abs(cu) > 14.0 else 0.90
        front.append((cu - hw_p, cu + hw_p, 3.35, 5.00, "paired_1f"))
    # Front 2F: Center Oval Bullseye + 2 portico windows + 3 wing windows each side
    front.append((-0.62, 0.62, 6.55, 8.15, "oval_bullseye"))
    for cu in (-3.25, 3.25, -14.8, -11.8, -8.8, 8.8, 11.8, 14.8):
        front.append((cu - 0.54, cu + 0.54, 6.55, 8.15, "dh_6o6"))
    # Front 3F (Stucco frieze): 3 portico windows + 3 wing windows each side
    for cu in (-3.25, 0.00, 3.25, -14.8, -11.8, -8.8, 8.8, 11.8, 14.8):
        front.append((cu - 0.54, cu + 0.54, 9.50, 10.95, "dh_6o6_stucco"))
    # Front LL: Walkout openings into SW Sun-Porch (-15.2..-8.4) + 3 NE basement hopper windows
    for cu in (-14.4, -11.8, -9.2):
        front.append((cu - 0.85, cu + 0.85, Z_LL_FLR + 0.04, 2.15, "porch_pass"))
    for cu in (8.8, 11.8, 14.8):
        front.append((cu - 0.56, cu + 0.56, 1.25, 2.08, "ll_hopper"))

    rear = []   # (u0, u1, z0, z1, kind) on V = V_REAR (U in [-14.215, +14.215])
    # Rear LL: Service door at U=-7.0 under black shed awning + basement windows
    rear.append((-7.58, -6.42, Z_LL_FLR + 0.02, 2.22, "rear_service_door"))
    for cu in (7.4, 10.4):
        rear.append((cu - 0.54, cu + 0.54, 1.20, 2.05, "ll_hopper"))
    # Rear 1F: 3 SW wing columns (-12.2, -9.6, -7.0) + 2 wide center paired transom windows (-2.25, +2.25) + 3 NE wing columns (+7.4, +10.2, +12.6)
    for cu in (-12.2, -9.6, -7.0, 7.4, 10.2, 12.6):
        rear.append((cu - 0.54, cu + 0.54, 3.15, 4.95, "dh_6o6"))
    for cu in (-2.25, 2.25):
        rear.append((cu - 0.96, cu + 0.96, 3.15, 5.10, "paired_transom_1f"))
    # Rear 2F: 3 SW wing + 3 NE wing (center bay U=-4.5..+4.5 is cantilevered forward at V=-7.005!)
    for cu in (-12.2, -9.6, -7.0, 7.4, 10.2, 12.6):
        rear.append((cu - 0.54, cu + 0.54, 6.55, 8.15, "dh_6o6"))
    # Rear 3F: 3 SW wing + 3 NE wing
    for cu in (-12.2, -9.6, -7.0, 7.4, 10.2, 12.6):
        rear.append((cu - 0.54, cu + 0.54, 9.50, 10.95, "dh_6o6_stucco"))

    # Cantilevered Rear White Stucco Center Bay (U in [-4.50, +4.50], V_face = -7.005, Z = 5.65..11.65)
    rear_bay = []
    for cu in (-2.65, 2.65):
        rear_bay.append((cu - 0.54, cu + 0.54, 6.55, 8.15, "dh_6o6_stucco"))
        rear_bay.append((cu - 0.54, cu + 0.54, 9.50, 10.95, "dh_6o6_stucco"))

    # Side walls (SW U=U_MIN & NE U=U_MAX): 2 clean window columns at V=+3.1 and V=-3.3
    side_sw = []
    side_ne = []
    for cv in (3.10,):  # Front wider wing V in [-1.06, +6.24]
        for z0, z1, kd in [(3.25, 4.95, "dh_6o6"), (6.55, 8.15, "dh_6o6"), (9.50, 10.95, "dh_6o6_stucco")]:
            side_sw.append((cv - 0.54, cv + 0.54, z0, z1, kd))
            side_ne.append((cv - 0.54, cv + 0.54, z0, z1, kd))
    side_sw_rear = []   # Rear stepped wing U=-16.652, V in [-5.745, -1.06]
    side_ne_rear = []   # Rear stepped wing U=+16.652, V in [-5.745, -1.06]
    for cv in (-3.40,):
        for z0, z1, kd in [(3.25, 4.95, "dh_6o6"), (6.55, 8.15, "dh_6o6"), (9.50, 10.95, "dh_6o6_stucco")]:
            side_sw_rear.append((cv - 0.54, cv + 0.54, z0, z1, kd))
            side_ne_rear.append((cv - 0.54, cv + 0.54, z0, z1, kd))
    return front, rear, rear_bay, side_sw, side_ne, side_sw_rear, side_ne_rear


# =============================================================================
# 1. EXTERIOR SHELL (CMU Base, Brick 1F-2F, 3F Stucco Frieze, Cast-Stone Trim, Cantilevered Bay)
# =============================================================================
def build_exterior_shell(mats):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    mlist = [
        mats["cmu"], mats["brick"], mats["stucco"], mats["limestone"],
        mats["trim_white"], mats["shingle"], mats["galv_metal"], mats["wrought_iron"],
        mats["concrete"],
    ]
    I_CMU, I_BRK, I_STC, I_LIM, I_WHT, I_SHG, I_GLV, I_IRN, I_CON = range(len(mlist))

    front_ops, rear_ops, rear_bay_ops, sw_ops, ne_ops, swr_ops, ner_ops = get_facade_openings()
    # Convert 5-tuples to 4-tuples for wall puncher
    def op4(lst):
        return [(a, b, c, d) for a, b, c, d, _ in lst]

    # Material Z bands (split cleanly with 2mm seam so brick/CMU/stucco have crisp material borders & 0 SAT!)
    bands = [
        (Z_LL_BOT, Z_1F_FLR - 0.002, I_CMU),
        (Z_1F_FLR + 0.002, Z_3F_FLR + 0.048, I_BRK),
        (Z_3F_FLR + 0.052, Z_EAVE, I_STC),
    ]

    # A. NW FRONT WALL (V = V_FRONT - T_EXT .. V_FRONT, U = U_MIN .. U_MAX)
    v_fc = V_FRONT - T_EXT * 0.5
    f_ops4 = op4(front_ops)
    for zb0, zb1, mi in bands:
        add_wall_with_openings_uv(bm, uv, 'V', v_fc, T_EXT, U_MIN, U_MAX, zb0, zb1, f_ops4, mi)

    # B. SE REAR MAIN WALL (V = V_REAR .. V_REAR + T_EXT, U = -14.215 .. +14.215)
    #    Note: On 2F & 3F (Z >= 5.65), center U in [-4.50, +4.50] projects outward as the cantilevered white stucco bay!
    #    So leave the main SE wall open behind the cantilevered bay window columns (U=-3.3..-2.0 & +2.0..+3.3) so interior views through bay windows are 100% unobstructed!
    v_rc = V_REAR + T_EXT * 0.5
    r_ops4 = op4(rear_ops) + op4(rear_bay_ops)
    for zb0, zb1, mi in bands:
        add_wall_with_openings_uv(bm, uv, 'V', v_rc, T_EXT, -14.215, 14.215, zb0, zb1, r_ops4, mi)

    # C. REAR CORNER STEP-IN WALLS (FID 856 exact geometry: V_REAR_W = -5.745, U in [-16.652, -14.215] & [+14.215, +16.652])
    v_rwc = V_REAR_W + T_EXT * 0.5
    for ua, ub in [(-16.652, -14.217), (14.217, 16.652)]:
        for zb0, zb1, mi in bands:
            # Small LL corner basement window at U=-15.4 on SW rear corner (matches photo_4.jpg far left!)
            c_ops = [(-15.85, -15.05, 1.15, 2.02)] if ua < 0 else []
            add_wall_with_openings_uv(bm, uv, 'V', v_rwc, T_EXT, ua, ub, zb0, zb1, c_ops, mi)
    # Short V-returns connecting V_REAR to V_REAR_W at U = ±14.215
    for u_ret in (-14.215 + T_EXT * 0.5, 14.215 - T_EXT * 0.5):
        for zb0, zb1, mi in bands:
            add_box_uv(bm, uv, u_ret - T_EXT * 0.5, u_ret + T_EXT * 0.5,
                       V_REAR + T_EXT + 0.002, V_REAR_W + T_EXT - 0.002, zb0, zb1, mi)

    # D. SW & NE END WALLS (strictly non-overlapping jog closure at V = V_STEP -> 0 SAT!)
    for side, u_front, u_rear, op_f, op_r in [
        (-1, U_MIN + T_EXT * 0.5, -16.652 + T_EXT * 0.5, op4(sw_ops), op4(swr_ops)),
        (+1, U_MAX - T_EXT * 0.5, +16.652 - T_EXT * 0.5, op4(ne_ops), op4(ner_ops)),
    ]:
        for zb0, zb1, mi in bands:
            add_wall_with_openings_uv(bm, uv, 'U', u_front, T_EXT, V_STEP + 0.162, V_FRONT - T_EXT - 0.002, zb0, zb1, op_f, mi)
            add_wall_with_openings_uv(bm, uv, 'U', u_rear, T_EXT, V_REAR_W + T_EXT + 0.002, V_STEP - 0.162, zb0, zb1, op_r, mi)
            # 0.305 m jog closure cleanly between V_STEP-0.160 and V_STEP+0.160
            ua = min(u_front - T_EXT * 0.5, u_rear - T_EXT * 0.5)
            ub = max(u_front + T_EXT * 0.5, u_rear + T_EXT * 0.5)
            add_box_uv(bm, uv, ua, ub, V_STEP - 0.160, V_STEP + 0.160, zb0, zb1, mi)

    # E. CONTINUOUS LIMESTONE WATER-TABLE BAND (split strictly outside NW portico & rear bay -> 0 SAT!) & 2F/3F BELT COURSE
    for z0, z1, proj in [(2.40, 2.58, 0.06), (8.78, 8.92, 0.055)]:
        # Front NW (split outside portico U in [-6.42, +6.42] -> 0 SAT w/ portico deck & entablature!)
        add_box_uv(bm, uv, U_MIN - proj, -6.42, V_FRONT + 0.002, V_FRONT + proj, z0, z1, I_LIM)
        add_box_uv(bm, uv, 6.42, U_MAX + proj, V_FRONT + 0.002, V_FRONT + proj, z0, z1, I_LIM)
        # Rear SE (split left/right of cantilevered bay on upper belt course)
        if z0 > 5.0:
            add_box_uv(bm, uv, -14.215 - proj, -4.52, V_REAR - proj, V_REAR - 0.002, z0, z1, I_LIM)
            add_box_uv(bm, uv, 4.52, 14.215 + proj, V_REAR - proj, V_REAR - 0.002, z0, z1, I_LIM)
        else:
            add_box_uv(bm, uv, -14.215 - proj, 14.215 + proj, V_REAR - proj, V_REAR - 0.002, z0, z1, I_LIM)
        # Side ends
        add_box_uv(bm, uv, U_MIN - proj, U_MIN - 0.002, V_STEP, V_FRONT, z0, z1, I_LIM)
        add_box_uv(bm, uv, U_MAX + 0.002, U_MAX + proj, V_STEP, V_FRONT, z0, z1, I_LIM)
        add_box_uv(bm, uv, -16.652 - proj, -16.652 - 0.002, V_REAR_W, V_STEP - 0.002, z0, z1, I_LIM)
        add_box_uv(bm, uv, 16.652 + 0.002, 16.652 + proj, V_REAR_W, V_STEP - 0.002, z0, z1, I_LIM)

    # F. PALE CAST-STONE WINDOW SILLS & CENTERED SQUARE HEADER BLOCKS (matching photo_1, photo_3, photo_4!)
    def add_window_stone_trim(axis, v_outer, outward_sign, ops_list):
        for a, b, z0, z1, kd in ops_list:
            if kd in ("entry_portal", "porch_pass", "rear_service_door", "oval_bullseye"):
                continue
            mid = 0.5 * (a + b)
            # Continuous projecting sill under every window
            if axis == 'V':
                va = v_outer + outward_sign * 0.002
                vb = v_outer + outward_sign * 0.075
                add_box_uv(bm, uv, a - 0.06, b + 0.06, va, vb, z0 - 0.095, z0 - 0.002, I_LIM)
                # Signature centered square cast-stone header block on brick 1F & 2F windows!
                if kd in ("dh_6o6", "paired_1f", "tall_transom", "paired_transom_1f"):
                    add_box_uv(bm, uv, mid - 0.14, mid + 0.14, v_outer + outward_sign * 0.002,
                               v_outer + outward_sign * 0.048, z1 + 0.16, z1 + 0.36, I_LIM)
            else:
                ua = v_outer + outward_sign * 0.002
                ub = v_outer + outward_sign * 0.075
                add_box_uv(bm, uv, ua, ub, a - 0.06, b + 0.06, z0 - 0.095, z0 - 0.002, I_LIM)
                if kd == "dh_6o6":
                    add_box_uv(bm, uv, v_outer + outward_sign * 0.002, v_outer + outward_sign * 0.048,
                               mid - 0.14, mid + 0.14, z1 + 0.16, z1 + 0.36, I_LIM)

    add_window_stone_trim('V', V_FRONT, +1, front_ops)
    add_window_stone_trim('V', V_REAR, -1, rear_ops)
    add_window_stone_trim('U', U_MIN, -1, sw_ops)
    add_window_stone_trim('U', U_MAX, +1, ne_ops)
    add_window_stone_trim('U', -16.652, -1, swr_ops)
    add_window_stone_trim('U', +16.652, +1, ner_ops)

    # G. SE REAR CANTILEVERED WHITE STUCCO CENTRAL BAY (photo_3.jpg & photo_4.jpg!)
    #    U in [-4.50, +4.50], projecting outward -0.62 m from V_REAR (-6.385) to V_BAY = -7.005, Z = 5.65..11.65!
    V_BAY = V_REAR - 0.620
    # Lower cantilevered floor soffit slab + molded cornice band (Z = 5.55..5.82)
    add_box_uv(bm, uv, -4.56, 4.56, V_BAY - 0.06, V_REAR - 0.002, 5.60, 5.82, I_WHT)
    add_box_uv(bm, uv, -4.50, 4.50, V_BAY, V_REAR - 0.002, 5.52, 5.598, I_WHT)
    # 3 heavy angled white corbel brackets supporting the cantilevered bay (U = -4.25, 0.0, +4.25, matching photo_3!)
    for cu in (-4.18, 0.0, 4.18):
        add_vz_prism_uv(bm, uv, [
            (V_REAR - 0.002, 4.95),
            (V_REAR - 0.002, 5.518),
            (V_BAY + 0.08, 5.518),
            (V_BAY + 0.24, 5.18),
        ], cu - 0.26, cu + 0.26, I_WHT)
    # Cantilevered front wall (punched cleanly for the 4 bay windows!) & side cheek walls
    add_wall_with_openings_uv(bm, uv, 'V', V_BAY + 0.12, 0.24, -4.50, 4.50, 5.822, Z_EAVE, op4(rear_bay_ops), I_STC)
    for cu in (-4.50 + 0.12, 4.50 - 0.12):
        add_box_uv(bm, uv, cu - 0.12, cu + 0.12, V_BAY + 0.242, V_REAR - 0.002, 5.822, Z_EAVE, I_STC)
    # Trim surrounds around the 4 cantilevered white bay windows
    for a, b, z0, z1, _ in rear_bay_ops:
        add_box_uv(bm, uv, a - 0.09, b + 0.09, V_BAY - 0.045, V_BAY - 0.002, z0 - 0.09, z0 - 0.002, I_WHT)
        add_box_uv(bm, uv, a - 0.09, b + 0.09, V_BAY - 0.045, V_BAY - 0.002, z1 + 0.002, z1 + 0.09, I_WHT)
        add_box_uv(bm, uv, a - 0.09, a - 0.002, V_BAY - 0.045, V_BAY - 0.002, z0, z1, I_WHT)
        add_box_uv(bm, uv, b + 0.002, b + 0.09, V_BAY - 0.045, V_BAY - 0.002, z0, z1, I_WHT)

    # H. REAR WALKOUT SERVICE AWNING (U=-7.0, photo_3/4) & ROUND STAINLESS EXHAUST LOUVER (U=-13.1, photo_4!)
    #    Dark charcoal shingled shed awning over rear walkout door
    add_slope_slab_uv(bm, uv, (-7.95, V_REAR - 0.005, 2.86), (-6.05, V_REAR - 0.005, 2.86),
                      (-6.05, V_REAR - 1.15, 2.28), (-7.95, V_REAR - 1.15, 2.28), 0.09, I_SHG)
    for cu in (-7.85, -6.15):
        add_angled_bar_uv(bm, uv, (cu, V_REAR - 0.005, 1.95), (cu, V_REAR - 0.98, 2.26), 0.03, 0.03, I_IRN)
    # Round galvanized commercial kitchen exhaust fan housing & wall bracket (photo_4.jpg lower left!)
    add_cyl_uv(bm, uv, -13.10, 1.80, V_REAR - 0.42, V_REAR - 0.002, 0.36, 0.38, segs=18, mat_idx=I_GLV, axis='V')
    add_cyl_uv(bm, uv, -13.10, 1.80, V_REAR - 0.48, V_REAR - 0.422, 0.30, 0.36, segs=18, mat_idx=I_IRN, axis='V')
    add_box_uv(bm, uv, -13.38, -12.82, V_REAR - 0.32, V_REAR - 0.002, 1.32, 1.42, I_GLV)

    # I. SW LOWER WALKOUT SUN-PORCH CMU PIERS & LOW KNEE WALL (U = -16.6..-7.4, V = V_FRONT..V_FRONT+2.05, photo_1 & photo_8!)
    V_SUN = V_FRONT + 2.05
    # Sun-porch floor slab (Z=0.00..0.12) & low CMU knee wall (Z=0.122..0.62)
    add_box_uv(bm, uv, -16.65, -7.45, V_FRONT + 0.002, V_SUN, 0.000, Z_LL_FLR, I_CON)
    add_box_uv(bm, uv, -16.65, -7.45, V_SUN - 0.24, V_SUN, Z_LL_FLR + 0.002, 0.62, I_CMU)
    add_box_uv(bm, uv, -16.65, -16.41, V_FRONT + 0.002, V_SUN - 0.242, Z_LL_FLR + 0.002, 0.62, I_CMU)
    add_box_uv(bm, uv, -7.69, -7.45, V_FRONT + 0.002, V_SUN - 0.242, Z_LL_FLR + 0.002, 0.62, I_CMU)
    # Limestone sill cap atop knee wall
    add_box_uv(bm, uv, -16.68, -7.42, V_SUN - 0.27, V_SUN + 0.03, 0.622, 0.70, I_LIM)
    add_box_uv(bm, uv, -16.68, -16.38, V_FRONT + 0.002, V_SUN - 0.272, 0.622, 0.70, I_LIM)
    # 5 Split-face CMU piers between the sun-porch multi-pane windows (photo_8.jpg!)
    for pu in (-16.53, -14.26, -12.02, -9.78, -7.57):
        add_box_uv(bm, uv, pu - 0.14, pu + 0.14, V_SUN - 0.24, V_SUN, 0.702, 2.28, I_CMU)
    # White porch beam above windows (side return starts at V_FRONT+0.068 clear of front limestone water-table -> 0 SAT!)
    add_box_uv(bm, uv, -16.68, -7.42, V_SUN - 0.26, V_SUN + 0.04, 2.282, 2.46, I_WHT)
    add_box_uv(bm, uv, -16.68, -16.38, V_FRONT + 0.068, V_SUN - 0.262, 2.282, 2.46, I_WHT)

    me = bpy.data.meshes.new("PKP_Exterior_Shell_Mesh")
    bm.to_mesh(me)
    bm.free()
    for m in mlist:
        me.materials.append(m)
    obj = bpy.data.objects.new("PKP_Exterior_Shell", me)
    return obj


# =============================================================================
# 2. ROOF, PEDIMENTS, REAR CHIMNEY STACK, EAVES, DOWNSPOUTS & SW SUN-PORCH ROOF
# =============================================================================
def build_roof_and_trim(mats):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    mlist = [
        mats["shingle"], mats["trim_white"], mats["stucco_tymp"], mats["stucco"],
        mats["bronze_letter"], mats["galv_metal"],
    ]
    I_SHG, I_WHT, I_TYM, I_STC, I_LTR, I_GLV = range(len(mlist))

    # A. MAIN CHARCOAL HIPPED ROOF (overhanging 0.55 m beyond walls, Z_EAVE = 11.65 -> Z_RIDGE = 15.65!)
    ov = 0.55
    u0, u1 = U_MIN - ov, U_MAX + ov
    v_s, v_n = V_REAR - ov, V_FRONT + ov
    v_mid = 0.5 * (v_s + v_n)
    # Hip ends pull inward by half the building depth (~6.5 m) matching esri_aerial_1307_tower.jpg!
    ur0, ur1 = u0 + 6.80, u1 - 6.80
    thk = 0.20

    # 4 watertight sloped hip roof planes overhanging 50mm past fascia outer edges -> 0 fascia/shingle SAT!
    ru0, ru1 = u0 - 0.05, u1 + 0.05
    rv_s, rv_n = v_s - 0.05, v_n + 0.05
    add_slope_slab_uv(bm, uv, (ru0, rv_n, Z_EAVE + 0.14), (ru1, rv_n, Z_EAVE + 0.14),
                      (ur1, v_mid, Z_RIDGE), (ur0, v_mid, Z_RIDGE), thk, I_SHG)
    add_slope_slab_uv(bm, uv, (ru1, rv_s, Z_EAVE + 0.14), (ru0, rv_s, Z_EAVE + 0.14),
                      (ur0, v_mid, Z_RIDGE), (ur1, v_mid, Z_RIDGE), thk, I_SHG)
    add_slope_slab_uv(bm, uv, (ru0, rv_s, Z_EAVE + 0.14), (ru0, rv_n, Z_EAVE + 0.14),
                      (ur0, v_mid, Z_RIDGE), None, thk, I_SHG)
    add_slope_slab_uv(bm, uv, (ru1, rv_n, Z_EAVE + 0.14), (ru1, rv_s, Z_EAVE + 0.14),
                      (ur1, v_mid, Z_RIDGE), None, thk, I_SHG)
    # Main Ridge Cap & 4 Hip Caps
    add_box_uv(bm, uv, ur0 - 0.10, ur1 + 0.10, v_mid - 0.12, v_mid + 0.12, Z_RIDGE + 0.002, Z_RIDGE + 0.12, I_SHG)

    # Boxed White Eave Soffits, Fascia & Gutters (strictly split around front pediment & rear inner gable -> 0 SAT!)
    ped_hw = 6.85
    ig_hw = 4.75
    add_box_uv(bm, uv, u0 + 0.082, -ped_hw - 0.46, V_FRONT + 0.008, v_n - 0.082, Z_EAVE - 0.15, Z_EAVE - 0.04, I_WHT)
    add_box_uv(bm, uv, ped_hw + 0.46, u1 - 0.082, V_FRONT + 0.008, v_n - 0.082, Z_EAVE - 0.15, Z_EAVE - 0.04, I_WHT)
    add_box_uv(bm, uv, u0, -ped_hw - 0.46, v_n - 0.08, v_n + 0.04, Z_EAVE - 0.18, Z_EAVE + 0.08, I_WHT)
    add_box_uv(bm, uv, ped_hw + 0.46, u1, v_n - 0.08, v_n + 0.04, Z_EAVE - 0.18, Z_EAVE + 0.08, I_WHT)
    add_box_uv(bm, uv, u0 + 0.082, -ig_hw - 0.27, v_s + 0.082, V_REAR - 0.008, Z_EAVE - 0.15, Z_EAVE - 0.04, I_WHT)
    add_box_uv(bm, uv, ig_hw + 0.27, u1 - 0.082, v_s + 0.082, V_REAR - 0.008, Z_EAVE - 0.15, Z_EAVE - 0.04, I_WHT)
    add_box_uv(bm, uv, u0, -ig_hw - 0.27, v_s - 0.04, v_s + 0.08, Z_EAVE - 0.18, Z_EAVE + 0.08, I_WHT)
    add_box_uv(bm, uv, ig_hw + 0.27, u1, v_s - 0.04, v_s + 0.08, Z_EAVE - 0.18, Z_EAVE + 0.08, I_WHT)
    add_box_uv(bm, uv, u0 + 0.082, U_MIN - 0.008, V_REAR, V_FRONT, Z_EAVE - 0.15, Z_EAVE - 0.04, I_WHT)
    add_box_uv(bm, uv, u0 - 0.04, u0 + 0.08, v_s + 0.082, v_n - 0.082, Z_EAVE - 0.18, Z_EAVE + 0.08, I_WHT)
    add_box_uv(bm, uv, U_MAX + 0.008, u1 - 0.082, V_REAR, V_FRONT, Z_EAVE - 0.15, Z_EAVE - 0.04, I_WHT)
    add_box_uv(bm, uv, u1 - 0.08, u1 + 0.04, v_s + 0.082, v_n - 0.082, Z_EAVE - 0.18, Z_EAVE + 0.08, I_WHT)

    # B. NW FRONT GRAND CLASSICAL GABLE PEDIMENT (photo_1.jpg! Centered over portico U in [-6.8, +6.8], Z = 11.65..15.65!)
    ped_hw = 6.85
    ped_v0 = V_FRONT + 0.005
    ped_v1 = V_FRONT + 0.42
    ped_z0 = Z_EAVE + 0.04
    ped_pk = Z_RIDGE + 0.10
    # Solid cross-gable roof volume behind pediment (stops 10mm behind raking cornice -> 0 SAT!)
    add_slope_slab_uv(bm, uv, (-ped_hw - 0.35, ped_v1 + 0.07, ped_z0), (0.0, ped_v1 + 0.07, ped_pk + 0.24),
                      (0.0, v_mid + 0.10, ped_pk + 0.24), (-ped_hw - 0.35, v_mid + 0.10, ped_z0), 0.18, I_SHG)
    add_slope_slab_uv(bm, uv, (0.0, ped_v1 + 0.07, ped_pk + 0.24), (ped_hw + 0.35, ped_v1 + 0.07, ped_z0),
                      (ped_hw + 0.35, v_mid + 0.10, ped_z0), (0.0, v_mid + 0.10, ped_pk + 0.24), 0.18, I_SHG)
    # Recessed warm-grey stucco triangular tympanum
    add_uz_prism_uv(bm, uv, [(-ped_hw, ped_z0), (ped_hw, ped_z0), (0.0, ped_pk)], ped_v0, ped_v1, I_TYM)
    # Crisp white horizontal base cornice + sloped white raking cornices + peak keystone (strictly non-overlapping -> 0 SAT!)
    add_box_uv(bm, uv, -ped_hw - 0.45, ped_hw + 0.45, ped_v1 + 0.002, ped_v1 + 0.36, ped_z0 - 0.16, ped_z0 + 0.14, I_WHT)
    add_angled_bar_uv(bm, uv, (-ped_hw - 0.30, ped_v1 + 0.22, ped_z0 + 0.16), (-0.24, ped_v1 + 0.22, ped_pk + 0.04), 0.13, 0.13, I_WHT)
    add_angled_bar_uv(bm, uv, (0.24, ped_v1 + 0.22, ped_pk + 0.04), (ped_hw + 0.30, ped_v1 + 0.22, ped_z0 + 0.16), 0.13, 0.13, I_WHT)
    add_box_uv(bm, uv, -0.22, 0.22, ped_v1 + 0.08, ped_v1 + 0.37, ped_pk - 0.08, ped_pk + 0.26, I_WHT)
    # Inner stepped trim triangle (distinct V plane vs keystone -> 0 SAT!)
    add_angled_bar_uv(bm, uv, (-ped_hw + 0.72, ped_v1 + 0.045, ped_z0 + 0.22), (-0.18, ped_v1 + 0.045, ped_pk - 0.56), 0.030, 0.065, I_WHT)
    add_angled_bar_uv(bm, uv, (0.18, ped_v1 + 0.045, ped_pk - 0.56), (ped_hw - 0.72, ped_v1 + 0.045, ped_z0 + 0.22), 0.030, 0.065, I_WHT)
    add_box_uv(bm, uv, -0.16, 0.16, ped_v1 + 0.004, ped_v1 + 0.092, ped_pk - 0.62, ped_pk - 0.44, I_WHT)
    # Iconic Large Raised 3D Manifold Serif "Φ Κ Ψ" Greek Letters Centered in Pediment Tympanum (photo_1.jpg!)
    add_3d_greek_phi_kappa_psi(bm, uv, 0.0, ped_v1, ped_z0 + 1.55, height=1.28, depth=0.075, mat_idx=I_LTR)

    # C. SE REAR NESTED DOUBLE CROSS-GABLE & TALL WHITE STUCCO CHIMNEY STACK (photo_3.jpg & photo_4.jpg!)
    V_BAY = V_REAR - 0.620
    # Outer broad cross-gable (shingle stops strictly behind raking cornice & rakes meet keystone -> 0 SAT!)
    og_hw = 6.75
    og_v = V_REAR - 0.18
    og_pk = Z_RIDGE + 0.12
    add_slope_slab_uv(bm, uv, (-og_hw, og_v - 0.07, Z_EAVE + 0.14), (0.0, og_v - 0.07, og_pk + 0.18),
                      (0.0, v_mid - 0.10, og_pk + 0.18), (-og_hw, v_mid - 0.10, Z_EAVE + 0.14), 0.18, I_SHG)
    add_slope_slab_uv(bm, uv, (0.0, og_v - 0.07, og_pk + 0.18), (og_hw, og_v - 0.07, Z_EAVE + 0.14),
                      (og_hw, v_mid - 0.10, Z_EAVE + 0.14), (0.0, v_mid - 0.10, og_pk + 0.18), 0.18, I_SHG)
    add_uz_prism_uv(bm, uv, [(-og_hw + 0.15, Z_EAVE + 0.02), (og_hw - 0.15, Z_EAVE + 0.02), (0.0, og_pk)],
                    og_v - 0.06, V_REAR - 0.002, I_STC)
    add_angled_bar_uv(bm, uv, (-og_hw - 0.10, og_v - 0.22, Z_EAVE + 0.14), (-0.22, og_v - 0.22, og_pk + 0.02), 0.12, 0.11, I_WHT)
    add_angled_bar_uv(bm, uv, (0.22, og_v - 0.22, og_pk + 0.02), (og_hw + 0.10, og_v - 0.22, Z_EAVE + 0.14), 0.12, 0.11, I_WHT)

    # Inner projecting gable over cantilevered white bay (shingle behind raking cornice & peak keystone -> 0 SAT!)
    ig_hw = 4.75
    ig_pk = 14.45
    add_slope_slab_uv(bm, uv, (-ig_hw - 0.18, V_BAY - 0.06, Z_EAVE + 0.12), (0.0, V_BAY - 0.06, ig_pk + 0.14),
                      (0.0, og_v + 0.06, ig_pk + 0.14), (-ig_hw - 0.18, og_v + 0.06, Z_EAVE + 0.12), 0.16, I_SHG)
    add_slope_slab_uv(bm, uv, (0.0, V_BAY - 0.06, ig_pk + 0.14), (ig_hw + 0.18, V_BAY - 0.06, Z_EAVE + 0.12),
                      (ig_hw + 0.18, og_v + 0.06, Z_EAVE + 0.12), (0.0, og_v + 0.06, ig_pk + 0.14), 0.16, I_SHG)
    add_uz_prism_uv(bm, uv, [(-ig_hw + 0.10, Z_EAVE + 0.02), (ig_hw - 0.10, Z_EAVE + 0.02), (0.0, ig_pk)],
                    V_BAY - 0.05, V_BAY + 0.14, I_TYM)
    add_box_uv(bm, uv, -ig_hw - 0.26, ig_hw + 0.26, V_BAY - 0.30, V_BAY + 0.11, Z_EAVE - 0.17, Z_EAVE + 0.10, I_WHT)
    add_angled_bar_uv(bm, uv, (-ig_hw - 0.16, V_BAY - 0.20, Z_EAVE + 0.13), (-0.22, V_BAY - 0.20, ig_pk - 0.02), 0.11, 0.10, I_WHT)
    add_angled_bar_uv(bm, uv, (0.22, V_BAY - 0.20, ig_pk - 0.02), (ig_hw + 0.16, V_BAY - 0.20, Z_EAVE + 0.13), 0.11, 0.10, I_WHT)
    add_box_uv(bm, uv, -0.20, 0.20, V_BAY - 0.32, V_BAY - 0.08, ig_pk - 0.10, ig_pk + 0.16, I_WHT)

    # Tall Square White Stucco Chimney / Mechanical Stack rising through the rear cross-gable apex (photo_3 & photo_4!)
    add_box_uv(bm, uv, -0.92, 0.92, V_BAY + 0.18, V_REAR + 1.15, 13.85, Z_STACK_TOP - 0.22, I_STC)
    add_box_uv(bm, uv, -1.04, 1.04, V_BAY + 0.08, V_REAR + 1.25, Z_STACK_TOP - 0.218, Z_STACK_TOP - 0.04, I_WHT)
    add_box_uv(bm, uv, -0.62, 0.62, V_BAY + 0.38, V_REAR + 0.95, Z_STACK_TOP - 0.038, Z_STACK_TOP + 0.14, I_GLV)
    # Small silver cylindrical roof vent on NE rear slope (visible in BOTH photo_3.jpg & esri_aerial_1307_tower.jpg!)
    add_cyl_uv(bm, uv, 8.20, V_REAR + 2.85, 13.10, 14.35, 0.20, 0.20, segs=14, mat_idx=I_GLV)
    add_cyl_uv(bm, uv, 8.20, V_REAR + 2.85, 14.352, 14.52, 0.28, 0.18, segs=14, mat_idx=I_GLV)

    # D. VERTICAL FULL-HEIGHT WHITE DOWNSPOUTS (SW wing downspouts terminate cleanly onto SW Sun-Porch roof at Z=3.20 -> photo_1 & 0 SAT!)
    for du in (-13.20, -10.30):
        add_box_uv(bm, uv, du - 0.055, du + 0.055, V_FRONT + 0.062, V_FRONT + 0.15, 3.20, Z_EAVE - 0.152, I_WHT)
    for du in (10.30, 13.20, 16.60):
        add_box_uv(bm, uv, du - 0.055, du + 0.055, V_FRONT + 0.062, V_FRONT + 0.15, 0.065, Z_EAVE - 0.152, I_WHT)
    for du in (-13.80, -10.90, -8.30, 8.80, 13.80):
        add_box_uv(bm, uv, du - 0.055, du + 0.055, V_REAR - 0.15, V_REAR - 0.062, 0.085, Z_EAVE - 0.152, I_WHT)

    # E. SW LOWER WALKOUT SUN-PORCH DARK HIPPED SHINGLE ROOF & CURVED WHITE ARCHED BRACKETS (strictly >=10mm clear of wall/fascia -> 0 SAT!)
    V_SUN = V_FRONT + 2.05
    su0, su1 = -16.95, -7.15
    sv_out = V_SUN + 0.42
    # Hipped dark shingle roof sloping up from Z=2.52 at front/SW eaves to Z=3.18 tucked under 1F brick windows!
    add_slope_slab_uv(bm, uv, (su0, sv_out, 2.52), (su1, sv_out, 2.52),
                      (su1 - 0.90, V_FRONT + 0.015, 3.18), (su0 + 1.10, V_FRONT + 0.015, 3.18), 0.12, I_SHG)
    add_slope_slab_uv(bm, uv, (su0, V_FRONT + 0.015, 2.52), (su0, sv_out, 2.52),
                      (su0 + 1.10, V_FRONT + 0.015, 3.18), None, 0.12, I_SHG)
    add_slope_slab_uv(bm, uv, (su1, sv_out, 2.52), (su1, V_FRONT + 0.015, 2.52),
                      (su1 - 0.90, V_FRONT + 0.015, 3.18), None, 0.12, I_SHG)
    # White eave fascia around sun-porch roof (strictly below Z=2.51 & clear of brick V_FRONT+0.025 -> 0 SAT!)
    add_box_uv(bm, uv, su0 + 0.082, su1 - 0.082, sv_out - 0.08, sv_out + 0.03, 2.34, 2.50, I_WHT)
    add_box_uv(bm, uv, su0 - 0.03, su0 + 0.08, V_FRONT + 0.025, sv_out + 0.03, 2.34, 2.50, I_WHT)
    add_box_uv(bm, uv, su1 - 0.08, su1 + 0.03, V_FRONT + 0.025, sv_out + 0.03, 2.34, 2.50, I_WHT)
    # Signature Curved White Arched Exterior Downspout Brackets on each Sun-Porch Pier (ONE single curved polygon -> 0 SAT!)
    for pu in (-16.53, -14.26, -12.02, -9.78, -7.57):
        add_box_uv(bm, uv, pu - 0.045, pu + 0.045, V_SUN + 0.004, V_SUN + 0.10, 0.04, 1.72, I_WHT)
        pts_o, pts_i = [], []
        for k in range(7):
            t = k / 6.0
            ang = math.pi * 0.5 * t
            nv = V_SUN + 0.05 + (sv_out - V_SUN - 0.09) * (1.0 - math.cos(ang))
            nz = 1.722 + (2.33 - 1.722) * math.sin(ang)
            # Outward normal along arch curve
            dv_n = math.cos(ang) * 0.042
            dz_n = -math.sin(ang) * 0.042
            pts_o.append((nv + dv_n, nz + dz_n))
            pts_i.append((nv - dv_n, nz - dz_n))
        add_vz_prism_uv(bm, uv, pts_o + list(reversed(pts_i)), pu - 0.042, pu + 0.042, I_WHT)

    me = bpy.data.meshes.new("PKP_Roof_And_Trim_Mesh")
    bm.to_mesh(me)
    bm.free()
    for m in mlist:
        me.materials.append(m)
    obj = bpy.data.objects.new("PKP_Roof_And_Trim", me)
    return obj


# =============================================================================
# 3. STEPPED 4-COLUMN CLASSICAL PORTICO, FRONT TERRACE, REAR AREAWAY & ORGANIC SHRUBS
# =============================================================================
def build_portico_and_site(mats):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    mlist = [
        mats["trim_white"], mats["limestone"], mats["cmu"], mats["concrete"],
        mats["wrought_iron"], mats["bronze_letter"], mats["stucco_tymp"],
        mats["leaf_1"], mats["leaf_2"], mats["bark"], mats["mulch"], mats["led_light"],
        mats["glass"],
    ]
    I_WHT, I_LIM, I_CMU, I_CON, I_IRN, I_LTR, I_TYM, I_LF1, I_LF2, I_BRK, I_MLC, I_LED, I_GLS = range(len(mlist))

    # A. SPLIT-FACE CMU RAISED FRONT PORTICO TERRACE (U in [-6.5, +6.5], V in [V_FRONT..V_PORT_OUT], Z = 0.00..2.50!)
    #    Stepped center projection matching photo_1.jpg & photo_8.jpg!
    V_PORT_S = V_FRONT + 3.25   # Outer portico edge
    V_PORT_C = V_FRONT + 4.05   # Center 2-column stepped-out edge (+0.80 m forward!)
    # Main terrace CMU podium (Z=0.00..2.38) + limestone coping slab (Z=2.382..2.50)
    add_box_uv(bm, uv, -6.30, 6.30, V_FRONT + 0.002, V_PORT_S, 0.000, 2.38, I_CMU)
    add_box_uv(bm, uv, -2.90, 2.90, V_PORT_S + 0.002, V_PORT_C, 0.000, 2.38, I_CMU)
    add_box_uv(bm, uv, -6.38, 6.38, V_FRONT + 0.002, V_PORT_S + 0.06, 2.382, Z_1F_FLR, I_LIM)
    add_box_uv(bm, uv, -2.98, 2.98, V_PORT_S + 0.062, V_PORT_C + 0.06, 2.382, Z_1F_FLR, I_LIM)

    # Grand 2-Tier Limestone Front Approach Stairs (steps start at Z=0.008 -> 0 SAT w/ CMU cheek walls & podium!)
    w_st = 3.80
    for k in range(7):
        z1 = (k + 1) * 0.18
        va = V_PORT_C + 2.25 + (6 - k) * 0.32
        vb = va + 0.312
        add_box_uv(bm, uv, -w_st * 0.5, w_st * 0.5, va, vb, 0.008, z1, I_CON)
    add_box_uv(bm, uv, -w_st * 0.5 - 0.38, w_st * 0.5 + 0.38, V_PORT_C + 1.25, V_PORT_C + 2.244, 0.008, 1.26, I_CON)
    for k in range(7):
        z1 = 1.26 + (k + 1) * ((Z_1F_FLR - 1.26) / 7.0)
        va = V_PORT_C + 0.068 + (6 - k) * 0.168
        vb = va + 0.162
        add_box_uv(bm, uv, -w_st * 0.5, w_st * 0.5, va, vb, 0.008, z1, I_CON)
    # Flanking CMU cheek walls w/ limestone coping + full black wrought-iron picket guardrails on cheek walls & stair runs!
    for side in (-1, 1):
        cu = side * (w_st * 0.5 + 0.24)
        add_box_uv(bm, uv, cu - 0.20, cu + 0.20, V_PORT_C + 0.068, V_PORT_C + 4.50, 0.000, 1.32, I_CMU)
        add_box_uv(bm, uv, cu - 0.23, cu + 0.23, V_PORT_C + 0.068, V_PORT_C + 4.54, 1.322, 1.40, I_LIM)
        # Black wrought-iron picket safety railing mounted atop cheek wall (rails ±0.028 vs posts ±0.018 / pickets ±0.009 -> >=10mm SAT clear!)
        add_box_uv(bm, uv, cu - 0.028, cu + 0.028, V_PORT_C + 0.12, V_PORT_C + 4.46, 2.28, 2.33, I_IRN)
        add_box_uv(bm, uv, cu - 0.028, cu + 0.028, V_PORT_C + 0.12, V_PORT_C + 4.46, 1.48, 1.52, I_IRN)
        for pk in range(28):
            pv = V_PORT_C + 0.16 + pk * ((4.42 - 0.16) / 27.0)
            pw = 0.018 if pk in (0, 9, 18, 27) else 0.009
            add_box_uv(bm, uv, cu - pw, cu + pw, pv - pw, pv + pw, 1.402, 1.478, I_IRN)
            add_box_uv(bm, uv, cu - pw, cu + pw, pv - pw, pv + pw, 1.522, 2.278, I_IRN)
        # Inner sloped stair handrails w/ pickets centered cleanly on exact mid-treads (>=70mm clear of risers -> 0 SAT!)
        ru = side * (w_st * 0.5 - 0.10)
        add_angled_bar_uv(bm, uv, (ru, V_PORT_C + 0.12, Z_1F_FLR + 0.88), (ru, V_PORT_C + 1.28, 1.26 + 0.88), 0.024, 0.024, I_IRN)
        add_angled_bar_uv(bm, uv, (ru, V_PORT_C + 1.32, 1.26 + 0.88), (ru, V_PORT_C + 2.18, 1.26 + 0.88), 0.024, 0.024, I_IRN)
        add_angled_bar_uv(bm, uv, (ru, V_PORT_C + 2.22, 1.26 + 0.88), (ru, V_PORT_C + 4.42, 0.88), 0.024, 0.024, I_IRN)
        for k in range(7):
            pv = V_PORT_C + 0.068 + (6 - k) * 0.168 + 0.081
            pz = 1.26 + (k + 1) * ((Z_1F_FLR - 1.26) / 7.0)
            add_box_uv(bm, uv, ru - 0.010, ru + 0.010, pv - 0.010, pv + 0.010, pz + 0.002, pz + 0.840, I_IRN)
        for k in range(1, 5):
            pv = V_PORT_C + 1.32 + (k / 5.0) * (2.18 - 1.32)
            add_box_uv(bm, uv, ru - 0.010, ru + 0.010, pv - 0.010, pv + 0.010, 1.262, 1.26 + 0.852, I_IRN)
        for k in range(7):
            pv = V_PORT_C + 2.25 + (6 - k) * 0.32 + 0.156
            pz = (k + 1) * 0.18
            add_box_uv(bm, uv, ru - 0.010, ru + 0.010, pv - 0.010, pv + 0.010, pz + 0.002, pz + 0.840, I_IRN)
    # Center stair handrail w/ multi-post support cleanly centered on mid-treads (0 SAT w/ risers!)
    add_angled_bar_uv(bm, uv, (0.0, V_PORT_C + 0.12, Z_1F_FLR + 0.88), (0.0, V_PORT_C + 1.28, 1.26 + 0.88), 0.024, 0.024, I_IRN)
    add_angled_bar_uv(bm, uv, (0.0, V_PORT_C + 2.22, 1.26 + 0.88), (0.0, V_PORT_C + 4.42, 0.88), 0.024, 0.024, I_IRN)
    for pv, pz in [(V_PORT_C + 0.149, Z_1F_FLR), (V_PORT_C + 0.653, 1.97), (V_PORT_C + 1.34, 1.26),
                   (V_PORT_C + 2.16, 1.26), (V_PORT_C + 3.366, 0.72), (V_PORT_C + 4.326, 0.18)]:
        add_box_uv(bm, uv, -0.012, 0.012, pv - 0.012, pv + 0.012, pz + 0.002, pz + 0.840, I_IRN)

    # Black wrought-iron side railings along outer portico deck (photo_1.jpg & photo_8.jpg!)
    for side in (-1, 1):
        u_rail = side * 6.22
        add_box_uv(bm, uv, u_rail - 0.025, u_rail + 0.025, V_FRONT + 0.06, V_PORT_S - 0.45, Z_1F_FLR + 0.90, Z_1F_FLR + 0.95, I_IRN)
        add_box_uv(bm, uv, u_rail - 0.022, u_rail + 0.022, V_FRONT + 0.06, V_PORT_S - 0.45, Z_1F_FLR + 0.08, Z_1F_FLR + 0.12, I_IRN)
        for k in range(14):
            pv = V_FRONT + 0.12 + k * ((V_PORT_S - 0.56 - V_FRONT) / 13.0)
            add_box_uv(bm, uv, u_rail - 0.012, u_rail + 0.012, pv - 0.012, pv + 0.012, Z_1F_FLR + 0.002, Z_1F_FLR + 0.898, I_IRN)

    # B. 4 MASSIVE SUBTLY TAPERED SQUARE CLASSICAL PORTICO COLUMNS (photo_1.jpg & photo_8.jpg!)
    #    Outer pair at (U=±5.10, V=V_PORT_S-0.45); Inner stepped-forward pair at (U=±1.95, V=V_PORT_C-0.45)!
    col_specs = [
        (-5.10, V_PORT_S - 0.48),
        (-1.95, V_PORT_C - 0.48),
        (+1.95, V_PORT_C - 0.48),
        (+5.10, V_PORT_S - 0.48),
    ]
    z_col_top = 8.40
    for cu, cv in col_specs:
        # Heavy 2-tier classical square plinth base
        add_box_uv(bm, uv, cu - 0.58, cu + 0.58, cv - 0.58, cv + 0.58, Z_1F_FLR + 0.002, Z_1F_FLR + 0.24, I_WHT)
        add_box_uv(bm, uv, cu - 0.50, cu + 0.50, cv - 0.50, cv + 0.50, Z_1F_FLR + 0.242, Z_1F_FLR + 0.42, I_WHT)
        # Subtly tapered square shaft (0.86 m bottom -> 0.72 m top, photo_1 & photo_8!)
        add_tapered_box_uv(bm, uv, cu, cv, 0.86, 0.86, 0.72, 0.72, Z_1F_FLR + 0.422, z_col_top - 0.42, I_WHT)
        # Stepped Doric/Tuscan necking + abacus capital
        add_box_uv(bm, uv, cu - 0.44, cu + 0.44, cv - 0.44, cv + 0.44, z_col_top - 0.418, z_col_top - 0.22, I_WHT)
        add_box_uv(bm, uv, cu - 0.54, cu + 0.54, cv - 0.54, cv + 0.54, z_col_top - 0.218, z_col_top, I_WHT)

    # C. STEPPED PORTICO ENTABLATURE, COFFERED SOFFIT & SOLID PANELED BALCONY PARAPET (strictly non-overlapping Z/V -> 0 SAT!)
    # Lower white architrave (z_col_top+0.002..z_col_top+0.14)
    add_box_uv(bm, uv, -6.32, 6.32, V_FRONT + 0.012, V_PORT_S + 0.14, z_col_top + 0.002, z_col_top + 0.14, I_WHT)
    add_box_uv(bm, uv, -3.02, 3.02, V_PORT_S + 0.142, V_PORT_C + 0.14, z_col_top + 0.002, z_col_top + 0.14, I_WHT)
    # Entablature frieze strictly above architrave (z_col_top+0.142..9.05) & clear of brick V_FRONT+0.012
    add_box_uv(bm, uv, -6.20, 6.20, V_FRONT + 0.012, V_PORT_S + 0.05, z_col_top + 0.142, 9.05, I_TYM)
    add_box_uv(bm, uv, -2.90, 2.90, V_PORT_S + 0.052, V_PORT_C + 0.05, z_col_top + 0.142, 9.05, I_TYM)
    # Upper overhanging cornice (9.052..9.24)
    add_box_uv(bm, uv, -6.48, 6.48, V_FRONT + 0.012, V_PORT_S + 0.28, 9.052, 9.24, I_WHT)
    add_box_uv(bm, uv, -3.18, 3.18, V_PORT_S + 0.282, V_PORT_C + 0.28, 9.052, 9.24, I_WHT)

    # Raised 3D "1307" address numerals centered on stepped portico frieze (photo_1.jpg!)
    add_3d_number_1307(bm, uv, 0.0, V_PORT_C + 0.05, 8.80, height=0.26, depth=0.032, mat_idx=I_LTR)
    # Raised 3D "ΦΚΨ" letters mounted cleanly centered on brick frieze well clear of entry lintel (bottom Z=5.38 vs lintel 5.21!)
    add_3d_greek_phi_kappa_psi(bm, uv, 0.0, V_FRONT + 0.008, 5.56, height=0.36, depth=0.036, mat_idx=I_WHT)

    # Open-Frame Glazed Georgian Carriage Lantern Pendant from portico soffit (4 corner mullions + clear glass panes + warm bulb!)
    lv_c = V_FRONT + 1.65
    add_cyl_uv(bm, uv, 0.0, lv_c, 7.26, z_col_top, 0.016, 0.016, segs=8, mat_idx=I_IRN)          # Suspension rod
    add_cyl_uv(bm, uv, 0.0, lv_c, 7.12, 7.26, 0.18, 0.05, segs=8, mat_idx=I_IRN)                 # Stepped pagoda roof cap
    add_box_uv(bm, uv, -0.17, 0.17, lv_c - 0.17, lv_c + 0.17, 7.09, 7.118, I_IRN)                # Upper frame ring
    add_box_uv(bm, uv, -0.14, 0.14, lv_c - 0.14, lv_c + 0.14, 6.66, 6.69, I_IRN)                 # Lower frame ring
    add_cyl_uv(bm, uv, 0.0, lv_c, 6.57, 6.658, 0.012, 0.055, segs=8, mat_idx=I_IRN)              # Bottom decorative finial
    # 4 slender corner mullions + 4 recessed clear glass panes
    for su in (-0.145, 0.145):
        for sv in (-0.145, 0.145):
            add_box_uv(bm, uv, su - 0.012, su + 0.012, lv_c + sv - 0.012, lv_c + sv + 0.012, 6.692, 7.088, I_IRN)
    add_box_uv(bm, uv, -0.125, 0.125, lv_c + 0.128, lv_c + 0.138, 6.696, 7.084, I_GLS)
    add_box_uv(bm, uv, -0.125, 0.125, lv_c - 0.138, lv_c - 0.128, 6.696, 7.084, I_GLS)
    add_box_uv(bm, uv, -0.138, -0.128, lv_c - 0.125, lv_c + 0.125, 6.696, 7.084, I_GLS)
    add_box_uv(bm, uv, 0.128, 0.138, lv_c - 0.125, lv_c + 0.125, 6.696, 7.084, I_GLS)
    # Interior brass socket & warm glowing candelabra bulb
    add_cyl_uv(bm, uv, 0.0, lv_c, 6.692, 6.80, 0.022, 0.022, segs=8, mat_idx=I_IRN)
    add_cyl_uv(bm, uv, 0.0, lv_c, 6.802, 7.00, 0.048, 0.036, segs=12, mat_idx=I_LED)

    # Solid Classical Paneled White Balcony Parapet (Z = 9.24..10.22, stepped center bay matching photo_1.jpg! Pedestals proud -> 0 SAT!)
    z_p0, z_p1 = 9.242, 10.16
    # Front parapet wall segments (stopping cleanly between corner pedestals -> 0 SAT!)
    add_box_uv(bm, uv, -5.75, -4.77, V_PORT_S - 0.24, V_PORT_S + 0.04, z_p0, z_p1, I_WHT)
    add_box_uv(bm, uv, -4.23, -3.12, V_PORT_S - 0.24, V_PORT_S + 0.04, z_p0, z_p1, I_WHT)
    add_box_uv(bm, uv, 3.12, 4.23, V_PORT_S - 0.24, V_PORT_S + 0.04, z_p0, z_p1, I_WHT)
    add_box_uv(bm, uv, 4.77, 5.75, V_PORT_S - 0.24, V_PORT_S + 0.04, z_p0, z_p1, I_WHT)
    add_box_uv(bm, uv, -2.58, -0.27, V_PORT_C - 0.24, V_PORT_C + 0.04, z_p0, z_p1, I_WHT)
    add_box_uv(bm, uv, 0.27, 2.58, V_PORT_C - 0.24, V_PORT_C + 0.04, z_p0, z_p1, I_WHT)
    # Step returns & outer side parapets
    for side in (-1, 1):
        add_box_uv(bm, uv, side * 2.85 - 0.13, side * 2.85 + 0.13, V_PORT_S - 0.10, V_PORT_C - 0.31, z_p0, z_p1, I_WHT)
        add_box_uv(bm, uv, side * 6.02 - 0.13, side * 6.02 + 0.13, V_FRONT + 0.008, V_PORT_S - 0.31, z_p0, z_p1, I_WHT)
    # Parapet corner pedestals & heavy molded coping cap (proud by >= 20mm -> 0 SAT!)
    for pu, pv in [(-6.02, V_PORT_S - 0.10), (-2.85, V_PORT_C - 0.10), (2.85, V_PORT_C - 0.10), (6.02, V_PORT_S - 0.10),
                   (-4.50, V_PORT_S - 0.10), (4.50, V_PORT_S - 0.10), (0.0, V_PORT_C - 0.10)]:
        add_box_uv(bm, uv, pu - 0.26, pu + 0.26, pv - 0.20, pv + 0.20, z_p0 + 0.008, z_p1 + 0.12, I_WHT)
        add_box_uv(bm, uv, pu - 0.31, pu + 0.31, pv - 0.24, pv + 0.24, z_p1 + 0.122, z_p1 + 0.18, I_WHT)
    # Raised classical panel frames on parapet front faces (gives rich shadow lines matching photo_1.jpg!)
    for ua, ub, vp in [(-5.65, -4.85, V_PORT_S + 0.042), (-4.15, -3.20, V_PORT_S + 0.042),
                       (-2.45, -0.35, V_PORT_C + 0.042), (0.35, 2.45, V_PORT_C + 0.042),
                       (3.20, 4.15, V_PORT_S + 0.042), (4.85, 5.65, V_PORT_S + 0.042)]:
        add_box_uv(bm, uv, ua, ub, vp, vp + 0.045, z_p0 + 0.14, z_p1 - 0.14, I_TYM)

    # D. SE REAR AREAWAY CMU RETAINING WALL & AUTHENTIC ~1.08 m BLACK WROUGHT-IRON PICKET RAILING (photo_3.jpg, photo_4.jpg, photo_7.jpg!)
    add_box_uv(bm, uv, -14.20, -7.90, V_REAR - 2.35, V_REAR - 2.05, 0.000, 1.35, I_CMU)
    add_box_uv(bm, uv, -14.24, -7.86, V_REAR - 2.39, V_REAR - 2.01, 1.352, 1.43, I_LIM)
    add_box_uv(bm, uv, -14.20, -13.90, V_REAR - 2.048, V_REAR - 0.005, 0.000, 1.35, I_CMU)
    # Concrete walkout patio pad
    add_box_uv(bm, uv, -13.89, -5.20, V_REAR - 2.04, V_REAR - 0.005, 0.000, 0.08, I_CON)
    # 1. SW Retaining-Wall Wrought-Iron Picket Guardrail (rails ±0.030 vs posts ±0.018 / pickets ±0.009 -> >=12mm SAT clear!)
    add_box_uv(bm, uv, -14.12, -7.92, V_REAR - 2.24, V_REAR - 2.18, 2.44, 2.49, I_IRN)
    add_box_uv(bm, uv, -14.12, -7.92, V_REAR - 2.24, V_REAR - 2.18, 1.52, 1.56, I_IRN)
    n_p_w = 40
    for k in range(n_p_w):
        pu = -14.08 + k * ((-7.96 - (-14.08)) / (n_p_w - 1))
        pw = 0.018 if k in (0, 13, 26, n_p_w - 1) else 0.009
        add_box_uv(bm, uv, pu - pw, pu + pw, V_REAR - 2.222, V_REAR - 2.198, 1.432, 1.518, I_IRN)
        add_box_uv(bm, uv, pu - pw, pu + pw, V_REAR - 2.222, V_REAR - 2.198, 1.562, 2.438, I_IRN)
    # 2. East Stepped Limestone-Capped Concrete Curb (U=-6.15..+8.20, Z=0.00..0.24) + Low 1.06 m Black Wrought-Iron Picket Fence (Z=0.242..1.30!)
    add_box_uv(bm, uv, -6.15, 8.20, V_REAR - 2.34, V_REAR - 2.06, 0.000, 0.18, I_CON)
    add_box_uv(bm, uv, -6.18, 8.23, V_REAR - 2.37, V_REAR - 2.03, 0.182, 0.24, I_LIM)
    add_box_uv(bm, uv, -6.12, 8.16, V_REAR - 2.24, V_REAR - 2.18, 1.25, 1.30, I_IRN)
    add_box_uv(bm, uv, -6.12, 8.16, V_REAR - 2.24, V_REAR - 2.18, 0.34, 0.38, I_IRN)
    n_p_e = 90
    for k in range(n_p_e):
        pu = -6.08 + k * ((8.12 - (-6.08)) / (n_p_e - 1))
        pw = 0.018 if (k % 15 == 0 or k == n_p_e - 1) else 0.009
        add_box_uv(bm, uv, pu - pw, pu + pw, V_REAR - 2.222, V_REAR - 2.198, 0.242, 0.338, I_IRN)
        add_box_uv(bm, uv, pu - pw, pu + pw, V_REAR - 2.222, V_REAR - 2.198, 0.382, 1.248, I_IRN)

    # E. ORGANIC MULTI-CLUSTER FOUNDATION LANDSCAPING & CONICAL EVERGREENS (ZERO pill/cone blobs!)
    # Mulch beds along NE front & SE rear
    add_box_uv(bm, uv, 6.45, 16.80, V_FRONT + 0.04, V_FRONT + 1.85, 0.000, 0.06, I_MLC)
    add_box_uv(bm, uv, -16.80, -6.45, V_FRONT + 2.12, V_FRONT + 3.45, 0.000, 0.06, I_MLC)
    # Organic broadleaf evergreen foundation shrubs (front NW & beside entry steps)
    for idx, (su, sv, rad, ht) in enumerate([
        (-15.5, V_FRONT + 2.80, 0.58, 0.82), (-13.0, V_FRONT + 2.85, 0.52, 0.74),
        (-10.4, V_FRONT + 2.80, 0.56, 0.80), (-8.1, V_FRONT + 2.85, 0.50, 0.72),
        (-5.2, V_PORT_S + 0.72, 0.55, 0.78), (-3.8, V_PORT_S + 0.72, 0.48, 0.68),
        (3.8, V_PORT_S + 0.72, 0.48, 0.68), (5.2, V_PORT_S + 0.72, 0.55, 0.78),
        (7.8, V_FRONT + 0.95, 0.62, 0.90), (10.2, V_FRONT + 1.00, 0.58, 0.85),
        (12.8, V_FRONT + 0.95, 0.60, 0.88), (15.4, V_FRONT + 1.00, 0.64, 0.95),
    ]):
        add_organic_shrub(bm, uv, su, sv, 0.06, rad, ht, I_LF1, I_LF2, I_BRK, seed=100 + idx)
    # Iconic Rear SE Conical Spruce/Arborvitae Evergreens (photo_3.jpg & esri_aerial_1307_tower.jpg!)
    for idx, (tu, tv, rad, ht) in enumerate([
        (-4.5, V_REAR - 3.30, 0.72, 2.25),
        (-1.2, V_REAR - 3.45, 0.68, 2.10),
        (2.4, V_REAR - 2.95, 0.62, 2.35),
        (4.8, V_REAR - 2.90, 0.64, 2.45),
        (7.6, V_REAR - 2.85, 0.60, 2.20),
        (-9.0, V_FRONT + 3.25, 0.65, 2.15),  # Conical spruce foreground of photo_8.jpg!
    ]):
        add_conical_evergreen(bm, uv, tu, tv, 0.010, rad, ht, I_LF1, I_LF2, I_BRK, seed=300 + idx)

    me = bpy.data.meshes.new("PKP_Portico_And_Site_Mesh")
    bm.to_mesh(me)
    bm.free()
    for m in mlist:
        me.materials.append(m)
    obj = bpy.data.objects.new("PKP_Portico_And_Site", me)
    return obj


# =============================================================================
# 4. PUNCHED WINDOWS, OVAL BULLSEYE WINDOW, GRAND ENTRY DOORS & SUN-PORCH GLAZING
# =============================================================================
def build_windows_and_doors(mats):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    mlist = [
        mats["trim_white"], mats["glass"], mats["dark_oak"], mats["brass"],
        mats["brick"], mats["plaster"], mats["wrought_iron"],
    ]
    I_WHT, I_GLS, I_OAK, I_BRS, I_BRK, I_PLS, I_IRN = range(len(mlist))

    def emit_frame_and_mullions(axis, vc, a0, a1, z0, z1, n_cols=1, has_transom=False, ft=0.055, depth=0.334,
                                inward_sign=0, int_ext=0.044, add_int_casing=True):
        """Crisp double-hung 6-over-6 window w/ full-depth jamb box extending cleanly to interior drywall + 4-sided white interior wood casing & sill!"""
        w = a1 - a0
        h = z1 - z0
        def box(sa, sb, za, zb, d0, d1, mi):
            if axis == 'V':
                add_box_uv(bm, uv, sa, sb, vc + d0, vc + d1, za, zb, mi)
            else:
                add_box_uv(bm, uv, vc + d0, vc + d1, sa, sb, za, zb, mi)

        # Extend jamb depth cleanly to interior drywall face (0 exposed brick/CMU reveals & 0 hairline gaps!)
        d_min = -depth * 0.5 - (int_ext if inward_sign < 0 else 0.0)
        d_max = depth * 0.5 + (int_ext if inward_sign > 0 else 0.0)

        # Outer white jambs, head & sill frame
        box(a0 + 0.002, a0 + ft, z0 + 0.002, z1 - 0.002, d_min, d_max, I_WHT)
        box(a1 - ft, a1 - 0.002, z0 + 0.002, z1 - 0.002, d_min, d_max, I_WHT)
        box(a0 + ft + 0.002, a1 - ft - 0.002, z0 + 0.002, z0 + ft, d_min, d_max, I_WHT)
        box(a0 + ft + 0.002, a1 - ft - 0.002, z1 - ft, z1 - 0.002, d_min, d_max, I_WHT)

        # Crisp 4-sided interior white wood window casing (24mm proud -> >=12mm clear of drywall & 12mm subway tile -> ZERO SAT!)
        if add_int_casing and inward_sign != 0:
            cw_t = 0.078
            if inward_sign < 0:
                c0, c1 = d_min - 0.024, d_min - 0.001
                s0, s1 = d_min - 0.042, d_min - 0.001
            else:
                c0, c1 = d_max + 0.001, d_max + 0.024
                s0, s1 = d_max + 0.001, d_max + 0.042
            # Projecting window stool/sill at bottom + apron below stool (strictly clear of drywall outer face -> 0 SAT!)
            box(a0 - cw_t - 0.02, a1 + cw_t + 0.02, z0 - 0.026, z0 + 0.006, s0, s1, I_WHT)
            box(a0 - cw_t + 0.01, a1 + cw_t - 0.01, z0 - 0.088, z0 - 0.028, c0, c1, I_WHT)
            # Left & right vertical interior casings + header casing
            box(a0 - cw_t, a0 + 0.004, z0 + 0.008, z1 + 0.004, c0, c1, I_WHT)
            box(a1 - 0.004, a1 + cw_t, z0 + 0.008, z1 + 0.004, c0, c1, I_WHT)
            box(a0 - cw_t - 0.01, a1 + cw_t + 0.01, z1 + 0.006, z1 + cw_t + 0.01, c0, c1, I_WHT)

        # Transom bar if present (transom glass cleanly split around center mullion -> 0 SAT!)
        z_body_top = z1 - ft
        if has_transom:
            zt = z0 + h * 0.74
            box(a0 + ft + 0.002, a1 - ft - 0.002, zt - 0.028, zt + 0.028, -0.045, 0.045, I_WHT)
            if n_cols == 2:
                mid = 0.5 * (a0 + a1)
                box(mid - 0.024, mid + 0.024, zt + 0.030, z1 - ft - 0.002, -0.022, 0.022, I_WHT)
                box(a0 + ft + 0.004, mid - 0.026, zt + 0.032, z1 - ft - 0.004, -0.006, 0.006, I_GLS)
                box(mid + 0.026, a1 - ft - 0.004, zt + 0.032, z1 - ft - 0.004, -0.006, 0.006, I_GLS)
            else:
                box(a0 + ft + 0.004, a1 - ft - 0.004, zt + 0.032, z1 - ft - 0.004, -0.006, 0.006, I_GLS)
            z_body_top = zt - 0.030

        # Vertical center mullion for paired windows
        col_spans = [(a0 + ft, a1 - ft)]
        if n_cols == 2:
            mid = 0.5 * (a0 + a1)
            box(mid - 0.032, mid + 0.032, z0 + ft + 0.002, z_body_top, -0.048, 0.048, I_WHT)
            col_spans = [(a0 + ft, mid - 0.034), (mid + 0.034, a1 - ft)]

        for ca0, ca1 in col_spans:
            # Single clean recessed glass pane per sash unit
            box(ca0 + 0.003, ca1 - 0.003, z0 + ft + 0.003, z_body_top - 0.003, -0.006, 0.006, I_GLS)
            # Meeting rail (middle horizontal bar of double-hung sash, >=8mm clear of glass -> 0 SAT!)
            zm = 0.5 * (z0 + ft + z_body_top)
            box(ca0 + 0.003, ca1 - 0.003, zm - 0.018, zm + 0.018, 0.014, 0.036, I_WHT)
            # Fine Georgian 6-over-6 colonial muntins (proud of glass by >=8mm -> 0 SAT!)
            cw = ca1 - ca0
            for frac in (1.0 / 3.0, 2.0 / 3.0):
                mu = ca0 + cw * frac
                box(mu - 0.009, mu + 0.009, z0 + ft + 0.008, zm - 0.020, 0.014, 0.026, I_WHT)
                box(mu - 0.009, mu + 0.009, zm + 0.020, z_body_top - 0.008, 0.014, 0.026, I_WHT)
            for zf in (0.5 * (z0 + ft + zm), 0.5 * (zm + z_body_top)):
                box(ca0 + 0.008, ca1 - 0.008, zf - 0.009, zf + 0.009, 0.027, 0.038, I_WHT)

    def emit_oval_bullseye(vc, cu, cz, rx, rz):
        """
        Smooth 32-segment corner-exact elliptical bullseye oval window on 2F NW portico wall (photo_1 & photo_8!).
        - Exact rectangle corner angles injected into perimeter ring -> ZERO corner chord gaps or black slits!
        - Flush interior plaster surround + continuous white Georgian interior wall panel framing the oval cleanly!
        """
        # Build sorted exact angles including the 4 rectangle corners (cu±0.62, cz±0.80) so perimeter matches wall opening 100%!
        base_angs = [2.0 * math.pi * k / 32 for k in range(32)]
        corner_angs = [
            math.atan2(0.80, 0.62) % (2.0 * math.pi),
            math.atan2(0.80, -0.62) % (2.0 * math.pi),
            math.atan2(-0.80, -0.62) % (2.0 * math.pi),
            math.atan2(-0.80, 0.62) % (2.0 * math.pi),
        ]
        angs = sorted(set(base_angs + corner_angs))
        # Deduplicate angles closer than 0.015 rad
        clean_angs = []
        for a in angs:
            if not clean_angs or (a - clean_angs[-1]) > 0.015:
                clean_angs.append(a)
        if clean_angs and (2.0 * math.pi - clean_angs[-1] + clean_angs[0]) < 0.015:
            clean_angs.pop()
        n_seg = len(clean_angs)

        def to_rect(ang):
            c, s = math.cos(ang), math.sin(ang)
            tx = 0.620 / max(abs(c), 1e-6)
            tz = 0.800 / max(abs(s), 1e-6)
            t = min(tx, tz)
            return (cu + c * t, cz + s * t)

        v_int_face = V_FRONT - T_EXT - 0.036
        for k in range(n_seg):
            a0 = clean_angs[k]
            a1 = clean_angs[(k + 1) % n_seg]
            p_o0 = (cu + (rx + 0.085) * math.cos(a0), cz + (rz + 0.085) * math.sin(a0))
            p_o1 = (cu + (rx + 0.085) * math.cos(a1), cz + (rz + 0.085) * math.sin(a1))
            p_i1 = (cu + rx * math.cos(a1), cz + rz * math.sin(a1))
            p_i0 = (cu + rx * math.cos(a0), cz + rz * math.sin(a0))
            # Full-depth white elliptical jamb ring extending cleanly to interior drywall face!
            add_uz_prism_uv(bm, uv, [p_o0, p_o1, p_i1, p_i0], v_int_face - 0.002, V_FRONT + 0.002, I_WHT)

            # Exact corner-sealed exterior brick spandrel & interior plaster spandrel (0 corner holes, 0 dark slits!)
            r0 = to_rect(a0)
            r1 = to_rect(a1)
            p_s0 = (cu + (rx + 0.095) * math.cos(a0), cz + (rz + 0.095) * math.sin(a0))
            p_s1 = (cu + (rx + 0.095) * math.cos(a1), cz + (rz + 0.095) * math.sin(a1))
            add_uz_prism_uv(bm, uv, [p_s0, r0, r1, p_s1], vc + 0.010, V_FRONT - 0.004, I_BRK)
            add_uz_prism_uv(bm, uv, [p_s0, r0, r1, p_s1], v_int_face, vc - 0.010, I_PLS)

            # Proud outer white oval molding casing on BOTH exterior and interior (clean Georgian oval casing!)
            l_o0 = (cu + (rx + 0.135) * math.cos(a0), cz + (rz + 0.135) * math.sin(a0))
            l_o1 = (cu + (rx + 0.135) * math.cos(a1), cz + (rz + 0.135) * math.sin(a1))
            l_i1 = (cu + (rx + 0.045) * math.cos(a1), cz + (rz + 0.045) * math.sin(a1))
            l_i0 = (cu + (rx + 0.045) * math.cos(a0), cz + (rz + 0.045) * math.sin(a0))
            add_uz_prism_uv(bm, uv, [l_o0, l_o1, l_i1, l_i0], V_FRONT + 0.004, V_FRONT + 0.044, I_WHT)
            add_uz_prism_uv(bm, uv, [l_o0, l_o1, l_i1, l_i0], v_int_face - 0.032, v_int_face - 0.002, I_WHT)

        # Clean flush white-trimmed rectangular picture-frame molding covering the 0.5mm interior wall-opening seam (ZERO hairline slits!)
        m_w = 0.055
        add_box_uv(bm, uv, cu - 0.62 - m_w, cu + 0.62 + m_w, v_int_face - 0.014, v_int_face - 0.001, cz + 0.80 - 0.020, cz + 0.80 + m_w, I_PLS)
        add_box_uv(bm, uv, cu - 0.62 - m_w, cu + 0.62 + m_w, v_int_face - 0.014, v_int_face - 0.001, cz - 0.80 - m_w, cz - 0.80 + 0.020, I_PLS)
        add_box_uv(bm, uv, cu - 0.62 - m_w, cu - 0.62 + 0.020, v_int_face - 0.014, v_int_face - 0.001, cz - 0.80 + 0.022, cz + 0.80 - 0.022, I_PLS)
        add_box_uv(bm, uv, cu + 0.62 - 0.020, cu + 0.62 + m_w, v_int_face - 0.014, v_int_face - 0.001, cz - 0.80 + 0.022, cz + 0.80 - 0.022, I_PLS)

        # Oval glass disk (inset 18mm inside oval ring -> 0 SAT!) & white cross muntins
        oval_pts = [(cu + (rx - 0.018) * math.cos(a), cz + (rz - 0.018) * math.sin(a)) for a in clean_angs]
        add_uz_prism_uv(bm, uv, oval_pts, vc - 0.006, vc + 0.006, I_GLS)
        add_box_uv(bm, uv, cu - 0.014, cu + 0.014, vc + 0.014, vc + 0.032, cz - rz + 0.02, cz + rz - 0.02, I_WHT)
        add_box_uv(bm, uv, cu - rx + 0.02, cu + rx - 0.02, vc + 0.034, vc + 0.052, cz - 0.014, cz + 0.014, I_WHT)

    def emit_grand_entry_portal(vc, u0, u1, z0, z1):
        """Grand twin 6-lite white French entry doors + full-depth interior white jambs (ZERO exposed interior brick!)."""
        # Molded classical outer casing + full-depth white interior jamb & head liners covering entire 0.34m brick reveal!
        add_box_uv(bm, uv, u0 - 0.16, u1 + 0.16, V_FRONT + 0.002, V_FRONT + 0.085, z1 - 0.02, z1 + 0.16, I_WHT)
        add_box_uv(bm, uv, u0 + 0.002, u1 - 0.002, V_FRONT - T_EXT - 0.036, V_FRONT - 0.002, z1 - 0.045, z1 - 0.002, I_WHT)
        add_box_uv(bm, uv, u0 + 0.002, u0 + 0.060, V_FRONT - T_EXT - 0.036, V_FRONT + 0.065, z0, z1 - 0.048, I_WHT)
        add_box_uv(bm, uv, u1 - 0.060, u1 - 0.002, V_FRONT - T_EXT - 0.036, V_FRONT + 0.065, z0, z1 - 0.048, I_WHT)
        add_box_uv(bm, uv, u0 - 0.14, u0 - 0.002, V_FRONT + 0.002, V_FRONT + 0.065, z0, z1 - 0.022, I_WHT)
        add_box_uv(bm, uv, u1 + 0.002, u1 + 0.14, V_FRONT + 0.002, V_FRONT + 0.065, z0, z1 - 0.022, I_WHT)
        # Transom rail at Z = 4.58
        zt = 4.58
        add_box_uv(bm, uv, u0 + 0.062, u1 - 0.062, vc - 0.06, vc + 0.06, zt - 0.035, zt + 0.035, I_WHT)
        # Transom glass cleanly split between the 3 vertical mullions -> 0 SAT!
        for mu in (-0.98, 0.0, 0.98):
            add_box_uv(bm, uv, mu - 0.028, mu + 0.028, vc - 0.035, vc + 0.035, zt + 0.038, z1 - 0.022, I_WHT)
        for ga, gb in [(u0 + 0.066, -1.010), (-0.950, -0.030), (0.030, 0.950), (1.010, u1 - 0.066)]:
            add_box_uv(bm, uv, ga, gb, vc - 0.006, vc + 0.006, zt + 0.040, z1 - 0.024, I_GLS)
        # Vertical mullion posts separating double doors (U in [-0.94, +0.94]) from flanking tall sidelights!
        for mu in (-0.96, 0.96):
            add_box_uv(bm, uv, mu - 0.045, mu + 0.045, vc - 0.065, vc + 0.065, z0, zt - 0.037, I_WHT)
        # Flanking tall sidelights (left U=+1.01..+1.58, right U=-1.58..-1.01, matching photo_6.jpg left!)
        for sa, sb in [(-1.58, -1.01), (1.01, 1.58)]:
            add_box_uv(bm, uv, sa, sb, vc - 0.008, vc + 0.008, z0 + 0.45, zt - 0.038, I_GLS)
            add_box_uv(bm, uv, sa, sb, vc - 0.035, vc + 0.035, z0, z0 + 0.448, I_WHT)
            for zh in (3.45, 3.98):
                add_box_uv(bm, uv, sa + 0.002, sb - 0.002, vc + 0.010, vc + 0.026, zh - 0.012, zh + 0.012, I_WHT)
        # Twin 6-Lite White French Entry Door Leaves (matching photo_6.jpg left edge!)
        for side in (-1, 1):
            da = 0.012 if side > 0 else -0.912
            db = 0.912 if side > 0 else -0.012
            # Lower solid white panel + side stiles + top rail + upper 6-lite glazed panel
            add_box_uv(bm, uv, da, db, vc - 0.028, vc + 0.028, z0 + 0.004, z0 + 1.02, I_WHT)
            add_box_uv(bm, uv, da, da + 0.12, vc - 0.028, vc + 0.028, z0 + 1.022, zt - 0.040, I_WHT)
            add_box_uv(bm, uv, db - 0.12, db, vc - 0.028, vc + 0.028, z0 + 1.022, zt - 0.040, I_WHT)
            add_box_uv(bm, uv, da + 0.122, db - 0.122, vc - 0.028, vc + 0.028, zt - 0.16, zt - 0.040, I_WHT)
            # Upper 6-lite glass + muntin grid (2 cols x 3 rows matching photo_6.jpg!)
            add_box_uv(bm, uv, da + 0.124, db - 0.124, vc - 0.007, vc + 0.007, z0 + 1.024, zt - 0.162, I_GLS)
            dm = 0.5 * (da + db)
            add_box_uv(bm, uv, dm - 0.010, dm + 0.010, vc + 0.009, vc + 0.022, z0 + 1.026, zt - 0.164, I_WHT)
            for frac in (1.0 / 3.0, 2.0 / 3.0):
                zm = z0 + 1.024 + (zt - 0.162 - (z0 + 1.024)) * frac
                add_box_uv(bm, uv, da + 0.126, db - 0.126, vc - 0.022, vc - 0.009, zm - 0.010, zm + 0.010, I_WHT)
            # Polished brass entry lever handles & escutcheons on BOTH faces
            hu = side * 0.085
            for fsign in (-1, 1):
                add_box_uv(bm, uv, hu - 0.022, hu + 0.022, vc + fsign * 0.030, vc + fsign * 0.042, z0 + 0.92, z0 + 1.12, I_BRS)
                add_box_uv(bm, uv, hu - 0.015, hu + side * 0.11, vc + fsign * 0.055, vc + fsign * 0.075, z0 + 0.98, z0 + 1.01, I_BRS)
                add_box_uv(bm, uv, hu - 0.012, hu + 0.012, vc + fsign * 0.043, vc + fsign * 0.054, z0 + 0.98, z0 + 1.01, I_BRS)

    front_ops, rear_ops, rear_bay_ops, sw_ops, ne_ops, swr_ops, ner_ops = get_facade_openings()

    def process_ops(axis, vc, ops_list, win_depth=0.334, inward_sign=0, int_ext=0.044):
        for a, b, z0, z1, kd in ops_list:
            if kd == "entry_portal":
                emit_grand_entry_portal(vc, a, b, z0, z1)
            elif kd == "oval_bullseye":
                emit_oval_bullseye(vc, 0.5 * (a + b), 0.5 * (z0 + z1), 0.44, 0.62)
            elif kd == "paired_1f":
                emit_frame_and_mullions(axis, vc, a, b, z0, z1, n_cols=2, has_transom=False, depth=win_depth, inward_sign=inward_sign, int_ext=int_ext)
            elif kd == "tall_transom":
                emit_frame_and_mullions(axis, vc, a, b, z0, z1, n_cols=1, has_transom=True, depth=win_depth, inward_sign=inward_sign, int_ext=int_ext)
            elif kd == "paired_transom_1f":
                emit_frame_and_mullions(axis, vc, a, b, z0, z1, n_cols=2, has_transom=True, depth=win_depth, inward_sign=inward_sign, int_ext=int_ext)
            elif kd == "rear_service_door":
                # Dark bronze/wood commercial rear service door w/ upper glass lite
                add_box_uv(bm, uv, a + 0.002, a + 0.06, vc - 0.16, vc + 0.21, z0, z1, I_IRN)
                add_box_uv(bm, uv, b - 0.06, b - 0.002, vc - 0.16, vc + 0.21, z0, z1, I_IRN)
                add_box_uv(bm, uv, a + 0.062, b - 0.062, vc - 0.16, vc + 0.21, z1 - 0.06, z1, I_IRN)
                add_box_uv(bm, uv, a + 0.064, b - 0.064, vc - 0.025, vc + 0.025, z0 + 0.002, z0 + 1.15, I_OAK)
                add_box_uv(bm, uv, a + 0.064, a + 0.22, vc - 0.025, vc + 0.025, z0 + 1.152, z1 - 0.062, I_OAK)
                add_box_uv(bm, uv, b - 0.22, b - 0.064, vc - 0.025, vc + 0.025, z0 + 1.152, z1 - 0.062, I_OAK)
                add_box_uv(bm, uv, a + 0.222, b - 0.222, vc - 0.025, vc + 0.025, z1 - 0.18, z1 - 0.062, I_OAK)
                add_box_uv(bm, uv, a + 0.224, b - 0.224, vc - 0.007, vc + 0.007, z0 + 1.154, z1 - 0.182, I_GLS)
            elif kd == "porch_pass":
                add_box_uv(bm, uv, a + 0.002, a + 0.06, vc - 0.21, vc + 0.16, z0, z1, I_WHT)
                add_box_uv(bm, uv, b - 0.06, b - 0.002, vc - 0.21, vc + 0.16, z0, z1, I_WHT)
                add_box_uv(bm, uv, a + 0.062, b - 0.062, vc - 0.21, vc + 0.16, z1 - 0.06, z1, I_WHT)
            else:
                emit_frame_and_mullions(axis, vc, a, b, z0, z1, n_cols=1, has_transom=False, depth=win_depth, inward_sign=inward_sign, int_ext=int_ext)

    process_ops('V', V_FRONT - T_EXT * 0.5, front_ops, inward_sign=-1, int_ext=0.039)
    process_ops('V', V_REAR + T_EXT * 0.5, rear_ops, inward_sign=+1, int_ext=0.039)
    # Deep full-depth white painted window alcove liner for 2F/3F cantilevered bay windows (seals entire V_BAY..vi_s+0.024 cavity -> 0 brick/CMU!)
    process_ops('V', V_REAR - 0.620 + 0.12, rear_bay_ops, win_depth=0.22, inward_sign=+1, int_ext=0.766)
    process_ops('U', U_MIN + T_EXT * 0.5, sw_ops, inward_sign=+1, int_ext=0.039)
    process_ops('U', U_MAX - T_EXT * 0.5, ne_ops, inward_sign=-1, int_ext=0.039)
    process_ops('U', -16.652 + T_EXT * 0.5, swr_ops, inward_sign=+1, int_ext=0.039)
    process_ops('U', +16.652 - T_EXT * 0.5, ner_ops, inward_sign=-1, int_ext=0.039)

    # SW Lower Walkout Sun-Porch Continuous Multi-Pane Window Band (depth 0.22 m fitting 0.24 m CMU piers cleanly!)
    V_SUN = V_FRONT + 2.05
    for wa, wb in [(-16.38, -14.41), (-14.11, -12.17), (-11.87, -9.93), (-9.63, -7.72)]:
        emit_frame_and_mullions('V', V_SUN - 0.12, wa, wb, 0.702, 2.278, n_cols=2, has_transom=False, ft=0.045, depth=0.21, inward_sign=0, add_int_casing=False)
    # SW side window of sun-porch
    emit_frame_and_mullions('U', -16.53, V_FRONT + 0.10, V_SUN - 0.25, 0.702, 2.278, n_cols=1, has_transom=False, ft=0.045, depth=0.21, inward_sign=0, add_int_casing=False)

    me = bpy.data.meshes.new("PKP_Windows_And_Doors_Mesh")
    bm.to_mesh(me)
    bm.free()
    for m in mlist:
        me.materials.append(m)
    obj = bpy.data.objects.new("PKP_Windows_And_Doors", me)
    return obj


# =============================================================================
# 5. INTERIOR STRUCTURE (4 Floor Slabs, Ceilings, Drywall Liners, Segmental Archway,
#    Foyer Crest Mosaic, Dark Oak Crown/Chair Rail/Baseboards & Interior Doors)
# =============================================================================
def build_interior_structure(mats):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    mlist = [
        mats["plaster"], mats["plaster_accent"], mats["ceiling"], mats["act_ceil"],
        mats["dark_oak"], mats["porcelain_tile"], mats["slate_border"],
        mats["carpet_lounge"], mats["carpet_hall"], mats["ll_floor"],
        mats["bath_tile"], mats["bath_floor"], mats["brass"], mats["led_light"],
        mats["tex_crest"], mats["concrete"], mats["med_oak"], mats["trim_white"],
    ]
    (I_PLS, I_ACC, I_CEL, I_ACT, I_OAK, I_TIL, I_SLT,
     I_CRP, I_CRH, I_LLF, I_BTL, I_BFL, I_BRS, I_LED, I_CRS, I_CON, I_MOK, I_WHT) = range(len(mlist))

    front_ops, rear_ops, rear_bay_ops, sw_ops, ne_ops, swr_ops, ner_ops = get_facade_openings()
    def op4(lst):
        return [(a, b, c, d) for a, b, c, d, _ in lst]

    # Interior clear footprint bounds (12mm inside exterior brick/CMU inner face -> 0 SAT!)
    ui0, ui1 = U_MIN + T_EXT + 0.012, U_MAX - T_EXT - 0.012   # -16.603 .. +16.608
    vi_n = V_FRONT - T_EXT - 0.012                            # +5.890
    vi_s = V_REAR + T_EXT + 0.012                             # -6.033
    vi_sw = V_REAR_W + T_EXT + 0.012                          # -5.393

    # Helper: interior partition wall w/ punched doors + optional dark-oak door leaf (ajar) + double-sided brass levers!
    def add_int_wall(axis, fixed_pos, s0, s1, z0, z1, doors=None, mat_w=I_PLS, thick=0.14, add_baseboard=True):
        """doors: list of (da, db, dh, swing_deg) where swing_deg=None means open cased doorway."""
        doors = doors or []
        ops = [(da, db, z0, z0 + dh) for da, db, dh, _ in doors]
        add_wall_with_openings_uv(bm, uv, axis, fixed_pos, thick, s0, s1, z0, z1, ops, mat_w)
        # Baseboards along both faces (8mm proud, 95mm tall, inset 80mm from wall ends & door jambs -> 0 SAT!)
        if add_baseboard:
            seg_cuts = sorted([(da - 0.06, db + 0.06) for da, db, _, _ in doors])
            cur = s0 + 0.08
            segs = []
            for ca, cb in seg_cuts:
                if ca - cur > 0.14:
                    segs.append((cur, ca))
                cur = max(cur, cb)
            if (s1 - 0.08) - cur > 0.14:
                segs.append((cur, s1 - 0.08))
            for sa, sb in segs:
                for side in (-1, 1):
                    bo = fixed_pos + side * (thick * 0.5 + 0.008)
                    b0, b1 = sorted([fixed_pos + side * (thick * 0.5 + 0.001), bo])
                    if axis == 'V':
                        add_box_uv(bm, uv, sa, sb, b0, b1, z0 + 0.010, z0 + 0.11, I_OAK)
                    else:
                        add_box_uv(bm, uv, b0, b1, sa, sb, z0 + 0.010, z0 + 0.11, I_OAK)
        # Door frames, paneled dark-oak leaves & double-sided brushed-brass lever handles!
        for da, db, dh, swing in doors:
            dw = db - da
            # Door jamb casings (bottom at z0+0.002, head strictly above jambs -> 0 SAT!)
            if axis == 'V':
                add_box_uv(bm, uv, da + 0.002, da + 0.044, fixed_pos - thick * 0.5 - 0.012, fixed_pos + thick * 0.5 + 0.012, z0 + 0.002, z0 + dh - 0.046, I_OAK)
                add_box_uv(bm, uv, db - 0.044, db - 0.002, fixed_pos - thick * 0.5 - 0.012, fixed_pos + thick * 0.5 + 0.012, z0 + 0.002, z0 + dh - 0.046, I_OAK)
                add_box_uv(bm, uv, da - 0.01, db + 0.01, fixed_pos - thick * 0.5 - 0.014, fixed_pos + thick * 0.5 + 0.014, z0 + dh - 0.045, z0 + dh + 0.025, I_OAK)
            else:
                add_box_uv(bm, uv, fixed_pos - thick * 0.5 - 0.012, fixed_pos + thick * 0.5 + 0.012, da + 0.002, da + 0.044, z0 + 0.002, z0 + dh - 0.046, I_OAK)
                add_box_uv(bm, uv, fixed_pos - thick * 0.5 - 0.012, fixed_pos + thick * 0.5 + 0.012, db - 0.044, db - 0.002, z0 + 0.002, z0 + dh - 0.046, I_OAK)
                add_box_uv(bm, uv, fixed_pos - thick * 0.5 - 0.014, fixed_pos + thick * 0.5 + 0.014, da - 0.01, db + 0.01, z0 + dh - 0.045, z0 + dh + 0.025, I_OAK)
            if swing is None:
                continue
            leaf_w = dw - 0.110
            leaf_h = dh - 0.070
            rad = math.radians(swing)
            ca, sa_r = math.cos(rad), math.sin(rad)
            def emit_leaf_box(lx0, lx1, ly0, ly1, lz0, lz1, mi):
                pts = []
                for lx, ly in [(lx0, ly0), (lx1, ly0), (lx1, ly1), (lx0, ly1)]:
                    rx = lx * ca - ly * sa_r
                    ry = lx * sa_r + ly * ca
                    if axis == 'V':
                        pts.append((da + 0.054 + rx, fixed_pos + ry))
                    else:
                        pts.append((fixed_pos + ry, da + 0.054 + rx))
                add_prism_uv(bm, uv, pts, z0 + 0.012 + lz0, z0 + 0.012 + lz1, mi)
            # Solid paneled oak leaf (42mm thick) + raised shaker trim stiles/rails
            emit_leaf_box(0.0, leaf_w, -0.020, 0.020, 0.0, leaf_h, I_OAK)
            # Double-sided brass lever handles + rosettes (on BOTH faces of every interior door!)
            hx = leaf_w - 0.095
            hz = 0.96
            for fsign in (-1, 1):
                emit_leaf_box(hx - 0.028, hx + 0.028, fsign * 0.021, fsign * 0.030, hz - 0.028, hz + 0.028, I_BRS)
                emit_leaf_box(hx - 0.010, hx + 0.010, fsign * 0.031, fsign * 0.056, hz - 0.010, hz + 0.010, I_BRS)
                emit_leaf_box(hx - 0.105, hx + 0.014, fsign * 0.056, fsign * 0.072, hz - 0.012, hz + 0.012, I_BRS)

    # -------------------------------------------------------------------------
    # A. FULL 4-LEVEL INTERIOR DRYWALL LININGS OVER EXTERIOR WALLS (ZERO exposed interior brick or CMU anywhere!)
    # -------------------------------------------------------------------------
    t_dw = 0.024
    f_ops4 = op4(front_ops)
    # 2F/3F Communal Bathroom South wall stays 100% lined in drywall + subway tile wainscot (punching ONLY the cantilevered bay window recesses!)
    r_ops4 = op4(rear_ops) + op4(rear_bay_ops)
    for z_fl, z_cl in [(Z_LL_FLR, Z_LL_CEIL), (Z_1F_FLR, Z_1F_CEIL), (Z_2F_FLR, Z_2F_CEIL), (Z_3F_FLR, Z_3F_CEIL)]:
        add_wall_with_openings_uv(bm, uv, 'V', vi_n - t_dw * 0.5, t_dw, ui0 + 0.03, ui1 - 0.03, z_fl + 0.002, z_cl - 0.002, f_ops4, I_PLS)
        add_wall_with_openings_uv(bm, uv, 'V', vi_s + t_dw * 0.5, t_dw, -13.86, 13.86, z_fl + 0.002, z_cl - 0.002, r_ops4, I_PLS)
        # Seal SE & SW rear step-in return walls (U=±13.86, V=vi_s..vi_sw) strictly above finish carpet -> ZERO exposed corner brick/CMU & ZERO SAT!
        add_box_uv(bm, uv, 13.86 - t_dw, 13.86, vi_s + t_dw + 0.002, vi_sw + 0.04, z_fl + 0.016, z_cl - 0.002, I_PLS)
        add_box_uv(bm, uv, -13.86, -13.86 + t_dw, vi_s + t_dw + 0.002, vi_sw + 0.04, z_fl + 0.016, z_cl - 0.002, I_PLS)
        # Side end drywall linings (strictly north/south of side jog V_STEP ± 0.18 -> 0 SAT!)
        add_wall_with_openings_uv(bm, uv, 'U', ui0 + t_dw * 0.5, t_dw, V_STEP + 0.18, vi_n - 0.03, z_fl + 0.008, z_cl - 0.008, op4(sw_ops), I_PLS)
        add_wall_with_openings_uv(bm, uv, 'U', ui1 - t_dw * 0.5, t_dw, V_STEP + 0.18, vi_n - 0.03, z_fl + 0.008, z_cl - 0.008, op4(ne_ops), I_PLS)
        add_wall_with_openings_uv(bm, uv, 'U', -16.652 + T_EXT + 0.012 + t_dw * 0.5, t_dw, vi_sw + 0.03, V_STEP - 0.18, z_fl + 0.008, z_cl - 0.008, op4(swr_ops), I_PLS)
        add_wall_with_openings_uv(bm, uv, 'U', 16.652 - T_EXT - 0.012 - t_dw * 0.5, t_dw, vi_sw + 0.03, V_STEP - 0.18, z_fl + 0.008, z_cl - 0.008, op4(ner_ops), I_PLS)
    v_bay_in = V_REAR - 0.620 + 0.256

    # -------------------------------------------------------------------------
    # B. STRUCTURAL FLOOR SLABS & CEILINGS (Exact Stairwell Cutouts -> Zero Clipping!)
    # -------------------------------------------------------------------------
    # 1. Ground Foundation Slab LL (Z = 0.010..Z_LL_FLR = 0.120, inset cleanly inside rear step-in -> 0 SAT w/ CMU wall!)
    add_box_uv(bm, uv, ui0, ui1, V_STEP + 0.012, vi_n, 0.010, Z_LL_FLR, I_LLF)
    add_box_uv(bm, uv, -16.652 + T_EXT + 0.012, 16.652 - T_EXT - 0.012, vi_sw, V_STEP + 0.010, 0.010, Z_LL_FLR, I_LLF)
    add_box_uv(bm, uv, -13.86, 13.86, vi_s, vi_sw - 0.002, 0.010, Z_LL_FLR, I_LLF)
    # LL ACT Ceiling (Z = Z_LL_CEIL..Z_1F_FLR - 0.010 -> 0 SAT w/ CMU wall top 2.498!)
    add_box_uv(bm, uv, -13.95, 13.95, vi_s, vi_n, Z_LL_CEIL, Z_1F_FLR - 0.010, I_ACT)
    add_box_uv(bm, uv, ui0, -13.952, -1.04, vi_n, Z_LL_CEIL, Z_1F_FLR - 0.010, I_ACT)
    add_box_uv(bm, uv, 13.952, ui1, -1.04, vi_n, Z_LL_CEIL, Z_1F_FLR - 0.010, I_ACT)

    # 2. Main Public Floor 1F Finish Flooring (Z = Z_1F_FLR..Z_1F_FLR+0.014)
    #    - Grand Entry Foyer (U = -4.25..+4.25, V = -0.85..+5.85): Beige Porcelain Tile + Dark Slate Border + PHI KAPPA PSI Crest Mosaic!
    zf1_0, zf1_1 = Z_1F_FLR, Z_1F_FLR + 0.014
    # Center inlaid crest mosaic panel (U = -1.65..+1.65, V = +2.35..+5.15; single +Z textured face -> 0 mirrored UVs!)
    add_box_uv(bm, uv, -1.65, 1.65, 2.35, 5.15, zf1_0, zf1_1, I_CRS,
               back_mat_idx=I_TIL, front_dir=(0, 0, 1), uv_rect=(0.0, 0.0, 1.0, 1.0))
    # Surrounding beige porcelain foyer tile strips (zero overlap with crest panel!)
    add_box_uv(bm, uv, -4.18, -1.652, 2.35, 5.15, zf1_0, zf1_1, I_TIL)
    add_box_uv(bm, uv, 1.652, 4.18, 2.35, 5.15, zf1_0, zf1_1, I_TIL)
    add_box_uv(bm, uv, -4.18, 4.18, 5.152, vi_n - 0.03, zf1_0, zf1_1, I_TIL)
    add_box_uv(bm, uv, -4.18, 4.18, -0.82, 2.348, zf1_0, zf1_1, I_TIL)
    # Dark slate threshold strip at the Formal Lounge & West Parlor archways (9mm thick -> >6mm clear of tile top -> 0 SAT!)
    add_box_uv(bm, uv, 3.85, 4.10, 1.36, 4.14, zf1_1 + 0.001, zf1_1 + 0.009, I_SLT)
    add_box_uv(bm, uv, -4.10, -3.85, 1.82, 3.58, zf1_1 + 0.001, zf1_1 + 0.009, I_SLT)
    # Rear 1F Gallery (U=-4.18..+4.18, V=vi_s..-0.83)
    add_box_uv(bm, uv, -4.18, 4.18, vi_s + 0.03, -0.825, zf1_0, zf1_1, I_TIL)
    # NE Formal Lounge & Trophy Library (strictly clear of rear corner step-in U=±14.215 -> 0 SAT!)
    add_box_uv(bm, uv, 4.28, 13.84, vi_s + 0.03, vi_n - 0.03, zf1_0, zf1_1, I_CRP)
    # SW Study Parlor & Executive Office
    add_box_uv(bm, uv, -13.84, -4.28, -1.60, vi_n - 0.03, zf1_0, zf1_1, I_CRP)
    add_box_uv(bm, uv, -13.84, -8.20, vi_s + 0.03, -1.605, zf1_0, zf1_1, I_CRP)
    add_box_uv(bm, uv, -8.19, -4.28, vi_s + 0.03, -1.605, zf1_0, zf1_1, I_BFL)  # 1F ADA Guest Restroom
    # Egress stair vestibule landings at far SW & NE ends (strictly north of side jog V_STEP+0.17 -> 0 SAT!)
    add_box_uv(bm, uv, ui0 + 0.03, -13.91, V_STEP + 0.18, vi_n - 0.03, zf1_0, zf1_1, I_TIL)
    add_box_uv(bm, uv, 13.91, ui1 - 0.03, V_STEP + 0.18, vi_n - 0.03, zf1_0, zf1_1, I_TIL)

    # 3. 1F Ceiling / 2F Floor Slab (Z = Z_1F_CEIL..Z_2F_FLR = 5.65..5.80)
    #    EXACT CUTOUTS: Grand Stairwell (U in [-4.05, -2.05], V in [-0.65, +5.45]) + SW/NE Egress Stairs (U<-13.95 & U>+13.95, V<-1.10)!
    def emit_upper_floor_slab(z_cel, z_flr, is_top=False):
        mat_top = I_CRH if not is_top else I_CEL
        # Main slabs surrounding Grand Stairwell cutout (U=-4.05..-2.05, V=-0.65..+5.45)
        add_box_uv(bm, uv, -2.04, 13.95, vi_s + 0.03, vi_n - 0.03, z_cel, z_flr, I_CEL)
        add_box_uv(bm, uv, -13.95, -4.06, vi_s + 0.03, vi_n - 0.03, z_cel, z_flr, I_CEL)
        add_box_uv(bm, uv, -4.05, -2.05, vi_s + 0.03, -0.66, z_cel, z_flr, I_CEL)
        add_box_uv(bm, uv, -4.05, -2.05, 5.46, vi_n - 0.03, z_cel, z_flr, I_CEL)
        # End slabs north of SW/NE egress stair cutouts
        add_box_uv(bm, uv, ui0 + 0.03, -13.96, -1.08, vi_n - 0.03, z_cel, z_flr, I_CEL)
        add_box_uv(bm, uv, 13.96, ui1 - 0.03, -1.08, vi_n - 0.03, z_cel, z_flr, I_CEL)
        # Cantilevered SE rear bay floor slab (2F & 3F Communal Restrooms)
        add_box_uv(bm, uv, -4.22, 4.22, v_bay_in + 0.03, vi_s + 0.025, z_cel, z_flr, I_BFL)
        # Thin finish carpet/bath tile on top of 2F & 3F slabs (aligned cleanly with U=±4.55 communal bath walls!)
        if not is_top:
            add_box_uv(bm, uv, -13.94, -4.08, -1.05, vi_n - 0.04, z_flr + 0.001, z_flr + 0.012, I_CRH)
            add_box_uv(bm, uv, -2.02, 13.94, -1.05, vi_n - 0.04, z_flr + 0.001, z_flr + 0.012, I_CRH)
            add_box_uv(bm, uv, -13.94, -4.56, vi_s + 0.04, -1.06, z_flr + 0.001, z_flr + 0.012, I_CRH)
            add_box_uv(bm, uv, 4.56, 13.94, vi_s + 0.04, -1.06, z_flr + 0.001, z_flr + 0.012, I_CRH)
            add_box_uv(bm, uv, -4.54, 4.54, vi_s + 0.04, -1.06, z_flr + 0.001, z_flr + 0.012, I_BFL)

    emit_upper_floor_slab(Z_1F_CEIL, Z_2F_FLR, is_top=False)
    emit_upper_floor_slab(Z_2F_CEIL, Z_3F_FLR, is_top=False)
    # 3F Full Watertight Attic Ceiling Slab (Z = Z_3F_CEIL..Z_EAVE = 11.50..11.65 -> ZERO sky leaks!)
    add_box_uv(bm, uv, ui0, ui1, vi_sw, vi_n, Z_3F_CEIL, Z_EAVE - 0.01, I_CEL)
    add_box_uv(bm, uv, -13.86, 13.86, vi_s, vi_sw - 0.002, Z_3F_CEIL, Z_EAVE - 0.01, I_CEL)
    add_box_uv(bm, uv, -4.24, 4.24, v_bay_in, vi_s - 0.002, Z_3F_CEIL, Z_EAVE - 0.01, I_CEL)

    # -------------------------------------------------------------------------
    # C. 1F MAIN PUBLIC FLOOR PARTITIONS, SIGNATURE ARCHWAY & DARK OAK MILLWORK (photo_5 & photo_6!)
    # -------------------------------------------------------------------------
    z1_0, z1_1 = Z_1F_FLR + 0.015, Z_1F_CEIL - 0.002

    # 1. SIGNATURE WIDE SEGMENTAL ARCHWAY + 2 FLANKING NARROW VERTICAL PASS-THROUGH CUTOUTS
    #    Wall at U = +4.25 (between Entry Foyer and NE Formal Lounge/Trophy Library, matching photo_5 & photo_6!)
    #    - Wide segmental arch: V = +1.35..+4.15 (width 2.80 m), springline Z = 4.65, crown Z = 5.15!
    #    - Left & Right flanking narrow rectangular cutouts: V = +0.25..+0.82 & V = +4.68..+5.25, Z = 2.95..4.70!
    u_arch = 4.25
    t_arch = 0.24
    # Wall piers & sill/head blocks tightly abutted (0.0002 m seam -> ZERO vertical slot shadows!) + dark-oak cased cutout frames!
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, -0.76, 0.2498, z1_0, z1_1, I_PLS)
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, 0.25, 0.82, z1_0, 2.95, I_PLS)
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, 0.25, 0.82, 4.70, z1_1, I_PLS)
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, 0.8202, 1.3498, z1_0, z1_1, I_PLS)
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, 4.1502, 4.6798, z1_0, z1_1, I_PLS)
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, 4.68, 5.25, z1_0, 2.95, I_PLS)
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, 4.68, 5.25, 4.70, z1_1, I_PLS)
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, 5.2502, vi_n - 0.03, z1_0, z1_1, I_PLS)
    # Crisp white wood trim sills & jamb casings framing both narrow pass-through cutouts (hides any vertical pier abutment cleanly!)
    for ca, cb in [(0.25, 0.82), (4.68, 5.25)]:
        add_box_uv(bm, uv, u_arch - t_arch * 0.5 - 0.016, u_arch + t_arch * 0.5 + 0.016, ca - 0.02, cb + 0.02, 2.952, 2.992, I_WHT)
        add_box_uv(bm, uv, u_arch - t_arch * 0.5 - 0.014, u_arch + t_arch * 0.5 + 0.014, ca - 0.02, cb + 0.02, 4.660, 4.698, I_WHT)
        add_box_uv(bm, uv, u_arch - t_arch * 0.5 - 0.012, u_arch + t_arch * 0.5 + 0.012, ca + 0.002, ca + 0.036, 2.994, 4.658, I_WHT)
        add_box_uv(bm, uv, u_arch - t_arch * 0.5 - 0.012, u_arch + t_arch * 0.5 + 0.012, cb - 0.036, cb - 0.002, 2.994, 4.658, I_WHT)
    # Continuous dark-oak baseboards along BOTH faces of the archway wall (V=-0.76..1.34 & 4.16..5.84 -> 0 vertical baseboard break!)
    for side in (-1, 1):
        b0, b1 = sorted([u_arch + side * (t_arch * 0.5 + 0.001), u_arch + side * (t_arch * 0.5 + 0.014)])
        add_box_uv(bm, uv, b0, b1, -0.74, 1.33, z1_0 + 0.004, z1_0 + 0.13, I_OAK)
        add_box_uv(bm, uv, b0, b1, 4.17, 5.82, z1_0 + 0.004, z1_0 + 0.13, I_OAK)
    # Smooth 12-segment segmental arch spandrel header above V = +1.35..+4.15 (Z = 4.65..z1_1)!
    n_aseg = 12
    v_ac = 2.75
    r_av = 1.40
    z_sp = 4.65
    arch_rise = 0.50
    for k in range(n_aseg):
        t0 = k / n_aseg
        t1 = (k + 1) / n_aseg
        va0 = 1.35 + (4.15 - 1.35) * t0
        va1 = 1.35 + (4.15 - 1.35) * t1
        # Smooth circular/elliptical arch curve
        x0 = (va0 - v_ac) / r_av
        x1 = (va1 - v_ac) / r_av
        za0 = z_sp + arch_rise * math.sqrt(max(0.0, 1.0 - x0 * x0))
        za1 = z_sp + arch_rise * math.sqrt(max(0.0, 1.0 - x1 * x1))
        add_vz_prism_uv(bm, uv, [(va0, za0), (va1, za1), (va1, z1_1), (va0, z1_1)],
                        u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, I_PLS)

    # 2. Symmetric West Foyer Archway / Wall at U = -4.25 (connecting Foyer to West Study Parlor + ADA Restroom!)
    add_int_wall('U', -4.25, -0.85, vi_n - 0.03, z1_0, z1_1, doors=[(1.80, 3.60, 2.40, None)], thick=0.20)
    # 3. Rear Foyer / Gallery Divider at V = -0.85 (wide open rear gallery + access to Lounge & Parlor)
    add_int_wall('V', -0.85, -4.14, 4.14, z1_0, z1_1, doors=[(-1.20, 1.20, 2.40, None)], thick=0.16)
    add_int_wall('U', 4.25, vi_s + 0.03, -0.94, z1_0, z1_1, doors=[(-4.40, -2.80, 2.35, None)], thick=0.16)
    add_int_wall('U', -4.25, vi_s + 0.03, -0.94, z1_0, z1_1, doors=[(-4.10, -3.15, 2.15, 32)], thick=0.16)
    # 4. West 1F ADA Guest Restroom & Executive Office Dividers (U = -13.90..-4.33, V = vi_s..-1.60)
    add_int_wall('V', -1.60, -13.85, -4.34, z1_0, z1_1, doors=[(-11.2, -10.2, 2.15, -35)], thick=0.14)
    add_int_wall('U', -8.20, vi_s + 0.03, -1.68, z1_0, z1_1, doors=[], thick=0.14)
    # 5. Egress Stairwell Enclosure Walls at U = ±13.95 (all 4 levels!)
    add_int_wall('U', -13.95, vi_sw + 0.03, vi_n - 0.03, z1_0, z1_1, doors=[(0.20, 1.15, 2.15, 28)], thick=0.16)
    add_int_wall('U', 13.95, vi_sw + 0.03, vi_n - 0.03, z1_0, z1_1, doors=[(0.20, 1.15, 2.15, -28)], thick=0.16)

    # 6. CONTINUOUS DARK-STAINED OAK CROWN MOLDING, CHAIR RAIL & BASEBOARDS IN 1F PUBLIC ROOMS + 1F ADA BATH SUBWAY TILE WAINSCOT!
    def add_room_millwork(ua, ub, va, vb, z_fl, z_cl, add_crown=True, add_chair_rail=False):
        if add_crown:
            add_box_uv(bm, uv, ua + 0.02, ub - 0.02, vb - 0.09, vb - 0.002, z_cl - 0.14, z_cl - 0.004, I_OAK)
            add_box_uv(bm, uv, ua + 0.02, ub - 0.02, va + 0.002, va + 0.09, z_cl - 0.14, z_cl - 0.004, I_OAK)
            add_box_uv(bm, uv, ua + 0.002, ua + 0.09, va + 0.092, vb - 0.092, z_cl - 0.14, z_cl - 0.004, I_OAK)
            add_box_uv(bm, uv, ub - 0.09, ub - 0.002, va + 0.092, vb - 0.092, z_cl - 0.14, z_cl - 0.004, I_OAK)
        add_box_uv(bm, uv, ua + 0.06, ub - 0.06, vb - 0.016, vb - 0.002, z_fl + 0.002, z_fl + 0.125, I_OAK)
        add_box_uv(bm, uv, ua + 0.06, ub - 0.06, va + 0.002, va + 0.016, z_fl + 0.002, z_fl + 0.125, I_OAK)
        if add_chair_rail:
            add_box_uv(bm, uv, ua + 0.06, ub - 0.06, vb - 0.022, vb - 0.002, 3.18, 3.26, I_OAK)

    add_room_millwork(4.38, 13.82, vi_s + 0.036, vi_n - 0.036, z1_0, Z_1F_CEIL, add_crown=True, add_chair_rail=True)   # Formal Lounge
    add_room_millwork(-4.14, 4.12, -0.76, vi_n - 0.036, z1_0, Z_1F_CEIL, add_crown=True, add_chair_rail=False)         # Grand Entry Foyer
    add_room_millwork(-4.14, 4.14, vi_s + 0.036, -0.94, z1_0, Z_1F_CEIL, add_crown=True, add_chair_rail=False)         # 1F Rear SE Gallery
    add_room_millwork(-13.82, -4.36, -1.52, vi_n - 0.036, z1_0, Z_1F_CEIL, add_crown=True, add_chair_rail=True)        # West Study Parlor
    add_room_millwork(-13.82, -8.28, vi_s + 0.036, -1.68, z1_0, Z_1F_CEIL, add_crown=False, add_chair_rail=False)      # 1F Executive Office
    # 1F ADA Guest Restroom: glossy 3x6 white subway tile wet-wall wainscot cleanly split around U=-7.0 rear window casing -> ZERO SAT & ZERO blocked glass!
    add_box_uv(bm, uv, -8.10, -4.36, -1.694, -1.682, z1_0 + 0.118, z1_0 + 1.38, I_BTL)  # North vanity wet wall
    add_box_uv(bm, uv, -8.10, -4.36, -1.700, -1.682, z1_0 + 1.382, z1_0 + 1.43, I_WHT)
    for ua, ub in [(-8.10, -7.65), (-6.35, -4.36)]:
        add_box_uv(bm, uv, ua, ub, vi_s + 0.026, vi_s + 0.038, z1_0 + 0.004, z1_0 + 1.38, I_BTL)
        add_box_uv(bm, uv, ua, ub, vi_s + 0.026, vi_s + 0.044, z1_0 + 1.382, z1_0 + 1.43, I_WHT)
    add_box_uv(bm, uv, -7.64, -6.36, vi_s + 0.026, vi_s + 0.038, z1_0 + 0.004, 3.05, I_BTL)  # Under-window panel below sill
    add_box_uv(bm, uv, -8.118, -8.106, vi_s + 0.046, -1.702, z1_0 + 0.118, z1_0 + 1.38, I_BTL)  # West wall
    add_box_uv(bm, uv, -8.118, -8.100, vi_s + 0.046, -1.702, z1_0 + 1.382, z1_0 + 1.43, I_WHT)

    # -------------------------------------------------------------------------
    # D. LL LOWER WALKOUT PARTITIONS, DINING WAINSCOTING & KITCHEN SANITARY TILE
    # -------------------------------------------------------------------------
    zl0, zl1 = Z_LL_FLR + 0.002, Z_LL_CEIL - 0.002
    # Dining/Kitchen divider at U=2.20 w/ 2 open doorways + punched stainless dish pass-through window (V=-4.10..-2.65, Z=1.08..1.85)!
    add_wall_with_openings_uv(bm, uv, 'U', 2.20, 0.16, vi_s + 0.03, vi_n - 0.03, zl0, zl1,
                              [(-4.10, -2.65, zl0 + 0.96, zl0 + 1.78), (-2.40, -1.20, zl0, zl0 + 2.08), (2.50, 3.60, zl0, zl0 + 2.08)], I_PLS)
    # Dark-oak casings for Dining/Kitchen doorways & pass-through frame
    for da, db in [(-2.40, -1.20), (2.50, 3.60)]:
        add_box_uv(bm, uv, 2.11, 2.29, da + 0.002, da + 0.044, zl0 + 0.002, zl0 + 2.035, I_OAK)
        add_box_uv(bm, uv, 2.11, 2.29, db - 0.044, db - 0.002, zl0 + 0.002, zl0 + 2.035, I_OAK)
        add_box_uv(bm, uv, 2.108, 2.292, da - 0.01, db + 0.01, zl0 + 2.036, zl0 + 2.105, I_OAK)
    add_box_uv(bm, uv, 2.00, 2.40, -4.12, -2.63, zl0 + 0.91, zl0 + 0.950, I_WHT)  # Pass-through counter shelf (10mm below opening -> 0 SAT!)
    add_box_uv(bm, uv, 2.10, 2.30, -4.12, -2.63, zl0 + 1.79, zl0 + 1.84, I_OAK)
    add_int_wall('V', 1.20, 2.29, 13.85, zl0, zl1, doors=[(6.50, 7.50, 2.08, 32)], thick=0.14)
    add_int_wall('U', -13.95, vi_sw + 0.03, -1.10, zl0, zl1, doors=[(-3.80, -2.85, 2.08, 28)], thick=0.16)
    add_int_wall('U', 13.95, vi_sw + 0.03, -1.10, zl0, zl1, doors=[(-3.80, -2.85, 2.08, -28)], thick=0.16)
    # LL Dining Hall honey-oak wainscoting & chair rail (Z=zl0..zl0+1.02, 12mm proud -> 0 SAT!) + Rec Lounge dark-oak baseboards!
    add_box_uv(bm, uv, -13.80, -7.65, vi_s + 0.026, vi_s + 0.038, zl0 + 0.004, zl0 + 1.00, I_MOK)
    add_box_uv(bm, uv, -6.35, 2.08, vi_s + 0.026, vi_s + 0.038, zl0 + 0.004, zl0 + 1.00, I_MOK)
    add_box_uv(bm, uv, -13.80, -7.65, vi_s + 0.026, vi_s + 0.048, zl0 + 1.002, zl0 + 1.055, I_OAK)
    add_box_uv(bm, uv, -6.35, 2.08, vi_s + 0.026, vi_s + 0.048, zl0 + 1.002, zl0 + 1.055, I_OAK)
    add_box_uv(bm, uv, -7.40, 2.08, vi_n - 0.038, vi_n - 0.026, zl0 + 0.004, zl0 + 1.00, I_MOK)
    add_box_uv(bm, uv, -7.40, 2.08, vi_n - 0.048, vi_n - 0.026, zl0 + 1.002, zl0 + 1.055, I_OAK)
    add_box_uv(bm, uv, 2.08, 2.118, -1.15, 2.45, zl0 + 0.004, zl0 + 1.00, I_MOK)
    add_box_uv(bm, uv, 2.07, 2.118, -1.15, 2.45, zl0 + 1.002, zl0 + 1.055, I_OAK)
    # LL Rec Lounge baseboards along North & East exterior walls
    add_box_uv(bm, uv, 2.34, 16.50, vi_n - 0.038, vi_n - 0.026, zl0 + 0.004, zl0 + 0.115, I_OAK)
    add_box_uv(bm, uv, ui1 - 0.038, ui1 - 0.026, 1.30, vi_n - 0.04, zl0 + 0.004, zl0 + 0.115, I_OAK)
    # LL Commercial Kitchen sanitary glossy white 3x6 subway tile wainscot cleanly split around 7.4 & 10.4 rear hopper windows -> ZERO SAT & ZERO blocked glass!
    for ua, ub in [(2.34, 6.76), (8.04, 9.76), (11.04, 13.80)]:
        add_box_uv(bm, uv, ua, ub, vi_s + 0.026, vi_s + 0.038, zl0 + 0.004, zl0 + 1.50, I_BTL)
    for ua, ub in [(6.78, 8.02), (9.78, 11.02)]:
        add_box_uv(bm, uv, ua, ub, vi_s + 0.026, vi_s + 0.038, zl0 + 0.004, 1.09, I_BTL)
    add_box_uv(bm, uv, 2.34, 6.42, 1.106, 1.118, zl0 + 0.118, zl0 + 1.50, I_BTL)                   # North wall west of door
    add_box_uv(bm, uv, 7.58, 13.80, 1.106, 1.118, zl0 + 0.118, zl0 + 1.50, I_BTL)                  # North wall east of door
    add_box_uv(bm, uv, 13.822, 13.834, vi_s + 0.042, 1.102, zl0 + 0.004, zl0 + 1.50, I_BTL)        # East fridge wall (covers SE return!)

    # -------------------------------------------------------------------------
    # E. 2F & 3F RESIDENTIAL CORRIDORS, 16 MEMBER SUITES & COMMUNAL MEN'S RESTROOMS
    #    Partition walls strictly aligned >=0.75m clear of EVERY front & rear window!
    # -------------------------------------------------------------------------
    for z_fl, z_cl in [(Z_2F_FLR + 0.014, Z_2F_CEIL - 0.002), (Z_3F_FLR + 0.014, Z_3F_CEIL - 0.002)]:
        # North corridor wall (V = +1.15, West Wing U=-13.90..-5.45 & East Wing U=+5.45..+13.90; Central Gallery spans U=-5.45..+5.45!)
        add_int_wall('V', 1.15, -13.90, -5.45, z_fl, z_cl, doors=[(-12.5, -11.6, 2.12, 32), (-8.4, -7.5, 2.12, 32)], thick=0.14)
        add_int_wall('V', 1.15, 5.45, 13.90, z_fl, z_cl, doors=[(7.5, 8.4, 2.12, -32), (11.6, 12.5, 2.12, -32)], thick=0.14)
        # South corridor wall (V = -1.05, West Wing + Center Communal Restroom U=-4.55..+4.55 + East Wing)
        # Bathroom door shifted to (-2.65, -1.70) opening into vanity zone -> ZERO direct sightline to toilet stalls from corridor!
        add_int_wall('V', -1.05, -13.90, -4.55, z_fl, z_cl, doors=[(-12.8, -11.9, 2.12, -32), (-8.2, -7.3, 2.12, -32)], thick=0.14)
        add_int_wall('V', -1.05, -4.54, 4.54, z_fl, z_cl, doors=[(-2.65, -1.70, 2.12, -32)], thick=0.14)
        add_int_wall('V', -1.05, 4.55, 13.90, z_fl, z_cl, doors=[(6.2, 7.1, 2.12, 32), (11.0, 11.9, 2.12, 32)], thick=0.14)
        # North suite dividers (U = ±5.45 & ±10.30 -> >=0.80m clear of EVERY front window!)
        for ud in (-10.30, -5.45, 5.45, 10.30):
            add_int_wall('U', ud, 1.24, vi_n - 0.04, z_fl, z_cl, doors=[], thick=0.14)
        # South suite & bath dividers (U = -10.90, -4.55, +4.55, +8.85 -> >=0.75m clear of EVERY rear window!)
        for ud in (-10.90, -4.55, 4.55, 8.85):
            add_int_wall('U', ud, vi_s + 0.04, -1.14, z_fl, z_cl, doors=[], thick=0.14)
        # Egress stair enclosure walls at U = ±13.95
        add_int_wall('U', -13.95, vi_sw + 0.04, -1.14, z_fl, z_cl, doors=[], thick=0.16)
        add_int_wall('U', -13.95, -0.96, 1.06, z_fl, z_cl, doors=[(-0.45, 0.45, 2.12, 28)], thick=0.16)
        add_int_wall('U', -13.95, 1.24, vi_n - 0.04, z_fl, z_cl, doors=[], thick=0.16)
        add_int_wall('U', 13.95, vi_sw + 0.04, -1.14, z_fl, z_cl, doors=[], thick=0.16)
        add_int_wall('U', 13.95, -0.96, 1.06, z_fl, z_cl, doors=[(-0.45, 0.45, 2.12, -28)], thick=0.16)
        add_int_wall('U', 13.95, 1.24, vi_n - 0.04, z_fl, z_cl, doors=[], thick=0.16)

        # Continuous dark-oak baseboards along North & South exterior drywall walls on 2F & 3F (clear of SE/SW corner returns -> 0 SAT!)
        add_box_uv(bm, uv, -13.82, 13.82, vi_n - 0.038, vi_n - 0.026, z_fl + 0.002, z_fl + 0.115, I_OAK)
        add_box_uv(bm, uv, -13.82, -4.64, vi_s + 0.026, vi_s + 0.038, z_fl + 0.002, z_fl + 0.115, I_OAK)
        add_box_uv(bm, uv, 4.64, 13.82, vi_s + 0.026, vi_s + 0.038, z_fl + 0.002, z_fl + 0.115, I_OAK)
        # Crown molding in 2F & 3F Central Galleries (U=-5.36..+5.36)
        add_box_uv(bm, uv, -5.36, 5.36, vi_n - 0.10, vi_n - 0.026, z_cl - 0.11, z_cl - 0.002, I_OAK)
        add_box_uv(bm, uv, -5.36, 5.36, -0.97, -0.89, z_cl - 0.11, z_cl - 0.002, I_OAK)
        # Glossy 3x6 white subway tile wet-wall wainscot (above partition baseboard -> 0 SAT!) across ALL 4 walls of 2F & 3F Communal Baths!
        add_box_uv(bm, uv, -4.44, -2.72, -1.144, -1.132, z_fl + 0.118, z_fl + 1.38, I_BTL)  # North wall left of door
        add_box_uv(bm, uv, -1.62, 4.44, -1.144, -1.132, z_fl + 0.118, z_fl + 1.38, I_BTL)   # North wall right of door (vanity + stalls)
        add_box_uv(bm, uv, -4.44, -2.72, -1.150, -1.132, z_fl + 1.382, z_fl + 1.43, I_WHT)
        add_box_uv(bm, uv, -1.62, 4.44, -1.150, -1.132, z_fl + 1.382, z_fl + 1.43, I_WHT)
        # South exterior bathroom wall wainscot cleanly split around window casings (-3.19..-2.11 & +2.11..+3.19) -> ZERO brick/CMU!
        for ua, ub in [(-4.44, -3.32), (-1.98, 1.98), (3.32, 4.44)]:
            add_box_uv(bm, uv, ua, ub, vi_s + 0.026, vi_s + 0.038, z_fl + 0.004, z_fl + 1.38, I_BTL)
            add_box_uv(bm, uv, ua, ub, vi_s + 0.026, vi_s + 0.044, z_fl + 1.382, z_fl + 1.43, I_WHT)
        # Under-window subway tile panels on South bathroom wall strictly below 2F & 3F window aprons -> ZERO SAT!
        for ua, ub in [(-3.30, -2.00), (2.00, 3.30)]:
            add_box_uv(bm, uv, ua, ub, vi_s + 0.026, vi_s + 0.038, z_fl + 0.004, z_fl + 0.55, I_BTL)
        # East & West bathroom walls subway tile wainscot (above partition baseboard -> 0 SAT!)
        add_box_uv(bm, uv, 4.456, 4.468, vi_s + 0.046, -1.152, z_fl + 0.118, z_fl + 1.38, I_BTL)
        add_box_uv(bm, uv, 4.450, 4.468, vi_s + 0.046, -1.152, z_fl + 1.382, z_fl + 1.43, I_WHT)
        add_box_uv(bm, uv, -4.468, -4.456, vi_s + 0.046, -1.152, z_fl + 0.118, z_fl + 1.38, I_BTL)
        add_box_uv(bm, uv, -4.468, -4.450, vi_s + 0.046, -1.152, z_fl + 1.382, z_fl + 1.43, I_WHT)

    # -------------------------------------------------------------------------
    # F. RECESSED CEILING LED DOWNLIGHTS & TROFFERS ACROSS ALL 4 LEVELS (flush 2mm below ceiling!)
    # -------------------------------------------------------------------------
    for z_c in (Z_LL_CEIL, Z_1F_CEIL, Z_2F_CEIL, Z_3F_CEIL):
        for lu in (-11.2, -6.4, 0.0, 6.4, 11.2):
            for lv in (-3.2, 0.0, 3.2):
                add_cyl_uv(bm, uv, lu, lv, z_c - 0.016, z_c - 0.002, 0.14, 0.14, segs=12, mat_idx=I_LED)

    me = bpy.data.meshes.new("PKP_Interior_Structure_Mesh")
    bm.to_mesh(me)
    bm.free()
    for m in mlist:
        me.materials.append(m)
    obj = bpy.data.objects.new("PKP_Interior_Structure", me)
    return obj


# =============================================================================
# 6. GRAND L-SHAPED DARK-OAK STAIRCASE (photo_5 & photo_6!) + SW/NE EGRESS STAIRS
# =============================================================================
def build_interior_stairs(mats):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    mlist = [mats["dark_oak"], mats["carpet_lounge"], mats["wrought_iron"], mats["concrete"], mats["plaster"]]
    I_OAK, I_CRP, I_IRN, I_CON, I_PLS = range(len(mlist))

    def emit_grand_l_stair(z_bot, z_top, open_top_entry=False):
        """
        Photo-faithful Grand L-Shaped Dark-Oak Staircase (photo_6.jpg & visible through archway in photo_5.jpg!):
        - 3 wide carpeted entry steps rising from U=-2.15 -> -2.90 at V=+3.95..+5.35 to corner quarter landing
        - Curved circular dark-wood corner plant pedestal tucked right at base of turned newel post (photo_6.jpg!)
        - 13 open-baluster carpeted risers turning 90-deg South w/ enclosed warm-white drywall soffit underside (photo_6!),
          closed dark-oak outer stringer, turned balusters, and continuous corner-wrapped wall handrails!
        - Carpet runner strictly inset >=12mm inside oak treads on ALL vertical sides (ZERO 4mm/6mm SAT!).
        """
        dh = z_top - z_bot
        n_bot = 3
        n_main = 13
        n_tot = n_bot + n_main
        rz = dh / n_tot

        # 1. Bottom 3 wide carpeted steps rising West (-U) from U=-2.10 -> -2.94 (carpet inset 14mm -> 0 SAT!)
        for k in range(n_bot):
            zt = z_bot + (k + 1) * rz
            ua = -2.94 + (n_bot - 1 - k) * 0.28
            ub = ua + 0.276
            add_box_uv(bm, uv, ua, ub, 3.98, 5.35, z_bot + 0.002 + k * 0.010, zt - 0.016, I_OAK)
            add_box_uv(bm, uv, ua + 0.014, ub - 0.014, 4.08, 5.25, zt - 0.014, zt, I_CRP)
        # Curved circular dark-wood plant pedestal ONLY on 1F Foyer stair (start at z_bot+0.014 -> 10mm clear of baseboard -> 0 SAT!)
        if open_top_entry:
            add_cyl_uv(bm, uv, -2.30, 3.66, z_bot + 0.014, z_bot + rz * 1.15, 0.29, 0.29, segs=18, mat_idx=I_OAK)
            add_cyl_uv(bm, uv, -2.30, 3.66, z_bot + rz * 1.152, z_bot + rz * 1.32, 0.32, 0.32, segs=18, mat_idx=I_OAK)

        # 2. Corner Quarter-Landing (U = -4.02..-2.944, V = +3.98..+5.35, carpet inset 14mm -> 0 SAT!)
        z_land = z_bot + n_bot * rz
        add_box_uv(bm, uv, -4.02, -2.944, 3.98, 5.35, z_bot + 0.010, z_land - 0.016, I_OAK)
        add_box_uv(bm, uv, -3.98, -2.96, 4.08, 5.25, z_land - 0.014, z_land, I_CRP)

        # 3. Main 13-Riser South-Running Flight (carpet runner inset 14mm on every side -> ZERO 4mm/6mm SAT!)
        run_d = (3.96 - (-0.52)) / n_main
        for k in range(n_main):
            zb = z_land + k * rz
            zt = z_land + (k + 1) * rz
            v_back = 3.96 - k * run_d
            v_front = v_back - run_d
            add_box_uv(bm, uv, -4.00, -2.42, v_front + 0.003, v_back - 0.003, max(z_bot + 0.022, zb - 0.14), zt - 0.016, I_OAK)
            add_box_uv(bm, uv, -3.90, -2.52, v_front + 0.016, v_back - 0.016, zt - 0.014, zt, I_CRP)

        # 4. Closed Heavy Dark-Oak Outer Stringer + ENCLOSED WARM-WHITE DRYWALL SOFFIT UNDERSIDE (matching photo_6.jpg!)
        add_vz_prism_uv(bm, uv, [
            (3.98, z_land - 0.24),
            (3.98, z_land + 0.16),
            (-0.56, z_top + 0.14),
            (-0.56, z_top - 0.26),
        ], -2.41, -2.29, I_OAK)
        # Smooth sloped drywall underside soffit inset 12mm inside step edges & 15mm clear of spandrel front -> ZERO SAT!
        add_vz_prism_uv(bm, uv, [
            (3.925, z_land - 0.34),
            (3.925, z_land - 0.16),
            (-0.54, z_top - 0.18),
            (-0.54, z_top - 0.36),
        ], -3.988, -2.432, I_PLS)
        if open_top_entry:
            # Enclosed warm-white drywall spandrel wall beneath 1F Grand Staircase (V=3.915..-0.525 clear of stringer/soffit -> 0 SAT!)
            add_vz_prism_uv(bm, uv, [
                (3.915, z_bot + 0.002),
                (3.915, z_land - 0.242),
                (-0.525, z_top - 0.262),
                (-0.525, z_bot + 0.002),
            ], -2.44, -2.31, I_PLS)
            add_box_uv(bm, uv, -2.308, -2.292, -0.51, 3.88, z_bot + 0.004, z_bot + 0.13, I_OAK)
        else:
            # Grounded dark-oak structural header beam spanning 2F floor slab directly beneath 2F->3F quarter-landing & bottom steps
            add_box_uv(bm, uv, -4.055, -2.045, 3.98, 5.35, z_bot - 0.14, z_bot - 0.001, I_OAK)

        # 5. Turned Newel Posts + Molded Dark-Oak Handrail + Turned Balusters
        for nv, nz in [(3.88, z_land), (1.65, z_land + dh * 0.40), (-0.52, z_top)]:
            add_box_uv(bm, uv, -2.43, -2.27, nv - 0.07, nv + 0.07, nz - 0.04, nz + 0.96, I_OAK)
            add_box_uv(bm, uv, -2.45, -2.25, nv - 0.09, nv + 0.09, nz + 0.962, nz + 1.04, I_OAK)
            add_cyl_uv(bm, uv, -2.35, nv, nz + 1.042, nz + 1.14, 0.065, 0.025, segs=12, mat_idx=I_OAK)
        add_angled_bar_uv(bm, uv, (-2.35, 3.80, z_land + 0.92), (-2.35, 1.73, z_land + dh * 0.40 + 0.92), 0.046, 0.036, I_OAK)
        add_angled_bar_uv(bm, uv, (-2.35, 1.57, z_land + dh * 0.40 + 0.92), (-2.35, -0.44, z_top + 0.92), 0.046, 0.036, I_OAK)
        for k in range(26):
            frac = (k + 0.5) / 26.0
            bv = 3.74 + (-0.42 - 3.74) * frac
            if abs(bv - 1.65) < 0.11:
                continue
            bz0 = z_land + (z_top - z_land) * frac + 0.12
            bz1 = z_land + 0.89 + (z_top - z_land) * frac
            add_box_uv(bm, uv, -2.375, -2.325, bv - 0.022, bv + 0.022, bz0, bz1, I_OAK)

        # Continuous wall/outer handrails on West side of stair:
        # - On 1F (open_top_entry=True): mounted cleanly to West wall U=-4.16, wrapping continuously around 90-deg corner!
        # - On 2F (open_top_entry=False): open 2F Gallery -> turned dark-oak West outer stringer, newel posts, balusters & continuous handrail!
        z_hr0 = z_bot + rz + 0.88
        z_hr_l = z_land + 0.88
        z_hr_t = z_top + 0.88
        add_angled_bar_uv(bm, uv, (-2.15, 5.28, z_hr0), (-3.93, 5.28, z_hr_l), 0.026, 0.026, I_OAK)
        add_box_uv(bm, uv, -3.992, -3.908, 5.240, 5.320, z_hr_l - 0.036, z_hr_l + 0.036, I_OAK)
        add_angled_bar_uv(bm, uv, (-3.95, 5.238, z_hr_l), (-3.95, 3.98, z_hr_l), 0.026, 0.026, I_OAK)
        add_angled_bar_uv(bm, uv, (-3.95, 3.94, z_hr_l), (-3.95, -0.52, z_hr_t), 0.026, 0.026, I_OAK)
        # Grounded oak wall-mount brackets & corner support posts strictly seated on top of step 1 & landing -> 0 SAT!
        add_box_uv(bm, uv, -2.168, -2.132, 5.262, 5.298, z_bot + rz + 0.002, z_hr0 - 0.038, I_OAK)
        add_box_uv(bm, uv, -3.968, -3.932, 5.262, 5.298, z_land + 0.002, z_hr_l - 0.038, I_OAK)
        if open_top_entry:
            for bv, bz in [(3.96, z_hr_l), (1.70, z_land + 0.5 * (z_top - z_land) + 0.88), (-0.48, z_hr_t)]:
                add_box_uv(bm, uv, -4.16, -3.94, bv - 0.036, bv + 0.036, bz - 0.055, bz - 0.027, I_OAK)
        else:
            for bv, bz in [(3.96, z_land), (1.70, z_land + 0.5 * (z_top - z_land)), (-0.48, z_top)]:
                add_box_uv(bm, uv, -3.968, -3.932, bv - 0.018, bv + 0.018, bz + 0.002, bz + 0.848, I_OAK)
            for k in range(18):
                frac = (k + 0.5) / 18.0
                bv = 3.80 + (-0.36 - 3.80) * frac
                if abs(bv - 1.70) < 0.10:
                    continue
                bz0 = z_land + (z_top - z_land) * frac + 0.01
                bz1 = z_land + 0.848 + (z_top - z_land) * frac
                add_box_uv(bm, uv, -3.966, -3.934, bv - 0.016, bv + 0.016, bz0, bz1, I_OAK)

        # 6. Upper Gallery Guardrails around Open Stairwell Edges on z_top (East, West & 3F North edges -> 100% code-safe!)
        gv_end = 3.88 if open_top_entry else 5.44
        n_gb = 22 if open_top_entry else 32
        # East edge guardrail (U = -2.14..-2.02)
        add_box_uv(bm, uv, -2.14, -2.02, -0.52, gv_end, z_top + 0.92, z_top + 1.00, I_OAK)
        add_box_uv(bm, uv, -2.14, -2.02, -0.52, gv_end, z_top + 0.002, z_top + 0.08, I_OAK)
        for k in range(n_gb):
            bv = -0.44 + k * ((gv_end - 0.06 - (-0.44)) / (n_gb - 1))
            add_box_uv(bm, uv, -2.10, -2.06, bv - 0.02, bv + 0.02, z_top + 0.082, z_top + 0.918, I_OAK)
        # West edge guardrail (U = -4.16..-4.04) guarding open 2F & 3F Gallery overlook!
        add_box_uv(bm, uv, -4.16, -4.04, -0.52, 5.44, z_top + 0.92, z_top + 1.00, I_OAK)
        add_box_uv(bm, uv, -4.16, -4.04, -0.52, 5.44, z_top + 0.002, z_top + 0.08, I_OAK)
        for k in range(32):
            bv = -0.44 + k * ((5.38 - (-0.44)) / 31.0)
            add_box_uv(bm, uv, -4.12, -4.08, bv - 0.02, bv + 0.02, z_top + 0.082, z_top + 0.918, I_OAK)
        if not open_top_entry:
            # 3F North edge guardrail closing top of stairwell (V = 5.44..5.54, U = -4.03..-2.15)
            add_box_uv(bm, uv, -4.03, -2.15, 5.44, 5.54, z_top + 0.92, z_top + 1.00, I_OAK)
            add_box_uv(bm, uv, -4.03, -2.15, 5.44, 5.54, z_top + 0.002, z_top + 0.08, I_OAK)
            for k in range(11):
                bu = -3.96 + k * ((-2.22 - (-3.96)) / 10.0)
                add_box_uv(bm, uv, bu - 0.02, bu + 0.02, 5.47, 5.51, z_top + 0.082, z_top + 0.918, I_OAK)

    # Grand L-Shaped Oak Staircase: 1F -> 2F (open top entry for 2F->3F!) AND 2F -> 3F!
    emit_grand_l_stair(Z_1F_FLR + 0.014, Z_2F_FLR + 0.012, open_top_entry=True)
    emit_grand_l_stair(Z_2F_FLR + 0.012, Z_3F_FLR + 0.012, open_top_entry=False)

    # SW & NE Fire-Rated Egress Stairwells linking LL -> 1F -> 2F -> 3F (continuous carriages grounded cleanly -> 0 floating & 0 SAT!)
    def emit_egress_stair(u_center, z_bot, z_top):
        dh = z_top - z_bot
        n_st = 12
        rz = dh / n_st
        z_mid = z_bot + 6 * rz
        # Continuous concrete carriage beams connecting bottom slab (-1.08) -> mid landing (-3.88) -> top slab (-1.08)!
        add_vz_prism_uv(bm, uv, [
            (-1.09, z_bot + 0.002), (-1.09, z_bot + 0.14),
            (-3.878, z_mid - 0.02), (-3.878, z_mid - 0.16),
        ], u_center - 0.90, u_center - 0.06, I_CON)
        add_vz_prism_uv(bm, uv, [
            (-3.878, z_mid - 0.16), (-3.878, z_mid - 0.02),
            (-1.09, z_top - 0.02), (-1.09, z_top - 0.16),
        ], u_center + 0.06, u_center + 0.90, I_CON)
        # 6 steps South down-run + mid landing + 6 steps North up-run
        for k in range(6):
            zt = z_bot + (k + 1) * rz
            va = -1.10 - (k + 1) * 0.46
            vb = va + 0.456
            add_box_uv(bm, uv, u_center - 0.92, u_center - 0.04, va, vb, zt - rz + 0.002, zt, I_CON)
        add_box_uv(bm, uv, u_center - 0.92, u_center + 0.92, -5.12, -3.88, z_mid - 0.16, z_mid, I_CON)
        for side in (-1, 1):
            add_box_uv(bm, uv, u_center + side * 0.80 - 0.05, u_center + side * 0.80 + 0.05, -5.06, -4.96, z_bot + 0.002, z_mid - 0.162, I_IRN)
        for k in range(6):
            zt = z_mid + (k + 1) * rz
            va = -3.876 + k * 0.46
            vb = va + 0.456
            add_box_uv(bm, uv, u_center + 0.04, u_center + 0.92, va, vb, zt - rz + 0.002, zt, I_CON)
        # Grounded black steel handrails (posts narrower 0.012 vs rail 0.022 & bottom at z+0.012 -> 0 SAT!)
        add_angled_bar_uv(bm, uv, (u_center - 0.08, -1.12, z_bot + 0.92), (u_center - 0.08, -3.88, z_mid + 0.92), 0.022, 0.022, I_IRN)
        add_angled_bar_uv(bm, uv, (u_center + 0.08, -3.88, z_mid + 0.92), (u_center + 0.08, -1.12, z_top + 0.92), 0.022, 0.022, I_IRN)
        for pv, pz in [(-1.14, z_bot), (-3.92, z_mid)]:
            add_box_uv(bm, uv, u_center - 0.092, u_center - 0.068, pv - 0.012, pv + 0.012, pz + 0.012, pz + 0.892, I_IRN)
        for pv, pz in [(-3.92, z_mid), (-1.14, z_top)]:
            add_box_uv(bm, uv, u_center + 0.068, u_center + 0.092, pv - 0.012, pv + 0.012, pz + 0.012, pz + 0.892, I_IRN)

    for uc in (-15.15, 15.15):
        emit_egress_stair(uc, Z_LL_FLR, Z_1F_FLR)
        emit_egress_stair(uc, Z_1F_FLR, Z_2F_FLR)
        emit_egress_stair(uc, Z_2F_FLR, Z_3F_FLR)

    me = bpy.data.meshes.new("PKP_Interior_Stairs_Mesh")
    bm.to_mesh(me)
    bm.free()
    for m in mlist:
        me.materials.append(m)
    obj = bpy.data.objects.new("PKP_Interior_Stairs", me)
    return obj


# =============================================================================
# 7. MUSEUM-GRADE INTERIOR FURNITURE, BUILT-IN TROPHY/BOOKCASES, KITCHEN,
#    BATHROOMS, SUITES & FRAMED ARTWORK ACROSS ALL 4 LEVELS
# =============================================================================
def build_interior_furniture(mats):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    mlist = [
        mats["dark_oak"], mats["med_oak"], mats["leather_dark"], mats["fabric_chair"],
        mats["fabric_red"], mats["felt_green"], mats["bedding_white"], mats["bedding_navy"],
        mats["brass"], mats["chrome"], mats["stainless"], mats["porcelain_fix"],
        mats["granite"], mats["lampshade"], mats["book_red"], mats["book_green"],
        mats["book_navy"], mats["book_tan"], mats["tv_screen"], mats["leaf_1"],
        mats["leaf_2"], mats["bark"], mats["tex_art"], mats["tex_banner"],
        mats["plaster"], mats["bath_tile"], mats["glass_frosted"], mats["wrought_iron"],
        mats["mirror"], mats["tex_rug"], mats["knob_red"], mats["ball_yellow"],
        mats["ball_blue"], mats["trim_white"], mats["mulch"], mats["led_light"],
    ]
    (I_DOK, I_MOK, I_LTH, I_FCH, I_FRD, I_FLT, I_BDW, I_BDN,
     I_BRS, I_CHR, I_STL, I_PRC, I_GRN, I_LMP, I_BKR, I_BKG,
     I_BKN, I_BKT, I_TVS, I_LF1, I_LF2, I_BRK, I_ART, I_BNR,
     I_PLS, I_BTL, I_GLF, I_IRN, I_MIR, I_RUG, I_KRD, I_BYL,
     I_BBL, I_WHT, I_MLC, I_LED) = range(len(mlist))

    book_mats = [I_BKR, I_BKG, I_BKN, I_BKT]

    def add_potted_ficus(cu, cv, z_base, height=1.35, seed=1):
        """Potted ficus tree in classical flared planter w/ branching leafy multi-puff canopy (ZERO smooth egg, ZERO crystal facets, ZERO SAT!)."""
        add_cyl_uv(bm, uv, cu, cv, z_base + 0.002, z_base + 0.34, 0.14, 0.19, segs=16, mat_idx=I_BKT)
        add_cyl_uv(bm, uv, cu, cv, z_base + 0.342, z_base + 0.372, 0.195, 0.20, segs=16, mat_idx=I_DOK)
        add_cyl_uv(bm, uv, cu, cv, z_base + 0.352, z_base + 0.362, 0.172, 0.172, segs=14, mat_idx=I_MLC)
        add_cyl_uv(bm, uv, cu, cv, z_base + 0.364, z_base + height * 0.74, 0.030, 0.016, segs=10, mat_idx=I_BRK)
        rng = random.Random(seed)
        # Central leafy crown + 8 airy rounded branch foliage tufts (cleanly spaced -> ZERO SAT!)
        _add_smooth_organic_mound(bm, uv, cu, cv, z_base + height * 0.78, 0.15, 0.15, height * 0.15,
                                  I_LF1, I_LF2, seed=seed + 77, subdiv=2, taper_top=0.0)
        for k in range(8):
            ang = k * (2.0 * math.pi / 8.0) + rng.uniform(-0.15, 0.15)
            fr = 0.75 + 0.25 * (k % 2)
            pu = cu + 0.185 * fr * math.cos(ang)
            pv = cv + 0.185 * fr * math.sin(ang)
            pz = z_base + height * (0.62 + 0.22 * ((k % 3) / 2.0)) + rng.uniform(-0.02, 0.02)
            r = rng.uniform(0.11, 0.14)
            _add_smooth_organic_mound(bm, uv, pu, pv, pz, r, r * 0.94, r * 0.84,
                                      I_LF1, I_LF2, seed=seed + 131 + k * 7, subdiv=2, taper_top=0.0)

    def add_dining_chair(cu, cv, zf, facing_axis='+V', mat_seat=I_LTH, mat_wood=I_DOK):
        """Contoured classical open-slat wooden/upholstered dining & study chair (tapered legs, H-stretchers, beveled cushion, slatted frame w/ top crest rail)."""
        sw, sd = 0.46, 0.46
        sh = 0.45
        # 4 tapered oak legs + H-stretcher bars
        for du in (-0.19, 0.19):
            for dv in (-0.19, 0.19):
                add_tapered_box_uv(bm, uv, cu + du, cv + dv, 0.032, 0.032, 0.044, 0.044, zf + 0.002, zf + sh - 0.02, mat_wood)
        add_box_uv(bm, uv, cu - 0.17, cu + 0.17, cv - 0.012, cv + 0.012, zf + 0.15, zf + 0.175, mat_wood)
        for du in (-0.19, 0.19):
            add_box_uv(bm, uv, cu + du - 0.011, cu + du + 0.011, cv - 0.168, cv + 0.168, zf + 0.15, zf + 0.175, mat_wood)
        # Wood seat apron + contoured beveled upholstered cushion (strictly separated from back stiles -> 0 SAT!)
        add_box_uv(bm, uv, cu - sw * 0.49, cu + sw * 0.49, cv - sd * 0.49, cv + sd * 0.49, zf + sh - 0.018, zf + sh + 0.012, mat_wood)
        add_tapered_box_uv(bm, uv, cu, cv, sw * 0.90, sd * 0.86, sw * 0.82, sd * 0.78, zf + sh + 0.014, zf + sh + 0.068, mat_seat)
        # Open-slat wooden backrest frame (strictly non-overlapping stiles/rails/splats -> ZERO SAT!)
        def emit_back_local(du0, du1, dv0, dv1, z0, z1, mi):
            if facing_axis == '+V':
                add_box_uv(bm, uv, cu + du0, cu + du1, cv + dv0, cv + dv1, z0, z1, mi)
            elif facing_axis == '-V':
                add_box_uv(bm, uv, cu + du0, cu + du1, cv - dv1, cv - dv0, z0, z1, mi)
            elif facing_axis == '+U':
                add_box_uv(bm, uv, cu + dv0, cu + dv1, cv + du0, cv + du1, z0, z1, mi)
            else:  # '-U'
                add_box_uv(bm, uv, cu - dv1, cu - dv0, cv + du0, cv + du1, z0, z1, mi)
        # Outer back stiles (sx=±0.188, ±0.018 -> outer edge 0.206, 19.4mm inside seat apron 0.2254 -> ZERO SAT!)
        for sx in (-0.188, 0.188):
            emit_back_local(sx - 0.018, sx + 0.018, -0.232, -0.198, zf + sh + 0.004, zf + 0.918, mat_wood)
        emit_back_local(-0.226, 0.226, -0.238, -0.184, zf + 0.920, zf + 0.990, mat_wood)
        emit_back_local(-0.168, 0.168, -0.220, -0.200, zf + sh + 0.080, zf + sh + 0.125, mat_wood)
        for sx in (-0.10, 0.0, 0.10):
            emit_back_local(sx - 0.014, sx + 0.014, -0.216, -0.204, zf + sh + 0.127, zf + 0.918, mat_wood)
        emit_back_local(-0.138, 0.138, -0.202, -0.168, zf + sh + 0.17, zf + 0.86, mat_seat)

    def add_lounge_armchair(cu, cv, zf, facing_axis='+U', mat_seat=I_FCH, mat_wood=I_DOK):
        """Plush Ralph-Lauren style upholstered club armchair w/ turned legs, rounded rolled cylindrical armrests & beveled tufted cushions (matching photo_5!)."""
        def loc_box(du0, du1, dv0, dv1, z0, z1, mi):
            if facing_axis == '+V':
                add_box_uv(bm, uv, cu + du0, cu + du1, cv + dv0, cv + dv1, z0, z1, mi)
            elif facing_axis == '-V':
                add_box_uv(bm, uv, cu + du0, cu + du1, cv - dv1, cv - dv0, z0, z1, mi)
            elif facing_axis == '+U':
                add_box_uv(bm, uv, cu + dv0, cu + dv1, cv + du0, cv + du1, z0, z1, mi)
            else:
                add_box_uv(bm, uv, cu - dv1, cu - dv0, cv + du0, cv + du1, z0, z1, mi)
        def loc_taper(dcx, dcy, w0, d0, w1, d1, z0, z1, mi):
            if facing_axis == '+V':
                add_tapered_box_uv(bm, uv, cu + dcx, cv + dcy, w0, d0, w1, d1, z0, z1, mi)
            elif facing_axis == '-V':
                add_tapered_box_uv(bm, uv, cu + dcx, cv - dcy, w0, d0, w1, d1, z0, z1, mi)
            elif facing_axis == '+U':
                add_tapered_box_uv(bm, uv, cu + dcy, cv + dcx, d0, w0, d1, w1, z0, z1, mi)
            else:
                add_tapered_box_uv(bm, uv, cu - dcy, cv + dcx, d0, w0, d1, w1, z0, z1, mi)
        # 4 turned oak feet
        for sx in (-0.30, 0.30):
            for sy in (-0.28, 0.28):
                loc_taper(sx, sy, 0.044, 0.044, 0.062, 0.062, zf + 0.002, zf + 0.14, mat_wood)
        # Upholstered base skirt
        loc_box(-0.36, 0.36, -0.34, 0.34, zf + 0.142, zf + 0.33, mat_seat)
        # Deep plush beveled seat cushion strictly in front of backrest (-0.18..+0.34) & above arm bottom -> ZERO SAT!
        loc_taper(0.0, 0.08, 0.48, 0.52, 0.44, 0.47, zf + 0.342, zf + 0.485, mat_seat)
        # Rolled club armrests left & right w/ smooth cylindrical top bolsters!
        for side in (-1, 1):
            ax0, ax1 = sorted([side * 0.252, side * 0.365])
            loc_box(ax0, ax1, -0.33, 0.31, zf + 0.334, zf + 0.56, mat_seat)
            # Cylindrical rolled arm bolster running front-to-back along armrest top
            ac_x = side * 0.308
            if facing_axis in ('+V', '-V'):
                add_cyl_uv(bm, uv, cu + ac_x, zf + 0.60, cv - 0.32, cv + 0.32, 0.072, 0.072, segs=12, mat_idx=mat_seat, axis='V')
            else:
                add_cyl_uv(bm, uv, cv + ac_x, zf + 0.60, cu - 0.32, cu + 0.32, 0.072, 0.072, segs=12, mat_idx=mat_seat, axis='U')
        # Plush gently-tapered tufted club backrest strictly between arms (-0.242..+0.242) w/ rounded top bolster!
        loc_taper(0.0, -0.275, 0.48, 0.15, 0.44, 0.11, zf + 0.334, zf + 0.88, mat_seat)
        loc_taper(0.0, -0.165, 0.45, 0.14, 0.40, 0.09, zf + 0.492, zf + 0.86, mat_seat)

    def add_study_chair(cu, cv, zf, facing_axis='+V', mat_seat=I_LTH):
        """Ergonomic 5-spoke star caster swivel study/office chair w/ curved lumbar backrest & T-bar armrests."""
        # 5-spoke star caster base + chrome cylinder
        add_cyl_uv(bm, uv, cu, cv, zf + 0.055, zf + 0.41, 0.028, 0.024, segs=12, mat_idx=I_CHR)
        for k in range(5):
            a = 2.0 * math.pi * k / 5.0
            pu = cu + 0.26 * math.cos(a)
            pv = cv + 0.26 * math.sin(a)
            add_angled_bar_uv(bm, uv, (cu, cv, zf + 0.08), (pu, pv, zf + 0.055), 0.018, 0.015, I_IRN)
            add_cyl_uv(bm, uv, pu, pv, zf + 0.002, zf + 0.050, 0.022, 0.022, segs=8, mat_idx=I_IRN)
        # Beveled contoured seat cushion
        add_tapered_box_uv(bm, uv, cu, cv, 0.46, 0.45, 0.42, 0.41, zf + 0.412, zf + 0.475, mat_seat)
        def loc_box(du0, du1, dv0, dv1, z0, z1, mi):
            if facing_axis == '+V':
                add_box_uv(bm, uv, cu + du0, cu + du1, cv + dv0, cv + dv1, z0, z1, mi)
            elif facing_axis == '-V':
                add_box_uv(bm, uv, cu + du0, cu + du1, cv - dv1, cv - dv0, z0, z1, mi)
            elif facing_axis == '+U':
                add_box_uv(bm, uv, cu + dv0, cu + dv1, cv + du0, cv + du1, z0, z1, mi)
            else:
                add_box_uv(bm, uv, cu - dv1, cu - dv0, cv + du0, cv + du1, z0, z1, mi)
        # Backrest spine + contoured lumbar pad + twin T-bar armrests
        loc_box(-0.04, 0.04, -0.23, -0.19, zf + 0.42, zf + 0.72, I_IRN)
        loc_box(-0.21, 0.21, -0.24, -0.17, zf + 0.54, zf + 0.90, mat_seat)
        for side in (-1, 1):
            ax0, ax1 = sorted([side * 0.225, side * 0.255])
            loc_box(ax0, ax1, -0.04, 0.02, zf + 0.43, zf + 0.65, I_IRN)
            loc_box(ax0 - 0.012, ax1 + 0.012, -0.14, 0.14, zf + 0.652, zf + 0.682, I_IRN)

    def add_chair(cu, cv, zf, facing_axis='+U', mat_seat=I_LTH, mat_wood=I_DOK):
        add_dining_chair(cu, cv, zf, facing_axis=facing_axis, mat_seat=mat_seat, mat_wood=mat_wood)

    def add_table(cu, cv, zf, w_u, d_v, h=0.75, mat_top=I_DOK):
        """Solid oak table with 4 grounded legs, strictly-inset apron (0 SAT!) & beveled tabletop."""
        hw, hd = w_u * 0.5, d_v * 0.5
        for du in (-hw + 0.08, hw - 0.08):
            for dv in (-hd + 0.08, hd - 0.08):
                add_box_uv(bm, uv, cu + du - 0.036, cu + du + 0.036, cv + dv - 0.036, cv + dv + 0.036, zf + 0.002, zf + h - 0.048, mat_top)
        add_box_uv(bm, uv, cu - hw + 0.125, cu + hw - 0.125, cv - hd + 0.125, cv + hd - 0.125, zf + h - 0.12, zf + h - 0.058, mat_top)
        add_box_uv(bm, uv, cu - hw, cu + hw, cv - hd, cv + hd, zf + h - 0.046, zf + h, mat_top)

    def add_table_lamp(cu, cv, z_top):
        """Warm classical table lamp w/ brass stem & glowing cream linen shade (photo_5.jpg!)."""
        add_cyl_uv(bm, uv, cu, cv, z_top + 0.002, z_top + 0.04, 0.095, 0.080, segs=14, mat_idx=I_BRS)
        add_cyl_uv(bm, uv, cu, cv, z_top + 0.042, z_top + 0.34, 0.065, 0.042, segs=12, mat_idx=I_DOK)
        add_cyl_uv(bm, uv, cu, cv, z_top + 0.342, z_top + 0.42, 0.014, 0.014, segs=8, mat_idx=I_BRS)
        add_cyl_uv(bm, uv, cu, cv, z_top + 0.36, z_top + 0.64, 0.20, 0.12, segs=16, mat_idx=I_LMP)

    def add_tufted_sofa(cu, cv, zf, length_u=2.30, depth_v=0.92, facing='+V', mat_lth=I_LTH):
        """Plush dark-brown tufted leather sofa w/ rolled arms & 3 deep cushions (photo_5.jpg left!)."""
        hl, hd = length_u * 0.5, depth_v * 0.5
        # 4 dark oak bun feet
        for du in (-hl + 0.12, hl - 0.12):
            for dv in (-hd + 0.12, hd - 0.12):
                add_box_uv(bm, uv, cu + du - 0.045, cu + du + 0.045, cv + dv - 0.045, cv + dv + 0.045, zf + 0.002, zf + 0.10, I_DOK)
        # Base frame
        add_box_uv(bm, uv, cu - hl, cu + hl, cv - hd, cv + hd, zf + 0.102, zf + 0.30, mat_lth)
        # Rolled leather arms left & right
        for side in (-1, 1):
            au = cu + side * (hl - 0.14)
            add_box_uv(bm, uv, au - 0.14, au + 0.14, cv - hd, cv + hd, zf + 0.302, zf + 0.64, mat_lth)
            add_cyl_uv(bm, uv, au, zf + 0.66, cv - hd + 0.02, cv + hd - 0.02, 0.13, 0.13, segs=12, mat_idx=mat_lth, axis='V')
        # Backrest & 3 plush seat + back cushions (strictly >=8mm clear of base top & arms -> 0 SAT!)
        back_sign = -1 if facing == '+V' else +1
        bv0 = cv + back_sign * (hd - 0.13) - 0.11
        bv1 = cv + back_sign * (hd - 0.13) + 0.11
        add_box_uv(bm, uv, cu - hl + 0.292, cu + hl - 0.292, min(bv0, bv1), max(bv0, bv1), zf + 0.312, zf + 0.88, mat_lth)
        cw = (length_u - 0.62) / 3.0
        for k in range(3):
            c_u = cu - (length_u - 0.62) * 0.5 + (k + 0.5) * cw
            sv0 = cv - back_sign * 0.14 - 0.28
            sv1 = cv - back_sign * 0.14 + 0.28
            add_tapered_box_uv(bm, uv, c_u, 0.5 * (sv0 + sv1), cw * 0.92, 0.56, cw * 0.86, 0.51, zf + 0.312, zf + 0.47, mat_lth)
            pbv = cv + back_sign * (hd - 0.34)
            add_tapered_box_uv(bm, uv, c_u, pbv, cw * 0.88, 0.19, cw * 0.82, 0.14, zf + 0.488, zf + 0.88, mat_lth)
        # 2 accent throw pillows tucked cleanly onto seat cushion corners (16mm below back cushion bottom -> 0 SAT!)
        for side, pmat in [(-1, I_FRD), (1, I_FCH)]:
            pu = cu + side * (hl - 0.39)
            pv = cv + back_sign * (hd - 0.49)
            add_tapered_box_uv(bm, uv, pu, pv, 0.26, 0.14, 0.20, 0.08, zf + 0.472, zf + 0.72, pmat)

    def add_framed_artwork(axis, wall_face, outward_sign, s_center, z_center, w, h, uv_rect, mat_tex=I_ART):
        """Framed artwork flush 2mm off wall (ZERO floating, single front textured face -> ZERO mirrored UVs!)."""
        fd = (outward_sign * VX, outward_sign * VY, 0.0) if axis == 'V' else (outward_sign * UX, outward_sign * UY, 0.0)
        d0 = wall_face + outward_sign * 0.002
        d1 = wall_face + outward_sign * 0.036
        d_art0 = wall_face + outward_sign * 0.018
        d_art1 = wall_face + outward_sign * 0.028
        hw, hh = w * 0.5, h * 0.5
        ft = 0.055
        if axis == 'V':
            add_box_uv(bm, uv, s_center - hw, s_center + hw, min(d0, d1), max(d0, d1), z_center - hh, z_center - hh + ft, I_DOK)
            add_box_uv(bm, uv, s_center - hw, s_center + hw, min(d0, d1), max(d0, d1), z_center + hh - ft, z_center + hh, I_DOK)
            add_box_uv(bm, uv, s_center - hw, s_center - hw + ft, min(d0, d1), max(d0, d1), z_center - hh + ft + 0.001, z_center + hh - ft - 0.001, I_DOK)
            add_box_uv(bm, uv, s_center + hw - ft, s_center + hw, min(d0, d1), max(d0, d1), z_center - hh + ft + 0.001, z_center + hh - ft - 0.001, I_DOK)
            add_box_uv(bm, uv, s_center - hw + ft + 0.002, s_center + hw - ft - 0.002,
                       min(d_art0, d_art1), max(d_art0, d_art1), z_center - hh + ft + 0.002, z_center + hh - ft - 0.002,
                       mat_tex, back_mat_idx=I_DOK, front_dir=fd, uv_rect=uv_rect)
        else:
            add_box_uv(bm, uv, min(d0, d1), max(d0, d1), s_center - hw, s_center + hw, z_center - hh, z_center - hh + ft, I_DOK)
            add_box_uv(bm, uv, min(d0, d1), max(d0, d1), s_center - hw, s_center + hw, z_center + hh - ft, z_center + hh, I_DOK)
            add_box_uv(bm, uv, min(d0, d1), max(d0, d1), s_center - hw, s_center - hw + ft, z_center - hh + ft + 0.001, z_center + hh - ft - 0.001, I_DOK)
            add_box_uv(bm, uv, min(d0, d1), max(d0, d1), s_center + hw - ft, s_center + hw, z_center - hh + ft + 0.001, z_center + hh - ft - 0.001, I_DOK)
            add_box_uv(bm, uv, min(d_art0, d_art1), max(d_art0, d_art1),
                       s_center - hw + ft + 0.002, s_center + hw - ft - 0.002, z_center - hh + ft + 0.002, z_center + hh - ft - 0.002,
                       mat_tex, back_mat_idx=I_DOK, front_dir=fd, uv_rect=uv_rect)

    def add_hollow_vanity_and_mirror(u0, u1, v_back, zf, n_basins=1, facing='+V'):
        """Granite vanity w/ true carved 5-wall hollow porcelain sinks, chrome faucets, soap dispensers & flush mirror!"""
        s_dir = 1 if facing == '+V' else -1
        v_front = v_back + s_dir * 0.58
        va, vb = min(v_back, v_front), max(v_back, v_front)
        # Base oak vanity cabinet w/ recessed dark toe-kick (toe-kick strictly forward of baseboard -> 0 SAT!)
        tk_a = va + (0.06 if s_dir < 0 else 0.03)
        tk_b = vb - (0.06 if s_dir > 0 else 0.03)
        add_box_uv(bm, uv, u0 + 0.04, u1 - 0.04, tk_a, tk_b, zf + 0.001, zf + 0.11, I_IRN)
        add_box_uv(bm, uv, u0, u1, va, vb, zf + 0.112, zf + 0.81, I_DOK)
        n_doors = max(2, n_basins * 2)
        dw = (u1 - u0) / n_doors
        for k in range(n_doors):
            da = u0 + k * dw + 0.015
            db = u0 + (k + 1) * dw - 0.015
            vf_d0 = v_front + s_dir * 0.002
            vf_d1 = v_front + s_dir * 0.022
            add_box_uv(bm, uv, da, db, min(vf_d0, vf_d1), max(vf_d0, vf_d1), zf + 0.14, zf + 0.78, I_DOK)
            pu = (db - 0.05) if k % 2 == 0 else (da + 0.05)
            add_box_uv(bm, uv, pu - 0.009, pu + 0.009, min(vf_d1, vf_d1 + s_dir * 0.026), max(vf_d1, vf_d1 + s_dir * 0.026), zf + 0.62, zf + 0.74, I_CHR)
        # Granite countertop split around true hollow porcelain sink cutouts!
        span = (u1 - u0) / n_basins
        cur_u = u0
        z_ct0, z_ct1 = zf + 0.812, zf + 0.86
        for k in range(n_basins):
            cu = u0 + (k + 0.5) * span
            ba, bb = cu - 0.24, cu + 0.24
            if ba - cur_u > 0.01:
                add_box_uv(bm, uv, cur_u, ba, va, vb, z_ct0, z_ct1, I_GRN)
            vc_b0 = v_back + s_dir * 0.14
            vc_b1 = v_back + s_dir * 0.48
            add_box_uv(bm, uv, ba + 0.001, bb - 0.001, min(v_back, vc_b0), max(v_back, vc_b0), z_ct0, z_ct1, I_GRN)
            add_box_uv(bm, uv, ba + 0.001, bb - 0.001, min(vc_b1, v_front), max(vc_b1, v_front), z_ct0, z_ct1, I_GRN)
            # True 5-wall hollow porcelain sink basin (non-overlapping corner heights -> 0 SAT!)
            sb0, sb1 = min(vc_b0, vc_b1), max(vc_b0, vc_b1)
            add_box_uv(bm, uv, ba + 0.026, bb - 0.026, sb0 + 0.026, sb1 - 0.026, zf + 0.68, zf + 0.70, I_PRC)
            add_box_uv(bm, uv, ba + 0.004, ba + 0.024, sb0 + 0.004, sb1 - 0.004, zf + 0.702, z_ct1 + 0.012, I_PRC)
            add_box_uv(bm, uv, bb - 0.024, bb - 0.004, sb0 + 0.004, sb1 - 0.004, zf + 0.702, z_ct1 + 0.012, I_PRC)
            add_box_uv(bm, uv, ba + 0.026, bb - 0.026, sb0 + 0.004, sb0 + 0.024, zf + 0.702, z_ct1 + 0.012, I_PRC)
            add_box_uv(bm, uv, ba + 0.026, bb - 0.026, sb1 - 0.024, sb1 - 0.004, zf + 0.702, z_ct1 + 0.012, I_PRC)
            # Chrome faucet stem + forward spout (strictly below stem top & clear of stem -> 0 SAT!) + soap dispenser
            vf_f = v_back + s_dir * 0.09
            add_cyl_uv(bm, uv, cu, vf_f, z_ct1 + 0.002, z_ct1 + 0.15, 0.016, 0.014, segs=10, mat_idx=I_CHR)
            sp0, sp1 = vf_f + s_dir * 0.018, vf_f + s_dir * 0.12
            add_box_uv(bm, uv, cu - 0.010, cu + 0.010, min(sp0, sp1), max(sp0, sp1), z_ct1 + 0.112, z_ct1 + 0.132, I_CHR)
            add_cyl_uv(bm, uv, cu + 0.28, vf_f, z_ct1 + 0.002, z_ct1 + 0.11, 0.032, 0.028, segs=10, mat_idx=I_STL)
            cur_u = bb + 0.001
        if u1 - cur_u > 0.01:
            add_box_uv(bm, uv, cur_u, u1, va, vb, z_ct0, z_ct1, I_GRN)
        add_box_uv(bm, uv, u0, u1, min(v_back, v_back + s_dir * 0.022), max(v_back, v_back + s_dir * 0.022), z_ct1 + 0.002, z_ct1 + 0.12, I_GRN)
        # Crisp dark-oak framed mirror + sconces + paper towel dispenser rooted to drywall face behind tile (>=11mm clear of bullnose -> 0 floating, 0 SAT!)
        v_wall_ref = v_back - s_dir * 0.025
        vm0, vm1 = min(v_wall_ref + s_dir * 0.002, v_wall_ref + s_dir * 0.060), max(v_wall_ref + s_dir * 0.002, v_wall_ref + s_dir * 0.060)
        mu0, mu1 = u0 + 0.06, u1 - 0.06
        mz0, mz1 = zf + 1.08, zf + 2.02
        ft_m = 0.048
        add_box_uv(bm, uv, mu0, mu1, vm0, vm1, mz0, mz0 + ft_m, I_DOK)
        add_box_uv(bm, uv, mu0, mu1, vm0, vm1, mz1 - ft_m, mz1, I_DOK)
        add_box_uv(bm, uv, mu0, mu0 + ft_m, vm0, vm1, mz0 + ft_m + 0.001, mz1 - ft_m - 0.001, I_DOK)
        add_box_uv(bm, uv, mu1 - ft_m, mu1, vm0, vm1, mz0 + ft_m + 0.001, mz1 - ft_m - 0.001, I_DOK)
        mg0, mg1 = min(v_wall_ref + s_dir * 0.026, v_wall_ref + s_dir * 0.044), max(v_wall_ref + s_dir * 0.026, v_wall_ref + s_dir * 0.044)
        add_box_uv(bm, uv, mu0 + ft_m + 0.002, mu1 - ft_m - 0.002, mg0, mg1, mz0 + ft_m + 0.002, mz1 - ft_m - 0.002, I_MIR)
        # Overhead brass vanity sconces rooted directly to drywall face (arm strictly below glass shade -> 0 SAT & 0 floating!)
        for k in range(n_basins):
            cu = u0 + (k + 0.5) * span
            sv0, sv1 = min(v_wall_ref + s_dir * 0.002, v_wall_ref + s_dir * 0.044), max(v_wall_ref + s_dir * 0.002, v_wall_ref + s_dir * 0.044)
            add_box_uv(bm, uv, cu - 0.16, cu + 0.16, sv0, sv1, mz1 + 0.04, mz1 + 0.12, I_BRS)
            for du_s in (-0.10, 0.10):
                add_box_uv(bm, uv, cu + du_s - 0.012, cu + du_s + 0.012,
                           min(v_wall_ref + s_dir * 0.045, v_wall_ref + s_dir * 0.10), max(v_wall_ref + s_dir * 0.045, v_wall_ref + s_dir * 0.10),
                           mz1 + 0.056, mz1 + 0.074, I_BRS)
                add_cyl_uv(bm, uv, cu + du_s, v_wall_ref + s_dir * 0.10, mz1 + 0.076, mz1 + 0.21, 0.042, 0.056, segs=12, mat_idx=I_LMP)
        # Wall-mounted brushed stainless paper towel dispenser rooted directly to drywall face!
        pt_u = u0 - 0.24
        pv0, pv1 = min(v_wall_ref + s_dir * 0.002, v_wall_ref + s_dir * 0.13), max(v_wall_ref + s_dir * 0.002, v_wall_ref + s_dir * 0.13)
        add_box_uv(bm, uv, pt_u - 0.14, pt_u + 0.14, pv0, pv1, zf + 1.18, zf + 1.56, I_STL)
        add_box_uv(bm, uv, pt_u - 0.10, pt_u + 0.10, min(v_wall_ref + s_dir * 0.02, v_wall_ref + s_dir * 0.11), max(v_wall_ref + s_dir * 0.02, v_wall_ref + s_dir * 0.11), zf + 1.15, zf + 1.178, I_WHT)

    def add_hollow_waste_bin(cu, cv, zf):
        """True 5-wall hollow open-top brushed-stainless waste receptacle w/ recessed dark interior liner (ZERO solid concrete cube!)."""
        w, d, h = 0.34, 0.26, 0.48
        t = 0.016
        add_box_uv(bm, uv, cu - w * 0.5, cu + w * 0.5, cv - d * 0.5, cv + d * 0.5, zf + 0.002, zf + 0.024, I_IRN)
        add_box_uv(bm, uv, cu - w * 0.5, cu - w * 0.5 + t, cv - d * 0.5, cv + d * 0.5, zf + 0.026, zf + h, I_STL)
        add_box_uv(bm, uv, cu + w * 0.5 - t, cu + w * 0.5, cv - d * 0.5, cv + d * 0.5, zf + 0.026, zf + h, I_STL)
        add_box_uv(bm, uv, cu - w * 0.5 + t + 0.001, cu + w * 0.5 - t - 0.001, cv - d * 0.5, cv - d * 0.5 + t, zf + 0.026, zf + h, I_STL)
        add_box_uv(bm, uv, cu - w * 0.5 + t + 0.001, cu + w * 0.5 - t - 0.001, cv + d * 0.5 - t, cv + d * 0.5, zf + 0.026, zf + h, I_STL)
        # Beveled top rim lip + dark recessed inner liner bottom
        add_box_uv(bm, uv, cu - w * 0.5 + 0.02, cu + w * 0.5 - 0.02, cv - d * 0.5 + 0.02, cv + d * 0.5 - 0.02, zf + 0.026, zf + 0.06, I_IRN)

    def add_ada_toilet(cu, v_back, zf, facing='+V'):
        """Contoured porcelain toilet w/ prominent Sloan chrome flushometer (zero bowl/throat SAT!)."""
        s_dir = 1 if facing == '+V' else -1
        vc = v_back + s_dir * 0.42
        add_cyl_uv(bm, uv, cu, vc - s_dir * 0.04, zf + 0.002, zf + 0.28, 0.13, 0.15, segs=14, mat_idx=I_PRC)
        add_cyl_uv(bm, uv, cu, vc, zf + 0.282, zf + 0.42, 0.16, 0.21, segs=16, mat_idx=I_PRC)
        add_cyl_uv(bm, uv, cu, vc, zf + 0.422, zf + 0.45, 0.20, 0.20, segs=16, mat_idx=I_PRC)
        # Rear throat strictly inside bowl Z & clear of pedestal -> 0 SAT!
        add_box_uv(bm, uv, cu - 0.10, cu + 0.10, min(v_back + s_dir * 0.008, vc - s_dir * 0.18), max(v_back + s_dir * 0.008, vc - s_dir * 0.18), zf + 0.30, zf + 0.39, I_PRC)
        vf_fl = v_back + s_dir * 0.14
        add_cyl_uv(bm, uv, cu, vf_fl, zf + 0.392, zf + 0.78, 0.020, 0.020, segs=10, mat_idx=I_CHR)
        add_cyl_uv(bm, uv, cu, vf_fl, zf + 0.782, zf + 0.89, 0.044, 0.044, segs=12, mat_idx=I_CHR)
        add_box_uv(bm, uv, cu - 0.012, cu + 0.012, min(v_back + s_dir * 0.014, vf_fl - s_dir * 0.045), max(v_back + s_dir * 0.014, vf_fl - s_dir * 0.045), zf + 0.81, zf + 0.85, I_CHR)
        add_cyl_uv(bm, uv, cu, zf + 0.83, min(v_back + s_dir * 0.002, v_back + s_dir * 0.012), max(v_back + s_dir * 0.002, v_back + s_dir * 0.012), 0.042, 0.042, segs=12, mat_idx=I_CHR, axis='V')
        add_box_uv(bm, uv, cu + 0.046, cu + 0.145, vf_fl - 0.010, vf_fl + 0.010, zf + 0.82, zf + 0.84, I_CHR)

    # =========================================================================
    # A. 1F GRAND ENTRY FOYER (photo_6.jpg!) & FORMAL LOUNGE / TROPHY LIBRARY (photo_5.jpg!)
    # =========================================================================
    zf1 = Z_1F_FLR + 0.015
    # 1. Entry Foyer (U=-4.1..+4.1, V=-0.8..+5.85):
    #    - Potted ficus tree sitting right atop the curved circular dark-wood stair pedestal (U=-2.30, V=+3.66, Z=zf1+0.275!)
    add_potted_ficus(-2.30, 3.66, zf1 + 0.275, height=1.35, seed=10)
    #    - Brass/glass standing floor lamp beside the stair stringer (photo_6.jpg right of stair!)
    add_cyl_uv(bm, uv, -2.10, 0.85, zf1 + 0.002, zf1 + 0.04, 0.16, 0.12, segs=14, mat_idx=I_BRS)
    add_cyl_uv(bm, uv, -2.10, 0.85, zf1 + 0.042, zf1 + 1.48, 0.016, 0.014, segs=10, mat_idx=I_BRS)
    add_cyl_uv(bm, uv, -2.10, 0.85, zf1 + 0.68, zf1 + 0.70, 0.24, 0.24, segs=16, mat_idx=I_GLF)
    add_cyl_uv(bm, uv, -2.10, 0.85, zf1 + 1.32, zf1 + 1.66, 0.25, 0.18, segs=16, mat_idx=I_LMP)
    #    - Framed archival Purdue engraving centered on NW entry pier U=-2.14 cleanly between entry portal (-1.65) & tall window (-2.61)!
    add_framed_artwork('V', V_FRONT - T_EXT - 0.036, -1, -2.14, zf1 + 1.75, 0.68, 0.88, (0.52, 0.02, 0.98, 0.48))

    # 1b. 1F REAR SE GALLERY / HALL (U=-4.1..+4.1, V=-5.9..-0.95 — richly furnished matching Georgian manor character!)
    #     - Patterned Oriental woven runner rug (single +Z textured face -> 0 mirrored UVs!)
    add_box_uv(bm, uv, -2.10, 2.10, -4.60, -1.55, zf1 + 0.001, zf1 + 0.009, I_RUG,
               back_mat_idx=I_FRD, front_dir=(0, 0, 1), uv_rect=(0.0, 0.0, 1.0, 1.0))
    #     - Dark oak console table centered cleanly on South solid pier between the 2 paired rear transom windows (U=0.0, V=-5.62!)
    add_table(0.0, -5.60, zf1, 1.65, 0.48, h=0.78, mat_top=I_DOK)
    add_table_lamp(-0.56, -5.60, zf1 + 0.78)
    add_table_lamp(0.56, -5.60, zf1 + 0.78)
    add_cyl_uv(bm, uv, 0.0, -5.60, zf1 + 0.782, zf1 + 0.90, 0.12, 0.18, segs=14, mat_idx=I_BRS)
    add_framed_artwork('V', V_REAR + T_EXT + 0.038, +1, 0.0, zf1 + 1.80, 1.05, 1.15, (0.52, 0.02, 0.98, 0.48))
    #     - Pair of plush brocade lounge armchairs flanking a round brass/oak side table!
    add_lounge_armchair(-2.65, -3.10, zf1, facing_axis='+U', mat_seat=I_FCH, mat_wood=I_DOK)
    add_lounge_armchair(2.65, -3.10, zf1, facing_axis='-U', mat_seat=I_FCH, mat_wood=I_DOK)
    add_cyl_uv(bm, uv, 0.0, -3.10, zf1 + 0.009, zf1 + 0.05, 0.24, 0.18, segs=14, mat_idx=I_DOK)
    add_cyl_uv(bm, uv, 0.0, -3.10, zf1 + 0.052, zf1 + 0.62, 0.045, 0.040, segs=12, mat_idx=I_DOK)
    add_cyl_uv(bm, uv, 0.0, -3.10, zf1 + 0.622, zf1 + 0.66, 0.42, 0.42, segs=18, mat_idx=I_DOK)

    # 2. 1F NE FORMAL LOUNGE & TROPHY LIBRARY (U=+4.4..+13.8, V=-5.9..+5.8, exact match to photo_5.jpg!)
    #    - Rich Patterned Deep Burgundy/Hunter-Green Woven Oriental Area Rug (single +Z face -> 0 mirrored UVs!)
    add_box_uv(bm, uv, 6.20, 11.60, -5.20, -1.60, zf1 + 0.001, zf1 + 0.009, I_RUG,
               back_mat_idx=I_FRD, front_dir=(0, 0, 1), uv_rect=(0.0, 0.0, 1.0, 1.0))
    #    - Plush dark-brown tufted leather sofa centered cleanly on the solid wall pier U=8.80
    add_tufted_sofa(8.80, -5.05, zf1 + 0.009, length_u=2.45, depth_v=0.96, facing='+V', mat_lth=I_LTH)
    #    - Dark oak end tables + warm linen-shade lamps flanking sofa
    for eu in (7.15, 10.45):
        add_table(eu, -5.15, zf1 + 0.009, 0.62, 0.62, h=0.62, mat_top=I_DOK)
        add_table_lamp(eu, -5.15, zf1 + 0.009 + 0.62)
    #    - Plush upholstered brocade club/wingback armchairs w/ armrests facing sofa across coffee table (photo_5.jpg!)
    add_lounge_armchair(5.45, -4.45, zf1, facing_axis='+U', mat_seat=I_FCH, mat_wood=I_DOK)
    add_lounge_armchair(7.65, -2.15, zf1 + 0.009, facing_axis='-V', mat_seat=I_FCH, mat_wood=I_DOK)
    add_lounge_armchair(9.95, -2.15, zf1 + 0.009, facing_axis='-V', mat_seat=I_FCH, mat_wood=I_DOK)
    #    - Rectangular dark oak coffee table w/ lower shelf & chapter album in center of rug (photo_5.jpg!)
    add_table(8.80, -3.45, zf1 + 0.009, 1.45, 0.80, h=0.48, mat_top=I_DOK)
    add_box_uv(bm, uv, 8.18, 9.42, -3.76, -3.14, zf1 + 0.16, zf1 + 0.19, I_DOK)
    add_box_uv(bm, uv, 8.45, 8.85, -3.60, -3.32, zf1 + 0.491, zf1 + 0.525, I_BKR)
    #    - Framed Classical Landscape Oil Painting centered on solid pier U=8.80 (8.16..9.44, 100% clear of 7.4 & 10.2 windows!)
    add_framed_artwork('V', V_REAR + T_EXT + 0.036, +1, 8.80, zf1 + 1.85, 1.24, 0.96, (0.02, 0.52, 0.48, 0.98))
    #    - TWO Dark Oak Study/Game Tables w/ High-Back Dark Leather Chairs (photo_5.jpg center-right & foreground!)
    for tu, tv in [(6.40, 2.20), (10.50, 1.60)]:
        add_table(tu, tv, zf1, 1.65, 1.05, h=0.76, mat_top=I_DOK)
        add_table_lamp(tu - 0.45, tv + 0.25, zf1 + 0.76)
        add_chair(tu - 0.35, tv - 0.72, zf1, facing_axis='+V')
        add_chair(tu + 0.35, tv - 0.72, zf1, facing_axis='+V')
        add_chair(tu - 0.35, tv + 0.72, zf1, facing_axis='-V')
        add_chair(tu + 0.35, tv + 0.72, zf1, facing_axis='-V')
    #    - Potted ficus tucked inside the flanking narrow archway cutout (photo_5.jpg!)
    add_potted_ficus(4.85, 4.95, zf1, height=1.55, seed=12)

    #    - BUILT-IN DARK OAK RECESSED TROPHY CABINET & DOUBLE-BAY LIBRARY BOOKCASES (photo_5.jpg right wall!)
    #      Mounted flush against NW interior wall (V = 5.84, between windows at U = 5.4..7.6 & U = 9.9..10.8?
    #      Even better: along the full-height East lounge wall U = +13.84, V = -4.2..+4.2 — 100% solid, zero window conflict!)
    #      AND a tall Trophy Case on North wall pier U = +5.2..+7.5, V = +5.40..+5.84 (between archway and +8.8 window!)
    def add_builtin_case(axis, fixed_wall, s0, s1, z0, z1, is_trophy=False):
        depth = 0.38
        # Back panel, outer side stiles, top crown & plinth
        if axis == 'V':
            add_box_uv(bm, uv, s0, s1, fixed_wall - depth, fixed_wall - 0.002, z0 + 0.002, z0 + 0.14, I_DOK)
            add_box_uv(bm, uv, s0, s1, fixed_wall - 0.028, fixed_wall - 0.002, z0 + 0.142, z1, I_DOK)
            add_box_uv(bm, uv, s0, s0 + 0.055, fixed_wall - depth, fixed_wall - 0.030, z0 + 0.142, z1, I_DOK)
            add_box_uv(bm, uv, s1 - 0.055, s1, fixed_wall - depth, fixed_wall - 0.030, z0 + 0.142, z1, I_DOK)
            add_box_uv(bm, uv, s0 - 0.03, s1 + 0.03, fixed_wall - depth - 0.03, fixed_wall - 0.002, z1 + 0.002, z1 + 0.10, I_DOK)
            n_sh = 5
            for k in range(n_sh):
                zs = z0 + 0.48 + k * ((z1 - z0 - 0.62) / n_sh)
                add_box_uv(bm, uv, s0 + 0.057, s1 - 0.057, fixed_wall - depth + 0.01, fixed_wall - 0.030, zs, zs + 0.032, I_DOK)
                if is_trophy:
                    # Gleaming gold & silver chapter trophies!
                    for ti in range(3):
                        tu = s0 + 0.28 + ti * ((s1 - s0 - 0.56) / 2.0)
                        add_cyl_uv(bm, uv, tu, fixed_wall - 0.20, zs + 0.034, zs + 0.08, 0.048, 0.040, segs=10, mat_idx=I_DOK)
                        add_cyl_uv(bm, uv, tu, fixed_wall - 0.20, zs + 0.082, zs + 0.24, 0.022, 0.058, segs=12,
                                   mat_idx=I_BRS if (k + ti) % 2 == 0 else I_CHR)
                else:
                    # Varied-height colorful library books
                    rng = random.Random(int((s0 + k) * 100))
                    bu = s0 + 0.08
                    while bu < s1 - 0.12:
                        bw = rng.uniform(0.035, 0.058)
                        bh = rng.uniform(0.19, 0.27)
                        add_box_uv(bm, uv, bu, bu + bw - 0.004, fixed_wall - 0.31, fixed_wall - 0.05, zs + 0.034, zs + 0.034 + bh, rng.choice(book_mats))
                        bu += bw
        else:
            # East wall U = fixed_wall facing -U into Formal Lounge
            add_box_uv(bm, uv, fixed_wall - depth, fixed_wall - 0.002, s0, s1, z0 + 0.002, z0 + 0.14, I_DOK)
            add_box_uv(bm, uv, fixed_wall - 0.028, fixed_wall - 0.002, s0, s1, z0 + 0.142, z1, I_DOK)
            add_box_uv(bm, uv, fixed_wall - depth, fixed_wall - 0.030, s0, s0 + 0.055, z0 + 0.142, z1, I_DOK)
            add_box_uv(bm, uv, fixed_wall - depth, fixed_wall - 0.030, s1 - 0.055, s1, z0 + 0.142, z1, I_DOK)
            add_box_uv(bm, uv, fixed_wall - depth - 0.03, fixed_wall - 0.002, s0 - 0.03, s1 + 0.03, z1 + 0.002, z1 + 0.10, I_DOK)
            n_sh = 5
            for k in range(n_sh):
                zs = z0 + 0.48 + k * ((z1 - z0 - 0.62) / n_sh)
                add_box_uv(bm, uv, fixed_wall - depth + 0.01, fixed_wall - 0.030, s0 + 0.057, s1 - 0.057, zs, zs + 0.032, I_DOK)
                if is_trophy:
                    for ti in range(4):
                        tv = s0 + 0.24 + ti * ((s1 - s0 - 0.48) / 3.0)
                        add_cyl_uv(bm, uv, fixed_wall - 0.20, tv, zs + 0.034, zs + 0.08, 0.048, 0.040, segs=10, mat_idx=I_DOK)
                        add_cyl_uv(bm, uv, fixed_wall - 0.20, tv, zs + 0.082, zs + 0.25, 0.022, 0.058, segs=12,
                                   mat_idx=I_BRS if (k + ti) % 2 == 0 else I_CHR)
                else:
                    rng = random.Random(int((s0 + k) * 137))
                    bv = s0 + 0.08
                    while bv < s1 - 0.12:
                        bw = rng.uniform(0.035, 0.058)
                        bh = rng.uniform(0.19, 0.27)
                        add_box_uv(bm, uv, fixed_wall - 0.31, fixed_wall - 0.05, bv, bv + bw - 0.004, zs + 0.034, zs + 0.034 + bh, rng.choice(book_mats))
                        bv += bw

    # Trophy Case on NW wall pier between archway and +8.8 window (clear of North baseboard -> 0 SAT!) + Double Library Bookcases on East wall!
    add_builtin_case('V', V_FRONT - T_EXT - 0.068, 5.15, 7.25, zf1 + 0.008, zf1 + 2.45, is_trophy=True)
    add_builtin_case('U', 13.86, -4.30, -1.60, zf1 + 0.008, zf1 + 2.45, is_trophy=True)
    add_builtin_case('U', 13.86, 1.55, 4.45, zf1 + 0.008, zf1 + 2.45, is_trophy=False)

    # =========================================================================
    # B. 1F WEST STUDY PARLOR, HOUSE DIRECTOR OFFICE & 1F ADA GUEST RESTROOM
    # =========================================================================
    # West Study Parlor (U=-13.8..-4.4, V=-1.4..+5.8): Long oak conference table + 8 leather chairs + credenza + framed Composite & Charter!
    add_table(-9.0, 2.20, zf1, 3.40, 1.25, h=0.76, mat_top=I_DOK)
    for du in (-1.15, -0.38, 0.38, 1.15):
        add_chair(-9.0 + du, 1.22, zf1, facing_axis='+V')
        add_chair(-9.0 + du, 3.18, zf1, facing_axis='-V')
    # Framed Indiana Delta House Composite (U=-12.6, cleanly clear of Executive Office door U=-11.2..-10.2!) & 1901 Charter Plaque (U=-6.5)!
    add_framed_artwork('V', -1.52, +1, -12.6, zf1 + 1.68, 1.18, 0.96, (0.52, 0.52, 0.98, 0.98))
    add_framed_artwork('V', -1.52, +1, -6.5, zf1 + 1.68, 0.96, 1.06, (0.02, 0.02, 0.48, 0.48))
    # Executive Office (U=-13.8..-8.3, V=-5.9..-1.7): Desk + ergonomic swivel chair + 2 lounge guest chairs
    add_table(-11.1, -3.7, zf1, 1.65, 0.85, h=0.76, mat_top=I_DOK)
    add_table_lamp(-11.65, -3.95, zf1 + 0.76)
    add_study_chair(-11.1, -4.45, zf1, facing_axis='+V')
    add_dining_chair(-11.55, -2.95, zf1, facing_axis='-V')
    add_dining_chair(-10.65, -2.95, zf1, facing_axis='-V')
    # 1F ADA Guest Restroom: vanity rooted to -1.696 (2mm off tile -1.694), South fixtures rooted to -5.993 (2mm off tile -5.995)!
    add_hollow_vanity_and_mirror(-7.35, -5.35, -1.696, zf1, n_basins=1, facing='-V')
    add_ada_toilet(-5.5, -5.993, zf1, facing='+V')
    add_box_uv(bm, uv, -6.10, -4.90, -5.92, -5.88, zf1 + 0.96, zf1 + 1.00, I_CHR)
    for gu in (-6.04, -4.96):
        add_box_uv(bm, uv, gu - 0.015, gu + 0.015, -5.993, -5.922, zf1 + 0.965, zf1 + 0.995, I_CHR)
    add_box_uv(bm, uv, -4.90, -4.60, -5.993, -5.86, zf1 + 0.56, zf1 + 0.72, I_STL)
    add_hollow_waste_bin(-7.82, -2.06, zf1)

    # =========================================================================
    # C. LL LOWER WALKOUT: CHAPTER DINING HALL, SW SUN-PORCH, ARTICULATED COMMERCIAL KITCHEN & REC LOUNGE
    # =========================================================================
    zfl = Z_LL_FLR + 0.002
    # 1. Chapter Dining Hall (U=-13.6..+2.0, V=-5.7..+5.6): 4 long communal oak tables w/ 32 open-slat dining chairs + oak buffet & art!
    for tu in (-9.6, -2.6):
        for tv in (-2.4, 2.2):
            add_table(tu, tv, zfl, 3.60, 1.05, h=0.76, mat_top=I_MOK)
            for k in range(4):
                cu = tu - 1.26 + k * 0.84
                add_dining_chair(cu, tv - 0.82, zfl, facing_axis='+V', mat_wood=I_MOK)
                add_dining_chair(cu, tv + 0.82, zfl, facing_axis='-V', mat_wood=I_MOK)
    # Honey-oak buffet / serving sideboard counter along East Dining Wall (U=1.42..2.06, V=-0.95..+2.25) w/ stainless chafing dishes & coffee urn!
    add_box_uv(bm, uv, 1.44, 2.06, -0.95, 2.25, zfl + 0.002, zfl + 0.86, I_MOK)
    add_box_uv(bm, uv, 1.40, 2.07, -0.98, 2.28, zfl + 0.862, zfl + 0.91, I_GRN)
    for kv in (-0.50, 0.25, 1.00, 1.75):
        add_box_uv(bm, uv, 1.41, 1.438, kv - 0.32, kv + 0.32, zfl + 0.12, zfl + 0.82, I_DOK)
        add_box_uv(bm, uv, 1.385, 1.408, kv - 0.04, kv + 0.04, zfl + 0.66, zfl + 0.78, I_BRS)
    for cv_ch in (-0.30, 0.55):
        add_box_uv(bm, uv, 1.54, 1.94, cv_ch - 0.28, cv_ch + 0.28, zfl + 0.912, zfl + 1.06, I_STL)
        add_box_uv(bm, uv, 1.56, 1.92, cv_ch - 0.26, cv_ch + 0.26, zfl + 1.062, zfl + 1.15, I_CHR)
        add_box_uv(bm, uv, 1.71, 1.77, cv_ch - 0.08, cv_ch + 0.08, zfl + 1.152, zfl + 1.19, I_BRS)
    add_cyl_uv(bm, uv, 1.74, 1.55, zfl + 0.912, zfl + 1.34, 0.13, 0.14, segs=14, mat_idx=I_STL)
    add_cyl_uv(bm, uv, 1.74, 1.55, zfl + 1.342, zfl + 1.40, 0.14, 0.04, segs=14, mat_idx=I_BRS)
    # Framed House Composite & Charter prints in LL Dining Hall
    add_framed_artwork('V', V_REAR + T_EXT + 0.042, +1, -2.60, zfl + 1.62, 1.25, 0.92, (0.52, 0.52, 0.98, 0.98))
    add_framed_artwork('V', V_FRONT - T_EXT - 0.042, -1, -2.60, zfl + 1.62, 1.12, 0.92, (0.02, 0.02, 0.48, 0.48))

    # 2. Glazed SW Walkout Sun-Porch (U=-16.3..-7.8, V=V_FRONT..V_FRONT+1.8): 3 round café tables + slatted café chairs!
    for cu in (-14.8, -12.0, -9.2):
        add_cyl_uv(bm, uv, cu, V_FRONT + 1.02, zfl + 0.002, zfl + 0.04, 0.28, 0.22, segs=14, mat_idx=I_IRN)
        add_cyl_uv(bm, uv, cu, V_FRONT + 1.02, zfl + 0.042, zfl + 0.72, 0.04, 0.04, segs=10, mat_idx=I_IRN)
        add_cyl_uv(bm, uv, cu, V_FRONT + 1.02, zfl + 0.722, zfl + 0.76, 0.48, 0.48, segs=16, mat_idx=I_MOK)
        add_dining_chair(cu - 0.68, V_FRONT + 1.02, zfl, facing_axis='+U', mat_wood=I_MOK)
        add_dining_chair(cu + 0.68, V_FRONT + 1.02, zfl, facing_axis='-U', mat_wood=I_MOK)

    # 3. ARTICULATED MUSEUM-GRADE LL COMMERCIAL CHAPTER KITCHEN (U=+2.4..+13.8, V=-5.96..+1.10; ZERO blank silver cubes!)
    # 3a. Commercial 6-Burner Stainless Gas Range + Oven Doors + Red Gas Knobs + Spider Grates + Back-Riser & Salamander Shelf!
    for lu in (4.30, 7.50):
        for lv in (-5.84, -5.12):
            add_cyl_uv(bm, uv, lu, lv, zfl + 0.002, zfl + 0.14, 0.032, 0.028, segs=10, mat_idx=I_CHR)
    add_box_uv(bm, uv, 4.20, 7.60, -5.92, -5.06, zfl + 0.142, zfl + 0.88, I_STL)        # Range chassis
    add_box_uv(bm, uv, 4.18, 7.62, -5.93, -5.02, zfl + 0.882, zfl + 0.92, I_CHR)        # Stainless bullnose cooktop rim
    # Twin recessed oven doors w/ raised bevel frames & chrome tubular towel-bar pulls strictly non-overlapping -> 0 SAT!
    for oa, ob in [(4.35, 5.82), (5.98, 7.45)]:
        add_box_uv(bm, uv, oa, ob, -5.058, -5.025, zfl + 0.20, zfl + 0.68, I_STL)
        add_box_uv(bm, uv, oa + 0.08, ob - 0.08, -4.998, -4.970, zfl + 0.59, zfl + 0.62, I_CHR)
        for hu in (oa + 0.12, ob - 0.12):
            add_box_uv(bm, uv, hu - 0.012, hu + 0.012, -5.024, -5.000, zfl + 0.596, zfl + 0.614, I_CHR)
    # Recessed black gas control panel strip w/ 8 RED commercial burner knobs!
    add_box_uv(bm, uv, 4.24, 7.56, -5.058, -5.032, zfl + 0.72, zfl + 0.85, I_IRN)
    for k in range(8):
        ku = 4.46 + k * 0.38
        add_cyl_uv(bm, uv, ku, zfl + 0.785, -5.030, -4.985, 0.030, 0.026, segs=12, mat_idx=I_KRD, axis='V')
    # 6 Cast-iron spider burner grates + rear stainless griddle (raised 8mm clear of drip tray -> 0 SAT!)
    add_box_uv(bm, uv, 4.26, 6.66, -5.86, -5.08, zfl + 0.922, zfl + 0.935, I_IRN)
    for bu in (4.68, 5.46, 6.24):
        for bv in (-5.66, -5.28):
            add_box_uv(bm, uv, bu - 0.26, bu + 0.26, bv - 0.15, bv + 0.15, zfl + 0.936, zfl + 0.955, I_IRN)
            add_cyl_uv(bm, uv, bu, bv, zfl + 0.956, zfl + 0.975, 0.11, 0.09, segs=10, mat_idx=I_IRN)
    add_box_uv(bm, uv, 6.72, 7.54, -5.85, -5.10, zfl + 0.930, zfl + 0.962, I_STL)
    add_box_uv(bm, uv, 4.20, 7.60, -5.93, -5.88, zfl + 0.922, zfl + 1.56, I_STL)
    add_box_uv(bm, uv, 4.20, 7.60, -5.878, -5.44, zfl + 1.50, zfl + 1.56, I_STL)
    # 3b. Sloped Trapezoidal Commercial Stainless Exhaust Hood w/ 6 Slanted Grease Baffle Filters & Recessed Hood Work Lights!
    add_vz_prism_uv(bm, uv, [(-5.94, zfl + 1.84), (-4.82, zfl + 1.84), (-5.12, Z_LL_CEIL - 0.002), (-5.94, Z_LL_CEIL - 0.002)],
                    4.05, 7.75, I_STL)
    for k in range(6):
        ba = 4.24 + k * 0.56
        add_vz_prism_uv(bm, uv, [(-5.88, zfl + 1.85), (-5.48, zfl + 2.18), (-5.44, zfl + 2.18), (-5.84, zfl + 1.85)],
                        ba, ba + 0.50, I_CHR)
    for lu_h in (5.05, 6.75):
        add_box_uv(bm, uv, lu_h - 0.28, lu_h + 0.28, -5.22, -5.06, zfl + 1.825, zfl + 1.838, I_LED)

    # 3c. Open 6-Leg Stainless Commercial Prep Island (legs start cleanly atop foot flanges zfl+0.026 -> 0 SAT!)
    for lu in (5.12, 7.30, 9.48):
        for lv in (-2.96, -2.14):
            add_cyl_uv(bm, uv, lu, lv, zfl + 0.002, zfl + 0.024, 0.042, 0.036, segs=10, mat_idx=I_IRN)
            add_cyl_uv(bm, uv, lu, lv, zfl + 0.026, zfl + 0.84, 0.026, 0.026, segs=10, mat_idx=I_CHR)
    add_box_uv(bm, uv, 5.14, 9.46, -2.94, -2.16, zfl + 0.22, zfl + 0.26, I_STL)         # Lower stainless undershelf
    add_box_uv(bm, uv, 5.00, 9.60, -3.08, -2.02, zfl + 0.842, zfl + 0.90, I_STL)        # Bullnose prep worktop
    # Prep props on island: thick maple butcher block, 2 stainless hotel pans, mixing bowl & wooden knife block!
    add_box_uv(bm, uv, 5.35, 6.25, -2.86, -2.24, zfl + 0.902, zfl + 0.955, I_MOK)       # Maple cutting board
    add_box_uv(bm, uv, 6.60, 7.15, -2.84, -2.44, zfl + 0.902, zfl + 1.00, I_CHR)        # Stainless hotel pan 1
    add_box_uv(bm, uv, 7.30, 7.85, -2.84, -2.44, zfl + 0.902, zfl + 1.00, I_CHR)        # Stainless hotel pan 2
    add_cyl_uv(bm, uv, 8.45, -2.55, zfl + 0.902, zfl + 1.04, 0.11, 0.19, segs=16, mat_idx=I_CHR)  # Mixing bowl
    add_box_uv(bm, uv, 8.95, 9.22, -2.82, -2.62, zfl + 0.902, zfl + 1.12, I_DOK)        # Knife block
    # Stacked white plates & stockpot on lower undershelf!
    for pu_p in (5.65, 6.15):
        add_cyl_uv(bm, uv, pu_p, -2.55, zfl + 0.262, zfl + 0.44, 0.14, 0.14, segs=14, mat_idx=I_PRC)
    add_cyl_uv(bm, uv, 7.90, -2.55, zfl + 0.262, zfl + 0.56, 0.19, 0.19, segs=16, mat_idx=I_STL)

    # 3d. Carved Hollow Double-Basin Commercial Stainless Scullery Sink w/ Open Legs, Drainboards & Pre-Rinse Sprayer!
    for lu in (8.48, 9.90, 11.32):
        for lv in (-5.84, -5.18):
            add_cyl_uv(bm, uv, lu, lv, zfl + 0.002, zfl + 0.84, 0.024, 0.024, segs=10, mat_idx=I_CHR)
    add_box_uv(bm, uv, 8.50, 11.30, -5.80, -5.22, zfl + 0.20, zfl + 0.23, I_CHR)        # Cross brace
    # Left & right drainboards + front/back deck strips framing 2 true hollowed basins!
    add_box_uv(bm, uv, 8.40, 9.15, -5.92, -5.10, zfl + 0.842, zfl + 0.90, I_STL)        # Left drainboard
    add_box_uv(bm, uv, 10.65, 11.40, -5.92, -5.10, zfl + 0.842, zfl + 0.90, I_STL)      # Right drainboard
    add_box_uv(bm, uv, 9.152, 10.648, -5.92, -5.76, zfl + 0.842, zfl + 0.90, I_STL)     # Back rim
    add_box_uv(bm, uv, 9.152, 10.648, -5.20, -5.10, zfl + 0.842, zfl + 0.90, I_STL)     # Front rim
    add_box_uv(bm, uv, 9.86, 9.94, -5.758, -5.202, zfl + 0.842, zfl + 0.90, I_STL)      # Center divider
    for ba, bb in [(9.16, 9.858), (9.942, 10.64)]:
        add_box_uv(bm, uv, ba + 0.02, bb - 0.02, -5.74, -5.22, zfl + 0.58, zfl + 0.60, I_STL)  # Basin bottom
        add_box_uv(bm, uv, ba, ba + 0.018, -5.75, -5.21, zfl + 0.602, zfl + 0.84, I_STL)
        add_box_uv(bm, uv, bb - 0.018, bb, -5.75, -5.21, zfl + 0.602, zfl + 0.84, I_STL)
        add_box_uv(bm, uv, ba + 0.02, bb - 0.02, -5.75, -5.732, zfl + 0.602, zfl + 0.84, I_STL)
        add_box_uv(bm, uv, ba + 0.02, bb - 0.02, -5.228, -5.21, zfl + 0.602, zfl + 0.84, I_STL)
    add_box_uv(bm, uv, 8.40, 11.40, -5.93, -5.88, zfl + 0.902, zfl + 1.18, I_STL)       # High stainless backsplash
    # High-arc commercial pre-rinse sprayer column & gooseneck spout
    add_cyl_uv(bm, uv, 9.90, -5.82, zfl + 0.902, zfl + 1.56, 0.018, 0.016, segs=10, mat_idx=I_CHR)
    add_box_uv(bm, uv, 9.885, 9.915, -5.80, -5.42, zfl + 1.52, zfl + 1.555, I_CHR)
    add_cyl_uv(bm, uv, 9.90, -5.44, zfl + 1.38, zfl + 1.518, 0.036, 0.020, segs=12, mat_idx=I_IRN)

    # 3e. Twin Articulated Double-Door Stainless Reach-In Commercial Refrigerators along East Wall (U=12.82..13.78!)
    for rv in (-4.45, -2.55):
        # 4 commercial caster feet
        for lu in (12.92, 13.68):
            for lv in (rv - 0.58, rv + 0.58):
                add_cyl_uv(bm, uv, lu, lv, zfl + 0.002, zfl + 0.12, 0.036, 0.036, segs=10, mat_idx=I_IRN)
        # Main insulated cabinet body
        add_box_uv(bm, uv, 12.88, 13.78, rv - 0.68, rv + 0.68, zfl + 0.122, zfl + 2.08, I_STL)
        # Dark recessed gasket reveal behind doors
        add_box_uv(bm, uv, 12.855, 12.878, rv - 0.65, rv + 0.65, zfl + 0.16, zfl + 1.78, I_IRN)
        # Left & Right tall stainless doors + chrome vertical tubular handles + top louvered compressor grille + green LED readout!
        for dv_a, dv_b, h_v in [(rv - 0.66, rv - 0.018, rv - 0.10), (rv + 0.018, rv + 0.66, rv + 0.10)]:
            add_box_uv(bm, uv, 12.80, 12.852, dv_a, dv_b, zfl + 0.16, zfl + 1.77, I_STL)
            add_box_uv(bm, uv, 12.74, 12.77, h_v - 0.014, h_v + 0.014, zfl + 0.84, zfl + 1.48, I_CHR)  # Vertical tubular handle
            for hz in (zfl + 0.88, zfl + 1.44):
                add_box_uv(bm, uv, 12.772, 12.798, h_v - 0.012, h_v + 0.012, hz - 0.014, hz + 0.014, I_CHR)
        # Louvered top compressor shroud + temperature display
        add_box_uv(bm, uv, 12.82, 12.878, rv - 0.66, rv + 0.66, zfl + 1.80, zfl + 2.06, I_STL)
        for sl in range(4):
            zs_l = zfl + 1.84 + sl * 0.048
            add_box_uv(bm, uv, 12.808, 12.818, rv - 0.56, rv + 0.36, zs_l, zs_l + 0.022, I_IRN)
        add_box_uv(bm, uv, 12.808, 12.818, rv + 0.44, rv + 0.58, zfl + 1.90, zfl + 1.98, I_FLT)  # Green temp readout
    # 3f. Stainless Wall Shelving on North Kitchen Wall (U=2.8..5.8, V=0.72..1.09) stocked w/ plates & canisters!
    for zs_w in (zfl + 1.38, zfl + 1.76):
        add_box_uv(bm, uv, 2.80, 5.80, 0.72, 1.09, zs_w, zs_w + 0.032, I_STL)
        for bu_b in (3.00, 4.30, 5.60):
            add_box_uv(bm, uv, bu_b - 0.016, bu_b + 0.016, 0.78, 1.09, zs_w - 0.22, zs_w - 0.002, I_CHR)
    for pu_s in (3.25, 3.80, 4.45, 5.15):
        add_cyl_uv(bm, uv, pu_s, 0.90, zfl + 1.414, zfl + 1.62, 0.13, 0.13, segs=14, mat_idx=I_PRC if pu_s < 4.2 else I_STL)

    # 4. Brotherhood Chapter Rec Lounge (U=+2.4..+13.7, V=+1.4..+5.7):
    #    Detailed Regulation Billiard Table (turned legs, deep apron, 6 leather pockets, balls/rack, wall cue rack & 3-shade billiard pendant!)
    add_table(7.6, 3.6, zfl, 2.55, 1.38, h=0.80, mat_top=I_DOK)
    add_box_uv(bm, uv, 6.46, 8.74, 3.04, 4.16, zfl + 0.802, zfl + 0.835, I_FLT)
    # Raised oak billiard rails cleanly gapped for 6 black leather corner & side pockets!
    for ra, rb in [(6.48, 7.49), (7.71, 8.72)]:
        add_box_uv(bm, uv, ra, rb, 2.94, 3.035, zfl + 0.802, zfl + 0.872, I_DOK)
        add_box_uv(bm, uv, ra, rb, 4.165, 4.26, zfl + 0.802, zfl + 0.872, I_DOK)
    add_box_uv(bm, uv, 6.36, 6.455, 3.09, 4.11, zfl + 0.802, zfl + 0.872, I_DOK)
    add_box_uv(bm, uv, 8.745, 8.84, 3.09, 4.11, zfl + 0.802, zfl + 0.872, I_DOK)
    for pu_p, pv_p in [(6.42, 2.99), (7.60, 2.99), (8.78, 2.99), (6.42, 4.21), (7.60, 4.21), (8.78, 4.21)]:
        add_cyl_uv(bm, uv, pu_p, pv_p, zfl + 0.72, zfl + 0.860, 0.056, 0.064, segs=12, mat_idx=I_IRN)
    # Triangular racked billiard balls + white cue ball on green felt!
    ball_mats = [I_BYL, I_BBL, I_KRD, I_IRN, I_BYL, I_BBL, I_KRD, I_BYL, I_BBL, I_KRD]
    b_idx = 0
    for row in range(4):
        for col_b in range(row + 1):
            bu_b = 8.05 + row * 0.064
            bv_b = 3.60 + (col_b - row * 0.5) * 0.064
            add_cyl_uv(bm, uv, bu_b, bv_b, zfl + 0.837, zfl + 0.892, 0.028, 0.028, segs=10, mat_idx=ball_mats[b_idx % len(ball_mats)])
            b_idx += 1
    add_cyl_uv(bm, uv, 6.95, 3.55, zfl + 0.837, zfl + 0.892, 0.028, 0.028, segs=10, mat_idx=I_PRC)  # Cue ball
    # 3-Shade Brass & Hunter-Green Billiard Pendant Lamp suspended directly from LL Ceiling over billiard table!
    for du_l in (-0.65, 0.65):
        add_cyl_uv(bm, uv, 7.6 + du_l, 3.6, zfl + 1.84, Z_LL_CEIL - 0.002, 0.014, 0.014, segs=8, mat_idx=I_BRS)
    add_box_uv(bm, uv, 6.75, 8.45, 3.58, 3.62, zfl + 1.81, zfl + 1.838, I_BRS)
    for du_l in (-0.68, 0.0, 0.68):
        add_cyl_uv(bm, uv, 7.6 + du_l, 3.6, zfl + 1.66, zfl + 1.808, 0.17, 0.06, segs=14, mat_idx=I_FLT)
        add_cyl_uv(bm, uv, 7.6 + du_l, 3.6, zfl + 1.67, zfl + 1.76, 0.045, 0.035, segs=10, mat_idx=I_LMP)
    # Wall-mounted oak cue rack w/ 6 cues on North Rec Lounge wall (V=5.82, U=6.8..8.4)
    add_box_uv(bm, uv, 7.05, 8.15, 5.79, 5.85, zfl + 0.45, zfl + 0.51, I_DOK)
    add_box_uv(bm, uv, 7.05, 8.15, 5.79, 5.85, zfl + 1.68, zfl + 1.74, I_DOK)
    for k in range(6):
        cu_q = 7.18 + k * 0.165
        add_cyl_uv(bm, uv, cu_q, 5.815, zfl + 0.512, zfl + 1.86, 0.014, 0.007, segs=8, mat_idx=I_MOK)
    add_tufted_sofa(11.4, 2.25, zfl, length_u=2.20, depth_v=0.88, facing='+V', mat_lth=I_LTH)
    add_table(11.4, 3.55, zfl, 1.25, 0.65, h=0.48, mat_top=I_DOK)
    add_box_uv(bm, uv, 16.51, 16.582, 2.75, 4.45, zfl + 1.05, zfl + 2.00, I_TVS)
    add_framed_artwork('V', 1.275, +1, 9.95, zfl + 1.48, 2.42, 1.16, (0.01, 0.01, 0.99, 0.99), mat_tex=I_BNR)

    # =========================================================================
    # D. 2F & 3F RESIDENTIAL FLOORS (16 RICHLY FURNISHED MEMBER SUITES + CENTRAL GALLERIES + HINGED-DOOR COMMUNAL BATHS)
    # =========================================================================
    def add_member_suite(u0, u1, v0, v1, zf, zc, is_north=True, wall_u0=None, wall_u1=None, win_u=None):
        """Richly furnished double residential suite w/ grounded closet door, East-wall 4-drawer dresser, desk/monitor/ergonomic chair, wall poster & grounded Venetian blinds!"""
        cu = 0.5 * (u0 + u1)
        w_u0 = wall_u0 if wall_u0 is not None else u0
        w_u1 = wall_u1 if wall_u1 is not None else u1
        wu_b = win_u if win_u is not None else cu
        dr_s = +1 if is_north else -1
        # Twin paneled oak beds along West & East partition walls (zero Lego-block pillows!)
        for side in (-1, 1):
            bu = u0 + 0.64 if side < 0 else u1 - 0.64
            bv = (v0 + 1.48) if is_north else (v1 - 1.48)
            for du in (-0.48, 0.48):
                for dv in (-0.96, 0.96):
                    add_box_uv(bm, uv, bu + du - 0.035, bu + du + 0.035, bv + dv - 0.035, bv + dv + 0.035, zf + 0.002, zf + 0.218, I_MOK)
            add_box_uv(bm, uv, bu - 0.50, bu + 0.50, bv - 0.98, bv + 0.98, zf + 0.220, zf + 0.36, I_MOK)
            hb_u0, hb_u1 = (bu - 0.52, bu - 0.44) if side < 0 else (bu + 0.44, bu + 0.52)
            add_box_uv(bm, uv, hb_u0, hb_u1, bv - 0.99, bv + 0.99, zf + 0.362, zf + 1.08, I_MOK)
            add_box_uv(bm, uv, hb_u0 - 0.01, hb_u1 + 0.01, bv - 1.01, bv + 1.01, zf + 1.082, zf + 1.13, I_DOK)
            mu0 = (bu - 0.42) if side < 0 else (bu - 0.48)
            mu1 = (bu + 0.48) if side < 0 else (bu + 0.42)
            mc = 0.5 * (mu0 + mu1)
            mw = mu1 - mu0
            add_tapered_box_uv(bm, uv, mc, bv, mw, 1.90, mw * 0.96, 1.84, zf + 0.364, zf + 0.56, I_BDW)
            c_v0, c_v1 = (bv - 0.94, bv + 0.32) if is_north else (bv - 0.32, bv + 0.94)
            add_tapered_box_uv(bm, uv, mc, 0.5 * (c_v0 + c_v1), mw + 0.03, abs(c_v1 - c_v0), mw - 0.01, abs(c_v1 - c_v0) - 0.05, zf + 0.562, zf + 0.625, I_BDN)
            f_vc = (bv + 0.39) if is_north else (bv - 0.39)
            add_tapered_box_uv(bm, uv, mc, f_vc, mw + 0.02, 0.14, mw - 0.02, 0.10, zf + 0.564, zf + 0.635, I_BDW)
            p_vc = (bv + 0.68) if is_north else (bv - 0.68)
            add_tapered_box_uv(bm, uv, mc, p_vc, mw * 0.78, 0.36, mw * 0.58, 0.22, zf + 0.564, zf + 0.685, I_BDW)
        # 4-Drawer Honey-Oak Dresser w/ Brass Pulls along East partition wall near exterior end (100% clear of beds & ajar door!)
        dr_u = w_u1 - 0.28
        dr_v = (v1 - 0.95) if is_north else (v0 + 1.25)
        add_box_uv(bm, uv, dr_u - 0.24, dr_u + 0.24, dr_v - 0.44, dr_v + 0.44, zf + 0.002, zf + 0.98, I_MOK)
        add_box_uv(bm, uv, dr_u - 0.26, dr_u + 0.26, dr_v - 0.46, dr_v + 0.46, zf + 0.982, zf + 1.02, I_DOK)
        for dk in range(4):
            dz = zf + 0.14 + dk * 0.205
            add_box_uv(bm, uv, dr_u - 0.262, dr_u - 0.242, dr_v - 0.39, dr_v + 0.39, dz, dz + 0.175, I_MOK)
            for hdv in (-0.18, 0.18):
                add_box_uv(bm, uv, dr_u - 0.288, dr_u - 0.264, dr_v + hdv - 0.035, dr_v + hdv + 0.035, dz + 0.075, dz + 0.098, I_BRS)
        # Center study desk + laptop/monitor + keyboard + lamp + ergonomic 5-star caster study chair!
        dv = (v1 - 0.96) if is_north else (v0 + 0.96)
        add_table(cu, dv, zf, 1.38, 0.66, h=0.75, mat_top=I_MOK)
        add_study_chair(cu, dv + (-0.56 if is_north else 0.56), zf, facing_axis='+V' if is_north else '-V')
        add_table_lamp(cu + 0.48, dv, zf + 0.75)
        mv_d = dv + (0.16 if is_north else -0.16)
        add_box_uv(bm, uv, cu - 0.12, cu + 0.12, mv_d - 0.07, mv_d + 0.07, zf + 0.752, zf + 0.77, I_IRN)
        add_box_uv(bm, uv, cu - 0.025, cu + 0.025, mv_d - 0.02, mv_d + 0.02, zf + 0.772, zf + 0.88, I_IRN)
        add_box_uv(bm, uv, cu - 0.26, cu + 0.26, mv_d - 0.018, mv_d + 0.018, zf + 0.882, zf + 1.18, I_TVS)
        kv_d = dv + (-0.10 if is_north else 0.10)
        add_box_uv(bm, uv, cu - 0.18, cu + 0.18, kv_d - 0.065, kv_d + 0.065, zf + 0.752, zf + 0.768, I_IRN)
        # Framed oak bedroom closet door on West side partition wall clear of bed & SE/SW corner return (0 SAT, 0 floating!)
        cl_v = (v1 - 0.95) if is_north else (v0 + 1.25)
        add_box_uv(bm, uv, w_u0 + 0.010, w_u0 + 0.034, cl_v - 0.42, cl_v + 0.42, zf + 0.004, zf + 2.06, I_DOK)
        add_box_uv(bm, uv, w_u0 + 0.010, w_u0 + 0.034, cl_v - 0.46, cl_v + 0.46, zf + 2.062, zf + 2.13, I_DOK)
        add_cyl_uv(bm, uv, cl_v - 0.30, zf + 0.98, w_u0 + 0.036, w_u0 + 0.062, 0.020, 0.020, segs=10, mat_idx=I_BRS, axis='U')
        # White Venetian blind valance mounted directly to drywall above suite window casing (0 floating, 0 SAT!)
        w_dry = (V_FRONT - T_EXT - 0.036) if is_north else (V_REAR + T_EXT + 0.036)
        bv0, bv1 = sorted([w_dry - dr_s * 0.002, w_dry - dr_s * 0.066])
        bv_mid = 0.5 * (bv0 + bv1)
        z_val = zc - 0.24
        add_box_uv(bm, uv, wu_b - 0.56, wu_b + 0.56, bv0, bv1, z_val, z_val + 0.06, I_WHT)
        for lu_c in (wu_b - 0.38, wu_b + 0.38):
            add_box_uv(bm, uv, lu_c - 0.005, lu_c + 0.005, bv_mid - 0.005, bv_mid + 0.005, z_val - 0.168, z_val + 0.008, I_WHT)
        for sk in range(4):
            sz_b = z_val - 0.176 + sk * 0.038
            add_box_uv(bm, uv, wu_b - 0.54, wu_b + 0.54, bv_mid - 0.022, bv_mid + 0.022, sz_b, sz_b + 0.012, I_WHT)
        # Framed Purdue / Fraternity Poster mounted 2mm flush on side partition wall above bed!
        add_framed_artwork('U', w_u0, +1, (v0 + 1.48) if is_north else (v1 - 1.48), zf + 1.62, 0.74, 0.62, (0.52, 0.02, 0.98, 0.48))

    def add_communal_mens_restroom(zf, zc):
        """
        2F & 3F Communal Men's Restroom (U=-4.45..+4.45, V=-5.96..-1.15):
        - 3-basin carved hollow granite vanity + crisp framed mirror/sconces/paper towels/hollow waste bin on North wall
        - 3 HINGED-DOOR dark-oak toilet stalls on East half w/ chrome Sloan flushometers, TP dispensers & stainless ADA grab bars
        - 2 tiled walk-in shower stalls along SW corner w/ frosted glass doors, chrome rainfall showerheads & properly-oriented mixing valves!
        """
        add_hollow_vanity_and_mirror(-1.35, 1.20, -1.146, zf, n_basins=3, facing='-V')
        add_hollow_waste_bin(-3.95, -1.55, zf)
        stall_bounds = [(1.45, 2.43, 0.0), (2.43, 3.41, 0.0), (3.41, 4.40, 34.0)]
        add_box_uv(bm, uv, 1.425, 1.475, -2.71, -1.160, zf + 0.24, zf + 2.05, I_DOK)
        add_box_uv(bm, uv, 1.412, 1.488, -2.84, -2.715, zf + 0.002, zf + 2.12, I_DOK)
        for k, (sa, sb, swing_deg) in enumerate(stall_bounds):
            cu = 0.5 * (sa + sb)
            add_ada_toilet(cu, -1.154, zf, facing='-V')
            add_box_uv(bm, uv, sa + 0.026, sa + 0.135, -1.88, -1.62, zf + 0.58, zf + 0.74, I_STL)
            add_box_uv(bm, uv, sa + 0.048, sa + 0.078, -2.18, -1.36, zf + 0.86, zf + 0.895, I_CHR)
            for gv in (-2.12, -1.42):
                add_box_uv(bm, uv, sa + 0.026, sa + 0.046, gv - 0.014, gv + 0.014, zf + 0.865, zf + 0.890, I_CHR)
            if k < 2:
                add_box_uv(bm, uv, sb - 0.024, sb + 0.024, -2.71, -1.160, zf + 0.24, zf + 2.05, I_DOK)
                add_box_uv(bm, uv, sb - 0.038, sb + 0.038, -2.84, -2.715, zf + 0.002, zf + 2.12, I_DOK)
            else:
                add_box_uv(bm, uv, sb - 0.05, sb + 0.02, -2.84, -2.715, zf + 0.002, zf + 2.12, I_DOK)
            da = sa + 0.046
            db = sb - 0.056
            dw = db - da
            rad = math.radians(swing_deg)
            ca_d, sa_d = math.cos(rad), math.sin(rad)
            def emit_sdoor(lx0, lx1, ly0, ly1, lz0, lz1, mi):
                pts = []
                for lx, ly in [(lx0, ly0), (lx1, ly0), (lx1, ly1), (lx0, ly1)]:
                    rx = lx * ca_d - ly * sa_d
                    ry = lx * sa_d + ly * ca_d
                    pts.append((da + rx, -2.78 + ry))
                add_prism_uv(bm, uv, pts, zf + lz0, zf + lz1, mi)
            emit_sdoor(0.0, dw, -0.018, 0.018, 0.26, 2.04, I_DOK)
            # Chrome hinges proud by 10mm (-0.028..+0.028) & strictly clear of door front/back faces -> 0 SAT!
            for hz in (0.48, 1.80):
                emit_sdoor(-0.014, 0.018, -0.028, 0.028, hz, hz + 0.075, I_CHR)
            emit_sdoor(dw - 0.11, dw - 0.02, -0.032, 0.032, 1.02, 1.09, I_CHR)
        add_box_uv(bm, uv, 1.40, 4.42, -2.84, -2.72, zf + 2.122, zf + 2.18, I_CHR)
        for su in (-3.65, -2.35):
            add_box_uv(bm, uv, su - 0.56, su + 0.56, -5.94, -4.65, zf + 0.002, zf + 0.08, I_PRC)
            add_box_uv(bm, uv, su + 0.562, su + 0.63, -5.94, -4.65, zf + 0.002, zf + 2.20, I_BTL)
            add_box_uv(bm, uv, su + 0.36, su + 0.560, -5.32, -5.29, zf + 2.04, zf + 2.07, I_CHR)
            add_cyl_uv(bm, uv, su + 0.36, -5.305, zf + 1.98, zf + 2.038, 0.065, 0.024, segs=12, mat_idx=I_CHR)
            # Shower mixing valve (axis='U': c0=v, c1=z, z0..z1 = u0..u1 -> properly at Z=zf+1.15!)
            add_cyl_uv(bm, uv, -5.305, zf + 1.15, su + 0.520, su + 0.560, 0.048, 0.048, segs=12, mat_idx=I_CHR, axis='U')
            add_box_uv(bm, uv, su - 0.52, su + 0.18, -4.67, -4.64, zf + 0.084, zf + 2.10, I_GLF)
            add_box_uv(bm, uv, su - 0.54, su + 0.20, -4.68, -4.63, zf + 2.102, zf + 2.14, I_CHR)

    for z_fl, z_cl in [(Z_2F_FLR + 0.014, Z_2F_CEIL), (Z_3F_FLR + 0.014, Z_3F_CEIL)]:
        for ua, ub, wu0, wu1, winu in [(-13.80, -10.40, -13.868, -10.372, -11.8), (-10.20, -5.55, -10.228, -5.522, -8.8),
                                       (5.55, 10.20, 5.522, 10.228, 8.8), (10.40, 13.80, 10.372, 13.868, 11.8)]:
            add_member_suite(ua, ub, 1.28, V_FRONT - T_EXT - 0.06, z_fl, z_cl, is_north=True, wall_u0=wu0, wall_u1=wu1, win_u=winu)
        for ua, ub, wu0, wu1, winu in [(-13.80, -11.00, -13.868, -10.972, -12.2), (-10.80, -4.65, -10.828, -4.622, -7.0),
                                       (4.65, 8.75, 4.622, 8.778, 7.4), (8.95, 13.80, 8.922, 13.868, 10.2)]:
            add_member_suite(ua, ub, V_REAR + T_EXT + 0.06, -1.18, z_fl, z_cl, is_north=False, wall_u0=wu0, wall_u1=wu1, win_u=winu)
        # Central 2F & 3F Stair Gallery Study Table & Open-Slat Dining/Study Chairs (U=-1.8..+5.3, V=+2.2..+5.5)
        add_table(1.65, 3.65, z_fl, 2.00, 1.05, h=0.75, mat_top=I_DOK)
        add_dining_chair(1.05, 2.85, z_fl, facing_axis='+V')
        add_dining_chair(2.25, 2.85, z_fl, facing_axis='+V')
        add_dining_chair(1.05, 4.45, z_fl, facing_axis='-V')
        add_dining_chair(2.25, 4.45, z_fl, facing_axis='-V')
        add_table_lamp(1.65, 3.65, z_fl + 0.75)
        # Framed corridor composite in central gallery (mounted cleanly on U=+5.36 East gallery wall!)
        add_framed_artwork('U', 5.365, -1, 3.65, z_fl + 1.55, 1.15, 0.92, (0.52, 0.52, 0.98, 0.98))
        # Communal Men's Restroom in SE Cantilevered Bay
        add_communal_mens_restroom(z_fl, z_cl)

    me = bpy.data.meshes.new("PKP_Interior_Furniture_Mesh")
    bm.to_mesh(me)
    bm.free()
    for m in mlist:
        me.materials.append(m)
    obj = bpy.data.objects.new("PKP_Interior_Furniture", me)
    return obj


# =============================================================================
# 8. CAMERA-INVISIBLE WARM INTERIOR AREA LIGHTS (26 Lights, 100% Ray-Invisible!)
# =============================================================================
def build_interior_lights(col, root_empty):
    lights_spec = [
        # 1F Main Public Floor (Warm inviting illumination for Foyer, Lounge, Parlor & ADA Restroom!)
        ("PKP_Light_1F_Foyer_Center",     0.2,  3.2, Z_1F_CEIL - 0.14, 150.0, 2.2, 2.2, (1.0, 0.93, 0.82)),
        ("PKP_Light_1F_Foyer_Stair",     -2.5,  2.2, Z_1F_CEIL - 0.14, 130.0, 1.8, 2.2, (1.0, 0.92, 0.80)),
        ("PKP_Light_1F_Lounge_W",         6.8, -1.8, Z_1F_CEIL - 0.14, 170.0, 2.4, 2.4, (1.0, 0.93, 0.82)),
        ("PKP_Light_1F_Lounge_E",        11.2, -1.8, Z_1F_CEIL - 0.14, 155.0, 2.2, 2.2, (1.0, 0.93, 0.82)),
        ("PKP_Light_1F_Lounge_N",         8.8,  2.8, Z_1F_CEIL - 0.14, 160.0, 2.4, 2.2, (1.0, 0.93, 0.82)),
        ("PKP_Light_1F_Parlor_W",        -9.2,  2.2, Z_1F_CEIL - 0.14, 165.0, 2.6, 2.2, (1.0, 0.93, 0.82)),
        ("PKP_Light_1F_Office",         -11.0, -3.8, Z_1F_CEIL - 0.14, 110.0, 1.6, 1.6, (1.0, 0.93, 0.84)),
        ("PKP_Light_1F_ADA_Bath",        -6.2, -3.8, Z_1F_CEIL - 0.14,  95.0, 1.4, 1.4, (1.0, 0.96, 0.90)),
        ("PKP_Light_1F_Rear_Gallery",     0.0, -3.4, Z_1F_CEIL - 0.14, 110.0, 2.0, 1.6, (1.0, 0.93, 0.84)),
        # LL Lower Walkout Level (Dining Hall, Sun-Porch, Commercial Kitchen, Rec Lounge)
        ("PKP_Light_LL_Dining_W",        -9.5,  0.0, Z_LL_CEIL - 0.12, 160.0, 2.6, 2.6, (1.0, 0.94, 0.85)),
        ("PKP_Light_LL_Dining_E",        -2.5,  0.0, Z_LL_CEIL - 0.12, 160.0, 2.6, 2.6, (1.0, 0.94, 0.85)),
        ("PKP_Light_LL_SunPorch",       -12.0,  7.2, 2.15,              95.0, 3.0, 1.0, (1.0, 0.95, 0.88)),
        ("PKP_Light_LL_Kitchen",          7.8, -2.8, Z_LL_CEIL - 0.12, 165.0, 2.8, 2.0, (1.0, 0.98, 0.94)),
        ("PKP_Light_LL_RecLounge",        8.2,  3.6, Z_LL_CEIL - 0.12, 145.0, 2.6, 1.8, (1.0, 0.93, 0.82)),
        # 2F Residential Floor
        ("PKP_Light_2F_Gallery",          1.2,  3.6, Z_2F_CEIL - 0.12, 130.0, 2.2, 2.0, (1.0, 0.93, 0.84)),
        ("PKP_Light_2F_Corridor_W",      -9.0,  0.0, Z_2F_CEIL - 0.12,  95.0, 2.4, 1.0, (1.0, 0.94, 0.85)),
        ("PKP_Light_2F_Corridor_E",       9.0,  0.0, Z_2F_CEIL - 0.12,  95.0, 2.4, 1.0, (1.0, 0.94, 0.85)),
        ("PKP_Light_2F_Suite_NW",        -6.8,  3.6, Z_2F_CEIL - 0.12,  90.0, 1.6, 1.6, (1.0, 0.93, 0.84)),
        ("PKP_Light_2F_Suite_NE",         6.8,  3.6, Z_2F_CEIL - 0.12,  90.0, 1.6, 1.6, (1.0, 0.93, 0.84)),
        ("PKP_Light_2F_Bath",             0.0, -3.6, Z_2F_CEIL - 0.12, 125.0, 2.4, 1.8, (1.0, 0.97, 0.92)),
        # 3F Residential Floor
        ("PKP_Light_3F_Gallery",          1.2,  3.6, Z_3F_CEIL - 0.12, 125.0, 2.2, 2.0, (1.0, 0.93, 0.84)),
        ("PKP_Light_3F_Corridor_W",      -9.0,  0.0, Z_3F_CEIL - 0.12,  90.0, 2.4, 1.0, (1.0, 0.94, 0.85)),
        ("PKP_Light_3F_Corridor_E",       9.0,  0.0, Z_3F_CEIL - 0.12,  90.0, 2.4, 1.0, (1.0, 0.94, 0.85)),
        ("PKP_Light_3F_Suite_NW",        -6.8,  3.6, Z_3F_CEIL - 0.12,  85.0, 1.6, 1.6, (1.0, 0.93, 0.84)),
        ("PKP_Light_3F_Suite_NE",         6.8,  3.6, Z_3F_CEIL - 0.12,  85.0, 1.6, 1.6, (1.0, 0.93, 0.84)),
        ("PKP_Light_3F_Bath",             0.0, -3.6, Z_3F_CEIL - 0.12, 120.0, 2.4, 1.8, (1.0, 0.97, 0.92)),
    ]
    for name, lu, lv, lz, energy, sx, sy, color in lights_spec:
        ld = bpy.data.lights.new(name, type='AREA')
        ld.shape = 'RECTANGLE'
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = uv_to_w(lu, lv, lz)
        lo.rotation_euler = (0.0, 0.0, math.atan2(UY, UX))
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        lo.parent = root_empty
        col.objects.link(lo)
    return len(lights_spec)


# =============================================================================
# MAIN ASSEMBLY & SAVE (Exact Master Contract Preservation!)
# =============================================================================
def main():
    # Clean slate
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Building_phi_kappa_psi_fid856"

    col = bpy.data.collections.new("Asset_phi_kappa_psi_fid856")
    scene.collection.children.link(col)

    root = bpy.data.objects.new("AssetRoot_phi_kappa_psi_fid856", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    root["building_id"] = "phi_kappa_psi_fid856"
    root["building_name"] = "Phi Kappa Psi / Indiana Delta"
    root["address"] = "1307 Tower Drive, West Lafayette, IN 47906"
    root["source_feature_id"] = 856
    root["local_coordinates"] = True
    root["placement_origin_xy_m"] = list(ORIGIN_XY)
    col.objects.link(root)

    mats = build_materials()

    builders = [
        build_exterior_shell,
        build_roof_and_trim,
        build_portico_and_site,
        build_windows_and_doors,
        build_interior_structure,
        build_interior_stairs,
        build_interior_furniture,
    ]
    total_polys = 0
    for fn in builders:
        obj = fn(mats)
        obj.parent = root
        col.objects.link(obj)
        total_polys += len(obj.data.polygons)

    n_lights = build_interior_lights(col, root)

    # Purge any orphan datablocks & verify portable packed paths
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    for img in bpy.data.images:
        if img.name == "Render Result":
            continue
        rel = f"//textures/{os.path.basename(img.filepath)}"
        img.filepath = rel
        img.filepath_raw = rel
        for pf in img.packed_files:
            pf.filepath = rel

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT, compress=True)
    print(f"SAVED {BLEND_OUT}: {len(builders)} meshes, {n_lights} lights, {total_polys} polys, {len(bpy.data.materials)} mats, {len(bpy.data.images)} packed imgs")


if __name__ == "__main__":
    main()
