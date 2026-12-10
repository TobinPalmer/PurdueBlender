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
TEX_DIR = os.path.join(ROOT, "audit", "phi_kappa_psi_fid856", "second_pass", "revision_r01", "textures")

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


def _add_organic_icocluster(bm, uv_layer, pu, pv, pz, rx, ry, rz, mat_idx, rng):
    """Uniquely rotated faceted organic foliage cluster (ZERO coplanar SAT faces, ZERO inverted shells!)."""
    ret = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    verts = ret["verts"]
    rot = Matrix.Rotation(rng.uniform(0.0, 6.28), 3, 'Z') @ Matrix.Rotation(rng.uniform(-0.6, 0.6), 3, 'X') @ Matrix.Rotation(rng.uniform(-0.6, 0.6), 3, 'Y')
    cent_w = uv_to_w(pu, pv, pz)
    for v in verts:
        p = Vector((v.co.x * rx * rng.uniform(0.88, 1.12), v.co.y * ry * rng.uniform(0.88, 1.12), v.co.z * rz * rng.uniform(0.88, 1.12)))
        v.co = cent_w + (rot @ p)
    faces = list(set(f for v in verts for f in v.link_faces))
    for f in faces:
        f.material_index = mat_idx
        f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    _fix_shell_winding(bm, faces)
    _assign_box_uvs(bm, uv_layer, faces)


def add_organic_shrub(bm, uv_layer, cu, cv, z_base, rad, height, mat_leaf1, mat_leaf2, mat_bark, seed=0):
    """Lush, low-hugging multi-cluster organic broadleaf evergreen foundation shrub (ZERO SAT, ZERO lollipop stem!)."""
    rng = random.Random(seed)
    add_cyl_uv(bm, uv_layer, cu, cv, z_base, z_base + height * 0.42, rad * 0.14, rad * 0.10, segs=8, mat_idx=mat_bark)
    for k in range(18):
        ang = k * 2.39996 + rng.uniform(-0.2, 0.2)
        frac = (k / 18.0) ** 0.68
        r_off = rad * 0.68 * frac
        pu = cu + r_off * math.cos(ang)
        pv = cv + r_off * math.sin(ang)
        pz = z_base + height * (0.18 + 0.56 * (1.0 - frac * 0.72)) + rng.uniform(-0.04, 0.04)
        cr = rad * rng.uniform(0.32, 0.46)
        ch = height * rng.uniform(0.24, 0.36)
        _add_organic_icocluster(bm, uv_layer, pu, pv, max(z_base + ch * 0.55, pz), cr, cr * 0.96, ch,
                                mat_leaf1 if k % 2 == 0 else mat_leaf2, rng)


def add_conical_evergreen(bm, uv_layer, cu, cv, z_base, rad, height, mat_leaf1, mat_leaf2, mat_bark, seed=0):
    """Layered organic conical spruce/arborvitae evergreen matching photo_3.jpg & esri_aerial_1307_tower.jpg (ZERO SAT!)."""
    rng = random.Random(seed)
    add_cyl_uv(bm, uv_layer, cu, cv, z_base, z_base + height * 0.85, rad * 0.16, rad * 0.05, segs=8, mat_idx=mat_bark)
    tiers = 8
    for t in range(tiers):
        frac = t / tiers
        pz = z_base + height * (0.16 + 0.78 * frac)
        r_t = rad * (1.0 - frac * 0.82)
        n_lobes = 5 if t < tiers - 1 else 1
        for k in range(n_lobes):
            if n_lobes == 1:
                pu, pv, rl = cu, cv, r_t * 0.85
            else:
                a = 2.0 * math.pi * k / n_lobes + t * 0.65 + rng.uniform(-0.15, 0.15)
                pu = cu + r_t * 0.44 * math.cos(a)
                pv = cv + r_t * 0.44 * math.sin(a)
                rl = r_t * rng.uniform(0.42, 0.56)
            _add_organic_icocluster(bm, uv_layer, pu, pv, pz, rl, rl * 0.92, height * 0.12,
                                    mat_leaf1 if (t + k) % 2 == 0 else mat_leaf2, rng)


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
    # Exterior masonry & roofing (rich weathered Indiana heritage red-brown brick, dark architectural low-E glass & deep evergreen!)
    M["brick"] = make_brick_uv_mat("PKP_Brick_RedBrown", (0.19, 0.056, 0.038), (0.11, 0.030, 0.022), (0.40, 0.37, 0.32), bw=0.215, rh=0.070, mortar_sz=0.009, rough=0.84, bump=0.16)
    M["cmu"] = make_brick_uv_mat("PKP_SplitFace_CMU", (0.30, 0.29, 0.26), (0.22, 0.21, 0.19), (0.42, 0.41, 0.37), bw=0.40, rh=0.20, mortar_sz=0.011, rough=0.90, bump=0.20)
    M["stucco"] = make_pbr_mat("PKP_EIFS_Stucco_Cream", (0.81, 0.79, 0.74), (0.74, 0.72, 0.67), rough=0.78, noise_scale=22.0, bump_str=0.045)
    M["stucco_tymp"] = make_pbr_mat("PKP_Pediment_Stucco_WarmGrey", (0.72, 0.70, 0.65), (0.66, 0.64, 0.59), rough=0.76, noise_scale=18.0, bump_str=0.04)
    M["trim_white"] = make_pbr_mat("PKP_Classical_Trim_White", (0.89, 0.88, 0.85), (0.83, 0.82, 0.79), rough=0.42, noise_scale=16.0, bump_str=0.018)
    M["limestone"] = make_pbr_mat("PKP_Indiana_Limestone", (0.76, 0.73, 0.66), (0.68, 0.65, 0.58), rough=0.72, noise_scale=10.0, bump_str=0.06)
    M["shingle"] = make_brick_uv_mat("PKP_Roof_Charcoal_Shingle", (0.072, 0.076, 0.084), (0.042, 0.045, 0.050), (0.028, 0.030, 0.034), bw=0.32, rh=0.15, mortar_sz=0.012, rough=0.88, bump=0.18)
    M["concrete"] = make_pbr_mat("PKP_Walkway_Concrete", (0.58, 0.56, 0.52), (0.48, 0.46, 0.43), rough=0.86, noise_scale=9.0, bump_str=0.08)
    M["wrought_iron"] = make_pbr_mat("PKP_Wrought_Iron_Black", (0.042, 0.044, 0.048), (0.025, 0.026, 0.030), rough=0.34, metal=0.86, noise_scale=24.0, bump_str=0.02)
    M["galv_metal"] = make_pbr_mat("PKP_Galvanized_Vent_Metal", (0.64, 0.66, 0.68), (0.52, 0.54, 0.56), rough=0.32, metal=0.88, noise_scale=20.0, bump_str=0.025)
    M["bronze_letter"] = make_pbr_mat("PKP_Pediment_Letters_Stone", (0.28, 0.27, 0.25), (0.22, 0.21, 0.19), rough=0.46, metal=0.18, noise_scale=16.0, bump_str=0.025)
    M["glass"] = make_glass_mat("PKP_Window_Glass", (0.09, 0.14, 0.18), rough=0.03, alpha=0.42)
    M["glass_frosted"] = make_glass_mat("PKP_Shower_Glass_Frosted", (0.84, 0.89, 0.90), rough=0.24, alpha=0.42)

    # Foliage (rich deep natural evergreen + bark + mulch)
    M["leaf_1"] = make_pbr_mat("PKP_Evergreen_Foliage_Dark", (0.030, 0.088, 0.028), (0.018, 0.062, 0.018), rough=0.72, noise_scale=28.0, bump_str=0.09)
    M["leaf_2"] = make_pbr_mat("PKP_Evergreen_Foliage_Mid", (0.052, 0.132, 0.042), (0.036, 0.096, 0.030), rough=0.68, noise_scale=26.0, bump_str=0.08)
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
    M["bath_tile"] = make_brick_uv_mat("PKP_Bath_Subway_Tile", (0.86, 0.85, 0.82), (0.81, 0.80, 0.77), (0.64, 0.63, 0.60), bw=0.20, rh=0.10, mortar_sz=0.005, rough=0.22, bump=0.03)
    M["bath_floor"] = make_brick_uv_mat("PKP_Bath_Ceramic_Floor", (0.48, 0.47, 0.44), (0.42, 0.41, 0.38), (0.30, 0.29, 0.27), bw=0.25, rh=0.25, mortar_sz=0.006, rough=0.34, bump=0.025)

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
    return M


