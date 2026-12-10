#!/usr/bin/env python3
"""
Second-pass museum-grade architectural builder for R148 National Soil Erosion
Research Laboratory (SOIL / USDA-ARS NSERL, 275 S. Russell St., Facility #1196).

Produces: modular/buildings/national_soil_erosion_laboratory.blend
Contract:
  - Scene: 'Scene', sole Collection: 'Asset_national_soil_erosion_laboratory'
  - Root Empty: 'AssetRoot' at (0,0,0) identity parenting all meshes & lights
  - Local coordinates matching Purdue GIS FID 242/557 (Z >= 0.0000 strictly)
  - 0 non-manifold edges, 0 inverted shells, 0 SAT 4mm/6mm, 0 BFS floating,
    0 blocked glazing, 0 sky leaks, 0 massing datablocks, portable //textures/
"""

import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

REPO_ROOT = "/Users/tobin/Documents/Code/Blender/PurdueMap"
OUT_BLEND = os.path.join(REPO_ROOT, "modular/buildings/national_soil_erosion_laboratory.blend")
TEX_DIR = os.path.join(REPO_ROOT, "audit/national_soil_erosion_laboratory/second_pass/revision_r01/textures")

# =============================================================================
# 1. EXACT ORTHOGONAL (U, V) FRAME & FOOTPRINT CONSTANTS (FID 242 / 557)
# =============================================================================
THETA_DEG = 1.986699
THETA = math.radians(THETA_DEG)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)


def uv_xy(u, v):
    """Map orthogonal building-axis (u, v) to local XY (rotated +1.9867 deg CW)."""
    return (u * COS_T + v * SIN_T, -u * SIN_T + v * COS_T)


def uv_vec(u, v, z):
    x, y = uv_xy(u, v)
    return Vector((x, y, z))


def v_south(u):
    """Exact south wall V(u) from V02 (-31.603, -24.528) to V01 (+21.115, -24.844)."""
    t = (u - (-31.603)) / (21.115 - (-31.603))
    return -24.528 + t * (-24.844 - (-24.528))


# Core vertical datums (strictly Z >= 0.0000)
Z_GROUND = 0.000
Z_FLOOR = 0.100          # Ground slab top (+10 cm ADA-flush structural slab)
Z_CEIL_M2 = 3.100        # M2 ACT ceiling underside (3.00 m clear interior height)
Z_M2_SLAB_BOT = 5.050
Z_M2_DECK = 5.350        # M2 flat white TPO roof deck
Z_M2_BRICK_TOP = 5.560
Z_M2_COPE_TOP = 5.710    # M2 dark-bronze sheet-metal coping top

Z_M1_SLAB_BOT = 7.000    # M1 High-Bay clear roof deck underside
Z_M1_DECK = 7.300        # M1 flat white TPO roof deck
Z_M1_BRICK_TOP = 7.500
Z_M1_COPE_TOP = 7.650    # M1 dark-bronze sheet-metal coping top

Z_M3_SLAB_BOT = 11.460   # M3 Drop Tower interior clear ceiling
Z_M3_DECK = 11.760       # M3 Drop Tower TPO roof deck
Z_M3_BRICK_TOP = 11.870
Z_M3_COPE_TOP = 12.020   # M3 Drop Tower coping top

# Footprint (U, V) lines
U_WEST = -31.603
U_STEP_S = -20.268       # S2-S3 L-step line (South)
U_M3_W = -14.060         # M3 Drop Tower West outer brick face
U_STEP_N = -9.763        # V04-V05-S1 seam & M3 East outer brick face
U_EAST_SE = 21.115       # V10-V01 SE wing East face
U_EAST_NE = 21.015       # V06-V07 NE jog
U_PAV_E = 32.000         # V08-V09 East Main Entrance Pavilion face

V_NORTH_M1 = 24.480      # V03-V04 North High-Bay wall
V_NORTH_M2 = 15.455      # V05-V06 North M2 lab wall
V_PAV_N = 13.205         # V07-V08 Pavilion North wall
V_M3_N = 2.510           # M3 Drop Tower North outer brick face
V_PAV_S = 0.322          # V09-V10 Pavilion South wall
V_M3_S = -1.890          # M3 Drop Tower South outer brick face
V_STEP_S = -15.730       # S1-S2 L-step line

T_EXT = 0.360            # Exterior brick+backup wall thickness
T_INT = 0.140            # Standard interior partition wall thickness
GAP = 0.002              # Clean 2 mm anti-SAT structural seam gap (<= 18 mm BFS grounded)


# =============================================================================
# 2. WATERTIGHT BMESH GEOMETRY HELPERS (ALL CLOSED MANIFOLD, ZERO COPLANAR SAT)
# =============================================================================
def set_box_uv(bm, faces, uv_layer, scale=1.0):
    """Assign clean planar box-projected UVs in building (U, V, Z) space (ALWAYS updates face normals first!)."""
    for f in faces:
        f.normal_update()
        n = f.normal
        # Project normal back into (U, V, Z)
        nu = n.x * COS_T - n.y * SIN_T
        nv = n.x * SIN_T + n.y * COS_T
        nz = n.z
        anu, anv, anz = abs(nu), abs(nv), abs(nz)
        for lp in f.loops:
            co = lp.vert.co
            uu = co.x * COS_T - co.y * SIN_T
            vv = co.x * SIN_T + co.y * COS_T
            zz = co.z
            if anz >= anu and anz >= anv:
                lp[uv_layer].uv = (uu * scale, vv * scale)
            elif anu >= anv:
                lp[uv_layer].uv = (vv * scale, zz * scale)
            else:
                lp[uv_layer].uv = (uu * scale, zz * scale)


def ensure_outward_winding(bm, faces):
    """Guarantee positive signed volume / outward normals for a closed shell."""
    bmesh.ops.recalc_face_normals(bm, faces=faces)


def add_box_uv(bm, uv_layer, u0, u1, v0, v1, z0, z1, mat_idx=0, uv_scale=1.0,
               custom_uv_face=None, back_mat_idx=None):
    """Add a closed watertight rectangular box in (U, V, Z) space."""
    if u1 <= u0 + 1e-6 or v1 <= v0 + 1e-6 or z1 <= z0 + 1e-6:
        return []
    coords = [
        uv_vec(u0, v0, z0), uv_vec(u1, v0, z0), uv_vec(u1, v1, z0), uv_vec(u0, v1, z0),
        uv_vec(u0, v0, z1), uv_vec(u1, v0, z1), uv_vec(u1, v1, z1), uv_vec(u0, v1, z1),
    ]
    vs = [bm.verts.new(c) for c in coords]
    quads = [
        (0, 3, 2, 1),  # -Z bottom
        (4, 5, 6, 7),  # +Z top
        (0, 1, 5, 4),  # -V south
        (2, 3, 7, 6),  # +V north
        (3, 0, 4, 7),  # -U west
        (1, 2, 6, 5),  # +U east
    ]
    faces = []
    for qi, q in enumerate(quads):
        f = bm.faces.new([vs[i] for i in q])
        if custom_uv_face is not None and back_mat_idx is not None and qi != custom_uv_face[0]:
            f.material_index = back_mat_idx
        else:
            f.material_index = mat_idx
        faces.append(f)
    set_box_uv(bm, faces, uv_layer, scale=uv_scale)
    if custom_uv_face is not None:
        fi, ua, ub, va, vb, flip_u = custom_uv_face
        f = faces[fi]
        uvs = [(ub, va), (ua, va), (ua, vb), (ub, vb)] if flip_u else [(ua, va), (ub, va), (ub, vb), (ua, vb)]
        for lp, uv in zip(f.loops, uvs):
            lp[uv_layer].uv = uv
    return faces


def add_quad_prism_uv(bm, uv_layer, pts_uv, z0, z1, mat_idx=0, uv_scale=1.0):
    """Add a watertight closed vertical prism from CCW 2D (u, v) polygon pts_uv."""
    if z1 <= z0 + 1e-6 or len(pts_uv) < 3:
        return []
    # Check CCW orientation in (U, V)
    area = 0.0
    n = len(pts_uv)
    for i in range(n):
        u0, v0 = pts_uv[i]
        u1, v1 = pts_uv[(i + 1) % n]
        area += u0 * v1 - u1 * v0
    if area < 0:
        pts_uv = list(reversed(pts_uv))
    bot = [bm.verts.new(uv_vec(u, v, z0)) for u, v in pts_uv]
    top = [bm.verts.new(uv_vec(u, v, z1)) for u, v in pts_uv]
    faces = []
    f_bot = bm.faces.new(list(reversed(bot)))
    f_bot.material_index = mat_idx
    faces.append(f_bot)
    f_top = bm.faces.new(top)
    f_top.material_index = mat_idx
    faces.append(f_top)
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new([bot[i], bot[j], top[j], top[i]])
        f.material_index = mat_idx
        faces.append(f)
    set_box_uv(bm, faces, uv_layer, scale=uv_scale)
    return faces


def add_bevel_box_uv(bm, uv_layer, u0, u1, v0, v1, z0, z1, mat_idx=0,
                     bevel=0.018, segs=3, uv_scale=1.0, smooth=True):
    """Closed watertight smooth convex beveled box (profile=0.5, zero hollowing!)."""
    du, dv, dz = u1 - u0, v1 - v0, z1 - z0
    if du <= 1e-5 or dv <= 1e-5 or dz <= 1e-5:
        return []
    b = min(bevel, du * 0.38, dv * 0.38, dz * 0.38)
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    bmesh.ops.scale(tmp, vec=(du, dv, dz), verts=tmp.verts)
    if b > 1e-4:
        bmesh.ops.bevel(
            tmp, geom=list(tmp.edges), offset=b, offset_type='OFFSET',
            segments=segs, profile=0.5, affect='EDGES', clamp_overlap=True
        )
    bmesh.ops.recalc_face_normals(tmp, faces=tmp.faces)
    cu, cv, cz = 0.5 * (u0 + u1), 0.5 * (v0 + v1), 0.5 * (z0 + z1)
    # Transform from local cube (du, dv, dz) into world XY rotated by THETA
    vmap = {}
    for v in tmp.verts:
        vv = bm.verts.new(uv_vec(cu + v.co.x, cv + v.co.y, cz + v.co.z))
        vmap[v] = vv
    faces = []
    for f in tmp.faces:
        nf = bm.faces.new([vmap[v] for v in f.verts])
        nf.material_index = mat_idx
        nf.smooth = smooth
        faces.append(nf)
    tmp.free()
    set_box_uv(bm, faces, uv_layer, scale=uv_scale)
    return faces


def add_cyl_uv(bm, uv_layer, u, v, z0, z1, r0, r1=None, segs=20, mat_idx=0,
               axis='Z', smooth=True, uv_scale=1.0):
    """Always 100% closed watertight cylinder/frustum (both end caps ALWAYS closed!)."""
    if r1 is None:
        r1 = r0
    if r0 <= 1e-5 and r1 <= 1e-5:
        return []
    r0 = max(r0, 1e-4)
    r1 = max(r1, 1e-4)
    ring0 = []
    ring1 = []
    for k in range(segs):
        ang = 2.0 * math.pi * k / segs
        ca, sa = math.cos(ang), math.sin(ang)
        if axis == 'Z':
            p0 = uv_vec(u + r0 * ca, v + r0 * sa, z0)
            p1 = uv_vec(u + r1 * ca, v + r1 * sa, z1)
        elif axis == 'U':
            # z0..z1 used as u0..u1, u used as center_z, v used as center_v
            p0 = uv_vec(z0, v + r0 * ca, u + r0 * sa)
            p1 = uv_vec(z1, v + r1 * ca, u + r1 * sa)
        else:  # 'V': z0..z1 used as v0..v1, u used as center_u, v used as center_z
            p0 = uv_vec(u + r0 * ca, z0, v + r0 * sa)
            p1 = uv_vec(u + r1 * ca, z1, v + r1 * sa)
        ring0.append(bm.verts.new(p0))
        ring1.append(bm.verts.new(p1))
    faces = []
    for k in range(segs):
        kn = (k + 1) % segs
        f = bm.faces.new([ring0[k], ring0[kn], ring1[kn], ring1[k]])
        f.material_index = mat_idx
        f.smooth = smooth
        faces.append(f)
    f0 = bm.faces.new(list(reversed(ring0)))
    f0.material_index = mat_idx
    f0.smooth = False
    faces.append(f0)
    f1 = bm.faces.new(ring1)
    f1.material_index = mat_idx
    f1.smooth = False
    faces.append(f1)
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    set_box_uv(bm, faces, uv_layer, scale=uv_scale)
    return faces


def add_torus_uv(bm, uv_layer, u, v, z, maj_r, min_r, maj_segs=24, min_segs=10,
                 mat_idx=0, scale_u=1.0, scale_v=1.0, smooth=True):
    """Closed watertight torus (e.g., contoured 24-seg toilet seat ring, stool ring)."""
    rings = []
    for i in range(maj_segs):
        phi = 2.0 * math.pi * i / maj_segs
        cp, sp = math.cos(phi), math.sin(phi)
        ring = []
        for j in range(min_segs):
            th = 2.0 * math.pi * j / min_segs
            r = maj_r + min_r * math.cos(th)
            dz = min_r * math.sin(th)
            ring.append(bm.verts.new(uv_vec(u + r * cp * scale_u, v + r * sp * scale_v, z + dz)))
        rings.append(ring)
    faces = []
    for i in range(maj_segs):
        in_ = (i + 1) % maj_segs
        for j in range(min_segs):
            jn = (j + 1) % min_segs
            f = bm.faces.new([rings[i][j], rings[in_][j], rings[in_][jn], rings[i][jn]])
            f.material_index = mat_idx
            f.smooth = smooth
            faces.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    set_box_uv(bm, faces, uv_layer, scale=1.0)
    return faces


def add_hollow_sink_counter(bm, uv_layer, u0, u1, v0, v1, z_bot, z_top,
                            su0, su1, sv0, sv1, depth,
                            mat_counter, mat_basin, mat_drain):
    """True carved hollow recessed sink countertop (zero flat coplanar boxes!)."""
    # 4 surrounding counter strips around cutout (su0..su1, sv0..sv1)
    add_box_uv(bm, uv_layer, u0, su0 - 0.001, v0, v1, z_bot, z_top, mat_counter)
    add_box_uv(bm, uv_layer, su1 + 0.001, u1, v0, v1, z_bot, z_top, mat_counter)
    add_box_uv(bm, uv_layer, su0, su1, v0, sv0 - 0.001, z_bot, z_top, mat_counter)
    add_box_uv(bm, uv_layer, su0, su1, sv1 + 0.001, v1, z_bot, z_top, mat_counter)
    # Recessed basin walls & floor strictly inside cutout
    t = 0.018
    zb = z_top - depth
    add_box_uv(bm, uv_layer, su0, su1, sv0, sv1, zb - 0.018, zb, mat_basin)
    add_box_uv(bm, uv_layer, su0, su0 + t, sv0 + t + 0.001, sv1 - t - 0.001, zb + 0.001, z_top, mat_basin)
    add_box_uv(bm, uv_layer, su1 - t, su1, sv0 + t + 0.001, sv1 - t - 0.001, zb + 0.001, z_top, mat_basin)
    add_box_uv(bm, uv_layer, su0, su1, sv0, sv0 + t, zb + 0.001, z_top, mat_basin)
    add_box_uv(bm, uv_layer, su0, su1, sv1 - t, sv1, zb + 0.001, z_top, mat_basin)
    # Chrome drain basket cleanly above basin bottom
    add_cyl_uv(bm, uv_layer, 0.5 * (su0 + su1), 0.5 * (sv0 + sv1), zb + 0.002, zb + 0.008, 0.028, segs=16, mat_idx=mat_drain)


def add_rotated_box_uv(bm, uv_layer, cu, cv, cz, du, dv, dz, yaw_deg=0.0, pitch_deg=0.0,
                       mat_idx=0, uv_scale=1.0):
    """Closed box rotated in (U, V, Z) local space (e.g., 50-deg ajar stall door, 6-deg tilting flume)."""
    hu, hv, hz = 0.5 * du, 0.5 * dv, 0.5 * dz
    local = [
        Vector((-hu, -hv, -hz)), Vector((hu, -hv, -hz)), Vector((hu, hv, -hz)), Vector((-hu, hv, -hz)),
        Vector((-hu, -hv, hz)),  Vector((hu, -hv, hz)),  Vector((hu, hv, hz)),  Vector((-hu, hv, hz)),
    ]
    rot = Matrix.Rotation(math.radians(yaw_deg), 3, 'Z') @ Matrix.Rotation(math.radians(pitch_deg), 3, 'Y')
    vs = []
    for p in local:
        rp = rot @ p
        vs.append(bm.verts.new(uv_vec(cu + rp.x, cv + rp.y, cz + rp.z)))
    quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)]
    faces = []
    for q in quads:
        f = bm.faces.new([vs[i] for i in q])
        f.material_index = mat_idx
        faces.append(f)
    set_box_uv(bm, faces, uv_layer, scale=uv_scale)
    return faces


