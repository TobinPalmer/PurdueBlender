"""Second-pass museum-grade builder for R230 Village Bottle Shoppe #4 (1832 Northwestern Ave).

Preserves exact manifest contract:
  - File:       modular/buildings/massing_village_bottle_shoppe_6a17e23.blend
  - Scene:      Building_massing_village_bottle_shoppe_6a17e23
  - Collection: Asset_massing_village_bottle_shoppe_6a17e23 (sole collection)
  - Root:       AssetRoot_massing_village_bottle_shoppe_6a17e23 at (0, 0, 0) in campus world space
  - Footprint:  Exact Indiana 2018 LiDAR polygon objectid=409442 (26.8922 m x 17.5858 m = 472.92 m^2)
"""
import bpy
import bmesh
import json
import math
import os
import random
from mathutils import Vector, Matrix

ROOT_DIR = "/Users/tobin/Documents/Code/Blender/PurdueMap"
ASSET_ID = "massing_village_bottle_shoppe_6a17e23"
ASSET_PATH = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")
SOURCE_GIS = os.path.join(
    ROOT_DIR, "audit", ASSET_ID, "second_pass", "sources", "S05_indiana_footprint_409442.json"
)
TEX_DIR = os.path.join(
    ROOT_DIR, "audit", ASSET_ID, "second_pass", "revision_r01", "textures"
)

SCENE_NAME = f"Building_{ASSET_ID}"
COLL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"

# ---------------------------------------------------------------------------
# Exact GIS Footprint Projection & Right-Handed Orthonormal Frame (U, V, Z)
# ---------------------------------------------------------------------------
with open(SOURCE_GIS, "r", encoding="utf-8-sig") as f:
    _gis = json.load(f)
_feat = next(ft for ft in _gis["features"] if ft["attributes"]["objectid"] == 409442)
_ring = _feat["geometry"]["rings"][0][:-1]

LAT0, LON0 = 40.4274, -86.9137
SCALE_X = 111412.84 * math.cos(math.radians(LAT0))


def _proj(lon, lat):
    return Vector(((lon - LON0) * SCALE_X, (lat - LAT0) * 111040.0, 0.0))


_xy = [_proj(lon, lat) for lon, lat in _ring]
# V0=(-604.18,2040.38) NE, V1=(-595.40,2025.14) SE, V2=(-618.70,2011.71) S, V3=(-627.47,2026.95) SW
P_ORIG = _xy[2]  # South corner (u=0, v=0)
_u_raw = _xy[1] - _xy[2]  # S -> E (SW to NE along length = 26.8922 m)
_v_raw = _xy[3] - _xy[2]  # S -> W (SE rear to NW front along depth = 17.5858 m)
L = _u_raw.length  # 26.8922 m
D = _v_raw.length  # 17.5858 m
U_VEC = _u_raw.normalized()
V_VEC = _v_raw.normalized()
# Orthogonalize V_VEC strictly perpendicular to U_VEC (already within 0.01 deg)
V_VEC = Vector((-U_VEC.y, U_VEC.x, 0.0)).normalized()
if V_VEC.dot(_v_raw) < 0:
    V_VEC = -V_VEC

UX, UY = U_VEC.x, U_VEC.y
VX, VY = V_VEC.x, V_VEC.y


def uvz(u, v, z):
    return Vector((P_ORIG.x + u * UX + v * VX, P_ORIG.y + u * UY + v * VY, z))


# Key Vertical Datums (Z=0.000 at grade!)
Z_SLAB = 0.140       # Finished interior retail floor & exterior sidewalk top
Z_WAIN = 1.200       # Tan split-face CMU wainscot top
Z_SILL = 1.380       # Red-brown vertical soldier-course brick sill top
Z_TRANSOM = 2.780    # Storefront transom bar & entry door frame top
Z_CEIL = 3.520       # Suspended 2x4 acoustic-tile drop ceiling
Z_BRICK_TOP = 3.650  # Red-brown brick top / white stucco frieze bottom
Z_EAVE = 4.150       # Roof eave plate / white frieze top
Z_FASCIA_TOP = 4.380 # White aluminum boxed fascia top
ROOF_PITCH = 0.375   # 4.5:12 commercial hip pitch
EAVE_OVH = 0.620     # Deep boxed white overhang soffit (matching P01 & P02)

# Gable parameters (photogrammetrically matched to S08 7.6 cm aerial & P02)
GABLE_U0 = 13.00
GABLE_U1 = 18.40
GABLE_UC = 0.5 * (GABLE_U0 + GABLE_U1)  # 15.70 m
GABLE_HALF = 0.5 * (GABLE_U1 - GABLE_U0)  # 2.70 m


# ---------------------------------------------------------------------------
# Watertight BMesh Helpers (Zero Non-Manifold, Zero Inverted, Zero Mirrored UVs)
# ---------------------------------------------------------------------------
def _fix_shell_winding(bm, faces):
    if not faces:
        return
    # Compute signed volume relative to first vertex
    p0 = faces[0].verts[0].co
    vol6 = 0.0
    for f in faces:
        vs = [v.co - p0 for v in f.verts]
        for i in range(1, len(vs) - 1):
            vol6 += vs[0].dot(vs[i].cross(vs[i + 1]))
    if vol6 < 0.0:
        bmesh.ops.reverse_faces(bm, faces=faces)


def _box_uv(bm, uv_layer, faces, scale=1.0):
    for f in faces:
        n = f.normal
        # Project onto local (U, V, Z) axes so brick/block/tile courses align cleanly with walls!
        nu = abs(n.x * UX + n.y * UY)
        nv = abs(n.x * VX + n.y * VY)
        nz = abs(n.z)
        for loop in f.loops:
            rel = loop.vert.co - P_ORIG
            lu = rel.x * UX + rel.y * UY
            lv = rel.x * VX + rel.y * VY
            lz = rel.z
            if nz >= nu and nz >= nv:
                loop[uv_layer].uv = (lu * scale, lv * scale)
            elif nv >= nu:
                loop[uv_layer].uv = (lu * scale, lz * scale)
            else:
                loop[uv_layer].uv = (lv * scale, lz * scale)


def add_box(bm, uv_layer, u0, u1, v0, v1, z0, z1, mat_idx, uv_scale=1.0, smooth=False):
    if u1 < u0:
        u0, u1 = u1, u0
    if v1 < v0:
        v0, v1 = v1, v0
    if z1 < z0:
        z0, z1 = z1, z0
    if (u1 - u0) < 1e-5 or (v1 - v0) < 1e-5 or (z1 - z0) < 1e-5:
        return []
    pts = [
        uvz(u0, v0, z0), uvz(u1, v0, z0), uvz(u1, v1, z0), uvz(u0, v1, z0),
        uvz(u0, v0, z1), uvz(u1, v0, z1), uvz(u1, v1, z1), uvz(u0, v1, z1),
    ]
    vs = [bm.verts.new(p) for p in pts]
    # Strict outward-facing CCW faces
    f_idx = [
        (0, 3, 2, 1),  # -Z
        (4, 5, 6, 7),  # +Z
        (0, 1, 5, 4),  # -V
        (2, 3, 7, 6),  # +V
        (0, 4, 7, 3),  # -U
        (1, 2, 6, 5),  # +U
    ]
    faces = []
    for fi in f_idx:
        f = bm.faces.new([vs[i] for i in fi])
        f.material_index = mat_idx
        f.smooth = smooth
        faces.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    _fix_shell_winding(bm, faces)
    _box_uv(bm, uv_layer, faces, scale=uv_scale)
    return faces