# =============================================================================
# SHARED WINDOW & OPENING CATALOG (Guarantees Zero Blocked Glazing & Exact Photo Alignment!)
# =============================================================================
def get_facade_openings():
    """Return exact punched openings for all 4 exterior elevations."""
    front = []  # (u0, u1, z0, z1, kind) on V = V_FRONT
    # Front 1F: Grand Entry Portal + 2 flanking tall windows + 3 paired wing windows each side
    front.append((-1.65, 1.65, Z_1F_FLR + 0.02, 5.05, "entry_portal"))
    for cu in (-4.10, 4.10):
        front.append((cu - 0.62, cu + 0.62, 2.95, 5.05, "tall_transom"))
    for cu in (-14.8, -11.8, -8.8, 8.8, 11.8, 14.8):
        front.append((cu - 0.90, cu + 0.90, 3.35, 5.00, "paired_1f"))
    # Front 2F: Center Oval Bullseye + 2 portico windows + 3 wing windows each side
    front.append((-0.62, 0.62, 6.55, 8.15, "oval_bullseye"))
    for cu in (-4.10, 4.10, -14.8, -11.8, -8.8, 8.8, 11.8, 14.8):
        front.append((cu - 0.54, cu + 0.54, 6.55, 8.15, "dh_6o6"))
    # Front 3F (Stucco frieze): 3 portico windows + 3 wing windows each side
    for cu in (-3.80, 0.00, 3.80, -14.8, -11.8, -8.8, 8.8, 11.8, 14.8):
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
    r_ops4 = op4(rear_ops) + [(-3.35, -1.95, 6.40, 8.25), (1.95, 3.35, 6.40, 8.25),
                              (-3.35, -1.95, 9.35, 11.10), (1.95, 3.35, 9.35, 11.10)]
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
    ]
    I_WHT, I_LIM, I_CMU, I_CON, I_IRN, I_LTR, I_TYM, I_LF1, I_LF2, I_BRK, I_MLC, I_LED = range(len(mlist))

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
    # Flanking CMU cheek walls strictly outside stairs + narrower posts (0.014 vs handrail 0.024 -> 0 SAT!)
    for side in (-1, 1):
        cu = side * (w_st * 0.5 + 0.24)
        add_box_uv(bm, uv, cu - 0.20, cu + 0.20, V_PORT_C + 0.068, V_PORT_C + 4.50, 0.000, 1.48, I_CMU)
        add_box_uv(bm, uv, cu - 0.23, cu + 0.23, V_PORT_C + 0.068, V_PORT_C + 4.54, 1.482, 1.56, I_LIM)
        ru = side * (w_st * 0.5 - 0.10)
        add_angled_bar_uv(bm, uv, (ru, V_PORT_C + 0.12, Z_1F_FLR + 0.88), (ru, V_PORT_C + 1.28, 1.26 + 0.88), 0.024, 0.024, I_IRN)
        add_angled_bar_uv(bm, uv, (ru, V_PORT_C + 2.22, 1.26 + 0.88), (ru, V_PORT_C + 4.42, 0.88), 0.024, 0.024, I_IRN)
        for pv, pz in [(V_PORT_C + 0.12, Z_1F_FLR), (V_PORT_C + 1.28, 1.26), (V_PORT_C + 2.22, 1.26), (V_PORT_C + 4.42, 0.18)]:
            add_box_uv(bm, uv, ru - 0.014, ru + 0.014, pv - 0.014, pv + 0.014, pz + 0.002, pz + 0.855, I_IRN)
    add_angled_bar_uv(bm, uv, (0.0, V_PORT_C + 0.12, Z_1F_FLR + 0.88), (0.0, V_PORT_C + 1.28, 1.26 + 0.88), 0.024, 0.024, I_IRN)
    add_box_uv(bm, uv, -0.014, 0.014, V_PORT_C + 0.106, V_PORT_C + 0.134, Z_1F_FLR + 0.009, Z_1F_FLR + 0.855, I_IRN)
    add_box_uv(bm, uv, -0.014, 0.014, V_PORT_C + 1.266, V_PORT_C + 1.294, 1.269, 1.26 + 0.855, I_IRN)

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
    # Raised 3D "ΦΚΨ" letters mounted on front brick wall directly above entry door lintel (clear of entry lintel top 5.21 -> 0 SAT!)
    add_3d_greek_phi_kappa_psi(bm, uv, 0.0, V_FRONT + 0.008, 5.44, height=0.38, depth=0.036, mat_idx=I_WHT)

    # Hanging Black Classical Lantern Pendant from coffered portico ceiling (photo_8.jpg! Bulb seated cleanly on stem -> 0 floating!)
    add_cyl_uv(bm, uv, 0.0, V_FRONT + 1.65, 7.20, z_col_top, 0.015, 0.015, segs=8, mat_idx=I_IRN)
    add_cyl_uv(bm, uv, 0.0, V_FRONT + 1.65, 6.72, 7.20, 0.14, 0.18, segs=6, mat_idx=I_IRN)
    add_cyl_uv(bm, uv, 0.0, V_FRONT + 1.65, 6.73, 7.19, 0.10, 0.12, segs=6, mat_idx=I_LED)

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

    # D. SE REAR AREAWAY CMU RETAINING WALL & BLACK WROUGHT-IRON RAILINGS (photo_3.jpg & photo_4.jpg!)
    add_box_uv(bm, uv, -14.20, -7.90, V_REAR - 2.35, V_REAR - 2.05, 0.000, 1.35, I_CMU)
    add_box_uv(bm, uv, -14.24, -7.86, V_REAR - 2.39, V_REAR - 2.01, 1.352, 1.43, I_LIM)
    add_box_uv(bm, uv, -14.20, -13.90, V_REAR - 2.048, V_REAR - 0.005, 0.000, 1.35, I_CMU)
    # Concrete walkout patio pad
    add_box_uv(bm, uv, -13.89, -5.20, V_REAR - 2.04, V_REAR - 0.005, 0.000, 0.08, I_CON)
    # Black wrought-iron safety fence along rear walkout retaining wall (clean 1.65 m walkout gate opening U=-7.85..-6.20 in front of service door!)
    for fa, fb, n_p in [(-14.10, -7.85, 11), (-6.20, 5.50, 20)]:
        add_box_uv(bm, uv, fa, fb, V_REAR - 2.24, V_REAR - 2.18, 2.22, 2.27, I_IRN)
        add_box_uv(bm, uv, fa, fb, V_REAR - 2.24, V_REAR - 2.18, 1.52, 1.56, I_IRN)
        for k in range(n_p):
            pu = fa + 0.05 + k * ((fb - fa - 0.10) / max(1, n_p - 1))
            z_bot = 1.432 if pu < -7.85 else 0.002
            add_box_uv(bm, uv, pu - 0.015, pu + 0.015, V_REAR - 2.23, V_REAR - 2.19, z_bot, 2.218, I_IRN)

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

    def emit_frame_and_mullions(axis, vc, a0, a1, z0, z1, n_cols=1, has_transom=False, ft=0.055, depth=0.334):
        """Crisp double-hung 6-over-6 window w/ full-depth jamb box (ZERO exposed interior brick reveals!)."""
        w = a1 - a0
        h = z1 - z0
        def box(sa, sb, za, zb, d0, d1, mi):
            if axis == 'V':
                add_box_uv(bm, uv, sa, sb, vc + d0, vc + d1, za, zb, mi)
            else:
                add_box_uv(bm, uv, vc + d0, vc + d1, sa, sb, za, zb, mi)

        # Outer white jambs, head & sill frame
        box(a0 + 0.002, a0 + ft, z0 + 0.002, z1 - 0.002, -depth * 0.5, depth * 0.5, I_WHT)
        box(a1 - ft, a1 - 0.002, z0 + 0.002, z1 - 0.002, -depth * 0.5, depth * 0.5, I_WHT)
        box(a0 + ft + 0.002, a1 - ft - 0.002, z0 + 0.002, z0 + ft, -depth * 0.5, depth * 0.5, I_WHT)
        box(a0 + ft + 0.002, a1 - ft - 0.002, z1 - ft, z1 - 0.002, -depth * 0.5, depth * 0.5, I_WHT)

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
        """Smooth 28-segment elliptical bullseye oval window on 2F NW portico wall (photo_1 & photo_8!), w/ sealed masonry corner spandrels!"""
        segs = 28
        # Outer white elliptical ring (rx..rx+0.08, rz..rz+0.08) + glass oval + cross muntins
        for k in range(segs):
            a0 = 2.0 * math.pi * k / segs
            a1 = 2.0 * math.pi * (k + 1) / segs
            p_o0 = (cu + (rx + 0.08) * math.cos(a0), cz + (rz + 0.08) * math.sin(a0))
            p_o1 = (cu + (rx + 0.08) * math.cos(a1), cz + (rz + 0.08) * math.sin(a1))
            p_i1 = (cu + rx * math.cos(a1), cz + rz * math.sin(a1))
            p_i0 = (cu + rx * math.cos(a0), cz + rz * math.sin(a0))
            add_uz_prism_uv(bm, uv, [p_o0, p_o1, p_i1, p_i0], vc - 0.14, vc + 0.16, I_WHT)
            # Seal all 4 corners of the rectangular opening (cu±0.62, cz±0.80) flush to oval ring (ZERO corner voids!)
            am = 0.5 * (a0 + a1)
            ca, sa = math.cos(am), math.sin(am)
            corner_u = cu + (0.618 if ca >= 0 else -0.618)
            corner_z = cz + (0.798 if sa >= 0 else -0.798)
            # Project each outer arc vertex cleanly to rectangle boundary
            def to_rect(ang):
                c, s = math.cos(ang), math.sin(ang)
                tx = 0.619 / max(abs(c), 1e-4)
                tz = 0.799 / max(abs(s), 1e-4)
                t = min(tx, tz)
                return (cu + c * t, cz + s * t)
            r0 = to_rect(a0)
            r1 = to_rect(a1)
            # Exterior brick spandrel + interior plaster spandrel flush to interior drywall V_FRONT-T_EXT-0.036 (ZERO hairline seam!)
            p_s0 = (cu + (rx + 0.102) * math.cos(a0), cz + (rz + 0.102) * math.sin(a0))
            p_s1 = (cu + (rx + 0.102) * math.cos(a1), cz + (rz + 0.102) * math.sin(a1))
            add_uz_prism_uv(bm, uv, [p_s0, r0, r1, p_s1], vc + 0.014, V_FRONT - 0.008, I_BRK)
            add_uz_prism_uv(bm, uv, [p_s0, r0, r1, p_s1], V_FRONT - T_EXT - 0.036, vc - 0.014, I_PLS)
        # Proud outer white oval lip covering the 20mm spandrel seam cleanly on both exterior & interior!
        for k in range(segs):
            a0 = 2.0 * math.pi * k / segs
            a1 = 2.0 * math.pi * (k + 1) / segs
            l_o0 = (cu + (rx + 0.115) * math.cos(a0), cz + (rz + 0.115) * math.sin(a0))
            l_o1 = (cu + (rx + 0.115) * math.cos(a1), cz + (rz + 0.115) * math.sin(a1))
            l_i1 = (cu + (rx + 0.065) * math.cos(a1), cz + (rz + 0.065) * math.sin(a1))
            l_i0 = (cu + (rx + 0.065) * math.cos(a0), cz + (rz + 0.065) * math.sin(a0))
            add_uz_prism_uv(bm, uv, [l_o0, l_o1, l_i1, l_i0], V_FRONT + 0.002, V_FRONT + 0.042, I_WHT)
            add_uz_prism_uv(bm, uv, [l_o0, l_o1, l_i1, l_i0], V_FRONT - T_EXT - 0.068, V_FRONT - T_EXT - 0.038, I_WHT)
        # Oval glass disk (inset 18mm inside oval ring -> 0 SAT!) & white cross muntins
        oval_pts = [(cu + (rx - 0.018) * math.cos(2.0 * math.pi * k / segs),
                     cz + (rz - 0.018) * math.sin(2.0 * math.pi * k / segs)) for k in range(segs)]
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

    def process_ops(axis, vc, ops_list, win_depth=0.334):
        for a, b, z0, z1, kd in ops_list:
            if kd == "entry_portal":
                emit_grand_entry_portal(vc, a, b, z0, z1)
            elif kd == "oval_bullseye":
                emit_oval_bullseye(vc, 0.5 * (a + b), 0.5 * (z0 + z1), 0.44, 0.62)
            elif kd == "paired_1f":
                emit_frame_and_mullions(axis, vc, a, b, z0, z1, n_cols=2, has_transom=False, depth=win_depth)
            elif kd == "tall_transom":
                emit_frame_and_mullions(axis, vc, a, b, z0, z1, n_cols=1, has_transom=True, depth=win_depth)
            elif kd == "paired_transom_1f":
                emit_frame_and_mullions(axis, vc, a, b, z0, z1, n_cols=2, has_transom=True, depth=win_depth)
            elif kd == "rear_service_door":
                # Dark bronze/wood commercial rear service door w/ upper glass lite
                add_box_uv(bm, uv, a + 0.002, a + 0.06, vc - 0.16, vc + 0.16, z0, z1, I_IRN)
                add_box_uv(bm, uv, b - 0.06, b - 0.002, vc - 0.16, vc + 0.16, z0, z1, I_IRN)
                add_box_uv(bm, uv, a + 0.062, b - 0.062, vc - 0.16, vc + 0.16, z1 - 0.06, z1, I_IRN)
                add_box_uv(bm, uv, a + 0.064, b - 0.064, vc - 0.025, vc + 0.025, z0 + 0.002, z0 + 1.15, I_OAK)
                add_box_uv(bm, uv, a + 0.064, a + 0.22, vc - 0.025, vc + 0.025, z0 + 1.152, z1 - 0.062, I_OAK)
                add_box_uv(bm, uv, b - 0.22, b - 0.064, vc - 0.025, vc + 0.025, z0 + 1.152, z1 - 0.062, I_OAK)
                add_box_uv(bm, uv, a + 0.222, b - 0.222, vc - 0.025, vc + 0.025, z1 - 0.18, z1 - 0.062, I_OAK)
                add_box_uv(bm, uv, a + 0.224, b - 0.224, vc - 0.007, vc + 0.007, z0 + 1.154, z1 - 0.182, I_GLS)
            elif kd == "porch_pass":
                add_box_uv(bm, uv, a + 0.002, a + 0.06, vc - 0.16, vc + 0.16, z0, z1, I_WHT)
                add_box_uv(bm, uv, b - 0.06, b - 0.002, vc - 0.16, vc + 0.16, z0, z1, I_WHT)
                add_box_uv(bm, uv, a + 0.062, b - 0.062, vc - 0.16, vc + 0.16, z1 - 0.06, z1, I_WHT)
            else:
                emit_frame_and_mullions(axis, vc, a, b, z0, z1, n_cols=1, has_transom=False, depth=win_depth)

    process_ops('V', V_FRONT - T_EXT * 0.5, front_ops)
    process_ops('V', V_REAR + T_EXT * 0.5, rear_ops)
    process_ops('V', V_REAR - 0.620 + 0.12, rear_bay_ops, win_depth=0.22)
    process_ops('U', U_MIN + T_EXT * 0.5, sw_ops)
    process_ops('U', U_MAX - T_EXT * 0.5, ne_ops)
    process_ops('U', -16.652 + T_EXT * 0.5, swr_ops)
    process_ops('U', +16.652 - T_EXT * 0.5, ner_ops)

    # SW Lower Walkout Sun-Porch Continuous Multi-Pane Window Band (depth 0.22 m fitting 0.24 m CMU piers cleanly!)
    V_SUN = V_FRONT + 2.05
    for wa, wb in [(-16.38, -14.41), (-14.11, -12.17), (-11.87, -9.93), (-9.63, -7.72)]:
        emit_frame_and_mullions('V', V_SUN - 0.12, wa, wb, 0.702, 2.278, n_cols=2, has_transom=False, ft=0.045, depth=0.21)
    # SW side window of sun-porch
    emit_frame_and_mullions('U', -16.53, V_FRONT + 0.10, V_SUN - 0.25, 0.702, 2.278, n_cols=1, has_transom=False, ft=0.045, depth=0.21)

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
        mats["tex_crest"], mats["concrete"],
    ]
    (I_PLS, I_ACC, I_CEL, I_ACT, I_OAK, I_TIL, I_SLT,
     I_CRP, I_CRH, I_LLF, I_BTL, I_BFL, I_BRS, I_LED, I_CRS, I_CON) = range(len(mlist))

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
    # A. FULL 4-LEVEL INTERIOR DRYWALL LININGS OVER EXTERIOR WALLS (ZERO exposed interior brick!)
    # -------------------------------------------------------------------------
    t_dw = 0.024
    # Front NW drywall lining (V = vi_n - t_dw .. vi_n, cleanly punched for ALL front windows/doors!)
    f_ops4 = op4(front_ops)
    r_ops4 = op4(rear_ops) + [(-4.45, 4.45, 5.80, 11.60)]  # open at rear cantilevered bay on 2F/3F
    for z_fl, z_cl in [(Z_LL_FLR, Z_LL_CEIL), (Z_1F_FLR, Z_1F_CEIL), (Z_2F_FLR, Z_2F_CEIL), (Z_3F_FLR, Z_3F_CEIL)]:
        add_wall_with_openings_uv(bm, uv, 'V', vi_n - t_dw * 0.5, t_dw, ui0 + 0.03, ui1 - 0.03, z_fl + 0.002, z_cl - 0.002, f_ops4, I_PLS)
        add_wall_with_openings_uv(bm, uv, 'V', vi_s + t_dw * 0.5, t_dw, -13.85, 13.85, z_fl + 0.002, z_cl - 0.002, r_ops4, I_PLS)
        # Side end drywall linings (strictly north/south of side jog V_STEP ± 0.18 -> 0 SAT!)
        add_wall_with_openings_uv(bm, uv, 'U', ui0 + t_dw * 0.5, t_dw, V_STEP + 0.18, vi_n - 0.03, z_fl + 0.008, z_cl - 0.008, op4(sw_ops), I_PLS)
        add_wall_with_openings_uv(bm, uv, 'U', ui1 - t_dw * 0.5, t_dw, V_STEP + 0.18, vi_n - 0.03, z_fl + 0.008, z_cl - 0.008, op4(ne_ops), I_PLS)
        add_wall_with_openings_uv(bm, uv, 'U', -16.652 + T_EXT + 0.012 + t_dw * 0.5, t_dw, vi_sw + 0.03, V_STEP - 0.18, z_fl + 0.008, z_cl - 0.008, op4(swr_ops), I_PLS)
        add_wall_with_openings_uv(bm, uv, 'U', 16.652 - T_EXT - 0.012 - t_dw * 0.5, t_dw, vi_sw + 0.03, V_STEP - 0.18, z_fl + 0.008, z_cl - 0.008, op4(ner_ops), I_PLS)
    # 2F & 3F Cantilevered Rear Bay interior drywall liner (U in [-4.22, +4.22], V = V_REAR - 0.620 + 0.252)
    v_bay_in = V_REAR - 0.620 + 0.256
    for z_fl, z_cl in [(Z_2F_FLR, Z_2F_CEIL), (Z_3F_FLR, Z_3F_CEIL)]:
        add_wall_with_openings_uv(bm, uv, 'V', v_bay_in + t_dw * 0.5, t_dw, -4.22, 4.22, z_fl + 0.002, z_cl - 0.002, op4(rear_bay_ops), I_BTL)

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
        # Thin finish carpet/bath tile on top of 2F & 3F slabs
        if not is_top:
            add_box_uv(bm, uv, -13.94, -4.08, -1.05, vi_n - 0.04, z_flr + 0.001, z_flr + 0.012, I_CRH)
            add_box_uv(bm, uv, -2.02, 13.94, -1.05, vi_n - 0.04, z_flr + 0.001, z_flr + 0.012, I_CRH)
            add_box_uv(bm, uv, -13.94, -4.26, vi_s + 0.04, -1.06, z_flr + 0.001, z_flr + 0.012, I_CRH)
            add_box_uv(bm, uv, 4.26, 13.94, vi_s + 0.04, -1.06, z_flr + 0.001, z_flr + 0.012, I_CRH)
            add_box_uv(bm, uv, -4.22, 4.22, vi_s + 0.04, -1.06, z_flr + 0.001, z_flr + 0.012, I_BFL)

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
    # Wall piers & sill/head blocks cleanly bounding the 3 openings (start at V=-0.76 clear of V=-0.85 rear divider -> 0 SAT!)
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, -0.76, 0.248, z1_0, z1_1, I_PLS)
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, 0.25, 0.82, z1_0, 2.95, I_PLS)
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, 0.25, 0.82, 4.70, z1_1, I_PLS)
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, 0.822, 1.348, z1_0, z1_1, I_PLS)
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, 4.152, 4.678, z1_0, z1_1, I_PLS)
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, 4.68, 5.25, z1_0, 2.95, I_PLS)
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, 4.68, 5.25, 4.70, z1_1, I_PLS)
    add_box_uv(bm, uv, u_arch - t_arch * 0.5, u_arch + t_arch * 0.5, 5.252, vi_n - 0.03, z1_0, z1_1, I_PLS)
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

    # 6. CONTINUOUS DARK-STAINED OAK CROWN MOLDING, CHAIR RAIL & BASEBOARDS IN 1F FOYER & FORMAL LOUNGE (photo_5 & photo_6!)
    #    Crown molding along ceiling perimeter (Z = Z_1F_CEIL - 0.14 .. Z_1F_CEIL - 0.002)
    def add_1f_room_millwork(ua, ub, va, vb, add_chair_rail=True):
        # Crown molding (4 walls, inset 8mm clear of drywall!)
        add_box_uv(bm, uv, ua + 0.02, ub - 0.02, vb - 0.09, vb - 0.002, Z_1F_CEIL - 0.14, Z_1F_CEIL - 0.004, I_OAK)
        add_box_uv(bm, uv, ua + 0.02, ub - 0.02, va + 0.002, va + 0.09, Z_1F_CEIL - 0.14, Z_1F_CEIL - 0.004, I_OAK)
        add_box_uv(bm, uv, ua + 0.002, ua + 0.09, va + 0.092, vb - 0.092, Z_1F_CEIL - 0.14, Z_1F_CEIL - 0.004, I_OAK)
        add_box_uv(bm, uv, ub - 0.09, ub - 0.002, va + 0.092, vb - 0.092, Z_1F_CEIL - 0.14, Z_1F_CEIL - 0.004, I_OAK)
        # Baseboard along North & South solid stretches (below windows Z=2.52..2.65)
        add_box_uv(bm, uv, ua + 0.08, ub - 0.08, vb - 0.022, vb - 0.002, z1_0 + 0.002, z1_0 + 0.13, I_OAK)
        add_box_uv(bm, uv, ua + 0.08, ub - 0.08, va + 0.002, va + 0.022, z1_0 + 0.002, z1_0 + 0.13, I_OAK)
        if add_chair_rail:
            # Dark oak chair rail at Z = 3.18..3.26 (cleanly below every 1F window sill 3.35 -> ZERO glazing crossing!)
            add_box_uv(bm, uv, ua + 0.08, ub - 0.08, vb - 0.024, vb - 0.002, 3.18, 3.26, I_OAK)

    add_1f_room_millwork(4.38, 13.86, vi_s + 0.04, vi_n - 0.04, add_chair_rail=True)   # Formal Lounge & Trophy Library
    add_1f_room_millwork(-4.14, 4.12, -0.76, vi_n - 0.04, add_chair_rail=False)       # Grand Entry Foyer
    add_1f_room_millwork(-13.86, -4.36, -1.52, vi_n - 0.04, add_chair_rail=True)      # West Study Parlor

    # -------------------------------------------------------------------------
    # D. LL LOWER WALKOUT PARTITIONS (Dining Hall, Commercial Kitchen, Chapter Rec Lounge)
    # -------------------------------------------------------------------------
    zl0, zl1 = Z_LL_FLR + 0.002, Z_LL_CEIL - 0.002
    add_int_wall('U', 2.20, vi_s + 0.03, vi_n - 0.03, zl0, zl1, doors=[(-2.40, -1.20, 2.08, None), (2.50, 3.60, 2.08, None)], thick=0.16)
    add_int_wall('V', 1.20, 2.29, 13.85, zl0, zl1, doors=[(6.50, 7.50, 2.08, 32)], thick=0.14)
    add_int_wall('U', -13.95, vi_sw + 0.03, -1.10, zl0, zl1, doors=[(-3.80, -2.85, 2.08, 28)], thick=0.16)
    add_int_wall('U', 13.95, vi_sw + 0.03, -1.10, zl0, zl1, doors=[(-3.80, -2.85, 2.08, -28)], thick=0.16)

    # -------------------------------------------------------------------------
    # E. 2F & 3F RESIDENTIAL CORRIDORS, 16 MEMBER SUITES & COMMUNAL MEN'S RESTROOMS
    # -------------------------------------------------------------------------
    for z_fl, z_cl in [(Z_2F_FLR + 0.014, Z_2F_CEIL - 0.002), (Z_3F_FLR + 0.014, Z_3F_CEIL - 0.002)]:
        # Double-loaded central corridor walls at V = -1.05 & V = +1.15 (open at Central Stair Gallery U = -4.2..+4.2!)
        # North corridor wall (V = +1.15, West Wing U=-13.95..-4.25 & East Wing U=+4.25..+13.95)
        add_int_wall('V', 1.15, -13.90, -4.25, z_fl, z_cl, doors=[(-12.2, -11.3, 2.12, 32), (-7.6, -6.7, 2.12, 32)], thick=0.14)
        add_int_wall('V', 1.15, 4.25, 13.90, z_fl, z_cl, doors=[(6.7, 7.6, 2.12, -32), (11.3, 12.2, 2.12, -32)], thick=0.14)
        # South corridor wall (V = -1.05, West Wing + Center Communal Restroom + East Wing)
        add_int_wall('V', -1.05, -13.90, -4.25, z_fl, z_cl, doors=[(-12.2, -11.3, 2.12, -32), (-7.6, -6.7, 2.12, -32)], thick=0.14)
        add_int_wall('V', -1.05, -4.24, 4.24, z_fl, z_cl, doors=[(-0.55, 0.55, 2.12, -35)], thick=0.14)
        add_int_wall('V', -1.05, 4.25, 13.90, z_fl, z_cl, doors=[(6.7, 7.6, 2.12, 32), (11.3, 12.2, 2.12, 32)], thick=0.14)
        # Suite divider partitions (strictly inset 10mm from corridor wall faces -> 0 T-junction SAT!)
        for ud in (-9.10, -4.25, 4.25, 9.10):
            add_int_wall('U', ud, 1.24, vi_n - 0.04, z_fl, z_cl, doors=[], thick=0.14)
            add_int_wall('U', ud, vi_s + 0.04, -1.14, z_fl, z_cl, doors=[], thick=0.14)
        # Egress stair enclosure walls at U = ±13.95 (strictly clear of corridor walls -> 0 SAT!)
        add_int_wall('U', -13.95, vi_sw + 0.04, -1.14, z_fl, z_cl, doors=[], thick=0.16)
        add_int_wall('U', -13.95, -0.96, 1.06, z_fl, z_cl, doors=[(-0.45, 0.45, 2.12, 28)], thick=0.16)
        add_int_wall('U', -13.95, 1.24, vi_n - 0.04, z_fl, z_cl, doors=[], thick=0.16)
        add_int_wall('U', 13.95, vi_sw + 0.04, -1.14, z_fl, z_cl, doors=[], thick=0.16)
        add_int_wall('U', 13.95, -0.96, 1.06, z_fl, z_cl, doors=[(-0.45, 0.45, 2.12, -28)], thick=0.16)
        add_int_wall('U', 13.95, 1.24, vi_n - 0.04, z_fl, z_cl, doors=[], thick=0.16)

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
    mlist = [mats["dark_oak"], mats["carpet_lounge"], mats["wrought_iron"], mats["concrete"]]
    I_OAK, I_CRP, I_IRN, I_CON = range(len(mlist))

    def emit_grand_l_stair(z_bot, z_top, open_top_entry=False):
        """
        Photo-faithful Grand L-Shaped Dark-Oak Staircase (photo_6.jpg & visible through archway in photo_5.jpg!):
        - 3 wide carpeted entry steps rising from U=-2.15 -> -2.90 at V=+3.95..+5.35 to corner quarter landing (U=-4.02..-2.90, V=+3.95..+5.35)
        - Curved circular dark-wood corner plant pedestal tucked right at base of turned newel post (photo_6.jpg!)
        - 13 open-baluster carpeted risers turning 90-deg South (V=+3.95 -> -0.20, U=-4.02..-2.35) w/ closed dark-oak outer stringer,
          turned square/tapered balusters, molded dark-oak handrail & wall handrail!
        """
        dh = z_top - z_bot
        n_bot = 3
        n_main = 13
        n_tot = n_bot + n_main
        rz = dh / n_tot

        # 1. Bottom 3 wide carpeted steps rising West (-U) from U=-2.10 -> -2.94 (strictly non-overlapping carpet & oak -> 0 SAT!)
        for k in range(n_bot):
            zt = z_bot + (k + 1) * rz
            ua = -2.94 + (n_bot - 1 - k) * 0.28
            ub = ua + 0.276
            add_box_uv(bm, uv, ua, ub, 3.98, 5.35, z_bot + 0.002 + k * 0.008, zt - 0.025, I_OAK)
            add_box_uv(bm, uv, ua + 0.002, ub - 0.002, 3.982, 5.348, zt - 0.024, zt, I_CRP)
        # Curved circular dark-wood plant pedestal ONLY on 1F Foyer stair (open_top_entry=True -> 0 SAT w/ 2F gallery rail!)
        if open_top_entry:
            add_cyl_uv(bm, uv, -2.30, 3.66, z_bot + 0.002, z_bot + rz * 1.15, 0.29, 0.29, segs=18, mat_idx=I_OAK)
            add_cyl_uv(bm, uv, -2.30, 3.66, z_bot + rz * 1.152, z_bot + rz * 1.32, 0.32, 0.32, segs=18, mat_idx=I_OAK)

        # 2. Corner Quarter-Landing (U = -4.02..-2.944, V = +3.98..+5.35, top at z_bot + 3*rz)
        z_land = z_bot + n_bot * rz
        add_box_uv(bm, uv, -4.02, -2.944, 3.98, 5.35, z_bot + 0.010, z_land - 0.025, I_OAK)
        add_box_uv(bm, uv, -4.018, -2.946, 3.982, 5.348, z_land - 0.024, z_land, I_CRP)

        # 3. Main 13-Riser South-Running Flight (V = +3.96 -> -0.52, strictly non-overlapping risers/treads -> 0 SAT!)
        run_d = (3.96 - (-0.52)) / n_main
        for k in range(n_main):
            zb = z_land + k * rz
            zt = z_land + (k + 1) * rz
            v_back = 3.96 - k * run_d
            v_front = v_back - run_d
            add_box_uv(bm, uv, -4.00, -2.42, v_front + 0.003, v_back - 0.003, max(z_bot + 0.018, zb - 0.24), zt - 0.025, I_OAK)
            add_box_uv(bm, uv, -3.998, -2.422, v_front + 0.004, v_back - 0.004, zt - 0.024, zt, I_CRP)

        # 4. Closed Heavy Dark-Oak Outer Stringer (U = -2.41..-2.29) + Support Posts strictly below stringer (0 SAT!)
        add_vz_prism_uv(bm, uv, [
            (3.98, z_land - 0.24),
            (3.98, z_land + 0.16),
            (-0.56, z_top + 0.14),
            (-0.56, z_top - 0.26),
        ], -2.41, -2.29, I_OAK)
        # Support posts on 1F; structural oak header beam tying 2F->3F bottom step solidly to 2F floor slab (U=-2.04 -> 0 floating, 0 SAT!)
        if open_top_entry:
            add_box_uv(bm, uv, -2.385, -2.315, 3.16, 3.28, z_bot + 0.002, z_land + 0.18, I_OAK)
            add_box_uv(bm, uv, -2.385, -2.315, -0.34, -0.22, z_bot + 0.002, z_top - 0.42, I_OAK)
        else:
            # Grounded dark-oak structural header beam spanning 2F floor slab (-4.06..-2.04) directly beneath 2F->3F quarter-landing & bottom steps
            add_box_uv(bm, uv, -4.055, -2.045, 3.98, 5.35, z_bot - 0.14, z_bot - 0.001, I_OAK)

        # 5. Turned Newel Posts + Molded Dark-Oak Handrail (strictly between newels -> 0 SAT!) + Turned Balusters!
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
        # Wall-mounted handrail (two clean runs bridged by corner bracket -> 0 SAT & 0 floating!)
        add_angled_bar_uv(bm, uv, (-3.95, 5.25, z_land + 0.88), (-3.95, 3.99, z_land + 0.88), 0.026, 0.026, I_OAK)
        add_angled_bar_uv(bm, uv, (-3.95, 3.93, z_land + 0.88), (-3.95, -0.52, z_top + 0.88), 0.026, 0.026, I_OAK)
        for bv, bz in [(5.20, z_land + 0.88), (3.96, z_land + 0.88), (1.70, z_land + 0.5 * (z_top - z_land) + 0.88), (-0.48, z_top + 0.88)]:
            add_box_uv(bm, uv, -4.19, -3.94, bv - 0.036, bv + 0.036, bz - 0.055, bz - 0.027, I_OAK)

        # 6. Upper Gallery Guardrail around Open Stairwell Edge on z_top (leaves V=3.92..5.44 open on 2F for 2F->3F stair entry -> 0 SAT!)
        gv_end = 3.88 if open_top_entry else 5.44
        n_gb = 22 if open_top_entry else 32
        add_box_uv(bm, uv, -2.14, -2.02, -0.52, gv_end, z_top + 0.92, z_top + 1.00, I_OAK)
        add_box_uv(bm, uv, -2.14, -2.02, -0.52, gv_end, z_top + 0.002, z_top + 0.08, I_OAK)
        for k in range(n_gb):
            bv = -0.44 + k * ((gv_end - 0.06 - (-0.44)) / (n_gb - 1))
            add_box_uv(bm, uv, -2.10, -2.06, bv - 0.02, bv + 0.02, z_top + 0.082, z_top + 0.918, I_OAK)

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
    ]
    (I_DOK, I_MOK, I_LTH, I_FCH, I_FRD, I_FLT, I_BDW, I_BDN,
     I_BRS, I_CHR, I_STL, I_PRC, I_GRN, I_LMP, I_BKR, I_BKG,
     I_BKN, I_BKT, I_TVS, I_LF1, I_LF2, I_BRK, I_ART, I_BNR,
     I_PLS, I_BTL, I_GLF, I_IRN) = range(len(mlist))

    book_mats = [I_BKR, I_BKG, I_BKN, I_BKT]

    def add_potted_ficus(cu, cv, z_base, height=1.35, seed=1):
        """Potted ficus tree in wicker/dark pot (organic icocluster foliage tightly grounded to trunk -> 0 floating, 0 SAT!)."""
        add_cyl_uv(bm, uv, cu, cv, z_base + 0.002, z_base + 0.34, 0.14, 0.18, segs=12, mat_idx=I_BKT)
        add_cyl_uv(bm, uv, cu, cv, z_base + 0.342, z_base + height * 0.88, 0.032, 0.018, segs=8, mat_idx=I_BRK)
        rng = random.Random(seed)
        for k in range(14):
            a = k * 2.39996
            fr = (k / 14.0) ** 0.72
            pu = cu + 0.14 * fr * math.cos(a)
            pv = cv + 0.14 * fr * math.sin(a)
            pz = z_base + height * (0.50 + 0.38 * (1.0 - fr * 0.55)) + rng.uniform(-0.03, 0.03)
            r = rng.uniform(0.13, 0.17)
            _add_organic_icocluster(bm, uv, pu, pv, pz, r, r * 0.92, r * 0.78, I_LF1 if k % 2 == 0 else I_LF2, rng)

    def add_chair(cu, cv, zf, facing_axis='+U', mat_seat=I_LTH, mat_wood=I_DOK):
        """Detailed high-back wooden/leather dining/study chair (4 grounded legs, apron, seat, backrest)."""
        sw, sd = 0.46, 0.46
        sh = 0.46
        # 4 legs grounded to zf+0.002
        for du in (-0.19, 0.19):
            for dv in (-0.19, 0.19):
                add_box_uv(bm, uv, cu + du - 0.022, cu + du + 0.022, cv + dv - 0.022, cv + dv + 0.022, zf + 0.002, zf + sh - 0.02, mat_wood)
        # Padded seat cushion
        add_box_uv(bm, uv, cu - sw * 0.5, cu + sw * 0.5, cv - sd * 0.5, cv + sd * 0.5, zf + sh - 0.018, zf + sh + 0.045, mat_seat)
        # Tall backrest on the back side
        if facing_axis == '+U':
            add_box_uv(bm, uv, cu - sw * 0.5, cu - sw * 0.5 + 0.065, cv - sd * 0.48, cv + sd * 0.48, zf + sh + 0.047, zf + 0.98, mat_seat)
        elif facing_axis == '-U':
            add_box_uv(bm, uv, cu + sw * 0.5 - 0.065, cu + sw * 0.5, cv - sd * 0.48, cv + sd * 0.48, zf + sh + 0.047, zf + 0.98, mat_seat)
        elif facing_axis == '+V':
            add_box_uv(bm, uv, cu - sw * 0.48, cu + sw * 0.48, cv - sd * 0.5, cv - sd * 0.5 + 0.065, zf + sh + 0.047, zf + 0.98, mat_seat)
        else:  # '-V'
            add_box_uv(bm, uv, cu - sw * 0.48, cu + sw * 0.48, cv + sd * 0.5 - 0.065, cv + sd * 0.5, zf + sh + 0.047, zf + 0.98, mat_seat)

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
            add_box_uv(bm, uv, c_u - cw * 0.46, c_u + cw * 0.46, min(sv0, sv1), max(sv0, sv1), zf + 0.312, zf + 0.46, mat_lth)
            pbv = cv + back_sign * (hd - 0.34)
            add_box_uv(bm, uv, c_u - cw * 0.44, c_u + cw * 0.44, pbv - 0.085, pbv + 0.085, zf + 0.470, zf + 0.86, mat_lth)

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
        vm0, vm1 = v_back + s_dir * 0.002, v_back + s_dir * 0.026
        add_box_uv(bm, uv, u0 + 0.06, u1 - 0.06, min(vm0, vm1), max(vm0, vm1), zf + 1.08, zf + 2.02, I_CHR)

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
    #    - Framed archival Purdue engraving on NW entry wall left of front door (photo_6.jpg upper left!)
    add_framed_artwork('V', V_FRONT - T_EXT - 0.036, -1, -2.65, zf1 + 1.75, 0.88, 0.96, (0.52, 0.02, 0.98, 0.48))

    # 2. 1F NE FORMAL LOUNGE & TROPHY LIBRARY (U=+4.4..+13.8, V=-5.9..+5.8, exact match to photo_5.jpg!)
    #    - Rich Crimson/Oak-Bordered Woven Area Rug grounding the lounge seating grouping (9mm thick -> 0 SAT w/ carpet!)
    add_box_uv(bm, uv, 6.20, 11.60, -5.20, -1.60, zf1 + 0.001, zf1 + 0.009, I_FRD)
    #    - Plush dark-brown tufted leather sofa centered cleanly on the solid wall pier U=8.80 (between 7.4 & 10.2 windows!)
    add_tufted_sofa(8.80, -5.05, zf1 + 0.009, length_u=2.45, depth_v=0.96, facing='+V', mat_lth=I_LTH)
    #    - Dark oak end tables + warm linen-shade lamps flanking sofa (photo_5.jpg!)
    for eu in (7.15, 10.45):
        add_table(eu, -5.15, zf1 + 0.009, 0.62, 0.62, h=0.62, mat_top=I_DOK)
        add_table_lamp(eu, -5.15, zf1 + 0.009 + 0.62)
    #    - Pair of upholstered brocade accent armchairs facing sofa across coffee table (cozy conversational grouping!)
    add_chair(5.55, -4.45, zf1, facing_axis='+U', mat_seat=I_FCH, mat_wood=I_DOK)
    add_chair(7.65, -2.15, zf1 + 0.009, facing_axis='-V', mat_seat=I_FCH, mat_wood=I_DOK)
    add_chair(9.95, -2.15, zf1 + 0.009, facing_axis='-V', mat_seat=I_FCH, mat_wood=I_DOK)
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
    # Executive Office (U=-13.8..-8.3, V=-5.9..-1.7): Desk + executive chair + 2 guest chairs + bookcase
    add_table(-11.1, -3.7, zf1, 1.65, 0.85, h=0.76, mat_top=I_DOK)
    add_table_lamp(-11.65, -3.95, zf1 + 0.76)
    add_chair(-11.1, -4.45, zf1, facing_axis='+V')
    add_chair(-11.55, -2.95, zf1, facing_axis='-V')
    add_chair(-10.65, -2.95, zf1, facing_axis='-V')
    # 1F ADA Guest Restroom (U=-8.1..-4.4, V=-5.9..-1.7): Hollow vanity + mirror + ADA toilet + clear grab bar + TP + waste bin!
    add_hollow_vanity_and_mirror(-7.6, -5.6, -1.68, zf1, n_basins=1, facing='-V')
    add_ada_toilet(-5.5, -5.98, zf1, facing='+V')
    # ADA stainless horizontal grab bar cleanly ABOVE flushometer (zf1+0.96..1.00) + twin-roll stainless TP dispenser + waste bin!
    add_box_uv(bm, uv, -6.10, -4.90, -5.92, -5.88, zf1 + 0.96, zf1 + 1.00, I_CHR)
    for gu in (-6.04, -4.96):
        add_box_uv(bm, uv, gu - 0.015, gu + 0.015, -5.995, -5.922, zf1 + 0.965, zf1 + 0.995, I_CHR)
    add_box_uv(bm, uv, -4.90, -4.60, -5.995, -5.86, zf1 + 0.56, zf1 + 0.72, I_STL)      # Stainless TP dispenser
    add_box_uv(bm, uv, -7.95, -7.65, -2.25, -1.85, zf1 + 0.002, zf1 + 0.46, I_STL)      # Stainless restroom waste bin

    # =========================================================================
    # C. LL LOWER WALKOUT: CHAPTER DINING HALL, SW SUN-PORCH, COMMERCIAL KITCHEN & REC LOUNGE
    # =========================================================================
    zfl = Z_LL_FLR + 0.002
    # 1. Chapter Dining Hall (U=-13.6..+2.0, V=-5.7..+5.6): 4 long communal oak tables w/ 32 chairs!
    for tu in (-9.6, -2.6):
        for tv in (-2.4, 2.2):
            add_table(tu, tv, zfl, 3.60, 1.05, h=0.76, mat_top=I_MOK)
            for k in range(4):
                cu = tu - 1.26 + k * 0.84
                add_chair(cu, tv - 0.82, zfl, facing_axis='+V', mat_wood=I_MOK)
                add_chair(cu, tv + 0.82, zfl, facing_axis='-V', mat_wood=I_MOK)
    # 2. Glazed SW Walkout Sun-Porch (U=-16.3..-7.8, V=V_FRONT..V_FRONT+1.8): 3 round café tables + chairs!
    for cu in (-14.8, -12.0, -9.2):
        add_cyl_uv(bm, uv, cu, V_FRONT + 1.02, zfl + 0.002, zfl + 0.04, 0.28, 0.22, segs=14, mat_idx=I_IRN)
        add_cyl_uv(bm, uv, cu, V_FRONT + 1.02, zfl + 0.042, zfl + 0.72, 0.04, 0.04, segs=10, mat_idx=I_IRN)
        add_cyl_uv(bm, uv, cu, V_FRONT + 1.02, zfl + 0.722, zfl + 0.76, 0.48, 0.48, segs=16, mat_idx=I_MOK)
        add_chair(cu - 0.68, V_FRONT + 1.02, zfl, facing_axis='+U', mat_wood=I_MOK)
        add_chair(cu + 0.68, V_FRONT + 1.02, zfl, facing_axis='-U', mat_wood=I_MOK)
    # 3. Commercial Chapter Kitchen (U=+2.4..+13.7, V=-5.9..+1.0):
    #    Stainless commercial 6-burner range + overhead stainless hood + stainless prep island + double sink + 2 reach-in fridges!
    add_box_uv(bm, uv, 4.2, 7.6, -5.90, -5.05, zfl + 0.002, zfl + 0.90, I_STL)      # Commercial range body
    add_box_uv(bm, uv, 4.1, 7.7, -5.92, -4.90, zfl + 1.85, Z_LL_CEIL - 0.002, I_STL)  # Stainless exhaust hood grounded to ceiling
    for bu in (4.7, 5.5, 6.3, 7.1):
        add_cyl_uv(bm, uv, bu, -5.45, zfl + 0.902, zfl + 0.94, 0.16, 0.16, segs=12, mat_idx=I_IRN)
    # Central stainless prep island
    add_box_uv(bm, uv, 5.2, 9.8, -3.10, -2.00, zfl + 0.002, zfl + 0.88, I_STL)
    # Twin stainless reach-in commercial refrigerators along East wall
    for rv in (-4.4, -2.2):
        add_box_uv(bm, uv, 12.85, 13.80, rv - 0.70, rv + 0.70, zfl + 0.002, zfl + 2.08, I_STL)
    # 4. Brotherhood Chapter Rec Lounge (U=+2.4..+13.7, V=+1.4..+5.7):
    #    Regulation green-felt Billiard Table w/ raised oak cushion rails + leather sofa + East wall 65" TV + Chapter Banner CLEAR of door!
    add_table(7.6, 3.6, zfl, 2.55, 1.38, h=0.80, mat_top=I_DOK)
    add_box_uv(bm, uv, 6.46, 8.74, 3.04, 4.16, zfl + 0.802, zfl + 0.835, I_FLT)
    # Raised oak billiard rails around felt playing surface
    add_box_uv(bm, uv, 6.36, 8.84, 2.94, 3.035, zfl + 0.802, zfl + 0.868, I_DOK)
    add_box_uv(bm, uv, 6.36, 8.84, 4.165, 4.26, zfl + 0.802, zfl + 0.868, I_DOK)
    add_box_uv(bm, uv, 6.36, 6.455, 3.037, 4.163, zfl + 0.802, zfl + 0.868, I_DOK)
    add_box_uv(bm, uv, 8.745, 8.84, 3.037, 4.163, zfl + 0.802, zfl + 0.868, I_DOK)
    add_tufted_sofa(11.4, 2.25, zfl, length_u=2.20, depth_v=0.88, facing='+V', mat_lth=I_LTH)
    # Wall-mounted 65" Rec Lounge TV flush on East LL drywall liner (U=16.58 -> 2mm clear, 0 floating!)
    add_box_uv(bm, uv, 16.51, 16.582, 2.75, 4.45, zfl + 1.05, zfl + 2.00, I_TVS)
    # Cardinal Red & Hunter Green PHI KAPPA PSI Chapter Banner mounted at U=9.95 (8.72..11.18, 100% CLEAR of door 6.50..7.50!)
    add_framed_artwork('V', 1.275, +1, 9.95, zfl + 1.48, 2.42, 1.16, (0.01, 0.01, 0.99, 0.99), mat_tex=I_BNR)

    # =========================================================================
    # D. 2F & 3F RESIDENTIAL FLOORS (16 MEMBER SUITES + CENTRAL STUDY LOUNGES + COMMUNAL RESTROOMS)
    # =========================================================================
    def add_member_suite(u0, u1, v0, v1, zf, is_north=True):
        """Furnished double residential suite (2 oak beds w/ bedding, 2 study desks + chairs, dresser, 100% clear of windows!)."""
        cu = 0.5 * (u0 + u1)
        # Twin oak beds along East & West partition walls (mattress strictly inside headboard -> 0 SAT!)
        for side in (-1, 1):
            bu = u0 + 0.62 if side < 0 else u1 - 0.62
            bv = (v0 + 1.45) if is_north else (v1 - 1.45)
            add_box_uv(bm, uv, bu - 0.52, bu + 0.52, bv - 1.00, bv + 1.00, zf + 0.002, zf + 0.34, I_MOK)
            hb_u0, hb_u1 = (bu - 0.52, bu - 0.44) if side < 0 else (bu + 0.44, bu + 0.52)
            add_box_uv(bm, uv, hb_u0, hb_u1, bv - 0.98, bv + 0.98, zf + 0.342, zf + 1.05, I_MOK)
            mu0 = (bu - 0.42) if side < 0 else (bu - 0.49)
            mu1 = (bu + 0.49) if side < 0 else (bu + 0.42)
            add_box_uv(bm, uv, mu0, mu1, bv - 0.94, bv + 0.94, zf + 0.344, zf + 0.56, I_BDW)
            add_box_uv(bm, uv, mu0 - 0.01, mu1 + 0.01, bv - 0.95, bv + 0.34, zf + 0.562, zf + 0.61, I_BDN)
            add_box_uv(bm, uv, mu0 + 0.12, mu1 - 0.12, bv + 0.46, bv + 0.84, zf + 0.562, zf + 0.68, I_BDW)
        # Center study desk + chair + lamp (clear of window sill!)
        dv = (v1 - 0.95) if is_north else (v0 + 0.95)
        add_table(cu, dv, zf, 1.35, 0.65, h=0.75, mat_top=I_MOK)
        add_chair(cu, dv + (-0.58 if is_north else 0.58), zf, facing_axis='+V' if is_north else '-V', mat_wood=I_MOK)
        add_table_lamp(cu + 0.45, dv, zf + 0.75)

    def add_communal_mens_restroom(zf, zc):
        """2F & 3F Communal Men's Restroom inside SE Cantilevered Bay (mirrors & shower arms grounded cleanly -> 0 floating!)."""
        # 3-basin carved hollow granite vanity + flush mirror along North wall V=-1.122 facing -V (2mm clear of wall -1.12!)
        add_hollow_vanity_and_mirror(-3.80, -0.75, -1.122, zf, n_basins=3, facing='-V')
        # 3 partitioned toilet stalls along East wall U=+1.0..+4.1, V=-4.2..-1.122
        for k, cu in enumerate([1.65, 2.75, 3.80]):
            add_ada_toilet(cu, -1.122, zf, facing='-V')
            if k < 2:
                pu = cu + 0.55
                add_box_uv(bm, uv, pu - 0.025, pu + 0.025, -2.71, -1.13, zf + 0.25, zf + 2.05, I_DOK)
                add_box_uv(bm, uv, pu - 0.038, pu + 0.038, -2.84, -2.715, zf + 0.002, zf + 2.12, I_DOK)
        add_box_uv(bm, uv, 1.05, 4.18, -2.84, -2.72, zf + 2.122, zf + 2.18, I_CHR)
        # 2 tiled walk-in shower stalls along SW corner (shower arms mounted cleanly onto tiled divider wall -> 0 floating!)
        for su in (-3.6, -2.3):
            add_box_uv(bm, uv, su - 0.54, su + 0.54, -5.98, -4.65, zf + 0.002, zf + 0.08, I_PRC)
            add_box_uv(bm, uv, su + 0.552, su + 0.62, -5.98, -4.65, zf + 0.002, zf + 2.20, I_BTL)
            add_box_uv(bm, uv, su + 0.36, su + 0.550, -5.32, -5.29, zf + 2.04, zf + 2.07, I_CHR)
            add_cyl_uv(bm, uv, su + 0.36, -5.305, zf + 1.98, zf + 2.038, 0.055, 0.024, segs=10, mat_idx=I_CHR)

    for z_fl, z_cl in [(Z_2F_FLR + 0.014, Z_2F_CEIL), (Z_3F_FLR + 0.014, Z_3F_CEIL)]:
        # 4 North suites + 4 South suites = 8 suites per floor
        for ua, ub in [(-13.80, -9.20), (-9.00, -4.35), (4.35, 9.00), (9.20, 13.80)]:
            add_member_suite(ua, ub, 1.28, V_FRONT - T_EXT - 0.06, z_fl, is_north=True)
            add_member_suite(ua, ub, V_REAR + T_EXT + 0.06, -1.18, z_fl, is_north=False)
        # Central 2F & 3F Stair Gallery Study Table & Armchairs (U=-1.8..+4.0, V=+2.2..+5.5)
        add_table(1.45, 3.65, z_fl, 2.00, 1.05, h=0.75, mat_top=I_DOK)
        add_chair(0.85, 2.85, z_fl, facing_axis='+V')
        add_chair(2.05, 2.85, z_fl, facing_axis='+V')
        add_chair(0.85, 4.45, z_fl, facing_axis='-V')
        add_chair(2.05, 4.45, z_fl, facing_axis='-V')
        add_table_lamp(1.45, 3.65, z_fl + 0.75)
        # Framed corridor composite in central gallery
        add_framed_artwork('U', 4.17, -1, 3.65, z_fl + 1.55, 1.15, 0.92, (0.52, 0.52, 0.98, 0.98))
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