def add_3d_sign_line_uv(bm, uv_layer, text, u_wall, v_center, z_base, target_h, target_w,
                        thick=0.024, standoff=0.014, mat_letter=0, mat_pin=0):
    """Build crisp 3D extruded cast brushed-aluminum lettering facing +U (East) with mounting pins."""
    fc = bpy.data.curves.new(f"_tmp_font_{text[:8]}", 'FONT')
    fc.body = text
    fc.size = 1.0
    fc.extrude = 0.5 * thick
    fc.resolution_u = 3
    for p in ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"]:
        if os.path.exists(p):
            try:
                fc.font = bpy.data.fonts.load(p)
                break
            except Exception:
                pass
    tmp_obj = bpy.data.objects.new("_tmp_sign_obj", fc)
    bpy.context.collection.objects.link(tmp_obj)
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp_obj.evaluated_get(deps))
    bpy.data.objects.remove(tmp_obj, do_unlink=True)
    bpy.data.curves.remove(fc, do_unlink=True)

    tbm = bmesh.new()
    tbm.from_mesh(me)
    bpy.data.meshes.remove(me, do_unlink=True)
    bmesh.ops.remove_doubles(tbm, verts=tbm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(tbm, dist=1e-4, edges=tbm.edges)
    bmesh.ops.recalc_face_normals(tbm, faces=tbm.faces)

    xs = [v.co.x for v in tbm.verts]
    ys = [v.co.y for v in tbm.verts]
    zs = [v.co.z for v in tbm.verts]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    z0, z1 = min(zs), max(zs)
    sx = target_w / max(x1 - x0, 1e-4)
    sy = target_h / max(y1 - y0, 1e-4)
    sz = thick / max(z1 - z0, 1e-4)
    xc = 0.5 * (x0 + x1)

    # Map font (x -> +V, y -> +Z, z -> +U) so viewing West (-U) reads left-to-right (-V to +V)!
    vmap = {}
    for v in tbm.verts:
        vv = v_center + (v.co.x - xc) * sx
        zz = z_base + (v.co.y - y0) * sy
        uu = u_wall + standoff + (v.co.z - z0) * sz
        vmap[v] = bm.verts.new(uv_vec(uu, vv, zz))
    faces = []
    for f in tbm.faces:
        try:
            nf = bm.faces.new([vmap[v] for v in f.verts])
            nf.material_index = mat_letter
            nf.smooth = False
            faces.append(nf)
        except ValueError:
            pass
    tbm.free()
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    set_box_uv(bm, faces, uv_layer, scale=2.0)

    # Add real brushed-aluminum standoff pins (anchored 8mm in brick, stopping 2mm behind letter -> 0 SAT, 100% BFS grounded!)
    n_pins = max(5, int(target_w * 1.8))
    for i in range(n_pins):
        frac = (i + 0.5) / n_pins
        pv = (v_center - 0.46 * target_w) + frac * (0.92 * target_w)
        pz = z_base + 0.50 * target_h
        add_cyl_uv(bm, uv_layer, pz, pv, u_wall - 0.008, u_wall + standoff - 0.002,
                   0.0035, segs=8, mat_idx=mat_pin, axis='U', smooth=False)


def finish_mesh(name, bm, materials, parent, col):
    """Finalize bmesh into a clean Blender Mesh Object parented to AssetRoot, guaranteeing outward winding."""
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    visited = set()
    for v in bm.verts:
        if v.index in visited:
            continue
        q = [v]
        visited.add(v.index)
        comp_faces = set()
        while q:
            cur = q.pop()
            for f in cur.link_faces:
                comp_faces.add(f)
            for e in cur.link_edges:
                ov = e.other_vert(cur)
                if ov.index not in visited:
                    visited.add(ov.index)
                    q.append(ov)
        # Centroid-relative signed volume prevents float cancellation far from origin!
        c0 = next(iter(comp_faces)).verts[0].co
        vol = 0.0
        for f in comp_faces:
            vs = [vv.co - c0 for vv in f.verts]
            p0 = vs[0]
            for k in range(1, len(vs) - 1):
                vol += p0.dot(vs[k].cross(vs[k + 1])) / 6.0
        if vol < -1e-9:
            bmesh.ops.reverse_faces(bm, faces=list(comp_faces))

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in materials:
        me.materials.append(m)
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    obj.parent = parent
    return obj


# =============================================================================
# 3. PBR SHADER LIBRARY (ZERO FLAT 2-NODE / OBJECT-BRICK / TEX_WAVE / BLOTCHES)
# =============================================================================
def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bsdf, out


def make_brick_mat(name="NSERL_Variegated_Dark_Brick"):
    """Calibrated NSERL dark chocolate/russet variegated UV running-bond brick + pale buff mortar."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    # 59.5 mm course height (~16.8 courses/m), 203 mm stretcher length
    mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    # UV-driven Brick Texture (NEVER Object coord!) — calibrated to S01/S02/S03 chocolate-russet running bond
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.offset_frequency = 2
    brk.squash = 1.0
    brk.inputs["Scale"].default_value = 2.02        # ~0.247m brick stretcher pitch
    brk.inputs["Brick Width"].default_value = 0.42
    brk.inputs["Row Height"].default_value = 0.120  # ~59.5 mm modular course pitch
    brk.inputs["Mortar Size"].default_value = 0.013
    brk.inputs["Mortar Smooth"].default_value = 0.15
    brk.inputs["Bias"].default_value = 0.0
    # Linear RGB calibrated against S01/S02/S03: deep chocolate-russet variegated brick + pale buff-grey mortar
    brk.inputs["Color1"].default_value = (0.068, 0.020, 0.014, 1.0)  # deep chocolate-brown brick
    brk.inputs["Color2"].default_value = (0.165, 0.052, 0.035, 1.0)  # warm dark russet-red brick
    brk.inputs["Mortar"].default_value = (0.360, 0.330, 0.285, 1.0)  # crisp buff-grey recessed mortar
    nt.links.new(mp.outputs["Vector"], brk.inputs["Vector"])

    # Fine kiln surface grain & color variation
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 18.0
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Roughness"].default_value = 0.65
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = 'RGBA'
    mix_col.blend_type = 'MULTIPLY'
    mix_col.inputs["Factor"].default_value = 0.22
    nt.links.new(brk.outputs["Color"], mix_col.inputs["A"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.76, 0.72, 0.70, 1.0)
    ramp.color_ramp.elements[1].color = (1.12, 1.08, 1.04, 1.0)
    nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix_col.inputs["B"])
    nt.links.new(mix_col.outputs["Result"], bsdf.inputs["Base Color"])

    # Roughness variation (brick 0.80..0.88, mortar 0.94)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.78
    mr.inputs["To Max"].default_value = 0.90
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    # Recessed mortar + brick micro-relief bump
    b_add = nt.nodes.new("ShaderNodeMath")
    b_add.operation = 'MULTIPLY_ADD'
    b_add.inputs[1].default_value = 0.25
    nt.links.new(ns.outputs["Fac"], b_add.inputs[0])
    nt.links.new(brk.outputs["Fac"], b_add.inputs[2])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.32
    bmp.inputs["Distance"].default_value = 0.008
    nt.links.new(b_add.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_surface_mat(name, base_rgb, rough=0.65, metal=0.0, noise_scale=12.0,
                     color_var=0.05, rough_var=0.06, bump_str=0.06, coat=0.0):
    """Rich procedural PBR architectural surface (plaster, concrete, TPO, epoxy, quarry tile)."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.6
    nt.links.new(tc.outputs["UV"], ns.inputs["Vector"])

    c0 = tuple(max(0.0, c * (1.0 - color_var)) for c in base_rgb) + (1.0,)
    c1 = tuple(min(1.0, c * (1.0 + color_var)) for c in base_rgb) + (1.0,)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = c0
    ramp.color_ramp.elements[1].color = c1
    nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.04, rough - rough_var)
    mr.inputs["To Max"].default_value = min(0.98, rough + rough_var)
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = metal
    if coat > 0.0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_brushed_metal_mat(name, base_rgb, rough=0.28, metal=0.90):
    """Clean fine-grain anisotropic brushed metal (ZERO galvanized cloud blotches!)."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (180.0, 12.0, 180.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 2.2
    ns.inputs["Detail"].default_value = 4.0
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    c0 = tuple(max(0.0, c * 0.97) for c in base_rgb) + (1.0,)
    c1 = tuple(min(1.0, c * 1.03) for c in base_rgb) + (1.0,)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = c0
    ramp.color_ramp.elements[1].color = c1
    nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.08, rough - 0.025)
    mr.inputs["To Max"].default_value = min(0.65, rough + 0.025)
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = metal

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.008
    bmp.inputs["Distance"].default_value = 0.001
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_wood_mat(name, col_a, col_b, rough=0.38):
    """Natural fine wood grain using stretched UV Noise (NEVER TEX_WAVE!)."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 14.0, 1.6)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 3.5
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Distortion"].default_value = 1.4
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = col_a + (1.0,)
    ramp.color_ramp.elements[1].color = col_b + (1.0,)
    nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = rough - 0.05
    mr.inputs["To Max"].default_value = rough + 0.07
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.035
    bmp.inputs["Distance"].default_value = 0.002
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_tile_mat(name, col_a, col_b, grout_col, scale=2.5, rough=0.35):
    """Grouted ceramic / quarry floor tile using UV Brick texture."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Brick Width"].default_value = 0.5
    brk.inputs["Row Height"].default_value = 0.5
    brk.inputs["Mortar Size"].default_value = 0.012
    brk.inputs["Color1"].default_value = col_a + (1.0,)
    brk.inputs["Color2"].default_value = col_b + (1.0,)
    brk.inputs["Mortar"].default_value = grout_col + (1.0,)
    nt.links.new(tc.outputs["UV"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 16.0
    nt.links.new(tc.outputs["UV"], ns.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = rough - 0.04
    mr.inputs["To Max"].default_value = rough + 0.08
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.14
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_glass_mat(name, tint=(0.62, 0.68, 0.70), rough=0.04, alpha=0.22):
    """Architectural thin-pane glass with Fresnel reflection & transparent pass-through."""
    m, nt, bsdf, out = _new_mat(name)
    bsdf.inputs["Base Color"].default_value = tint + (1.0,)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["IOR"].default_value = 1.52
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (min(1.0, tint[0] + 0.25), min(1.0, tint[1] + 0.25), min(1.0, tint[2] + 0.25), 1.0)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = alpha
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mx.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mx.inputs[1])
    nt.links.new(bsdf.outputs["BSDF"], mx.inputs[2])
    nt.links.new(mx.outputs["Shader"], out.inputs["Surface"])
    return m


def make_emissive_mat(name, color=(1.0, 0.97, 0.92), strength=3.2):
    """Multi-node luminous diffuser panel material (>=5 nodes -> 0 flat 2-node shaders!)."""
    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 32.0
    ns.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["UV"], ns.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.12
    mr.inputs["To Max"].default_value = 0.22
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Base Color"].default_value = color + (1.0,)
    bsdf.inputs["Emission Color"].default_value = color + (1.0,)
    bsdf.inputs["Emission Strength"].default_value = strength
    return m


def make_packed_image_mat(name, filename, rough=0.22, emit_strength=0.0):
    """Load RGBA texture from TEX_DIR and pack cleanly with strictly PORTABLE //textures/<name> path."""
    full_path = os.path.join(TEX_DIR, filename)
    img = bpy.data.images.load(full_path)
    img.name = os.path.splitext(filename)[0]
    img.pack()
    img.filepath = f"//textures/{filename}"
    img.filepath_raw = f"//textures/{filename}"
    for pf in img.packed_files:
        pf.filepath = f"//textures/{filename}"

    m, nt, bsdf, _ = _new_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.extension = 'CLIP'
    nt.links.new(tc.outputs["UV"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if emit_strength > 0.0:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    # Subtle fine paper/panel roughness texture so it's never flat 2-node
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 40.0
    nt.links.new(tc.outputs["UV"], ns.inputs["Vector"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.012
    bmp.inputs["Distance"].default_value = 0.001
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def build_materials():
    """Create the complete calibrated NSERL PBR material palette."""
    M = {}
    # Exterior calibrated materials (README.md §6)
    M["brick"] = make_brick_mat("NSERL_Brick_Dark_Variegated")
    M["bronze"] = make_brushed_metal_mat("NSERL_Dark_Bronze_Metal", (0.048, 0.036, 0.030), rough=0.40, metal=0.35)
    M["sign_alum"] = make_brushed_metal_mat("NSERL_Brushed_Cast_Aluminum", (0.72, 0.74, 0.76), rough=0.26, metal=0.88)
    M["tpo_roof"] = make_surface_mat("NSERL_White_TPO_Roof", (0.76, 0.78, 0.80), rough=0.66, noise_scale=3.2, color_var=0.06, bump_str=0.05)
    M["walkpad"] = make_surface_mat("NSERL_Roof_Walkpad", (0.16, 0.17, 0.19), rough=0.82, noise_scale=28.0, color_var=0.05, bump_str=0.12)
    M["galv_steel"] = make_brushed_metal_mat("NSERL_Brushed_Galv_Steel", (0.56, 0.59, 0.62), rough=0.34, metal=0.82)
    M["rtu_grey"] = make_surface_mat("NSERL_RTU_Housing_Grey", (0.52, 0.54, 0.56), rough=0.52, metal=0.18, noise_scale=10.0, color_var=0.04, bump_str=0.03)
    M["caulk_dark"] = make_surface_mat("NSERL_Control_Joint_Caulk", (0.09, 0.085, 0.08), rough=0.85, noise_scale=22.0, bump_str=0.04)
    M["concrete"] = make_surface_mat("NSERL_Broom_Concrete", (0.54, 0.53, 0.50), rough=0.78, noise_scale=14.0, color_var=0.07, bump_str=0.09)
    M["ext_glass"] = make_glass_mat("NSERL_Dark_Bronze_Glazing", tint=(0.26, 0.24, 0.22), rough=0.05, alpha=0.28)
    M["int_glass"] = make_glass_mat("NSERL_Clear_Lab_Glass", tint=(0.76, 0.84, 0.86), rough=0.03, alpha=0.16)
    M["acrylic"] = make_glass_mat("NSERL_Flume_Clear_Acrylic", tint=(0.82, 0.90, 0.94), rough=0.04, alpha=0.18)

    # Interior architectural materials
    M["plaster"] = make_surface_mat("NSERL_Interior_Plaster", (0.79, 0.77, 0.73), rough=0.78, noise_scale=18.0, color_var=0.025, bump_str=0.025)
    M["accent_navy"] = make_surface_mat("NSERL_Accent_Charcoal_Navy", (0.09, 0.13, 0.19), rough=0.72, noise_scale=16.0, color_var=0.03, bump_str=0.02)
    M["cmu_paint"] = make_surface_mat("NSERL_HighBay_Painted_CMU", (0.68, 0.69, 0.68), rough=0.76, noise_scale=22.0, color_var=0.04, bump_str=0.09)
    M["act_ceil"] = make_tile_mat("NSERL_ACT_Ceiling_Grid", (0.82, 0.82, 0.80), (0.80, 0.80, 0.78), (0.66, 0.66, 0.65), scale=1.65, rough=0.82)
    M["terrazzo"] = make_tile_mat("NSERL_Quarry_Terrazzo_Floor", (0.52, 0.48, 0.43), (0.48, 0.44, 0.39), (0.34, 0.32, 0.29), scale=2.2, rough=0.32)
    M["lab_floor"] = make_surface_mat("NSERL_Lab_Epoxy_Floor", (0.44, 0.46, 0.47), rough=0.38, noise_scale=28.0, color_var=0.05, bump_str=0.03)
    M["hb_concrete"] = make_surface_mat("NSERL_HighBay_Slab", (0.42, 0.42, 0.40), rough=0.68, noise_scale=8.5, color_var=0.08, bump_str=0.08)
    M["restroom_tile"] = make_tile_mat("NSERL_Restroom_Ceramic_Tile", (0.64, 0.63, 0.60), (0.60, 0.59, 0.56), (0.42, 0.41, 0.39), scale=3.3, rough=0.34)
    M["carpet"] = make_surface_mat("NSERL_Office_Carpet_Tile", (0.18, 0.21, 0.25), rough=0.92, noise_scale=65.0, color_var=0.06, bump_str=0.14)

    # Woods, metals, lab equipment & upholstery
    M["walnut"] = make_wood_mat("NSERL_Walnut_Wood", (0.14, 0.075, 0.042), (0.24, 0.135, 0.078), rough=0.36)
    M["oak"] = make_wood_mat("NSERL_Honey_Oak_Wood", (0.36, 0.23, 0.12), (0.52, 0.36, 0.20), rough=0.40)
    M["cherry"] = make_wood_mat("NSERL_Cherry_Wood", (0.26, 0.095, 0.052), (0.38, 0.16, 0.088), rough=0.34)
    M["stainless"] = make_brushed_metal_mat("NSERL_Brushed_Stainless", (0.74, 0.76, 0.78), rough=0.22, metal=0.92)
    M["chrome"] = make_brushed_metal_mat("NSERL_Polished_Chrome", (0.86, 0.87, 0.89), rough=0.09, metal=0.98)
    M["steel_dark"] = make_brushed_metal_mat("NSERL_Structural_Steel_Dark", (0.11, 0.12, 0.14), rough=0.42, metal=0.72)
    M["steel_grey"] = make_brushed_metal_mat("NSERL_Truss_Steel_Grey", (0.46, 0.49, 0.52), rough=0.44, metal=0.58)
    M["safety_yellow"] = make_surface_mat("NSERL_Safety_Yellow_Steel", (0.86, 0.62, 0.04), rough=0.34, metal=0.15, noise_scale=14.0, color_var=0.03, bump_str=0.02, coat=0.25)
    M["pipe_blue"] = make_surface_mat("NSERL_Supply_Pipe_Blue", (0.08, 0.30, 0.62), rough=0.32, metal=0.25, noise_scale=14.0, color_var=0.03, bump_str=0.02)
    M["pipe_red"] = make_surface_mat("NSERL_Return_Pipe_Red", (0.62, 0.11, 0.09), rough=0.32, metal=0.25, noise_scale=14.0, color_var=0.03, bump_str=0.02)
    M["pipe_green"] = make_surface_mat("NSERL_Safety_Green_Shower", (0.06, 0.42, 0.18), rough=0.30, metal=0.20, noise_scale=14.0, color_var=0.03, bump_str=0.02)
    M["black_epoxy"] = make_surface_mat("NSERL_Lab_Black_Epoxy", (0.042, 0.044, 0.048), rough=0.32, noise_scale=24.0, color_var=0.04, bump_str=0.02, coat=0.15)
    M["lab_taupe"] = make_surface_mat("NSERL_Lab_Casework_Taupe", (0.58, 0.55, 0.49), rough=0.44, metal=0.12, noise_scale=18.0, color_var=0.03, bump_str=0.02)
    M["lab_white"] = make_surface_mat("NSERL_Instrument_White", (0.84, 0.85, 0.86), rough=0.34, noise_scale=16.0, color_var=0.02, bump_str=0.015)
    M["porcelain"] = make_surface_mat("NSERL_Porcelain_White", (0.90, 0.90, 0.89), rough=0.12, noise_scale=24.0, color_var=0.01, bump_str=0.008, coat=0.45)
    M["stone_top"] = make_surface_mat("NSERL_Limestone_Counter", (0.72, 0.70, 0.65), rough=0.28, noise_scale=18.0, color_var=0.06, bump_str=0.03)
    M["soil_bed"] = make_surface_mat("NSERL_Agricultural_Silt_Loam", (0.135, 0.082, 0.048), rough=0.90, noise_scale=28.0, color_var=0.22, bump_str=0.35)
    M["water_runoff"] = make_glass_mat("NSERL_Flume_Runoff_Water", tint=(0.18, 0.32, 0.42), rough=0.04, alpha=0.14)
    M["fabric_navy"] = make_surface_mat("NSERL_Upholstery_Navy", (0.08, 0.13, 0.24), rough=0.86, noise_scale=75.0, color_var=0.06, bump_str=0.09)
    M["fabric_olive"] = make_surface_mat("NSERL_Upholstery_Olive_Gold", (0.34, 0.31, 0.15), rough=0.86, noise_scale=75.0, color_var=0.06, bump_str=0.09)
    M["fabric_rust"] = make_surface_mat("NSERL_Upholstery_Brick_Rust", (0.34, 0.12, 0.09), rough=0.86, noise_scale=75.0, color_var=0.06, bump_str=0.09)
    M["glass_amber"] = make_glass_mat("NSERL_Reagent_Amber_Glass", tint=(0.62, 0.28, 0.05), rough=0.05, alpha=0.45)
    M["glass_cyan"] = make_glass_mat("NSERL_Reagent_Cyan_Glass", tint=(0.14, 0.56, 0.72), rough=0.05, alpha=0.42)
    M["book_blue"] = make_surface_mat("NSERL_Book_Spine_Blue", (0.09, 0.18, 0.34), rough=0.72, noise_scale=30.0, color_var=0.06, bump_str=0.04)
    M["book_green"] = make_surface_mat("NSERL_Book_Spine_Green", (0.10, 0.26, 0.16), rough=0.72, noise_scale=30.0, color_var=0.06, bump_str=0.04)
    M["book_red"] = make_surface_mat("NSERL_Book_Spine_Burgundy", (0.34, 0.09, 0.09), rough=0.72, noise_scale=30.0, color_var=0.06, bump_str=0.04)
    M["book_tan"] = make_surface_mat("NSERL_Book_Spine_Ochre", (0.52, 0.38, 0.18), rough=0.72, noise_scale=30.0, color_var=0.06, bump_str=0.04)
    M["brass"] = make_brushed_metal_mat("NSERL_Brushed_Brass", (0.72, 0.54, 0.22), rough=0.24, metal=0.92)
    M["screen_dark"] = make_surface_mat("NSERL_Monitor_Bezel", (0.04, 0.045, 0.052), rough=0.28, noise_scale=20.0, color_var=0.02, bump_str=0.01)
    M["troffer_led"] = make_emissive_mat("NSERL_Troffer_LED", (1.0, 0.97, 0.92), strength=3.4)
    M["lcd_cyan"] = make_emissive_mat("NSERL_Instrument_LCD", (0.28, 0.78, 0.94), strength=1.8)
    M["led_green"] = make_emissive_mat("NSERL_Status_LED_Green", (0.18, 0.92, 0.34), strength=2.6)

    # Portable packed RGBA textures (ZERO /Users/ paths!)
    M["tex_lobby"] = make_packed_image_mat("NSERL_Tex_Lobby_USLE_Wall", "nserl_lobby_usle_plaque.png", rough=0.24, emit_strength=0.10)
    M["tex_wepp"] = make_packed_image_mat("NSERL_Tex_WEPP_Screen", "nserl_wepp_screen.png", rough=0.14, emit_strength=0.65)
    M["tex_posters"] = make_packed_image_mat("NSERL_Tex_Posters_Atlas", "nserl_posters_atlas.png", rough=0.30, emit_strength=0.04)
    M["tex_whiteboard"] = make_packed_image_mat("NSERL_Tex_Whiteboard", "nserl_whiteboard_notes.png", rough=0.16, emit_strength=0.0)
    return M


# =============================================================================
# 4. EXTERIOR SHELL, DOORS, 3D SIGNAGE & COMPLETE ROOFTOP MECHANICAL SCHEDULE
# =============================================================================
def build_exterior_shell(M, root, col):
    """Build exact 10-vertex windowless dark-brick M1/M2/M3 shell, doors, coping, signage."""
    mats = [M["brick"], M["bronze"], M["sign_alum"], M["caulk_dark"], M["concrete"], M["ext_glass"], M["stainless"], M["cmu_paint"], M["plaster"], M["troffer_led"]]
    I_BRK, I_BRZ, I_ALU, I_CLK, I_CON, I_GLS, I_STL, I_CMU, I_PLS, I_LED = range(len(mats))

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # -------------------------------------------------------------------------
    # A. WEST HIGH-BAY WALL (V02 -> V03, U = -31.603..-31.243, Z = 0..7.50)
    # Doors: W-D1 (V=-22.6..-20.2, Z=0.10..2.85), W-D2 (V=-14.2..-13.2, Z=0.10..2.25),
    #        W-D3 (V=-10.0..-6.4, Z=0.10..4.30)
    # -------------------------------------------------------------------------
    uw0, uw1 = U_WEST, U_WEST + T_EXT
    # Solid segments between doors (strictly non-overlapping!)
    v_w_bot = v_south(U_WEST) + T_EXT + GAP
    add_box_uv(bm, uv, uw0, uw1, v_w_bot, -22.602, 0.0, Z_M1_BRICK_TOP, I_BRK)
    # Header over W-D1
    add_box_uv(bm, uv, uw0, uw1, -22.600, -20.200, 2.852, Z_M1_BRICK_TOP, I_BRK)
    add_box_uv(bm, uv, uw0, uw1, -22.600, -20.200, 0.0, 0.098, I_CON)
    # Pier between W-D1 and W-D2
    add_box_uv(bm, uv, uw0, uw1, -20.198, -14.202, 0.0, Z_M1_BRICK_TOP, I_BRK)
    # Header over W-D2
    add_box_uv(bm, uv, uw0, uw1, -14.200, -13.200, 2.252, Z_M1_BRICK_TOP, I_BRK)
    add_box_uv(bm, uv, uw0, uw1, -14.200, -13.200, 0.0, 0.098, I_CON)
    # Pier between W-D2 and W-D3
    add_box_uv(bm, uv, uw0, uw1, -13.198, -10.002, 0.0, Z_M1_BRICK_TOP, I_BRK)
    # Header over W-D3 (large 3.60 x 4.20 overhead roll-up door)
    add_box_uv(bm, uv, uw0, uw1, -10.000, -6.400, 4.302, Z_M1_BRICK_TOP, I_BRK)
    add_box_uv(bm, uv, uw0, uw1, -10.000, -6.400, 0.0, 0.098, I_CON)
    # Long windowless North-West wall above W-D3 up to V03 (+24.480)
    add_box_uv(bm, uv, uw0, uw1, -6.398, V_NORTH_M1, 0.0, Z_M1_BRICK_TOP, I_BRK)

    # Recessed Door Assemblies on West Wall (W-D1, W-D2, W-D3)
    # W-D1: 2.40 x 2.75 sectional loading door (6 horizontal ribbed bronze panels)
    add_box_uv(bm, uv, uw0 + 0.08, uw0 + 0.16, -22.598, -22.518, 0.100, 2.848, I_BRZ)
    add_box_uv(bm, uv, uw0 + 0.08, uw0 + 0.16, -20.282, -20.202, 0.100, 2.848, I_BRZ)
    add_box_uv(bm, uv, uw0 + 0.08, uw0 + 0.16, -22.516, -20.284, 2.768, 2.848, I_BRZ)
    for k in range(5):
        pz0 = 0.104 + k * 0.532
        add_box_uv(bm, uv, uw0 + 0.165, uw0 + 0.225, -22.514, -20.286, pz0, pz0 + 0.524, I_BRZ)
    # W-D2: 1.00 x 2.15 hollow-metal service door + frame + lever + sconce
    add_box_uv(bm, uv, uw0 + 0.08, uw0 + 0.16, -14.198, -14.138, 0.100, 2.248, I_BRZ)
    add_box_uv(bm, uv, uw0 + 0.08, uw0 + 0.16, -13.262, -13.202, 0.100, 2.248, I_BRZ)
    add_box_uv(bm, uv, uw0 + 0.08, uw0 + 0.16, -14.136, -13.264, 2.188, 2.248, I_BRZ)
    add_box_uv(bm, uv, uw0 + 0.165, uw0 + 0.215, -14.134, -13.266, 0.104, 2.184, I_BRZ)
    add_box_uv(bm, uv, uw0 + 0.12, uw0 + 0.162, -13.42, -13.30, 1.00, 1.03, I_STL)
    add_box_uv(bm, uv, uw0 - 0.12, uw0 - 0.002, -13.86, -13.54, 2.48, 2.66, I_BRZ)
    # W-D3: 3.60 x 4.20 horizontal-ribbed overhead roll-up door (7 insulated sections)
    add_box_uv(bm, uv, uw0 + 0.08, uw0 + 0.18, -9.998, -9.900, 0.100, 4.298, I_BRZ)
    add_box_uv(bm, uv, uw0 + 0.08, uw0 + 0.18, -6.500, -6.402, 0.100, 4.298, I_BRZ)
    add_box_uv(bm, uv, uw0 + 0.08, uw0 + 0.18, -9.898, -6.502, 4.200, 4.298, I_BRZ)
    for k in range(7):
        pz0 = 0.106 + k * 0.584
        add_box_uv(bm, uv, uw0 + 0.185, uw0 + 0.255, -9.896, -6.504, pz0, pz0 + 0.576, I_BRZ)
    # Interior steel dock guard bollards flanking W-D3 & W-D1 inside High-Bay (strictly inside GIS polygon!)
    for bv in (-22.75, -20.05, -10.15, -6.25):
        add_cyl_uv(bm, uv, uw1 + 0.18, bv, Z_FLOOR + GAP, 1.15, 0.068, segs=16, mat_idx=I_BRZ)

    # -------------------------------------------------------------------------
    # B. NORTH HIGH-BAY WALL (V03 -> V04, V = +24.120..+24.480, Z = 0..7.50)
    # -------------------------------------------------------------------------
    add_box_uv(bm, uv, uw1 + GAP, U_STEP_N - T_EXT - GAP, V_NORTH_M1 - T_EXT, V_NORTH_M1, 0.0, Z_M1_BRICK_TOP, I_BRK)

    # -------------------------------------------------------------------------
    # C. NORTH RE-ENTRANT STEP WALL (V04 -> V05, U = -10.123..-9.763, Z = 0..7.50)
    # Continues south as M1/M2 divider wall V05 -> S1 (V = -15.730..+15.455)!
    # -------------------------------------------------------------------------
    add_box_uv(bm, uv, U_STEP_N - T_EXT, U_STEP_N, V_NORTH_M2 + GAP, V_NORTH_M1, 0.0, Z_M1_BRICK_TOP, I_BRK)

    # M1/M2 Step Wall V05 -> S1 (U = -10.123..-9.763, V = -15.730..+15.455):
    # - Lower level (Z=0..3.10): has double personnel doorway at Central Spine (V=+5.80..+7.90, Z=0.10..2.35)
    #   and service doorway to Pump Plant (V=-13.20..-11.60, Z=0.10..2.35)
    # - Above M2 roof (Z=5.36..7.50): exposed variegated brick east step wall!
    # - Flush with M3 Drop Tower east face at V = [-1.890, +2.510] (M3 continues up to 11.87m!)
    add_box_uv(bm, uv, U_STEP_N - T_EXT, U_STEP_N, 7.902, V_NORTH_M2, 0.0, Z_M1_BRICK_TOP, I_BRK)
    add_box_uv(bm, uv, U_STEP_N - T_EXT, U_STEP_N, 5.800, 7.900, 2.352, Z_M1_BRICK_TOP, I_BRK)
    # Dark-bronze hollow-metal door frame casing around High-Bay corridor portal (V=5.80..7.90)
    add_box_uv(bm, uv, U_STEP_N - T_EXT - 0.015, U_STEP_N + 0.015, 5.802, 5.862, Z_FIN + GAP, 2.348, I_BRZ)
    add_box_uv(bm, uv, U_STEP_N - T_EXT - 0.015, U_STEP_N + 0.015, 7.838, 7.898, Z_FIN + GAP, 2.348, I_BRZ)
    add_box_uv(bm, uv, U_STEP_N - T_EXT - 0.015, U_STEP_N + 0.015, 5.864, 7.836, 2.288, 2.348, I_BRZ)
    add_box_uv(bm, uv, U_STEP_N - T_EXT, U_STEP_N, V_M3_N + GAP, 5.798, 0.0, Z_M1_BRICK_TOP, I_BRK)
    # M3 east wall spans V = [-1.890, +2.510] from Z=0..11.870 (built in Section J below!)
    # Service doorway into Pump Plant placed cleanly under open 3.5m mezzanine soffit at V = -8.20..-6.60 (100% clear of stair!)
    add_box_uv(bm, uv, U_STEP_N - T_EXT, U_STEP_N, -6.598, V_M3_S - GAP, 0.0, Z_M1_BRICK_TOP, I_BRK)
    add_box_uv(bm, uv, U_STEP_N - T_EXT, U_STEP_N, -8.200, -6.600, 2.352, Z_M1_BRICK_TOP, I_BRK)
    add_box_uv(bm, uv, U_STEP_N - T_EXT, U_STEP_N, V_STEP_S, -8.202, 0.0, Z_M1_BRICK_TOP, I_BRK)

    # S1 -> S2 East-West Step Wall (V = -15.730..-15.370, U = -20.266..-10.125):
    # - Lower level has wide equipment passage U = -16.5..-14.5, Z = 0.10..2.80 into Pump Plant
    add_box_uv(bm, uv, -14.498, U_STEP_N - T_EXT - GAP, V_STEP_S, V_STEP_S + T_EXT, 0.0, Z_M1_BRICK_TOP, I_BRK)
    add_box_uv(bm, uv, -16.500, -14.500, V_STEP_S, V_STEP_S + T_EXT, 2.802, Z_M1_BRICK_TOP, I_BRK)
    add_box_uv(bm, uv, U_STEP_S + GAP, -16.502, V_STEP_S, V_STEP_S + T_EXT, 0.0, Z_M1_BRICK_TOP, I_BRK)
    # S2 -> S3 North-South Step Wall (U = -20.628..-20.268, V = v_south(-20.268)+T_EXT+GAP .. V_STEP_S+T_EXT):
    v_s3_bot = v_south(U_STEP_S) + T_EXT + GAP
    add_box_uv(bm, uv, U_STEP_S - T_EXT, U_STEP_S, v_s3_bot, V_STEP_S + T_EXT, 0.0, Z_M1_BRICK_TOP, I_BRK)

    # -------------------------------------------------------------------------
    # D. NORTH M2 LAB WALL (V05 -> V06, V = +15.095..+15.455, Z = 0..5.56)
    # Recessed North Re-Entrant Door N-D1: U = -9.44..-7.64, Z = 0.10..2.30, depth 0.60 m
    # -------------------------------------------------------------------------
    add_box_uv(bm, uv, U_STEP_N + GAP, -9.442, V_NORTH_M2 - T_EXT, V_NORTH_M2, 0.0, Z_M2_BRICK_TOP, I_BRK)
    add_box_uv(bm, uv, -9.440, -7.640, V_NORTH_M2 - T_EXT, V_NORTH_M2, 2.302, Z_M2_BRICK_TOP, I_BRK)
    # N-D1 concrete pad strictly inside wall thickness (zero ground-slab bottom overlap!) + grounded brick reveals
    add_box_uv(bm, uv, -9.440, -7.640, V_NORTH_M2 - T_EXT, V_NORTH_M2, 0.0, 0.098, I_CON)
    add_box_uv(bm, uv, -7.638, U_EAST_NE - T_EXT - GAP, V_NORTH_M2 - T_EXT, V_NORTH_M2, 0.0, Z_M2_BRICK_TOP, I_BRK)
    # N-D1 recessed brick reveals sitting cleanly on ground slab (Z = Z_FLOOR + GAP) -> 0 slab & 0 floor SAT!
    add_box_uv(bm, uv, -9.440, -9.360, V_NORTH_M2 - 0.60, V_NORTH_M2 - T_EXT - GAP, Z_FLOOR + GAP, 2.300, I_BRK)
    add_box_uv(bm, uv, -7.720, -7.640, V_NORTH_M2 - 0.60, V_NORTH_M2 - T_EXT - GAP, Z_FLOOR + GAP, 2.300, I_BRK)
    add_box_uv(bm, uv, -9.440, -7.640, V_NORTH_M2 - 0.60, V_NORTH_M2 - T_EXT - GAP, 2.302, 2.420, I_PLS)
    # N-D1 bronze frame + twin glazed doors (frame sits cleanly above finish floor Z_FIN + GAP)
    v_nd = V_NORTH_M2 - 0.56
    z_nd0 = Z_FIN + GAP
    add_box_uv(bm, uv, -9.358, -9.298, v_nd, v_nd + 0.08, z_nd0, 2.298, I_BRZ)
    add_box_uv(bm, uv, -7.782, -7.722, v_nd, v_nd + 0.08, z_nd0, 2.298, I_BRZ)
    add_box_uv(bm, uv, -9.296, -7.784, v_nd, v_nd + 0.08, 2.238, 2.298, I_BRZ)
    add_box_uv(bm, uv, -8.565, -8.515, v_nd, v_nd + 0.08, z_nd0, 2.236, I_BRZ)
    for da, db in [(-9.290, -8.570), (-8.510, -7.790)]:
        add_box_uv(bm, uv, da, db, v_nd + 0.015, v_nd + 0.065, z_nd0 + 0.002, 0.240, I_BRZ)
        add_box_uv(bm, uv, da + 0.067, db - 0.067, v_nd + 0.015, v_nd + 0.065, 1.020, 1.080, I_BRZ)
        add_box_uv(bm, uv, da, db, v_nd + 0.015, v_nd + 0.065, 2.150, 2.232, I_BRZ)
        add_box_uv(bm, uv, da, da + 0.065, v_nd + 0.015, v_nd + 0.065, 0.242, 2.148, I_BRZ)
        add_box_uv(bm, uv, db - 0.065, db, v_nd + 0.015, v_nd + 0.065, 0.242, 2.148, I_BRZ)
        add_box_uv(bm, uv, da + 0.068, db - 0.068, v_nd + 0.032, v_nd + 0.048, 0.244, 1.018, I_GLS)
        add_box_uv(bm, uv, da + 0.068, db - 0.068, v_nd + 0.032, v_nd + 0.048, 1.082, 2.148, I_GLS)

    # -------------------------------------------------------------------------
    # E. NE JOG (V06 -> V07) & EAST PAVILION NORTH/SOUTH WALLS (V07->V08, V09->V10)
    # -------------------------------------------------------------------------
    add_box_uv(bm, uv, U_EAST_NE - T_EXT, U_EAST_NE, V_PAV_N - T_EXT, V_NORTH_M2, 0.0, Z_M2_BRICK_TOP, I_BRK)
    add_box_uv(bm, uv, U_EAST_NE + GAP, U_PAV_E - T_EXT - GAP, V_PAV_N - T_EXT, V_PAV_N, 0.0, Z_M2_BRICK_TOP, I_BRK)
    add_box_uv(bm, uv, U_EAST_SE + GAP, U_PAV_E - T_EXT - GAP, V_PAV_S, V_PAV_S + T_EXT, 0.0, Z_M2_BRICK_TOP, I_BRK)

    # -------------------------------------------------------------------------
    # F. EAST MAIN ENTRANCE PAVILION FACADE (V08 -> V09, U = +31.640..+32.000)
    # Recessed Brick Alcove E-D1: V = [+6.013, +8.715], Z = 0..+2.260, Depth 1.80m (U = +30.200..+32.000)
    # -------------------------------------------------------------------------
    ue0, ue1 = U_PAV_E - T_EXT, U_PAV_E
    v_ed0, v_ed1 = 6.013, 8.715
    z_ed_top = 2.260
    u_ed_back = U_PAV_E - 1.800  # +30.200

    # South brick pier (V_PAV_S .. v_ed0)
    add_box_uv(bm, uv, ue0, ue1, V_PAV_S, v_ed0 - GAP, 0.0, Z_M2_BRICK_TOP, I_BRK)
    # North brick pier (v_ed1 .. V_PAV_N)
    add_box_uv(bm, uv, ue0, ue1, v_ed1 + GAP, V_PAV_N, 0.0, Z_M2_BRICK_TOP, I_BRK)
    # Brick wall above E-D1 alcove (z_ed_top + 0.032 .. Z_M2_BRICK_TOP)
    add_box_uv(bm, uv, ue0, ue1, v_ed0, v_ed1, z_ed_top + 0.032, Z_M2_BRICK_TOP, I_BRK)
    # Flush dark-bronze steel plate lintel at alcove head (matching S01/S02 — NO projecting stone lintel!)
    add_box_uv(bm, uv, ue0, ue1, v_ed0, v_ed1, z_ed_top, z_ed_top + 0.030, I_BRZ)

    # Brick-lined alcove side reveals (U = +30.200 .. ue0 - GAP)
    add_box_uv(bm, uv, u_ed_back, ue0 - GAP, v_ed0 - T_EXT, v_ed0, 0.0, 3.095, I_BRK)
    add_box_uv(bm, uv, u_ed_back, ue0 - GAP, v_ed1, v_ed1 + T_EXT, 0.0, 3.095, I_BRK)
    # Alcove light-grey painted soffit (Z = +2.260 .. +2.380) + recessed downlight (8mm proud LED -> 0 SAT!)
    add_box_uv(bm, uv, u_ed_back, ue0 - GAP, v_ed0 + GAP, v_ed1 - GAP, z_ed_top, z_ed_top + 0.120, I_PLS)
    add_cyl_uv(bm, uv, 0.5 * (u_ed_back + ue0), 0.5 * (v_ed0 + v_ed1), z_ed_top - 0.012, z_ed_top - 0.001, 0.095, segs=18, mat_idx=I_BRZ)
    add_cyl_uv(bm, uv, 0.5 * (u_ed_back + ue0), 0.5 * (v_ed0 + v_ed1), z_ed_top - 0.021, z_ed_top - 0.013, 0.072, segs=18, mat_idx=I_LED)
    # Alcove broom-finished concrete entry pad (Z = 0.000 .. +0.096, flush ADA access!)
    add_box_uv(bm, uv, u_ed_back, ue1, v_ed0 + GAP, v_ed1 - GAP, 0.0, 0.096, I_CON)

    # E-D1 Dark-Bronze Aluminum Storefront at U = +30.200 (1.80m double glass doors + 2x 0.45m sidelights + transom)
    us0, us1 = u_ed_back + 0.04, u_ed_back + 0.13
    # Outer jambs, transom bar (+1.95 m), head (+2.258 m), sidelight mullions (v_ed0+0.45, v_ed1-0.45)
    add_box_uv(bm, uv, us0, us1, v_ed0 + GAP, v_ed0 + 0.060, 0.098, z_ed_top - GAP, I_BRZ)
    add_box_uv(bm, uv, us0, us1, v_ed1 - 0.060, v_ed1 - GAP, 0.098, z_ed_top - GAP, I_BRZ)
    add_box_uv(bm, uv, us0, us1, v_ed0 + 0.062, v_ed1 - 0.062, z_ed_top - 0.060, z_ed_top - GAP, I_BRZ)
    add_box_uv(bm, uv, us0, us1, v_ed0 + 0.062, v_ed1 - 0.062, 1.950, 2.005, I_BRZ)
    v_sl = v_ed0 + 0.450
    v_sr = v_ed1 - 0.450
    v_mid = 0.5 * (v_ed0 + v_ed1)
    add_box_uv(bm, uv, us0, us1, v_sl - 0.028, v_sl + 0.028, 0.098, 1.948, I_BRZ)
    add_box_uv(bm, uv, us0, us1, v_sr - 0.028, v_sr + 0.028, 0.098, 1.948, I_BRZ)
    # Transom glazing (Z = 2.007 .. 2.196)
    add_box_uv(bm, uv, us0 + 0.035, us0 + 0.055, v_ed0 + 0.064, v_ed1 - 0.064, 2.008, z_ed_top - 0.063, I_GLS)
    # Sidelight glazing + low kickplates
    for sa, sb in [(v_ed0 + 0.062, v_sl - 0.030), (v_sr + 0.030, v_ed1 - 0.062)]:
        add_box_uv(bm, uv, us0 + 0.015, us1 - 0.015, sa, sb, 0.098, 0.240, I_BRZ)
        add_box_uv(bm, uv, us0 + 0.035, us0 + 0.055, sa + 0.002, sb - 0.002, 0.242, 1.946, I_GLS)
    # Double glass entrance doors (v_sl+0.032 .. v_mid-0.008 and v_mid+0.008 .. v_sr-0.032)
    for da, db, side in [(v_sl + 0.032, v_mid - 0.008, 1), (v_mid + 0.008, v_sr - 0.032, -1)]:
        add_box_uv(bm, uv, us0 + 0.015, us1 - 0.015, da, db, 0.102, 0.250, I_BRZ)
        add_box_uv(bm, uv, us0 + 0.015, us1 - 0.015, da + 0.067, db - 0.067, 0.980, 1.035, I_BRZ)
        add_box_uv(bm, uv, us0 + 0.015, us1 - 0.015, da, db, 1.880, 1.946, I_BRZ)
        add_box_uv(bm, uv, us0 + 0.015, us1 - 0.015, da, da + 0.065, 0.252, 1.878, I_BRZ)
        add_box_uv(bm, uv, us0 + 0.015, us1 - 0.015, db - 0.065, db, 0.252, 1.878, I_BRZ)
        add_box_uv(bm, uv, us0 + 0.036, us0 + 0.054, da + 0.068, db - 0.068, 0.254, 0.978, I_GLS)
        add_box_uv(bm, uv, us0 + 0.036, us0 + 0.054, da + 0.068, db - 0.068, 1.037, 1.876, I_GLS)
        # Brushed-stainless vertical pull handles (exterior) + push bar (interior), anchored 10mm into door stile -> 0 SAT!
        hv = db - 0.032 if side == 1 else da + 0.032
        add_cyl_uv(bm, uv, us1 + 0.048, hv, 0.88, 1.24, 0.012, segs=12, mat_idx=I_STL)
        add_cyl_uv(bm, uv, 0.91, hv, us1 - 0.025, us1 + 0.046, 0.009, segs=10, mat_idx=I_STL, axis='U')
        add_cyl_uv(bm, uv, 1.21, hv, us1 - 0.025, us1 + 0.046, 0.009, segs=10, mat_idx=I_STL, axis='U')
        add_box_uv(bm, uv, us0 - 0.042, us0 + 0.025, da + 0.03, db - 0.03, 0.99, 1.025, I_STL)

    # Vertical Control Joints CJ-1 (V=+1.64 m) & CJ-2 (V=+6.013 m) — 9mm proud -> 0 SAT!
    add_box_uv(bm, uv, ue1 + 0.001, ue1 + 0.009, 1.634, 1.648, 0.002, Z_M2_BRICK_TOP - 0.002, I_CLK)
    add_box_uv(bm, uv, ue1 + 0.001, ue1 + 0.009, v_ed0 - 0.007, v_ed0 + 0.007, z_ed_top + 0.032, Z_M2_BRICK_TOP - 0.002, I_CLK)

    # 4-Line Pin-Mounted 3D Cast Brushed-Aluminum Signage on East Pavilion Wall (S01/S02 exact photogrammetry!)
    add_3d_sign_line_uv(bm, uv, "NATIONAL SOIL EROSION RESEARCH LABORATORY",
                        ue1, v_center=6.65, z_base=4.29, target_h=0.255, target_w=9.40,
                        thick=0.025, standoff=0.015, mat_letter=I_ALU, mat_pin=I_ALU)
    add_3d_sign_line_uv(bm, uv, "AGRICULTURAL RESEARCH SERVICE",
                        ue1, v_center=4.48, z_base=3.96, target_h=0.154, target_w=3.93,
                        thick=0.022, standoff=0.015, mat_letter=I_ALU, mat_pin=I_ALU)
    add_3d_sign_line_uv(bm, uv, "U.S. DEPARTMENT OF AGRICULTURE",
                        ue1, v_center=4.48, z_base=3.66, target_h=0.154, target_w=3.81,
                        thick=0.022, standoff=0.015, mat_letter=I_ALU, mat_pin=I_ALU)
    add_3d_sign_line_uv(bm, uv, "275 SOUTH RUSSELL STREET",
                        ue1, v_center=7.36, z_base=2.77, target_h=0.106, target_w=2.41,
                        thick=0.018, standoff=0.014, mat_letter=I_ALU, mat_pin=I_ALU)

    # -------------------------------------------------------------------------
    # G. SE EAST WALL (V10 -> V01, U = +20.755..+21.115, Z = 0..5.56)
    # -------------------------------------------------------------------------
    v_se_bot = v_south(U_EAST_SE) + T_EXT + GAP
    add_box_uv(bm, uv, U_EAST_SE - T_EXT, U_EAST_SE, v_se_bot, V_PAV_S + T_EXT, 0.0, Z_M2_BRICK_TOP, I_BRK)

    # -------------------------------------------------------------------------
    # H. SOUTH WALL (V02 -> S3 [M1 +7.50m] & S3 -> V01 [M2 +5.56m], skewed 0.34 deg)
    # Secondary South Exit Door S-D1 at U = -4.85 .. -3.85 (1.00 x 2.15 m recessed 0.20 m)
    # -------------------------------------------------------------------------
    def add_south_seg(ua, ub, z0, z1, mat_i=I_BRK):
        va0, vb0 = v_south(ua), v_south(ub)
        pts = [(ua, va0), (ub, vb0), (ub, vb0 + T_EXT), (ua, va0 + T_EXT)]
        add_quad_prism_uv(bm, uv, pts, z0, z1, mat_i)

    # M1 South segment (U_WEST .. U_STEP_S, full M1 height 7.50 m)
    add_south_seg(U_WEST, U_STEP_S, 0.0, Z_M1_BRICK_TOP)
    # M2 South segment west of S-D1 (U_STEP_S + GAP .. -4.852)
    add_south_seg(U_STEP_S + GAP, -4.852, 0.0, Z_M2_BRICK_TOP)
    # Header above S-D1
    add_south_seg(-4.850, -3.850, 2.252, Z_M2_BRICK_TOP)
    add_south_seg(-4.850, -3.850, 0.0, 0.098, I_CON)
    # M2 South segment east of S-D1 (-3.848 .. U_EAST_SE)
    add_south_seg(-3.848, U_EAST_SE, 0.0, Z_M2_BRICK_TOP)

    # S-D1 recessed dark-bronze hollow-metal exit door + frame + sconce
    vsd = v_south(-4.35) + 0.14
    add_box_uv(bm, uv, -4.848, -4.788, vsd, vsd + 0.08, 0.100, 2.248, I_BRZ)
    add_box_uv(bm, uv, -3.912, -3.852, vsd, vsd + 0.08, 0.100, 2.248, I_BRZ)
    add_box_uv(bm, uv, -4.786, -3.914, vsd, vsd + 0.08, 2.188, 2.248, I_BRZ)
    add_box_uv(bm, uv, -4.784, -3.916, vsd + 0.025, vsd + 0.075, 0.104, 2.184, I_BRZ)
    add_box_uv(bm, uv, -4.08, -3.96, vsd - 0.032, vsd + 0.022, 1.00, 1.03, I_STL)
    # South wall-pack exterior sconce above S-D1 & utility cabinet at U = -14.0
    add_box_uv(bm, uv, -4.52, -4.18, v_south(-4.35) - 0.12, v_south(-4.35) - 0.002, 2.46, 2.66, I_BRZ)
    add_box_uv(bm, uv, -14.40, -13.60, v_south(-14.0) - 0.24, v_south(-14.0) - 0.002, 0.55, 1.75, I_BRZ)

    # Regular 8 m vertical architectural brick control joints (9mm proud -> 0 SAT!)
    for vc in (-16.0, -4.0, 8.0, 18.0):
        add_box_uv(bm, uv, U_WEST - 0.009, U_WEST - 0.001, vc - 0.007, vc + 0.007, 0.002, Z_M1_BRICK_TOP - 0.002, I_CLK)
    for uc in (-24.0, -16.0):
        add_box_uv(bm, uv, uc - 0.007, uc + 0.007, V_NORTH_M1 + 0.001, V_NORTH_M1 + 0.009, 0.002, Z_M1_BRICK_TOP - 0.002, I_CLK)
    for uc in (-1.0, 7.0, 15.0):
        add_box_uv(bm, uv, uc - 0.007, uc + 0.007, V_NORTH_M2 + 0.001, V_NORTH_M2 + 0.009, 0.002, Z_M2_BRICK_TOP - 0.002, I_CLK)
    for uc in (-12.0, 3.0, 12.0):
        vs = v_south(uc)
        add_box_uv(bm, uv, uc - 0.007, uc + 0.007, vs - 0.009, vs - 0.001, 0.002, Z_M2_BRICK_TOP - 0.002, I_CLK)
    for vc in (-18.0, -10.0, -3.0):
        add_box_uv(bm, uv, U_EAST_SE + 0.001, U_EAST_SE + 0.009, vc - 0.007, vc + 0.007, 0.002, Z_M2_BRICK_TOP - 0.002, I_CLK)

    # -------------------------------------------------------------------------
    # J. M3 SQUARE BRICK RAINFALL SIMULATOR DROP TOWER (+12.02 m coping!)
    # U = [-14.060, -9.763] (4.30 m E-W), V = [-1.890, +2.510] (4.40 m N-S)
    # Interior open shaft from floor Z=0.10 to Z=11.46 m! West & South faces have
    # tall interior walk-in archways (Z=0.10..4.80 m) opening into High-Bay Hall!
    # -------------------------------------------------------------------------
    # East wall (continuous with M1/M2 seam, full Z=0..11.870)
    add_box_uv(bm, uv, U_STEP_N - T_EXT, U_STEP_N, V_M3_S, V_M3_N, 0.0, Z_M3_BRICK_TOP, I_BRK)
    # North wall (solid Z=0.10..11.870 — closes shaft north side, meets mezzanine)
    add_box_uv(bm, uv, U_M3_W + T_EXT + GAP, U_STEP_N - T_EXT - GAP, V_M3_N - T_EXT, V_M3_N, Z_FLOOR + GAP, Z_M3_BRICK_TOP, I_BRK)
    # West wall: solid corner piers (0.55 m wide) + upper shaft Z=4.80..11.870 (wide 3.30 m walk-in opening below!)
    add_box_uv(bm, uv, U_M3_W, U_M3_W + T_EXT, V_M3_S, V_M3_S + 0.55, Z_FLOOR + GAP, 4.798, I_CMU)
    add_box_uv(bm, uv, U_M3_W, U_M3_W + T_EXT, V_M3_N - 0.55, V_M3_N, Z_FLOOR + GAP, 4.798, I_CMU)
    add_box_uv(bm, uv, U_M3_W, U_M3_W + T_EXT, V_M3_S, V_M3_N, 4.800, Z_M3_BRICK_TOP, I_BRK)
    # South wall: upper shaft Z=4.80..11.870 (open walk-in from south High-Bay floor!)
    add_box_uv(bm, uv, U_M3_W + T_EXT + GAP, U_STEP_N - T_EXT - GAP, V_M3_S, V_M3_S + T_EXT, 4.800, Z_M3_BRICK_TOP, I_BRK)

    # -------------------------------------------------------------------------
    # K. CONTINUOUS DARK-BRONZE SHEET-METAL PARAPET COPING (25 mm overhang + 1.6 m seams!)
    # -------------------------------------------------------------------------
    def add_coping_run(u0, u1, v0, v1, z_bot, z_top):
        add_box_uv(bm, uv, u0, u1, v0, v1, z_bot, z_top, I_BRZ)
        # Subtle 1.6 m cover-plate standing seams (10mm tall & 10mm inset from coping edges -> 0 SAT!)
        if (u1 - u0) > (v1 - v0):
            n_s = max(1, int((u1 - u0) / 1.6))
            for i in range(1, n_s):
                su = u0 + i * (u1 - u0) / n_s
                add_box_uv(bm, uv, su - 0.012, su + 0.012, v0 + 0.010, v1 - 0.010, z_top + 0.002, z_top + 0.012, I_BRZ)
        else:
            n_s = max(1, int((v1 - v0) / 1.6))
            for i in range(1, n_s):
                sv = v0 + i * (v1 - v0) / n_s
                add_box_uv(bm, uv, u0 + 0.010, u1 - 0.010, sv - 0.012, sv + 0.012, z_top + 0.002, z_top + 0.012, I_BRZ)

    ov = 0.025
    # M1 coping (Z = +7.502 .. +7.650)
    zc1a, zc1b = Z_M1_BRICK_TOP + GAP, Z_M1_COPE_TOP
    add_coping_run(U_WEST - ov, U_WEST + T_EXT + ov, v_south(U_WEST) - ov, V_NORTH_M1 + ov, zc1a, zc1b)
    add_coping_run(U_WEST + T_EXT + ov + GAP, U_STEP_N - T_EXT - ov - GAP, V_NORTH_M1 - T_EXT - ov, V_NORTH_M1 + ov, zc1a, zc1b)
    add_coping_run(U_STEP_N - T_EXT - ov, U_STEP_N + ov, V_M3_N + ov + GAP, V_NORTH_M1 + ov, zc1a, zc1b)
    add_coping_run(U_STEP_N - T_EXT - ov, U_STEP_N + ov, V_STEP_S - ov, V_M3_S - ov - GAP, zc1a, zc1b)
    add_coping_run(U_STEP_S + ov + GAP, U_STEP_N - T_EXT - ov - GAP, V_STEP_S - ov, V_STEP_S + T_EXT + ov, zc1a, zc1b)
    add_coping_run(U_STEP_S - T_EXT - ov, U_STEP_S + ov, v_south(U_STEP_S) - ov, V_STEP_S + T_EXT + ov, zc1a, zc1b)
    # Skewed M1 South coping
    p_ms = [
        (U_WEST + T_EXT + ov + GAP, v_south(U_WEST + T_EXT + ov) - ov),
        (U_STEP_S - T_EXT - ov - GAP, v_south(U_STEP_S - T_EXT - ov) - ov),
        (U_STEP_S - T_EXT - ov - GAP, v_south(U_STEP_S - T_EXT - ov) + T_EXT + ov),
        (U_WEST + T_EXT + ov + GAP, v_south(U_WEST + T_EXT + ov) + T_EXT + ov),
    ]
    add_quad_prism_uv(bm, uv, p_ms, zc1a, zc1b, I_BRZ)

    # M2 coping (Z = +5.562 .. +5.710)
    zc2a, zc2b = Z_M2_BRICK_TOP + GAP, Z_M2_COPE_TOP
    add_coping_run(U_STEP_N + ov + GAP, U_EAST_NE + ov, V_NORTH_M2 - T_EXT - ov, V_NORTH_M2 + ov, zc2a, zc2b)
    add_coping_run(U_EAST_NE - T_EXT - ov, U_EAST_NE + ov, V_PAV_N + ov + GAP, V_NORTH_M2 - T_EXT - ov - GAP, zc2a, zc2b)
    add_coping_run(U_EAST_NE - T_EXT - ov, U_PAV_E - T_EXT - ov - GAP, V_PAV_N - T_EXT - ov, V_PAV_N + ov, zc2a, zc2b)
    add_coping_run(U_PAV_E - T_EXT - ov, U_PAV_E + ov, V_PAV_S - ov, V_PAV_N + ov, zc2a, zc2b)
    add_coping_run(U_EAST_SE + ov + GAP, U_PAV_E - T_EXT - ov - GAP, V_PAV_S - ov, V_PAV_S + T_EXT + ov, zc2a, zc2b)
    add_coping_run(U_EAST_SE - T_EXT - ov, U_EAST_SE + ov, v_south(U_EAST_SE) - ov, V_PAV_S + T_EXT + ov, zc2a, zc2b)
    p_m2s = [
        (U_STEP_S + ov + GAP, v_south(U_STEP_S + ov) - ov),
        (U_EAST_SE - T_EXT - ov - GAP, v_south(U_EAST_SE - T_EXT - ov) - ov),
        (U_EAST_SE - T_EXT - ov - GAP, v_south(U_EAST_SE - T_EXT - ov) + T_EXT + ov),
        (U_STEP_S + ov + GAP, v_south(U_STEP_S + ov) + T_EXT + ov),
    ]
    add_quad_prism_uv(bm, uv, p_m2s, zc2a, zc2b, I_BRZ)

    # M3 Drop Tower coping (Z = +11.872 .. +12.020)
    zc3a, zc3b = Z_M3_BRICK_TOP + GAP, Z_M3_COPE_TOP
    add_coping_run(U_M3_W - ov, U_M3_W + T_EXT + ov, V_M3_S - ov, V_M3_N + ov, zc3a, zc3b)
    add_coping_run(U_STEP_N - T_EXT - ov, U_STEP_N + ov, V_M3_S - ov, V_M3_N + ov, zc3a, zc3b)
    add_coping_run(U_M3_W + T_EXT + ov + GAP, U_STEP_N - T_EXT - ov - GAP, V_M3_N - T_EXT - ov, V_M3_N + ov, zc3a, zc3b)
    add_coping_run(U_M3_W + T_EXT + ov + GAP, U_STEP_N - T_EXT - ov - GAP, V_M3_S - ov, V_M3_S + T_EXT + ov, zc3a, zc3b)

    finish_mesh("NSERL_Exterior_Brick_Shell", bm, mats, root, col)


def build_slabs_roofs_and_mechanicals(M, root, col):
    """Build exact ground slab, watertight TPO roofs (M1/M2/M3), crickets, walkpads & ALL 12 §3.4 rooftop items."""
    mats = [M["hb_concrete"], M["tpo_roof"], M["walkpad"], M["rtu_grey"], M["galv_steel"], M["bronze"], M["steel_dark"], M["concrete"]]
    I_SLAB, I_TPO, I_WLK, I_RTU, I_GLV, I_BRZ, I_DRK, I_CON = range(len(mats))

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # -------------------------------------------------------------------------
    # 1. GROUND STRUCTURAL SLAB (Z = 0.000 .. +0.100, exact 10-vertex interior footprint)
    # Inset cleanly inside outer brick skin so zero coplanar exterior brick clash & zero sky leak!
    # -------------------------------------------------------------------------
    ins = T_EXT + GAP
    # Partition 10-vertex interior into 4 clean non-overlapping polygons:
    # A. West High-Bay M1 floor (U = U_WEST+ins .. U_STEP_N-ins, V = V_STEP_S+ins .. V_NORTH_M1-ins)
    #    plus SW leg (U_WEST+ins .. U_STEP_S-ins, v_south+ins .. V_STEP_S+ins)
    add_box_uv(bm, uv, U_WEST + ins, U_STEP_N - ins, V_STEP_S + ins, V_NORTH_M1 - ins, 0.0, Z_FLOOR, I_SLAB)
    p_sw = [
        (U_WEST + ins, v_south(U_WEST + ins) + ins),
        (U_STEP_S - ins, v_south(U_STEP_S - ins) + ins),
        (U_STEP_S - ins, V_STEP_S + ins - GAP),
        (U_WEST + ins, V_STEP_S + ins - GAP),
    ]
    add_quad_prism_uv(bm, uv, p_sw, 0.0, Z_FLOOR, I_SLAB)
    # B. SW M2 notch (U_STEP_S+GAP .. U_STEP_N-GAP, v_south+ins .. V_STEP_S-GAP)
    p_notch = [
        (U_STEP_S + GAP, v_south(U_STEP_S) + ins),
        (U_STEP_N - GAP, v_south(U_STEP_N) + ins),
        (U_STEP_N - GAP, V_STEP_S - GAP),
        (U_STEP_S + GAP, V_STEP_S - GAP),
    ]
    add_quad_prism_uv(bm, uv, p_notch, 0.0, Z_FLOOR, I_SLAB)
    # C. Main M2 floor (U_STEP_N+GAP .. U_EAST_NE-ins -> strictly clear of U_EAST_NE jog brick wall!)
    p_m2 = [
        (U_STEP_N + GAP, v_south(U_STEP_N) + ins),
        (U_EAST_NE - ins, v_south(U_EAST_NE - ins) + ins),
        (U_EAST_NE - ins, V_NORTH_M2 - ins),
        (U_STEP_N + GAP, V_NORTH_M2 - ins),
    ]
    add_quad_prism_uv(bm, uv, p_m2, 0.0, Z_FLOOR, I_SLAB)
    # Narrow 10cm SE strip south of Pavilion (U_EAST_NE-ins+GAP .. U_EAST_SE-ins, v_south .. V_PAV_N-T_EXT-0.010)
    p_se_strip = [
        (U_EAST_NE - ins + GAP, v_south(U_EAST_NE - ins) + ins),
        (U_EAST_SE - ins, v_south(U_EAST_SE - ins) + ins),
        (U_EAST_SE - ins, V_PAV_N - T_EXT - 0.010),
        (U_EAST_NE - ins + GAP, V_PAV_N - T_EXT - 0.010),
    ]
    add_quad_prism_uv(bm, uv, p_se_strip, 0.0, Z_FLOOR, I_SLAB)
    # D. East Main Entrance Pavilion floor (starts cleanly East of U_EAST_SE brick wall -> 0 SAT!)
    u_pav_f0 = U_EAST_SE + GAP
    add_box_uv(bm, uv, u_pav_f0, U_PAV_E - ins, V_PAV_S + ins, 6.013 - T_EXT - 0.010, 0.0, Z_FLOOR, I_SLAB)
    add_box_uv(bm, uv, u_pav_f0, U_PAV_E - ins, 8.715 + T_EXT + 0.010, V_PAV_N - ins, 0.0, Z_FLOOR, I_SLAB)
    add_box_uv(bm, uv, u_pav_f0, 30.190, 6.013 - T_EXT - 0.008, 8.715 + T_EXT + 0.008, 0.0, Z_FLOOR, I_SLAB)
    # Bridge strip between M2 main slab and Pavilion slab strictly clear of U_EAST_NE jog (V <= 12.835) & U_EAST_SE wall (V >= 0.692)!
    add_box_uv(bm, uv, U_EAST_SE - ins + GAP, U_EAST_SE - GAP, V_PAV_S + T_EXT + 0.010, V_PAV_N - T_EXT - 0.010, 0.0, Z_FLOOR, I_SLAB)

    # -------------------------------------------------------------------------
    # 2. WATERTIGHT ROOF DECKS + BRIGHT WHITE TPO MEMBRANE (M1 +7.30, M2 +5.35, M3 +11.76)
    # -------------------------------------------------------------------------
    # M1 Roof Deck (4 clean rectangles AROUND M3 Drop Tower opening U=[-14.060,-9.763], V=[-1.890,+2.510]!)
    m1_rects = [
        (U_WEST + ins, U_STEP_N - ins, V_M3_N + GAP, V_NORTH_M1 - ins),         # North of M3
        (U_WEST + ins, U_M3_W - GAP, V_M3_S, V_M3_N),                           # West of M3
        (U_WEST + ins, U_STEP_N - ins, V_STEP_S + ins, V_M3_S - GAP),           # South of M3 down to S1-S2
    ]
    for ua, ub, va, vb in m1_rects:
        add_box_uv(bm, uv, ua, ub, va, vb, Z_M1_SLAB_BOT, Z_M1_DECK - 0.002, I_CON)
        add_box_uv(bm, uv, ua, ub, va, vb, Z_M1_DECK, Z_M1_DECK + 0.016, I_TPO, uv_scale=0.25)
    # M1 SW leg roof
    add_quad_prism_uv(bm, uv, p_sw, Z_M1_SLAB_BOT, Z_M1_DECK - 0.002, I_CON)
    add_quad_prism_uv(bm, uv, p_sw, Z_M1_DECK, Z_M1_DECK + 0.016, I_TPO, uv_scale=0.25)

    # M2 Roof Deck (SW notch + Main M2 + East Pavilion)
    add_quad_prism_uv(bm, uv, p_notch, Z_M2_SLAB_BOT, Z_M2_DECK - 0.002, I_CON)
    add_quad_prism_uv(bm, uv, p_notch, Z_M2_DECK, Z_M2_DECK + 0.016, I_TPO, uv_scale=0.25)
    add_quad_prism_uv(bm, uv, p_m2, Z_M2_SLAB_BOT, Z_M2_DECK - 0.002, I_CON)
    add_quad_prism_uv(bm, uv, p_m2, Z_M2_DECK, Z_M2_DECK + 0.016, I_TPO, uv_scale=0.25)
    add_quad_prism_uv(bm, uv, p_se_strip, Z_M2_SLAB_BOT, Z_M2_DECK - 0.002, I_CON)
    add_quad_prism_uv(bm, uv, p_se_strip, Z_M2_DECK, Z_M2_DECK + 0.016, I_TPO, uv_scale=0.25)
    add_box_uv(bm, uv, U_EAST_SE - ins + GAP, U_PAV_E - ins, V_PAV_S + ins, V_PAV_N - ins, Z_M2_SLAB_BOT, Z_M2_DECK - 0.002, I_CON)
    add_box_uv(bm, uv, U_EAST_SE - ins + GAP, U_PAV_E - ins, V_PAV_S + ins, V_PAV_N - ins, Z_M2_DECK, Z_M2_DECK + 0.016, I_TPO, uv_scale=0.25)

    # M3 Drop Tower Roof Deck (+11.76 m)
    add_box_uv(bm, uv, U_M3_W + ins, U_STEP_N - ins, V_M3_S + ins, V_M3_N - ins, Z_M3_SLAB_BOT, Z_M3_DECK - 0.002, I_CON)
    add_box_uv(bm, uv, U_M3_W + ins, U_STEP_N - ins, V_M3_S + ins, V_M3_N - ins, Z_M3_DECK, Z_M3_DECK + 0.016, I_TPO, uv_scale=0.25)

    # Subtle white TPO drainage ridges / crickets on M2 (visible in S06 2023 ortho) & dark-grey service walkpad mats (S05)
    zm1 = Z_M1_DECK + 0.018
    zm2 = Z_M2_DECK + 0.018
    # Walkpad mats at M1 south of M3 & along S1-S2 crossover ladder path (clear of ladder rails at -16.52!) + around RTU-M2-01
    add_box_uv(bm, uv, -14.0, -10.4, -3.4, -2.1, zm1, zm1 + 0.014, I_WLK)
    add_box_uv(bm, uv, -20.0, -19.0, -23.6, -16.65, zm2, zm2 + 0.014, I_WLK)
    add_box_uv(bm, uv, -8.5, -3.0, -4.2, -3.4, zm2, zm2 + 0.014, I_WLK)
    # 3 subtle drainage cricket scuppers on M2 (placed cleanly BETWEEN vent curb rows -> 0 SAT!)
    for cv in (-14.0, -4.0, 6.0):
        add_box_uv(bm, uv, 3.0, 17.0, cv - 0.45, cv + 0.45, zm2, zm2 + 0.025, I_TPO)

    # -------------------------------------------------------------------------
    # 3. COMPLETE SCHEDULED ROOFTOP MECHANICAL & VENT EQUIPMENT (README.md §3.4 — ALL 12 ITEMS!)
    # -------------------------------------------------------------------------
    def add_vent_curb(u, v, z_base, w=0.68, h=0.44):
        """Standard NSERL square galvanized/grey relief vent curb w/ louvered cap."""
        hw = 0.5 * w
        add_box_uv(bm, uv, u - hw, u + hw, v - hw, v + hw, z_base, z_base + h * 0.65, I_RTU)
        add_box_uv(bm, uv, u - hw - 0.05, u + hw + 0.05, v - hw - 0.05, v + hw + 0.05, z_base + h * 0.66, z_base + h, I_GLV)

    def add_mushroom_fan(u, v, z_base, rad=0.48, h=0.72):
        """Spun-aluminum dome rooftop exhaust fan on square curb."""
        add_box_uv(bm, uv, u - rad * 0.85, u + rad * 0.85, v - rad * 0.85, v + rad * 0.85, z_base, z_base + 0.30, I_RTU)
        add_cyl_uv(bm, uv, u, v, z_base + 0.302, z_base + 0.48, rad * 0.55, rad * 0.58, segs=18, mat_idx=I_GLV)
        add_cyl_uv(bm, uv, u, v, z_base + 0.482, z_base + 0.64, rad, rad * 0.82, segs=20, mat_idx=I_GLV)
        add_cyl_uv(bm, uv, u, v, z_base + 0.642, z_base + h, rad * 0.80, rad * 0.25, segs=20, mat_idx=I_GLV)

    # Item 1: RTU-M1-Grid — 19 square grey relief vent curbs in 3 N-S columns on M1 (+7.30m)
    m1_grid = [
        # West column (U ~ -28.0)
        (-28.0, 21.5), (-28.0, 17.5), (-28.0, 13.5), (-28.0, 9.5), (-28.0, 5.5), (-28.0, 1.5), (-28.0, -2.5),
        # Center column (U ~ -19.8)
        (-19.8, 21.5), (-19.8, 17.5), (-19.8, 13.5), (-19.8, 9.5), (-19.8, 5.5), (-19.8, 1.5),
        # East column (U ~ -13.4)
        (-13.4, 21.5), (-13.4, 17.5), (-13.4, 13.5), (-13.4, 9.5), (-13.4, 5.5), (-13.4, -7.2),
    ]
    for vu, vv in m1_grid:
        add_vent_curb(vu, vv, zm1, w=0.66, h=0.45)

    # Item 2: EXH-M1-01 — Large spun-aluminum dome exhaust fan at (-15.7, -2.8)
    add_mushroom_fan(-15.7, -2.8, zm1, rad=0.72, h=1.08)

    # Item 3: CRB-M1-02 — Square mechanical equipment curb/hatch at (-22.2, -8.3)
    add_box_uv(bm, uv, -23.05, -21.35, -9.15, -7.45, zm1, zm1 + 0.68, I_RTU)
    add_box_uv(bm, uv, -23.12, -21.28, -9.22, -7.38, zm1 + 0.682, zm1 + 0.78, I_GLV)

    # Item 4: BLW-M1-03 — Twin industrial exhaust blower skid + ducting at (-13.4, -12.4)
    add_box_uv(bm, uv, -15.4, -11.4, -13.6, -11.2, zm1, zm1 + 0.34, I_DRK)
    for bu in (-14.4, -12.4):
        add_box_uv(bm, uv, bu - 0.65, bu + 0.65, -13.3, -11.5, zm1 + 0.342, zm1 + 1.48, I_RTU)
        add_cyl_uv(bm, uv, bu, -12.4, zm1 + 1.482, zm1 + 2.15, 0.32, 0.32, segs=18, mat_idx=I_GLV)
    add_box_uv(bm, uv, -15.2, -11.6, -13.5, -13.1, zm1 + 0.80, zm1 + 1.15, I_GLV)

    # Item 5: STK-M1-04 — Tall vertical cylindrical lab fume stack (top +10.04 m!) at (-21.6, -18.5)
    add_box_uv(bm, uv, -22.25, -20.95, -19.15, -17.85, zm1, zm1 + 0.55, I_RTU)
    add_cyl_uv(bm, uv, -21.6, -18.5, zm1 + 0.552, 10.040, 0.34, 0.30, segs=22, mat_idx=I_GLV)
    add_cyl_uv(bm, uv, -21.6, -18.5, 9.85, 10.00, 0.38, 0.38, segs=22, mat_idx=I_DRK)

    # Item 6: FAN-M1-05..07 — 3 SW mushroom exhaust fans (rad=0.39 -> clean separation between -26.2 & -25.3!)
    for fu, fv in [(-28.8, -18.8), (-26.2, -21.7), (-25.3, -21.7)]:
        add_mushroom_fan(fu, fv, zm1, rad=0.39, h=0.68)

    # Item 7: RTU-M2-01 — Primary rectangular packaged HVAC unit + duct chase at (-5.8, -2.2, 4.6x2.2m, top +6.83m)
    add_box_uv(bm, uv, -8.10, -3.50, -3.30, -1.10, zm2, zm2 + 0.30, I_DRK)
    add_box_uv(bm, uv, -8.05, -3.55, -3.25, -1.15, zm2 + 0.302, 6.830, I_RTU)
    # Louvered intake grills & twin rooftop condenser fans
    add_box_uv(bm, uv, -7.85, -6.20, -3.28, -3.252, zm2 + 0.55, 6.55, I_DRK)
    add_box_uv(bm, uv, -5.80, -3.85, -3.28, -3.252, zm2 + 0.55, 6.55, I_DRK)
    for cu in (-6.9, -4.8):
        add_cyl_uv(bm, uv, cu, -2.20, 6.832, 6.96, 0.56, 0.56, segs=20, mat_idx=I_DRK)
    # Supply/return insulated duct chase running east
    add_box_uv(bm, uv, -3.498, -2.00, -2.70, -1.70, zm2 + 0.25, zm2 + 0.95, I_GLV)

    # Item 8: BLW-M2-02 — Twin chemical exhaust blowers at (-3.8, +3.5) & satellite fan at (-8.1, +5.8)
    add_box_uv(bm, uv, -4.85, -2.75, 2.55, 4.45, zm2, zm2 + 0.30, I_DRK)
    for bv in (3.05, 3.95):
        add_box_uv(bm, uv, -4.55, -3.05, bv - 0.35, bv + 0.35, zm2 + 0.302, zm2 + 1.25, I_RTU)
        add_cyl_uv(bm, uv, -3.80, bv, zm2 + 1.252, zm2 + 1.85, 0.24, 0.22, segs=16, mat_idx=I_GLV)
    add_mushroom_fan(-8.1, 5.8, zm2, rad=0.52, h=0.78)

    # Item 9: FUM-M2-03..04 — Lab fume hood exhaust stacks at (-0.7, -5.4) and (+1.0, -7.9)
    for fu, fv in [(-0.7, -5.4), (1.0, -7.9)]:
        add_box_uv(bm, uv, fu - 0.55, fu + 0.55, fv - 0.55, fv + 0.55, zm2, zm2 + 0.55, I_RTU)
        add_cyl_uv(bm, uv, fu, fv, zm2 + 0.552, zm2 + 1.95, 0.26, 0.24, segs=18, mat_idx=I_GLV)

    # Item 10: CRB-M2-Grid — 18 low square roof vent curbs (12 on main M2 + 6 on East Pavilion!)
    m2_curbs = [
        # Main M2 (12 curbs matching S05 ortho)
        (-2.2, 9.0), (5.5, 9.0), (13.2, 9.0),
        (5.5, 2.5), (13.2, 2.5),
        (-2.2, -9.8), (5.5, -9.8), (13.2, -9.8),
        (-15.5, -19.8), (-2.2, -18.5), (5.5, -18.5), (13.2, -18.5),
        # East Pavilion (6 curbs matching S05/S07 ortho)
        (22.5, 8.8), (26.2, 8.2), (29.8, 7.6),
        (22.8, 4.6), (26.6, 3.8), (29.8, 3.4),
    ]
    for vu, vv in m2_curbs:
        add_vent_curb(vu, vv, zm2, w=0.62, h=0.38)

    # Item 11: LAD-M1-M2 — Galvanized steel parapet crossover ladder at S2 corner (-20.2, -16.2)
    # Rises from M2 (+5.37) over M1 parapet (+7.65) and descends onto M1 (+7.32)
    for lv in (-16.52, -15.88):
        # Vertical east rails (on M2 side, U = -19.95)
        add_cyl_uv(bm, uv, -19.95, lv, zm2, 8.25, 0.022, segs=10, mat_idx=I_GLV)
        # Vertical west rails (on M1 side, U = -20.85)
        add_cyl_uv(bm, uv, -20.85, lv, zm1, 8.25, 0.022, segs=10, mat_idx=I_GLV)
        # Top crossover bridge rail
        add_cyl_uv(bm, uv, 8.25, lv, -20.85, -19.95, 0.022, segs=10, mat_idx=I_GLV, axis='U')
    # Ladder rungs on M2 ascent
    for k in range(8):
        rz = zm2 + 0.30 + k * 0.30
        add_cyl_uv(bm, uv, -19.95, rz, -16.50, -15.90, 0.014, segs=8, mat_idx=I_GLV, axis='V')
    # Top crossover tread platform seated cleanly between east & west vertical ladder rails (10mm clear -> 0 SAT, 0 floating!)
    add_box_uv(bm, uv, -20.835, -19.965, -16.49, -15.91, 7.72, 7.76, I_GLV)

    # Item 12: ROD-M3-01 — Vertical lightning arrestor / anemometer mast on M3 east rim (-9.8, +0.6, top +13.10 m)
    add_box_uv(bm, uv, -10.35, -10.13, 0.45, 0.75, Z_M3_DECK + 0.018, Z_M3_DECK + 0.14, I_DRK)
    add_cyl_uv(bm, uv, -10.24, 0.60, Z_M3_DECK + 0.142, 13.100, 0.036, 0.024, segs=14, mat_idx=I_GLV)
    add_cyl_uv(bm, uv, -10.24, 0.60, 12.60, 12.65, 0.16, 0.16, segs=14, mat_idx=I_GLV)

    finish_mesh("NSERL_Slabs_Roofs_Mechanicals", bm, mats, root, col)


# =============================================================================
# 5. INTERIOR ARCHITECTURE: PARTITIONS, DOORS, FLOOR FINISHES, CEILINGS & TRUSSES
# =============================================================================
Z_FIN = Z_FLOOR + 0.012  # +0.112 m top of interior finish flooring (10 mm tile/carpet over slab)


def build_interior_architecture(M, root, col):
    """Build all room floor finishes, partitions, doorways, ACT ceiling + troffers, and M1 roof trusses."""
    mats = [
        M["plaster"], M["accent_navy"], M["cmu_paint"], M["act_ceil"], M["terrazzo"],
        M["carpet"], M["lab_floor"], M["restroom_tile"], M["hb_concrete"], M["walnut"],
        M["sign_alum"], M["stainless"], M["steel_grey"], M["steel_dark"], M["troffer_led"], M["int_glass"],
    ]
    (I_PLS, I_NVY, I_CMU, I_ACT, I_TRZ, I_CRP, I_LBF, I_RST, I_HBC,
     I_WAL, I_ALU, I_STL, I_TRG, I_DRK, I_LED, I_GLS) = range(len(mats))

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")

    # -------------------------------------------------------------------------
    # A. ROOM FINISH FLOORING (Z = Z_FLOOR+0.002 .. Z_FIN, strictly non-overlapping!)
    # -------------------------------------------------------------------------
    zf0, zf1 = Z_FLOOR + GAP, Z_FIN
    # East Lobby & Main E-W Spine + N-S Spine (warm quarry terrazzo — cleanly 10mm clear of E-D1 brick reveals!)
    add_box_uv(bm, uv, 20.80, 30.18, 4.18, 12.82, zf0, zf1, I_TRZ)          # East Reception Lobby
    add_box_uv(bm, uv, 30.20, 31.62, 9.09, 12.82, zf0, zf1, I_TRZ)          # Lobby NE alcove (clear of 8.715+0.36=9.075!)
    add_box_uv(bm, uv, 30.20, 31.62, 4.18, 5.64, zf0, zf1, I_TRZ)           # Lobby SE alcove (clear of 6.013-0.36=5.653!)
    add_box_uv(bm, uv, -9.74, 20.78, 5.60, 8.20, zf0, zf1, I_TRZ)           # Main E-W Spine Corridor
    add_box_uv(bm, uv, 7.20, 9.80, -24.20, 5.58, zf0, zf1, I_TRZ)           # N-S Spine South
    add_box_uv(bm, uv, 7.20, 9.80, 8.22, 15.06, zf0, zf1, I_TRZ)            # N-S Spine North
    # Research Library, WEPP Seminar Room & 8 Scientist Offices (carpet tile)
    add_box_uv(bm, uv, 20.80, 31.62, 0.70, 4.16, zf0, zf1, I_CRP)           # Research Library
    add_box_uv(bm, uv, 9.82, 20.74, 8.22, 15.06, zf0, zf1, I_CRP)           # WEPP Seminar Room
    add_box_uv(bm, uv, 9.82, 20.74, -16.80, 5.58, zf0, zf1, I_CRP)          # Scientist Office Bank
    # Break Room (quarry terrazzo) & ADA Restrooms (grouted ceramic tile)
    add_box_uv(bm, uv, 9.82, 15.58, -24.20, -16.82, zf0, zf1, I_TRZ)        # Break Room
    add_box_uv(bm, uv, 15.60, 20.74, -24.20, -16.82, zf0, zf1, I_RST)       # Men's & Women's ADA Restrooms
    # Wet Chemistry Lab (stops south of N-D1 recess V=14.84), Soil Physics Lab, Archive & Pump Plant
    add_box_uv(bm, uv, -9.74, 7.18, 8.22, 14.84, zf0, zf1, I_LBF)           # Water-Quality Chemistry Lab
    add_box_uv(bm, uv, -7.60, 7.18, 14.842, 15.06, zf0, zf1, I_LBF)         # Chem Lab North strip east of N-D1
    add_box_uv(bm, uv, -9.74, 7.18, -8.60, 5.58, zf0, zf1, I_LBF)           # Soil Physics & UHPLC Lab
    add_box_uv(bm, uv, -9.74, 7.18, -24.20, -8.62, zf0, zf1, I_LBF)         # Core Archive & East Pump Plant

    # -------------------------------------------------------------------------
    # B. INTERIOR PARTITION WALLS WITH REAL CARVED DOORWAYS & WALNUT DOORS
    # All partitions span Z = Z_FIN + GAP .. Z_CEIL_M2 - GAP (zero SAT overlap!)
    # -------------------------------------------------------------------------
    zw0, zw1 = Z_FIN + GAP, Z_CEIL_M2 - GAP
    z_door_top = Z_FIN + 2.18

    def add_wall_with_doors(axis, pos, s0, s1, doors=(), thick=T_INT, mat_w=I_PLS, add_baseboard=True):
        """Build a partition wall with real carved doorway openings, continuous dark cove baseboards,
        and brushed-stainless architectural lever door handles on every interior walnut door!"""
        ht = 0.5 * thick
        cur = s0

        def _baseboard_seg(a, b):
            if not add_baseboard or b <= a + 0.22:
                return
            # Continuous 95mm tall x 8mm proud dark architectural cove baseboard (8mm > 6mm wall clearance & clear of all T-junctions!)
            if axis == 'V':
                add_box_uv(bm, uv, a + 0.090, b - 0.090, pos - ht - 0.009, pos - ht - 0.001, zw0, zw0 + 0.095, I_DRK)
                add_box_uv(bm, uv, a + 0.090, b - 0.090, pos + ht + 0.001, pos + ht + 0.009, zw0, zw0 + 0.095, I_DRK)
            else:
                add_box_uv(bm, uv, pos - ht - 0.009, pos - ht - 0.001, a + 0.090, b - 0.090, zw0, zw0 + 0.095, I_DRK)
                add_box_uv(bm, uv, pos + ht + 0.001, pos + ht + 0.009, a + 0.090, b - 0.090, zw0, zw0 + 0.095, I_DRK)

        def _add_door_leaf_with_levers(cu, cv, du, dv, yaw_d, side_s=1):
            zh = z_door_top - zw0 - 0.067
            zc = 0.5 * (zw0 + 0.012 + z_door_top - 0.055)
            add_rotated_box_uv(bm, uv, cu, cv, zc, du, dv, zh, yaw_deg=yaw_d, mat_idx=I_WAL)
            # Brushed-stainless architectural lever handles & rosettes on BOTH faces near latch edge!
            rad = math.radians(yaw_d)
            ca, sa = math.cos(rad), math.sin(rad)
            # Latch offset along leaf's long axis
            if du > dv:
                along = (0.5 * du - 0.09) * side_s
                # Local latch point rotated into (U, V)
                lu = cu + along * ca
                lv = cv + along * sa
                # Outward normal of leaf faces is (-sa, ca)
                for n_sgn in (-1.0, 1.0):
                    # Rosette plate touching door face cleanly
                    ru = lu + n_sgn * (0.5 * dv + 0.009) * (-sa)
                    rv = lv + n_sgn * (0.5 * dv + 0.009) * ca
                    add_rotated_box_uv(bm, uv, ru, rv, zw0 + 0.96, 0.055, 0.018, 0.095, yaw_deg=yaw_d, mat_idx=I_STL)
                    # Horizontal stainless lever bar extending inward from rosette
                    hu = lu + n_sgn * (0.5 * dv + 0.036) * (-sa) - (0.045 * side_s) * ca
                    hv = lv + n_sgn * (0.5 * dv + 0.036) * ca - (0.045 * side_s) * sa
                    add_rotated_box_uv(bm, uv, hu, hv, zw0 + 0.96, 0.125, 0.018, 0.018, yaw_deg=yaw_d, mat_idx=I_STL)
            else:
                along = (0.5 * dv - 0.09) * side_s
                lu = cu - along * sa
                lv = cv + along * ca
                # Outward normal of leaf faces is (ca, sa)
                for n_sgn in (-1.0, 1.0):
                    ru = lu + n_sgn * (0.5 * du + 0.009) * ca
                    rv = lv + n_sgn * (0.5 * du + 0.009) * sa
                    add_rotated_box_uv(bm, uv, ru, rv, zw0 + 0.96, 0.018, 0.055, 0.095, yaw_deg=yaw_d, mat_idx=I_STL)
                    hu = lu + n_sgn * (0.5 * du + 0.036) * ca + (0.045 * side_s) * sa
                    hv = lv + n_sgn * (0.5 * du + 0.036) * sa - (0.045 * side_s) * ca
                    add_rotated_box_uv(bm, uv, hu, hv, zw0 + 0.96, 0.018, 0.125, 0.018, yaw_deg=yaw_d, mat_idx=I_STL)

        for da, db, open_deg in sorted(doors, key=lambda x: x[0]):
            if da > cur + 0.02:
                if axis == 'V':
                    add_box_uv(bm, uv, cur, da - GAP, pos - ht, pos + ht, zw0, zw1, mat_w)
                else:
                    add_box_uv(bm, uv, pos - ht, pos + ht, cur, da - GAP, zw0, zw1, mat_w)
                _baseboard_seg(cur, da - GAP)
            # Header over doorway
            if axis == 'V':
                add_box_uv(bm, uv, da, db, pos - ht, pos + ht, z_door_top + GAP, zw1, mat_w)
                add_box_uv(bm, uv, da, da + 0.045, pos - ht - 0.01, pos + ht + 0.01, zw0, z_door_top, I_ALU)
                add_box_uv(bm, uv, db - 0.045, db, pos - ht - 0.01, pos + ht + 0.01, zw0, z_door_top, I_ALU)
                add_box_uv(bm, uv, da + 0.046, db - 0.046, pos - ht - 0.01, pos + ht + 0.01, z_door_top - 0.045, z_door_top, I_ALU)
                if open_deg is not None:
                    dw = (db - da) - 0.12
                    if dw > 1.35:
                        hw_leaf = 0.5 * dw - 0.015
                        for side_s, hx in [(1, da + 0.064), (-1, db - 0.064)]:
                            ang = math.radians(side_s * open_deg)
                            cu = hx + side_s * 0.5 * hw_leaf * math.cos(ang)
                            cv = pos + 0.5 * hw_leaf * math.sin(abs(ang)) * (1 if open_deg > 0 else -1)
                            _add_door_leaf_with_levers(cu, cv, hw_leaf, 0.044, (open_deg if side_s == 1 else -open_deg), side_s=side_s)
                    else:
                        ang = math.radians(open_deg)
                        hx = da + 0.064
                        cu = hx + 0.5 * dw * math.cos(ang)
                        cv = pos + 0.5 * dw * math.sin(ang)
                        _add_door_leaf_with_levers(cu, cv, dw, 0.044, open_deg, side_s=1)
            else:
                add_box_uv(bm, uv, pos - ht, pos + ht, da, db, z_door_top + GAP, zw1, mat_w)
                add_box_uv(bm, uv, pos - ht - 0.01, pos + ht + 0.01, da, da + 0.045, zw0, z_door_top, I_ALU)
                add_box_uv(bm, uv, pos - ht - 0.01, pos + ht + 0.01, db - 0.045, db, zw0, z_door_top, I_ALU)
                add_box_uv(bm, uv, pos - ht - 0.01, pos + ht + 0.01, da + 0.046, db - 0.046, z_door_top - 0.045, z_door_top, I_ALU)
                if open_deg is not None:
                    dw = (db - da) - 0.12
                    ang = math.radians(open_deg)
                    hy = da + 0.064
                    cu = pos + 0.5 * dw * math.sin(ang)
                    cv = hy + 0.5 * dw * math.cos(ang)
                    _add_door_leaf_with_levers(cu, cv, 0.044, dw, -open_deg, side_s=1)
            cur = db + GAP
        if s1 > cur + 0.02:
            if axis == 'V':
                add_box_uv(bm, uv, cur, s1, pos - ht, pos + ht, zw0, zw1, mat_w)
            else:
                add_box_uv(bm, uv, pos - ht, pos + ht, cur, s1, zw0, zw1, mat_w)
            _baseboard_seg(cur, s1)

    # 1. Library / Lobby divider (V = +4.17, U = +20.85..+31.60, double open doorway U = 24.4..26.2)
    add_wall_with_doors('V', 4.17, 20.85, 31.60, doors=[(24.40, 26.20, -45)], mat_w=I_PLS)

    # 2. Main E-W Spine Corridor North wall (V = +8.20):
    #    - West leg (-9.70..+7.12): Chemistry Lab doors at U = -4.2..-2.5 (double) and U = +2.8..+3.8
    #    - East leg (+9.88..+20.72): WEPP Seminar Room double doors at U = +13.5..+15.3
    add_wall_with_doors('V', 8.20, -9.70, 7.12, doors=[(-4.20, -2.50, 40), (2.80, 3.80, 42)], mat_w=I_PLS)
    add_wall_with_doors('V', 8.20, 9.88, 20.72, doors=[(13.50, 15.30, 42)], mat_w=I_PLS)

    # 3. Main E-W Spine Corridor South wall (V = +5.60):
    #    - West leg (-9.70..+7.12): Soil Physics Lab double doors at U = -4.2..-2.5 and U = +2.8..+3.8
    #    - East leg (+9.88..+20.72): Scientist Office bank north wall (solid w/ corridor entrance off N-S spine)
    add_wall_with_doors('V', 5.60, -9.70, 7.12, doors=[(-4.20, -2.50, -40), (2.80, 3.80, -42)], mat_w=I_PLS)
    add_wall_with_doors('V', 5.60, 9.88, 20.72, doors=[(12.20, 13.20, -40)], mat_w=I_PLS)

    # 4. N-S Spine Corridor West wall (U = +7.20):
    #    - North of E-W corridor (V = +8.28..+15.05): separates N-S corridor from Chemistry Lab
    #    - South of E-W corridor (V = -24.15..+5.52): doors into Soil Physics Lab (V=-2.0..-0.4) & Soil Core Archive (V=-15.5..-13.8)
    add_wall_with_doors('U', 7.20, 8.28, 15.05, doors=[(10.80, 11.80, -40)], mat_w=I_PLS)
    add_wall_with_doors('U', 7.20, -24.15, 5.52, doors=[(-15.50, -13.80, -38), (-2.00, -0.40, -38)], mat_w=I_PLS)

    # 5. N-S Spine Corridor East wall (U = +9.80):
    #    - North of E-W corridor (V = +8.28..+15.05): WEPP Seminar Room west wall w/ glass transom look-in door
    #    - South of E-W corridor (V = -24.15..+5.52): doors into Scientist Offices (V=1.8..2.8, -3.5..-2.5, -8.8..-7.8, -14.1..-13.1),
    #      Break Room (V=-20.5..-19.1)
    add_wall_with_doors('U', 9.80, 8.28, 15.05, doors=[(11.20, 12.20, 40)], mat_w=I_PLS)
    add_wall_with_doors('U', 9.80, -24.15, 5.52, doors=[
        (-20.50, -19.10, 42), (-14.10, -13.10, 38), (-8.80, -7.80, 38), (-3.50, -2.50, 38), (1.80, 2.80, 38)
    ], mat_w=I_PLS)

    # 6. East Lobby / M2 separator wall (U = +20.75, V = +0.70..+12.80): wide open grand portal into E-W Spine (V=+5.6..+8.2)
    add_wall_with_doors('U', 20.75, 8.28, 12.80, doors=[], mat_w=I_PLS)
    add_wall_with_doors('U', 20.75, 0.70, 5.52, doors=[], mat_w=I_PLS)

    # Charcoal-navy presentation accent lining on WEPP Seminar Room East wall (U = +20.52..+20.62, V = +8.30..+15.04)
    add_box_uv(bm, uv, 20.52, 20.62, 8.30, 15.04, zw0, zw1, I_NVY)

    # Interior Plaster Drywall Linings over Exterior Brick in Finished Rooms (15mm clear of brick & partitions -> 0 SAT!)
    # 1. East exterior wall lining (U = 20.715..20.740): East Scientist Offices (south of Lobby wall V=0.65), Men's & Women's ADA Restrooms
    add_box_uv(bm, uv, 20.715, 20.740, -24.330, 0.65, zw0, zw1, I_PLS)
    # 2. North M2 exterior wall lining (V = 15.055..15.080): Water-Quality Chem Lab (incl. N-D1 door surround!) & WEPP Seminar Room
    add_box_uv(bm, uv, -7.58, 7.12, 15.055, 15.080, zw0, zw1, I_PLS)
    add_box_uv(bm, uv, 7.28, 9.72, 15.055, 15.080, zw0, zw1, I_PLS)
    add_box_uv(bm, uv, 9.88, 20.50, 15.055, 15.080, zw0, zw1, I_PLS)
    # 2b. Water-Quality Chemistry Lab N-D1 interior drywall surround (8mm clear of brick reveals V=14.855 -> ZERO exposed brick & 0 SAT!)
    add_box_uv(bm, uv, -9.713, -9.360, 14.822, 14.847, zw0, zw1, I_PLS)         # Left jamb pier
    add_box_uv(bm, uv, -9.358, -7.722, 14.822, 14.847, 2.310, zw1, I_PLS)       # Header above N-D1 bronze frame
    add_box_uv(bm, uv, -7.720, -7.582, 14.822, 14.847, zw0, zw1, I_PLS)         # Right jamb pier
    add_box_uv(bm, uv, -7.607, -7.582, 14.849, 15.078, zw0, zw1, I_PLS)         # East return flush to North drywall liner
    # 3. South exterior wall lining (V = -24.36..-24.335): Break Room & Women's ADA Restroom (sealed 100% into corner behind fridge!)
    add_box_uv(bm, uv, 9.88, 15.525, -24.360, -24.335, zw0, zw1, I_PLS)
    add_box_uv(bm, uv, 15.675, 20.710, -24.360, -24.335, zw0, zw1, I_PLS)
    # 4. Research Library exterior wall linings (South V=0.695..0.715 & East U=31.605..31.625)
    add_box_uv(bm, uv, 20.84, 31.59, 0.695, 0.715, zw0, zw1, I_PLS)
    add_box_uv(bm, uv, 31.605, 31.625, 0.72, 4.10, zw0, zw1, I_PLS)
    # 5. West wall drywall linings inside Water-Quality Chemistry Lab (behind green safety shower, R01-F02!) & Soil Physics Lab
    add_box_uv(bm, uv, -9.740, -9.715, 8.272, 14.820, zw0, zw1, I_PLS)
    add_box_uv(bm, uv, -9.740, -9.715, -6.58, 5.52, zw0, zw1, I_PLS)
    add_box_uv(bm, uv, -9.740, -9.715, -8.52, -8.22, zw0, zw1, I_PLS)

    # 7. Scientist Office Bank interior dividers (8 private suites: 4 West row U=9.88..15.20 + 4 East row U=15.35..20.72)
    #    Wait: let's keep a clean inner office access aisle? Better: 4 deep East-West paired suites split cleanly by a center
    #    office corridor U = 14.30..15.80 OR 4 wide suites along East wall (U=15.2..20.7) + 4 along West (U=9.88..15.05) with
    #    a short 1.4m spur corridor? Even cleaner & zero dead ends:
    #    - 4 generous Scientist Offices on West bank (U = 9.88..14.60, 4 bays V = -16.8..-11.2..-5.6..0.0..+5.52)
    #    - Central Office Hallway (U = 14.60..16.00, V = -16.8..+5.52, open at North into E-W Spine V=+5.6 and South into Break/Restrooms!)
    #    - 4 generous Scientist Offices on East bank (U = 16.00..20.72, 4 bays V = -16.8..-11.2..-5.6..0.0..+5.52)
    #    YES!! That gives 100% realistic walkable hallway circulation to ALL 8 Scientist Offices + ADA Restrooms!
    add_wall_with_doors('U', 14.60, -16.78, 5.52, doors=[(-14.3, -13.3, -38), (-8.7, -7.7, -38), (-3.1, -2.1, -38), (2.2, 3.2, -38)], mat_w=I_PLS)
    add_wall_with_doors('U', 16.00, -16.78, 5.52, doors=[(-14.3, -13.3, 38), (-8.7, -7.7, 38), (-3.1, -2.1, 38), (2.2, 3.2, 38)], mat_w=I_PLS)
    for vd in (-11.20, -5.60, 0.00):
        add_wall_with_doors('V', vd, 9.88, 14.52, doors=[], mat_w=I_PLS)
        add_wall_with_doors('V', vd, 16.08, 20.70, doors=[], mat_w=I_PLS)
    # South wall of Office Bank (V = -16.80): open archway at U = 14.68..15.92 leading straight into Restroom Vestibule & Break Room!
    add_wall_with_doors('V', -16.80, 9.88, 14.52, doors=[], mat_w=I_PLS)
    add_wall_with_doors('V', -16.80, 16.08, 20.70, doors=[], mat_w=I_PLS)

    # 8. Break Room / ADA Restrooms dividers (extended flush to South drywall liner V=-24.330 -> ZERO corner brick gap behind fridge!)
    add_wall_with_doors('U', 15.60, -24.330, -16.88, doors=[(-22.20, -21.20, 42), (-18.50, -17.50, 42)], mat_w=I_PLS)
    add_wall_with_doors('V', -20.47, 15.68, 20.70, doors=[], mat_w=I_PLS)

    # 9. Central Lab / Soil Core Archive / Pump Plant dividers (U = -9.70..+7.12):
    #    - Soil Physics Lab / South Archive & Pump divider at V = -8.60 (doors at U = -5.5..-3.9 & U = +2.2..+3.8)
    add_wall_with_doors('V', -8.60, -9.70, 7.12, doors=[(-5.50, -3.90, -38), (2.20, 3.80, -38)], mat_w=I_PLS)
    #    - Soil Core Archive / Pump Plant divider at U = -1.60 (V = -24.15..-8.68, door V = -15.2..-13.6)
    add_wall_with_doors('U', -1.60, -24.15, -8.68, doors=[(-15.20, -13.60, -38)], mat_w=I_PLS)

    # 10. Interior painted CMU lining on inner face of M1 High-Bay exterior walls? Brick inside high-bay is actually painted block/brick —
    #     keeping exterior brick shell visible is fine, and we add concrete curb wainscot & steel crane runway columns!

    # -------------------------------------------------------------------------
    # C. M2 ACT SUSPENDED CEILING (Z = +3.100 .. +3.150) + RECESSED 2x4 LED TROFFERS
    # -------------------------------------------------------------------------
    zc0, zc1 = Z_CEIL_M2, Z_CEIL_M2 + 0.050
    # 3 clean non-overlapping ceiling rectangles covering ALL of M2 (10mm clear of S2-S3 brick wall -> 0 SAT!)
    add_box_uv(bm, uv, U_STEP_N + 0.010, U_EAST_SE - T_EXT - 0.010, v_south(U_EAST_SE) + T_EXT + 0.010, V_NORTH_M2 - T_EXT - 0.010, zc0, zc1, I_ACT)
    add_box_uv(bm, uv, U_STEP_S + 0.010, U_STEP_N - 0.010, v_south(U_STEP_N) + T_EXT + 0.010, V_STEP_S - 0.010, zc0, zc1, I_ACT)
    add_box_uv(bm, uv, U_EAST_SE - T_EXT, U_PAV_E - T_EXT - 0.010, V_PAV_S + T_EXT + 0.010, V_PAV_N - T_EXT - 0.010, zc0, zc1, I_ACT)

    # Recessed 2x4 LED Troffer panels cleanly below ACT ceiling (Z = 3.088 .. 3.098 -> 2mm clearance, zero SAT!)
    troffer_pts = [
        # East Lobby & Library
        (23.5, 10.5), (27.5, 10.5), (23.5, 6.8), (27.5, 6.8),
        (23.5, 2.4), (27.8, 2.4),
        # Main E-W & N-S Corridors
        (-6.0, 6.9), (-1.0, 6.9), (4.0, 6.9), (12.0, 6.9), (17.5, 6.9),
        (8.5, 11.8), (8.5, 1.8), (8.5, -4.5), (8.5, -11.5), (8.5, -18.5),
        # WEPP Seminar Room
        (12.5, 13.0), (17.5, 13.0), (12.5, 10.2), (17.5, 10.2),
        # 8 Scientist Offices + Center Hall
        (12.2, 2.8), (18.4, 2.8), (12.2, -2.8), (18.4, -2.8),
        (12.2, -8.4), (18.4, -8.4), (12.2, -14.0), (18.4, -14.0),
        (15.3, 1.5), (15.3, -6.5), (15.3, -14.5),
        # Break Room & ADA Restrooms
        (12.6, -20.5), (18.2, -18.6), (18.2, -22.3),
        # Water-Quality Chemistry Lab
        (-6.5, 13.2), (-1.2, 13.2), (4.2, 13.2),
        (-6.5, 10.2), (-1.2, 10.2), (4.2, 10.2),
        # Soil Physics Lab
        (-6.5, 2.5), (-1.2, 2.5), (4.2, 2.5),
        (-6.5, -4.2), (-1.2, -4.2), (4.2, -4.2),
        # Soil Core Archive & Pump Plant
        (2.8, -12.8), (2.8, -19.6), (-5.5, -13.0), (-5.5, -19.8), (-14.8, -20.0),
    ]
    for tu, tv in troffer_pts:
        add_box_uv(bm, uv, tu - 0.62, tu + 0.62, tv - 0.32, tv + 0.32, Z_CEIL_M2 - 0.020, Z_CEIL_M2 - 0.002, I_ALU)
        add_box_uv(bm, uv, tu - 0.56, tu + 0.56, tv - 0.26, tv + 0.26, Z_CEIL_M2 - 0.029, Z_CEIL_M2 - 0.021, I_LED)

    # -------------------------------------------------------------------------
    # D. M1 WEST HIGH-BAY EXPOSED STEEL ROOF TRUSSES & INDUSTRIAL PENDANT LIGHTS
    # -------------------------------------------------------------------------
    # Exposed open-web steel trusses spanning E-W (U = -31.22..-10.14) at Z = +6.35..+6.96 m
    for tv in (20.5, 15.5, 10.5, 5.5, -5.5, -10.5, -15.0):
        # Top & bottom chords
        add_box_uv(bm, uv, -31.22, -10.14, tv - 0.09, tv + 0.09, 6.84, 6.96, I_TRG)
        add_box_uv(bm, uv, -31.22, -10.14, tv - 0.09, tv + 0.09, 6.32, 6.44, I_TRG)
        # Vertical web posts along truss
        for ku in range(9):
            pu = -29.8 + ku * 2.30
            add_box_uv(bm, uv, pu - 0.04, pu + 0.04, tv - 0.05, tv + 0.05, 6.442, 6.838, I_TRG)
    # SW leg shorter trusses (U = -31.22..-20.64)
    for tv in (-19.0, -22.2):
        add_box_uv(bm, uv, -31.22, -20.64, tv - 0.09, tv + 0.09, 6.84, 6.96, I_TRG)
        add_box_uv(bm, uv, -31.22, -20.64, tv - 0.09, tv + 0.09, 6.32, 6.44, I_TRG)

    # High-Bay LED pendant fixtures hanging cleanly from roof deck (8mm proud LED -> 0 SAT!)
    for hu in (-27.0, -21.0, -15.0):
        for hv in (18.0, 12.0, 6.0, -3.0, -11.0):
            if hu > -16.0 and -2.5 < hv < 3.0:
                continue  # Don't enter M3 Drop Tower opening
            add_cyl_uv(bm, uv, hu, hv, 6.38, 6.99, 0.016, segs=8, mat_idx=I_DRK)
            add_box_uv(bm, uv, hu - 0.55, hu + 0.55, hv - 0.22, hv + 0.22, 6.30, 6.378, I_ALU)
            add_box_uv(bm, uv, hu - 0.50, hu + 0.50, hv - 0.18, hv + 0.18, 6.272, 6.290, I_LED)
    for hv in (-18.5, -21.8):
        add_cyl_uv(bm, uv, -26.0, hv, 6.38, 6.99, 0.016, segs=8, mat_idx=I_DRK)
        add_box_uv(bm, uv, -26.55, -25.45, hv - 0.22, hv + 0.22, 6.30, 6.378, I_ALU)
        add_box_uv(bm, uv, -26.50, -25.50, hv - 0.18, hv + 0.18, 6.272, 6.290, I_LED)

    # Recessed High-Bay floor trench drains cleanly clear of flume sampling barrels & east supply pipe
    add_box_uv(bm, uv, -27.5, -27.1, 3.0, 21.0, Z_FLOOR + 0.001, Z_FLOOR + 0.010, I_DRK)
    add_box_uv(bm, uv, -14.35, -14.05, 3.0, 21.0, Z_FLOOR + 0.001, Z_FLOOR + 0.010, I_DRK)

    finish_mesh("NSERL_Interior_Partitions_Ceilings", bm, mats, root, col)


# =============================================================================
# 6. REUSABLE MUSEUM-GRADE FURNITURE HELPERS (SMOOTH BEVEL, 5-STAR CHAIRS)
# =============================================================================
def add_ergo_chair(bm, uv, cu, cv, z_floor, facing='N', mat_fab=0, mat_chr=1, mat_drk=2):
    """5-star ergonomic rolling office/seminar chair with smooth convex beveled cushions (profile=0.5, 0 SAT!)."""
    # 5-star caster base hub (z_floor+0.06..0.125)
    add_cyl_uv(bm, uv, cu, cv, z_floor + 0.060, z_floor + 0.125, 0.040, segs=12, mat_idx=mat_drk)
    for k in range(5):
        ang = 2.0 * math.pi * k / 5.0
        ca, sa = math.cos(ang), math.sin(ang)
        lu, lv = cu + 0.255 * ca, cv + 0.255 * sa
        # Spoke arm starts cleanly outside hub (r=0.044..0.245) & 14mm above casters (0.076..0.104) -> ZERO SAT!
        add_rotated_box_uv(bm, uv, cu + 0.145 * ca, cv + 0.145 * sa, z_floor + 0.090,
                           0.200, 0.026, 0.026, yaw_deg=math.degrees(ang), mat_idx=mat_chr)
        # Dual-wheel caster grounded on floor (0.001..0.074 -> 2mm below spoke bottom -> grounded, 0 SAT!)
        add_cyl_uv(bm, uv, lu, lv, z_floor + 0.001, z_floor + 0.074, 0.026, segs=12, mat_idx=mat_drk)
    # Pneumatic chrome column (stops 9mm below beveled seat bottom -> 0 SAT, <=18mm BFS grounded!)
    add_cyl_uv(bm, uv, cu, cv, z_floor + 0.127, z_floor + 0.434, 0.024, segs=14, mat_idx=mat_chr)
    # Smooth convex beveled seat cushion
    add_bevel_box_uv(bm, uv, cu - 0.24, cu + 0.24, cv - 0.24, cv + 0.24, z_floor + 0.444, z_floor + 0.520,
                     mat_idx=mat_fab, bevel=0.032, segs=3)
    # Backrest & armrests oriented by facing ('N','S','E','W')
    if facing == 'N':    # Backrest on South (-V)
        add_box_uv(bm, uv, cu - 0.03, cu + 0.03, cv - 0.25, cv - 0.21, z_floor + 0.46, z_floor + 0.62, mat_drk)
        add_bevel_box_uv(bm, uv, cu - 0.23, cu + 0.23, cv - 0.26, cv - 0.19, z_floor + 0.57, z_floor + 0.98, mat_fab, bevel=0.028, segs=3)
        for sx in (-0.255, 0.255):
            add_box_uv(bm, uv, cu + sx - 0.015, cu + sx + 0.015, cv - 0.05, cv + 0.05, z_floor + 0.48, z_floor + 0.66, mat_drk)
            add_bevel_box_uv(bm, uv, cu + sx - 0.028, cu + sx + 0.028, cv - 0.14, cv + 0.16, z_floor + 0.662, z_floor + 0.695, mat_drk, bevel=0.010, segs=2)
    elif facing == 'S':  # Backrest on North (+V)
        add_box_uv(bm, uv, cu - 0.03, cu + 0.03, cv + 0.21, cv + 0.25, z_floor + 0.46, z_floor + 0.62, mat_drk)
        add_bevel_box_uv(bm, uv, cu - 0.23, cu + 0.23, cv + 0.19, cv + 0.26, z_floor + 0.57, z_floor + 0.98, mat_fab, bevel=0.028, segs=3)
        for sx in (-0.255, 0.255):
            add_box_uv(bm, uv, cu + sx - 0.015, cu + sx + 0.015, cv - 0.05, cv + 0.05, z_floor + 0.48, z_floor + 0.66, mat_drk)
            add_bevel_box_uv(bm, uv, cu + sx - 0.028, cu + sx + 0.028, cv - 0.16, cv + 0.14, z_floor + 0.662, z_floor + 0.695, mat_drk, bevel=0.010, segs=2)
    elif facing == 'E':  # Backrest on West (-U)
        add_box_uv(bm, uv, cu - 0.25, cu - 0.21, cv - 0.03, cv + 0.03, z_floor + 0.46, z_floor + 0.62, mat_drk)
        add_bevel_box_uv(bm, uv, cu - 0.26, cu - 0.19, cv - 0.23, cv + 0.23, z_floor + 0.57, z_floor + 0.98, mat_fab, bevel=0.028, segs=3)
        for sy in (-0.255, 0.255):
            add_box_uv(bm, uv, cu - 0.05, cu + 0.05, cv + sy - 0.015, cv + sy + 0.015, z_floor + 0.48, z_floor + 0.66, mat_drk)
            add_bevel_box_uv(bm, uv, cu - 0.14, cu + 0.16, cv + sy - 0.028, cv + sy + 0.028, z_floor + 0.662, z_floor + 0.695, mat_drk, bevel=0.010, segs=2)
    else:                # 'W': Backrest on East (+U)
        add_box_uv(bm, uv, cu + 0.21, cu + 0.25, cv - 0.03, cv + 0.03, z_floor + 0.46, z_floor + 0.62, mat_drk)
        add_bevel_box_uv(bm, uv, cu + 0.19, cu + 0.26, cv - 0.23, cv + 0.23, z_floor + 0.57, z_floor + 0.98, mat_fab, bevel=0.028, segs=3)
        for sy in (-0.255, 0.255):
            add_box_uv(bm, uv, cu - 0.05, cu + 0.05, cv + sy - 0.015, cv + sy + 0.015, z_floor + 0.48, z_floor + 0.66, mat_drk)
            add_bevel_box_uv(bm, uv, cu - 0.16, cu + 0.14, cv + sy - 0.028, cv + sy + 0.028, z_floor + 0.662, z_floor + 0.695, mat_drk, bevel=0.010, segs=2)


def add_club_armchair(bm, uv, cu, cv, z_floor, facing='N', mat_fab=0, mat_wood=1):
    """Smooth convex beveled upholstered club armchair for East Reception Lobby."""
    # 4 tapered walnut legs
    for du in (-0.30, 0.30):
        for dv in (-0.30, 0.30):
            add_cyl_uv(bm, uv, cu + du, cv + dv, z_floor + 0.001, z_floor + 0.16, 0.022, 0.030, segs=10, mat_idx=mat_wood)
    # Seat cushion
    add_bevel_box_uv(bm, uv, cu - 0.36, cu + 0.36, cv - 0.36, cv + 0.36, z_floor + 0.162, z_floor + 0.43, mat_fab, bevel=0.05, segs=3)
    # Rounded arms & plush back oriented cleanly
    if facing == 'N':
        add_bevel_box_uv(bm, uv, cu - 0.38, cu + 0.38, cv - 0.40, cv - 0.24, z_floor + 0.432, z_floor + 0.86, mat_fab, bevel=0.055, segs=3)
        add_bevel_box_uv(bm, uv, cu - 0.42, cu - 0.30, cv - 0.34, cv + 0.34, z_floor + 0.432, z_floor + 0.64, mat_fab, bevel=0.04, segs=3)
        add_bevel_box_uv(bm, uv, cu + 0.30, cu + 0.42, cv - 0.34, cv + 0.34, z_floor + 0.432, z_floor + 0.64, mat_fab, bevel=0.04, segs=3)
    elif facing == 'S':
        add_bevel_box_uv(bm, uv, cu - 0.38, cu + 0.38, cv + 0.24, cv + 0.40, z_floor + 0.432, z_floor + 0.86, mat_fab, bevel=0.055, segs=3)
        add_bevel_box_uv(bm, uv, cu - 0.42, cu - 0.30, cv - 0.34, cv + 0.34, z_floor + 0.432, z_floor + 0.64, mat_fab, bevel=0.04, segs=3)
        add_bevel_box_uv(bm, uv, cu + 0.30, cu + 0.42, cv - 0.34, cv + 0.34, z_floor + 0.432, z_floor + 0.64, mat_fab, bevel=0.04, segs=3)
    elif facing == 'E':
        add_bevel_box_uv(bm, uv, cu - 0.40, cu - 0.24, cv - 0.38, cv + 0.38, z_floor + 0.432, z_floor + 0.86, mat_fab, bevel=0.055, segs=3)
        add_bevel_box_uv(bm, uv, cu - 0.34, cu + 0.34, cv - 0.42, cv - 0.30, z_floor + 0.432, z_floor + 0.64, mat_fab, bevel=0.04, segs=3)
        add_bevel_box_uv(bm, uv, cu - 0.34, cu + 0.34, cv + 0.30, cv + 0.42, z_floor + 0.432, z_floor + 0.64, mat_fab, bevel=0.04, segs=3)
    else:
        add_bevel_box_uv(bm, uv, cu + 0.24, cu + 0.40, cv - 0.38, cv + 0.38, z_floor + 0.432, z_floor + 0.86, mat_fab, bevel=0.055, segs=3)
        add_bevel_box_uv(bm, uv, cu - 0.34, cu + 0.34, cv - 0.42, cv - 0.30, z_floor + 0.432, z_floor + 0.64, mat_fab, bevel=0.04, segs=3)
        add_bevel_box_uv(bm, uv, cu - 0.34, cu + 0.34, cv + 0.30, cv + 0.42, z_floor + 0.432, z_floor + 0.64, mat_fab, bevel=0.04, segs=3)


def add_stocked_bookcase(bm, uv, u0, u1, v0, v1, z_floor, height, facing_axis,
                         mat_wood, book_mats):
    """5-shelf oak bookcase stocked with multi-colored soil-science volumes."""
    add_box_uv(bm, uv, u0, u1, v0, v1, z_floor + 0.001, z_floor + 0.08, mat_wood)
    add_box_uv(bm, uv, u0, u1, v0, v1, z_floor + height - 0.04, z_floor + height, mat_wood)
    if facing_axis == 'V':  # Wide along U, thin along V
        add_box_uv(bm, uv, u0, u0 + 0.032, v0, v1, z_floor + 0.082, z_floor + height - 0.042, mat_wood)
        add_box_uv(bm, uv, u1 - 0.032, u1, v0, v1, z_floor + 0.082, z_floor + height - 0.042, mat_wood)
        for s in range(5):
            sz = z_floor + 0.082 + s * ((height - 0.14) / 5.0)
            if s > 0:
                add_box_uv(bm, uv, u0 + 0.034, u1 - 0.034, v0 + 0.02, v1 - 0.02, sz - 0.024, sz, mat_wood)
            # Row of varied books
            bu = u0 + 0.055
            idx = s * 3
            while bu < u1 - 0.11:
                bw = 0.034 + (idx % 3) * 0.012
                bh = 0.21 + (idx % 4) * 0.028
                add_box_uv(bm, uv, bu, bu + bw, v0 + 0.04, v1 - 0.04, sz + 0.002, sz + bh, book_mats[idx % len(book_mats)])
                bu += bw + 0.006
                idx += 1
    else:  # Wide along V, thin along U
        add_box_uv(bm, uv, u0, u1, v0, v0 + 0.032, z_floor + 0.082, z_floor + height - 0.042, mat_wood)
        add_box_uv(bm, uv, u0, u1, v1 - 0.032, v1, z_floor + 0.082, z_floor + height - 0.042, mat_wood)
        for s in range(5):
            sz = z_floor + 0.082 + s * ((height - 0.14) / 5.0)
            if s > 0:
                add_box_uv(bm, uv, u0 + 0.02, u1 - 0.02, v0 + 0.034, v1 - 0.034, sz - 0.024, sz, mat_wood)
            bv = v0 + 0.055
            idx = s * 5 + 1
            while bv < v1 - 0.11:
                bw = 0.034 + (idx % 3) * 0.012
                bh = 0.21 + (idx % 4) * 0.028
                add_box_uv(bm, uv, u0 + 0.04, u1 - 0.04, bv, bv + bw, sz + 0.002, sz + bh, book_mats[idx % len(book_mats)])
                bv += bw + 0.006
                idx += 1


def add_framed_graphic(bm, uv, u0, u1, v0, v1, z0, z1, face_idx, mat_frame, mat_tex,
                       uv_rect=(0.0, 1.0, 0.0, 1.0), flip_u=False):
    """Add a clean brass/walnut-framed wall graphic or monitor panel (9mm proud -> 0 SAT, 0 mirrored back UVs!)."""
    ua, ub, va, vb = uv_rect
    add_box_uv(bm, uv, u0, u1, v0, v1, z0, z1, mat_frame)
    pad = 0.045
    if face_idx == 2:      # Facing -V (South)
        add_box_uv(bm, uv, u0 + pad, u1 - pad, v0 - 0.009, v0 - 0.001, z0 + pad, z1 - pad, mat_tex,
                   custom_uv_face=(2, ua, ub, va, vb, flip_u), back_mat_idx=mat_frame)
    elif face_idx == 3:    # Facing +V (North)
        add_box_uv(bm, uv, u0 + pad, u1 - pad, v1 + 0.001, v1 + 0.009, z0 + pad, z1 - pad, mat_tex,
                   custom_uv_face=(3, ua, ub, va, vb, flip_u), back_mat_idx=mat_frame)
    elif face_idx == 4:    # Facing -U (West)
        add_box_uv(bm, uv, u0 - 0.009, u0 - 0.001, v0 + pad, v1 - pad, z0 + pad, z1 - pad, mat_tex,
                   custom_uv_face=(4, ua, ub, va, vb, flip_u), back_mat_idx=mat_frame)
    elif face_idx == 5:    # Facing +U (East)
        add_box_uv(bm, uv, u1 + 0.001, u1 + 0.009, v0 + pad, v1 - pad, z0 + pad, z1 - pad, mat_tex,
                   custom_uv_face=(5, ua, ub, va, vb, flip_u), back_mat_idx=mat_frame)


# =============================================================================
# 7. EAST LOBBY, RESEARCH LIBRARY, WEPP SEMINAR ROOM, 8 OFFICES & BREAK ROOM
# =============================================================================
def build_lobby_offices_seminar_break(M, root, col):
    """Build museum-grade East Lobby, Library, WEPP Seminar, 8 Scientist Offices & Break Room."""
    mats = [
        M["walnut"], M["oak"], M["cherry"], M["stone_top"], M["stainless"], M["chrome"],
        M["steel_dark"], M["brass"], M["fabric_navy"], M["fabric_olive"], M["fabric_rust"],
        M["book_blue"], M["book_green"], M["book_red"], M["book_tan"],
        M["screen_dark"], M["lcd_cyan"], M["troffer_led"], M["porcelain"],
        M["tex_lobby"], M["tex_wepp"], M["tex_posters"], M["tex_whiteboard"],
    ]
    (I_WAL, I_OAK, I_CHR_W, I_STN, I_STL, I_CRM, I_DRK, I_BRS, I_NVY, I_OLV, I_RST,
     I_BB, I_BG, I_BR, I_BT, I_SCR, I_LCD, I_LED, I_PRC,
     I_TLOB, I_TWEP, I_TPST, I_TWB) = range(len(mats))
    book_mats = [I_BB, I_BG, I_BR, I_BT]

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    zf = Z_FIN

    # -------------------------------------------------------------------------
    # 1. EAST RECEPTION LOBBY (U = 20.85..30.15, V = 4.25..12.80)
    # -------------------------------------------------------------------------
    # Hero USDA-ARS NSERL & 2003 ASAE USLE Historic Landmark Heritage Wall flush on North Lobby Wall (V=12.845 -> 2mm clear!)
    add_framed_graphic(bm, uv, 23.20, 27.60, 12.78, 12.843, zf + 0.85, zf + 2.65,
                       face_idx=2, mat_frame=I_BRS, mat_tex=I_TLOB, uv_rect=(0.0, 1.0, 0.0, 1.0))
    # Brass wall-wash architectural sconces flanking Heritage Wall (flush against brick V=12.845!)
    for su in (22.65, 28.15):
        add_box_uv(bm, uv, su - 0.08, su + 0.08, 12.77, 12.843, zf + 1.55, zf + 2.05, I_BRS)
        add_box_uv(bm, uv, su - 0.05, su + 0.05, 12.73, 12.768, zf + 1.62, zf + 1.98, I_LED)

    # Framed Building Directory flush on South Lobby partition wall (V=4.240 -> 2mm clear!)
    add_framed_graphic(bm, uv, 27.60, 29.10, 4.242, 4.300, zf + 0.95, zf + 2.40,
                       face_idx=3, mat_frame=I_BRS, mat_tex=I_TPST, uv_rect=(0.525, 0.975, 0.025, 0.475))

    # Walnut & Limestone Reception Desk (U = 25.4..26.5, V = 5.6..8.9)
    add_box_uv(bm, uv, 25.45, 26.35, 5.75, 8.85, zf + 0.001, zf + 0.74, I_WAL)
    add_bevel_box_uv(bm, uv, 25.38, 26.42, 5.70, 8.90, zf + 0.742, zf + 0.79, I_STN, bevel=0.012, segs=2)
    # Raised transaction counter facing East entrance (+U)
    add_box_uv(bm, uv, 26.05, 26.42, 6.20, 8.40, zf + 0.792, zf + 1.08, I_WAL)
    add_bevel_box_uv(bm, uv, 26.00, 26.48, 6.16, 8.44, zf + 1.082, zf + 1.125, I_STN, bevel=0.012, segs=2)
    # Receptionist monitor, keyboard & ergonomic chair behind desk
    add_box_uv(bm, uv, 25.68, 25.78, 7.18, 7.38, zf + 0.792, zf + 0.81, I_DRK)
    add_box_uv(bm, uv, 25.71, 25.75, 7.26, 7.30, zf + 0.812, zf + 0.908, I_DRK)
    add_box_uv(bm, uv, 25.74, 25.79, 6.95, 7.62, zf + 0.91, zf + 1.28, I_SCR)
    add_box_uv(bm, uv, 25.730, 25.738, 6.98, 7.59, zf + 0.94, zf + 1.25, I_LCD)
    add_ergo_chair(bm, uv, 24.85, 7.28, zf, facing='E', mat_fab=I_NVY, mat_chr=I_CRM, mat_drk=I_DRK)

    # Visitor Lounge Group in North-West Lobby (U = 21.8..24.4, V = 9.0..11.8)
    add_club_armchair(bm, uv, 22.35, 10.60, zf, facing='E', mat_fab=I_RST, mat_wood=I_WAL)
    add_club_armchair(bm, uv, 22.35, 9.45, zf, facing='E', mat_fab=I_NVY, mat_wood=I_WAL)
    add_club_armchair(bm, uv, 24.10, 10.05, zf, facing='W', mat_fab=I_RST, mat_wood=I_WAL)
    # Walnut & limestone coffee table
    for du in (-0.42, 0.42):
        for dv in (-0.28, 0.28):
            add_cyl_uv(bm, uv, 23.25 + du, 10.05 + dv, zf + 0.001, zf + 0.40, 0.022, segs=10, mat_idx=I_WAL)
    add_bevel_box_uv(bm, uv, 22.75, 23.75, 9.65, 10.45, zf + 0.402, zf + 0.45, I_STN, bevel=0.015, segs=2)

    # -------------------------------------------------------------------------
    # 2. NSERL RESEARCH LIBRARY & READING ROOM (U = 20.9..31.5, V = 0.72..4.08)
    # -------------------------------------------------------------------------
    # Stocked oak bookshelves along South & East Library walls
    add_stocked_bookcase(bm, uv, 21.30, 24.40, 0.74, 1.12, zf, 2.35, 'V', I_OAK, book_mats)
    add_stocked_bookcase(bm, uv, 24.70, 27.80, 0.74, 1.12, zf, 2.35, 'V', I_OAK, book_mats)
    add_stocked_bookcase(bm, uv, 28.10, 31.10, 0.74, 1.12, zf, 2.35, 'V', I_OAK, book_mats)
    add_stocked_bookcase(bm, uv, 31.20, 31.58, 1.30, 3.85, zf, 2.35, 'U', I_OAK, book_mats)
    # 2 Oak reading tables w/ smooth beveled chairs & brass library lamps
    for tc_u in (23.6, 28.4):
        for du in (-0.90, 0.90):
            for dv in (-0.42, 0.42):
                add_box_uv(bm, uv, tc_u + du - 0.035, tc_u + du + 0.035, 2.55 + dv - 0.035, 2.55 + dv + 0.035, zf + 0.001, zf + 0.72, I_OAK)
        add_bevel_box_uv(bm, uv, tc_u - 1.05, tc_u + 1.05, 2.02, 3.08, zf + 0.722, zf + 0.77, I_OAK, bevel=0.014, segs=2)
        for cu in (tc_u - 0.55, tc_u + 0.55):
            add_ergo_chair(bm, uv, cu, 1.56, zf, facing='N', mat_fab=I_OLV, mat_chr=I_CRM, mat_drk=I_DRK)
            add_ergo_chair(bm, uv, cu, 3.54, zf, facing='S', mat_fab=I_OLV, mat_chr=I_CRM, mat_drk=I_DRK)
        # Brass table reading lamp
        add_cyl_uv(bm, uv, tc_u, 2.55, zf + 0.772, zf + 0.80, 0.08, segs=14, mat_idx=I_BRS)
        add_cyl_uv(bm, uv, tc_u, 2.55, zf + 0.802, zf + 1.08, 0.014, segs=10, mat_idx=I_BRS)
        add_cyl_uv(bm, uv, tc_u, 2.55, zf + 1.082, zf + 1.24, 0.14, 0.09, segs=16, mat_idx=I_BG)

    # -------------------------------------------------------------------------
    # 3. WEPP SEMINAR & CONFERENCE ROOM (U = 9.95..20.50, V = 8.32..15.00)
    # -------------------------------------------------------------------------
    # 85-inch WEPP Watershed & Rill Erosion Display on Charcoal-Navy East Wall (U = 20.51, facing -U)
    add_framed_graphic(bm, uv, 20.43, 20.51, 10.45, 12.90, zf + 1.05, zf + 2.42,
                       face_idx=4, mat_frame=I_SCR, mat_tex=I_TWEP, uv_rect=(0.0, 1.0, 0.0, 1.0))
    # Wall-mounted Dry-Erase Whiteboard flush on North drywall liner (V=15.055 -> 2mm clear!)
    add_framed_graphic(bm, uv, 12.40, 16.40, 14.995, 15.053, zf + 0.95, zf + 2.35,
                       face_idx=2, mat_frame=I_STL, mat_tex=I_TWB, uv_rect=(0.0, 1.0, 0.0, 1.0))
    # Offset Walnut & Charcoal AV Lectern (U = 19.3, V = 9.4 — clearly offset from screen!)
    add_box_uv(bm, uv, 19.05, 19.65, 9.05, 9.75, zf + 0.001, zf + 1.05, I_WAL)
    add_bevel_box_uv(bm, uv, 18.98, 19.72, 8.98, 9.82, zf + 1.052, zf + 1.12, I_DRK, bevel=0.015, segs=2)
    # Grand Cherry Conference Table (U = 12.2..17.6, V = 10.9..12.4) w/ 12 olive-gold 5-star ergonomic chairs
    for pu in (13.1, 14.9, 16.7):
        add_box_uv(bm, uv, pu - 0.14, pu + 0.14, 11.40, 11.90, zf + 0.001, zf + 0.72, I_DRK)
    add_bevel_box_uv(bm, uv, 12.20, 17.60, 10.92, 12.38, zf + 0.722, zf + 0.775, I_CHR_W, bevel=0.018, segs=3)
    for cu in (12.8, 13.85, 14.9, 15.95, 17.0):
        add_ergo_chair(bm, uv, cu, 10.35, zf, facing='N', mat_fab=I_OLV, mat_chr=I_CRM, mat_drk=I_DRK)
        add_ergo_chair(bm, uv, cu, 12.95, zf, facing='S', mat_fab=I_OLV, mat_chr=I_CRM, mat_drk=I_DRK)
    add_ergo_chair(bm, uv, 11.62, 11.65, zf, facing='E', mat_fab=I_OLV, mat_chr=I_CRM, mat_drk=I_DRK)
    add_ergo_chair(bm, uv, 18.18, 11.65, zf, facing='W', mat_fab=I_OLV, mat_chr=I_CRM, mat_drk=I_DRK)
    # Walnut Credenza on South wall w/ stainless coffee carafe & porcelain mugs
    add_box_uv(bm, uv, 16.00, 18.80, 8.34, 8.84, zf + 0.001, zf + 0.78, I_WAL)
    add_bevel_box_uv(bm, uv, 15.96, 18.84, 8.32, 8.88, zf + 0.782, zf + 0.82, I_STN, bevel=0.010, segs=2)
    add_cyl_uv(bm, uv, 16.80, 8.60, zf + 0.822, zf + 1.12, 0.085, 0.068, segs=16, mat_idx=I_STL)
    for mu in (17.15, 17.32, 17.49, 17.66):
        add_cyl_uv(bm, uv, mu, 8.60, zf + 0.822, zf + 0.92, 0.040, segs=14, mat_idx=I_PRC)

    # -------------------------------------------------------------------------
    # 4. EIGHT FULLY FURNISHED USDA-ARS SCIENTIST OFFICES (4 West + 4 East bays)
    # -------------------------------------------------------------------------
    office_bays = [(-16.65, -11.35), (-11.05, -5.75), (-5.45, -0.15), (0.15, 5.45)]
    for side, u_a, u_b in [('W', 9.95, 14.48), ('E', 16.12, 20.65)]:
        for va, vb in office_bays:
            vm = 0.5 * (va + vb)
            # Executive Oak Desk + Side Return
            if side == 'W':
                du0, du1 = u_a + 1.05, u_a + 1.95
                chair_u, chair_dir = u_a + 0.52, 'E'
                guest_u, guest_dir = u_a + 2.48, 'W'
                bk_u0, bk_u1 = u_a + 0.04, u_a + 0.42
                mon_u = du0 + 0.25
            else:
                du0, du1 = u_b - 1.95, u_b - 1.05
                chair_u, chair_dir = u_b - 0.52, 'W'
                guest_u, guest_dir = u_b - 2.48, 'E'
                bk_u0, bk_u1 = u_b - 0.42, u_b - 0.04
                mon_u = du1 - 0.25
            # Desk legs + modesty panel + beveled oak top
            add_box_uv(bm, uv, du0 + 0.06, du1 - 0.06, vm - 0.88, vm - 0.82, zf + 0.001, zf + 0.72, I_OAK)
            add_box_uv(bm, uv, du0 + 0.06, du1 - 0.06, vm + 0.82, vm + 0.88, zf + 0.001, zf + 0.72, I_OAK)
            add_box_uv(bm, uv, du0 + 0.12, du1 - 0.12, vm - 0.80, vm + 0.80, zf + 0.20, zf + 0.71, I_OAK)
            add_bevel_box_uv(bm, uv, du0, du1, vm - 0.94, vm + 0.94, zf + 0.722, zf + 0.77, I_OAK, bevel=0.012, segs=2)
            # Monitor, keyboard & warm task lamp on desk (post stops at 0.878 cleanly below monitor!)
            add_box_uv(bm, uv, mon_u - 0.04, mon_u + 0.04, vm - 0.10, vm + 0.10, zf + 0.772, zf + 0.79, I_DRK)
            add_box_uv(bm, uv, mon_u - 0.02, mon_u + 0.02, vm - 0.02, vm + 0.02, zf + 0.792, zf + 0.878, I_DRK)
            add_box_uv(bm, uv, mon_u - 0.025, mon_u + 0.025, vm - 0.34, vm + 0.34, zf + 0.88, zf + 1.26, I_SCR)
            add_cyl_uv(bm, uv, 0.5 * (du0 + du1), vm + 0.68, zf + 0.772, zf + 0.80, 0.07, segs=12, mat_idx=I_BRS)
            add_cyl_uv(bm, uv, 0.5 * (du0 + du1), vm + 0.68, zf + 0.802, zf + 1.12, 0.012, segs=8, mat_idx=I_BRS)
            add_cyl_uv(bm, uv, 0.5 * (du0 + du1), vm + 0.68, zf + 1.122, zf + 1.24, 0.11, 0.07, segs=14, mat_idx=I_LED)
            # Scientist chair + 2 guest chairs
            add_ergo_chair(bm, uv, chair_u, vm, zf, facing=chair_dir, mat_fab=I_NVY, mat_chr=I_CRM, mat_drk=I_DRK)
            add_ergo_chair(bm, uv, guest_u, vm - 0.52, zf, facing=guest_dir, mat_fab=I_OLV, mat_chr=I_CRM, mat_drk=I_DRK)
            add_ergo_chair(bm, uv, guest_u, vm + 0.52, zf, facing=guest_dir, mat_fab=I_OLV, mat_chr=I_CRM, mat_drk=I_DRK)
            # Stocked 5-shelf oak bookcase on side wall
            add_stocked_bookcase(bm, uv, u_a + 0.55, u_b - 0.55, va + 0.04, va + 0.38, zf, 2.05, 'V', I_OAK, book_mats)
            # Framed whiteboard mounted flush against real North partition face (vd - 0.07 -> 2mm clear, 0 floating!)
            wb_v = vb + 0.078  # partition south face is at -11.27, -5.67, -0.07, +5.53 -> vb+0.078 is 2mm shy!
            add_framed_graphic(bm, uv, u_a + 1.05, u_b - 1.05, wb_v - 0.050, wb_v, zf + 1.05, zf + 2.15,
                               face_idx=2, mat_frame=I_STL, mat_tex=I_TWB, uv_rect=(0.0, 1.0, 0.0, 1.0))

    # -------------------------------------------------------------------------
    # 5. STAFF BREAK ROOM & KITCHENETTE (U = 9.95..15.48, V = -24.10..-16.92)
    # -------------------------------------------------------------------------
    # South wall kitchenette counter (U = 10.2..15.1, V = -24.08..-23.38) w/ CARVED HOLLOW STAINLESS SINK!
    add_box_uv(bm, uv, 10.25, 13.95, -24.06, -23.42, zf + 0.001, zf + 0.86, I_OAK)
    # Recessed shaker door fronts on base cabinets
    for k in range(5):
        du0 = 10.32 + k * 0.72
        add_box_uv(bm, uv, du0, du0 + 0.66, -23.418, -23.395, zf + 0.12, zf + 0.82, I_OAK)
        add_cyl_uv(bm, uv, du0 + 0.58, -23.380, zf + 0.62, zf + 0.76, 0.008, segs=8, mat_idx=I_CRM)
    add_hollow_sink_counter(bm, uv, 10.22, 13.98, -24.08, -23.36, zf + 0.862, zf + 0.905,
                            11.85, 12.55, -23.94, -23.48, depth=0.18,
                            mat_counter=I_STN, mat_basin=I_STL, mat_drain=I_CRM)
    # Chrome gooseneck kitchen faucet
    add_cyl_uv(bm, uv, 12.20, -24.00, zf + 0.907, zf + 1.18, 0.014, segs=12, mat_idx=I_CRM)
    add_cyl_uv(bm, uv, 12.20, zf + 1.18, -24.00, -23.78, 0.012, segs=10, mat_idx=I_CRM, axis='V')
    # Upper oak wall cabinets mounted flush to South drywall liner (V=-24.333 -> 0 floating!) w/ 5 articulated shaker doors & chrome pulls (R01-F04!)
    add_box_uv(bm, uv, 10.25, 13.95, -24.333, -23.92, zf + 1.48, zf + 2.28, I_OAK)
    for k in range(5):
        du0 = 10.32 + k * 0.72
        add_box_uv(bm, uv, du0, du0 + 0.66, -23.918, -23.892, zf + 1.52, zf + 2.24, I_OAK)
        add_cyl_uv(bm, uv, du0 + 0.58, -23.878, zf + 1.58, zf + 1.74, 0.008, segs=8, mat_idx=I_CRM)
        # Mounting posts anchoring pull cleanly into upper shaker door
        for pz_p in (zf + 1.60, zf + 1.72):
            add_cyl_uv(bm, uv, du0 + 0.58, pz_p, -23.896, -23.878, 0.006, segs=8, mat_idx=I_CRM, axis='V')
    # Detailed Stainless Microwave (glass viewing door, chrome vertical handle & cyan LED clock/keypad, R01-F04!)
    add_box_uv(bm, uv, 10.50, 11.12, -24.02, -23.56, zf + 0.907, zf + 1.25, I_STL)
    add_box_uv(bm, uv, 10.54, 10.92, -23.558, -23.546, zf + 0.96, zf + 1.20, I_SCR)
    add_box_uv(bm, uv, 10.95, 11.09, -23.558, -23.548, zf + 1.12, zf + 1.20, I_LCD)
    add_box_uv(bm, uv, 10.95, 11.09, -23.558, -23.548, zf + 0.96, zf + 1.09, I_DRK)
    add_cyl_uv(bm, uv, 10.90, -23.530, zf + 0.99, zf + 1.17, 0.008, segs=8, mat_idx=I_CRM)
    for pz_m in (zf + 1.01, zf + 1.15):
        add_cyl_uv(bm, uv, 10.90, pz_m, -23.550, -23.530, 0.006, segs=8, mat_idx=I_CRM, axis='V')
    # Articulated Commercial Coffee Brewer (base, warming plate, glass carafe & top brew head)
    add_box_uv(bm, uv, 13.10, 13.48, -23.98, -23.80, zf + 0.907, zf + 1.34, I_DRK)
    add_box_uv(bm, uv, 13.10, 13.48, -23.80, -23.58, zf + 0.907, zf + 0.95, I_STL)
    add_box_uv(bm, uv, 13.10, 13.48, -23.80, -23.58, zf + 1.24, zf + 1.34, I_STL)
    add_cyl_uv(bm, uv, 13.29, -23.69, zf + 0.952, zf + 1.16, 0.075, 0.062, segs=16, mat_idx=I_SCR)
    # Stainless Double-Door Refrigerator (handles anchored via standoffs -> 0 floating!)
    add_box_uv(bm, uv, 14.12, 15.02, -24.30, -23.30, zf + 0.001, zf + 1.88, I_STL)
    add_box_uv(bm, uv, 14.14, 14.55, -23.298, -23.26, zf + 0.62, zf + 1.84, I_STL)
    add_box_uv(bm, uv, 14.58, 15.00, -23.298, -23.26, zf + 0.62, zf + 1.84, I_STL)
    for hu_r in (14.50, 14.64):
        add_cyl_uv(bm, uv, hu_r, -23.225, zf + 0.95, zf + 1.45, 0.011, segs=10, mat_idx=I_CRM)
        for pz_r in (zf + 0.98, zf + 1.42):
            add_cyl_uv(bm, uv, hu_r, pz_r, -23.265, -23.225, 0.008, segs=8, mat_idx=I_CRM, axis='V')
    # 2 Round Cafe Tables w/ 6 smooth beveled chairs (shifted east clear of swung entry door!)
    for cu in (11.95, 14.05):
        cv = -19.6
        add_cyl_uv(bm, uv, cu, cv, zf + 0.001, zf + 0.03, 0.30, segs=18, mat_idx=I_DRK)
        add_cyl_uv(bm, uv, cu, cv, zf + 0.032, zf + 0.72, 0.042, segs=14, mat_idx=I_DRK)
        add_cyl_uv(bm, uv, cu, cv, zf + 0.722, zf + 0.76, 0.56, segs=24, mat_idx=I_OAK)
        add_ergo_chair(bm, uv, cu - 0.80, cv, zf, facing='E', mat_fab=I_RST, mat_chr=I_CRM, mat_drk=I_DRK)
        add_ergo_chair(bm, uv, cu + 0.80, cv, zf, facing='W', mat_fab=I_RST, mat_chr=I_CRM, mat_drk=I_DRK)
        add_ergo_chair(bm, uv, cu, cv + 0.80, zf, facing='S', mat_fab=I_RST, mat_chr=I_CRM, mat_drk=I_DRK)

    # Corridor framed USDA science posters along E-W Main Spine (North wall facing -V & South wall facing +V)
    add_framed_graphic(bm, uv, 0.40, 1.80, 8.08, 8.13, zf + 1.05, zf + 2.35,
                       face_idx=2, mat_frame=I_WAL, mat_tex=I_TPST, uv_rect=(0.025, 0.475, 0.525, 0.975))
    add_framed_graphic(bm, uv, 10.60, 12.00, 8.08, 8.13, zf + 1.05, zf + 2.35,
                       face_idx=2, mat_frame=I_WAL, mat_tex=I_TPST, uv_rect=(0.525, 0.975, 0.525, 0.975))

    finish_mesh("NSERL_Interior_Lobby_Offices_Seminar", bm, mats, root, col)


# =============================================================================
# 8. WET CHEMISTRY LAB, SOIL PHYSICS UHPLC LAB & MEN'S/WOMEN'S ADA RESTROOMS
# =============================================================================
def build_labs_and_restrooms(M, root, col):
    """Build Water-Quality Chemistry Lab, Soil Physics Lab & Museum-Grade ADA Restrooms."""
    mats = [
        M["lab_taupe"], M["black_epoxy"], M["lab_white"], M["stainless"], M["chrome"],
        M["steel_dark"], M["int_glass"], M["glass_amber"], M["glass_cyan"], M["porcelain"],
        M["oak"], M["stone_top"], M["pipe_green"], M["lcd_cyan"], M["led_green"],
        M["troffer_led"], M["tex_posters"], M["fabric_navy"],
    ]
    (I_TAU, I_EPX, I_WHT, I_STL, I_CRM, I_DRK, I_GLS, I_AMB, I_CYN, I_PRC,
     I_OAK, I_STN, I_GRN, I_LCD, I_LGR, I_LED, I_TPST, I_NVY) = range(len(mats))

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    zf = Z_FIN

    # -------------------------------------------------------------------------
    # Helper: Double-Sided Wet-Lab Island Bench w/ CARVED HOLLOW EPOXY SINK,
    #         Stainless Drying Pegboard (15 pegs), 2-Tier Stocked Reagent Shelves & Stools
    # -------------------------------------------------------------------------
    def add_lab_island_bench(u0, u1, cv, n_stools=4):
        v0, v1 = cv - 0.76, cv + 0.76
        # Recessed toe-kick + taupe steel base cabinets
        add_box_uv(bm, uv, u0 + 0.08, u1 - 0.08, v0 + 0.08, v1 - 0.08, zf + 0.001, zf + 0.10, I_DRK)
        add_box_uv(bm, uv, u0 + 0.02, u1 - 0.02, v0 + 0.03, v1 - 0.03, zf + 0.102, zf + 0.87, I_TAU)
        # Drawer & door pulls on both sides
        n_bays = max(3, int((u1 - u0) / 0.85))
        bw = (u1 - u0 - 0.12) / n_bays
        for k in range(n_bays):
            bu0 = u0 + 0.06 + k * bw
            for sv, sgn in [(v0 + 0.015, -1), (v1 - 0.015, 1)]:
                add_box_uv(bm, uv, bu0 + 0.02, bu0 + bw - 0.02, sv - 0.012, sv + 0.012, zf + 0.70, zf + 0.84, I_TAU)
                add_box_uv(bm, uv, bu0 + 0.02, bu0 + bw - 0.02, sv - 0.012, sv + 0.012, zf + 0.14, zf + 0.68, I_TAU)
                add_box_uv(bm, uv, bu0 + 0.35 * bw, bu0 + 0.65 * bw, sv + sgn * 0.014, sv + sgn * 0.028, zf + 0.76, zf + 0.78, I_CRM)
        # Matte black epoxy countertop w/ TRUE CARVED HOLLOW RECESSED EPOXY SINK on East end!
        su0, su1 = u1 - 0.68, u1 - 0.18
        add_hollow_sink_counter(bm, uv, u0, u1, v0, v1, zf + 0.872, zf + 0.915,
                                su0, su1, cv - 0.24, cv + 0.24, depth=0.20,
                                mat_counter=I_EPX, mat_basin=I_EPX, mat_drain=I_CRM)
        # Chrome lab gooseneck faucet + stainless drying pegboard (15 pegs)
        add_cyl_uv(bm, uv, su0 - 0.08, cv, zf + 0.917, zf + 1.24, 0.014, segs=12, mat_idx=I_CRM)
        add_cyl_uv(bm, uv, zf + 1.24, cv, su0 - 0.08, su0 + 0.12, 0.012, segs=10, mat_idx=I_CRM, axis='U')
        # Stainless glassware pegboard behind sink
        add_box_uv(bm, uv, su0 - 0.16, su0 - 0.12, cv - 0.34, cv + 0.34, zf + 0.92, zf + 1.62, I_STL)
        for r in range(3):
            for c in range(5):
                pz = zf + 1.05 + r * 0.18
                pv = cv - 0.24 + c * 0.12
                add_cyl_uv(bm, uv, pz, pv, su0 - 0.130, su0 - 0.04, 0.006, segs=8, mat_idx=I_WHT, axis='U')
        # Central 2-tier white reagent shelving uprights + stocked 20-seg amber/cyan/clear flasks
        ru0, ru1 = u0 + 0.12, su0 - 0.24
        for pu in (ru0 + 0.04, 0.5 * (ru0 + ru1), ru1 - 0.04):
            add_box_uv(bm, uv, pu - 0.025, pu + 0.025, cv - 0.03, cv + 0.03, zf + 0.917, zf + 1.88, I_STL)
        for sz in (zf + 1.34, zf + 1.72):
            add_box_uv(bm, uv, ru0, ru1, cv - 0.18, cv + 0.18, sz, sz + 0.028, I_WHT)
            # Reagent bottles & Erlenmeyer flasks
            fu = ru0 + 0.14
            idx = int(sz * 10)
            while fu < ru1 - 0.14:
                fm = [I_AMB, I_CYN, I_GLS][idx % 3]
                add_cyl_uv(bm, uv, fu, cv + (0.06 if idx % 2 else -0.06), sz + 0.030, sz + 0.17, 0.044, 0.036, segs=18, mat_idx=fm)
                add_cyl_uv(bm, uv, fu, cv + (0.06 if idx % 2 else -0.06), sz + 0.172, sz + 0.22, 0.018, segs=14, mat_idx=I_DRK)
                fu += 0.28
                idx += 1
        # Lab wheeled stools with chrome foot-rings + 4 radial chrome spokes welded to center stem (0 floating!)
        for k in range(n_stools // 2):
            stu = u0 + 0.65 + k * ((ru1 - u0 - 0.70) / max(1, (n_stools // 2) - 1))
            for sv in (v0 - 0.34, v1 + 0.34):
                add_cyl_uv(bm, uv, stu, sv, zf + 0.001, zf + 0.06, 0.21, 0.05, segs=16, mat_idx=I_DRK)
                add_cyl_uv(bm, uv, stu, sv, zf + 0.062, zf + 0.61, 0.024, segs=14, mat_idx=I_CRM)
                add_torus_uv(bm, uv, stu, sv, zf + 0.24, 0.18, 0.011, maj_segs=20, min_segs=8, mat_idx=I_CRM)
                # 4 radial chrome spokes connecting foot-ring solidly to central stem (0 floating!)
                add_cyl_uv(bm, uv, zf + 0.24, sv, stu - 0.175, stu + 0.175, 0.008, segs=8, mat_idx=I_CRM, axis='U')
                add_cyl_uv(bm, uv, stu, zf + 0.24, sv - 0.175, sv + 0.175, 0.008, segs=8, mat_idx=I_CRM, axis='V')
                add_cyl_uv(bm, uv, stu, sv, zf + 0.612, zf + 0.67, 0.175, 0.175, segs=20, mat_idx=I_NVY)

    # -------------------------------------------------------------------------
    # Helper: 6-ft Chemical Fume Hood w/ Double Steel Base Doors, Chrome Pulls,
    #         Glass Sash, Utility Knobs & ZERO-BLEED 'FLAMMABLE' Placard!
    # -------------------------------------------------------------------------
    def add_chemical_fume_hood(cu, v_back):
        """Facing -V (South) against North Chemistry Lab wall (v_back = +15.02)."""
        u0, u1 = cu - 0.92, cu + 0.92
        v0, v1 = v_back - 0.88, v_back
        # Recessed base cabinet w/ twin steel doors, vent louvers & chrome pulls
        add_box_uv(bm, uv, u0, u1, v0 + 0.02, v1, zf + 0.001, zf + 0.88, I_TAU)
        for da, db in [(u0 + 0.04, cu - 0.02), (cu + 0.02, u1 - 0.04)]:
            add_box_uv(bm, uv, da, db, v0 - 0.012, v0 + 0.018, zf + 0.10, zf + 0.84, I_TAU)
            # Chrome vertical handle
            hu = db - 0.07 if da < cu else da + 0.07
            add_cyl_uv(bm, uv, hu, v0 - 0.032, zf + 0.62, zf + 0.78, 0.009, segs=10, mat_idx=I_CRM)
            # Vent louver slots (9mm proud of door front -> 0 SAT!)
            for lv in range(3):
                add_box_uv(bm, uv, da + 0.12, db - 0.12, v0 - 0.021, v0 - 0.013, zf + 0.16 + lv * 0.035, zf + 0.175 + lv * 0.035, I_DRK)
        # ZERO-BLEED 'FLAMMABLE / KEEP FIRE AWAY' placard on right door (10mm proud -> 0 SAT, 0 mirrored back UVs!)
        add_box_uv(bm, uv, cu + 0.16, cu + 0.74, v0 - 0.022, v0 - 0.013, zf + 0.36, zf + 0.62, I_TPST,
                   custom_uv_face=(2, 0.025, 0.475, 0.278, 0.474, False), back_mat_idx=I_TAU)
        # Black epoxy recessed work surface
        add_box_uv(bm, uv, u0 - 0.01, u1 + 0.01, v0 - 0.02, v1, zf + 0.882, zf + 0.93, I_EPX)
        # Side & rear upper hood enclosure (stop cleanly at 2.148 below canopy -> 0 SAT!) + top baffle canopy
        add_box_uv(bm, uv, u0, u0 + 0.16, v0, v1, zf + 0.932, zf + 2.148, I_TAU)
        add_box_uv(bm, uv, u1 - 0.16, u1, v0, v1, zf + 0.932, zf + 2.148, I_TAU)
        add_box_uv(bm, uv, u0 + 0.162, u1 - 0.162, v1 - 0.10, v1 - 0.008, zf + 0.932, zf + 2.148, I_WHT)
        add_box_uv(bm, uv, u0, u1, v0, v1, zf + 2.150, zf + 2.98, I_TAU)
        # Glass sash raised to working height (Z = zf+1.48..2.14) + stainless handle bar
        add_box_uv(bm, uv, u0 + 0.165, u1 - 0.165, v0 + 0.04, v0 + 0.06, zf + 1.48, zf + 2.14, I_GLS)
        add_box_uv(bm, uv, u0 + 0.165, u1 - 0.165, v0 + 0.02, v0 + 0.07, zf + 1.44, zf + 1.478, I_STL)
        # Color-coded utility valves on side posts (axis='V' uses u=center_u, v=center_z!)
        for kv, col_m in [(zf + 1.12, I_GRN), (zf + 1.24, I_CYN), (zf + 1.36, I_AMB)]:
            add_cyl_uv(bm, uv, u0 + 0.08, kv, v0 - 0.035, v0 - 0.002, 0.016, segs=10, mat_idx=col_m, axis='V')
        add_cyl_uv(bm, uv, cu - 0.30, v0 + 0.42, zf + 0.932, zf + 1.14, 0.055, 0.025, segs=18, mat_idx=I_AMB)
        add_cyl_uv(bm, uv, cu + 0.25, v0 + 0.48, zf + 0.932, zf + 1.16, 0.050, 0.022, segs=18, mat_idx=I_CYN)

    # -------------------------------------------------------------------------
    # Helper: 3-Module Stacked UHPLC / Ion-Chromatography Instrument Bench
    # -------------------------------------------------------------------------
    def add_instrument_bench(u0, u1, cv):
        v0, v1 = cv - 0.45, cv + 0.45
        # Articulated steel instrument bench w/ dark recessed toe-kick, doors, drawers & chrome pulls on BOTH sides (R01-F04!)
        add_box_uv(bm, uv, u0 + 0.08, u1 - 0.08, v0 + 0.08, v1 - 0.08, zf + 0.001, zf + 0.10, I_DRK)
        add_box_uv(bm, uv, u0 + 0.03, u1 - 0.03, v0 + 0.03, v1 - 0.03, zf + 0.102, zf + 0.87, I_TAU)
        n_bays = max(3, int((u1 - u0) / 0.90))
        bw = (u1 - u0 - 0.12) / n_bays
        for k in range(n_bays):
            bu0 = u0 + 0.06 + k * bw
            for sv, sgn in [(v0 + 0.015, -1), (v1 - 0.015, 1)]:
                add_box_uv(bm, uv, bu0 + 0.02, bu0 + bw - 0.02, sv - 0.012, sv + 0.012, zf + 0.70, zf + 0.84, I_TAU)
                add_box_uv(bm, uv, bu0 + 0.02, bu0 + bw - 0.02, sv - 0.012, sv + 0.012, zf + 0.14, zf + 0.68, I_TAU)
                add_box_uv(bm, uv, bu0 + 0.34 * bw, bu0 + 0.66 * bw, sv + sgn * 0.014, sv + sgn * 0.028, zf + 0.76, zf + 0.78, I_CRM)
                add_box_uv(bm, uv, bu0 + 0.34 * bw, bu0 + 0.66 * bw, sv + sgn * 0.014, sv + sgn * 0.028, zf + 0.56, zf + 0.58, I_CRM)
        add_box_uv(bm, uv, u0, u1, v0, v1, zf + 0.872, zf + 0.915, I_EPX)
        # Two 3-module stacked UHPLC / IC analytical towers
        for tu in (u0 + 0.85, u1 - 1.10):
            for m_idx, (zb, zt) in enumerate([(0.917, 1.12), (1.125, 1.33), (1.335, 1.54)]):
                add_box_uv(bm, uv, tu - 0.28, tu + 0.28, cv - 0.28, cv + 0.28, zf + zb, zf + zt, I_WHT)
                # Front dark bezel + cyan LCD readout (9mm proud -> 0 SAT!) + green status LED (u=center_u, v=center_z!)
                add_box_uv(bm, uv, tu - 0.22, tu + 0.22, cv - 0.292, cv - 0.282, zf + zb + 0.04, zf + zt - 0.04, I_DRK)
                if m_idx == 2:
                    add_box_uv(bm, uv, tu - 0.16, tu + 0.04, cv - 0.301, cv - 0.293, zf + zb + 0.06, zf + zt - 0.06, I_LCD)
                add_cyl_uv(bm, uv, tu + 0.16, zf + zb + 0.10, cv - 0.302, cv - 0.293, 0.010, segs=8, mat_idx=I_LGR, axis='V')
            # Top stainless solvent bottle tray + 3 mobile-phase bottles
            add_box_uv(bm, uv, tu - 0.26, tu + 0.26, cv - 0.22, cv + 0.22, zf + 1.542, zf + 1.57, I_STL)
            for bu, bm_i in [(-0.14, I_AMB), (0.0, I_CYN), (0.14, I_GLS)]:
                add_cyl_uv(bm, uv, tu + bu, cv, zf + 1.572, zf + 1.76, 0.048, 0.042, segs=16, mat_idx=bm_i)
        # Lab workstation monitor in center of bench (9mm proud screen -> 0 SAT!)
        mu = 0.5 * (u0 + u1)
        add_box_uv(bm, uv, mu - 0.08, mu + 0.08, cv - 0.08, cv + 0.08, zf + 0.917, zf + 0.94, I_DRK)
        add_box_uv(bm, uv, mu - 0.02, mu + 0.02, cv - 0.02, cv + 0.02, zf + 0.942, zf + 0.998, I_DRK)
        add_box_uv(bm, uv, mu - 0.30, mu + 0.30, cv - 0.02, cv + 0.03, zf + 1.00, zf + 1.38, I_DRK)
        add_box_uv(bm, uv, mu - 0.27, mu + 0.27, cv - 0.029, cv - 0.021, zf + 1.03, zf + 1.35, I_LCD)

    # -------------------------------------------------------------------------
    # 1. NORTH WATER-QUALITY CHEMISTRY LAB (U = -9.60..+7.05, V = +8.32..+15.02)
    # -------------------------------------------------------------------------
    # 4 Chemical Fume Hoods along North Wall (V = +15.02)
    for cu in (-5.6, -2.6, 0.8, 3.8):
        add_chemical_fume_hood(cu, 15.02)
    # 3 Double-Sided Wet-Lab Island Benches (V = +11.15)
    add_lab_island_bench(-8.80, -4.40, 11.15, n_stools=4)
    add_lab_island_bench(-3.20, 1.20, 11.15, n_stools=4)
    add_lab_island_bench(2.40, 6.40, 11.15, n_stools=4)
    # Emergency Deluge Safety Shower & Eyewash Station w/ horizontal green supply arms (100% BFS grounded!)
    add_cyl_uv(bm, uv, -9.20, 14.30, zf + 0.001, zf + 2.42, 0.026, segs=12, mat_idx=I_GRN)
    add_cyl_uv(bm, uv, -9.20, zf + 2.38, 13.98, 14.30, 0.020, segs=10, mat_idx=I_GRN, axis='V')
    add_cyl_uv(bm, uv, -9.20, 14.00, zf + 2.26, zf + 2.38, 0.14, 0.04, segs=16, mat_idx=I_GRN)  # Shower drench head
    add_cyl_uv(bm, uv, -9.20, zf + 1.03, 14.00, 14.30, 0.016, segs=10, mat_idx=I_GRN, axis='V')
    add_cyl_uv(bm, uv, -9.20, 14.00, zf + 0.98, zf + 1.08, 0.16, 0.10, segs=16, mat_idx=I_STL)  # Eyewash bowl
    add_box_uv(bm, uv, -9.55, -8.85, 14.96, 15.02, zf + 1.45, zf + 1.85, I_TPST,
               custom_uv_face=(2, 0.025, 0.475, 0.025, 0.224, False), back_mat_idx=I_TAU)

    # -------------------------------------------------------------------------
    # 2. CENTRAL SOIL PHYSICS & UHPLC INSTRUMENTATION LAB (U = -9.6..+7.05, V = -8.45..+5.45)
    # -------------------------------------------------------------------------
    # 3 Articulated UHPLC / Soil Physics Instrument Benches (V = +2.45)
    add_instrument_bench(-8.80, -4.40, 2.45)
    add_instrument_bench(-3.20, 1.20, 2.45)
    add_instrument_bench(2.40, 6.40, 2.45)
    # 2 Wet Soil-Preparation Island Benches w/ hollow epoxy sinks (V = -3.10)
    add_lab_island_bench(-8.60, -2.60, -3.10, n_stools=4)
    add_lab_island_bench(-0.80, 5.40, -3.10, n_stools=4)
    # 3 Heavy-Duty Laboratory Soil-Drying Ovens along South wall (handles anchored via standoffs -> 0 floating!)
    for ou in (-8.2, -6.8, -1.8):
        add_box_uv(bm, uv, ou - 0.52, ou + 0.52, -8.40, -7.52, zf + 0.001, zf + 1.75, I_TAU)
        add_box_uv(bm, uv, ou - 0.44, ou + 0.44, -7.518, -7.47, zf + 0.22, zf + 1.56, I_STL)
        add_cyl_uv(bm, uv, ou + 0.36, -7.435, zf + 0.80, zf + 1.15, 0.011, segs=10, mat_idx=I_CRM)
        for pz_o in (zf + 0.83, zf + 1.12):
            add_cyl_uv(bm, uv, ou + 0.36, pz_o, -7.472, -7.435, 0.008, segs=8, mat_idx=I_CRM, axis='V')
        add_box_uv(bm, uv, ou - 0.36, ou + 0.08, -7.518, -7.508, zf + 1.60, zf + 1.70, I_LCD)

    # -------------------------------------------------------------------------
    # 3. MEN'S & WOMEN'S MUSEUM-GRADE ADA RESTROOMS (U = 15.70..20.68, V = -24.10..-16.90)
    #    - Closed honey-oak shaker vanities hiding sink undersides
    #    - True carved hollow porcelain sinks + chrome gooseneck faucets + framed mirrors w/ LED bars
    #    - 50-deg ajar hinged stall doors on twin chrome barrel hinges
    #    - Smooth 24-seg contoured commercial toilets w/ 24-seg seat rings & Sloan flushometers
    #    - Rear + side brushed-stainless ADA grab bars w/ wall escutcheons!
    # -------------------------------------------------------------------------
    def build_ada_restroom(v_south_w, v_north_w):
        # Closed Honey-Oak Shaker Vanity along East Wall (U = 19.95..20.66, spanning 2.0m N-S)
        vm = 0.5 * (v_south_w + v_north_w)
        vy0, vy1 = vm - 0.95, vm + 0.95
        add_box_uv(bm, uv, 20.02, 20.66, vy0, vy1, zf + 0.001, zf + 0.80, I_OAK)
        # Closed shaker door fronts & chrome pulls facing -U (West)
        for dy0, dy1 in [(vy0 + 0.04, vm - 0.02), (vm + 0.02, vy1 - 0.04)]:
            add_box_uv(bm, uv, 19.99, 20.018, dy0, dy1, zf + 0.10, zf + 0.76, I_OAK)
            add_cyl_uv(bm, uv, 19.972, dy0 + 0.12 if dy0 > vm else dy1 - 0.12, zf + 0.54, zf + 0.70, 0.008, segs=8, mat_idx=I_CRM)
        # Limestone countertop w/ 2 TRUE CARVED HOLLOW PORCELAIN BASINS!
        add_hollow_sink_counter(bm, uv, 19.96, 20.68, vy0, vm - 0.002, zf + 0.802, zf + 0.845,
                                20.12, 20.52, vm - 0.72, vm - 0.24, depth=0.15,
                                mat_counter=I_STN, mat_basin=I_PRC, mat_drain=I_CRM)
        add_hollow_sink_counter(bm, uv, 19.96, 20.68, vm + 0.002, vy1, zf + 0.802, zf + 0.845,
                                20.12, 20.52, vm + 0.24, vm + 0.72, depth=0.15,
                                mat_counter=I_STN, mat_basin=I_PRC, mat_drain=I_CRM)
        # Chrome gooseneck faucets, articulated glass/chrome pump soap dispensers, flush mirror & LED bar (0 floating!)
        for sv in (vm - 0.48, vm + 0.48):
            add_cyl_uv(bm, uv, 20.58, sv, zf + 0.847, zf + 1.06, 0.012, segs=10, mat_idx=I_CRM)
            add_cyl_uv(bm, uv, zf + 1.06, sv, 20.40, 20.58, 0.010, segs=10, mat_idx=I_CRM, axis='U')
            # Articulated countertop soap dispenser (bottle + chrome collar + pump spout, R01-F04!)
            add_cyl_uv(bm, uv, 20.54, sv + 0.22, zf + 0.847, zf + 0.96, 0.032, 0.028, segs=14, mat_idx=I_CYN)
            add_cyl_uv(bm, uv, 20.54, sv + 0.22, zf + 0.962, zf + 1.01, 0.014, segs=10, mat_idx=I_CRM)
            add_cyl_uv(bm, uv, zf + 1.00, sv + 0.22, 20.48, 20.54, 0.007, segs=8, mat_idx=I_CRM, axis='U')
        # Large framed restroom mirror w/ overhead LED vanity bar mounted flush against East drywall liner (U=20.715 -> 2mm clear!)
        add_box_uv(bm, uv, 20.665, 20.713, vy0 + 0.06, vy1 - 0.06, zf + 1.08, zf + 2.04, I_STL)
        add_box_uv(bm, uv, 20.656, 20.663, vy0 + 0.11, vy1 - 0.11, zf + 1.13, zf + 1.99, I_GLS)
        add_box_uv(bm, uv, 20.615, 20.713, vy0 + 0.20, vy1 - 0.20, zf + 2.10, zf + 2.16, I_LED)
        # Stainless wall-mounted paper-towel dispenser flush against East drywall liner (U=20.715!)
        add_box_uv(bm, uv, 20.555, 20.713, vy0 - 0.46, vy0 - 0.14, zf + 1.15, zf + 1.58, I_STL)

        # ADA Privacy Stall Enclosure on South/West corner (U = 16.05..18.25, V = v_south_w+0.08..v_south_w+1.72)
        u_st0, u_st1 = 16.10, 18.25
        v_st0, v_st1 = v_south_w + 0.08, v_south_w + 1.72
        # Stall pilaster posts grounded to floor + brushed-taupe phenolic side divider panel
        add_box_uv(bm, uv, u_st1 - 0.06, u_st1, v_st1 - 0.06, v_st1, zf + 0.001, zf + 2.15, I_STL)
        add_box_uv(bm, uv, u_st0, u_st0 + 0.06, v_st1 - 0.06, v_st1, zf + 0.001, zf + 2.15, I_STL)
        add_box_uv(bm, uv, u_st1 - 0.04, u_st1, v_st0 + 0.02, v_st1 - 0.062, zf + 0.30, zf + 1.96, I_TAU)
        # 50-DEG AJAR HINGED STALL DOOR ON TWIN CHROME BARREL HINGES (starts 20mm past hinge barrel -> 0 SAT!)
        door_w = 0.86
        hx, hy = u_st1 - 0.062, v_st1 - 0.03
        for hz in (zf + 0.55, zf + 1.72):
            add_cyl_uv(bm, uv, hx, hy, hz - 0.045, hz + 0.045, 0.014, segs=12, mat_idx=I_CRM)
        ang = math.radians(-130.0)  # Swung 50 deg inward from closed (-U) direction!
        dc_u = hx + (0.020 + 0.5 * door_w) * math.cos(ang)
        dc_v = hy + (0.020 + 0.5 * door_w) * math.sin(ang)
        add_rotated_box_uv(bm, uv, dc_u, dc_v, zf + 1.13, door_w, 0.036, 1.66, yaw_deg=-130.0, mat_idx=I_TAU)

        # Smooth 24-segment Contoured Commercial Porcelain Toilet + Seat Ring + Prominent Sloan Chrome Flushometer & TP Dispenser (R01-F04!)
        tu, tv = 17.42, v_st0 + 0.44
        add_cyl_uv(bm, uv, tu, tv, zf + 0.001, zf + 0.24, 0.14, 0.11, segs=24, mat_idx=I_PRC)      # Base pedestal
        add_cyl_uv(bm, uv, tu, tv + 0.06, zf + 0.242, zf + 0.41, 0.13, 0.195, segs=24, mat_idx=I_PRC)  # Contoured bowl
        add_torus_uv(bm, uv, tu, tv + 0.07, zf + 0.425, 0.17, 0.022, maj_segs=24, min_segs=10, mat_idx=I_PRC, scale_u=0.92, scale_v=1.18)
        # Prominent Sloan commercial chrome flushometer valve + wall supply stub + chrome escutcheon + toilet spud drop (100% visible!)
        add_cyl_uv(bm, uv, tu, v_st0 + 0.14, zf + 0.36, zf + 0.90, 0.024, segs=14, mat_idx=I_CRM)
        add_cyl_uv(bm, uv, tu, zf + 0.90, v_south_w - 0.010, v_st0 + 0.14, 0.020, segs=12, mat_idx=I_CRM, axis='V')
        add_cyl_uv(bm, uv, tu, zf + 0.90, v_south_w + 0.001, v_south_w + 0.025, 0.044, segs=14, mat_idx=I_CRM, axis='V')  # Wall escutcheon
        add_cyl_uv(bm, uv, tu, zf + 0.38, v_st0 + 0.14, tv - 0.08, 0.020, segs=12, mat_idx=I_CRM, axis='V')
        add_cyl_uv(bm, uv, tu, v_st0 + 0.14, zf + 0.902, zf + 0.99, 0.044, segs=16, mat_idx=I_CRM)                       # Top valve body
        add_cyl_uv(bm, uv, zf + 0.92, v_st0 + 0.14, tu + 0.045, tu + 0.18, 0.013, segs=10, mat_idx=I_CRM, axis='U')      # Flush handle
        # Brushed-stainless twin-roll Toilet Paper Dispenser mounted cleanly on stall side panel (u_st1 - 0.042, R01-F04!)
        add_box_uv(bm, uv, u_st1 - 0.16, u_st1 - 0.042, v_st0 + 0.62, v_st0 + 0.94, zf + 0.62, zf + 0.80, I_STL)
        # Brushed-stainless Rear & Side ADA Grab Bars with Wall Escutcheons anchored straight into wall (v_south_w)!
        add_cyl_uv(bm, uv, zf + 0.88, v_south_w + 0.07, tu - 0.45, tu + 0.45, 0.018, segs=12, mat_idx=I_STL, axis='U')
        for gu in (tu - 0.45, tu + 0.45):
            add_cyl_uv(bm, uv, gu, zf + 0.88, v_south_w - 0.005, v_south_w + 0.07, 0.036, 0.018, segs=12, mat_idx=I_STL, axis='V')
        add_cyl_uv(bm, uv, u_st1 - 0.09, zf + 0.88, v_st0 + 0.28, v_st0 + 1.32, 0.018, segs=12, mat_idx=I_STL, axis='V')
        for gv in (v_st0 + 0.28, v_st0 + 1.32):
            add_cyl_uv(bm, uv, zf + 0.88, gv, u_st1 - 0.09, u_st1 - 0.038, 0.018, 0.036, segs=12, mat_idx=I_STL, axis='U')

    build_ada_restroom(-20.38, -16.92)  # Men's ADA Restroom
    build_ada_restroom(-24.08, -20.56)  # Women's ADA Restroom

    finish_mesh("NSERL_Interior_Labs_Restrooms", bm, mats, root, col)


# =============================================================================
# 9. SOIL CORE ARCHIVE & PUMP / DEIONIZED-WATER TANK RECIRCULATION PLANT
# =============================================================================
def build_archive_and_pump_plant(M, root, col):
    """Build Soil Core Archive racks + Pump & Twin Deionized-Water Holding Tank Plant."""
    mats = [
        M["steel_dark"], M["steel_grey"], M["stainless"], M["pipe_blue"], M["pipe_red"],
        M["safety_yellow"], M["book_tan"], M["soil_bed"], M["concrete"], M["lab_taupe"], M["lcd_cyan"],
    ]
    I_DRK, I_GRY, I_STL, I_PBL, I_PRD, I_YLW, I_BOX, I_SOL, I_CON, I_TAU, I_LCD = range(len(mats))

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    zf = Z_FIN

    # -------------------------------------------------------------------------
    # A. SOIL CORE ARCHIVE & SAMPLE STORAGE (U = -1.45..+7.05, V = -24.05..-8.75)
    # -------------------------------------------------------------------------
    # 4 heavy-duty steel archive racks stocked with labeled soil core boxes & sample totes
    for ru in (0.40, 2.50, 4.60, 6.20):
        for va, vb in [(-22.8, -16.8), (-14.8, -9.6)]:
            # 4 upright steel posts
            for du in (-0.36, 0.36):
                for dv in (va, vb):
                    add_box_uv(bm, uv, ru + du - 0.03, ru + du + 0.03, dv - 0.03, dv + 0.03, zf + 0.001, zf + 2.38, I_DRK)
            # 4 steel shelves stocked with soil core archive boxes
            for s in range(4):
                sz = zf + 0.30 + s * 0.54
                add_box_uv(bm, uv, ru - 0.36, ru + 0.36, va, vb, sz, sz + 0.032, I_GRY)
                bv = va + 0.14
                idx = s * 7 + int(ru * 3)
                while bv < vb - 0.45:
                    bm_i = [I_BOX, I_TAU, I_SOL][idx % 3]
                    add_box_uv(bm, uv, ru - 0.30, ru + 0.30, bv, bv + 0.38, sz + 0.034, sz + 0.30, bm_i)
                    bv += 0.46
                    idx += 1

    # -------------------------------------------------------------------------
    # B. PUMP, DEIONIZED-WATER TANK & RECIRCULATION PLANT (U = -19.7..-1.8, V = -24.0..-8.8)
    # -------------------------------------------------------------------------
    # Twin Large Stainless Deionized-Water Holding & Sedimentation Tanks (in SW M2 notch & east plant)
    for tu, tv in [(-16.4, -20.2), (-12.8, -20.2), (-6.8, -19.8)]:
        # Concrete housekeeping pad
        add_box_uv(bm, uv, tu - 1.25, tu + 1.25, tv - 1.25, tv + 1.25, zf + 0.001, zf + 0.16, I_CON)
        # Main brushed-stainless vertical tank cylinder (Ø 2.10 m x 2.50 m H inside M2 ceiling!)
        add_cyl_uv(bm, uv, tu, tv, zf + 0.162, zf + 2.52, 1.05, 1.05, segs=28, mat_idx=I_STL)
        add_cyl_uv(bm, uv, tu, tv, zf + 2.522, zf + 2.74, 1.05, 0.70, segs=28, mat_idx=I_STL)  # Domed cap
        add_cyl_uv(bm, uv, tu, tv, zf + 2.742, zf + 2.86, 0.32, 0.32, segs=20, mat_idx=I_DRK)  # Top manway hatch
        # Blue supply & red return vertical risers tied to tank
        add_cyl_uv(bm, uv, tu + 1.18, tv - 0.35, zf + 0.162, zf + 2.65, 0.075, segs=14, mat_idx=I_PBL)
        add_cyl_uv(bm, uv, tu + 1.18, tv + 0.35, zf + 0.162, zf + 2.65, 0.075, segs=14, mat_idx=I_PRD)

    # Overhead blue deionized-water supply & red return piping headers linking tanks to High-Bay Flumes!
    add_cyl_uv(bm, uv, zf + 2.62, -20.55, -16.8, -5.2, 0.085, segs=14, mat_idx=I_PBL, axis='U')
    add_cyl_uv(bm, uv, zf + 2.62, -19.85, -16.8, -5.2, 0.085, segs=14, mat_idx=I_PRD, axis='U')

    # Twin Centrifugal Booster Pumps on concrete skids w/ steel mounting feet (0 floating!)
    for pu in (-6.2, -4.2):
        add_box_uv(bm, uv, pu - 0.65, pu + 0.65, -13.6, -12.4, zf + 0.001, zf + 0.16, I_CON)
        add_box_uv(bm, uv, pu - 0.44, pu + 0.38, -13.18, -12.82, zf + 0.162, zf + 0.24, I_DRK)              # Pump mounting cradle
        add_cyl_uv(bm, uv, zf + 0.44, -13.0, pu - 0.48, pu + 0.10, 0.24, segs=18, mat_idx=I_PBL, axis='U')  # Motor
        add_cyl_uv(bm, uv, zf + 0.44, -13.0, pu + 0.12, pu + 0.42, 0.30, segs=18, mat_idx=I_DRK, axis='U')  # Impeller volute
        add_cyl_uv(bm, uv, pu + 0.28, -13.0, zf + 0.74, zf + 2.62, 0.068, segs=14, mat_idx=I_PBL)           # Discharge riser

    # Electrical Switchgear & Pump Control Cabinets along East wall of Plant (U = -2.45..-1.75)
    for cv in (-10.8, -12.2, -17.6, -19.0):
        add_box_uv(bm, uv, -2.40, -1.76, cv - 0.58, cv + 0.58, zf + 0.001, zf + 2.15, I_GRY)
        add_box_uv(bm, uv, -2.42, -2.402, cv - 0.46, cv + 0.46, zf + 1.45, zf + 1.85, I_LCD)
        add_box_uv(bm, uv, -2.43, -2.402, cv - 0.48, cv + 0.48, zf + 0.25, zf + 1.30, I_DRK)

    finish_mesh("NSERL_Archive_And_Pump_Plant", bm, mats, root, col)


# =============================================================================
# 10. HERO WEST HIGH-BAY HYDRAULIC FLUME, RAINFALL SIMULATOR HALL & 12-M DROP TOWER
# =============================================================================
def build_highbay_flume_and_drop_tower(M, root, col):
    """Build the iconic NSERL West High-Bay Hydraulic Flume Hall, Overhead Bridge Crane,
    12-m Open Rainfall Drop Tower Shaft w/ Suspended Nozzle Manifold, Mezzanine & Soil-Bin Bay."""
    mats = [
        M["steel_dark"], M["steel_grey"], M["stainless"], M["safety_yellow"],
        M["pipe_blue"], M["pipe_red"], M["brass"], M["soil_bed"],
        M["water_runoff"], M["acrylic"], M["concrete"], M["screen_dark"],
        M["lcd_cyan"], M["oak"], M["book_tan"], M["troffer_led"],
    ]
    (I_DRK, I_GRY, I_STL, I_YLW, I_PBL, I_PRD, I_BRS, I_SOL,
     I_WAT, I_ACR, I_CON, I_SCR, I_LCD, I_OAK, I_TAN, I_LED) = range(len(mats))

    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    zf = Z_FLOOR + 0.002  # High-bay concrete floor (+0.102 m)

    # -------------------------------------------------------------------------
    # A. SAFETY-YELLOW DOUBLE-GIRDER OVERHEAD BRIDGE CRANE (Z = +5.65 m)
    # -------------------------------------------------------------------------
    # Crane runway steel columns & I-beam rails along West (U=-30.95) & East (U=-10.40) walls
    for cv in (-14.0, -6.0, 2.0, 10.0, 18.0, 23.0):
        add_box_uv(bm, uv, -31.18, -30.86, cv - 0.16, cv + 0.16, zf, 5.40, I_DRK)
        if cv >= 3.0 or cv <= -3.0:
            add_box_uv(bm, uv, -10.50, -10.18, cv - 0.16, cv + 0.16, zf, 5.40, I_DRK)
    # Continuous runway rails at Z = +5.40..+5.64 m
    add_box_uv(bm, uv, -31.14, -30.86, -15.0, 23.8, 5.402, 5.64, I_DRK)
    add_box_uv(bm, uv, -10.50, -10.22, 2.6, 23.8, 5.402, 5.64, I_DRK)
    add_box_uv(bm, uv, -10.50, -10.22, -15.0, -2.0, 5.402, 5.64, I_DRK)

    # End trucks riding on runway rails (5.642..5.82) + Twin Safety-Yellow Box Bridge Girders ABOVE trucks (5.822..6.24 -> 0 SAT!)
    add_box_uv(bm, uv, -31.14, -30.82, 9.85, 11.95, 5.642, 5.820, I_DRK)
    add_box_uv(bm, uv, -10.54, -10.22, 9.85, 11.95, 5.642, 5.820, I_DRK)
    for gv in (10.35, 11.45):
        add_box_uv(bm, uv, -31.10, -10.24, gv - 0.18, gv + 0.18, 5.822, 6.240, I_YLW)
    # Central Hoist Trolley + Cable Drum + Vertical Wire Rope + Safety-Yellow Lifting Hook Block!
    tu, tv = -20.8, 10.90
    add_box_uv(bm, uv, tu - 0.72, tu + 0.72, tv - 0.68, tv + 0.68, 6.242, 6.310, I_DRK)
    add_cyl_uv(bm, uv, 6.02, tv, tu - 0.45, tu + 0.45, 0.21, segs=18, mat_idx=I_YLW, axis='U')
    for cu in (tu - 0.14, tu + 0.14):
        add_cyl_uv(bm, uv, cu, tv, 4.35, 5.82, 0.012, segs=8, mat_idx=I_STL)
    add_box_uv(bm, uv, tu - 0.22, tu + 0.22, tv - 0.12, tv + 0.12, 4.02, 4.348, I_YLW)  # Hook block
    add_cyl_uv(bm, uv, tu, tv, 3.84, 4.018, 0.032, 0.018, segs=12, mat_idx=I_DRK)      # Forged hook

    # -------------------------------------------------------------------------
    # B. HERO CENTERPIECE 1: TWO PARALLEL 10-METER TILTING HYDRAULIC SOIL-EROSION FLUMES
    #    Directly inspired by USDA-ARS NSERL photo S03 (K7567-11)!
    #    Positioned at V_center = +8.5 m and V_center = +15.8 m, U = -26.0 .. -15.5 m (10.5 m long!),
    #    tilted 6.0 deg downslope toward West (-U) drainage trench!
    # -------------------------------------------------------------------------
    def add_tilting_hydraulic_flume(cu, cv, length=10.4, width=1.85, slope_deg=6.0):
        """10.4 m long variable-slope tilting soil-erosion flume w/ acrylic sides,
        silt-loam soil bed, glistening runoff sheet, hydraulic A-frame jacks & oscillating rainfall gantry!"""
        # Pitch tilted +6 deg (East end +U higher at Z~1.85m, West end -U lower at Z~0.76m!)
        z_mid = zf + 1.24
        # 4 dark-steel A-frame leg pedestals + hydraulic screw-jack columns supporting flume underside cleanly (0 floating!)
        for frac in (-0.38, -0.13, 0.13, 0.38):
            lu = cu + frac * length
            z_beam = z_mid + (frac * length) * math.tan(math.radians(slope_deg)) - 0.105
            # Heavy steel A-frame cross-base grounded on slab
            add_box_uv(bm, uv, lu - 0.12, lu + 0.12, cv - 0.96, cv + 0.96, zf, zf + 0.08, I_DRK)
            for sv in (cv - 0.78, cv + 0.78):
                # Twin vertical hydraulic jack cylinders stopping cleanly at z_beam - 0.082 below cross-beam -> 0 SAT!
                add_cyl_uv(bm, uv, lu, sv, zf + 0.082, z_beam * 0.56, 0.065, segs=14, mat_idx=I_DRK)
                add_cyl_uv(bm, uv, lu, sv, z_beam * 0.562, z_beam - 0.082, 0.042, segs=14, mat_idx=I_STL)
            # Cross-beam tying left & right jack heads solidly against tilted trough bottom!
            add_box_uv(bm, uv, lu - 0.09, lu + 0.09, cv - 0.86, cv + 0.86, z_beam - 0.08, z_beam, I_DRK)

        # Tilted stainless-steel flume chassis trough (pitch = -slope_deg so +U is higher!)
        pitch = -slope_deg
        # Main stainless trough floor plate
        add_rotated_box_uv(bm, uv, cu, cv, z_mid - 0.06, length, width, 0.10, pitch_deg=pitch, mat_idx=I_STL)
        # Packed dark agricultural Miami Silt Loam soil bed seated squarely on trough floor (0 floating!)
        add_rotated_box_uv(bm, uv, cu, cv, z_mid + 0.110, length - 0.30, width - 0.14, 0.24, pitch_deg=pitch, mat_idx=I_SOL, uv_scale=0.6)
        # Glistening narrow central rill runoff water stream seated on soil bed (0 floating!)
        add_rotated_box_uv(bm, uv, cu, cv, z_mid + 0.237, length - 0.34, width * 0.38, 0.012, pitch_deg=pitch, mat_idx=I_WAT)
        # Crystal-clear Acrylic side observation walls seated cleanly onto stainless trough floor + top stainless rails!
        for sv in (cv - 0.5 * width + 0.03, cv + 0.5 * width - 0.03):
            add_rotated_box_uv(bm, uv, cu, sv, z_mid + 0.210, length - 0.12, 0.024, 0.44, pitch_deg=pitch, mat_idx=I_ACR)
            add_rotated_box_uv(bm, uv, cu, sv, z_mid + 0.445, length, 0.055, 0.032, pitch_deg=pitch, mat_idx=I_STL)
        # Upslope (East) Stainless Inflow Headbox Weir + Blue Supply Pipe
        ue = cu + 0.5 * length + 0.24
        ze = z_mid + 0.5 * length * math.tan(math.radians(slope_deg))
        add_box_uv(bm, uv, ue - 0.22, ue + 0.36, cv - 0.5 * width, cv + 0.5 * width, zf, ze + 0.46, I_STL)
        add_cyl_uv(bm, uv, ue + 0.48, cv, zf, ze + 0.30, 0.070, segs=14, mat_idx=I_PBL)
        # Downslope (West) V-Notch Sediment Runoff Chute & Twin Collection Drums!
        uw = cu - 0.5 * length - 0.28
        zw = z_mid - 0.5 * length * math.tan(math.radians(slope_deg))
        add_box_uv(bm, uv, uw - 0.35, uw + 0.26, cv - 0.48, cv + 0.48, zw - 0.14, zw + 0.12, I_STL)
        for dv in (cv - 0.38, cv + 0.38):
            add_cyl_uv(bm, uv, uw - 0.42, dv, zf, zf + 0.68, 0.24, 0.24, segs=20, mat_idx=I_PBL)  # Sampling barrel

        # Overhead Galvanized Steel Oscillating-Nozzle Rainfall Simulator Gantry (Z = +4.45 m!)
        g_z = zf + 4.35
        for gu in (cu - 4.6, cu, cu + 4.6):
            for gv in (cv - 1.38, cv + 1.38):
                add_box_uv(bm, uv, gu - 0.06, gu + 0.06, gv - 0.06, gv + 0.06, zf, g_z, I_GRY)
            add_box_uv(bm, uv, gu - 0.06, gu + 0.06, cv - 1.44, cv + 1.44, g_z + 0.002, g_z + 0.14, I_GRY)
        # Longitudinal rainfall boom rails + Blue deionized-water feed manifold + 9 Brass VeeJet 80100 Nozzles (all BFS grounded!)
        for gv in (cv - 0.55, cv + 0.55):
            add_box_uv(bm, uv, cu - 4.8, cu + 4.8, gv - 0.05, gv + 0.05, g_z - 0.12, g_z - 0.002, I_STL)
        # Cross hanger straps connecting blue feed manifold directly to overhead boom rails!
        for hu in (cu - 4.2, cu, cu + 4.2):
            add_box_uv(bm, uv, hu - 0.03, hu + 0.03, cv - 0.54, cv + 0.54, g_z - 0.16, g_z - 0.122, I_STL)
        add_cyl_uv(bm, uv, g_z - 0.205, cv, cu - 4.7, cu + 4.7, 0.042, segs=14, mat_idx=I_PBL, axis='U')
        for k in range(9):
            nu = cu - 4.2 + k * 1.05
            add_box_uv(bm, uv, nu - 0.04, nu + 0.04, cv - 0.58, cv + 0.58, g_z - 0.295, g_z - 0.250, I_DRK)
            add_cyl_uv(bm, uv, nu, cv, g_z - 0.39, g_z - 0.285, 0.024, 0.012, segs=12, mat_idx=I_BRS)  # Brass VeeJet nozzle (10mm embed -> 0 SAT!)

    add_tilting_hydraulic_flume(cu=-20.6, cv=8.4, length=10.2, width=1.85, slope_deg=6.0)
    add_tilting_hydraulic_flume(cu=-20.6, cv=16.2, length=10.2, width=1.85, slope_deg=5.0)

    # -------------------------------------------------------------------------
    # C. HERO CENTERPIECE 2: 12-METER OPEN RAINFALL DROP TOWER SHAFT (M3)
    #    U = [-13.68, -10.14], V = [-1.52, +2.14], Clear Vertical Height to +11.45 m!
    # -------------------------------------------------------------------------
    # Floor-level stainless catchment test table + optical laser disdrometer bridge inside M3 base
    dt_u, dt_v = -11.92, 0.30
    for du in (-0.75, 0.75):
        for dv in (-0.75, 0.75):
            add_box_uv(bm, uv, dt_u + du - 0.04, dt_u + du + 0.04, dt_v + dv - 0.04, dt_v + dv + 0.04, zf, zf + 0.88, I_STL)
    add_box_uv(bm, uv, dt_u - 0.90, dt_u + 0.90, dt_v - 0.90, dt_v + 0.90, zf + 0.882, zf + 1.04, I_STL)
    add_box_uv(bm, uv, dt_u - 0.80, dt_u + 0.80, dt_v - 0.80, dt_v + 0.80, zf + 1.042, zf + 1.18, I_SOL)  # Target soil pan
    # Laser disdrometer sensor bridge seated cleanly ON TOP of stainless catchment table (zf+1.042 -> 0 SAT, 0 floating!)
    add_box_uv(bm, uv, dt_u - 0.88, dt_u - 0.80, dt_v - 0.06, dt_v + 0.06, zf + 1.042, zf + 1.56, I_DRK)
    add_box_uv(bm, uv, dt_u + 0.80, dt_u + 0.88, dt_v - 0.06, dt_v + 0.06, zf + 1.042, zf + 1.56, I_DRK)
    add_box_uv(bm, uv, dt_u - 0.798, dt_u + 0.798, dt_v - 0.05, dt_v + 0.05, zf + 1.48, zf + 1.56, I_YLW)

    # Vertical Blue Supply & Red Return Risers climbing 10.2 m straight up East wall of M3 shaft!
    add_cyl_uv(bm, uv, -10.35, -0.95, zf, 10.35, 0.055, segs=14, mat_idx=I_PBL)
    add_cyl_uv(bm, uv, -10.35, -0.65, zf, 10.35, 0.045, segs=14, mat_idx=I_PRD)
    # Suspended Multi-Tier Raindrop-Formation Nozzle Manifold at Z = +10.10 m (dramatic looking UP shaft!)
    z_man = 10.10
    # 4 vertical suspension steel rods hung from M3 roof slab (+11.45 m)
    for du in (-1.15, 1.15):
        for dv in (-1.15, 1.15):
            add_cyl_uv(bm, uv, dt_u + du, dt_v + dv, z_man + 0.10, Z_M3_SLAB_BOT - 0.002, 0.022, segs=10, mat_idx=I_STL)
    # Outer square steel manifold frame + 5x5 brass hypodermic raindrop-former array
    add_box_uv(bm, uv, dt_u - 1.25, dt_u + 1.25, dt_v - 1.25, dt_v - 1.12, z_man, z_man + 0.14, I_YLW)
    add_box_uv(bm, uv, dt_u - 1.25, dt_u + 1.25, dt_v + 1.12, dt_v + 1.25, z_man, z_man + 0.14, I_YLW)
    add_box_uv(bm, uv, dt_u - 1.25, dt_u - 1.12, dt_v - 1.11, dt_v + 1.11, z_man, z_man + 0.14, I_YLW)
    add_box_uv(bm, uv, dt_u + 1.12, dt_u + 1.25, dt_v - 1.11, dt_v + 1.11, z_man, z_man + 0.14, I_YLW)
    for k in range(5):
        mv = dt_v - 0.90 + k * 0.45
        # Weld blue manifold pipes directly into yellow square frame (dt_u ± 1.13 -> 0 floating!)
        add_cyl_uv(bm, uv, z_man + 0.06, mv, dt_u - 1.13, dt_u + 1.13, 0.026, segs=10, mat_idx=I_PBL, axis='U')
        for j in range(5):
            mu = dt_u - 0.90 + j * 0.45
            add_cyl_uv(bm, uv, mu, mv, z_man - 0.14, z_man + 0.04, 0.018, 0.009, segs=10, mat_idx=I_BRS)
    # High-level shaft inspection LED bars at Z = +11.35 m
    for lv in (-0.8, 1.4):
        add_box_uv(bm, uv, dt_u - 0.9, dt_u + 0.9, dt_v + lv - 0.14, dt_v + lv + 0.14, Z_M3_SLAB_BOT - 0.06, Z_M3_SLAB_BOT - 0.004, I_LED)

    # -------------------------------------------------------------------------
    # D. GUARDED STEEL OBSERVATION MEZZANINE (Z = +3.50 m) & GROUNDED INDUSTRIAL STAIR (R01-F03!)
    #    South deck ends cleanly at V = -9.80 so the 18-riser stair descends V = -9.80 -> -13.60,
    #    leaving 1.77 m of wide-open High-Bay walk-off floor before South brick wall V = -15.37!
    #    Supported by TWIN HEAVY DARK-STEEL DIAGONAL C-CHANNEL STRINGERS from slab to mezzanine!
    # -------------------------------------------------------------------------
    zm = 3.50
    v_mezz_s = -9.80
    # 6 steel support columns grounded on slab (cv_m = -6.75 cleanly clear of crane runway column at -6.0!)
    for cu_m in (-13.80, -10.30):
        for cv_m in (v_mezz_s + 0.12, -6.75, -2.15):
            add_box_uv(bm, uv, cu_m - 0.09, cu_m + 0.09, cv_m - 0.09, cv_m + 0.09, zf, zm - 0.16, I_DRK)
    # Mezzanine steel framing & diamond-plate deck
    add_box_uv(bm, uv, -13.92, -10.16, v_mezz_s, -2.02, zm - 0.158, zm, I_GRY)
    # Safety-yellow 2-rail pipe guardrails along West edge (U = -13.86) and North edge overlooking M3 (V = -2.08)
    for pv in (v_mezz_s + 0.06, -8.25, -6.70, -5.15, -3.60, -2.12):
        add_cyl_uv(bm, uv, -13.86, pv, zm + 0.002, zm + 1.028, 0.022, segs=10, mat_idx=I_YLW)
    add_cyl_uv(bm, uv, -13.86, zm + 1.050, v_mezz_s + 0.05, -2.10, 0.020, segs=10, mat_idx=I_YLW, axis='V')
    add_cyl_uv(bm, uv, -13.81, zm + 0.540, v_mezz_s + 0.05, -2.18, 0.018, segs=10, mat_idx=I_YLW, axis='V')
    add_cyl_uv(bm, uv, zm + 1.050, -2.08, -13.80, -10.22, 0.020, segs=10, mat_idx=I_YLW, axis='U')
    add_cyl_uv(bm, uv, zm + 0.540, -2.13, -13.76, -10.22, 0.018, segs=10, mat_idx=I_YLW, axis='U')
    for pu in (-12.60, -11.40, -10.24):
        add_cyl_uv(bm, uv, pu, -2.08, zm + 0.002, zm + 1.028, 0.022, segs=10, mat_idx=I_YLW)
    # South 2-rail safety-yellow pipe guardrails flanking stair opening (U = -12.60..-11.20)
    for pu_s in (-13.78, -12.64, -11.16, -10.22):
        add_cyl_uv(bm, uv, pu_s, v_mezz_s + 0.06, zm + 0.002, zm + 1.028, 0.022, segs=10, mat_idx=I_YLW)
    add_cyl_uv(bm, uv, zm + 1.050, v_mezz_s + 0.06, -13.78, -12.64, 0.020, segs=10, mat_idx=I_YLW, axis='U')
    add_cyl_uv(bm, uv, zm + 0.540, v_mezz_s + 0.11, -13.78, -12.64, 0.018, segs=10, mat_idx=I_YLW, axis='U')
    add_cyl_uv(bm, uv, zm + 1.050, v_mezz_s + 0.06, -11.16, -10.22, 0.020, segs=10, mat_idx=I_YLW, axis='U')
    add_cyl_uv(bm, uv, zm + 0.540, v_mezz_s + 0.11, -11.16, -10.22, 0.018, segs=10, mat_idx=I_YLW, axis='U')

    # 18-Riser Grounded Industrial Steel Stair (U = -12.55..-11.25, V = -9.80 -> -13.60; 1.77 m clear landing at bottom!)
    n_steps = 18
    v_top, v_bot = v_mezz_s, v_mezz_s - 3.80
    dv_s = (v_top - v_bot) / n_steps
    dz_s = (zm - zf) / n_steps
    stair_pitch = math.atan2(zm - zf, v_top - v_bot)
    c_sp, s_sp = math.cos(stair_pitch), math.sin(stair_pitch)

    def _add_tilted_v_bar(u_ctr, half_w, v0_b, z0_b, v1_b, z1_b, half_h, mat_i):
        nv_n, nz_n = -s_sp * half_h, c_sp * half_h
        pts = [
            uv_vec(u_ctr - half_w, v0_b - nv_n, z0_b - nz_n), uv_vec(u_ctr + half_w, v0_b - nv_n, z0_b - nz_n),
            uv_vec(u_ctr + half_w, v0_b + nv_n, z0_b + nz_n), uv_vec(u_ctr - half_w, v0_b + nv_n, z0_b + nz_n),
            uv_vec(u_ctr - half_w, v1_b - nv_n, z1_b - nz_n), uv_vec(u_ctr + half_w, v1_b - nv_n, z1_b - nz_n),
            uv_vec(u_ctr + half_w, v1_b + nv_n, z1_b + nz_n), uv_vec(u_ctr - half_w, v1_b + nv_n, z1_b + nz_n),
        ]
        vs_r = [bm.verts.new(p) for p in pts]
        q_r = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7), (1, 2, 6, 5)]
        fs_r = []
        for q in q_r:
            f = bm.faces.new([vs_r[idx_q] for idx_q in q])
            f.material_index = mat_i
            fs_r.append(f)
        bmesh.ops.recalc_face_normals(bm, faces=fs_r)
        set_box_uv(bm, fs_r, uv, scale=1.0)

    # TWIN HEAVY DARK-STEEL DIAGONAL C-CHANNEL STRINGERS running continuously from floor slab (Z=zf) to mezzanine beam (0 SAT, 0 floating!)
    for su_str in (-12.575, -11.225):
        # Floor anchor steel footplate
        add_box_uv(bm, uv, su_str - 0.055, su_str + 0.055, v_bot - 0.16, v_bot + 0.26, zf, zf + 0.08, I_DRK)
        # Main diagonal 260mm deep x 60mm wide C-channel steel stringer beam (13mm clear of treads -> 0 SAT, 0 floating!)
        _add_tilted_v_bar(su_str, 0.030, v_bot + 0.04, zf + 0.21, v_top + 0.02, zm - 0.10, 0.125, I_DRK)
        # Mid-span steel support post under stringer grounded to floor
        add_box_uv(bm, uv, su_str - 0.04, su_str + 0.04, 0.5 * (v_bot + v_top) - 0.04, 0.5 * (v_bot + v_top) + 0.04,
                   zf, 0.5 * (zf + zm) - 0.16, I_DRK)

    for i in range(n_steps):
        sv0 = v_bot + i * dv_s
        sv1 = sv0 + dv_s - 0.004
        sz1 = zf + (i + 1) * dz_s
        # Solid steel diamond-plate tread spanning squarely between the twin diagonal stringers (-12.532..-11.268)
        add_box_uv(bm, uv, -12.532, -11.268, sv0, sv1, sz1 - 0.045, sz1, I_GRY)
        add_box_uv(bm, uv, -12.532, -11.268, sv0, sv0 + 0.025, max(zf + 0.008, sz1 - dz_s - 0.04), sz1 - 0.046, I_DRK)

    # Continuous sloped safety-yellow top handrails + intermediate mid-rails + balusters seated squarely ON stringers (0 floating!)
    for su in (-12.575, -11.225):
        for k in (0, 3, 6, 9, 12, 15, 17):
            pv = v_bot + (k + 0.5) * dv_s
            pz0 = zf + (k + 1) * dz_s - 0.02  # Seats cleanly onto stringer top edge!
            add_cyl_uv(bm, uv, su, pv, pz0, pz0 + 1.00, 0.018, segs=8, mat_idx=I_YLW)
        for rail_h in (0.50, 0.98):
            _add_tilted_v_bar(su, 0.022, v_bot + 0.5 * dv_s, zf + dz_s + rail_h,
                              v_top - 0.5 * dv_s, zm + rail_h, 0.024, I_YLW)

    # -------------------------------------------------------------------------
    # E. HERO CENTERPIECE 3: SOIL-BIN PREPARATION, SIEVE & EQUIPMENT BAY (SW High-Bay)
    #    U = -30.5..-21.0, V = -23.0..+2.0 (leaving wide clear drive lane inside W-D3!)
    # -------------------------------------------------------------------------
    # 4 Rolling Indoor Soil Test Bins packed with dark silt loam on steel caster frames (V = -3.8..+2.2)
    for bu, bv in [(-28.6, 0.8), (-25.2, 0.8), (-28.6, -2.6), (-25.2, -2.6)]:
        for du in (-1.05, 1.05):
            for dv in (-0.65, 0.65):
                add_cyl_uv(bm, uv, bu + du, bv + dv, zf, zf + 0.14, 0.065, segs=12, mat_idx=I_DRK)
        add_box_uv(bm, uv, bu - 1.25, bu + 1.25, bv - 0.80, bv + 0.80, zf + 0.142, zf + 0.68, I_STL)
        add_box_uv(bm, uv, bu - 1.18, bu + 1.18, bv - 0.73, bv + 0.73, zf + 0.682, zf + 0.82, I_SOL, uv_scale=0.8)

    # 2 Heavy-Duty Stainless Soil-Preparation Workbenches w/ Brass Sieve Stacks & Sample Buckets (U=-24.5..-21.2, V=-16.0..-10.5)
    for wv in (-11.6, -14.8):
        for du in (-1.35, 1.35):
            for dv in (-0.42, 0.42):
                add_box_uv(bm, uv, -23.0 + du - 0.03, -23.0 + du + 0.03, wv + dv - 0.03, wv + dv + 0.03, zf, zf + 0.88, I_DRK)
        add_box_uv(bm, uv, -24.45, -21.55, wv - 0.50, wv + 0.50, zf + 0.882, zf + 0.93, I_STL)
        # Stacked brass soil-particle test sieves + labeled trays
        for k in range(4):
            add_cyl_uv(bm, uv, -23.7, wv, zf + 0.932 + k * 0.062, zf + 0.990 + k * 0.062, 0.14, segs=20, mat_idx=I_BRS)
        add_box_uv(bm, uv, -23.1, -22.2, wv - 0.34, wv + 0.34, zf + 0.932, zf + 1.04, I_SOL)
        add_cyl_uv(bm, uv, -21.9, wv, zf + 0.932, zf + 1.22, 0.14, 0.16, segs=18, mat_idx=I_PBL)

    # Mobile Dual-Monitor Hydraulic Data-Logger Cart beside Flumes (monitors grounded on stand posts & 9mm proud LCD!)
    cu_c, cv_c = -15.4, 4.2
    for du in (-0.36, 0.36):
        for dv in (-0.28, 0.28):
            add_cyl_uv(bm, uv, cu_c + du, cv_c + dv, zf, zf + 0.10, 0.045, segs=10, mat_idx=I_DRK)
    add_box_uv(bm, uv, cu_c - 0.44, cu_c + 0.44, cv_c - 0.36, cv_c + 0.36, zf + 0.102, zf + 1.02, I_DRK)
    add_box_uv(bm, uv, cu_c - 0.46, cu_c + 0.46, cv_c - 0.38, cv_c + 0.38, zf + 1.022, zf + 1.06, I_STL)
    for mv in (cv_c - 0.20, cv_c + 0.20):
        add_box_uv(bm, uv, cu_c - 0.02, cu_c + 0.02, mv - 0.02, mv + 0.02, zf + 1.062, zf + 1.118, I_DRK)
        add_box_uv(bm, uv, cu_c - 0.05, cu_c + 0.05, mv - 0.16, mv + 0.16, zf + 1.12, zf + 1.44, I_SCR)
        add_box_uv(bm, uv, cu_c - 0.059, cu_c - 0.051, mv - 0.14, mv + 0.14, zf + 1.14, zf + 1.42, I_LCD)

    # Heavy-Duty Equipment Storage Racks along SW High-Bay East wall (U = -21.7..-20.8, V = -23.4..-16.8)
    for va, vb in [(-23.2, -20.2), (-19.8, -16.8)]:
        for du in (-0.40, 0.40):
            for dv in (va, vb):
                add_box_uv(bm, uv, -21.25 + du - 0.03, -21.25 + du + 0.03, dv - 0.03, dv + 0.03, zf, zf + 3.20, I_DRK)
        for s in range(4):
            sz = zf + 0.36 + s * 0.72
            add_box_uv(bm, uv, -21.65, -20.85, va, vb, sz, sz + 0.04, I_GRY)
            for bv in (va + 0.55, va + 1.45, va + 2.35):
                add_box_uv(bm, uv, -21.55, -20.95, bv - 0.32, bv + 0.32, sz + 0.042, sz + 0.46, I_TAN if s % 2 == 0 else I_PBL)

    finish_mesh("NSERL_HighBay_Flume_DropTower", bm, mats, root, col)


# =============================================================================
# 11. ARCHITECTURAL INTERIOR LIGHTING (ALL AREA LIGHTS CAMERA-INVISIBLE!)
# =============================================================================
def build_interior_lights(root, col):
    """Add warm-neutral invisible architectural AREA lights cleanly below ceilings."""
    specs = [
        # (name, u, v, z, energy, sx, sy, color)
        ("NSERL_Light_Lobby_N", 25.4, 10.6, 2.98, 280.0, 2.6, 1.8, (1.0, 0.95, 0.88)),
        ("NSERL_Light_Lobby_S", 25.4, 6.8, 2.98, 260.0, 2.6, 1.8, (1.0, 0.95, 0.88)),
        ("NSERL_Light_Library", 26.0, 2.4, 2.98, 220.0, 3.2, 1.4, (1.0, 0.94, 0.85)),
        ("NSERL_Light_WEPP_W", 13.0, 11.6, 2.98, 320.0, 3.2, 2.4, (1.0, 0.96, 0.90)),
        ("NSERL_Light_WEPP_E", 17.5, 11.6, 2.98, 300.0, 2.8, 2.4, (1.0, 0.96, 0.90)),
        ("NSERL_Light_Spine_W", -2.0, 6.9, 2.98, 180.0, 4.0, 1.0, (1.0, 0.96, 0.90)),
        ("NSERL_Light_Spine_E", 14.0, 6.9, 2.98, 180.0, 4.0, 1.0, (1.0, 0.96, 0.90)),
        ("NSERL_Light_Office_NE", 18.4, 2.8, 2.98, 170.0, 1.8, 1.8, (1.0, 0.95, 0.88)),
        ("NSERL_Light_Office_NW", 12.2, 2.8, 2.98, 170.0, 1.8, 1.8, (1.0, 0.95, 0.88)),
        ("NSERL_Light_Office_SE", 18.4, -8.4, 2.98, 170.0, 1.8, 1.8, (1.0, 0.95, 0.88)),
        ("NSERL_Light_Break", 12.6, -20.4, 2.98, 220.0, 2.6, 2.4, (1.0, 0.95, 0.88)),
        ("NSERL_Light_Restroom_M", 18.2, -18.6, 2.98, 190.0, 1.8, 1.4, (1.0, 0.97, 0.93)),
        ("NSERL_Light_Restroom_W", 18.2, -22.3, 2.98, 190.0, 1.8, 1.4, (1.0, 0.97, 0.93)),
        ("NSERL_Light_ChemLab_W", -5.2, 11.8, 2.98, 360.0, 3.6, 2.4, (0.98, 0.99, 1.0)),
        ("NSERL_Light_ChemLab_E", 2.2, 11.8, 2.98, 360.0, 3.6, 2.4, (0.98, 0.99, 1.0)),
        ("NSERL_Light_PhysLab_W", -4.5, -0.5, 2.98, 340.0, 3.8, 3.0, (0.98, 0.99, 1.0)),
        ("NSERL_Light_PhysLab_E", 2.5, -0.5, 2.98, 340.0, 3.8, 3.0, (0.98, 0.99, 1.0)),
        ("NSERL_Light_Archive", 2.8, -16.2, 2.98, 240.0, 3.0, 3.6, (0.98, 0.99, 1.0)),
        ("NSERL_Light_PumpPlant", -11.5, -18.5, 2.98, 260.0, 4.0, 3.0, (0.98, 0.99, 1.0)),
        # High-Bay Hall + 12-m Drop Tower dramatic architectural illumination
        ("NSERL_Light_HighBay_NW", -21.0, 16.0, 6.20, 1600.0, 6.0, 4.5, (0.98, 0.98, 1.0)),
        ("NSERL_Light_HighBay_N", -21.0, 8.5, 6.20, 1600.0, 6.0, 4.5, (0.98, 0.98, 1.0)),
        ("NSERL_Light_HighBay_Mid", -21.0, -2.0, 6.20, 1400.0, 6.0, 4.5, (0.98, 0.98, 1.0)),
        ("NSERL_Light_HighBay_SW", -25.0, -14.0, 6.20, 1200.0, 5.0, 5.0, (0.98, 0.98, 1.0)),
        ("NSERL_Light_DropTower_Top", -11.9, 0.3, 11.20, 950.0, 2.4, 2.4, (0.96, 0.98, 1.0)),
        ("NSERL_Light_DropTower_Mid", -11.9, 0.3, 5.20, 450.0, 2.2, 2.2, (1.0, 0.96, 0.90)),
    ]
    for name, u, v, z, energy, sx, sy, color in specs:
        ld = bpy.data.lights.new(name, type='AREA')
        ld.shape = 'RECTANGLE'
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        lo.location = uv_vec(u, v, z)
        lo.rotation_euler = (0.0, 0.0, -THETA)
        # Strictly invisible to camera, glossy, transmission & diffuse shadow artifacts!
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        col.objects.link(lo)
        lo.parent = root


# =============================================================================
# 12. MAIN BUILD & CLEAN .BLEND SAVE
# =============================================================================
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = "Scene"
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1.0

    # Sole Asset Collection & AssetRoot Empty at exact (0,0,0) identity
    col = bpy.data.collections.new("Asset_national_soil_erosion_laboratory")
    scene.collection.children.link(col)

    root = bpy.data.objects.new("AssetRoot", None)
    root.empty_display_type = 'PLAIN_AXES'
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    col.objects.link(root)

    M = build_materials()
    build_exterior_shell(M, root, col)
    build_slabs_roofs_and_mechanicals(M, root, col)
    build_interior_architecture(M, root, col)
    build_lobby_offices_seminar_break(M, root, col)
    build_labs_and_restrooms(M, root, col)
    build_archive_and_pump_plant(M, root, col)
    build_highbay_flume_and_drop_tower(M, root, col)
    build_interior_lights(root, col)

    # Purge any unused orphan datablocks & verify zero absolute texture paths
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    for img in bpy.data.images:
        if img.packed_file:
            fname = os.path.basename(img.filepath or img.name)
            if not fname.endswith(".png"):
                fname += ".png"
            img.filepath = f"//textures/{fname}"
            img.filepath_raw = f"//textures/{fname}"
            for pf in img.packed_files:
                pf.filepath = f"//textures/{fname}"

    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    # Remove any .blend1 backup if created
    if os.path.exists(OUT_BLEND + "1"):
        os.remove(OUT_BLEND + "1")

    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    lights = [o for o in bpy.data.objects if o.type == 'LIGHT']
    total_polys = sum(len(o.data.polygons) for o in meshes)
    print(f"SAVED {OUT_BLEND}: {len(meshes)} meshes, {len(lights)} lights, {total_polys} polys, {len(bpy.data.materials)} mats, {len(bpy.data.images)} packed imgs")


if __name__ == "__main__":
    main()