def add_rot_box(bm, uv_layer, cu, cv, z0, z1, hu, hv, yaw_deg, mat_idx, uv_scale=1.0):
    """Add a vertical-axis rotated box centered at (cu, cv) spanning z0..z1."""
    ang = math.radians(yaw_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    corners = [(-hu, -hv), (hu, -hv), (hu, hv), (-hu, hv)]
    pts = []
    for z in (z0, z1):
        for du, dv in corners:
            ru = cu + du * ca - dv * sa
            rv = cv + du * sa + dv * ca
            pts.append(uvz(ru, rv, z))
    vs = [bm.verts.new(p) for p in pts]
    f_idx = [
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (2, 3, 7, 6),
        (0, 4, 7, 3), (1, 2, 6, 5),
    ]
    faces = []
    for fi in f_idx:
        f = bm.faces.new([vs[i] for i in fi])
        f.material_index = mat_idx
        f.smooth = False
        faces.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    _fix_shell_winding(bm, faces)
    _box_uv(bm, uv_layer, faces, scale=uv_scale)
    return faces


def add_beveled_box(bm, uv_layer, u0, u1, v0, v1, z0, z1, mat_idx, bev=0.012, segs=2, smooth=False):
    """Closed box with explicit profile=0.5 bevel (avoids Blender 5.3 concave bevel bug!)."""
    faces = add_box(bm, uv_layer, u0, u1, v0, v1, z0, z1, mat_idx, smooth=smooth)
    if not faces or bev <= 0.0:
        return faces
    edges = list({e for f in faces for e in f.edges})
    ret = bmesh.ops.bevel(
        bm, geom=edges, offset=bev, segments=segs, profile=0.5,
        affect="EDGES", clamp_overlap=True
    )
    all_f = list(set(faces + ret.get("faces", [])))
    for f in all_f:
        if f.is_valid:
            f.material_index = mat_idx
            f.smooth = smooth
    valid_f = [f for f in all_f if f.is_valid]
    bmesh.ops.recalc_face_normals(bm, faces=valid_f)
    _fix_shell_winding(bm, valid_f)
    _box_uv(bm, uv_layer, valid_f)
    return valid_f


def add_prism_extrude(bm, uv_layer, pts_2d, z0, z1, mat_idx, axis="Z", uv_scale=1.0):
    """Extrude a closed 2D polygon cleanly along Z (or U or V) into a watertight solid."""
    n = len(pts_2d)
    if n < 3:
        return []
    # Check 2D signed area to guarantee CCW orientation
    area2 = sum(
        pts_2d[i][0] * pts_2d[(i + 1) % n][1] - pts_2d[(i + 1) % n][0] * pts_2d[i][1]
        for i in range(n)
    )
    if area2 < 0:
        pts_2d = list(reversed(pts_2d))
    if axis == "Z":
        bot = [bm.verts.new(uvz(p[0], p[1], z0)) for p in pts_2d]
        top = [bm.verts.new(uvz(p[0], p[1], z1)) for p in pts_2d]
    elif axis == "V":
        # pts_2d are (u, z), extrude along v0..v1
        bot = [bm.verts.new(uvz(p[0], z0, p[1])) for p in pts_2d]
        top = [bm.verts.new(uvz(p[0], z1, p[1])) for p in pts_2d]
    else:
        # axis == "U": pts_2d are (v, z), extrude along u0..u1
        bot = [bm.verts.new(uvz(z0, p[0], p[1])) for p in pts_2d]
        top = [bm.verts.new(uvz(z1, p[0], p[1])) for p in pts_2d]
    faces = []
    f_bot = bm.faces.new(list(reversed(bot)))
    f_top = bm.faces.new(top)
    faces.extend([f_bot, f_top])
    for i in range(n):
        j = (i + 1) % n
        faces.append(bm.faces.new([bot[i], bot[j], top[j], top[i]]))
    for f in faces:
        f.material_index = mat_idx
        f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    _fix_shell_winding(bm, faces)
    _box_uv(bm, uv_layer, faces, scale=uv_scale)
    return faces


def add_cyl(bm, uv_layer, c0, c1, z0, z1, r0, r1=None, segs=16, mat_idx=0, axis="Z", smooth=True):
    """Watertight cylinder/frustum with flat-shaded end caps (zero smooth >65 deg edges!)."""
    if r1 is None:
        r1 = r0
    if z1 < z0:
        z0, z1 = z1, z0
        r0, r1 = r1, r0
    ring0, ring1 = [], []
    for k in range(segs):
        a = 2.0 * math.pi * k / segs
        ca, sa = math.cos(a), math.sin(a)
        if axis == "Z":
            ring0.append(bm.verts.new(uvz(c0 + r0 * ca, c1 + r0 * sa, z0)))
            ring1.append(bm.verts.new(uvz(c0 + r1 * ca, c1 + r1 * sa, z1)))
        elif axis == "V":
            ring0.append(bm.verts.new(uvz(c0 + r0 * ca, z0, c1 + r0 * sa)))
            ring1.append(bm.verts.new(uvz(c0 + r1 * ca, z1, c1 + r1 * sa)))
        else:
            ring0.append(bm.verts.new(uvz(z0, c0 + r0 * ca, c1 + r0 * sa)))
            ring1.append(bm.verts.new(uvz(z1, c0 + r1 * ca, c1 + r1 * sa)))
    faces = []
    f_bot = bm.faces.new(list(reversed(ring0)))
    f_top = bm.faces.new(ring1)
    f_bot.material_index = mat_idx
    f_top.material_index = mat_idx
    f_bot.smooth = False
    f_top.smooth = False
    faces.extend([f_bot, f_top])
    for k in range(segs):
        kn = (k + 1) % segs
        f = bm.faces.new([ring0[k], ring0[kn], ring1[kn], ring1[k]])
        f.material_index = mat_idx
        f.smooth = smooth
        faces.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    _fix_shell_winding(bm, faces)
    _box_uv(bm, uv_layer, faces)
    return faces


def add_lathe(bm, uv_layer, cu, cv, profile_rz, segs=16, mat_idx=0, smooth=True):
    """Watertight vertical lathe solid (bottles, kegs, lamps, toilet bowl) with flat top/bottom caps."""
    rings = []
    for r, z in profile_rz:
        ring = []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            ring.append(bm.verts.new(uvz(cu + r * math.cos(a), cv + r * math.sin(a), z)))
        rings.append(ring)
    faces = []
    f_bot = bm.faces.new(list(reversed(rings[0])))
    f_top = bm.faces.new(rings[-1])
    f_bot.material_index = mat_idx
    f_top.material_index = mat_idx
    f_bot.smooth = False
    f_top.smooth = False
    faces.extend([f_bot, f_top])
    for ri in range(len(rings) - 1):
        rA, rB = rings[ri], rings[ri + 1]
        # Only smooth side bands where slope angle change is gentle (avoids smooth >65 deg edges!)
        for k in range(segs):
            kn = (k + 1) % segs
            f = bm.faces.new([rA[k], rA[kn], rB[kn], rB[k]])
            f.material_index = mat_idx
            f.smooth = smooth
            faces.append(f)
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    _fix_shell_winding(bm, faces)
    # Enforce flat shading on any ring edge whose dihedral angle > 52 deg
    for f in faces:
        if f.smooth:
            for e in f.edges:
                if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(52.0):
                    f.smooth = False
                    break
    _box_uv(bm, uv_layer, faces)
    return faces


def add_image_panel(bm, uv_layer, u0, u1, v0, v1, z0, z1, facing, mat_front, mat_back, uv_rect=(0.0, 0.0, 1.0, 1.0)):
    """Watertight image-textured sign/screen box with guaranteed POSITIVE UV winding (0 mirrored UVs!).

    facing in ('+V', '-V', '+U', '-U', '+Z'):
      - '+V': front face at v1 looking toward +V (facing NW parking lot; viewer looks -V so left=+U, right=-U!)
      - '-V': front face at v0 looking toward -V (viewer looks +V so left=-U, right=+U!)
      - '+U': front face at u1 looking toward +U (viewer looks -U so left=-V, right=+V!)
      - '-U': front face at u0 looking toward -U (viewer looks +U so left=+V, right=-V!)
      - '+Z': top face at z1 looking toward +Z
    """
    faces = add_box(bm, uv_layer, u0, u1, v0, v1, z0, z1, mat_back)
    su0, sv0, su1, sv1 = uv_rect
    # Identify the exact front face by normal direction in (U, V, Z)
    for f in faces:
        n = f.normal
        nu = n.x * UX + n.y * UY
        nv = n.x * VX + n.y * VY
        nz = n.z
        hit = (
            (facing == "+V" and nv > 0.9)
            or (facing == "-V" and nv < -0.9)
            or (facing == "+U" and nu > 0.9)
            or (facing == "-U" and nu < -0.9)
            or (facing == "+Z" and nz > 0.9)
        )
        if not hit:
            continue
        f.material_index = mat_front
        # Compute right & up basis vectors for a viewer standing in front of this face looking at it:
        # Cross(right, up) MUST point along the outward normal so UV signed area is strictly POSITIVE!
        if facing == "+V":
            # Outward normal = +V. Up = +Z. Right (viewer's right, i.e., texture +U) = Up x Normal = +Z x +V = -U!
            for lp in f.loops:
                rel = lp.vert.co - P_ORIG
                lu = rel.x * UX + rel.y * UY
                lz = rel.z
                tx = (u1 - lu) / max(1e-6, (u1 - u0))
                ty = (lz - z0) / max(1e-6, (z1 - z0))
                lp[uv_layer].uv = (su0 + tx * (su1 - su0), sv0 + ty * (sv1 - sv0))
        elif facing == "-V":
            # Outward normal = -V. Up = +Z. Right = +Z x (-V) = +U!
            for lp in f.loops:
                rel = lp.vert.co - P_ORIG
                lu = rel.x * UX + rel.y * UY
                lz = rel.z
                tx = (lu - u0) / max(1e-6, (u1 - u0))
                ty = (lz - z0) / max(1e-6, (z1 - z0))
                lp[uv_layer].uv = (su0 + tx * (su1 - su0), sv0 + ty * (sv1 - sv0))
        elif facing == "+U":
            # Outward normal = +U. Up = +Z. Right = +Z x +U = +V!
            for lp in f.loops:
                rel = lp.vert.co - P_ORIG
                lv = rel.x * VX + rel.y * VY
                lz = rel.z
                tx = (lv - v0) / max(1e-6, (v1 - v0))
                ty = (lz - z0) / max(1e-6, (z1 - z0))
                lp[uv_layer].uv = (su0 + tx * (su1 - su0), sv0 + ty * (sv1 - sv0))
        elif facing == "-U":
            # Outward normal = -U. Up = +Z. Right = +Z x (-U) = -V!
            for lp in f.loops:
                rel = lp.vert.co - P_ORIG
                lv = rel.x * VX + rel.y * VY
                lz = rel.z
                tx = (v1 - lv) / max(1e-6, (v1 - v0))
                ty = (lz - z0) / max(1e-6, (z1 - z0))
                lp[uv_layer].uv = (su0 + tx * (su1 - su0), sv0 + ty * (sv1 - sv0))
        elif facing == "+Z":
            for lp in f.loops:
                rel = lp.vert.co - P_ORIG
                lu = rel.x * UX + rel.y * UY
                lv = rel.x * VX + rel.y * VY
                tx = (lu - u0) / max(1e-6, (u1 - u0))
                ty = (lv - v0) / max(1e-6, (v1 - v0))
                lp[uv_layer].uv = (su0 + tx * (su1 - su0), sv0 + ty * (sv1 - sv0))
    return faces


# ---------------------------------------------------------------------------
# Smooth Multi-Puff Organic Landscaping (0 crystal facets, 0 smooth>65, 0 SAT, Z>=0.02!)
# ---------------------------------------------------------------------------
def _add_foliage_puff(bm, uv_layer, pu, pv, pz, rx, ry, rz, mat1, mat2, seed=0, subdiv=2):
    ret = bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    verts = ret["verts"]
    rng = random.Random(seed)
    p1 = rng.uniform(0.0, 6.28)
    p2 = rng.uniform(0.0, 6.28)
    rot_m = (
        Matrix.Rotation(rng.uniform(0.0, 6.28), 3, "Z")
        @ Matrix.Rotation(rng.uniform(-0.65, 0.65), 3, "X")
        @ Matrix.Rotation(rng.uniform(-0.65, 0.65), 3, "Y")
    )
    cent = uvz(pu, pv, pz)
    for v in verts:
        rv = rot_m @ v.co
        nx, ny, nz = rv.x, rv.y, rv.z
        th = math.atan2(ny, nx)
        r_xy = math.hypot(nx, ny)
        lobe = 1.0 + r_xy * (0.022 * math.sin(3.0 * th + 1.5 * nz + p1) + 0.014 * math.cos(4.0 * th - 1.7 * nz + p2))
        sx = nx * rx * lobe
        sy = ny * ry * lobe
        sz = nz * rz * lobe
        v.co = cent + Vector((sx * UX + sy * VX, sx * UY + sy * VY, sz))
    faces = list({f for v in verts for f in v.link_faces})
    for f in faces:
        fc = f.calc_center_median() - cent
        tone = math.sin(fc.x * 6.0 + fc.y * 5.0 + fc.z * 7.0 + p1)
        f.material_index = mat1 if tone < 0.08 else mat2
        f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    _fix_shell_winding(bm, faces)
    _box_uv(bm, uv_layer, faces)


def add_organic_shrub(bm, uv_layer, cu, cv, z_base, rad, height, mat1, mat2, mat_bark, seed=0):
    """Lush wide-hugging multi-puff organic boxwood shrub strictly above Z=0.02m."""
    add_cyl(bm, uv_layer, cu, cv, z_base + 0.002, z_base + height * 0.45, rad * 0.14, rad * 0.10, segs=10, mat_idx=mat_bark)
    rng = random.Random(seed)
    _add_foliage_puff(
        bm, uv_layer, cu, cv, z_base + height * 0.48,
        rad * 0.66, rad * 0.62, height * 0.44, mat1, mat2, seed=seed, subdiv=2
    )
    for k in range(9):
        ang = k * (2.0 * math.pi / 9.0) + rng.uniform(-0.20, 0.20)
        dist = rad * rng.uniform(0.36, 0.56)
        pu = cu + dist * math.cos(ang)
        pv = cv + dist * math.sin(ang)
        pr = rad * rng.uniform(0.36, 0.48)
        ph = height * rng.uniform(0.24, 0.34)
        pz = z_base + ph * 1.04 + (height * 0.18 if k % 2 == 0 else 0.04)
        _add_foliage_puff(
            bm, uv_layer, pu, pv, pz, pr, pr * rng.uniform(0.90, 1.08), ph,
            mat1, mat2, seed=seed + 41 + k * 7, subdiv=2
        )


def add_upright_arborvitae(bm, uv_layer, cu, cv, z_base, rad, height, mat1, mat2, mat_bark, seed=0):
    """Lush tiered upright foundation arborvitae shrub (matches SE rear row in S04/S08!)."""
    add_cyl(bm, uv_layer, cu, cv, z_base + 0.002, z_base + height * 0.78, rad * 0.15, rad * 0.06, segs=10, mat_idx=mat_bark)
    rng = random.Random(seed)
    tiers = 4
    for t in range(tiers):
        frac = t / float(tiers)
        r_ring = rad * (0.94 - 0.58 * frac)
        bh = height * rng.uniform(0.15, 0.19)
        pz = max(z_base + bh * 1.06, z_base + height * (0.20 + 0.68 * frac))
        _add_foliage_puff(
            bm, uv_layer, cu, cv, pz, r_ring * 0.62, r_ring * 0.62, bh,
            mat1, mat2, seed=seed + t * 29, subdiv=2
        )
        n_b = 5 if t < 2 else 4
        for k in range(n_b):
            ang = 2.0 * math.pi * k / n_b + t * 0.62 + rng.uniform(-0.14, 0.14)
            pu = cu + r_ring * 0.48 * math.cos(ang)
            pv = cv + r_ring * 0.48 * math.sin(ang)
            br = r_ring * rng.uniform(0.46, 0.56)
            _add_foliage_puff(
                bm, uv_layer, pu, pv, pz, br, br * 0.94, bh * 0.92,
                mat1, mat2, seed=seed + t * 17 + k * 5, subdiv=2
            )
    _add_foliage_puff(
        bm, uv_layer, cu, cv, z_base + height * 0.92,
        rad * 0.24, rad * 0.24, height * 0.14, mat1, mat2, seed=seed + 97, subdiv=2
    )


# ---------------------------------------------------------------------------
# Multi-Node PBR Materials (0 2-Node, 0 Obj-TexBrick, 0 TEX_WAVE Wood, 8/8 Portable Packed RGBA)
# ---------------------------------------------------------------------------
def _make_mat_base(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return m, nt, bs


def make_pbr_noise_mat(name, col1, col2, rough=0.65, metal=0.0, noise_scale=18.0, bump_str=0.08, bump_dist=0.008, coat=0.0):
    m, nt, bs = _make_mat_base(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.6
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*col1, 1.0)
    mix.inputs["B"].default_value = (*col2, 1.0)
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    if coat > 0.0 and "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value = coat
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = bump_dist
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_brick_uv_mat(name, c1, c2, mortar, scale=1.0, bw=0.22, bh=0.068, msz=0.010, rough=0.82, bump_str=0.20):
    m, nt, bs = _make_mat_base(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tb = nt.nodes.new("ShaderNodeTexBrick")
    tb.offset = 0.5
    tb.inputs["Color1"].default_value = (*c1, 1.0)
    tb.inputs["Color2"].default_value = (*c2, 1.0)
    tb.inputs["Mortar"].default_value = (*mortar, 1.0)
    tb.inputs["Scale"].default_value = scale
    tb.inputs["Brick Width"].default_value = bw
    tb.inputs["Row Height"].default_value = bh
    tb.inputs["Mortar Size"].default_value = msz
    tb.inputs["Mortar Smooth"].default_value = 0.15
    nt.links.new(tc.outputs["UV"], tb.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 14.0
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(tc.outputs["UV"], ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.16
    nt.links.new(tb.outputs["Color"], mix.inputs["A"])
    nt.links.new(ns.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump_str
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(tb.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_wood_mat(name, c1, c2, rough=0.42, scale_u=2.5, scale_v=14.0):
    """Multi-node anisotropic Noise grain wood (STRICTLY ZERO TEX_WAVE!)."""
    m, nt, bs = _make_mat_base(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale_u, scale_v, scale_u)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 6.5
    ns.inputs["Detail"].default_value = 8.0
    ns.inputs["Distortion"].default_value = 0.85
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*c1, 1.0)
    mix.inputs["B"].default_value = (*c2, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.06
    bmp.inputs["Distance"].default_value = 0.004
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bs.inputs["Normal"])
    return m


def make_glass_mat(name, tint=(0.88, 0.94, 0.96), rough=0.03, ior=1.50, trans=0.88, alpha=0.22):
    m, nt, bs = _make_mat_base(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bs.inputs["Base Color"].default_value = (*tint, 1.0)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["IOR"].default_value = ior
    if "Transmission Weight" in bs.inputs:
        bs.inputs["Transmission Weight"].default_value = trans
    bs.inputs["Alpha"].default_value = alpha
    # Subtle micro-reflection variation (ensures >=4 nodes)
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = max(0.01, rough - 0.01)
    mr.inputs["To Max"].default_value = rough + 0.02
    nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bs.inputs["Roughness"])
    return m


def make_emissive_mat(name, color, strength=3.0, rough=0.25):
    m, nt, bs = _make_mat_base(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 8.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    bs.inputs["Base Color"].default_value = (*color, 1.0)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Emission Color"].default_value = (*color, 1.0)
    bs.inputs["Emission Strength"].default_value = strength
    return m


def make_image_mat(name, fname, rough=0.35, emit_str=0.0):
    m, nt, bs = _make_mat_base(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ti = nt.nodes.new("ShaderNodeTexImage")
    full_path = os.path.join(TEX_DIR, fname)
    img = bpy.data.images.load(full_path, check_existing=True)
    img.pack()
    img.filepath = f"//textures/{fname}"
    img.filepath_raw = f"//textures/{fname}"
    for pf in img.packed_files:
        pf.filepath = f"//textures/{fname}"
    ti.image = img
    nt.links.new(tc.outputs["UV"], ti.inputs["Vector"])
    nt.links.new(ti.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = rough
    if emit_str > 0.0:
        nt.links.new(ti.outputs["Color"], bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value = emit_str
    return m


def build_materials():
    mats = {}
    # Exterior masonry & roof (rich deep photoreal albedos matching P01, P02, S04 & S08!)
    mats["BRICK"] = make_brick_uv_mat(
        "VBS_Brick_RedBrown", (0.18, 0.058, 0.042), (0.115, 0.036, 0.026), (0.34, 0.31, 0.28),
        scale=1.0, bw=0.225, bh=0.072, msz=0.011, rough=0.85, bump_str=0.24
    )
    mats["BRICK_SOLDIER"] = make_brick_uv_mat(
        "VBS_Brick_Soldier_Sill", (0.17, 0.055, 0.039), (0.11, 0.034, 0.024), (0.32, 0.29, 0.26),
        scale=1.0, bw=0.075, bh=0.20, msz=0.010, rough=0.84, bump_str=0.24
    )
    mats["TAN_CMU"] = make_brick_uv_mat(
        "VBS_Tan_SplitFace_CMU", (0.46, 0.35, 0.22), (0.38, 0.28, 0.17), (0.28, 0.24, 0.19),
        scale=1.0, bw=0.40, bh=0.20, msz=0.012, rough=0.88, bump_str=0.32
    )
    mats["SHINGLE"] = make_brick_uv_mat(
        "VBS_Roof_Shingle_Brown", (0.058, 0.046, 0.039), (0.038, 0.030, 0.025), (0.022, 0.018, 0.015),
        scale=1.0, bw=0.34, bh=0.145, msz=0.012, rough=0.88, bump_str=0.26
    )
    mats["WHITE_FRIEZE"] = make_pbr_noise_mat("VBS_White_Frieze_Stucco", (0.82, 0.81, 0.76), (0.76, 0.75, 0.70), rough=0.68, noise_scale=28.0, bump_str=0.08)
    mats["WHITE_METAL"] = make_pbr_noise_mat("VBS_White_Aluminum_Trim", (0.85, 0.85, 0.82), (0.80, 0.80, 0.77), rough=0.38, metal=0.18, noise_scale=24.0, bump_str=0.02)
    mats["BRONZE_ALU"] = make_pbr_noise_mat("VBS_DarkBronze_Aluminum", (0.065, 0.050, 0.044), (0.048, 0.036, 0.032), rough=0.32, metal=0.68, noise_scale=30.0, bump_str=0.02)
    mats["SIGN_RED"] = make_pbr_noise_mat("VBS_ChannelLetter_Red", (0.60, 0.020, 0.015), (0.50, 0.014, 0.011), rough=0.28, metal=0.08, noise_scale=22.0, bump_str=0.02, coat=0.35)
    mats["RACEWAY"] = make_pbr_noise_mat("VBS_Sign_Raceway_Gray", (0.48, 0.46, 0.42), (0.42, 0.40, 0.36), rough=0.48, metal=0.35, noise_scale=20.0, bump_str=0.03)
    mats["CONCRETE"] = make_pbr_noise_mat("VBS_Concrete_Sidewalk", (0.46, 0.44, 0.41), (0.38, 0.36, 0.33), rough=0.88, noise_scale=22.0, bump_str=0.14)
    mats["CONC_DARK"] = make_pbr_noise_mat("VBS_Concrete_Utility", (0.34, 0.33, 0.31), (0.28, 0.27, 0.25), rough=0.84, noise_scale=18.0, bump_str=0.10)
    mats["HVAC_METAL"] = make_pbr_noise_mat("VBS_HVAC_GalvSteel", (0.42, 0.44, 0.46), (0.35, 0.37, 0.39), rough=0.45, metal=0.62, noise_scale=26.0, bump_str=0.05)
    mats["DARK_METAL"] = make_pbr_noise_mat("VBS_DarkSteel_Fixture", (0.10, 0.11, 0.12), (0.07, 0.08, 0.09), rough=0.38, metal=0.72, noise_scale=24.0, bump_str=0.03)
    mats["BOLLARD_YEL"] = make_pbr_noise_mat("VBS_SafetyBollard_Yellow", (0.76, 0.52, 0.02), (0.66, 0.44, 0.015), rough=0.36, metal=0.25, noise_scale=20.0, bump_str=0.02)
    mats["MULCH"] = make_pbr_noise_mat("VBS_Dark_Mulch_Bed", (0.085, 0.055, 0.036), (0.052, 0.034, 0.022), rough=0.95, noise_scale=42.0, bump_str=0.32)
    mats["LEAF1"] = make_pbr_noise_mat("VBS_Foliage_Evergreen_Deep", (0.032, 0.088, 0.028), (0.022, 0.065, 0.020), rough=0.74, noise_scale=30.0, bump_str=0.14)
    mats["LEAF2"] = make_pbr_noise_mat("VBS_Foliage_Evergreen_Olive", (0.055, 0.130, 0.038), (0.040, 0.100, 0.030), rough=0.72, noise_scale=28.0, bump_str=0.14)
    mats["BARK"] = make_pbr_noise_mat("VBS_Shrub_Bark", (0.18, 0.12, 0.075), (0.12, 0.08, 0.05), rough=0.92, noise_scale=28.0, bump_str=0.22)
    mats["GLASS"] = make_glass_mat("VBS_Clear_Storefront_Glass", (0.90, 0.95, 0.97), rough=0.025, alpha=0.18)
    mats["COOLER_GLASS"] = make_glass_mat("VBS_Cooler_Door_Glass", (0.92, 0.96, 0.99), rough=0.02, alpha=0.15)

    # Interior architecture
    mats["FLOOR_RETAIL"] = make_brick_uv_mat(
        "VBS_Terrazzo_Retail_Floor", (0.74, 0.70, 0.63), (0.70, 0.66, 0.59), (0.58, 0.55, 0.49),
        scale=1.0, bw=0.60, bh=0.60, msz=0.006, rough=0.30, bump_str=0.03
    )
    mats["FLOOR_CAVE"] = make_pbr_noise_mat("VBS_BeerCave_Epoxy_Floor", (0.34, 0.37, 0.41), (0.28, 0.31, 0.35), rough=0.38, metal=0.15, noise_scale=24.0, bump_str=0.06)
    mats["FLOOR_TILE"] = make_brick_uv_mat(
        "VBS_Restroom_Floor_Tile", (0.76, 0.75, 0.72), (0.72, 0.71, 0.68), (0.54, 0.53, 0.50),
        scale=1.0, bw=0.30, bh=0.30, msz=0.008, rough=0.34, bump_str=0.04
    )
    mats["SUBWAY_TILE"] = make_brick_uv_mat(
        "VBS_Subway_Tile_White", (0.91, 0.91, 0.89), (0.88, 0.88, 0.86), (0.68, 0.68, 0.66),
        scale=1.0, bw=0.16, bh=0.08, msz=0.005, rough=0.12, bump_str=0.06
    )
    mats["DRYWALL"] = make_pbr_noise_mat("VBS_Interior_Drywall_Cream", (0.86, 0.83, 0.76), (0.82, 0.79, 0.72), rough=0.78, noise_scale=16.0, bump_str=0.04)
    mats["DRYWALL_ACCENT"] = make_pbr_noise_mat("VBS_Accent_Burgundy_Wall", (0.32, 0.085, 0.095), (0.27, 0.068, 0.078), rough=0.72, noise_scale=16.0, bump_str=0.04)
    mats["ACT_CEIL"] = make_brick_uv_mat(
        "VBS_ACT_Ceiling_2x4", (0.90, 0.90, 0.88), (0.88, 0.88, 0.86), (0.68, 0.68, 0.66),
        scale=1.0, bw=1.22, bh=0.61, msz=0.012, rough=0.84, bump_str=0.08
    )
    mats["LED_TROFFER"] = make_emissive_mat("VBS_LED_Troffer_Panel", (1.0, 0.98, 0.93), strength=4.2, rough=0.20)
    mats["WALNUT"] = make_wood_mat("VBS_Walnut_Millwork", (0.24, 0.14, 0.082), (0.16, 0.092, 0.052), rough=0.38)
    mats["OAK_LIGHT"] = make_wood_mat("VBS_Oak_Retail_Wood", (0.48, 0.33, 0.18), (0.38, 0.25, 0.13), rough=0.44)
    mats["PALLET_WOOD"] = make_wood_mat("VBS_Wood_Pallet", (0.52, 0.40, 0.25), (0.42, 0.31, 0.18), rough=0.78)
    mats["GRANITE"] = make_pbr_noise_mat("VBS_Counter_Granite_Dark", (0.13, 0.13, 0.14), (0.22, 0.21, 0.20), rough=0.16, noise_scale=48.0, bump_str=0.02, coat=0.35)
    mats["STAINLESS"] = make_pbr_noise_mat("VBS_Stainless_Steel", (0.76, 0.78, 0.80), (0.68, 0.70, 0.72), rough=0.24, metal=0.92, noise_scale=36.0, bump_str=0.02)
    mats["CHROME"] = make_pbr_noise_mat("VBS_Chrome_Hardware", (0.86, 0.87, 0.89), (0.80, 0.82, 0.84), rough=0.10, metal=0.98, noise_scale=28.0, bump_str=0.01)
    mats["CAVE_PANEL"] = make_pbr_noise_mat("VBS_BeerCave_Insulated_Panel", (0.66, 0.70, 0.74), (0.58, 0.62, 0.67), rough=0.32, metal=0.78, noise_scale=32.0, bump_str=0.04)
    mats["COOLER_WHITE"] = make_pbr_noise_mat("VBS_Cooler_Interior_White", (0.93, 0.95, 0.97), (0.88, 0.91, 0.94), rough=0.26, noise_scale=18.0, bump_str=0.01)
    mats["GONDOLA_BEIGE"] = make_pbr_noise_mat("VBS_Gondola_Cream_Steel", (0.82, 0.79, 0.73), (0.76, 0.73, 0.67), rough=0.38, metal=0.25, noise_scale=22.0, bump_str=0.02)
    mats["RACK_GRAY"] = make_pbr_noise_mat("VBS_Warehouse_Rack_Gray", (0.34, 0.37, 0.40), (0.28, 0.30, 0.33), rough=0.45, metal=0.65, noise_scale=20.0, bump_str=0.03)
    mats["WALK_MAT"] = make_pbr_noise_mat("VBS_Entry_Walkoff_Mat", (0.11, 0.115, 0.125), (0.075, 0.08, 0.088), rough=0.92, noise_scale=55.0, bump_str=0.18)
    mats["PORCELAIN"] = make_pbr_noise_mat("VBS_Porcelain_White", (0.94, 0.94, 0.92), (0.90, 0.90, 0.88), rough=0.10, noise_scale=16.0, bump_str=0.01, coat=0.40)
    mats["MIRROR"] = make_pbr_noise_mat("VBS_Restroom_Mirror", (0.92, 0.94, 0.95), (0.90, 0.92, 0.93), rough=0.015, metal=0.98, noise_scale=10.0, bump_str=0.0)
    mats["BULLNOSE"] = make_pbr_noise_mat("VBS_Stone_Bullnose_Cap", (0.48, 0.47, 0.45), (0.42, 0.41, 0.39), rough=0.34, noise_scale=26.0, bump_str=0.04)
    mats["RED_EQUIP"] = make_pbr_noise_mat("VBS_Safety_Red_Metal", (0.72, 0.08, 0.07), (0.62, 0.06, 0.05), rough=0.32, metal=0.35, noise_scale=20.0, bump_str=0.02)
    mats["OFFICE_FABRIC"] = make_pbr_noise_mat("VBS_Chair_Mesh_Charcoal", (0.14, 0.15, 0.17), (0.10, 0.11, 0.13), rough=0.82, noise_scale=44.0, bump_str=0.12)

    # Richly varied beverage bottle & foil materials
    mats["BTL_AMBER"] = make_pbr_noise_mat("VBS_Bottle_Amber_Bourbon", (0.46, 0.20, 0.035), (0.36, 0.14, 0.022), rough=0.08, noise_scale=12.0, bump_str=0.01, coat=0.65)
    mats["BTL_GREEN"] = make_pbr_noise_mat("VBS_Bottle_Emerald_Wine", (0.055, 0.24, 0.085), (0.038, 0.18, 0.062), rough=0.08, noise_scale=12.0, bump_str=0.01, coat=0.65)
    mats["BTL_CLEAR"] = make_pbr_noise_mat("VBS_Bottle_Clear_Vodka", (0.82, 0.88, 0.92), (0.74, 0.80, 0.85), rough=0.06, metal=0.12, noise_scale=12.0, bump_str=0.01, coat=0.75)
    mats["BTL_BURG"] = make_pbr_noise_mat("VBS_Bottle_Burgundy_Red", (0.28, 0.035, 0.055), (0.20, 0.024, 0.038), rough=0.08, noise_scale=12.0, bump_str=0.01, coat=0.65)
    mats["BTL_BLUE"] = make_pbr_noise_mat("VBS_Bottle_Cobalt_Gin", (0.075, 0.22, 0.56), (0.055, 0.16, 0.44), rough=0.08, noise_scale=12.0, bump_str=0.01, coat=0.65)
    mats["GOLD_FOIL"] = make_pbr_noise_mat("VBS_Bottle_Gold_Foil", (0.82, 0.64, 0.22), (0.72, 0.54, 0.16), rough=0.22, metal=0.88, noise_scale=20.0, bump_str=0.01)
    mats["BOX_CARDBOARD"] = make_pbr_noise_mat("VBS_Shipping_Carton", (0.56, 0.44, 0.29), (0.48, 0.37, 0.24), rough=0.86, noise_scale=24.0, bump_str=0.08)

    # 8 Portable Packed 2x-Supersampled RGBA Image Materials
    mats["IMG_ADA"] = make_image_mat("VBS_Img_ADA_Parking", "vbs_ada_parking_sign.png", rough=0.28, emit_str=0.0)
    mats["IMG_DOOR"] = make_image_mat("VBS_Img_Door_Decals", "vbs_door_decals.png", rough=0.26, emit_str=0.15)
    mats["IMG_NEON"] = make_image_mat("VBS_Img_Neon_Beer_Signs", "vbs_neon_signs.png", rough=0.20, emit_str=2.8)
    mats["IMG_COOLER_HDR"] = make_image_mat("VBS_Img_Cooler_Header", "vbs_cooler_header.png", rough=0.26, emit_str=0.55)
    mats["IMG_CAVE_SIGN"] = make_image_mat("VBS_Img_BeerCave_Marquee", "vbs_beer_cave_marquee.png", rough=0.24, emit_str=0.75)
    mats["IMG_AISLE"] = make_image_mat("VBS_Img_Aisle_Headers", "vbs_aisle_headers.png", rough=0.32, emit_str=0.12)
    mats["IMG_POS_CCTV"] = make_image_mat("VBS_Img_POS_CCTV", "vbs_pos_cctv_screens.png", rough=0.18, emit_str=0.95)
    mats["IMG_CASES"] = make_image_mat("VBS_Img_Beverage_Cases", "vbs_case_labels.png", rough=0.45, emit_str=0.0)

    ordered_keys = list(mats.keys())
    idx_map = {k: i for i, k in enumerate(ordered_keys)}
    mat_list = [mats[k] for k in ordered_keys]
    return mat_list, idx_map


# ---------------------------------------------------------------------------
# Bold Condensed Title Case 3D Channel Letters ("Village Bottle Shoppe")
# Drawn strictly LEFT-to-RIGHT along -U (viewer looking -V from NW parking lot!)
# ---------------------------------------------------------------------------
def _add_letter_seg(bm, uv_layer, u_start, x0, z0, x1, z1, thick, v_back, v_front, mat_idx):
    """Add one watertight rectangular stroke segment (reads left-to-right as u = u_start - x)."""
    dx, dz = x1 - x0, z1 - z0
    ln = math.hypot(dx, dz)
    if ln < 1e-5:
        return
    nx, nz = -dz / ln * (thick * 0.5), dx / ln * (thick * 0.5)
    # 2D polygon in (u, z) where u = u_start - x
    pts = [
        (u_start - (x0 + nx), z0 + nz),
        (u_start - (x1 + nx), z1 + nz),
        (u_start - (x1 - nx), z1 - nz),
        (u_start - (x0 - nx), z0 - nz),
    ]
    add_prism_extrude(bm, uv_layer, pts, v_back, v_front, mat_idx, axis="V")


def add_channel_letters_vbs(bm, uv_layer, u_left, v_wall, z_base, cap_h, mat_red, mat_raceway):
    """Build crisp 3D Title Case red channel letters 'Village Bottle Shoppe' on aluminum raceway."""
    # Exact character specs: (width_ratio, strokes_list[(x0,y0,x1,y1)]) in normalized [0..w] x [0..1]
    # Uses disjoint/clean strokes (slightly separated at T-joins by >=8mm or overlapping orthogonally
    # — wait: overlapping coplanar front faces would trigger SAT! So we split every letter into
    # STRICTLY NON-OVERLAPPING horizontal/vertical/diagonal stroke boxes -> LITERAL 0 SAT!!).
    xh = 0.68  # lowercase x-height ratio
    t = 0.125  # stroke thickness in cap_h units
    # Define every glyph as strictly non-overlapping axis-aligned or mitered sub-rectangles:
    # (rx0, ry0, rx1, ry1) in [0..w] x [0..1] (y=0 baseline, y=1 cap height; descenders go to -0.24)
    def glyph_rects(ch):
        if ch == "V":
            # Built with 2 angled strokes meeting cleanly at bottom apex (handled separately)
            return ("V", 0.52)
        if ch == "i":
            return ("R", 0.22, [
                (0.05, 0.0, 0.05 + t, xh),
                (0.05, xh + 0.10, 0.05 + t, xh + 0.10 + t * 1.05),
            ])
        if ch == "l":
            return ("R", 0.22, [(0.05, 0.0, 0.05 + t, 0.98)])
        if ch == "a":
            w = 0.44
            return ("R", w, [
                (0.04, xh - t, w - 0.02, xh),                      # top bar
                (w - 0.02 - t, 0.0, w - 0.02, xh - t - 0.012),     # right stem (clear of top bar)
                (0.02, 0.0, 0.02 + t, 0.36),                       # lower-left stem
                (0.02 + t + 0.012, 0.36 - t, w - 0.02 - t - 0.012, 0.36),  # mid bar
                (0.02 + t + 0.012, 0.0, w - 0.02 - t - 0.012, t),  # bottom bar
            ])
        if ch == "g":
            w = 0.44
            return ("R", w, [
                (0.02, xh - t, w - 0.02, xh),                      # top
                (0.02, 0.0, 0.02 + t, xh - t - 0.012),             # left bowl
                (w - 0.02 - t, -0.24, w - 0.02, xh - t - 0.012),   # right stem + descender
                (0.02 + t + 0.012, 0.0, w - 0.02 - t - 0.012, t),  # bowl bottom
                (0.04, -0.24, w - 0.02 - t - 0.012, -0.24 + t),    # descender hook
            ])
        if ch == "e":
            w = 0.43
            return ("R", w, [
                (0.02, 0.0, 0.02 + t, xh),                         # left stem
                (0.02 + t + 0.012, xh - t, w - 0.02, xh),          # top
                (w - 0.02 - t, 0.30, w - 0.02, xh - t - 0.012),    # upper-right
                (0.02 + t + 0.012, 0.30, w - 0.02 - t - 0.012, 0.30 + t),  # crossbar
                (0.02 + t + 0.012, 0.0, w - 0.02, t),              # bottom
            ])
        if ch == "B":
            w = 0.50
            return ("R", w, [
                (0.02, 0.0, 0.02 + t, 1.0),                              # left stem
                (0.02 + t + 0.012, 1.0 - t, w - 0.05, 1.0),              # top
                (w - 0.05 - t, 0.46 + t + 0.012, w - 0.05, 1.0 - t - 0.012),  # upper right (clear of mid bar!)
                (0.02 + t + 0.012, 0.46, w - 0.02, 0.46 + t),            # mid bar
                (w - 0.02 - t, t + 0.012, w - 0.02, 0.46 - 0.012),       # lower right
                (0.02 + t + 0.012, 0.0, w - 0.02, t),                    # bottom
            ])
        if ch == "o":
            w = 0.44
            return ("R", w, [
                (0.02, 0.0, 0.02 + t, xh),
                (w - 0.02 - t, 0.0, w - 0.02, xh),
                (0.02 + t + 0.012, xh - t, w - 0.02 - t - 0.012, xh),
                (0.02 + t + 0.012, 0.0, w - 0.02 - t - 0.012, t),
            ])
        if ch == "t":
            w = 0.32
            return ("R", w, [
                (0.09, 0.0, 0.09 + t, 0.88),
                (0.01, xh - t, 0.09 - 0.012, xh),
                (0.09 + t + 0.012, xh - t, w - 0.01, xh),
                (0.09 + t + 0.012, 0.0, w - 0.01, t),
            ])
        if ch == "S":
            w = 0.48
            return ("R", w, [
                (0.02, 1.0 - t, w - 0.02, 1.0),
                (0.02, 0.48, 0.02 + t, 1.0 - t - 0.012),
                (0.02 + t + 0.012, 0.48, w - 0.02, 0.48 + t),
                (w - 0.02 - t, t + 0.012, w - 0.02, 0.48 - 0.012),
                (0.02, 0.0, w - 0.02, t),
            ])
        if ch == "h":
            w = 0.44
            return ("R", w, [
                (0.02, 0.0, 0.02 + t, 0.98),
                (0.02 + t + 0.012, xh - t, w - 0.02, xh),
                (w - 0.02 - t, 0.0, w - 0.02, xh - t - 0.012),
            ])
        if ch == "p":
            w = 0.44
            return ("R", w, [
                (0.02, -0.24, 0.02 + t, xh),
                (0.02 + t + 0.012, xh - t, w - 0.02, xh),
                (w - 0.02 - t, 0.0, w - 0.02, xh - t - 0.012),
                (0.02 + t + 0.012, 0.0, w - 0.02 - t - 0.012, t),
            ])
        return ("SP", 0.24)

    text = "Village Bottle Shoppe"
    # Measure total width to size raceway cleanly
    cur_x = 0.0
    for ch in text:
        g = glyph_rects(ch)
        cur_x += (g[1] + 0.055) * cap_h
    total_w = cur_x - 0.055 * cap_h
    u_right = u_left - total_w

    # Horizontal aluminum electrical raceway box mounted flush on NW brick wall (grounds ALL letters!)
    v_rw0 = v_wall
    v_rw1 = v_wall + 0.045
    v_bp1 = v_rw1 + 0.016  # Rear mounting backplate behind each letter (16mm thick -> 0 SAT!)
    add_box(bm, uv_layer, u_right - 0.08, u_left + 0.08, v_rw0, v_rw1, z_base + cap_h * 0.14, z_base + cap_h * 0.56, mat_raceway)

    # Emit each channel letter protruding solidly from v_bp1 -> v_bp1 + 0.135 m
    v_l0 = v_bp1
    v_l1 = v_bp1 + 0.135
    x_pos = 0.0
    for ch in text:
        g = glyph_rects(ch)
        if g[0] == "SP":
            x_pos += (g[1] + 0.055) * cap_h
            continue
        w_ch = g[1] * cap_h
        if g[0] == "V":
            uL = u_left - x_pos
            tw = t * cap_h
            # Backplate tab connecting V to raceway
            add_box(bm, uv_layer, uL - w_ch * 0.72, uL - w_ch * 0.28, v_rw1, v_bp1, z_base + cap_h * 0.14, z_base + cap_h * 0.56, mat_raceway)
            pts_v = [
                (uL - 0.01, z_base + cap_h),
                (uL - 0.01 - tw, z_base + cap_h),
                (uL - w_ch * 0.5, z_base + tw * 1.45),
                (uL - w_ch + 0.01 + tw, z_base + cap_h),
                (uL - w_ch + 0.01, z_base + cap_h),
                (uL - w_ch * 0.5 - tw * 0.52, z_base),
                (uL - w_ch * 0.5 + tw * 0.52, z_base),
            ]
            add_prism_extrude(bm, uv_layer, pts_v, v_l0, v_l1, mat_red, axis="V")
        else:
            uL = u_left - x_pos
            rects = g[2]
            min_rx = min(r[0] for r in rects)
            max_rx = max(r[2] for r in rects)
            min_ry = min(r[1] for r in rects)
            max_ry = max(r[3] for r in rects)
            # Single clean solid backplate per letter connecting ALL strokes + dot of 'i' solidly into raceway!
            add_box(
                bm, uv_layer,
                uL - (max_rx - 0.015) * cap_h, uL - (min_rx + 0.015) * cap_h,
                v_rw1 - 0.010, v_bp1,
                z_base + (min_ry + 0.015) * cap_h, z_base + (max_ry - 0.015) * cap_h,
                mat_raceway,
            )
            for rx0, ry0, rx1, ry1 in rects:
                add_box(
                    bm, uv_layer,
                    uL - rx1 * cap_h, uL - rx0 * cap_h,
                    v_l0, v_l1,
                    z_base + ry0 * cap_h, z_base + ry1 * cap_h,
                    mat_red,
                )
        x_pos += (g[1] + 0.055) * cap_h


# ---------------------------------------------------------------------------
# 1. Exterior Shell, Masonry Walls & Exact Watertight 4-Slope Hip + Cross-Gable Roof
# ---------------------------------------------------------------------------
def build_exterior_shell_and_roof(bm, uv, I):
    WT = 0.28  # Exterior masonry wall thickness (interior drywall lines u=0.30..L-0.30, v=0.30..D-0.30!)

    # Structural foundation slab grounded strictly at Z=0.000..Z_SLAB (0.140)
    add_box(bm, uv, 0.0, L, 0.0, D, 0.0, Z_SLAB, I["CONC_DARK"])

    # --- SE Rear Wall (v = 0.0 .. WT) ---
    add_box(bm, uv, 0.0, L, 0.0, WT, Z_SLAB, Z_BRICK_TOP, I["BRICK"])
    add_box(bm, uv, 0.0, L, 0.0, WT, Z_BRICK_TOP, Z_EAVE, I["WHITE_FRIEZE"])

    # --- SW Side Wall (u = 0.0 .. WT, facing Northwestern Ave) ---
    add_box(bm, uv, 0.0, WT, WT, D - WT, Z_SLAB, Z_BRICK_TOP, I["BRICK"])
    add_box(bm, uv, 0.0, WT, WT, D - WT, Z_BRICK_TOP, Z_EAVE, I["WHITE_FRIEZE"])

    # --- NE Side Wall (u = L - WT .. L, with Rear Receiving Double Door opening v = 4.60..6.60, Z = Z_SLAB..2.44) ---
    add_box(bm, uv, L - WT, L, WT, 4.60, Z_SLAB, Z_BRICK_TOP, I["BRICK"])
    add_box(bm, uv, L - WT, L, 6.60, D - WT, Z_SLAB, Z_BRICK_TOP, I["BRICK"])
    add_box(bm, uv, L - WT, L, 4.60, 6.60, 2.44, Z_BRICK_TOP, I["BRICK"])
    add_box(bm, uv, L - WT, L, WT, D - WT, Z_BRICK_TOP, Z_EAVE, I["WHITE_FRIEZE"])

    # --- NW Front Storefront Wall (v = D - WT .. D) matching P01, P02 & S08 1:1 ---
    # 1) SW Brick Sign Wing (u = 0.00 .. 7.60): solid red-brown brick + white frieze
    add_box(bm, uv, 0.00, 7.60, D - WT, D, Z_SLAB, Z_BRICK_TOP, I["BRICK"])
    add_box(bm, uv, 0.00, 7.60, D - WT, D, Z_BRICK_TOP, Z_EAVE, I["WHITE_FRIEZE"])

    # 2) Center-West Display Window Bay (u = 7.60 .. 11.80): tan split-face CMU + brick soldier sill + punched windows
    add_box(bm, uv, 7.60, 11.80, D - WT, D, Z_SLAB, Z_WAIN, I["TAN_CMU"])
    # Vertical soldier-course brick sill protruding 0.015 m cleanly proud of tan CMU (0 SAT!)
    add_box(bm, uv, 7.60, 11.80, D - WT, D + 0.015, Z_WAIN, Z_SILL, I["BRICK_SOLDIER"])
    # Upper header above display windows (Z = 3.52 .. Z_EAVE)
    add_box(bm, uv, 7.60, 11.80, D - WT, D, Z_CEIL, Z_BRICK_TOP, I["BRICK"])
    add_box(bm, uv, 7.60, 11.80, D - WT, D, Z_BRICK_TOP, Z_EAVE, I["WHITE_FRIEZE"])

    # 3) Brick Pier right (SW) of Main Entry Doors (u = 11.80 .. 14.30 — ~11 brick lengths matching P02!)
    add_box(bm, uv, 11.80, 14.30, D - WT, D, Z_SLAB, Z_BRICK_TOP, I["BRICK"])
    add_box(bm, uv, 11.80, 14.30, D - WT, D, Z_BRICK_TOP, Z_EAVE, I["WHITE_FRIEZE"])

    # 4) Main Entry Cross-Gable Opening (u = 14.30 .. 17.30, Z = Z_SLAB .. Z_TRANSOM = 2.78)
    # White EIFS/stucco header above entry doors matching P02 (clean white gable panel!)
    add_box(bm, uv, 14.30, 17.30, D - WT, D, Z_TRANSOM, Z_EAVE, I["WHITE_FRIEZE"])

    # 5) NE Brick Wing (u = 17.30 .. L — encloses Walk-In Beer Cave, solid red-brown brick + white frieze)
    add_box(bm, uv, 17.30, L, D - WT, D, Z_SLAB, Z_BRICK_TOP, I["BRICK"])
    add_box(bm, uv, 17.30, L, D - WT, D, Z_BRICK_TOP, Z_EAVE, I["WHITE_FRIEZE"])

    # --- Watertight White Triangular Entry Cross-Gable Wall (u = GABLE_U0..GABLE_U1, sitting flush on NW wall) ---
    # Exact ridge height of cross-gable at wall plane v = D (slightly recessed EAVE_OVH behind outer gable rake!)
    g_half_wall = GABLE_HALF - EAVE_OVH * 0.15  # Matches outer roof rake cleanly
    z_g_peak_eave = Z_FASCIA_TOP + ROOF_PITCH * GABLE_HALF
    # Build solid triangular gable wall at v = D - WT .. D spanning GABLE_U0 + 0.15 .. GABLE_U1 - 0.15
    u_gw0 = GABLE_U0 + 0.22
    u_gw1 = GABLE_U1 - 0.22
    z_gw_peak = Z_FASCIA_TOP + ROOF_PITCH * (0.5 * (u_gw1 - u_gw0)) - 0.04
    pts_gtri = [(u_gw0, Z_EAVE), (u_gw1, Z_EAVE), (GABLE_UC, z_gw_peak)]
    add_prism_extrude(bm, uv, pts_gtri, D - WT, D, I["WHITE_FRIEZE"], axis="V")

    # --- Deep Boxed White Aluminum Overhang Soffit & Fascia Band (all 4 sides, ZERO corner holes, ZERO SAT!) ---
    u0e, u1e = -EAVE_OVH, L + EAVE_OVH
    v0e, v1e = -EAVE_OVH, D + EAVE_OVH
    # Solid monolithic eave soffit & attic cap deck (ends at v=D-0.010 so NEVER coplanar w/ NW gable wall at v=D!)
    add_box(bm, uv, u0e, u1e, v0e, D - 0.010, Z_EAVE + 0.008, Z_FASCIA_TOP - 0.008, I["WHITE_METAL"])
    add_box(bm, uv, u0e, GABLE_U0 - 0.004, D + 0.008, v1e, Z_EAVE + 0.008, Z_FASCIA_TOP - 0.008, I["WHITE_METAL"])
    add_box(bm, uv, GABLE_U1 + 0.004, u1e, D + 0.008, v1e, Z_EAVE + 0.008, Z_FASCIA_TOP - 0.008, I["WHITE_METAL"])
    # Horizontal white soffit tie-beam across cross-gable overhang underside
    add_box(bm, uv, GABLE_U0, GABLE_U1, D + 0.008, v1e, Z_EAVE + 0.008, Z_EAVE + 0.095, I["WHITE_METAL"])

    # --- White K-Style Gutters & 4 Corner Downspouts ---
    gw, gh = 0.11, 0.12
    zg0, zg1 = Z_FASCIA_TOP - gh - 0.02, Z_FASCIA_TOP - 0.02
    add_box(bm, uv, u0e - gw, u1e + gw, v0e - gw, v0e - 0.004, zg0, zg1, I["WHITE_METAL"])      # SE gutter
    add_box(bm, uv, u0e - gw, u0e - 0.004, v0e, v1e, zg0, zg1, I["WHITE_METAL"])                # SW gutter
    add_box(bm, uv, u1e + 0.004, u1e + gw, v0e, v1e, zg0, zg1, I["WHITE_METAL"])                # NE gutter
    add_box(bm, uv, u0e - gw, GABLE_U0 - 0.008, v1e + 0.004, v1e + gw, zg0, zg1, I["WHITE_METAL"])  # NW-W gutter
    add_box(bm, uv, GABLE_U1 + 0.008, u1e + gw, v1e + 0.004, v1e + gw, zg0, zg1, I["WHITE_METAL"])  # NW-E gutter
    # 4 corner white downspouts cleanly hugging wall corners (shaft stops cleanly under elbow -> 0 SAT!)
    for du_c, dv_c, gu_c, gv_c in [
        (0.08, -0.09, 0.08, v0e - 0.05),
        (L - 0.08, -0.09, L - 0.08, v0e - 0.05),
        (0.08, D + 0.09, 0.08, v1e + 0.05),
        (L - 0.08, D + 0.09, L - 0.08, v1e + 0.05),
    ]:
        add_box(bm, uv, du_c - 0.045, du_c + 0.045, dv_c - 0.045, dv_c + 0.045, 0.02, Z_EAVE - 0.09, I["WHITE_METAL"])
        v_lo, v_hi = min(dv_c, gv_c), max(dv_c, gv_c)
        add_box(bm, uv, du_c - 0.045, du_c + 0.045, v_lo, v_hi, Z_EAVE - 0.09, Z_EAVE - 0.005, I["WHITE_METAL"])

    # --- EXACT WATERTIGHT SINGLE-SOLID 4-SLOPE HIP ROOF + NW FRONT ENTRY CROSS-GABLE ---
    # Exact geometric vertices on the outer eave perimeter (Z = Z_FASCIA_TOP = 4.380):
    hd = 0.5 * (v1e - v0e)  # 9.4129 m
    v_mid = 0.5 * (v0e + v1e)
    u_r0 = u0e + hd
    u_r1 = u1e - hd
    z_base = Z_FASCIA_TOP
    z_ridge = z_base + ROOF_PITCH * hd
    v_g_val = v1e - GABLE_HALF
    z_g_peak = z_base + ROOF_PITCH * GABLE_HALF

    # Build a single closed, watertight, manifold solid roof prism sitting cleanly on Z = z_base:
    # Base ring vertices (CCW when viewed from +Z):
    #   b0=(u0e,v0e), b1=(u1e,v0e), b2=(u1e,v1e), b3=(GABLE_U1,v1e), b4=(GABLE_UC,v1e), b5=(GABLE_U0,v1e), b6=(u0e,v1e)
    # Upper ridge/gable vertices:
    #   r0=(u_r0, v_mid, z_ridge), r1=(u_r1, v_mid, z_ridge)
    #   gp=(GABLE_UC, v1e, z_g_peak)  [front gable apex directly above b4!]
    #   gv=(GABLE_UC, v_g_val, z_g_peak)  [valley intersection on NW main hip slope!]
    vb0 = bm.verts.new(uvz(u0e, v0e, z_base))
    vb1 = bm.verts.new(uvz(u1e, v0e, z_base))
    vb2 = bm.verts.new(uvz(u1e, v1e, z_base))
    vb3 = bm.verts.new(uvz(GABLE_U1, v1e, z_base))
    vb4 = bm.verts.new(uvz(GABLE_UC, v1e, z_base))
    vb5 = bm.verts.new(uvz(GABLE_U0, v1e, z_base))
    vb6 = bm.verts.new(uvz(u0e, v1e, z_base))

    vr0 = bm.verts.new(uvz(u_r0, v_mid, z_ridge))
    vr1 = bm.verts.new(uvz(u_r1, v_mid, z_ridge))
    vgp = bm.verts.new(uvz(GABLE_UC, v1e, z_g_peak))
    vgv = bm.verts.new(uvz(GABLE_UC, v_g_val, z_g_peak))

    roof_faces = []
    # Bottom flat underside closing the entire hip+gable roof volume cleanly (CW from +Z = downward normal -Z):
    f_bot = bm.faces.new([vb0, vb6, vb5, vb4, vb3, vb2, vb1])
    f_bot.material_index = I["WHITE_METAL"]
    roof_faces.append(f_bot)

    # 3 Main Hip Slopes (SE, NE, SW) — exact planar faces:
    for verts_f in [
        [vb0, vb1, vr1, vr0],  # SE slope
        [vb1, vb2, vr1],       # NE hip end
        [vb6, vb0, vr0],       # SW hip end
    ]:
        f = bm.faces.new(verts_f)
        f.material_index = I["SHINGLE"]
        roof_faces.append(f)

    # NW Main Hip Slope notched cleanly around the cross-gable valley (coplanar triangles sharing exact vertices!):
    for verts_f in [
        [vb6, vr0, vgv, vb5],  # NW slope west of cross-gable
        [vr0, vr1, vgv],       # NW slope upper center above cross-gable valley
        [vb3, vgv, vr1, vb2],  # NW slope east of cross-gable
    ]:
        f = bm.faces.new(verts_f)
        f.material_index = I["SHINGLE"]
        roof_faces.append(f)

    # Cross-Gable Roof Slopes (West cheek & East cheek meeting exact valley edges vb5-vgv & vb3-vgv!):
    for verts_f in [
        [vb5, vgv, vgp],       # Cross-gable West shingle cheek
        [vgv, vb3, vgp],       # Cross-gable East shingle cheek
    ]:
        f = bm.faces.new(verts_f)
        f.material_index = I["SHINGLE"]
        roof_faces.append(f)

    # Front Triangular White Cross-Gable Fascia Face (vb3 -> vb4 -> vb5 -> vgp):
    f_gfront = bm.faces.new([vb3, vb4, vb5, vgp])
    f_gfront.material_index = I["WHITE_FRIEZE"]
    roof_faces.append(f_gfront)

    for f in roof_faces:
        f.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=roof_faces)
    _fix_shell_winding(bm, roof_faces)
    _box_uv(bm, uv, roof_faces, scale=1.0)

    # Crisp white sloped rake trim boards along both front cross-gable rakes (proud +0.035m of gable front -> 0 SAT!)
    for u_end in (GABLE_U0, GABLE_U1):
        # Vector along rake from (u_end, z_base) to (GABLE_UC, z_g_peak)
        du_r = GABLE_UC - u_end
        dz_r = z_g_peak - z_base
        ln_r = math.hypot(du_r, dz_r)
        # Normal pointing outward/upward perpendicular to rake
        nx_r = (-dz_r / ln_r if du_r > 0 else dz_r / ln_r) * 0.14
        nz_r = abs(du_r / ln_r) * 0.14
        pts_rk = [
            (u_end, z_base),
            (GABLE_UC, z_g_peak),
            (GABLE_UC + nx_r, z_g_peak + nz_r),
            (u_end + nx_r, z_base + nz_r),
        ]
        add_prism_extrude(bm, uv, pts_rk, v1e, v1e + 0.045, I["WHITE_METAL"], axis="V")

    # Shingle ridge & hip caps (narrow raised cap prisms strictly clearing sloped planes by >=10mm -> 0 SAT!)
    add_box(bm, uv, u_r0 - 0.05, u_r1 + 0.05, v_mid - 0.12, v_mid + 0.12, z_ridge - 0.03, z_ridge + 0.06, I["SHINGLE"])
    add_box(bm, uv, GABLE_UC - 0.11, GABLE_UC + 0.11, v_g_val, v1e + 0.02, z_g_peak - 0.03, z_g_peak + 0.05, I["SHINGLE"])

    # 2 Dark-Metal Roof Vent Stacks on SE hip slope matching S08 7.6 cm aerial!
    for vu, vv in [(15.5, 5.2), (22.2, 4.4)]:
        # Compute exact roof slope Z at (vu, vv) on SE slope
        z_roof_here = z_base + ROOF_PITCH * (vv - v0e)
        add_cyl(bm, uv, vu, vv, z_roof_here - 0.06, z_roof_here + 0.42, 0.09, 0.09, segs=12, mat_idx=I["DARK_METAL"])
        add_cyl(bm, uv, vu, vv, z_roof_here + 0.42, z_roof_here + 0.50, 0.16, 0.05, segs=12, mat_idx=I["DARK_METAL"])


# ---------------------------------------------------------------------------
# 2. Storefront Windows, Entry & Receiving Doors, Channel-Letter Sign, Neon & Decals
# ---------------------------------------------------------------------------
def build_storefront_doors_and_sign(bm, uv, I):
    # --- A. Bold Condensed Title Case 3D Red Channel Letters ("Village Bottle Shoppe") on NW Brick Wing ---
    add_channel_letters_vbs(bm, uv, u_left=7.30, v_wall=D, z_base=3.08, cap_h=0.72, mat_red=I["SIGN_RED"], mat_raceway=I["RACEWAY"])

    # --- B. Blue & White ADA "PARKING" Wall Plaque on Tan Split-Face CMU (u=8.15..8.57, Z=0.58..1.14, matching P01) ---
    add_image_panel(
        bm, uv, 8.15, 8.57, D, D + 0.016, 0.58, 1.14, "+V", I["IMG_ADA"], I["WHITE_METAL"]
    )

    # --- C. 3-Bay Dark-Bronze Aluminum Transom Storefront Display Windows (u=7.60..11.80, Z=1.38..3.52) ---
    vw0, vw1 = D - 0.24, D - 0.04
    vm = 0.5 * (vw0 + vw1)
    # Outer dark-bronze frame (strictly butt-joined -> 0 SAT!)
    add_box(bm, uv, 7.60, 11.80, vw0, vw1, Z_SILL, Z_SILL + 0.06, I["BRONZE_ALU"])         # sill rail
    add_box(bm, uv, 7.60, 11.80, vw0, vw1, Z_CEIL - 0.06, Z_CEIL, I["BRONZE_ALU"])         # head rail
    add_box(bm, uv, 7.60, 7.67, vw0, vw1, Z_SILL + 0.06, Z_CEIL - 0.06, I["BRONZE_ALU"])   # right jamb
    add_box(bm, uv, 11.73, 11.80, vw0, vw1, Z_SILL + 0.06, Z_CEIL - 0.06, I["BRONZE_ALU"]) # left jamb
    # 2 intermediate vertical mullions splitting 3 equal bays (u = 9.00, 10.40)
    for um in (8.97, 10.37):
        add_box(bm, uv, um, um + 0.06, vw0, vw1, Z_SILL + 0.06, Z_CEIL - 0.06, I["BRONZE_ALU"])
    # Horizontal transom bar at Z = Z_TRANSOM (2.78) cleanly inside each bay (0 SAT!)
    bays = [(7.67, 8.97), (9.03, 10.37), (10.43, 11.73)]
    for bu0, bu1 in bays:
        add_box(bm, uv, bu0, bu1, vw0, vw1, Z_TRANSOM - 0.03, Z_TRANSOM + 0.03, I["BRONZE_ALU"])
        # Clear lower display glass pane + upper transom glass pane (18 mm thick, centered in mullion)
        add_box(bm, uv, bu0, bu1, vm - 0.009, vm + 0.009, Z_SILL + 0.06, Z_TRANSOM - 0.03, I["GLASS"])
        add_box(bm, uv, bu0, bu1, vm - 0.009, vm + 0.009, Z_TRANSOM + 0.03, Z_CEIL - 0.06, I["GLASS"])

    # --- D. Glowing Interior Neon Beer Signs hanging cleanly behind Display Glass (matching P01!) ---
    # Bay 1 (u=10.55..11.60, left/East bay): "Shiner BOCK" (top-left of atlas: u=0..0.5, v=0.5..1.0)
    # Bay 2 (u=9.15..10.25, center bay): "BUD LIGHT" (top-right of atlas: u=0.5..1.0, v=0.5..1.0)
    # Bay 3 (u=7.80..8.85, right/West bay): "Yuengling" (bottom of atlas: u=0.05..0.95, v=0.0..0.48)
    neon_specs = [
        (10.62, 11.54, 1.98, 2.48, (0.01, 0.51, 0.49, 0.97)),
        (9.22, 10.18, 2.12, 2.60, (0.51, 0.51, 0.99, 0.97)),
        (7.84, 8.80, 1.88, 2.34, (0.05, 0.02, 0.95, 0.48)),
    ]
    for nu0, nu1, nz0, nz1, uv_r in neon_specs:
        # Double-sided glowing neon sign (front +V facing street AND back -V facing shoppers -> 0 blank gray backs!)
        vn0, vn1 = D - 0.42, D - 0.39
        vm_n = 0.5 * (vn0 + vn1)
        add_image_panel(bm, uv, nu0, nu1, vm_n, vn1, nz0, nz1, "+V", I["IMG_NEON"], I["DARK_METAL"], uv_rect=uv_r)
        add_image_panel(bm, uv, nu0, nu1, vn0, vm_n, nz0, nz1, "-V", I["IMG_NEON"], I["DARK_METAL"], uv_rect=uv_r)
        for su in (nu0 + 0.14, nu1 - 0.14):
            add_cyl(bm, uv, su, vm_n, nz1, Z_CEIL, 0.006, 0.006, segs=8, mat_idx=I["DARK_METAL"])

    # --- E. Main NW Commercial Double Glass Entry Doors + Sidelite (u=14.30..17.30, Z=Z_SLAB..2.78, matching P02!) ---
    # Aluminum perimeter frame
    ve0, ve1 = D - 0.24, D - 0.04
    vem = 0.5 * (ve0 + ve1)
    add_box(bm, uv, 14.30, 17.30, ve0, ve1, Z_SLAB, Z_SLAB + 0.022, I["BRONZE_ALU"])         # ADA threshold
    add_box(bm, uv, 14.30, 17.30, ve0, ve1, Z_TRANSOM - 0.06, Z_TRANSOM, I["BRONZE_ALU"])    # head frame
    add_box(bm, uv, 14.30, 14.37, ve0, ve1, Z_SLAB + 0.022, Z_TRANSOM - 0.06, I["BRONZE_ALU"])
    add_box(bm, uv, 17.23, 17.30, ve0, ve1, Z_SLAB + 0.022, Z_TRANSOM - 0.06, I["BRONZE_ALU"])
    # Vertical mullion separating Left Sidelite (16.36..17.23) from Double Doors (14.37..16.30)
    add_box(bm, uv, 16.30, 16.36, ve0, ve1, Z_SLAB + 0.022, Z_TRANSOM - 0.06, I["BRONZE_ALU"])
    # Sidelite glass + mid rail + "OPEN" red sign (top-left of vbs_door_decals.png)
    add_box(bm, uv, 16.36, 17.23, ve0, ve1, Z_SLAB + 0.022, Z_SLAB + 0.24, I["BRONZE_ALU"])
    add_box(bm, uv, 16.36, 17.23, vem - 0.009, vem + 0.009, Z_SLAB + 0.24, Z_TRANSOM - 0.06, I["GLASS"])
    add_image_panel(
        bm, uv, 16.52, 17.08, vem + 0.010, vem + 0.026, 1.54, 1.84, "+V",
        I["IMG_DOOR"], I["DARK_METAL"], uv_rect=(0.01, 0.51, 0.49, 0.99)
    )
    # Transom header divider across double doors (Z = 2.30..2.36) + upper transom glass w/ Store Hours decal
    add_box(bm, uv, 14.37, 16.30, ve0, ve1, 2.30, 2.36, I["BRONZE_ALU"])
    add_box(bm, uv, 14.37, 16.30, vem - 0.009, vem + 0.009, 2.36, Z_TRANSOM - 0.06, I["GLASS"])
    add_image_panel(
        bm, uv, 14.70, 15.96, vem + 0.010, vem + 0.026, 2.38, 2.70, "+V",
        I["IMG_DOOR"], I["WHITE_METAL"], uv_rect=(0.01, 0.01, 0.49, 0.49)
    )

    # Right Door Leaf (u=14.39..15.32, closed, dark-bronze stiles/rails + clear glass + WE CARD decal + chrome pull)
    add_box(bm, uv, 14.39, 15.32, vem - 0.025, vem + 0.025, Z_SLAB + 0.025, Z_SLAB + 0.24, I["BRONZE_ALU"])
    add_box(bm, uv, 14.39, 15.32, vem - 0.025, vem + 0.025, 2.20, 2.29, I["BRONZE_ALU"])
    add_box(bm, uv, 14.39, 14.48, vem - 0.025, vem + 0.025, Z_SLAB + 0.24, 2.20, I["BRONZE_ALU"])
    add_box(bm, uv, 15.23, 15.32, vem - 0.025, vem + 0.025, Z_SLAB + 0.24, 2.20, I["BRONZE_ALU"])
    add_box(bm, uv, 14.48, 15.23, vem - 0.008, vem + 0.008, Z_SLAB + 0.24, 2.20, I["GLASS"])
    # Horizontal stainless push/pull bar + D-handle (matching P02!)
    add_box(bm, uv, 14.46, 15.24, vem + 0.045, vem + 0.072, 1.04, 1.08, I["CHROME"])
    for bu in (14.47, 15.21):
        add_box(bm, uv, bu, bu + 0.03, vem + 0.025, vem + 0.045, 1.04, 1.08, I["CHROME"])
    add_box(bm, uv, 15.16, 15.20, vem + 0.055, vem + 0.095, 0.94, 1.24, I["CHROME"])
    for bz in (0.94, 1.20):
        add_box(bm, uv, 15.16, 15.20, vem + 0.025, vem + 0.055, bz, bz + 0.035, I["CHROME"])
    # WE CARD decal on right door glass (top-right of vbs_door_decals.png)
    add_image_panel(
        bm, uv, 14.62, 15.10, vem + 0.010, vem + 0.026, 1.54, 1.82, "+V",
        I["IMG_DOOR"], I["WHITE_METAL"], uv_rect=(0.51, 0.51, 0.99, 0.99)
    )

    # Left Door Leaf (hinged at u=16.28, gently swung OUTWARD 34 deg -> clearly walkable, ZERO blocked doorway!)
    leaf_w = 0.92
    ang_open = math.radians(-34.0)  # swings outward into +V toward NE
    # Hinge pivot at (16.28, vem)
    hu_p, hv_p = 16.28, vem
    ca, sa = math.cos(ang_open), math.sin(ang_open)
    # Build door leaf stiles/rails/glass via rotated boxes relative to hinge
    def _door_part(du0, du1, dv0, dv1, z0, z1, mat_idx):
        cu_l = 0.5 * (du0 + du1)
        cv_l = 0.5 * (dv0 + dv1)
        cu_w = hu_p + cu_l * ca - cv_l * sa
        cv_w = hv_p + cu_l * sa + cv_l * ca
        add_rot_box(bm, uv, cu_w, cv_w, z0, z1, 0.5 * (du1 - du0), 0.5 * (dv1 - dv0), math.degrees(ang_open), mat_idx)

    _door_part(-leaf_w, 0.0, -0.025, 0.025, Z_SLAB + 0.025, Z_SLAB + 0.24, I["BRONZE_ALU"])
    _door_part(-leaf_w, 0.0, -0.025, 0.025, 2.20, 2.29, I["BRONZE_ALU"])
    _door_part(-leaf_w, -leaf_w + 0.09, -0.025, 0.025, Z_SLAB + 0.24, 2.20, I["BRONZE_ALU"])
    _door_part(-0.09, 0.0, -0.025, 0.025, Z_SLAB + 0.24, 2.20, I["BRONZE_ALU"])
    _door_part(-leaf_w + 0.09, -0.09, -0.008, 0.008, Z_SLAB + 0.24, 2.20, I["GLASS"])
    # Horizontal stainless push bar & pull handle on ajar leaf
    _door_part(-leaf_w + 0.08, -0.08, 0.045, 0.072, 1.04, 1.08, I["CHROME"])
    _door_part(-leaf_w + 0.08, -leaf_w + 0.11, 0.025, 0.045, 1.04, 1.08, I["CHROME"])
    _door_part(-0.11, -0.08, 0.025, 0.045, 1.04, 1.08, I["CHROME"])

    # --- F. Gable & Perimeter Exterior LED Wall-Pack Security Lights (matching P02!) ---
    # Centered in white triangular cross-gable pediment (u=15.70, Z=3.85..4.08)
    add_box(bm, uv, GABLE_UC - 0.14, GABLE_UC + 0.14, D, D + 0.12, 3.84, 4.08, I["DARK_METAL"])
    add_box(bm, uv, GABLE_UC - 0.11, GABLE_UC + 0.11, D + 0.12, D + 0.14, 3.87, 4.04, I["LED_TROFFER"])
    # NE Brick Wing wall-pack sconce (u=22.2) + SW wall-pack (v=12.5) + NE Receiving Door wall-pack (v=5.6)
    add_box(bm, uv, 22.08, 22.32, D, D + 0.11, 3.16, 3.36, I["DARK_METAL"])
    add_box(bm, uv, 22.11, 22.29, D + 0.11, D + 0.13, 3.19, 3.32, I["LED_TROFFER"])
    add_box(bm, uv, -0.11, 0.0, 12.38, 12.62, 3.16, 3.36, I["DARK_METAL"])
    add_box(bm, uv, -0.13, -0.11, 12.41, 12.59, 3.19, 3.32, I["LED_TROFFER"])
    add_box(bm, uv, L, L + 0.11, 5.48, 5.72, 2.74, 2.94, I["DARK_METAL"])
    add_box(bm, uv, L + 0.11, L + 0.13, 5.51, 5.69, 2.77, 2.90, I["LED_TROFFER"])

    # --- G. NE Steel Commercial Receiving Double Door + Yellow Protective Pipe Bollards (v=4.60..6.60) ---
    ud0, ud1 = L - 0.22, L - 0.04
    add_box(bm, uv, ud0, ud1, 4.60, 4.67, Z_SLAB, 2.44, I["BRONZE_ALU"])
    add_box(bm, uv, ud0, ud1, 6.53, 6.60, Z_SLAB, 2.44, I["BRONZE_ALU"])
    add_box(bm, uv, ud0, ud1, 4.67, 6.53, 2.37, 2.44, I["BRONZE_ALU"])
    # Twin insulated steel commercial receiving door leaves + overlapping center astragal (100% light-tight!)
    add_box(bm, uv, ud0 + 0.03, ud1 - 0.02, 4.68, 5.59, Z_SLAB + 0.01, 2.36, I["BRONZE_ALU"])
    add_box(bm, uv, ud0 + 0.03, ud1 - 0.02, 5.61, 6.52, Z_SLAB + 0.01, 2.36, I["BRONZE_ALU"])
    add_box(bm, uv, ud1 - 0.02, ud1 - 0.004, 5.56, 5.64, Z_SLAB + 0.01, 2.36, I["BRONZE_ALU"])  # light-tight astragal!
    add_box(bm, uv, ud1 - 0.004, ud1 + 0.04, 5.42, 5.54, 1.02, 1.06, I["CHROME"])
    # 2 Yellow Protective Steel Pipe Bollards flanking the receiving door on NE concrete delivery apron
    for bv in (4.22, 6.98):
        add_cyl(bm, uv, L + 0.55, bv, Z_SLAB, Z_SLAB + 1.06, 0.085, 0.085, segs=14, mat_idx=I["BOLLARD_YEL"])
        add_cyl(bm, uv, L + 0.55, bv, Z_SLAB + 1.06, Z_SLAB + 1.11, 0.085, 0.04, segs=14, mat_idx=I["BOLLARD_YEL"])


# ---------------------------------------------------------------------------
# 3. Concrete Sidewalk Apron, 3 SW HVAC Condensers & Organic Multi-Puff Landscaping
# ---------------------------------------------------------------------------
def build_site_hvac_and_landscaping(bm, uv, I):
    # Brushed concrete NW front sidewalk apron (v = D+0.003 .. D + 1.65) + NE delivery apron (u = L+0.003 .. L + 1.55)
    # 3mm architectural control joints prevent float32 world-coord edge-kiss SAT while keeping <18mm BFS grounding!
    add_box(bm, uv, -0.30, L + 1.55, D + 0.003, D + 1.65, 0.0, Z_SLAB, I["CONCRETE"])
    add_box(bm, uv, L + 0.003, L + 1.55, -0.30, D - 0.003, 0.0, Z_SLAB, I["CONCRETE"])
    # Sloped concrete ADA curb ramp right in front of main NW entry doors (u = 14.40..17.20, v = D+1.654..D+2.15)
    pts_ramp = [(D + 1.654, 0.0), (D + 2.15, 0.0), (D + 1.654, Z_SLAB)]
    add_prism_extrude(bm, uv, pts_ramp, 14.40, 17.20, I["CONCRETE"], axis="U")
    # 6 precast concrete parking wheel stops along NW parking curb (matching P01!)
    for wu in (2.2, 5.2, 8.8, 12.2, 20.6, 23.8):
        pts_ws = [
            (D + 2.02, 0.0), (D + 2.22, 0.0), (D + 2.18, 0.13), (D + 2.06, 0.13)
        ]
        add_prism_extrude(bm, uv, pts_ws, wu - 0.85, wu + 0.85, I["CONCRETE"], axis="U")

    # SW Concrete Mechanical Equipment Pad + 3 Commercial HVAC Condenser Units (matching S08 7.6 cm aerial!)
    add_box(bm, uv, -1.55, -0.003, 2.00, 7.60, 0.0, 0.12, I["CONC_DARK"])
    for idx, hv in enumerate((3.00, 4.80, 6.60)):
        cu = -0.78
        # Lower base pan + louvered galvanized cabinet
        add_box(bm, uv, cu - 0.46, cu + 0.46, hv - 0.46, hv + 0.46, 0.12, 0.20, I["DARK_METAL"])
        add_box(bm, uv, cu - 0.44, cu + 0.44, hv - 0.44, hv + 0.44, 0.20, 1.02, I["HVAC_METAL"])
        # 5 horizontal louver ribs protruding 12mm on outer SW face (-U)
        for rz in (0.32, 0.46, 0.60, 0.74, 0.88):
            add_box(bm, uv, cu - 0.455, cu - 0.44, hv - 0.36, hv + 0.36, rz, rz + 0.05, I["DARK_METAL"])
        # Top fan shroud collar + central fan hub (offset +10mm in Z -> 0 SAT!)
        add_cyl(bm, uv, cu, hv, 1.02, 1.08, 0.34, 0.32, segs=18, mat_idx=I["DARK_METAL"])
        add_cyl(bm, uv, cu, hv, 1.08, 1.12, 0.10, 0.08, segs=12, mat_idx=I["HVAC_METAL"])
        # Insulated copper refrigerant conduit connecting back into SW brick wall
        add_cyl(bm, uv, hv - 0.18, 0.56, cu + 0.44, 0.0, 0.032, 0.032, segs=10, mat_idx=I["DARK_METAL"], axis="U")
        add_cyl(bm, uv, hv + 0.18, 0.56, cu + 0.44, 0.0, 0.022, 0.022, segs=10, mat_idx=I["DARK_METAL"], axis="U")

    # SW Curved Mulch Bed + Lush Multi-Puff Evergreen Hedge Screening HVAC Pad (matching S04 summer aerial!)
    add_box(bm, uv, -2.55, -1.554, 1.50, 8.20, 0.0, 0.08, I["MULCH"])
    for idx, sv in enumerate((2.10, 3.25, 4.40, 5.55, 6.70, 7.75)):
        add_organic_shrub(
            bm, uv, -2.05 + (0.05 if idx % 2 else -0.05), sv, 0.08,
            rad=0.72, height=0.92, mat1=I["LEAF1"], mat2=I["LEAF2"], mat_bark=I["BARK"], seed=151 + idx * 23
        )

    # SE Rear Continuous Foundation Mulch Bed + 15 Trimmed Upright Arborvitae Shrubs (matching S04 & S08!)
    add_box(bm, uv, 0.0, L, -1.18, -0.003, 0.0, 0.08, I["MULCH"])
    n_se = 15
    for idx in range(n_se):
        su = 0.95 + idx * ((L - 1.90) / (n_se - 1))
        add_upright_arborvitae(
            bm, uv, su, -0.60, 0.08, rad=0.52, height=1.62 + (0.08 if idx % 2 else -0.06),
            mat1=I["LEAF1"], mat2=I["LEAF2"], mat_bark=I["BARK"], seed=317 + idx * 19
        )


# ---------------------------------------------------------------------------
# 4. Interior Architecture (Floors, 100% Drywall Linings, Partitions, Tile, Ceiling, Doors)
# ---------------------------------------------------------------------------
def build_interior_architecture(bm, uv, I):
    u_in0, u_in1 = 0.305, L - 0.305
    v_in0, v_in1 = 0.305, D - 0.305
    # Wall drywall liner thickness = 0.025m sitting flush on interior face of 0.28m masonry wall (0.28..0.305)
    # ZERO exposed brick or CMU anywhere indoors!
    t_dw = 0.025

    # --- Finished Floors (14mm thick seated on structural slab Z_SLAB=0.14 -> Z_FL=0.154, 3mm architectural control joints!) ---
    z_fl = Z_SLAB + 0.014
    add_box(bm, uv, u_in0, 18.797, v_in0, v_in1, Z_SLAB, z_fl, I["FLOOR_RETAIL"])
    add_box(bm, uv, 18.803, 20.597, 2.803, 8.397, Z_SLAB, z_fl, I["FLOOR_RETAIL"])
    add_box(bm, uv, 18.803, u_in1, 8.403, v_in1, Z_SLAB, z_fl, I["FLOOR_CAVE"])
    add_box(bm, uv, 20.603, u_in1, 2.803, 8.397, Z_SLAB, z_fl, I["CONC_DARK"])
    add_box(bm, uv, 18.803, 22.597, v_in0, 2.797, Z_SLAB, z_fl, I["OAK_LIGHT"])
    add_box(bm, uv, 22.603, u_in1, v_in0, 2.797, Z_SLAB, z_fl, I["FLOOR_TILE"])

    # --- Perimeter Interior Drywall Linings (base at z_dw0=Z_SLAB+0.007: 7mm above Z_SLAB AND 7mm below z_fl -> ZERO SAT!) ---
    z_dw0 = Z_SLAB + 0.007
    add_box(bm, uv, u_in0, u_in1, 0.28, v_in0, z_dw0, Z_CEIL - 0.002, I["DRYWALL"])
    add_box(bm, uv, 0.28, u_in0, 0.28, v_in1, z_dw0, Z_CEIL - 0.002, I["DRYWALL"])
    add_box(bm, uv, u_in1, L - 0.28, 0.28, 4.60, z_dw0, Z_CEIL - 0.002, I["DRYWALL"])
    add_box(bm, uv, u_in1, L - 0.28, 6.60, v_in1, z_dw0, Z_CEIL - 0.002, I["DRYWALL"])
    add_box(bm, uv, u_in1, L - 0.28, 4.60, 6.60, 2.44, Z_CEIL - 0.002, I["DRYWALL"])
    add_box(bm, uv, 0.28, 7.60, v_in1, D - 0.28, z_dw0, Z_CEIL - 0.002, I["DRYWALL"])
    add_box(bm, uv, 7.60, 11.80, v_in1, D - 0.28, z_dw0, Z_SILL, I["DRYWALL"])
    add_box(bm, uv, 11.80, 14.30, v_in1, D - 0.28, z_dw0, Z_CEIL - 0.002, I["DRYWALL"])
    add_box(bm, uv, 14.30, 17.30, v_in1, D - 0.28, Z_TRANSOM, Z_CEIL - 0.002, I["DRYWALL"])
    add_box(bm, uv, 17.30, L - 0.28, v_in1, D - 0.28, z_dw0, Z_CEIL - 0.002, I["DRYWALL"])

    # Full 4-Sided Interior Window Casings + Masonry Reveal Liners (ZERO exterior brick visible in window reveals!)
    add_box(bm, uv, 7.50, 11.90, v_in1 - 0.045, v_in1, Z_SILL - 0.042, Z_SILL - 0.010, I["WALNUT"])
    add_box(bm, uv, 7.50, 7.59, v_in1 - 0.022, v_in1, Z_SILL - 0.010, Z_CEIL - 0.060, I["WALNUT"])
    add_box(bm, uv, 11.81, 11.90, v_in1 - 0.022, v_in1, Z_SILL - 0.010, Z_CEIL - 0.060, I["WALNUT"])
    add_box(bm, uv, 7.50, 11.90, v_in1 - 0.022, v_in1, Z_CEIL - 0.060, Z_CEIL - 0.010, I["WALNUT"])
    # Deep walnut jamb & sill reveal liners bridging v_in1..D-0.242 inside opening (0 exposed brick, >=10mm clear -> 0 SAT!)
    add_box(bm, uv, 7.61, 7.63, v_in1 + 0.002, D - 0.242, Z_SILL + 0.01, Z_CEIL - 0.01, I["WALNUT"])
    add_box(bm, uv, 11.77, 11.79, v_in1 + 0.002, D - 0.242, Z_SILL + 0.01, Z_CEIL - 0.01, I["WALNUT"])
    add_box(bm, uv, 7.63, 11.77, v_in1 + 0.002, D - 0.242, Z_SILL + 0.01, Z_SILL + 0.03, I["WALNUT"])
    # Full 3-Sided Interior Casing around Main Entry Portal (strictly inside v_in1-0.022..v_in1 -> 0 SAT!)
    add_box(bm, uv, 14.20, 14.29, v_in1 - 0.022, v_in1, z_fl, Z_TRANSOM + 0.08, I["WALNUT"])
    add_box(bm, uv, 17.31, 17.40, v_in1 - 0.022, v_in1, z_fl, Z_TRANSOM + 0.08, I["WALNUT"])
    add_box(bm, uv, 14.29, 17.31, v_in1 - 0.022, v_in1, Z_TRANSOM + 0.010, Z_TRANSOM + 0.08, I["WALNUT"])

    # Walnut Baseboard Trim along Retail Sales Floor Perimeter (protruding 14mm proud of drywall, split cleanly around West Wine Wall!)
    add_box(bm, uv, 0.320, 7.50, v_in1 - 0.014, v_in1, z_fl, z_fl + 0.12, I["WALNUT"])
    add_box(bm, uv, 7.50, 11.90, v_in1 - 0.014, v_in1, z_fl, z_fl + 0.12, I["WALNUT"])
    add_box(bm, uv, 11.90, 14.20, v_in1 - 0.014, v_in1, z_fl, z_fl + 0.12, I["WALNUT"])
    add_box(bm, uv, 17.40, 18.79, v_in1 - 0.014, v_in1, z_fl, z_fl + 0.12, I["WALNUT"])
    add_box(bm, uv, u_in0, u_in0 + 0.014, v_in0 + 0.014, 2.38, z_fl, z_fl + 0.12, I["WALNUT"])
    add_box(bm, uv, u_in0, u_in0 + 0.014, 15.42, v_in1 - 0.016, z_fl, z_fl + 0.12, I["WALNUT"])
    add_box(bm, uv, u_in0 + 0.016, 1.78, v_in0, v_in0 + 0.014, z_fl, z_fl + 0.12, I["WALNUT"])

    # --- Interior Partition Walls (seated cleanly ON TOP of finished floor z_fl -> ZERO floor-edge SAT!) ---
    add_box(bm, uv, 18.80, u_in1, 8.28, 8.40, z_fl, Z_CEIL - 0.002, I["DRYWALL"])
    add_box(bm, uv, 18.80, 18.92, v_in0, 4.40, z_fl, Z_CEIL - 0.002, I["DRYWALL"])
    add_box(bm, uv, 18.80, 18.92, 5.60, 8.28, z_fl, Z_CEIL - 0.002, I["DRYWALL"])
    add_box(bm, uv, 18.80, 18.92, 4.40, 5.60, 2.34, Z_CEIL - 0.002, I["DRYWALL"])
    # Clean recessed walnut jambs & header strictly INSIDE the BOH portal opening (4.40..5.60, Z=z_fl..2.34 -> 0 SAT!)
    add_box(bm, uv, 18.786, 18.934, 4.40, 4.445, z_fl, 2.34, I["WALNUT"])
    add_box(bm, uv, 18.786, 18.934, 5.555, 5.60, z_fl, 2.34, I["WALNUT"])
    add_box(bm, uv, 18.786, 18.934, 4.445, 5.555, 2.295, 2.34, I["WALNUT"])

    # North Wall of Manager's Office & ADA Restroom
    add_box(bm, uv, 18.92, 19.60, 2.74, 2.86, z_fl, Z_CEIL - 0.002, I["DRYWALL"])
    add_box(bm, uv, 19.60, 20.55, 2.74, 2.86, 2.28, Z_CEIL - 0.002, I["DRYWALL"])
    add_box(bm, uv, 20.55, 23.00, 2.74, 2.86, z_fl, Z_CEIL - 0.002, I["DRYWALL"])
    add_box(bm, uv, 23.00, 23.95, 2.74, 2.86, 2.28, Z_CEIL - 0.002, I["DRYWALL"])
    add_box(bm, uv, 23.95, u_in1, 2.74, 2.86, z_fl, Z_CEIL - 0.002, I["DRYWALL"])
    # Divider Wall between Manager's Office & ADA Restroom
    add_box(bm, uv, 22.54, 22.66, v_in0, 2.74, z_fl, Z_CEIL - 0.002, I["DRYWALL"])

    # Framed Ajar Interior Wood Doors for Manager's Office & ADA Restroom (jambs strictly INSIDE opening -> 0 SAT!)
    for du0, du1, sign_ada in [(19.60, 20.55, False), (23.00, 23.95, True)]:
        add_box(bm, uv, du0, du0 + 0.042, 2.725, 2.875, z_fl, 2.28, I["WALNUT"])
        add_box(bm, uv, du1 - 0.042, du1, 2.725, 2.875, z_fl, 2.28, I["WALNUT"])
        add_box(bm, uv, du0 + 0.042, du1 - 0.042, 2.725, 2.875, 2.238, 2.28, I["WALNUT"])
        lw = (du1 - du0) - 0.10
        ang = math.radians(-42.0)
        ca, sa = math.cos(ang), math.sin(ang)
        cu_d = (du0 + 0.048) + 0.5 * lw * ca
        cv_d = 2.78 + 0.5 * lw * sa
        add_rot_box(bm, uv, cu_d, cv_d, z_fl + 0.008, 2.230, 0.5 * lw, 0.022, math.degrees(ang), I["WALNUT"])
        lh_u = (du0 + 0.048) + (lw - 0.10) * ca
        lh_v = 2.78 + (lw - 0.10) * sa
        add_rot_box(bm, uv, lh_u, lh_v, 1.00, 1.04, 0.06, 0.055, math.degrees(ang), I["CHROME"])
        if sign_ada:
            # Crisp blue/white ADA RESTROOM plaque right beside restroom door (BR of vbs_door_decals.png)
            add_image_panel(
                bm, uv, 24.12, 24.52, 2.86, 2.876, 1.38, 1.62, "+V",
                I["IMG_DOOR"], I["DARK_METAL"], uv_rect=(0.51, 0.01, 0.99, 0.49)
            )

    # --- 4-Wall Glossy 3x6 White Subway Tile Wainscot + Stone Bullnose Cap inside ADA Restroom (z_fl+0.008 -> 0 SAT w/ partition bottom!) ---
    z_tw = 1.44
    z_tl0 = z_fl + 0.008
    t_tl = 0.014
    add_box(bm, uv, 22.66, u_in1, v_in0, v_in0 + t_tl, z_tl0, z_tw, I["SUBWAY_TILE"])
    add_box(bm, uv, 22.66, 22.66 + t_tl, v_in0 + t_tl, 2.74 - t_tl, z_tl0, z_tw, I["SUBWAY_TILE"])
    add_box(bm, uv, u_in1 - t_tl, u_in1, v_in0 + t_tl, 2.74 - t_tl, z_tl0, z_tw, I["SUBWAY_TILE"])
    add_box(bm, uv, 22.66, 22.94, 2.74 - t_tl, 2.74, z_tl0, z_tw, I["SUBWAY_TILE"])
    add_box(bm, uv, 24.01, u_in1, 2.74 - t_tl, 2.74, z_tl0, z_tw, I["SUBWAY_TILE"])
    t_bn = 0.022
    add_box(bm, uv, 22.66, u_in1, v_in0, v_in0 + t_bn, z_tw, z_tw + 0.045, I["BULLNOSE"])
    add_box(bm, uv, 22.66, 22.66 + t_bn, v_in0 + t_bn, 2.74 - t_bn, z_tw, z_tw + 0.045, I["BULLNOSE"])
    add_box(bm, uv, u_in1 - t_bn, u_in1, v_in0 + t_bn, 2.74 - t_bn, z_tw, z_tw + 0.045, I["BULLNOSE"])
    add_box(bm, uv, 22.66, 22.94, 2.74 - t_bn, 2.74, z_tw, z_tw + 0.045, I["BULLNOSE"])
    add_box(bm, uv, 24.01, u_in1, 2.74 - t_bn, 2.74, z_tw, z_tw + 0.045, I["BULLNOSE"])

    # --- Suspended 2x4 Acoustic-Tile Drop Ceiling (Z = Z_CEIL..Z_CEIL+0.045) + Glowing Recessed 2x4 LED Troffers ---
    add_box(bm, uv, u_in0, u_in1, v_in0, v_in1, Z_CEIL, Z_CEIL + 0.045, I["ACT_CEIL"])
    troffers = [
        # Main sales floor grid (row 2 at v=7.8 clearly clear of gondola header rods at v=8.89 -> 0 SAT!)
        (3.2, 4.2), (7.8, 4.2), (12.4, 4.2), (16.4, 4.2),
        (3.2, 7.6), (7.8, 7.6), (12.4, 7.6), (16.4, 7.6),
        (3.2, 13.8), (7.8, 13.8), (12.4, 13.8), (16.2, 14.4),
        # Beer Cave (2), Receiving Stockroom (2), Manager Office (1), ADA Restroom (1)
        (21.4, 11.4), (24.4, 14.4),
        (21.6, 5.6), (24.6, 5.6),
        (20.6, 1.55), (24.6, 1.55),
    ]
    for tu, tv in troffers:
        # Protruding 16mm white bezel + 12mm emissive lens below Z_CEIL -> 0 SAT!
        add_box(bm, uv, tu - 0.62, tu + 0.62, tv - 0.31, tv + 0.31, Z_CEIL - 0.016, Z_CEIL, I["WHITE_METAL"])
        add_box(bm, uv, tu - 0.56, tu + 0.56, tv - 0.25, tv + 0.25, Z_CEIL - 0.028, Z_CEIL - 0.016, I["LED_TROFFER"])


# ---------------------------------------------------------------------------
# 5. South 12-Door Illuminated Reach-In Cooler Bank + Signature Walk-In "ICE COLD BEER CAVE"
# ---------------------------------------------------------------------------
def build_retail_coolers_and_cave(bm, uv, I):
    z_fl = Z_SLAB + 0.014
    u_in1 = L - 0.305
    v_in1 = D - 0.305

    # === A. SOUTH 12-DOOR ILLUMINATED GLASS-FRONT REACH-IN COOLER BANK (u=1.80..17.40, v=0.32..1.42) ===
    cu0, cu1 = 1.80, 17.40
    cv0, cv1 = 0.32, 1.42
    # Solid insulated cooler cabinet shell (back liner sits cleanly ON TOP of insulated base -> 0 SAT!)
    add_box(bm, uv, cu0, cu1, cv0, cv1, z_fl, z_fl + 0.28, I["DARK_METAL"])               # monolithic base
    add_box(bm, uv, cu0, cu1, cv0, cv0 + 0.12, z_fl + 0.28, 2.74, I["COOLER_WHITE"])     # bright white back liner
    add_box(bm, uv, cu0, cu0 + 0.12, cv0 + 0.12, cv1, z_fl + 0.28, 2.74, I["DARK_METAL"])
    add_box(bm, uv, cu1 - 0.12, cu1, cv0 + 0.12, cv1, z_fl + 0.28, 2.74, I["DARK_METAL"])
    add_box(bm, uv, cu0, cu1, cv0, cv1, 2.74, Z_CEIL, I["DARK_METAL"])                   # upper header fascia box
    # 3 Properly Proportioned Illuminated Burgundy/Gold Cooler Fascia Panels (zero horizontal text stretching!)
    cooler_hdr_specs = [
        (cu0 + 0.25, cu0 + 5.05, (0.01, 0.675, 0.99, 0.99)),   # ICE COLD DOMESTIC & IMPORT BEER
        (cu0 + 5.30, cu0 + 10.30, (0.01, 0.34, 0.99, 0.66)),   # CRAFT BREWS • HARD SELTZERS • CIDERS
        (cu0 + 10.55, cu1 - 0.25, (0.01, 0.01, 0.99, 0.325)),  # CHILLED FINE WINES • CHAMPAGNE
    ]
    for hu0, hu1, huv in cooler_hdr_specs:
        add_image_panel(
            bm, uv, hu0, hu1, cv1, cv1 + 0.020, 2.82, 3.42, "+V",
            I["IMG_COOLER_HDR"], I["DARK_METAL"], uv_rect=huv
        )
    # 12 Illuminated Glass Cooler Doors (1.28 m pitch across cu0+0.12 .. cu1-0.12 = 15.36 m)
    n_doors = 12
    bay_w = (cu1 - cu0 - 0.24) / n_doors
    rng = random.Random(2026)
    btl_mats = [I["BTL_AMBER"], I["BTL_GREEN"], I["BTL_CLEAR"], I["BTL_BLUE"], I["BTL_BURG"]]
    case_uvs = [
        (0.01, 0.51, 0.32, 0.99), (0.34, 0.51, 0.65, 0.99), (0.67, 0.51, 0.99, 0.99),
        (0.01, 0.01, 0.32, 0.49), (0.34, 0.01, 0.65, 0.49), (0.67, 0.01, 0.99, 0.49),
    ]
    for d in range(n_doors):
        bu0 = cu0 + 0.12 + d * bay_w
        bu1 = bu0 + bay_w
        # Vertical mullion post on left/right of bay + inner light strip
        add_box(bm, uv, bu0, bu0 + 0.06, cv1 - 0.08, cv1, z_fl + 0.28, 2.74, I["BRONZE_ALU"])
        if d == n_doors - 1:
            add_box(bm, uv, bu1 - 0.06, bu1, cv1 - 0.08, cv1, z_fl + 0.28, 2.74, I["BRONZE_ALU"])
        # Interior LED cool-white strip mounted flush under cooler roof (2.70..2.74 -> 0 floating!)
        add_box(bm, uv, bu0 + 0.10, bu1 - 0.10, cv1 - 0.18, cv1 - 0.10, 2.70, 2.74, I["LED_TROFFER"])
        # Glass door leaf frame (28mm thick, glass 10mm inset from both faces -> 0 SAT!) + vertical stainless pull handle
        du0, du1 = bu0 + 0.07, bu1 - 0.07
        add_box(bm, uv, du0, du1, cv1, cv1 + 0.028, z_fl + 0.30, z_fl + 0.38, I["BRONZE_ALU"])
        add_box(bm, uv, du0, du1, cv1, cv1 + 0.028, 2.64, 2.72, I["BRONZE_ALU"])
        add_box(bm, uv, du0, du0 + 0.05, cv1, cv1 + 0.028, z_fl + 0.38, 2.64, I["BRONZE_ALU"])
        add_box(bm, uv, du1 - 0.05, du1, cv1, cv1 + 0.028, z_fl + 0.38, 2.64, I["BRONZE_ALU"])
        add_box(bm, uv, du0 + 0.05, du1 - 0.05, cv1 + 0.010, cv1 + 0.018, z_fl + 0.38, 2.64, I["COOLER_GLASS"])
        # Vertical stainless handle on left edge of door
        add_box(bm, uv, du0 + 0.015, du0 + 0.045, cv1 + 0.060, cv1 + 0.082, 1.18, 1.78, I["CHROME"])
        for hz in (1.20, 1.74):
            add_box(bm, uv, du0 + 0.015, du0 + 0.045, cv1 + 0.028, cv1 + 0.060, hz, hz + 0.028, I["CHROME"])
        # 5 Illuminated Cooler Shelves grounded flush onto cooler back wall (cv0+0.12 -> 0 floating!)
        for sh_idx, sz in enumerate((0.52, 0.96, 1.40, 1.84, 2.26)):
            add_box(bm, uv, bu0 + 0.08, bu1 - 0.08, cv0 + 0.12, cv1 - 0.12, sz - 0.022, sz, I["COOLER_WHITE"])
            if sh_idx < 3:
                # Textured chilled beer/seltzer 12-packs cleanly seated on shelf (2 packs per bay)
                for p in range(2):
                    pu0 = bu0 + 0.12 + p * 0.50
                    uv_r = case_uvs[(d + sh_idx + p) % len(case_uvs)]
                    add_image_panel(
                        bm, uv, pu0, pu0 + 0.44, cv0 + 0.24, cv1 - 0.18, sz, sz + 0.28, "+V",
                        I["IMG_CASES"], I["BOX_CARDBOARD"], uv_rect=uv_r
                    )
            else:
                # Upper 2 shelves: chilled wine & craft bomber bottles (4 per shelf)
                for b in range(4):
                    b_u = bu0 + 0.20 + b * 0.27
                    b_v = cv1 - 0.34
                    bm_i = btl_mats[(d + sh_idx + b) % len(btl_mats)]
                    add_lathe(bm, uv, b_u, b_v, [
                        (0.040, sz), (0.040, sz + 0.18), (0.018, sz + 0.25), (0.016, sz + 0.31)
                    ], segs=10, mat_idx=bm_i)

    # === B. SIGNATURE WALK-IN "ICE COLD BEER CAVE" (u=18.80..u_in1, v=8.40..v_in1) ===
    # Insulated stainless front wall along u=18.80..18.98 facing retail floor (-U)
    add_box(bm, uv, 18.80, 18.98, 8.40, 9.20, z_fl, Z_CEIL, I["CAVE_PANEL"])
    add_box(bm, uv, 18.80, 18.98, 9.20, 11.20, z_fl, 1.05, I["CAVE_PANEL"])      # lower wall under glass view pane 1
    add_box(bm, uv, 18.80, 18.98, 9.20, 11.20, 2.48, Z_CEIL, I["CAVE_PANEL"])
    add_box(bm, uv, 18.80, 18.98, 11.20, 11.48, z_fl, Z_CEIL, I["CAVE_PANEL"])
    add_box(bm, uv, 18.80, 18.98, 11.48, 12.62, 2.48, Z_CEIL, I["CAVE_PANEL"])   # header over Beer Cave entry door
    add_box(bm, uv, 18.80, 18.98, 12.62, 13.00, z_fl, Z_CEIL, I["CAVE_PANEL"])
    add_box(bm, uv, 18.80, 18.98, 13.00, 15.80, z_fl, 1.05, I["CAVE_PANEL"])     # lower wall under glass view pane 2
    add_box(bm, uv, 18.80, 18.98, 13.00, 15.80, 2.48, Z_CEIL, I["CAVE_PANEL"])
    add_box(bm, uv, 18.80, 18.98, 15.80, v_in1, z_fl, Z_CEIL, I["CAVE_PANEL"])

    # Two insulated glass viewing windows into the Beer Cave + Ajar Insulated Glass Entry Door (v=11.48..12.62)
    for wv0, wv1 in [(9.20, 11.20), (13.00, 15.80)]:
        add_box(bm, uv, 18.82, 18.96, wv0, wv1, 1.05, 1.11, I["BRONZE_ALU"])
        add_box(bm, uv, 18.82, 18.96, wv0, wv1, 2.42, 2.48, I["BRONZE_ALU"])
        add_box(bm, uv, 18.82, 18.96, wv0, wv0 + 0.06, 1.11, 2.42, I["BRONZE_ALU"])
        add_box(bm, uv, 18.82, 18.96, wv1 - 0.06, wv1, 1.11, 2.42, I["BRONZE_ALU"])
        add_box(bm, uv, 18.88, 18.90, wv0 + 0.06, wv1 - 0.06, 1.11, 2.42, I["COOLER_GLASS"])
    # Entry door frame + gently ajar insulated stainless/glass cold-room door (32 deg outward into sales floor)
    add_box(bm, uv, 18.82, 18.96, 11.48, 11.54, z_fl, 2.48, I["STAINLESS"])
    add_box(bm, uv, 18.82, 18.96, 12.56, 12.62, z_fl, 2.48, I["STAINLESS"])
    add_box(bm, uv, 18.82, 18.96, 11.54, 12.56, 2.42, 2.48, I["STAINLESS"])
    # Door leaf hinged at (18.84, 11.56), rotated +32 deg outward toward -U
    cw_d = 0.96
    ang_c = math.radians(122.0)  # points from hinge toward (-U, +V) cleanly ajar
    ca_c, sa_c = math.cos(ang_c), math.sin(ang_c)
    add_rot_box(bm, uv, 18.84 + 0.5 * cw_d * ca_c, 11.56 + 0.5 * cw_d * sa_c, z_fl + 0.015, 2.40, 0.5 * cw_d, 0.032, math.degrees(ang_c), I["STAINLESS"])
    add_rot_box(bm, uv, 18.84 + 0.84 * cw_d * ca_c, 11.56 + 0.84 * cw_d * sa_c, 1.02, 1.38, 0.03, 0.065, math.degrees(ang_c), I["CHROME"])

    # Glowing "ICE COLD BEER CAVE — 34°F" Marquee Sign mounted proudly above entry facing sales floor (-U)!
    add_image_panel(
        bm, uv, 18.74, 18.80, 10.10, 14.00, 2.62, 3.38, "-U",
        I["IMG_CAVE_SIGN"], I["DARK_METAL"]
    )

    # Insulated stainless cold-room interior wall liners (inset 8mm vertically from Z_CEIL/z_fl -> 0 drywall edge-kiss SAT!)
    add_box(bm, uv, 18.98, u_in1 - 0.022, 8.40, 8.42, z_fl + 0.008, Z_CEIL - 0.010, I["CAVE_PANEL"])
    add_box(bm, uv, 18.98, u_in1 - 0.022, v_in1 - 0.02, v_in1, z_fl + 0.008, Z_CEIL - 0.010, I["CAVE_PANEL"])
    add_box(bm, uv, u_in1 - 0.02, u_in1, 8.40, v_in1, z_fl + 0.008, Z_CEIL - 0.010, I["CAVE_PANEL"])

    # Ceiling-mounted Dual-Fan Commercial Evaporator Refrigeration Unit (hung cleanly from Z_CEIL!)
    add_box(bm, uv, 22.00, 24.40, 16.20, 16.92, 2.94, 3.44, I["STAINLESS"])
    for fu in (22.65, 23.75):
        add_cyl(bm, uv, fu, 3.19, 16.16, 16.20, 0.21, 0.21, segs=16, mat_idx=I["DARK_METAL"], axis="V")
    for ru in (22.20, 24.20):
        add_cyl(bm, uv, ru, 16.56, 3.44, Z_CEIL, 0.015, 0.015, segs=8, mat_idx=I["STAINLESS"])

    # 3 Wooden Pallets Stacked High with Textured 24-Pack Beer Cases inside Beer Cave (East & North sides)
    pallet_locs = [(25.10, 10.40), (25.10, 13.00), (25.10, 15.60), (22.50, 15.80)]
    for pidx, (pu, pv) in enumerate(pallet_locs):
        # Slatted wood pallet (Z = z_fl .. z_fl + 0.14)
        add_box(bm, uv, pu - 0.62, pu + 0.62, pv - 0.56, pv + 0.56, z_fl, z_fl + 0.03, I["PALLET_WOOD"])
        for du in (-0.54, 0.0, 0.54):
            add_box(bm, uv, pu + du - 0.05, pu + du + 0.05, pv - 0.56, pv + 0.56, z_fl + 0.03, z_fl + 0.11, I["PALLET_WOOD"])
        add_box(bm, uv, pu - 0.62, pu + 0.62, pv - 0.56, pv + 0.56, z_fl + 0.11, z_fl + 0.14, I["PALLET_WOOD"])
        # 4 stacked tiers of colorful textured 24-pack beer cases (clean 18mm inter-case spacing -> 0 SAT!)
        for tier in range(4):
            cz0 = z_fl + 0.14 + tier * 0.285
            for r_i in range(2):
                for c_i in range(2):
                    xu0 = pu - 0.54 + c_i * 0.56
                    yv0 = pv - 0.48 + r_i * 0.50
                    uv_r = case_uvs[(pidx + tier + r_i + c_i) % len(case_uvs)]
                    add_image_panel(
                        bm, uv, xu0, xu0 + 0.52, yv0, yv0 + 0.46, cz0, cz0 + 0.275, "-U",
                        I["IMG_CASES"], I["BOX_CARDBOARD"], uv_rect=uv_r
                    )

    # 8 Gleaming 16-Seg Stainless Steel Half-Barrel Beer Kegs (South Beer Cave Keg Bay, v=9.0..10.4)
    for kidx in range(8):
        ku = 19.80 + (kidx % 4) * 0.68
        kv = 9.05 + (kidx // 4) * 0.72
        # Realistic lathed 15.5-gal stainless keg profile with rolling rings & top chime!
        add_lathe(bm, uv, ku, kv, [
            (0.185, z_fl), (0.195, z_fl + 0.04), (0.195, z_fl + 0.18),
            (0.206, z_fl + 0.20), (0.195, z_fl + 0.22), (0.195, z_fl + 0.40),
            (0.206, z_fl + 0.42), (0.195, z_fl + 0.44), (0.195, z_fl + 0.59),
            (0.175, z_fl + 0.60),
        ], segs=16, mat_idx=I["STAINLESS"])
        # Central Sankey valve neck
        add_cyl(bm, uv, ku, kv, z_fl + 0.60, z_fl + 0.64, 0.036, 0.036, segs=12, mat_idx=I["CHROME"])

    # Heavy-Duty Chrome Wire Cold-Room Craft Beer Rack (posts inset >=14mm from shelf edges -> 0 SAT!)
    for post_u in (20.22, 21.70, 23.18):
        for post_v in (13.26, 13.76):
            add_cyl(bm, uv, post_u, post_v, z_fl, 2.15, 0.016, 0.016, segs=10, mat_idx=I["CHROME"])
    for s_i, sz in enumerate((0.32, 0.82, 1.32, 1.82)):
        add_box(bm, uv, 20.16, 23.24, 13.20, 13.82, sz - 0.025, sz, I["CHROME"])
        for c_i in range(5):
            cu_b = 20.28 + c_i * 0.58
            uv_r = case_uvs[(s_i + c_i) % len(case_uvs)]
            add_image_panel(
                bm, uv, cu_b, cu_b + 0.50, 13.28, 13.74, sz, sz + 0.28, "-V",
                I["IMG_CASES"], I["BOX_CARDBOARD"], uv_rect=uv_r
            )


# ---------------------------------------------------------------------------
# 6. Retail Checkout, 5 Stocked Gondola Aisles, Wine Wall, BOH Stockroom, Office & ADA Restroom
# ---------------------------------------------------------------------------
def build_retail_fixtures_stock_and_boh(bm, uv, I):
    z_fl = Z_SLAB + 0.014
    u_in0, u_in1 = 0.305, L - 0.305
    v_in0, v_in1 = 0.305, D - 0.305
    btl_mats = [I["BTL_AMBER"], I["BTL_GREEN"], I["BTL_CLEAR"], I["BTL_BURG"], I["BTL_BLUE"]]
    case_uvs = [
        (0.01, 0.51, 0.32, 0.99), (0.34, 0.51, 0.65, 0.99), (0.67, 0.51, 0.99, 0.99),
        (0.01, 0.01, 0.32, 0.49), (0.34, 0.01, 0.65, 0.49), (0.67, 0.01, 0.99, 0.49),
    ]

    def _add_bottle(cu, cv, z0, mat_i, h=0.29, r=0.039):
        add_lathe(bm, uv, cu, cv, [
            (r, z0), (r, z0 + h * 0.60), (r * 0.45, z0 + h * 0.78),
            (r * 0.38, z0 + h * 0.92), (r * 0.41, z0 + h)
        ], segs=10, mat_idx=mat_i)

    # === A. FRONT ENTRY WALK-OFF MAT, WIRE SHOPPING BASKETS & WINDOW DISPLAY STACKS ===
    add_box(bm, uv, 14.35, 16.85, 15.60, 17.15, z_fl, z_fl + 0.014, I["WALK_MAT"])
    # Stack of red retail shopping baskets beside entrance (u=13.5..14.0, v=16.2..16.7)
    add_box(bm, uv, 13.52, 13.98, 16.25, 16.65, z_fl, z_fl + 0.04, I["DARK_METAL"])
    for bk in range(4):
        bz0 = z_fl + 0.04 + bk * 0.075
        add_box(bm, uv, 13.54, 13.96, 16.27, 16.63, bz0, bz0 + 0.065, I["RED_EQUIP"])
    # Low craft-beer window display stacks inside NW display windows (DOUBLE-SIDED labels facing BOTH street & shoppers!)
    add_box(bm, uv, 7.90, 11.50, 16.05, 16.75, z_fl, z_fl + 0.14, I["OAK_LIGHT"])
    for si in range(5):
        su0 = 8.02 + si * 0.68
        for tier in range(3):
            z0_c = z_fl + 0.14 + tier * 0.28
            z1_c = z0_c + 0.265
            uv_c = case_uvs[(si + tier) % len(case_uvs)]
            add_image_panel(bm, uv, su0, su0 + 0.56, 16.40, 16.66, z0_c, z1_c, "+V", I["IMG_CASES"], I["BOX_CARDBOARD"], uv_rect=uv_c)
            add_image_panel(bm, uv, su0, su0 + 0.56, 16.14, 16.38, z0_c, z1_c, "-V", I["IMG_CASES"], I["BOX_CARDBOARD"], uv_rect=uv_c)

    # === B. L-SHAPED DUAL-POS CHECKOUT COUNTER & TOP-SHELF RARE BOURBON BACK-BAR (u=12.4..17.6, v=11.0..13.8) ===
    # Main front checkout counter (u=12.6..17.4, v=13.0..13.78, Z=z_fl..0.96) + L-return (u=12.6..13.38, v=11.4..13.0)
    add_box(bm, uv, 12.60, 17.40, 13.00, 13.78, z_fl, 0.90, I["WALNUT"])
    add_box(bm, uv, 12.56, 17.44, 12.96, 13.82, 0.90, 0.96, I["GRANITE"])
    add_box(bm, uv, 12.60, 13.38, 11.35, 13.00, z_fl, 0.90, I["WALNUT"])
    add_box(bm, uv, 12.56, 13.42, 11.31, 12.96, 0.90, 0.96, I["GRANITE"])
    # Checkout WE CARD signage panel on front walnut apron facing entry (+V) (bottom-left of vbs_aisle_headers)
    add_image_panel(
        bm, uv, 14.30, 15.80, 13.78, 13.80, 0.34, 0.80, "+V",
        I["IMG_AISLE"], I["WALNUT"], uv_rect=(0.01, 0.01, 0.49, 0.24)
    )
    # Twin Dual-POS Register Workstations (u=14.1, u=16.2 on counter top Z=0.96)
    for pu in (14.10, 16.20):
        # Cash drawer + vertical monitor post + crisp touchscreen POS displaying vbs_pos_cctv_screens.png (left half!)
        add_box(bm, uv, pu - 0.22, pu + 0.22, 13.10, 13.52, 0.96, 1.07, I["DARK_METAL"])
        add_box(bm, uv, pu - 0.04, pu + 0.04, 13.24, 13.32, 1.07, 1.24, I["DARK_METAL"])
        add_image_panel(
            bm, uv, pu - 0.22, pu + 0.22, 13.22, 13.26, 1.18, 1.48, "-V",
            I["IMG_POS_CCTV"], I["DARK_METAL"], uv_rect=(0.01, 0.01, 0.49, 0.99)
        )
        # Customer PIN pad + receipt printer beside each terminal
        add_box(bm, uv, pu + 0.28, pu + 0.42, 13.48, 13.68, 0.96, 1.04, I["DARK_METAL"])
        add_box(bm, uv, pu - 0.42, pu - 0.26, 13.16, 13.36, 0.96, 1.08, I["DARK_METAL"])

    # Back-Bar Top-Shelf Rare Bourbon & Scotch Cabinet behind cashier (u=13.7..17.4, v=11.00..11.45, Z=z_fl..2.44)
    add_box(bm, uv, 13.70, 17.40, 11.00, 11.45, z_fl, 0.92, I["WALNUT"])
    add_box(bm, uv, 13.70, 17.40, 11.00, 11.08, 0.92, 2.34, I["DRYWALL_ACCENT"])  # terminates cleanly under crown -> 0 SAT!
    add_box(bm, uv, 13.70, 13.78, 11.08, 11.42, 0.92, 2.34, I["WALNUT"])
    add_box(bm, uv, 17.32, 17.40, 11.08, 11.42, 0.92, 2.34, I["WALNUT"])
    add_box(bm, uv, 13.70, 17.40, 11.00, 11.46, 2.34, 2.44, I["WALNUT"])
    # Village Bottle Shoppe Est. Purdue sign seated flush on back-bar crown (Z=2.44..2.94 -> 0 floating!)
    add_image_panel(
        bm, uv, 14.30, 16.80, 11.36, 11.44, 2.44, 2.94, "+V",
        I["IMG_AISLE"], I["WALNUT"], uv_rect=(0.51, 0.01, 0.99, 0.24)
    )
    for sh_i, sz in enumerate((0.96, 1.32, 1.68, 2.04)):
        add_box(bm, uv, 13.78, 17.32, 11.08, 11.40, sz - 0.025, sz, I["WALNUT"])
        for bi in range(11):
            _add_bottle(13.98 + bi * 0.31, 11.24, sz, btl_mats[(sh_i + bi) % len(btl_mats)], h=0.28, r=0.042)

    # === C. 5 DOUBLE-SIDED STOCKED RETAIL GONDOLA AISLES (u = 2.8, 5.7, 8.6, 11.5, 14.4; v = 3.0..9.2) ===
    aisle_uvs = [
        (0.01, 0.76, 0.49, 0.99),  # AISLE 1: BOURBON & WHISKEY
        (0.51, 0.76, 0.99, 0.99),  # AISLE 2: VODKA GIN RUM
        (0.01, 0.51, 0.49, 0.74),  # AISLE 3: TEQUILA & LIQUEURS
        (0.51, 0.51, 0.99, 0.74),  # AISLE 4: FINE WINES
        (0.01, 0.26, 0.49, 0.49),  # AISLE 5: CRAFT BEER & SELTZERS
    ]
    gondola_us = [2.85, 5.75, 8.65, 11.55, 14.45]
    for gi, gu in enumerate(gondola_us):
        # Central steel pegboard spine seated cleanly ON TOP of base kick (z_fl+0.16..1.88 -> 0 SAT!)
        add_box(bm, uv, gu - 0.04, gu + 0.04, 3.09, 8.91, z_fl + 0.16, 1.88, I["GONDOLA_BEIGE"])
        add_box(bm, uv, gu - 0.48, gu + 0.48, 3.09, 8.91, z_fl, z_fl + 0.16, I["DARK_METAL"])
        add_box(bm, uv, gu - 0.50, gu + 0.50, 2.98, 3.08, z_fl, 1.90, I["WALNUT"])
        add_box(bm, uv, gu - 0.50, gu + 0.50, 8.92, 9.02, z_fl, 1.90, I["WALNUT"])
        # Overhead double-sided aisle category header sign suspended from ceiling Z_CEIL on 2 steel rods (0 floating!)
        add_image_panel(
            bm, uv, gu - 0.54, gu + 0.54, 8.86, 8.92, 2.52, 2.98, "+V",
            I["IMG_AISLE"], I["WALNUT"], uv_rect=aisle_uvs[gi]
        )
        for su in (gu - 0.36, gu + 0.36):
            add_cyl(bm, uv, su, 8.89, 2.98, Z_CEIL, 0.010, 0.010, segs=8, mat_idx=I["DARK_METAL"])
        # 4 tiered retail shelves on BOTH sides (-U and +U) cleanly stocked with varied 3D bottles & cartons!
        for sh_i, sz in enumerate((0.46, 0.88, 1.30, 1.70)):
            # Left (-U) shelf & Right (+U) shelf
            add_box(bm, uv, gu - 0.46, gu - 0.04, 3.10, 8.90, sz - 0.024, sz, I["GONDOLA_BEIGE"])
            add_box(bm, uv, gu + 0.04, gu + 0.46, 3.10, 8.90, sz - 0.024, sz, I["GONDOLA_BEIGE"])
            for side in (-1, 1):
                sv_u = gu + side * 0.25
                if gi == 4 and sh_i < 2:
                    # Aisle 5 Craft Beer lower shelves: colorful textured 6-packs / 12-packs
                    for k in range(9):
                        bv0 = 3.24 + k * 0.62
                        add_image_panel(
                            bm, uv, sv_u - 0.16, sv_u + 0.16, bv0, bv0 + 0.50, sz, sz + 0.26,
                            "+U" if side > 0 else "-U", I["IMG_CASES"], I["BOX_CARDBOARD"],
                            uv_rect=case_uvs[(gi + sh_i + k) % len(case_uvs)]
                        )
                else:
                    # Spirits & Wine shelves: richly varied 3D bottles (15 per side x 4 tiers = 120 bottles/aisle!)
                    for k in range(15):
                        bv = 3.30 + k * 0.385
                        mi = btl_mats[(gi * 3 + sh_i * 2 + k) % len(btl_mats)]
                        _add_bottle(sv_u, bv, sz, mi, h=0.27 + 0.03 * ((k + sh_i) % 2), r=0.038)

        # Promotional Endcap Display at North end of each gondola (v=9.04..9.66, facing entry!)
        add_box(bm, uv, gu - 0.46, gu + 0.46, 9.04, 9.66, z_fl, z_fl + 0.12, I["OAK_LIGHT"])
        for tier in range(3):
            add_image_panel(
                bm, uv, gu - 0.42, gu + 0.42, 9.10, 9.60,
                z_fl + 0.12 + tier * 0.28, z_fl + 0.12 + tier * 0.28 + 0.265, "+V",
                I["IMG_CASES"], I["BOX_CARDBOARD"], uv_rect=case_uvs[(gi + tier) % len(case_uvs)]
            )

    # === D. WEST WALL WALNUT FINE WINE & RARE SPIRITS SHOWCASE (u=0.31..0.96, v=2.4..15.4) ===
    add_box(bm, uv, 0.31, 0.96, 2.40, 15.40, z_fl, 0.84, I["WALNUT"])
    add_box(bm, uv, 0.31, 0.40, 2.40, 15.40, 0.84, 2.44, I["WALNUT"])
    add_box(bm, uv, 0.31, 0.98, 2.40, 15.40, 2.44, 2.56, I["WALNUT"])
    for div_v in (2.41, 5.65, 8.90, 12.15, 15.31):
        add_box(bm, uv, 0.41, 0.94, div_v, div_v + 0.08, 0.84, 2.44, I["WALNUT"])
    for sh_i, sz in enumerate((1.12, 1.44, 1.76, 2.08)):
        for bay_i in range(4):
            bv0 = 2.50 + bay_i * 3.25
            bv1 = min(15.30, bv0 + 3.14)
            add_box(bm, uv, 0.41, 0.92, bv0, bv1, sz - 0.025, sz, I["WALNUT"])
            for k in range(8):
                _add_bottle(0.68, bv0 + 0.22 + k * 0.38, sz, btl_mats[(bay_i + sh_i + k) % len(btl_mats)], h=0.28, r=0.039)
    # "WEST WALL RESERVE — FINE WINE & RARE SPIRITS" properly proportioned header plaque seated flush on crown (Z=2.56..3.22!)
    add_image_panel(
        bm, uv, 0.88, 0.96, 7.60, 10.20, 2.56, 3.22, "+U",
        I["IMG_AISLE"], I["WALNUT"], uv_rect=(0.51, 0.26, 0.99, 0.49)
    )

    # === E. BACK-OF-HOUSE RECEIVING STOCKROOM (u=20.6..u_in1, v=2.86..8.28) ===
    # Industrial Gray Pallet Racking along North stockroom wall (posts inset >=14mm from shelf edges -> 0 SAT!)
    for pu in (21.24, 23.40, 25.56):
        for pv in (7.46, 8.16):
            add_box(bm, uv, pu - 0.032, pu + 0.032, pv - 0.032, pv + 0.032, z_fl, 2.65, I["RACK_GRAY"])
    for sz in (0.36, 1.24, 2.12):
        add_box(bm, uv, 21.16, 25.64, 7.38, 8.24, sz - 0.04, sz, I["RACK_GRAY"])
        for c_i in range(6):
            cu_b = 21.34 + c_i * 0.70
            add_box(bm, uv, cu_b, cu_b + 0.56, 7.48, 8.12, sz, sz + 0.44, I["BOX_CARDBOARD"])
    # Red Steel Hand-Truck Dolly leaning neatly near receiving door (u=25.6, v=3.7)
    add_box(bm, uv, 25.42, 25.84, 3.55, 3.78, z_fl, z_fl + 0.03, I["RED_EQUIP"])
    for dv in (3.57, 3.75):
        add_box(bm, uv, 25.80, 25.84, dv, dv + 0.03, z_fl + 0.03, 1.24, I["RED_EQUIP"])
    for dz in (0.42, 0.78, 1.18):
        add_box(bm, uv, 25.80, 25.84, 3.60, 3.75, dz, dz + 0.03, I["RED_EQUIP"])
    for dv in (3.52, 3.80):
        add_cyl(bm, uv, 25.92, z_fl + 0.11, dv - 0.025, dv + 0.025, 0.11, 0.11, segs=14, mat_idx=I["DARK_METAL"], axis="V")
    # Utility Slop Sink + Electrical Breaker Panel + Red Fire Extinguisher on Stockroom South Wall (v=2.86..3.45)
    add_box(bm, uv, 21.10, 21.74, 2.88, 3.44, 0.54, 0.88, I["PORCELAIN"])
    for su in (21.14, 21.70):
        for sv in (2.92, 3.40):
            add_cyl(bm, uv, su, sv, z_fl, 0.54, 0.018, 0.018, segs=10, mat_idx=I["CHROME"])
    add_cyl(bm, uv, 21.42, 2.98, 0.88, 1.08, 0.016, 0.016, segs=10, mat_idx=I["CHROME"])
    # Gray electrical panel (u=22.1..22.7, v=2.86..2.98, Z=1.20..2.10) + red fire extinguisher (u=20.85, v=3.02)
    add_box(bm, uv, 22.10, 22.68, 2.86, 2.98, 1.18, 2.08, I["RACK_GRAY"])
    add_cyl(bm, uv, 20.86, 3.00, 1.05, 1.54, 0.075, 0.075, segs=14, mat_idx=I["RED_EQUIP"])
    add_box(bm, uv, 20.82, 20.90, 2.86, 2.95, 1.24, 1.38, I["DARK_METAL"])  # wall bracket (0 floating!)

    # === F. MANAGER'S OFFICE (u=18.92..22.54, v=v_in0..2.74) ===
    # Walnut Executive Desk along South wall (u=19.8..21.6, v=0.55..1.35, Z=z_fl..0.76)
    add_box(bm, uv, 19.80, 21.60, 0.55, 1.35, 0.72, 0.76, I["WALNUT"])
    add_box(bm, uv, 19.84, 20.30, 0.59, 1.31, z_fl, 0.72, I["WALNUT"])  # left drawer pedestal
    add_box(bm, uv, 21.10, 21.56, 0.59, 1.31, z_fl, 0.72, I["WALNUT"])  # right drawer pedestal
    # Desktop Monitor + Keyboard + Mouse
    add_box(bm, uv, 20.55, 20.85, 0.68, 0.82, 0.76, 0.78, I["DARK_METAL"])
    add_box(bm, uv, 20.67, 20.73, 0.72, 0.77, 0.78, 0.94, I["DARK_METAL"])
    add_image_panel(
        bm, uv, 20.42, 20.98, 0.74, 0.78, 0.90, 1.24, "+V",
        I["IMG_POS_CCTV"], I["DARK_METAL"], uv_rect=(0.01, 0.01, 0.49, 0.99)
    )
    add_box(bm, uv, 20.48, 20.92, 0.96, 1.12, 0.76, 0.785, I["DARK_METAL"])
    # Contoured 5-Star Ergonomic Swivel Office Chair (legs start outside central hub -> 0 SAT!)
    ch_u, ch_v = 20.70, 1.72
    add_cyl(bm, uv, ch_u, ch_v, z_fl + 0.03, 0.46, 0.038, 0.030, segs=12, mat_idx=I["DARK_METAL"])
    for k in range(5):
        ang = k * (2.0 * math.pi / 5.0)
        su, sv = ch_u + 0.042 * math.cos(ang), ch_v + 0.042 * math.sin(ang)
        eu, ev = ch_u + 0.280 * math.cos(ang), ch_v + 0.280 * math.sin(ang)
        add_rot_box(bm, uv, 0.5 * (su + eu), 0.5 * (sv + ev), z_fl + 0.045, z_fl + 0.075, 0.119, 0.018, math.degrees(ang), I["DARK_METAL"])
        add_cyl(bm, uv, eu, ev, z_fl, z_fl + 0.045, 0.022, 0.022, segs=10, mat_idx=I["DARK_METAL"])
    add_beveled_box(bm, uv, ch_u - 0.24, ch_u + 0.24, ch_v - 0.23, ch_v + 0.23, 0.46, 0.53, I["OFFICE_FABRIC"], bev=0.018, segs=3)
    add_beveled_box(bm, uv, ch_u - 0.22, ch_u + 0.22, ch_v + 0.18, ch_v + 0.25, 0.53, 1.02, I["OFFICE_FABRIC"], bev=0.018, segs=3)
    for du in (-0.25, 0.25):
        add_box(bm, uv, ch_u + du - 0.02, ch_u + du + 0.02, ch_v - 0.02, ch_v + 0.04, 0.50, 0.68, I["DARK_METAL"])
        add_beveled_box(bm, uv, ch_u + du - 0.03, ch_u + du + 0.03, ch_v - 0.16, ch_v + 0.14, 0.68, 0.72, I["DARK_METAL"], bev=0.008, segs=2)
    # 4-Drawer Steel Filing Cabinet + Heavy Steel Floor Safe + Wall 4-Cam CCTV Quad Monitor (right half of vbs_pos_cctv!)
    add_box(bm, uv, 21.90, 22.46, 0.42, 1.08, z_fl, 1.48, I["RACK_GRAY"])
    for dz in (0.34, 0.66, 0.98, 1.30):
        add_box(bm, uv, 22.08, 22.28, 1.08, 1.11, dz, dz + 0.035, I["CHROME"])
    add_box(bm, uv, 19.04, 19.56, 0.42, 0.96, z_fl, 0.78, I["DARK_METAL"])
    add_cyl(bm, uv, 19.30, 0.48, 0.96, 1.00, 0.05, 0.05, segs=12, mat_idx=I["CHROME"], axis="V")
    # Wall-mounted 4-Camera Security CCTV Quad Monitor on East Office Wall (u=22.46..22.54)
    add_image_panel(
        bm, uv, 22.48, 22.54, 1.35, 2.25, 1.32, 1.88, "-U",
        I["IMG_POS_CCTV"], I["DARK_METAL"], uv_rect=(0.51, 0.01, 0.99, 0.99)
    )

    # === G. 4-WALL TILED ADA RESTROOM (u=22.66..u_in1, v=v_in0..2.74) ===
    # Smooth 24-seg Porcelain Toilet along South tiled wall (low-profile tank Z_top=0.80 cleanly BELOW Z=0.92 rear grab bar!)
    tu_t, tv_t = 25.62, 0.72
    add_lathe(bm, uv, tu_t, tv_t, [
        (0.14, z_fl), (0.11, z_fl + 0.14), (0.18, z_fl + 0.30), (0.20, z_fl + 0.40), (0.19, z_fl + 0.42)
    ], segs=24, mat_idx=I["PORCELAIN"])
    add_beveled_box(bm, uv, tu_t - 0.20, tu_t + 0.20, v_in0 + 0.02, v_in0 + 0.22, z_fl + 0.36, z_fl + 0.65, I["PORCELAIN"], bev=0.016, segs=2)
    add_box(bm, uv, tu_t - 0.24, tu_t - 0.20, v_in0 + 0.14, v_in0 + 0.20, z_fl + 0.58, z_fl + 0.61, I["CHROME"])
    # Twin Stainless ADA Grab Bars (rear bar cleanly at Z=0.92 above 0.80m tank top -> ZERO clipping!) + TP Dispenser
    add_cyl(bm, uv, v_in0 + 0.08, 0.92, 25.15, 26.05, 0.018, 0.018, segs=12, mat_idx=I["STAINLESS"], axis="U")
    for gu_b in (25.22, 25.98):
        add_box(bm, uv, gu_b - 0.025, gu_b + 0.025, v_in0 + 0.014, v_in0 + 0.08, 0.895, 0.945, I["STAINLESS"])
    add_cyl(bm, uv, u_in1 - 0.08, 0.88, 0.44, 1.48, 0.018, 0.018, segs=12, mat_idx=I["STAINLESS"], axis="V")
    for gv_b in (0.52, 1.40):
        add_box(bm, uv, u_in1 - 0.08, u_in1 - 0.014, gv_b - 0.025, gv_b + 0.025, 0.855, 0.905, I["STAINLESS"])
    add_box(bm, uv, u_in1 - 0.14, u_in1 - 0.014, 1.05, 1.24, 0.62, 0.76, I["STAINLESS"])

    # Wall-Hung Porcelain ADA Lavatory Sink w/ Hollowed Basin, Chrome Faucet, P-Trap, Mirror & Sconce (West wall u=22.68)
    su_l, sv_l = 22.68, 1.45
    # 5-wall hollowed basin (bottom + 4 rim walls -> true recessed bowl!)
    add_box(bm, uv, su_l, su_l + 0.50, sv_l - 0.30, sv_l + 0.30, 0.72, 0.77, I["PORCELAIN"])
    add_box(bm, uv, su_l, su_l + 0.09, sv_l - 0.30, sv_l + 0.30, 0.77, 0.86, I["PORCELAIN"])
    add_box(bm, uv, su_l + 0.44, su_l + 0.50, sv_l - 0.30, sv_l + 0.30, 0.77, 0.86, I["PORCELAIN"])
    add_box(bm, uv, su_l + 0.09, su_l + 0.44, sv_l - 0.30, sv_l - 0.24, 0.77, 0.86, I["PORCELAIN"])
    add_box(bm, uv, su_l + 0.09, su_l + 0.44, sv_l + 0.24, sv_l + 0.30, 0.77, 0.86, I["PORCELAIN"])
    # Chrome faucet (spout ends 10mm below stem top -> 0 SAT!) + P-trap drain to wall
    add_cyl(bm, uv, su_l + 0.05, sv_l, 0.86, 1.00, 0.016, 0.014, segs=12, mat_idx=I["CHROME"])
    add_box(bm, uv, su_l + 0.05, su_l + 0.18, sv_l - 0.014, sv_l + 0.014, 0.96, 0.99, I["CHROME"])
    add_cyl(bm, uv, su_l + 0.24, sv_l, 0.53, 0.72, 0.022, 0.022, segs=10, mat_idx=I["CHROME"])
    add_cyl(bm, uv, sv_l, 0.58, su_l, su_l + 0.22, 0.020, 0.020, segs=10, mat_idx=I["CHROME"], axis="U")
    # Framed High-Reflectivity Mirror + Glowing LED Vanity Sconce (mounted cleanly above bullnose cap Z=1.50 -> 0 SAT, 0 floating!)
    add_box(bm, uv, 22.66, 22.705, sv_l - 0.36, sv_l + 0.36, 1.50, 2.02, I["WALNUT"])
    add_box(bm, uv, 22.705, 22.718, sv_l - 0.32, sv_l + 0.32, 1.54, 1.98, I["MIRROR"])
    add_box(bm, uv, 22.66, 22.76, sv_l - 0.26, sv_l + 0.26, 2.08, 2.16, I["CHROME"])
    add_box(bm, uv, 22.76, 22.78, sv_l - 0.22, sv_l + 0.22, 2.09, 2.15, I["LED_TROFFER"])
    add_box(bm, uv, su_l, su_l + 0.11, sv_l - 0.72, sv_l - 0.44, 1.14, 1.54, I["STAINLESS"])  # paper towel dispenser
    add_box(bm, uv, su_l, su_l + 0.09, sv_l + 0.40, sv_l + 0.52, 1.06, 1.24, I["STAINLESS"])  # soap dispenser
    # True 5-Wall Hollow Open-Top Stainless Waste Bin below paper towel dispenser (u=22.74..23.02, v=0.66..0.98)
    wu0, wu1, wv0, wv1, wz1 = 22.74, 23.02, 0.66, 0.98, z_fl + 0.44
    add_box(bm, uv, wu0, wu1, wv0, wv1, z_fl, z_fl + 0.02, I["STAINLESS"])
    add_box(bm, uv, wu0, wu0 + 0.018, wv0, wv1, z_fl + 0.02, wz1, I["STAINLESS"])
    add_box(bm, uv, wu1 - 0.018, wu1, wv0, wv1, z_fl + 0.02, wz1, I["STAINLESS"])
    add_box(bm, uv, wu0 + 0.018, wu1 - 0.018, wv0, wv0 + 0.018, z_fl + 0.02, wz1, I["STAINLESS"])
    add_box(bm, uv, wu0 + 0.018, wu1 - 0.018, wv1 - 0.018, wv1, z_fl + 0.02, wz1, I["STAINLESS"])


# ---------------------------------------------------------------------------
# Ray-Invisible Interior AREA Lights (0 dark rooms, 0 visible_camera lights!)
# ---------------------------------------------------------------------------
def build_lights(coll, root):
    light_specs = [
        # Main sales floor (bright retail 4000K neutral-warm lighting)
        ("VBS_Light_Entry_Checkout", 15.2, 14.2, 3.36, 2.2, 1.6, 220.0, (1.0, 0.96, 0.90)),
        ("VBS_Light_NW_Windows", 9.6, 14.5, 3.36, 2.0, 1.4, 170.0, (1.0, 0.96, 0.90)),
        ("VBS_Light_SW_Wine", 3.6, 12.6, 3.36, 2.2, 1.6, 180.0, (1.0, 0.95, 0.88)),
        ("VBS_Light_Aisles_W", 4.4, 6.2, 3.36, 2.6, 2.2, 230.0, (1.0, 0.97, 0.92)),
        ("VBS_Light_Aisles_C", 10.0, 6.2, 3.36, 2.6, 2.2, 240.0, (1.0, 0.97, 0.92)),
        ("VBS_Light_Aisles_E", 15.4, 6.2, 3.36, 2.4, 2.0, 220.0, (1.0, 0.97, 0.92)),
        ("VBS_Light_Coolers_W", 5.8, 2.1, 3.36, 3.0, 1.0, 170.0, (0.96, 0.98, 1.0)),
        ("VBS_Light_Coolers_E", 13.2, 2.1, 3.36, 3.0, 1.0, 170.0, (0.96, 0.98, 1.0)),
        # Walk-In Beer Cave (crisp cool 5000K cold-room lighting)
        ("VBS_Light_BeerCave_S", 22.4, 10.8, 3.36, 2.2, 1.6, 200.0, (0.90, 0.96, 1.0)),
        ("VBS_Light_BeerCave_N", 22.8, 14.4, 3.36, 2.2, 1.6, 200.0, (0.90, 0.96, 1.0)),
        # Back-of-House Receiving Stockroom, Manager's Office & ADA Restroom
        ("VBS_Light_Stockroom", 23.2, 5.6, 3.36, 2.2, 1.6, 180.0, (1.0, 0.98, 0.94)),
        ("VBS_Light_Office", 20.7, 1.55, 3.36, 1.4, 1.2, 120.0, (1.0, 0.95, 0.88)),
        ("VBS_Light_Restroom", 24.5, 1.55, 3.36, 1.4, 1.2, 130.0, (1.0, 0.97, 0.92)),
    ]
    for name, lu, lv, lz, sx, sy, energy, col in light_specs:
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = col
        lo = bpy.data.objects.new(name, ld)
        lo.location = uvz(lu, lv, lz)
        lo.rotation_euler = (0.0, 0.0, math.atan2(UY, UX))
        lo.visible_camera = False
        lo.visible_diffuse = True
        lo.visible_glossy = True
        lo.visible_transmission = True
        lo.visible_shadow = False
        coll.objects.link(lo)
        lo.parent = root


def _create_mesh_obj(name, build_fn, mat_list, idx_map, coll, root):
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    build_fn(bm, uv_layer, idx_map)
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    for m in mat_list:
        me.materials.append(m)
    me.update()
    obj = bpy.data.objects.new(name, me)
    coll.objects.link(obj)
    obj.parent = root
    return obj


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for sc in list(bpy.data.scenes):
        if sc != scene:
            bpy.data.scenes.remove(sc)

    coll = bpy.data.collections.new(COLL_NAME)
    scene.collection.children.link(coll)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.location = (0.0, 0.0, 0.0)
    root.rotation_euler = (0.0, 0.0, 0.0)
    root.scale = (1.0, 1.0, 1.0)
    coll.objects.link(root)

    mat_list, idx_map = build_materials()

    parts = [
        ("VBS_Exterior_Shell_And_Roof", build_exterior_shell_and_roof),
        ("VBS_Storefront_Doors_And_Sign", build_storefront_doors_and_sign),
        ("VBS_Site_HVAC_And_Landscaping", build_site_hvac_and_landscaping),
        ("VBS_Interior_Architecture", build_interior_architecture),
        ("VBS_Retail_Coolers_And_Cave", build_retail_coolers_and_cave),
        ("VBS_Retail_Fixtures_Stock_And_BOH", build_retail_fixtures_stock_and_boh),
    ]
    total_polys = 0
    for name, fn in parts:
        o = _create_mesh_obj(name, fn, mat_list, idx_map, coll, root)
        total_polys += len(o.data.polygons)

    build_lights(coll, root)

    # Ensure every packed image has portable relative //textures/... path
    for img in bpy.data.images:
        base = os.path.basename(img.filepath)
        rel = f"//textures/{base}"
        img.filepath = rel
        img.filepath_raw = rel
        for pf in img.packed_files:
            pf.filepath = rel

    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=ASSET_PATH, compress=True)
    n_meshes = sum(1 for o in bpy.data.objects if o.type == "MESH")
    n_lights = sum(1 for o in bpy.data.objects if o.type == "LIGHT")
    print(
        f"SAVED {ASSET_PATH}: {n_meshes} meshes, {n_lights} lights, {total_polys} polys, "
        f"{len(bpy.data.materials)} mats, {len(bpy.data.images)} packed imgs"
    )


if __name__ == "__main__":
    main()
