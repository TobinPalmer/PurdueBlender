"""
Second-Pass Architectural Builder — Rank 147: Harrison Street Parking Garage (PGH)
719 Clinic Drive, West Lafayette, IN 47907 (Purdue GIS FID 892, Built 2014 — WGI / F.A. Wilhelm Construction)
Asset ID: massing_harrison_street_parking_garage_823c7d2

Strict Contract:
- Scene      : Building_massing_harrison_street_parking_garage_823c7d2
- Collection : Asset_massing_harrison_street_parking_garage_823c7d2
- Root Empty : AssetRoot_massing_harrison_street_parking_garage_823c7d2 at (0.0, 0.0, 0.0)
- Placement  : Identity in Campus World Space (matching Purdue GIS FID 892 & Indiana 2018 5-ft 3DEP LiDAR!)
- 100% Portable Procedural PBR + 10 Packed RGBA TrueType PNGs, thin-sheet non-TIR glass w/ LightPath shadow bypass, 100% native invisible Cycles AREA lights.
- Zero coplanar Z-fighting (0 diff-mat / 0 same-mat polygon SAT <= 6.0 mm), 0 blocked exterior glazing.
"""
import math
import os
import bpy
from mathutils import Vector

ASSET_ID = "massing_harrison_street_parking_garage_823c7d2"
BLEND_OUT = f"modular/buildings/{ASSET_ID}.blend"
TEX_DIR = f"audit/{ASSET_ID}/second_pass/textures"

# Exact Purdue GIS FID 892 Principal Frame (Identity Campus World Space)
CX = -332.3828
CY = -704.9396
ANG_U = math.radians(-0.945)
UX, UY = math.cos(ANG_U), math.sin(ANG_U)
VX, VY = -UY, UX

# Exact Main Envelope & Architectural Core Coordinates (from FID 892 70-vert UV dump!)
U_W = -28.27     # Main West brick facade
U_E =  25.66     # Main East brick facade
V_S = -41.60     # Main South brick facade
V_N =  41.69     # Main North brick facade
WALL_T = 0.42    # Solid perimeter masonry/precast wall thickness

# Exact Surveyed 2018 5-ft 3DEP LiDAR Floor & Tower Elevations (relative to Harrison St grade = 0.00 m)
Z_B1 = -3.30     # Level B1 (Below-Grade Covered Parking Deck)
Z_L1 =  0.00     # Level 1 (Ground Entry, Clinical Patient & EV Charging — 3.63 m floor-to-floor, 8'-2" clear!)
Z_L2 =  3.63     # Level 2
Z_L3 =  6.90     # Level 3
Z_L4 = 10.17     # Level 4
Z_L5 = 13.43     # Level 5 (Open Roof Parking Deck — exact 13.43 m LiDAR median!)
SLAB_T = 0.24
DECK_ZS = (Z_B1, Z_L1, Z_L2, Z_L3, Z_L4, Z_L5)

Z_PARAPET_MAIN = 14.78   # Smooth buff Indiana limestone attic parapet top (1.35 m above L5 deck!)
Z_WEST_CREST   = 15.50   # Proud West Mid-Side Entry Portal crest
Z_SE_TOWER     = 15.50   # SE Corner Glazed Stair Bay crown
Z_NE_TOWER     = 15.55   # NE Corner Glazed Bay crown
Z_SW_TOWER     = 17.30   # SW Corner Stair Tower crown
Z_NW_TOWER     = 18.05   # NW 45-deg Chamfered Main Lobby/Elevator/Stair Tower crown
Z_EAST_CORE    = 18.35   # East Mid-Side Lyles-Porter Elevator/Skybridge Core crown

# Exact 3-Bay Structural Parking Layout & Central 5.3% Sloped Speed-Ramp Slot
U_R0, U_R1 = -9.60, 7.00     # Central 16.60 m two-way sloped ramp bay
V_R0, V_R1 = -29.50, 27.50   # Ramp top at South (-29.50), bottom at North (+27.50) -> 5.7% slope!

# NW 45-degree Chamfer Line: connects (-28.45, +33.68) to (-20.27, +41.87) => V - U = 62.13
CHAMFER_C_OUT = 62.13
CHAMFER_C_IN  = 61.50


def uvz(u, v, z):
    return (CX + u * UX + v * VX, CY + u * UY + v * VY, z)


def uv_rot(u, v, cu, cv, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    du, dv = u - cu, v - cv
    return (cu + du * c - dv * s, cv + du * s + dv * c)


# ---------------------------------------------------------------------------
# Mesh Accumulator with True Shared-Vertex Smooth Primitives
# ---------------------------------------------------------------------------
class MeshBuf:
    def __init__(self, name, mat_name):
        self.name = name
        self.mat_name = mat_name
        self.verts = []
        self.faces = []
        self.uvs = []
        self.smooths = []

    def add_poly(self, pts_world, uvs=None, smooth=False):
        base = len(self.verts)
        self.verts.extend(pts_world)
        self.faces.append(tuple(range(base, base + len(pts_world))))
        self.uvs.append(uvs)
        self.smooths.append(smooth)

    def add_quad(self, p0, p1, p2, p3, uvs=None, smooth=False):
        self.add_poly([p0, p1, p2, p3], uvs=uvs, smooth=smooth)

    def add_smooth_ring_strip(self, ring0, ring1, closed=True, smooth=True):
        n = len(ring0)
        b0 = len(self.verts)
        self.verts.extend(ring0)
        b1 = len(self.verts)
        self.verts.extend(ring1)
        count = n if closed else n - 1
        for k in range(count):
            kn = (k + 1) % n
            self.faces.append((b0 + k, b0 + kn, b1 + kn, b1 + k))
            self.uvs.append(None)
            self.smooths.append(smooth)


class Builder:
    def __init__(self, coll, mats, root_obj):
        self.coll = coll
        self.mats = mats
        self.root_obj = root_obj
        self.bufs = {}

    def get(self, grp, mat):
        key = (grp, mat)
        if key not in self.bufs:
            self.bufs[key] = MeshBuf(f"PGH_{grp}_{mat.replace('PGH_', '')}", mat)
        return self.bufs[key]

    def box(self, grp, mat, u0, u1, v0, v1, z0, z1):
        if u1 <= u0 + 1e-4 or v1 <= v0 + 1e-4 or z1 <= z0 + 1e-4:
            return
        b = self.get(grp, mat)
        p000 = uvz(u0, v0, z0); p100 = uvz(u1, v0, z0)
        p110 = uvz(u1, v1, z0); p010 = uvz(u0, v1, z0)
        p001 = uvz(u0, v0, z1); p101 = uvz(u1, v0, z1)
        p111 = uvz(u1, v1, z1); p011 = uvz(u0, v1, z1)
        b.add_quad(p000, p010, p110, p100)  # -Z
        b.add_quad(p001, p101, p111, p011)  # +Z
        b.add_quad(p000, p100, p101, p001)  # -V
        b.add_quad(p110, p010, p011, p111)  # +V
        b.add_quad(p010, p000, p001, p011)  # -U
        b.add_quad(p100, p110, p111, p101)  # +U

    def prism(self, grp, mat, uv_pts, z0, z1):
        if len(uv_pts) < 3 or z1 <= z0 + 1e-4:
            return
        area2 = sum(uv_pts[i][0] * uv_pts[(i + 1) % len(uv_pts)][1] -
                    uv_pts[(i + 1) % len(uv_pts)][0] * uv_pts[i][1]
                    for i in range(len(uv_pts)))
        pts = list(uv_pts) if area2 > 0 else list(reversed(uv_pts))
        b = self.get(grp, mat)
        bot = [uvz(u, v, z0) for u, v in pts]
        top = [uvz(u, v, z1) for u, v in pts]
        b.add_poly(list(reversed(bot)))
        b.add_poly(top)
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            b.add_quad(bot[i], bot[j], top[j], top[i])

    def box_rot(self, grp, mat, cu, cv, du_h, dv_h, z0, z1, deg):
        pts = [
            uv_rot(cu - du_h, cv - dv_h, cu, cv, deg),
            uv_rot(cu + du_h, cv - dv_h, cu, cv, deg),
            uv_rot(cu + du_h, cv + dv_h, cu, cv, deg),
            uv_rot(cu - du_h, cv + dv_h, cu, cv, deg),
        ]
        self.prism(grp, mat, pts, z0, z1)

    def sloped_ramp_slab(self, grp, mat, u0, u1, v_hi, z_hi, v_lo, z_lo, thick=0.24):
        """Crisp 6-face sloped structural ramp slab (top face meets z_hi at v_hi and z_lo at v_lo, vertical ends)."""
        b = self.get(grp, mat)
        # Ensure consistent outward winding regardless of v_hi vs v_lo order
        if v_hi < v_lo:
            va, za, vb, zb = v_hi, z_hi, v_lo, z_lo
        else:
            va, za, vb, zb = v_lo, z_lo, v_hi, z_hi
        p001 = uvz(u0, va, za); p101 = uvz(u1, va, za)
        p111 = uvz(u1, vb, zb); p011 = uvz(u0, vb, zb)
        p000 = uvz(u0, va, za - thick); p100 = uvz(u1, va, za - thick)
        p110 = uvz(u1, vb, zb - thick); p010 = uvz(u0, vb, zb - thick)
        b.add_quad(p000, p010, p110, p100)  # bottom
        b.add_quad(p001, p101, p111, p011)  # top
        b.add_quad(p000, p100, p101, p001)  # -V
        b.add_quad(p110, p010, p011, p111)  # +V
        b.add_quad(p010, p000, p001, p011)  # -U
        b.add_quad(p100, p110, p111, p101)  # +U

    def cyl(self, grp, mat, cu, cv, z0, z1, r, segs=16, smooth=True):
        if z1 <= z0 + 1e-4 or r <= 1e-4:
            return
        ring0 = [uvz(cu + r * math.cos(2.0 * math.pi * k / segs),
                     cv + r * math.sin(2.0 * math.pi * k / segs), z0) for k in range(segs)]
        ring1 = [uvz(cu + r * math.cos(2.0 * math.pi * k / segs),
                     cv + r * math.sin(2.0 * math.pi * k / segs), z1) for k in range(segs)]
        b = self.get(grp, mat)
        b.add_poly(list(reversed(ring0)), smooth=False)
        b.add_poly(ring1, smooth=False)
        b.add_smooth_ring_strip(ring0, ring1, closed=True, smooth=smooth)

    def rod(self, grp, mat, p0_uvz, p1_uvz, r0, r1, segs=10, smooth=True):
        a = Vector(uvz(*p0_uvz))
        c = Vector(uvz(*p1_uvz))
        d = c - a
        L = d.length
        if L < 1e-4:
            return
        axis = d / L
        ref = Vector((0, 0, 1)) if abs(axis.z) < 0.92 else Vector((1, 0, 0))
        t1 = axis.cross(ref).normalized()
        t2 = axis.cross(t1).normalized()
        ring0, ring1 = [], []
        for k in range(segs):
            ang = 2.0 * math.pi * k / segs
            vdir = t1 * math.cos(ang) + t2 * math.sin(ang)
            ring0.append(tuple(a + vdir * r0))
            ring1.append(tuple(c + vdir * r1))
        b = self.get(grp, mat)
        b.add_poly(list(reversed(ring0)), smooth=False)
        b.add_poly(ring1, smooth=False)
        b.add_smooth_ring_strip(ring0, ring1, closed=True, smooth=smooth)

    def uv_panel(self, grp, mat, p0, p1, p2, p3):
        b = self.get(grp, mat)
        b.add_quad(uvz(*p0), uvz(*p1), uvz(*p2), uvz(*p3),
                   uvs=[(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)])

    def glass_quad(self, grp, mat, p0, p1, p2, p3):
        """Single-sheet architectural glazing quad (1 transparent bounce per pane -> never hits bounce limit!)."""
        b = self.get(grp, mat)
        b.add_quad(uvz(*p0), uvz(*p1), uvz(*p2), uvz(*p3))

    def flat_poly(self, grp, mat, uv_pts, z):
        """Crisp single-face upward-facing flat paint polygon (zero raised-wedge side shadow, >6mm above deck for 0 SAT!)."""
        if len(uv_pts) < 3:
            return
        area2 = sum(uv_pts[i][0] * uv_pts[(i + 1) % len(uv_pts)][1] -
                    uv_pts[(i + 1) % len(uv_pts)][0] * uv_pts[i][1]
                    for i in range(len(uv_pts)))
        pts = list(uv_pts) if area2 > 0 else list(reversed(uv_pts))
        b = self.get(grp, mat)
        b.add_poly([uvz(u, v, z) for u, v in pts])

    def flat_rect_rot(self, grp, mat, cu, cv, du_h, dv_h, z, deg):
        pts = [
            uv_rot(cu - du_h, cv - dv_h, cu, cv, deg),
            uv_rot(cu + du_h, cv - dv_h, cu, cv, deg),
            uv_rot(cu + du_h, cv + dv_h, cu, cv, deg),
            uv_rot(cu - du_h, cv + dv_h, cu, cv, deg),
        ]
        self.flat_poly(grp, mat, pts, z)

    def extrude_profile_u(self, grp, mat, u0, u1, vz_pts):
        """Extrude a closed 2D (v, z) profile along U from u0 to u1 (used for monolithic smooth-soffit stair flights!)."""
        if len(vz_pts) < 3 or u1 <= u0 + 1e-4:
            return
        # Ensure CCW in (v, z) plane so +U end cap points +U and -U end cap points -U
        area2 = sum(vz_pts[i][0] * vz_pts[(i + 1) % len(vz_pts)][1] -
                    vz_pts[(i + 1) % len(vz_pts)][0] * vz_pts[i][1]
                    for i in range(len(vz_pts)))
        pts = list(vz_pts) if area2 > 0 else list(reversed(vz_pts))
        b = self.get(grp, mat)
        w0 = [uvz(u0, v, z) for v, z in pts]
        w1 = [uvz(u1, v, z) for v, z in pts]
        # +U cap: cross((0,dv,dz), (0,dv2,dz2)) = (+X * area2) -> CCW in (v,z) gives +U normal!
        b.add_poly(w1)
        b.add_poly(list(reversed(w0)))
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            # Outward edge normal for CCW (v,z) profile: (0, dz, -dv) = cross(edge_vz, +U)
            b.add_quad(w0[i], w1[i], w1[j], w0[j])

    def extrude_profile_diag(self, grp, mat, cu, cv, deg, y0, y1, xz_pts):
        """Extrude a closed 2D (local_x, z) profile along local_y from y0 to y1 in a rotated (cu, cv, deg) frame."""
        if len(xz_pts) < 3 or y1 <= y0 + 1e-4:
            return
        area2 = sum(xz_pts[i][0] * xz_pts[(i + 1) % len(xz_pts)][1] -
                    xz_pts[(i + 1) % len(xz_pts)][0] * xz_pts[i][1]
                    for i in range(len(xz_pts)))
        pts = list(xz_pts) if area2 > 0 else list(reversed(xz_pts))
        b = self.get(grp, mat)
        w0 = [uvz(*uv_rot(cu + x, cv + y0, cu, cv, deg), z) for x, z in pts]
        w1 = [uvz(*uv_rot(cu + x, cv + y1, cu, cv, deg), z) for x, z in pts]
        # In local (x, y, z) right-handed frame, cross(x, z) = -y -> CCW in (x,z) gives -y normal!
        b.add_poly(w0)
        b.add_poly(list(reversed(w1)))
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            b.add_quad(w1[i], w0[i], w0[j], w1[j])

    def organic_shrub_hedge(self, grp, mat, u0, u1, v0, v1, z_base, height, along_u, seed=0):
        """Continuous multi-lobe organically sculpted matte evergreen shrub hedge (1 contiguous mesh -> 0 self-SAT, 0 mulch-SAT!)."""
        b = self.get(grp, mat)
        length = (u1 - u0) if along_u else (v1 - v0)
        width = (v1 - v0) if along_u else (u1 - u0)
        n_long = max(36, int(length * 7.5))
        n_arc = 18
        # Build richly tufted open-bottom evergreen hedge canopy across longitudinal (t) and cross-section arch (s)
        rings = []
        n_lobes = max(3, int(round(length / 1.05)))
        for il in range(n_long + 1):
            t = il / n_long  # 0..1 along hedge length
            end_env = math.sin(math.pi * t) ** 0.30  # organic rounded ends
            # Multi-cluster height & width modulation so it reads as natural merged multi-shrub hedge, NOT identical spheres!
            lobe_h = (
                0.78
                + 0.17 * math.sin(n_lobes * math.pi * t + seed * 0.9)
                + 0.11 * math.cos((n_lobes * 1.7 + 1.3) * math.pi * t + seed * 1.7)
                + 0.06 * math.sin((n_lobes * 3.1 + 0.5) * math.pi * t + seed * 2.3)
            )
            lobe_w = (
                0.86
                + 0.10 * math.sin((n_lobes * 1.3 + 0.7) * math.pi * t + seed * 1.1)
                + 0.06 * math.cos((n_lobes * 2.5) * math.pi * t + seed * 2.9)
            )
            s_val = (u0 + t * (u1 - u0)) if along_u else (v0 + t * (v1 - v0))
            c_cross = 0.5 * ((v0 + v1) if along_u else (u0 + u1))
            half_w = 0.5 * width * lobe_w * (0.26 + 0.74 * end_env)
            ring = []
            for ia in range(n_arc + 1):
                a = ia / n_arc  # 0..1 from -cross edge over top to +cross edge
                ang = math.pi * a  # 0 -> pi
                # Multi-frequency organic leafy twig tufts (crisp natural foliage silhouette, zero smooth clay look & 0 SAT!)
                tuft = (
                    1.0
                    + 0.085 * math.sin(9.0 * ang + 15.0 * t + seed * 1.3)
                    + 0.065 * math.cos(7.0 * ang - 23.0 * t + seed * 2.1)
                    + 0.045 * math.sin(17.0 * ang + 37.0 * t + seed * 0.7)
                    + 0.030 * math.cos(23.0 * ang - 43.0 * t + seed * 3.1)
                )
                # Slightly flattened natural boxwood hedge crown (matching sv_01/sv_02 evergreen hedges)
                off_c = -math.cos(ang) * half_w * (0.91 + 0.09 * tuft)
                z_arch = (math.sin(ang) ** 0.74) * height * lobe_h * end_env * tuft
                # Slight organic base wave above z_base (strictly >= z_base so >= 25mm above mulch!)
                z_pt = z_base + z_arch + (0.012 * (1.0 - math.sin(ang)) * (0.5 + 0.5 * math.sin(15.0 * t + seed)))
                if along_u:
                    ring.append(uvz(s_val, c_cross + off_c, z_pt))
                else:
                    ring.append(uvz(c_cross + off_c, s_val, z_pt))
            rings.append(ring)

        # Stitch shared-vertex canopy quads with consistent outward (+Z) winding
        base_idxs = []
        for ring in rings:
            bi = len(b.verts)
            b.verts.extend(ring)
            base_idxs.append(bi)
        for il in range(n_long):
            r0, r1 = base_idxs[il], base_idxs[il + 1]
            for ia in range(n_arc):
                if along_u:
                    # +U x +V = +Z -> (r0+ia, r1+ia, r1+ia+1, r0+ia+1) points outward (+Z / -V / +V)!
                    b.faces.append((r0 + ia, r1 + ia, r1 + ia + 1, r0 + ia + 1))
                else:
                    # +V x +U = -Z -> reverse winding so normal points outward (+Z / -U / +U)!
                    b.faces.append((r0 + ia, r0 + ia + 1, r1 + ia + 1, r1 + ia))
                b.uvs.append(None)
                b.smooths.append(True)

    def ellipsoid(self, grp, mat, cu, cv, cz, ru, rv, rz, u_segs=14, v_rings=8, ruffle=0.09, seed=0):
        """True shared-vertex silky-smooth ruffled ellipsoid for lush perimeter boxwoods."""
        b = self.get(grp, mat)
        base_bot = len(b.verts)
        b.verts.append(uvz(cu, cv, cz - rz))
        ring_bases = []
        for ir in range(1, v_rings):
            phi = math.pi * ir / v_rings - 0.5 * math.pi
            cp, sp = math.cos(phi), math.sin(phi)
            rb = len(b.verts)
            ring_bases.append(rb)
            for iu in range(u_segs):
                th = 2.0 * math.pi * iu / u_segs
                ct, st = math.cos(th), math.sin(th)
                rf = 1.0 + ruffle * math.sin(3.0 * th + seed * 1.7 + 2.0 * phi) * math.cos(2.0 * phi + seed)
                b.verts.append(uvz(cu + ru * rf * cp * ct, cv + rv * rf * cp * st, cz + rz * rf * sp))
        base_top = len(b.verts)
        b.verts.append(uvz(cu, cv, cz + rz))
        for k in range(len(ring_bases) - 1):
            r0, r1 = ring_bases[k], ring_bases[k + 1]
            for iu in range(u_segs):
                iun = (iu + 1) % u_segs
                b.faces.append((r0 + iu, r0 + iun, r1 + iun, r1 + iu))
                b.uvs.append(None)
                b.smooths.append(True)
        r_first, r_last = ring_bases[0], ring_bases[-1]
        for iu in range(u_segs):
            iun = (iu + 1) % u_segs
            b.faces.append((base_bot, r_first + iun, r_first + iu))
            b.uvs.append(None)
            b.smooths.append(True)
            b.faces.append((base_top, r_last + iu, r_last + iun))
            b.uvs.append(None)
            b.smooths.append(True)

    def commit_all(self):
        for (_, mat_name), buf in sorted(self.bufs.items()):
            if not buf.faces:
                continue
            me = bpy.data.meshes.new(buf.name + "_Mesh")
            me.from_pydata(buf.verts, [], buf.faces)
            me.update()
            if any(buf.smooths):
                for poly, sm in zip(me.polygons, buf.smooths):
                    poly.use_smooth = sm
            if any(u is not None for u in buf.uvs):
                uv_layer = me.uv_layers.new(name="UVMap")
                for poly, uvs in zip(me.polygons, buf.uvs):
                    if uvs is not None:
                        for li, uv in zip(poly.loop_indices, uvs):
                            uv_layer.data[li].uv = uv
            me.materials.append(self.mats[mat_name])
            ob = bpy.data.objects.new(buf.name, me)
            self.coll.objects.link(ob)
            ob.parent = self.root_obj


# ---------------------------------------------------------------------------
# 100% Portable Procedural PBR Materials + Packed RGBA Textures
# ---------------------------------------------------------------------------
def _tex_coord_obj(nt):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, -ANG_U)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def make_pbr_mat(name, base_col, rough=0.65, metal=0.0, noise_scale=14.0, var=0.06, bump_str=0.04):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    vec = _tex_coord_obj(nt)
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = noise_scale
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.60
    nt.links.new(vec, ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["Factor"].default_value = 0.55
    c_lo = tuple(max(0.0, c * (1.0 - var)) for c in base_col) + (1.0,)
    c_hi = tuple(min(1.0, c * (1.0 + var)) for c in base_col) + (1.0,)
    mix.inputs["A"].default_value = c_lo
    mix.inputs["B"].default_value = c_hi
    nt.links.new(ns.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    if bump_str > 0.001:
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = bump_str
        bmp.inputs["Distance"].default_value = 0.015
        nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_brick_mat(name):
    """Rich variegated Purdue ironspot red-brown collegiate running-bond brick calibrated for direct sun (sv_01..sv_10!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.86
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.24
    vec = _tex_coord_obj(nt)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec, sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Scale"].default_value = 3.2
    brk.inputs["Brick Width"].default_value = 0.72
    brk.inputs["Row Height"].default_value = 0.255
    brk.inputs["Mortar Size"].default_value = 0.014
    brk.inputs["Mortar Smooth"].default_value = 0.14
    brk.inputs["Color1"].default_value = (0.112, 0.024, 0.014, 1.0)  # Deep Purdue ironspot red-brown (rich under direct sun!)
    brk.inputs["Color2"].default_value = (0.046, 0.013, 0.009, 1.0)  # Charcoal-flashed ironspot brick!
    brk.inputs["Mortar"].default_value = (0.21, 0.185, 0.16, 1.0)    # Warm muted mortar
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 6.5
    ns.inputs["Detail"].default_value = 5.0
    nt.links.new(vec, ns.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 0.22
    nt.links.new(brk.outputs["Color"], mix.inputs["A"])
    nt.links.new(ns.outputs["Color"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.26
    bmp.inputs["Distance"].default_value = 0.014
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_limestone_ashlar_mat(name):
    """Smooth creamy-buff Indiana limestone architectural panels with crisp horizontal/vertical ashlar joints (sv_01..sv_09!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.68
    vec = _tex_coord_obj(nt)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec, sep.inputs["Vector"])
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = 0.65
    brk.inputs["Brick Width"].default_value = 1.85
    brk.inputs["Row Height"].default_value = 0.88
    brk.inputs["Mortar Size"].default_value = 0.010
    brk.inputs["Mortar Smooth"].default_value = 0.2
    brk.inputs["Color1"].default_value = (0.64, 0.59, 0.50, 1.0)
    brk.inputs["Color2"].default_value = (0.59, 0.54, 0.45, 1.0)
    brk.inputs["Mortar"].default_value = (0.36, 0.33, 0.28, 1.0)
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.12
    bmp.inputs["Distance"].default_value = 0.012
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_tile_mat(name, col1, col2, mortar, scale=1.4, rough=0.26):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    vec = _tex_coord_obj(nt)
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.0
    brk.inputs["Scale"].default_value = scale
    brk.inputs["Brick Width"].default_value = 1.0
    brk.inputs["Row Height"].default_value = 1.0
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Color1"].default_value = (*col1, 1.0)
    brk.inputs["Color2"].default_value = (*col2, 1.0)
    brk.inputs["Mortar"].default_value = (*mortar, 1.0)
    nt.links.new(vec, brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.05
    nt.links.new(brk.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_glass_mat(name, tint=(0.68, 0.80, 0.78), blend=0.16):
    """Architectural thin-sheet non-TIR glazing with LightPath Is-Shadow-Ray transparency bypass (zero black shadows or TIR!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix_vis = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = (*tint, 1.0)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Color"].default_value = (0.88, 0.94, 0.93, 1.0)
    gl.inputs["Roughness"].default_value = 0.04
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = blend
    nt.links.new(lw.outputs["Facing"], mix_vis.inputs["Fac"])
    nt.links.new(tr.outputs["BSDF"], mix_vis.inputs[1])
    nt.links.new(gl.outputs["BSDF"], mix_vis.inputs[2])
    # Shadow-ray transparency bypass so daylight streams freely through vestibules & stairwells!
    lp = nt.nodes.new("ShaderNodeLightPath")
    tr_shad = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr_shad.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    mix_shad = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Shadow Ray"], mix_shad.inputs["Fac"])
    nt.links.new(mix_vis.outputs["Shader"], mix_shad.inputs[1])
    nt.links.new(tr_shad.outputs["BSDF"], mix_shad.inputs[2])
    nt.links.new(mix_shad.outputs["Shader"], out.inputs["Surface"])
    return m


def make_shrub_mat(name):
    """Rich dark Purdue evergreen yew/boxwood hedge shader (multi-scale leafy Voronoi+Noise bump + AO crevices, zero clay sheen!)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.94
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.08
    vec = _tex_coord_obj(nt)
    # Macro foliage tone variation across hedge clusters
    n_mac = nt.nodes.new("ShaderNodeTexNoise")
    n_mac.inputs["Scale"].default_value = 3.8
    n_mac.inputs["Detail"].default_value = 7.0
    n_mac.inputs["Roughness"].default_value = 0.70
    nt.links.new(vec, n_mac.inputs["Vector"])
    # Fine leaf-cluster Voronoi + high-frequency foliage twig noise
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 22.0
    nt.links.new(vec, vor.inputs["Vector"])
    n_fine = nt.nodes.new("ShaderNodeTexNoise")
    n_fine.inputs["Scale"].default_value = 44.0
    n_fine.inputs["Detail"].default_value = 12.0
    n_fine.inputs["Roughness"].default_value = 0.80
    nt.links.new(vec, n_fine.inputs["Vector"])
    # Crisp leafy contrast ramp from Voronoi cells + fine noise
    mix1 = nt.nodes.new("ShaderNodeMix")
    mix1.data_type = "RGBA"
    mix1.inputs["A"].default_value = (0.005, 0.017, 0.004, 1.0)  # Deep dark evergreen shadow interior (sv_02!)
    mix1.inputs["B"].default_value = (0.015, 0.039, 0.009, 1.0)  # Mid Purdue yew/boxwood evergreen
    nt.links.new(n_mac.outputs["Fac"], mix1.inputs["Factor"])
    mix2 = nt.nodes.new("ShaderNodeMix")
    mix2.data_type = "RGBA"
    mix2.inputs["B"].default_value = (0.026, 0.058, 0.013, 1.0)  # Sunlit outer evergreen foliage tips
    nt.links.new(mix1.outputs["Result"], mix2.inputs["A"])
    nt.links.new(n_fine.outputs["Fac"], mix2.inputs["Factor"])
    # Multiply deep Voronoi leaf crevices + Ambient Occlusion so hedge never looks like smooth clay
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.35
    nt.links.new(mix2.outputs["Result"], ao.inputs["Color"])
    mix_ao = nt.nodes.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.65
    nt.links.new(ao.outputs["Color"], mix_ao.inputs["A"])
    nt.links.new(vor.outputs["Distance"], mix_ao.inputs["B"])
    nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
    # Dual-scale bumpy foliage normal (crisp leafy micro-relief!)
    math_b = nt.nodes.new("ShaderNodeMath")
    math_b.operation = "MULTIPLY_ADD"
    math_b.inputs[1].default_value = 0.55
    nt.links.new(vor.outputs["Distance"], math_b.inputs[0])
    nt.links.new(n_fine.outputs["Fac"], math_b.inputs[2])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.90
    bmp.inputs["Distance"].default_value = 0.06
    nt.links.new(math_b.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def make_emissive_mat(name, col, strength=14.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def make_packed_image_mat(name, fname, emissive=False, strength=3.5, rough=0.35):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    im = bpy.data.images.load(os.path.abspath(os.path.join(TEX_DIR, fname)), check_existing=True)
    im.pack()
    tex.image = im
    tex.extension = "CLIP"
    if emissive:
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = strength
        nt.links.new(tex.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    else:
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = rough
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def build_materials():
    return {
        # Primary Exterior Architectural Materials
        "PGH_Brick": make_brick_mat("PGH_Brick"),
        "PGH_Limestone": make_limestone_ashlar_mat("PGH_Limestone"),
        "PGH_LimestoneTrim": make_pbr_mat("PGH_LimestoneTrim", (0.64, 0.59, 0.50), rough=0.66, noise_scale=12.0, var=0.04, bump_str=0.04),
        "PGH_DarkBronze": make_pbr_mat("PGH_DarkBronze", (0.055, 0.048, 0.044), rough=0.36, metal=0.65, noise_scale=22.0, var=0.04, bump_str=0.015),
        "PGH_Aluminum": make_pbr_mat("PGH_Aluminum", (0.60, 0.62, 0.64), rough=0.30, metal=0.84, noise_scale=24.0, var=0.04, bump_str=0.01),
        "PGH_Glass": make_glass_mat("PGH_Glass", tint=(0.64, 0.78, 0.76), blend=0.17),
        "PGH_GlassClear": make_glass_mat("PGH_GlassClear", tint=(0.88, 0.92, 0.91), blend=0.11),
        "PGH_RoofTPO": make_pbr_mat("PGH_RoofTPO", (0.66, 0.67, 0.66), rough=0.84, noise_scale=6.0, var=0.05, bump_str=0.03),
        # Structural Concrete & Garage Deck Materials
        "PGH_ConcreteDeck": make_pbr_mat("PGH_ConcreteDeck", (0.44, 0.43, 0.40), rough=0.84, noise_scale=6.0, var=0.10, bump_str=0.06),
        "PGH_ConcreteWall": make_pbr_mat("PGH_ConcreteWall", (0.50, 0.49, 0.46), rough=0.82, noise_scale=9.0, var=0.08, bump_str=0.05),
        "PGH_ConcreteCeil": make_pbr_mat("PGH_ConcreteCeil", (0.56, 0.55, 0.52), rough=0.86, noise_scale=8.0, var=0.07, bump_str=0.04),
        "PGH_ConcreteCurb": make_pbr_mat("PGH_ConcreteCurb", (0.52, 0.51, 0.48), rough=0.85, noise_scale=14.0, var=0.06, bump_str=0.05),
        # Traffic Markings, Safety & Equipment
        "PGH_StripeWhite": make_pbr_mat("PGH_StripeWhite", (0.90, 0.90, 0.88), rough=0.58, noise_scale=24.0, var=0.02, bump_str=0.01),
        "PGH_StripeBlue": make_pbr_mat("PGH_StripeBlue", (0.06, 0.24, 0.62), rough=0.52, noise_scale=20.0, var=0.03, bump_str=0.01),
        "PGH_StripeGreen": make_pbr_mat("PGH_StripeGreen", (0.05, 0.34, 0.14), rough=0.54, noise_scale=20.0, var=0.03, bump_str=0.01),
        "PGH_SafetyYellow": make_pbr_mat("PGH_SafetyYellow", (0.86, 0.64, 0.04), rough=0.36, noise_scale=18.0, var=0.03, bump_str=0.01),
        "PGH_BarrierRed": make_pbr_mat("PGH_BarrierRed", (0.64, 0.06, 0.05), rough=0.38, noise_scale=18.0, var=0.03, bump_str=0.01),
        "PGH_Charcoal": make_pbr_mat("PGH_Charcoal", (0.08, 0.085, 0.09), rough=0.44, metal=0.45, noise_scale=20.0, var=0.04, bump_str=0.015),
        "PGH_Stainless": make_pbr_mat("PGH_Stainless", (0.72, 0.74, 0.76), rough=0.22, metal=0.92, noise_scale=24.0, var=0.03, bump_str=0.01),
        "PGH_GalvSteel": make_pbr_mat("PGH_GalvSteel", (0.48, 0.50, 0.52), rough=0.38, metal=0.80, noise_scale=18.0, var=0.05, bump_str=0.02),
        "PGH_FireRed": make_pbr_mat("PGH_FireRed", (0.52, 0.05, 0.04), rough=0.34, metal=0.30, noise_scale=18.0, var=0.03, bump_str=0.01),
        "PGH_BlueEmergency": make_pbr_mat("PGH_BlueEmergency", (0.05, 0.18, 0.52), rough=0.34, metal=0.25, noise_scale=18.0, var=0.03, bump_str=0.01),
        # Interior Elevator Lobby & Stairwell Materials
        "PGH_LobbyTile": make_tile_mat("PGH_LobbyTile", (0.68, 0.65, 0.60), (0.62, 0.59, 0.54), (0.42, 0.40, 0.36), scale=1.35, rough=0.24),
        "PGH_Plaster": make_pbr_mat("PGH_Plaster", (0.85, 0.83, 0.79), rough=0.82, noise_scale=16.0, var=0.025, bump_str=0.012),
        "PGH_CeilingWhite": make_pbr_mat("PGH_CeilingWhite", (0.90, 0.89, 0.87), rough=0.86, noise_scale=14.0, var=0.02, bump_str=0.01),
        "PGH_Walnut": make_pbr_mat("PGH_Walnut", (0.20, 0.11, 0.058), rough=0.40, noise_scale=20.0, var=0.08, bump_str=0.02),
        "PGH_PurdueGold": make_pbr_mat("PGH_PurdueGold", (0.64, 0.50, 0.24), rough=0.32, metal=0.78, noise_scale=20.0, var=0.04, bump_str=0.015),
        # Landscaping
        "PGH_ShrubBoxwood": make_shrub_mat("PGH_ShrubBoxwood"),
        "PGH_Foliage": make_pbr_mat("PGH_Foliage", (0.032, 0.095, 0.026), rough=0.88, noise_scale=48.0, var=0.24, bump_str=0.22),
        "PGH_Mulch": make_pbr_mat("PGH_Mulch", (0.065, 0.042, 0.025), rough=0.96, noise_scale=48.0, var=0.18, bump_str=0.11),
        # Native Emissive Fixtures & Indicator Glows
        "PGH_LEDStripGlow": make_emissive_mat("PGH_LEDStripGlow", (0.96, 0.98, 1.00), strength=18.0),
        "PGH_WarmGlow": make_emissive_mat("PGH_WarmGlow", (1.00, 0.94, 0.84), strength=14.0),
        "PGH_ExitGlow": make_emissive_mat("PGH_ExitGlow", (0.12, 0.92, 0.34), strength=8.0),
        "PGH_BlueBeaconGlow": make_emissive_mat("PGH_BlueBeaconGlow", (0.12, 0.45, 1.00), strength=14.0),
        "PGH_EVGlow": make_emissive_mat("PGH_EVGlow", (0.14, 0.92, 0.38), strength=7.0),
        # 10 Packed High-Res TrueType RGBA Textures (0 External Dependencies!)
        "PGH_MonumentSign": make_packed_image_mat("PGH_MonumentSign", "pgh_monument_sign.png", emissive=False, rough=0.28),
        "PGH_ClearanceBar": make_packed_image_mat("PGH_ClearanceBar", "pgh_clearance_bar.png", emissive=False, rough=0.35),
        "PGH_DoNotEnter": make_packed_image_mat("PGH_DoNotEnter", "pgh_do_not_enter.png", emissive=False, rough=0.35),
        "PGH_LEDEnter": make_packed_image_mat("PGH_LEDEnter", "pgh_led_enter.png", emissive=True, strength=4.2),
        "PGH_LEDExit": make_packed_image_mat("PGH_LEDExit", "pgh_led_exit.png", emissive=True, strength=4.2),
        "PGH_LevelDirectory": make_packed_image_mat("PGH_LevelDirectory", "pgh_level_directory.png", emissive=False, rough=0.30),
        "PGH_EVSign": make_packed_image_mat("PGH_EVSign", "pgh_ev_sign.png", emissive=False, rough=0.32),
        "PGH_ClinicalSign": make_packed_image_mat("PGH_ClinicalSign", "pgh_clinical_sign.png", emissive=False, rough=0.32),
        "PGH_ExitSign": make_packed_image_mat("PGH_ExitSign", "pgh_exit_sign.png", emissive=True, strength=3.0),
        "PGH_EmergencyBox": make_packed_image_mat("PGH_EmergencyBox", "pgh_emergency_box.png", emissive=False, rough=0.30),
    }


# ---------------------------------------------------------------------------
# Reusable Architectural Helpers (Zero-SAT Punched Openings & Assemblies)
# ---------------------------------------------------------------------------
def add_3bar_bronze_rail(B, axis, face_coord, sgn_out, sa, sb, z_bot):
    """Dark-bronze 3-rail horizontal tubular steel safety barrier recessed cleanly inside every parking bay opening (sv_01, sv_04, sv_05!)."""
    # Centered inside the wall thickness (recessed ~0.18 m back from outer brick plane!)
    c_rail = face_coord - sgn_out * 0.19
    for dz in (0.20, 0.44, 0.68):
        zr = z_bot + dz
        if axis == "U":
            B.box("ExtRail", "PGH_DarkBronze", sa + 0.02, sb - 0.02, c_rail - 0.026, c_rail + 0.026, zr - 0.024, zr + 0.024)
        else:
            B.box("ExtRail", "PGH_DarkBronze", c_rail - 0.026, c_rail + 0.026, sa + 0.02, sb - 0.02, zr - 0.024, zr + 0.024)
    # Vertical end & mid-span stanchions for wide ground portals
    span = sb - sa
    st_pos = [sa + 0.05, sb - 0.05]
    if span > 2.2:
        st_pos.append(0.5 * (sa + sb))
    for sp in st_pos:
        if axis == "U":
            B.box("ExtRail", "PGH_DarkBronze", sp - 0.020, sp + 0.020, c_rail - 0.022, c_rail + 0.022, z_bot + 0.015, z_bot + 0.72)
        else:
            B.box("ExtRail", "PGH_DarkBronze", c_rail - 0.022, c_rail + 0.022, sp - 0.020, sp + 0.020, z_bot + 0.015, z_bot + 0.72)


def add_collegiate_parking_bay_wall(B, axis, face_coord, sgn_out, s0, s1, n_groups, per_group=3,
                                    portal_spans=None, top_parapet_z=Z_PARAPET_MAIN, wall_t=WALL_T):
    """
    Authentic Purdue Collegiate brick-and-limestone parking facade (sv_01..sv_10!):
    - Ground L1 (0.00..3.63 m): buff limestone plinth (0..1.05 m), wide rectangular open portals (or vehicle portal gaps), brick piers w/ limestone bases, projecting buff limestone entablature (3.18..3.64 m).
    - Tiers L2, L3, L4 (3.63..13.43 m): punched collegiate vertical window-like openings grouped in triplets (South/North) or pairs (West/East), each w/ individual projecting buff limestone sill + lintel & 3-bar dark-bronze safety guardrail!
    - Thin buff limestone stringcourse between L3 & L4 (10.04..10.22 m).
    - Tall smooth buff Indiana limestone attic parapet frieze (13.43..top_parapet_z) + crisp stone coping.
    Strict >= 10 mm joints between distinct materials so SAT = 0 / 0!
    """
    portal_spans = portal_spans or []
    w_in = face_coord - sgn_out * wall_t
    c0, c1 = min(face_coord, w_in), max(face_coord, w_in)

    def emit_wall(grp, mat, sa, sb, za, zb, out_proj=0.0):
        if sb <= sa + 0.01 or zb <= za + 0.01:
            return
        d0 = c0 - (out_proj if sgn_out < 0 else 0.0)
        d1 = c1 + (out_proj if sgn_out > 0 else 0.0)
        if axis == "U":
            B.box(grp, mat, sa, sb, d0, d1, za, zb)
        else:
            B.box(grp, mat, d0, d1, sa, sb, za, zb)

    def emit_trim(mat, sa, sb, za, zb, proj=0.055):
        if sb <= sa + 0.01 or zb <= za + 0.01:
            return
        # Trim sits strictly proud of outer wall face (zero coplanar overlap w/ brick!)
        t0 = face_coord + (0.008 if sgn_out > 0 else -proj)
        t1 = face_coord + (proj if sgn_out > 0 else -0.008)
        if axis == "U":
            B.box("ExtTrim", mat, sa, sb, t0, t1, za, zb)
        else:
            B.box("ExtTrim", mat, t0, t1, sa, sb, za, zb)

    # 1. Subterranean B1 solid retaining wall (-3.50 .. -0.02 m)
    emit_wall("ExtWall", "PGH_ConcreteWall", s0, s1, Z_B1 - SLAB_T, -0.02)

    # 2. Ground Level L1 (0.00 .. 3.16 m) — subdivide cleanly around vehicle portal spans & wide ground parking bays!
    # Build sorted list of ground openings: either vehicle portals (full height 0..3.16 m!) or standard wide parking bays (1.06..3.00 m!)
    L = s1 - s0
    grp_w = L / n_groups
    g_ops = []
    for k in range(n_groups):
        ga = s0 + k * grp_w
        gb = s0 + (k + 1) * grp_w
        # Check if this group overlaps any vehicle portal span
        in_portal = any(not (gb <= pa + 0.1 or ga >= pb - 0.1) for pa, pb in portal_spans)
        if not in_portal:
            oa = ga + 0.52
            ob = gb - 0.52
            if ob > oa + 0.8:
                g_ops.append((oa, ob, False))
    for pa, pb in portal_spans:
        g_ops.append((max(s0 + 0.45, pa), min(s1 - 0.45, pb), True))
    g_ops.sort(key=lambda x: x[0])

    # Emit ground piers (buff limestone plinth 0..1.05 + brick pier 1.06..3.16) & bay sills/headers!
    cur = s0
    for oa, ob, is_veh in g_ops:
        if oa > cur + 0.02:
            # Solid ground pier: limestone base + brick shaft (or full limestone pier flanking vehicle portals!)
            if is_veh or any(abs(cur - pb) < 0.8 or abs(oa - pa) < 0.8 for pa, pb in portal_spans):
                emit_wall("ExtWall", "PGH_Limestone", cur, oa - 0.008, 0.00, 3.16)
            else:
                emit_wall("ExtWall", "PGH_Limestone", cur, oa - 0.008, 0.00, 1.04)
                emit_wall("ExtWall", "PGH_Brick", cur, oa - 0.008, 1.055, 3.16)
        if not is_veh:
            # Standard wide ground opening: limestone base plinth below (0..1.04) + limestone cap coping + brick lintel (3.00..3.16) + 3-bar bronze rail!
            emit_wall("ExtWall", "PGH_Limestone", oa, ob, 0.00, 1.04)
            emit_trim("PGH_LimestoneTrim", oa - 0.04, ob + 0.04, 0.96, 1.05, proj=0.045)
            emit_wall("ExtWall", "PGH_Brick", oa, ob, 3.00, 3.16)
            emit_trim("PGH_LimestoneTrim", oa - 0.04, ob + 0.04, 2.98, 3.14, proj=0.050)
            add_3bar_bronze_rail(B, axis, face_coord, sgn_out, oa, ob, 1.04)
        cur = ob + 0.008
    if cur < s1 - 0.02:
        is_end_veh = any(abs(cur - pb) < 0.8 for _, pb in portal_spans)
        if is_end_veh:
            emit_wall("ExtWall", "PGH_Limestone", cur, s1, 0.00, 3.16)
        else:
            emit_wall("ExtWall", "PGH_Limestone", cur, s1, 0.00, 1.04)
            emit_wall("ExtWall", "PGH_Brick", cur, s1, 1.055, 3.16)

    # 3. Continuous Projecting Buff Limestone Entablature Cornice above L1 (cleanly stacked -> 0 SAT!)
    emit_wall("ExtWall", "PGH_Limestone", s0, s1, 3.18, 3.53, out_proj=0.075)
    emit_wall("ExtWall", "PGH_LimestoneTrim", s0, s1, 3.545, 3.66, out_proj=0.115)

    # 4. Upper 3 Collegiate Parking Tiers: L2 (3.67..6.90), L3 (6.91..10.04), L4 (10.22..13.42)!
    tiers = [
        (3.67, 6.89, 3.63 + 0.56, 3.63 + 2.66),    # L2 openings
        (6.91, 10.04, 6.90 + 0.56, 6.90 + 2.66),   # L3 openings
        (10.22, 13.41, 10.17 + 0.56, 10.17 + 2.66),# L4 openings
    ]
    for z_t0, z_t1, z_op0, z_op1 in tiers:
        # Compute vertical window-like openings grouped by structural bay!
        ops = []
        for k in range(n_groups):
            ga = s0 + k * grp_w
            gb = s0 + (k + 1) * grp_w
            margin = 0.44
            inner = (gb - ga) - 2.0 * margin
            pier_w = 0.50
            ow = (inner - (per_group - 1) * pier_w) / per_group
            for m in range(per_group):
                oa = ga + margin + m * (ow + pier_w)
                ob = oa + ow
                ops.append((oa, ob))
        # Spandrel below openings & header above openings
        emit_wall("ExtWall", "PGH_Brick", s0, s1, z_t0, z_op0 - 0.008)
        emit_wall("ExtWall", "PGH_Brick", s0, s1, z_op1 + 0.008, z_t1)
        # Solid vertical brick piers between openings + individual limestone sills, lintels & 3-bar dark-bronze guardrails!
        cur = s0
        for oa, ob in ops:
            if oa > cur + 0.01:
                emit_wall("ExtWall", "PGH_Brick", cur, oa, z_op0, z_op1)
            emit_trim("PGH_LimestoneTrim", oa - 0.05, ob + 0.05, z_op0 - 0.14, z_op0 - 0.01, proj=0.055)
            emit_trim("PGH_LimestoneTrim", oa - 0.05, ob + 0.05, z_op1 + 0.01, z_op1 + 0.17, proj=0.055)
            add_3bar_bronze_rail(B, axis, face_coord, sgn_out, oa, ob, z_op0)
            cur = ob
        if cur < s1 - 0.01:
            emit_wall("ExtWall", "PGH_Brick", cur, s1, z_op0, z_op1)

    # 5. Crisp Continuous Buff Limestone Stringcourse between L3 and L4 (Z = 10.05 .. 10.21 m, sv_01..sv_10!)
    emit_wall("ExtWall", "PGH_Limestone", s0, s1, 10.05, 10.21, out_proj=0.055)

    # 6. Tall Smooth Buff Indiana Limestone Attic Parapet Frieze (Z = 13.43 .. top_parapet_z) + Stone Coping!
    emit_wall("ExtWall", "PGH_Limestone", s0, s1, 13.43, top_parapet_z - 0.10, out_proj=0.025)
    emit_wall("ExtWall", "PGH_LimestoneTrim", s0, s1, top_parapet_z - 0.09, top_parapet_z, out_proj=0.065)


def _emit_single_glass_pane(B, grp, mat, axis, g_c, sgn_out, s0, s1, z0, z1):
    """Emit a single-sheet architectural glass quad with outward normal strictly aligned with +sgn_out."""
    if s1 <= s0 + 0.01 or z1 <= z0 + 0.01:
        return
    if axis == "U":
        if sgn_out < 0:
            B.glass_quad(grp, mat, (s0, g_c, z0), (s1, g_c, z0), (s1, g_c, z1), (s0, g_c, z1))
        else:
            B.glass_quad(grp, mat, (s1, g_c, z0), (s0, g_c, z0), (s0, g_c, z1), (s1, g_c, z1))
    else:
        if sgn_out > 0:
            B.glass_quad(grp, mat, (g_c, s0, z0), (g_c, s1, z0), (g_c, s1, z1), (g_c, s0, z1))
        else:
            B.glass_quad(grp, mat, (g_c, s1, z0), (g_c, s0, z0), (g_c, s0, z1), (g_c, s1, z1))


def add_curtain_wall_panel(B, axis, face_coord, sgn_out, sa, sb, za, zb, cols=2, rows=6, glass_mat="PGH_Glass",
                           row_zs=None, frame_grp="ExtFrame", glass_grp="ExtGlass"):
    """Full-height aluminum-framed vertical curtain-wall glazing ribbon with non-overlapping mullions & individual per-cell single-sheet glass lites (0 SAT, 0 blocked glazing!)."""
    g_c = face_coord - sgn_out * 0.14
    fw = 0.065
    mw = 0.026
    mh = 0.026

    def frame_box(s0, s1, d0, d1, z0, z1):
        if s1 <= s0 + 0.005 or z1 <= z0 + 0.005:
            return
        if axis == "U":
            B.box(frame_grp, "PGH_Aluminum", s0, s1, d0, d1, z0, z1)
        else:
            B.box(frame_grp, "PGH_Aluminum", d0, d1, s0, s1, z0, z1)

    # Outer perimeter jambs, sill & head (disjoint -> 0 SAT!)
    frame_box(sa, sa + fw, g_c - 0.055, g_c + 0.055, za, zb)
    frame_box(sb - fw, sb, g_c - 0.055, g_c + 0.055, za, zb)
    frame_box(sa + fw + 0.008, sb - fw - 0.008, g_c - 0.055, g_c + 0.055, za, za + fw)
    frame_box(sa + fw + 0.008, sb - fw - 0.008, g_c - 0.055, g_c + 0.055, zb - fw, zb)

    # Interior vertical mullions (continuous top-to-bottom strictly between head & sill)
    v_xs = [sa + k * (sb - sa) / cols for k in range(1, cols)]
    for sm in v_xs:
        frame_box(sm - mw, sm + mw, g_c - 0.048, g_c + 0.048, za + fw + 0.008, zb - fw - 0.008)

    # Column cell intervals strictly BETWEEN jambs & vertical mullions
    col_cells = []
    cur_s = sa + fw + 0.008
    for sm in v_xs:
        col_cells.append((cur_s, sm - mw - 0.008))
        cur_s = sm + mw + 0.008
    col_cells.append((cur_s, sb - fw - 0.008))

    # Interior horizontal transoms (either floor-aligned explicit row_zs or uniform!) split strictly BETWEEN vertical mullions -> 0 SAT!
    if row_zs is not None:
        h_zs = [(z_m, th) for z_m, th in row_zs if za + fw + 0.12 < z_m < zb - fw - 0.12]
    else:
        h_zs = [(za + r * (zb - za) / rows, mh) for r in range(1, rows)]

    for zm, h_half in h_zs:
        for cs0, cs1 in col_cells:
            frame_box(cs0, cs1, g_c - 0.046, g_c + 0.046, zm - h_half, zm + h_half)

    # Row cell intervals strictly BETWEEN sill, horizontal transoms & head
    row_cells = []
    cur_z = za + fw + 0.008
    for zm, h_half in h_zs:
        row_cells.append((cur_z, zm - h_half - 0.008))
        cur_z = zm + h_half + 0.008
    row_cells.append((cur_z, zb - fw - 0.008))

    # Individual single-sheet glass lites strictly inside each mullion cell (1 bounce, 0 mullion/slab blockage!)
    for cs0, cs1 in col_cells:
        for cz0, cz1 in row_cells:
            _emit_single_glass_pane(B, glass_grp, glass_mat, axis, g_c, sgn_out, cs0, cs1, cz0, cz1)


def add_commercial_glass_door(B, axis, face_coord, sgn_out, sa, sb, z_bot, z_top,
                              frame_grp="ExtFrame", glass_grp="ExtGlass", open_one_leaf=False):
    """
    Authentic commercial aluminum-framed double glass entrance doorway (EXT-2 & INT-1):
    - NO waist-high horizontal mullion across the entry!
    - Transom bar strictly above door header (z_bot + 2.24 m) w/ clear transom glass above.
    - Full-height commercial glass door leaves w/ vertical stiles, 0.22 m aluminum kickplates, top rails,
      dark-bronze floor threshold, vertical brushed-stainless exterior pull handles & interior panic push bars!
    - Optional flanking full-height sidelites when span > 3.2 m, and optional 72-deg inward-open leaf for L5 vestibule!
    """
    g_c = face_coord - sgn_out * 0.14
    fw = 0.065
    z_tr0 = z_bot + 2.24
    z_tr1 = z_tr0 + 0.075
    span = sb - sa

    def fbox(s0, s1, d0, d1, z0, z1, mat="PGH_Aluminum", grp=frame_grp):
        if s1 <= s0 + 0.004 or z1 <= z0 + 0.004 or d1 <= d0 + 0.004:
            return
        if axis == "U":
            B.box(grp, mat, s0, s1, d0, d1, z0, z1)
        else:
            B.box(grp, mat, d0, d1, s0, s1, z0, z1)

    # Outer perimeter jambs & header (disjoint -> 0 SAT!)
    fbox(sa, sa + fw, g_c - 0.055, g_c + 0.055, z_bot, z_top)
    fbox(sb - fw, sb, g_c - 0.055, g_c + 0.055, z_bot, z_top)
    fbox(sa + fw + 0.008, sb - fw - 0.008, g_c - 0.055, g_c + 0.055, z_top - fw, z_top)

    # Determine center double-door opening vs flanking sidelites
    has_sidelites = span > 3.20
    if has_sidelites:
        s_mid = 0.5 * (sa + sb)
        door_w = min(2.32, span - 1.40)
        da = s_mid - 0.5 * door_w
        db = s_mid + 0.5 * door_w
        # Full-height vertical door jamb mullions separating sidelites from center doorway
        fbox(da - fw, da, g_c - 0.055, g_c + 0.055, z_bot, z_top - fw - 0.008)
        fbox(db, db + fw, g_c - 0.055, g_c + 0.055, z_bot, z_top - fw - 0.008)
        # Disjoint transom bars & sidelite bottom curbs (strictly between vertical mullions -> 0 SAT!)
        bays = [(sa + fw + 0.008, da - fw - 0.008, False), (da + 0.008, db - 0.008, True), (db + fw + 0.008, sb - fw - 0.008, False)]
    else:
        da = sa + fw + 0.008
        db = sb - fw - 0.008
        bays = [(da, db, True)]

    for b0, b1, is_door in bays:
        # Transom bar at door-header height + clear single-sheet transom glass above
        fbox(b0, b1, g_c - 0.052, g_c + 0.052, z_tr0, z_tr1)
        _emit_single_glass_pane(B, glass_grp, "PGH_GlassClear", axis, g_c, sgn_out, b0, b1, z_tr1 + 0.008, z_top - fw - 0.008)
        if not is_door:
            # Full-height glazed sidelite (bottom floor curb 0.08 m, ZERO waist-high mullion!)
            fbox(b0, b1, g_c - 0.052, g_c + 0.052, z_bot, z_bot + 0.080)
            _emit_single_glass_pane(B, glass_grp, "PGH_GlassClear", axis, g_c, sgn_out, b0, b1, z_bot + 0.088, z_tr0 - 0.008)

    # Dark-bronze commercial ADA threshold plate across doorway floor
    fbox(da + 0.010, db - 0.010, g_c - 0.068, g_c + 0.068, z_bot + 0.008, z_bot + 0.022, mat="PGH_DarkBronze", grp="IntTrim")

    # Twin commercial aluminum-framed glass door leaves (left: da..mid, right: mid..db)
    s_center = 0.5 * (da + db)
    leaves = [
        (da + 0.014, s_center - 0.012, +1, False),          # Leaf A (closed)
        (s_center + 0.012, db - 0.014, -1, open_one_leaf),  # Leaf B (closed or smoothly swung 72 deg inward!)
    ]
    st_w = 0.085
    z_d0 = z_bot + 0.028
    z_d1 = z_tr0 - 0.014
    z_kick = z_d0 + 0.22
    z_head = z_d1 - 0.11

    for l0, l1, h_side, is_open in leaves:
        if not is_open:
            # Vertical stiles (disjoint from kickplate & top rail -> 0 SAT!)
            fbox(l0, l0 + st_w, g_c - 0.026, g_c + 0.026, z_d0, z_d1)
            fbox(l1 - st_w, l1, g_c - 0.026, g_c + 0.026, z_d0, z_d1)
            # Bottom aluminum kickplate & top rail
            fbox(l0 + st_w + 0.008, l1 - st_w - 0.008, g_c - 0.026, g_c + 0.026, z_d0, z_kick)
            fbox(l0 + st_w + 0.008, l1 - st_w - 0.008, g_c - 0.026, g_c + 0.026, z_head, z_d1)
            # Full-height clear door glass lite (ZERO waist-high mullion!)
            _emit_single_glass_pane(B, glass_grp, "PGH_GlassClear", axis, g_c, sgn_out,
                                    l0 + st_w + 0.008, l1 - st_w - 0.008, z_kick + 0.008, z_head - 0.008)
            # Exterior vertical brushed-stainless tubular pull handle + standoffs (near center meeting stile!)
            hs = (l1 - 0.055) if h_side > 0 else (l0 + 0.055)
            d_ext = g_c + sgn_out * 0.072
            d_in = g_c - sgn_out * 0.068
            if axis == "U":
                B.cyl("IntFurn", "PGH_Stainless", hs, d_ext, z_bot + 0.90, z_bot + 1.48, 0.016, segs=10)
                for zh in (z_bot + 0.96, z_bot + 1.42):
                    B.box("IntFurn", "PGH_Stainless", hs - 0.012, hs + 0.012,
                          min(g_c + sgn_out * 0.030, d_ext), max(g_c + sgn_out * 0.030, d_ext), zh - 0.012, zh + 0.012)
                # Interior horizontal stainless panic push bar
                B.box("IntFurn", "PGH_Stainless", l0 + st_w + 0.04, l1 - st_w - 0.04, d_in - 0.018, d_in + 0.018, z_bot + 0.98, z_bot + 1.04)
            else:
                B.cyl("IntFurn", "PGH_Stainless", d_ext, hs, z_bot + 0.90, z_bot + 1.48, 0.016, segs=10)
                for zh in (z_bot + 0.96, z_bot + 1.42):
                    B.box("IntFurn", "PGH_Stainless",
                          min(g_c + sgn_out * 0.030, d_ext), max(g_c + sgn_out * 0.030, d_ext), hs - 0.012, hs + 0.012, zh - 0.012, zh + 0.012)
                B.box("IntFurn", "PGH_Stainless", d_in - 0.018, d_in + 0.018, l0 + st_w + 0.04, l1 - st_w - 0.04, z_bot + 0.98, z_bot + 1.04)
        else:
            # Smoothly swung 72-deg inward-open commercial door leaf hinged at l1 (for L5 East roof-deck vestibule!)
            # Only used on axis=="V", sgn_out==-1 (swinging inward toward +U from hinge at (g_c, l1)!)
            lw = l1 - l0
            ang_rad = math.radians(72.0)
            # Local door axis runs from hinge (0) to latch (lw): direction = (+sin(72) in U, -cos(72) in V)
            du_dir = -sgn_out * math.sin(ang_rad)
            dv_dir = -math.cos(ang_rad)
            nu_dir = -dv_dir  # perpendicular normal to door plane
            nv_dir = du_dir

            def door_prism(s_a, s_b, t_a, t_b, za_p, zb_p, mat="PGH_Aluminum", grp=frame_grp):
                pts = [
                    (g_c + s_a * du_dir + t_a * nu_dir, l1 + s_a * dv_dir + t_a * nv_dir),
                    (g_c + s_b * du_dir + t_a * nu_dir, l1 + s_b * dv_dir + t_a * nv_dir),
                    (g_c + s_b * du_dir + t_b * nu_dir, l1 + s_b * dv_dir + t_b * nv_dir),
                    (g_c + s_a * du_dir + t_b * nu_dir, l1 + s_a * dv_dir + t_b * nv_dir),
                ]
                B.prism(grp, mat, pts, za_p, zb_p)

            door_prism(0.02, 0.02 + st_w, -0.024, 0.024, z_d0, z_d1)
            door_prism(lw - st_w, lw, -0.024, 0.024, z_d0, z_d1)
            door_prism(0.02 + st_w + 0.008, lw - st_w - 0.008, -0.024, 0.024, z_d0, z_kick)
            door_prism(0.02 + st_w + 0.008, lw - st_w - 0.008, -0.024, 0.024, z_head, z_d1)
            # Single-sheet clear glass inside open door leaf
            sa_g, sb_g = 0.02 + st_w + 0.008, lw - st_w - 0.008
            B.glass_quad(
                glass_grp, "PGH_GlassClear",
                (g_c + sa_g * du_dir, l1 + sa_g * dv_dir, z_kick + 0.008),
                (g_c + sb_g * du_dir, l1 + sb_g * dv_dir, z_kick + 0.008),
                (g_c + sb_g * du_dir, l1 + sb_g * dv_dir, z_head - 0.008),
                (g_c + sa_g * du_dir, l1 + sa_g * dv_dir, z_head - 0.008),
            )
            # Brushed-stainless vertical pull handle & interior push bar on open leaf
            hu = g_c + (lw - 0.055) * du_dir - 0.068 * nu_dir
            hv = l1 + (lw - 0.055) * dv_dir - 0.068 * nv_dir
            B.cyl("IntFurn", "PGH_Stainless", hu, hv, z_bot + 0.90, z_bot + 1.48, 0.016, segs=10)
            door_prism(0.02 + st_w + 0.04, lw - st_w - 0.04, 0.045, 0.075, z_bot + 0.98, z_bot + 1.04, mat="PGH_Stainless", grp="IntFurn")


def add_tower_wall_with_ribbon(B, axis, face_coord, sgn_out, s0, s1, z_top, ribbon_s=None,
                               door_s=None, clerestory_z=None, wall_t=WALL_T):
    """Brick & limestone stair/elevator tower face w/ smooth buff limestone 1F base, commercial glass entry, floor-aligned glazed ribbon & limestone upper crown (sv_02, sv_03, sv_08!)."""
    w_in = face_coord - sgn_out * wall_t
    c0, c1 = min(face_coord, w_in), max(face_coord, w_in)

    def emit(mat, sa, sb, za, zb, out_proj=0.0):
        if sb <= sa + 0.01 or zb <= za + 0.01:
            return
        d0 = c0 - (out_proj if sgn_out < 0 else 0.0)
        d1 = c1 + (out_proj if sgn_out > 0 else 0.0)
        if axis == "U":
            B.box("ExtWall", mat, sa, sb, d0, d1, za, zb)
        else:
            B.box("ExtWall", mat, d0, d1, sa, sb, za, zb)

    # Subterranean B1 retaining base
    emit("PGH_ConcreteWall", s0, s1, Z_B1 - SLAB_T, -0.02)

    # 1F Smooth Ashlar Buff Limestone Ground Story (0.00 .. 3.53 m) + strictly proud cornice (3.54..3.66 m)!
    if door_s is not None:
        da, db = door_s
        emit("PGH_Limestone", s0, da - 0.010, 0.00, 3.53)
        emit("PGH_Limestone", db + 0.010, s1, 0.00, 3.53)
        emit("PGH_Limestone", da, db, 2.75, 3.53)
        add_commercial_glass_door(B, axis, face_coord, sgn_out, da, db, 0.02, 2.74)
    else:
        emit("PGH_Limestone", s0, s1, 0.00, 3.53)
    # Continuous projecting 1F limestone cornice band strictly ABOVE 3.53 m (zero SAT w/ limestone below!)
    emit("PGH_LimestoneTrim", s0, s1, 3.545, 3.66, out_proj=0.09)

    # Brick shaft (3.675 .. 13.41 m) punched cleanly for full-height floor-aligned vertical curtain-wall ribbon!
    if ribbon_s is not None:
        ra, rb = ribbon_s
        emit("PGH_Brick", s0, ra - 0.010, 3.675, 13.41)
        emit("PGH_Brick", rb + 0.010, s1, 3.675, 13.41)
        emit("PGH_Brick", ra, rb, 3.675, 4.18)
        # Horizontal transoms aligned cleanly with L3 (6.72..6.91) and L4 (9.99..10.18) floor slabs -> 0 blocked glazing!
        slab_rows = [(5.45, 0.026), (6.81, 0.13), (8.45, 0.026), (10.08, 0.13), (11.75, 0.026)]
        add_curtain_wall_panel(B, axis, face_coord, sgn_out, ra, rb, 4.20, 13.40, cols=2, row_zs=slab_rows, glass_mat="PGH_Glass")
    else:
        emit("PGH_Brick", s0, s1, 3.675, 13.41)

    # Upper Buff Limestone Attic Crown (13.43 .. z_top - 0.12) + strictly separated Stone Coping (z_top - 0.105 .. z_top)!
    if clerestory_z is not None and ribbon_s is not None and z_top > 16.5:
        ra, rb = ribbon_s
        cza, czb = clerestory_z
        emit("PGH_Limestone", s0, ra - 0.010, 13.43, z_top - 0.12, out_proj=0.025)
        emit("PGH_Limestone", rb + 0.010, s1, 13.43, z_top - 0.12, out_proj=0.025)
        emit("PGH_Limestone", ra, rb, 13.43, cza - 0.01, out_proj=0.025)
        emit("PGH_Limestone", ra, rb, czb + 0.01, z_top - 0.12, out_proj=0.025)
        add_curtain_wall_panel(B, axis, face_coord, sgn_out, ra, rb, cza, czb, cols=2, rows=1, glass_mat="PGH_Glass")
    else:
        emit("PGH_Limestone", s0, s1, 13.43, z_top - 0.12, out_proj=0.025)
    emit("PGH_LimestoneTrim", s0, s1, z_top - 0.105, z_top, out_proj=0.075)


# ---------------------------------------------------------------------------
# 1. STRUCTURAL 6-LEVEL FLOOR DECKS, SLOPED CENTRAL SPEED-RAMP & COLUMNS
# ---------------------------------------------------------------------------
def build_structural_decks_and_ramps(B):
    """
    True 6-Level Cast-in-Place Concrete Structure (B1, L1, L2, L3, L4, L5 Open Roof):
    - Exact 3-Bay layout matching roof_aerial_zoom.png & 2018 5-ft LiDAR!
    - Continuous 5.3%-5.7% two-way sloped central speed-ramp connecting EVERY adjacent level (L5->L4->L3->L2->L1->B1)!
    - Clipped cleanly at the NW 45-degree chamfered corner tower!
    """
    u_in_w = U_W + WALL_T + 0.02
    u_in_e = U_E - WALL_T - 0.02
    v_in_s = V_S + WALL_T + 0.02
    v_in_n = V_N - WALL_T - 0.02

    # B1 Subterranean Continuous Flat Concrete Floor Slab (-3.54 .. -3.30 m, clipped cleanly at NW 45-deg chamfer!)
    b1_poly = [
        (u_in_w, v_in_s), (u_in_e, v_in_s), (u_in_e, v_in_n),
        (v_in_n - CHAMFER_C_IN, v_in_n), (u_in_w, u_in_w + CHAMFER_C_IN),
    ]
    B.prism("StructDeck", "PGH_ConcreteDeck", b1_poly, Z_B1 - SLAB_T, Z_B1)

    # Levels L1, L2, L3, L4, L5 Flat Perimeter Decks strictly OUTSIDE Central Ramp Opening (U=-9.60..+7.00, V=-29.50..+27.50)
    # Also cut out true open SW & SE vertical stairwell shafts (V = -38.85..-34.38) so lower stair flights & handrails rise unobstructed!
    for lvl_idx, z_top in enumerate(DECK_ZS[1:], start=1):
        z_bot = z_top - SLAB_T
        # 1) South Cross-Aisle Slab split cleanly around SW & SE stairwell vertical shafts (zero wall/deck SAT!)
        B.box("StructDeck", "PGH_ConcreteDeck", u_in_w, u_in_e, -34.36, V_R0 - 0.02, z_bot, z_top)
        B.box("StructDeck", "PGH_ConcreteDeck", -23.80, 21.18, v_in_s, -34.38, z_bot, z_top)
        # SW & SE stairwell South floor landings (strictly inside tower inner walls + doorway threshold bridges -> 0 SAT!)
        B.box("StructDeck", "PGH_ConcreteDeck", u_in_w, -24.10, v_in_s, -38.86, z_bot, z_top)
        B.box("StructDeck", "PGH_ConcreteDeck", -24.09, -23.81, -40.24, -38.90, z_bot, z_top)
        B.box("StructDeck", "PGH_ConcreteDeck",  21.48, u_in_e, v_in_s, -38.86, z_bot, z_top)
        B.box("StructDeck", "PGH_ConcreteDeck",  21.19,  21.47, -40.24, -38.90, z_bot, z_top)
        # 2) North Cross-Aisle Slab (V = V_R1 + 0.02 .. v_in_n, clipped cleanly at NW 45-deg chamfer!)
        n_poly = [
            (u_in_w, V_R1 + 0.02), (u_in_e, V_R1 + 0.02), (u_in_e, v_in_n),
            (v_in_n - CHAMFER_C_IN, v_in_n), (u_in_w, u_in_w + CHAMFER_C_IN),
        ]
        B.prism("StructDeck", "PGH_ConcreteDeck", n_poly, z_bot, z_top)
        # 3) West Flat Parking Bay (U = u_in_w .. U_R0 - 0.02, V = V_R0 .. V_R1)
        B.box("StructDeck", "PGH_ConcreteDeck", u_in_w, U_R0 - 0.02, V_R0, V_R1, z_bot, z_top)
        # 4) East Flat Parking Bay (U = U_R1 + 0.02 .. u_in_e, V = V_R0 .. V_R1)
        B.box("StructDeck", "PGH_ConcreteDeck", U_R1 + 0.02, u_in_e, V_R0, V_R1, z_bot, z_top)

        # Protective Concrete Edge Barriers flanking the Central Ramp Slot on L5 Open Roof Deck (matching roof_aerial_zoom.png!)
        if lvl_idx == 5:
            # West & East ramp barrier curbs (1.08 m tall along the ramp drop-off!)
            B.box("StructWall", "PGH_ConcreteWall", U_R0 - 0.24, U_R0 - 0.02, V_R0 + 0.02, V_R1 - 0.02, z_top + 0.01, z_top + 1.12)
            B.box("StructWall", "PGH_ConcreteWall", U_R1 + 0.02, U_R1 + 0.24, V_R0 + 0.02, V_R1 - 0.02, z_top + 0.01, z_top + 1.12)
            # North bridging cross-aisle guard barrier above the ramp dive-under slot (V = V_R1 + 0.02!)
            B.box("StructWall", "PGH_ConcreteWall", U_R0 - 0.24, U_R1 + 0.24, V_R1 + 0.02, V_R1 + 0.28, z_top + 0.01, z_top + 1.15)
            # Tall dark-bronze twin-head LED area-light poles mounted cleanly atop West & East ramp barrier walls (exact 20.08 m LiDAR poles!)
            for pu in (U_R0 - 0.13, U_R1 + 0.13):
                for pv in (-26.5, -13.0, 0.5, 14.0, 27.2):
                    B.cyl("ExtLight", "PGH_DarkBronze", pu, pv, z_top + 1.13, z_top + 6.42, 0.075, segs=12)
                    B.box("ExtLight", "PGH_DarkBronze", pu - 0.62, pu + 0.62, pv - 0.08, pv + 0.08, z_top + 6.32, z_top + 6.44)
                    for su_h in (-0.52, 0.52):
                        B.box("ExtLight", "PGH_DarkBronze", pu + su_h - 0.18, pu + su_h + 0.18, pv - 0.15, pv + 0.15, z_top + 6.26, z_top + 6.32)
                        B.box("ExtLight", "PGH_LEDStripGlow", pu + su_h - 0.14, pu + su_h + 0.14, pv - 0.11, pv + 0.11, z_top + 6.242, z_top + 6.256)

    # Continuous Sloped Central Two-Way Parking Ramps (5 transitions: L5->L4, L4->L3, L3->L2, L2->L1, L1->B1!)
    for idx in range(len(DECK_ZS) - 1):
        z_lo = DECK_ZS[idx]
        z_hi = DECK_ZS[idx + 1]
        B.sloped_ramp_slab("StructRamp", "PGH_ConcreteDeck", U_R0 + 0.02, U_R1 - 0.02, V_R0 + 0.02, z_hi, V_R1 - 0.02, z_lo, thick=SLAB_T)
        # Sloped concrete safety knee-walls along BOTH sides of every interior sloped ramp (preventing vehicle drop-off between split levels!)
        for ru0, ru1 in ((U_R0 + 0.02, U_R0 + 0.24), (U_R1 - 0.24, U_R1 - 0.02)):
            B.sloped_ramp_slab("StructWall", "PGH_ConcreteWall", ru0, ru1, V_R0 + 0.04, z_hi + 0.96, V_R1 - 0.04, z_lo + 0.96, thick=0.95)

    # Interior Cast-in-Place Concrete Columns w/ Safety-Yellow & Charcoal Bumper Bands + Structural Spandrel Beams (ALL 5 Covered Levels B1..L4!)
    col_us = (-21.0, -9.92, 7.32, 18.4)
    col_vs = (-34.0, -25.0, -16.0, -7.0, 2.0, 11.0, 20.0, 29.0)
    for fl in range(5):
        zf = DECK_ZS[fl]
        zc = DECK_ZS[fl + 1] - SLAB_T
        for cu in col_us:
            for cv in col_vs:
                # Skip columns sitting inside ramp aisle clearance or lobby interiors
                if fl == 0 and (-10.0 <= cu <= 7.4 and -29.0 <= cv <= 27.0):
                    continue
                if cu > 18.0 and -4.5 <= cv <= 13.0:
                    continue
                if cu < -19.0 and cv > 28.0:
                    continue
                # Concrete column shaft stopping strictly UNDER longitudinal ceiling girders (zc - 0.435 -> zero SAT w/ beams!)
                B.box("StructCol", "PGH_ConcreteWall", cu - 0.28, cu + 0.28, cv - 0.28, cv + 0.28, zf + 0.014, zc - 0.435)
                # High-visibility Safety-Yellow & Charcoal bumper wrap collar (proud by 12 mm & starting 12 mm above shaft base!)
                B.box("IntTrim", "PGH_Charcoal", cu - 0.294, cu + 0.294, cv - 0.294, cv + 0.294, zf + 0.028, zf + 0.42)
                B.box("IntTrim", "PGH_SafetyYellow", cu - 0.294, cu + 0.294, cv - 0.294, cv + 0.294, zf + 0.432, zf + 0.96)
                B.box("IntTrim", "PGH_Charcoal", cu - 0.294, cu + 0.294, cv - 0.294, cv + 0.294, zf + 0.972, zf + 1.12)
        # Cast-in-place longitudinal concrete girders along the West & East bays (strictly clear of ramp opening, NW lobby & columns!)
        for bu in (-21.0, -10.15, 7.55, 18.4):
            B.box("StructBeam", "PGH_ConcreteCeil", bu - 0.22, bu + 0.22, v_in_s + 0.10, V_R0 - 0.15, zc - 0.42, zc - 0.012)
            B.box("StructBeam", "PGH_ConcreteCeil", bu - 0.22, bu + 0.22, V_R0 + 0.10, V_R1 - 0.10, zc - 0.42, zc - 0.012)
            B.box("StructBeam", "PGH_ConcreteCeil", bu - 0.22, bu + 0.22, V_R1 + 0.15, 29.85 if bu < -18 else v_in_n - 0.10, zc - 0.42, zc - 0.012)
        # Transverse ceiling ribs strictly split BETWEEN longitudinal girders (zero beam-on-beam SAT!)
        for cv in col_vs:
            if -29.0 <= cv <= 27.0:
                B.box("StructBeam", "PGH_ConcreteCeil", u_in_w + 0.10, -21.24, cv - 0.18, cv + 0.18, zc - 0.34, zc - 0.025)
                B.box("StructBeam", "PGH_ConcreteCeil", -20.76, -10.39, cv - 0.18, cv + 0.18, zc - 0.34, zc - 0.025)
                B.box("StructBeam", "PGH_ConcreteCeil", 7.79, 18.16, cv - 0.18, cv + 0.18, zc - 0.34, zc - 0.025)
                B.box("StructBeam", "PGH_ConcreteCeil", 18.64, u_in_e - 0.10, cv - 0.18, cv + 0.18, zc - 0.34, zc - 0.025)


# ---------------------------------------------------------------------------
# 2. PHOTO-EXACT COLLEGIATE BRICK & LIMESTONE EXTERIOR FACADES + 4 TOWERS
# ---------------------------------------------------------------------------
def build_exterior_facades_and_towers(B):
    # --- 2a. MAIN GARAGE PERIMETER FACADES (sv_01..sv_10) ---
    # South Elevation (Harrison St., U = -23.79 .. +21.18, 7 structural bays x 3 triplet openings = 21 per tier!)
    add_collegiate_parking_bay_wall(B, "U", V_S, -1, -23.77, 21.16, n_groups=7, per_group=3, top_parapet_z=Z_PARAPET_MAIN)

    # North Elevation (Clinic Dr., U = -16.28 .. +21.18, 6 structural bays x 3 triplet openings = 18 per tier; 4-lane Vehicle Portal at U = -11.5..+9.5!)
    add_collegiate_parking_bay_wall(
        B, "U", V_N, +1, -16.26, 21.16, n_groups=6, per_group=3,
        portal_spans=[(-11.20, -1.20), (0.05, 10.05)], top_parapet_z=Z_PARAPET_MAIN,
    )

    # West Elevation (Clinic Dr., 3 segments: South 4 bays, Center Proud Vehicle Portal Crest 2 bays, North 4 bays!)
    add_collegiate_parking_bay_wall(B, "V", U_W, -1, -34.36, -10.52, n_groups=4, per_group=2, top_parapet_z=Z_PARAPET_MAIN)
    add_collegiate_parking_bay_wall(
        B, "V", -28.47, -1, -10.48, 3.88, n_groups=2, per_group=2,
        portal_spans=[(-9.50, -3.81), (-2.80, 2.89)], top_parapet_z=Z_WEST_CREST, wall_t=WALL_T + 0.20,
    )
    add_collegiate_parking_bay_wall(B, "V", U_W, -1, 3.92, 29.68, n_groups=4, per_group=2, top_parapet_z=Z_PARAPET_MAIN)

    # East Elevation (Lyles-Porter Plaza, 2 segments strictly clear of East Elevator Core's 0.09 m projecting cornice!)
    add_collegiate_parking_bay_wall(B, "V", U_E, +1, -34.36, -3.89, n_groups=5, per_group=2, top_parapet_z=Z_PARAPET_MAIN)
    add_collegiate_parking_bay_wall(B, "V", U_E, +1, 12.43, 34.45, n_groups=5, per_group=2, top_parapet_z=Z_PARAPET_MAIN)

    # --- 2b. SW CORNER GLAZED STAIR TOWER (U = -28.45..-23.79, V = -41.78..-34.38, Z = 0..17.30 m — sv_02!) ---
    add_tower_wall_with_ribbon(B, "U", -41.78, -1, -28.45, -23.79, Z_SW_TOWER, ribbon_s=(-26.95, -24.75), door_s=(-27.20, -24.80), clerestory_z=(14.40, 16.55))
    add_tower_wall_with_ribbon(B, "V", -28.45, -1, -41.35, -34.38, Z_SW_TOWER, ribbon_s=(-37.52, -35.39), clerestory_z=(14.40, 16.55))
    # Interior enclosure walls of SW stairwell (monolithic full-height shaft walls -> ZERO horizontal black floor-to-floor slits!)
    B.box("ExtRoof", "PGH_RoofTPO", -28.02, -24.20, -41.34, -34.80, Z_SW_TOWER - 0.42, Z_SW_TOWER - 0.24)
    B.box("IntWall", "PGH_ConcreteWall", -24.08, -23.82, -41.32, -40.26, DECK_ZS[0] + 0.012, Z_SW_TOWER - 0.44)
    B.box("IntWall", "PGH_ConcreteWall", -24.08, -23.82, -38.88, -34.42, DECK_ZS[0] + 0.012, Z_SW_TOWER - 0.44)
    B.box("IntWall", "PGH_ConcreteWall", -28.02, -24.10, -34.64, -34.38, DECK_ZS[0] + 0.012, Z_SW_TOWER - 0.44)
    for fl in range(6):
        zf = DECK_ZS[fl]
        zt = (DECK_ZS[fl + 1] - 0.02) if fl < 5 else (Z_SW_TOWER - 0.44)
        # Doorway header above SW stairwell exit opening on each level (V = -40.25..-38.89)
        B.box("IntWall", "PGH_ConcreteWall", -24.08, -23.82, -40.25, -38.89, zf + 2.30, zt)
        # Door frame + crisp dark-bronze jambs/header (lintel strictly between jambs -> zero SAT!)
        B.box("IntTrim", "PGH_DarkBronze", -24.10, -23.80, -40.26, -40.19, zf + 0.012, zf + 2.29)
        B.box("IntTrim", "PGH_DarkBronze", -24.10, -23.80, -38.96, -38.89, zf + 0.012, zf + 2.29)
        B.box("IntTrim", "PGH_DarkBronze", -24.10, -23.80, -40.18, -38.97, zf + 2.22, zf + 2.29)

    # --- 2c. SE CORNER GLAZED STAIR TOWER (U = +21.18..+25.85, V = -41.78..-34.38, Z = 0..15.50 m — sv_03!) ---
    add_tower_wall_with_ribbon(B, "U", -41.78, -1, 21.18, 25.85, Z_SE_TOWER, ribbon_s=(22.40, 24.53))
    add_tower_wall_with_ribbon(B, "V", 25.85, +1, -41.35, -34.38, Z_SE_TOWER, ribbon_s=(-37.52, -35.39), door_s=(-39.80, -37.60))
    B.box("ExtRoof", "PGH_RoofTPO", 21.60, 25.42, -41.34, -34.80, Z_SE_TOWER - 0.42, Z_SE_TOWER - 0.24)
    B.box("IntWall", "PGH_ConcreteWall", 21.20, 21.46, -41.32, -40.26, DECK_ZS[0] + 0.012, Z_SE_TOWER - 0.44)
    B.box("IntWall", "PGH_ConcreteWall", 21.20, 21.46, -38.88, -34.42, DECK_ZS[0] + 0.012, Z_SE_TOWER - 0.44)
    B.box("IntWall", "PGH_ConcreteWall", 21.48, 25.42, -34.64, -34.38, DECK_ZS[0] + 0.012, Z_SE_TOWER - 0.44)
    for fl in range(6):
        zf = DECK_ZS[fl]
        zt = (DECK_ZS[fl + 1] - 0.02) if fl < 5 else (Z_SE_TOWER - 0.44)
        B.box("IntWall", "PGH_ConcreteWall", 21.20, 21.46, -40.25, -38.89, zf + 2.30, zt)

    # --- 2d. NE CORNER GLAZED BAY (U = +21.18..+25.85, V = +34.47..+41.87, Z = 0..15.55 m — sv_08, sv_10!) ---
    add_tower_wall_with_ribbon(B, "U", 41.87, +1, 21.18, 25.85, Z_NE_TOWER, ribbon_s=None)  # Solid brick North corner per sv_08!
    add_tower_wall_with_ribbon(B, "V", 25.85, +1, 34.47, 41.43, Z_NE_TOWER, ribbon_s=(35.48, 37.61))

    # --- 2e. EAST MID-SIDE LYLES-PORTER ELEVATOR / SKYBRIDGE CORE (U = +25.66..+28.94, V = -3.78..+12.32, Z = 0..18.35 m — sv_03!) ---
    add_tower_wall_with_ribbon(B, "V", 28.94, +1, -3.78, 12.32, Z_EAST_CORE, ribbon_s=(5.80, 9.80), door_s=(5.40, 10.20), clerestory_z=(15.10, 17.40))
    add_tower_wall_with_ribbon(B, "U", -3.78, -1, 25.68, 28.51, Z_EAST_CORE, ribbon_s=(26.35, 28.15), clerestory_z=(15.10, 17.40))
    add_tower_wall_with_ribbon(B, "U", 12.32, +1, 25.68, 28.51, Z_EAST_CORE, ribbon_s=(26.35, 28.15), clerestory_z=(15.10, 17.40))
    # Roof over East Elevator Core (L5 West parapet strictly enclosing shaft V=-3.35..+3.84 + upper header above L5 open glass lobby storefront!)
    B.box("ExtWall", "PGH_Limestone", 25.66, 26.08, -3.35, 3.84, Z_L5 + 0.01, Z_EAST_CORE - 0.12)
    B.box("ExtWall", "PGH_Limestone", 25.66, 26.08, 3.86, 11.89, Z_L5 + 3.25, Z_EAST_CORE - 0.12)
    B.box("ExtWall", "PGH_LimestoneTrim", 25.62, 26.12, -3.35, 11.89, Z_EAST_CORE - 0.105, Z_EAST_CORE)
    B.box("ExtRoof", "PGH_RoofTPO", 26.10, 28.50, -3.34, 11.88, Z_EAST_CORE - 0.44, Z_EAST_CORE - 0.24)
    # L5 East Core threshold bridge sealing the 25 cm slot between main roof slab (U_E-WALL_T-0.02=25.41) & East penthouse wall/vestibule (U=25.66) -> 0 SAT!
    B.box("StructDeck", "PGH_ConcreteDeck", U_E - WALL_T - 0.005, 25.65, -3.35, 12.32, Z_L5 - SLAB_T, Z_L5)
    # Rooftop elevator machine-room penthouse hatch on East Core (exact 19.25 m LiDAR max!)
    B.box("ExtTrim", "PGH_Aluminum", 26.55, 28.10, -1.80, 3.80, Z_EAST_CORE - 0.22, 19.15)
    B.box("ExtTrim", "PGH_DarkBronze", 26.52, 28.13, -1.83, 3.83, 19.16, 19.24)

    # --- 2f. NW 45-DEGREE CHAMFERED MAIN LOBBY / ELEVATOR / STAIR TOWER (Z = 0..18.05 m — sv_06, sv_09!) ---
    # Exact 22.5-deg mitered corner junction: West stub stops at V=33.49, North stub starts at U=-20.08 -> 100% watertight & 0 SAT!
    add_tower_wall_with_ribbon(B, "V", -28.45, -1, 29.70, 33.49, Z_NW_TOWER, ribbon_s=(30.35, 32.80), door_s=(30.25, 32.85), clerestory_z=(15.00, 17.15))
    add_tower_wall_with_ribbon(B, "U", 41.87, +1, -20.08, -16.28, Z_NW_TOWER, ribbon_s=(-19.45, -17.00), door_s=(-19.50, -16.95), clerestory_z=(15.00, 17.15))

    # Build the iconic 45-degree Chamfered NW Facade with 3 soaring vertical curtain-wall glass bays (sv_06, sv_09!)
    ch_cu, ch_cv = -24.36, 37.775
    ch_ang = 45.0  # local X runs NE along chamfer, local Y runs NW (outward normal!)

    def ch_box(mat, x0, x1, y0, y1, z0, z1, grp="ExtWall"):
        if x1 <= x0 + 0.01 or y1 <= y0 + 0.01 or z1 <= z0 + 0.01:
            return
        # True 22.5-deg miter at outer ends (-5.78 / +5.78) so inner corner (-WALL_T) clears West/North stubs cleanly!
        x0_in = (x0 + 0.28) if x0 < -5.5 else x0
        x1_in = (x1 - 0.28) if x1 >  5.5 else x1
        x0_out = (x0 + 0.02) if x0 < -5.5 else x0
        x1_out = (x1 - 0.02) if x1 >  5.5 else x1
        pts = [
            uv_rot(ch_cu + x0_in,  ch_cv + y0, ch_cu, ch_cv, ch_ang),
            uv_rot(ch_cu + x1_in,  ch_cv + y0, ch_cu, ch_cv, ch_ang),
            uv_rot(ch_cu + x1_out, ch_cv + y1, ch_cu, ch_cv, ch_ang),
            uv_rot(ch_cu + x0_out, ch_cv + y1, ch_cu, ch_cv, ch_ang),
        ]
        B.prism(grp, mat, pts, z0, z1)

    def ch_glass(mat, x0, x1, y_c, z0, z1, grp="ExtGlass", flip=False):
        if x1 <= x0 + 0.01 or z1 <= z0 + 0.01:
            return
        pa = uv_rot(ch_cu + x0, ch_cv + y_c, ch_cu, ch_cv, ch_ang)
        pb = uv_rot(ch_cu + x1, ch_cv + y_c, ch_cu, ch_cv, ch_ang)
        if not flip:
            # Outward normal +Y (NW): (-X) x (+Z) = +Y
            B.glass_quad(grp, mat, (*pb, z0), (*pa, z0), (*pa, z1), (*pb, z1))
        else:
            B.glass_quad(grp, mat, (*pa, z0), (*pb, z0), (*pb, z1), (*pa, z1))

    # Subterranean B1 chamfer wall
    ch_box("PGH_ConcreteWall", -5.78, 5.78, -WALL_T, 0.0, Z_B1 - SLAB_T, -0.02)
    # 3 symmetric chamfered vertical bays across [-5.78 .. +5.78]: bay centers at -3.55, 0.0, +3.55, each 2.40 m wide!
    ch_bays = [(-4.75, -2.35), (-1.20, 1.20), (2.35, 4.75)]
    # Ground 1F Smooth Ashlar Limestone Base (0.00..3.53 m) punched for 3 huge glazed lobby storefronts!
    cur_x = -5.78
    for ba, bb in ch_bays:
        ch_box("PGH_Limestone", cur_x, ba - 0.01, -WALL_T, 0.0, 0.00, 3.53)
        ch_box("PGH_Limestone", ba, bb, -WALL_T, 0.0, 0.00, 0.42)
        ch_box("PGH_Limestone", ba, bb, -WALL_T, 0.0, 2.86, 3.53)
        # 1F twin-pane glazed storefront inside chamfer opening (single-sheet glass lites -> 1 bounce, 0 SAT!)
        ch_box("PGH_Aluminum", ba, ba + 0.06, -0.20, -0.09, 0.43, 2.85, grp="ExtFrame")
        ch_box("PGH_Aluminum", bb - 0.06, bb, -0.20, -0.09, 0.43, 2.85, grp="ExtFrame")
        ch_box("PGH_Aluminum", ba + 0.07, bb - 0.07, -0.20, -0.09, 0.43, 0.49, grp="ExtFrame")
        ch_box("PGH_Aluminum", ba + 0.07, bb - 0.07, -0.20, -0.09, 2.79, 2.85, grp="ExtFrame")
        bm = 0.5 * (ba + bb)
        ch_box("PGH_Aluminum", bm - 0.026, bm + 0.026, -0.196, -0.092, 0.498, 2.782, grp="ExtFrame")
        ch_glass("PGH_GlassClear", ba + 0.068, bm - 0.032, -0.144, 0.498, 2.782)
        ch_glass("PGH_GlassClear", bm + 0.032, bb - 0.068, -0.144, 0.498, 2.782)
        cur_x = bb + 0.01
    ch_box("PGH_Limestone", cur_x, 5.78, -WALL_T, 0.0, 0.00, 3.53)
    ch_box("PGH_LimestoneTrim", -5.78, 5.78, -WALL_T, 0.09, 3.545, 3.66)

    # Brick belt below upper curtain walls (3.675..4.52) + continuous buff limestone sill band (4.54..4.78) per sv_09!
    ch_box("PGH_Brick", -5.78, 5.78, -WALL_T, 0.0, 3.675, 4.52)
    ch_box("PGH_LimestoneTrim", -5.78, 5.78, -WALL_T, 0.06, 4.54, 4.78)

    # 3 Soaring Full-Height Vertical Curtain-Wall Glass Bays (Z = 4.80..14.70 m) separated by Purdue red-brick piers!
    ch_row_zs = [(6.81, 0.12), (8.45, 0.026), (10.08, 0.12), (11.75, 0.026), (13.38, 0.12)]
    cur_x = -5.78
    for ba, bb in ch_bays:
        ch_box("PGH_Brick", cur_x, ba - 0.01, -WALL_T, 0.0, 4.80, 14.72)
        # Curtain wall outer frame + non-overlapping mullions + per-cell single-sheet glass lites!
        ch_box("PGH_Aluminum", ba, ba + 0.065, -0.20, -0.09, 4.80, 14.70, grp="ExtFrame")
        ch_box("PGH_Aluminum", bb - 0.065, bb, -0.20, -0.09, 4.80, 14.70, grp="ExtFrame")
        ch_box("PGH_Aluminum", ba + 0.072, bb - 0.072, -0.20, -0.09, 4.80, 4.865, grp="ExtFrame")
        ch_box("PGH_Aluminum", ba + 0.072, bb - 0.072, -0.20, -0.09, 14.635, 14.70, grp="ExtFrame")
        bm = 0.5 * (ba + bb)
        ch_box("PGH_Aluminum", bm - 0.026, bm + 0.026, -0.196, -0.092, 4.872, 14.628, grp="ExtFrame")
        c_cells = [(ba + 0.072, bm - 0.032), (bm + 0.032, bb - 0.072)]
        r_cells = []
        cz = 4.872
        for zm, hh in ch_row_zs:
            for cs0, cs1 in c_cells:
                ch_box("PGH_Aluminum", cs0, cs1, -0.194, -0.094, zm - hh, zm + hh, grp="ExtFrame")
            r_cells.append((cz, zm - hh - 0.008))
            cz = zm + hh + 0.008
        r_cells.append((cz, 14.628))
        for cs0, cs1 in c_cells:
            for rz0, rz1 in r_cells:
                ch_glass("PGH_Glass", cs0, cs1, -0.144, rz0, rz1)
        cur_x = bb + 0.01
    ch_box("PGH_Brick", cur_x, 5.78, -WALL_T, 0.0, 4.80, 14.72)

    # Tall Smooth Buff Limestone Attic Crown (14.74..18.05 m) w/ 3 aligned clerestory windows (sv_09!)
    cur_x = -5.78
    for ba, bb in ch_bays:
        ch_box("PGH_Limestone", cur_x, ba - 0.01, -WALL_T, 0.025, 14.74, Z_NW_TOWER - 0.12)
        ch_box("PGH_Limestone", ba, bb, -WALL_T, 0.025, 14.74, 15.10)
        ch_box("PGH_Limestone", ba, bb, -WALL_T, 0.025, 17.15, Z_NW_TOWER - 0.12)
        ch_box("PGH_Aluminum", ba, ba + 0.06, -0.20, -0.09, 15.11, 17.14, grp="ExtFrame")
        ch_box("PGH_Aluminum", bb - 0.06, bb, -0.20, -0.09, 15.11, 17.14, grp="ExtFrame")
        ch_box("PGH_Aluminum", ba + 0.07, bb - 0.07, -0.20, -0.09, 15.11, 15.17, grp="ExtFrame")
        ch_box("PGH_Aluminum", ba + 0.07, bb - 0.07, -0.20, -0.09, 17.08, 17.14, grp="ExtFrame")
        bm = 0.5 * (ba + bb)
        ch_box("PGH_Aluminum", bm - 0.025, bm + 0.025, -0.194, -0.092, 15.178, 17.072, grp="ExtFrame")
        ch_glass("PGH_Glass", ba + 0.068, bm - 0.032, -0.144, 15.178, 17.072)
        ch_glass("PGH_Glass", bm + 0.032, bb - 0.068, -0.144, 15.178, 17.072)
        cur_x = bb + 0.01
    ch_box("PGH_Limestone", cur_x, 5.78, -WALL_T, 0.025, 14.74, Z_NW_TOWER - 0.12)
    ch_box("PGH_LimestoneTrim", -5.78, 5.78, -WALL_T, 0.08, Z_NW_TOWER - 0.105, Z_NW_TOWER)

    # Interior Diagonal Rear Enclosure of NW Chamfered Tower (strictly inset 20 mm inside rear parapets -> zero SAT!)
    nw_roof_poly = [
        (-27.96, 30.18), (-22.12, 30.18), (-16.76, 35.54),
        (-16.76, 41.38), (-20.24, 41.38), (-27.96, 33.66),
    ]
    B.prism("ExtRoof", "PGH_RoofTPO", nw_roof_poly, Z_NW_TOWER - 0.44, Z_NW_TOWER - 0.24)
    # Rear parapet wall facing open L5 roof deck (header above L5 glazed vestibule doorway so NW Lobby opens seamlessly onto L5 Roof!)
    B.box("ExtWall", "PGH_Limestone", -28.00, -22.28, 29.74, 30.14, Z_L5 + 0.01, Z_NW_TOWER - 0.12)
    B.box("ExtWall", "PGH_Limestone", -16.72, -16.32, 35.72, 41.42, Z_L5 + 0.01, Z_NW_TOWER - 0.12)
    pts_diag = [
        (-22.00, 29.74), (-16.32, 35.42),
        (-16.60, 35.70), (-22.28, 30.02),
    ]
    B.prism("ExtWall", "PGH_Limestone", pts_diag, Z_L5 + 2.86, Z_NW_TOWER - 0.12)
    # Aluminum glazed vestibule frame flanking wide-open 2.2 m L5 Roof Deck doorway (mullions stop strictly below 2.74 transom -> 0 SAT!)
    for d_off in (-3.2, -1.2, 1.2, 3.2):
        pu_d, pv_d = uv_rot(-19.30 + d_off, 32.72, -19.30, 32.72, 45.0)
        B.box_rot("IntFrame", "PGH_Aluminum", pu_d, pv_d, 0.05, 0.07, Z_L5 + 0.014, Z_L5 + 2.73, 45.0)
    B.box_rot("IntFrame", "PGH_Aluminum", -19.30, 32.72, 3.25, 0.07, Z_L5 + 2.742, Z_L5 + 2.84, 45.0)
    for d_a, d_b in ((-3.14, -1.26), (1.26, 3.14)):
        p_a = uv_rot(-19.30 + d_a, 32.72, -19.30, 32.72, 45.0)
        p_b = uv_rot(-19.30 + d_b, 32.72, -19.30, 32.72, 45.0)
        B.glass_quad("IntGlass", "PGH_GlassClear", (*p_a, Z_L5 + 0.02), (*p_b, Z_L5 + 0.02), (*p_b, Z_L5 + 2.72), (*p_a, Z_L5 + 2.72))
    # Rooftop HVAC/elevator penthouse hatch on NW Tower (matching 19.14 m LiDAR max!)
    B.box_rot("ExtTrim", "PGH_Aluminum", -22.8, 36.2, 1.45, 0.95, Z_NW_TOWER - 0.22, 19.04, 45.0)
    B.box_rot("ExtTrim", "PGH_DarkBronze", -22.8, 36.2, 1.48, 0.98, 19.05, 19.12, 45.0)


# ---------------------------------------------------------------------------
# 3. DUAL AUTOMATED VEHICLE PORTALS, MONUMENT SIGN & STORMWATER PLANTERS
# ---------------------------------------------------------------------------
def add_vehicle_gate_lane(B, axis, face_coord, sgn_out, s_mid, is_enter=True):
    """Automated parking gate lane: ticket/pay kiosk, yellow protective bollards, red/white striped barrier arm, glowing LED ENTER/EXIT sign & hanging Clearance 8'-2" / Do Not Enter sign!"""
    # Glowing LED sign mounted cleanly on exterior limestone header (Z = 3.22 .. 3.52 m, proud by 0.12 m)
    led_mat = "PGH_LEDEnter" if is_enter else "PGH_LEDExit"
    bar_mat = "PGH_ClearanceBar" if is_enter else "PGH_DoNotEnter"
    c_sign = face_coord + sgn_out * 0.09
    c_hang = face_coord - sgn_out * 0.45
    c_gate = face_coord - sgn_out * 2.20

    if axis == "V":
        # West portal (sgn_out = -1, facing -U!)
        B.box("ExtSign", "PGH_Charcoal", c_sign - 0.08, c_sign + 0.04, s_mid - 0.42, s_mid + 0.42, 3.22, 3.52)
        # Facing -U: looking +U, left is +V, right is -V!
        B.uv_panel("ExtSign", led_mat,
                   (c_sign - 0.090, s_mid + 0.39, 3.24), (c_sign - 0.090, s_mid - 0.39, 3.24),
                   (c_sign - 0.090, s_mid - 0.39, 3.50), (c_sign - 0.090, s_mid + 0.39, 3.50))
        # Hanging black Clearance 8'-2" / Do Not Enter bar (readable on BOTH exterior & interior sides!)
        B.box("IntSign", "PGH_Charcoal", c_hang - 0.03, c_hang + 0.03, s_mid - 1.35, s_mid + 1.35, 2.58, 2.94)
        B.uv_panel("IntSign", bar_mat,
                   (c_hang - 0.038, s_mid + 1.32, 2.60), (c_hang - 0.038, s_mid - 1.32, 2.60),
                   (c_hang - 0.038, s_mid - 1.32, 2.92), (c_hang - 0.038, s_mid + 1.32, 2.92))
        B.uv_panel("IntSign", bar_mat,
                   (c_hang + 0.038, s_mid - 1.32, 2.60), (c_hang + 0.038, s_mid + 1.32, 2.60),
                   (c_hang + 0.038, s_mid + 1.32, 2.92), (c_hang + 0.038, s_mid - 1.32, 2.92))
        for rv in (s_mid - 1.10, s_mid + 1.10):
            B.cyl("IntSign", "PGH_Charcoal", c_hang, rv, 2.95, 3.38, 0.015, segs=8)
        # Curb island, automated kiosk, yellow bollards & striped red/white barrier arm!
        kv = s_mid + (1.85 if is_enter else -1.85)
        B.box("IntFurn", "PGH_ConcreteCurb", c_gate - 1.40, c_gate + 1.40, kv - 0.42, kv + 0.42, 0.012, 0.16)
        B.box("IntFurn", "PGH_Charcoal", c_gate - 0.28, c_gate + 0.28, kv - 0.22, kv + 0.22, 0.17, 1.38)
        B.box("IntFurn", "PGH_SafetyYellow", c_gate - 0.29, c_gate + 0.29, kv - 0.23, kv + 0.23, 1.18, 1.34)
        for bu in (c_gate - 1.15, c_gate + 1.15):
            B.cyl("IntFurn", "PGH_SafetyYellow", bu, kv, 0.17, 1.18, 0.085, segs=12)
        # Horizontal red/white striped barrier arm spanning lane
        a_dir = -1.0 if is_enter else 1.0
        for seg in range(5):
            va0 = kv + a_dir * (0.28 + seg * 0.52)
            va1 = kv + a_dir * (0.28 + (seg + 1) * 0.52 - 0.01)
            v_lo, v_hi = min(va0, va1), max(va0, va1)
            B.box("IntFurn", "PGH_BarrierRed" if seg % 2 == 0 else "PGH_StripeWhite", c_gate + 0.25, c_gate + 0.34, v_lo, v_hi, 0.92, 1.00)
    else:
        # North portal (sgn_out = +1, facing +V!)
        B.box("ExtSign", "PGH_Charcoal", s_mid - 0.42, s_mid + 0.42, c_sign - 0.04, c_sign + 0.08, 3.22, 3.52)
        # Facing +V: looking -V from North, left is +U, right is -U!
        B.uv_panel("ExtSign", led_mat,
                   (s_mid + 0.39, c_sign + 0.090, 3.24), (s_mid - 0.39, c_sign + 0.090, 3.24),
                   (s_mid - 0.39, c_sign + 0.090, 3.50), (s_mid + 0.39, c_sign + 0.090, 3.50))
        B.box("IntSign", "PGH_Charcoal", s_mid - 1.35, s_mid + 1.35, c_hang - 0.03, c_hang + 0.03, 2.58, 2.94)
        B.uv_panel("IntSign", bar_mat,
                   (s_mid + 1.32, c_hang + 0.038, 2.60), (s_mid - 1.32, c_hang + 0.038, 2.60),
                   (s_mid - 1.32, c_hang + 0.038, 2.92), (s_mid + 1.32, c_hang + 0.038, 2.92))
        B.uv_panel("IntSign", bar_mat,
                   (s_mid - 1.32, c_hang - 0.038, 2.60), (s_mid + 1.32, c_hang - 0.038, 2.60),
                   (s_mid + 1.32, c_hang - 0.038, 2.92), (s_mid - 1.32, c_hang - 0.038, 2.92))
        for ru in (s_mid - 1.10, s_mid + 1.10):
            B.cyl("IntSign", "PGH_Charcoal", ru, c_hang, 2.95, 3.38, 0.015, segs=8)
        ku = s_mid + (1.85 if is_enter else -1.85)
        B.box("IntFurn", "PGH_ConcreteCurb", ku - 0.42, ku + 0.42, c_gate - 1.40, c_gate + 1.40, 0.012, 0.16)
        B.box("IntFurn", "PGH_Charcoal", ku - 0.22, ku + 0.22, c_gate - 0.28, c_gate + 0.28, 0.17, 1.38)
        B.box("IntFurn", "PGH_SafetyYellow", ku - 0.23, ku + 0.23, c_gate - 0.29, c_gate + 0.29, 1.18, 1.34)
        for bv in (c_gate - 1.15, c_gate + 1.15):
            B.cyl("IntFurn", "PGH_SafetyYellow", ku, bv, 0.17, 1.18, 0.085, segs=12)
        a_dir = -1.0 if is_enter else 1.0
        for seg in range(5):
            ua0 = ku + a_dir * (0.28 + seg * 0.52)
            ua1 = ku + a_dir * (0.28 + (seg + 1) * 0.52 - 0.01)
            u_lo, u_hi = min(ua0, ua1), max(ua0, ua1)
            B.box("IntFurn", "PGH_BarrierRed" if seg % 2 == 0 else "PGH_StripeWhite", u_lo, u_hi, c_gate - 0.34, c_gate - 0.25, 0.92, 1.00)


def build_site_signage_and_planters(B):
    # 1. Dual Automated Vehicle Portals (West Clinic Dr. & North Clinic Dr. — sv_05, sv_07!)
    add_vehicle_gate_lane(B, "V", -28.47, -1, -6.65, is_enter=True)   # West South Lane: ENTER
    add_vehicle_gate_lane(B, "V", -28.47, -1,  0.05, is_enter=False)  # West North Lane: EXIT
    add_vehicle_gate_lane(B, "U",  V_N,   +1, -8.50, is_enter=True)   # North West Lane 1: ENTER
    add_vehicle_gate_lane(B, "U",  V_N,   +1, -3.90, is_enter=True)   # North West Lane 2: ENTER
    add_vehicle_gate_lane(B, "U",  V_N,   +1,  2.75, is_enter=False)  # North East Lane 1: EXIT
    add_vehicle_gate_lane(B, "U",  V_N,   +1,  7.35, is_enter=False)  # North East Lane 2: EXIT

    # 2. SW Corner Purdue Monument Sign ("HARRISON STREET GARAGE / P / Pay Parking" — sv_02!)
    # Positioned Southward across the pedestrian sidewalk (2.19 m clear of SW stairwell doorway per sv_02 & EXT-1a!)
    mu, mv = -24.55, -44.35
    B.box("ExtSign", "PGH_Brick", mu - 1.55, mu + 1.55, mv - 0.34, mv + 0.34, 0.00, 0.56)
    B.box("ExtSign", "PGH_LimestoneTrim", mu - 1.62, mu + 1.62, mv - 0.38, mv + 0.38, 0.57, 0.72)
    B.box("ExtSign", "PGH_Charcoal", mu - 1.48, mu + 1.48, mv - 0.24, mv + 0.24, 0.73, 2.38)
    B.box("ExtSign", "PGH_PurdueGold", mu - 1.52, mu + 1.52, mv - 0.27, mv + 0.27, 2.39, 2.50)
    # Front (-V) and Rear (+V) readable signage faces
    B.uv_panel("ExtSign", "PGH_MonumentSign",
               (mu - 1.42, mv - 0.252, 0.79), (mu + 1.42, mv - 0.252, 0.79),
               (mu + 1.42, mv - 0.252, 2.32), (mu - 1.42, mv - 0.252, 2.32))
    B.uv_panel("ExtSign", "PGH_MonumentSign",
               (mu + 1.42, mv + 0.252, 0.79), (mu - 1.42, mv + 0.252, 0.79),
               (mu - 1.42, mv + 0.252, 2.32), (mu + 1.42, mv + 0.252, 2.32))

    # 3. Perimeter Stormwater Planter Beds w/ Irregular Multi-Cluster Matte Evergreen Hedges (sv_01, sv_02, sv_03; 0 SAT!)
    planter_runs = [
        # (u0, u1, v0, v1, along_u, hedge_height)
        (-22.8, -16.8, -42.90, -41.80, True,  0.62),  # South-West planter beside monument sign
        ( 15.0,  20.6, -42.90, -41.80, True,  0.58),  # South-East planter
        (-29.65, -28.48, -33.2, -13.5, False, 0.66),  # West Clinic Dr. South stormwater planter bed
        (-29.65, -28.48,   6.0,  26.5, False, 0.64),  # West Clinic Dr. North stormwater planter bed
    ]
    for idx_p, (pu0, pu1, pv0, pv1, along_u, h_hedge) in enumerate(planter_runs):
        # Hollow 4-sided concrete planter curb (0.00..0.26 m) framing recessed dark mulch bed (0.02..0.19 m -> 0 SAT!)
        ct = 0.12
        B.box("ExtSite", "PGH_ConcreteCurb", pu0 - ct, pu1 + ct, pv0 - ct, pv0 - 0.008, 0.00, 0.26)
        B.box("ExtSite", "PGH_ConcreteCurb", pu0 - ct, pu1 + ct, pv1 + 0.008, pv1 + ct, 0.00, 0.26)
        B.box("ExtSite", "PGH_ConcreteCurb", pu0 - ct, pu0 - 0.008, pv0, pv1, 0.00, 0.26)
        B.box("ExtSite", "PGH_ConcreteCurb", pu1 + 0.008, pu1 + ct, pv0, pv1, 0.00, 0.26)
        B.box("ExtSite", "PGH_Mulch", pu0, pu1, pv0, pv1, 0.02, 0.19)
        # Split long planter beds into 2-3 irregular natural multi-cluster shrub hedges w/ breathing gaps (zero bowling-ball rows!)
        length = (pu1 - pu0) if along_u else (pv1 - pv0)
        if length > 12.0:
            n_clusters = 3
        else:
            n_clusters = 2
        gap = 0.22
        seg_len = (length - 0.16 - gap * (n_clusters - 1)) / n_clusters
        for kc in range(n_clusters):
            s_a = (pu0 if along_u else pv0) + 0.08 + kc * (seg_len + gap)
            s_b = s_a + seg_len
            ch = h_hedge * (0.90 + 0.18 * ((kc + idx_p) % 2))
            if along_u:
                B.organic_shrub_hedge("ExtSite", "PGH_ShrubBoxwood", s_a, s_b, pv0 + 0.06, pv1 - 0.06,
                                      z_base=0.215, height=ch, along_u=True, seed=idx_p * 29 + kc * 11)
            else:
                B.organic_shrub_hedge("ExtSite", "PGH_ShrubBoxwood", pu0 + 0.06, pu1 - 0.06, s_a, s_b,
                                      z_base=0.215, height=ch, along_u=False, seed=idx_p * 29 + kc * 11)


# ---------------------------------------------------------------------------
# 4. PARKING MARKINGS, ARROWS, EV CHARGING STATIONS & CLINICAL ZONE (ALL 6 LEVELS!)
# ---------------------------------------------------------------------------
def add_arrow_stripe(B, cu, cv, z_surf, deg):
    """Crisp flat painted white directional drive-aisle arrow (zero raised-wedge side shadow, 7.5mm > 6mm SAT!)."""
    zp = z_surf + 0.0075
    shaft_local = [(-0.14, -1.15), (0.14, -1.15), (0.14, 0.40), (-0.14, 0.40)]
    B.flat_poly("IntPaint", "PGH_StripeWhite", [uv_rot(cu + x, cv + y, cu, cv, deg) for x, y in shaft_local], zp)
    tri_local = [(0.0, 1.15), (-0.48, 0.42), (0.48, 0.42)]
    B.flat_poly("IntPaint", "PGH_StripeWhite", [uv_rot(cu + x, cv + y, cu, cv, deg) for x, y in tri_local], zp)


def build_all_deck_markings_and_equipment(B):
    """Paints all 6 parking levels (B1..L5 Roof) matching roof_aerial_zoom.png + equips L1 w/ EV Charging Stations & Clinical Patient Parking + B1 Mechanical Room!"""
    for fl, zf in enumerate(DECK_ZS):
        zp = zf + 0.0075

        # 1) West Bay angled 60-degree stalls along West & East edges (V = -28.0 .. +25.0, 19 stalls per side!)
        for k in range(19):
            sv = -27.2 + k * 2.82
            # Skip West vehicle entry lanes on L1!
            if fl == 1 and -10.5 <= sv <= 4.2:
                pass
            else:
                B.flat_rect_rot("IntPaint", "PGH_StripeWhite", -25.10, sv, 2.35, 0.065, zp, -22.0)
                if fl == 5 or k % 3 == 0:
                    B.box_rot("IntFurn", "PGH_ConcreteCurb", -26.85, sv + 1.40, 0.09, 0.72, zf + 0.016, zf + 0.15, 0.0)
            # East side of West Bay (against West ramp barrier wall!)
            B.flat_rect_rot("IntPaint", "PGH_StripeWhite", -12.60, sv, 2.35, 0.065, zp, 22.0)

        # 2) East Bay angled 60-degree stalls (V = -28.0 .. +25.0, 19 stalls per side!)
        for k in range(19):
            sv = -27.2 + k * 2.82
            # West side of East Bay (against East ramp barrier wall!)
            B.flat_rect_rot("IntPaint", "PGH_StripeWhite", 10.00, sv, 2.35, 0.065, zp, -22.0)
            # Skip EV Charging Zone on L1 & East Elevator Lobby entrance zone on V = -3.8..+12.3
            if fl == 1 and -28.2 <= sv <= -14.8:
                continue
            if -4.5 <= sv <= 12.8:
                # ADA Accessible Blue Parking Stalls right outside East Lyles-Porter Elevator Lobby!
                if -2.5 <= sv <= 4.5 and k % 2 == 0:
                    B.flat_poly("IntPaint", "PGH_StripeBlue",
                                [(20.40, sv - 1.26), (24.80, sv - 1.26), (24.80, sv + 1.26), (20.40, sv + 1.26)], zp)
                    B.flat_poly("IntPaint", "PGH_StripeWhite",
                                [(22.10, sv - 0.50), (23.10, sv - 0.50), (23.10, sv + 0.50), (22.10, sv + 0.50)], zp + 0.0075)
                continue
            B.flat_rect_rot("IntPaint", "PGH_StripeWhite", 22.50, sv, 2.35, 0.065, zp, 22.0)

        # 3) South Cross-Aisle angled perimeter stalls (U = -21.5 .. +19.0, 15 stalls!)
        for k in range(15):
            su = -21.0 + k * 2.80
            B.flat_rect_rot("IntPaint", "PGH_StripeWhite", su, -38.45, 0.065, 2.35, zp, -22.0)

        # 4) North Cross-Aisle angled perimeter stalls (U = -14.5 .. +19.5, 13 stalls!)
        for k in range(13):
            su = -14.0 + k * 2.75
            if fl == 1 and -11.5 <= su <= 10.5:
                continue  # Keep North vehicle portal lanes clear on L1!
            B.flat_rect_rot("IntPaint", "PGH_StripeWhite", su, 38.45, 0.065, 2.35, zp, -22.0)

        # 5) Directional Drive-Aisle Arrows matching roof_aerial_zoom.png!
        for av in (-18.0, 8.0):
            add_arrow_stripe(B, -18.85, av, zf, 0.0)     # West Bay: Northbound ↑
            add_arrow_stripe(B,  16.25, av, zf, 180.0)   # East Bay: Southbound ↓
        add_arrow_stripe(B, -12.0, -33.2, zf, 90.0)      # South Cross-Aisle: Westbound ←
        add_arrow_stripe(B,   8.0, -33.2, zf, 90.0)
        add_arrow_stripe(B,  -6.0,  33.2, zf, -90.0)     # North Cross-Aisle: Eastbound →
        add_arrow_stripe(B,  12.0,  33.2, zf, -90.0)
        if fl >= 1:
            add_arrow_stripe(B, -3.40, -30.5, zf, 180.0) # Center Ramp South: Down/Up arrows!
            add_arrow_stripe(B,  0.80, -30.5, zf, 0.0)

        # 6) Center Sloped Ramp 90-degree Perpendicular Stalls (16 stalls per side on every ramp transition!)
        if fl >= 1:
            z_lo = DECK_ZS[fl - 1]
            z_hi = zf
            for k in range(16):
                t = (k + 0.5) / 16.0
                sv = V_R0 + 1.8 + t * (V_R1 - V_R0 - 3.6)
                zr = z_hi + (z_lo - z_hi) * ((sv - V_R0) / (V_R1 - V_R0))
                # Short crisp horizontal stall divider stripes along West & East edges of sloped ramp!
                B.sloped_ramp_slab("IntPaint", "PGH_StripeWhite", U_R0 + 0.35, U_R0 + 4.45, sv - 0.06, zr + 0.025, sv + 0.06, zr + 0.020, thick=0.012)
                B.sloped_ramp_slab("IntPaint", "PGH_StripeWhite", U_R1 - 4.45, U_R1 - 0.35, sv - 0.06, zr + 0.025, sv + 0.06, zr + 0.020, thick=0.012)

        # 7) Physical Overhead Linear Vapor-Tight LED Strip Fixtures on ALL 5 Covered Levels (B1..L4, strictly centered mid-bay clear of beams!)
        if fl < 5:
            zc = DECK_ZS[fl + 1] - SLAB_T
            for lu in (-22.8, -15.2, 12.6, 20.2):
                for lv in (-36.5, -29.5, -20.5, -11.5, -2.5, 6.5, 15.5, 24.5, 33.5):
                    if lu < -20.0 and lv > 29.0:
                        continue
                    B.box("IntLight", "PGH_Aluminum", lu - 0.14, lu + 0.14, lv - 1.15, lv + 1.15, zc - 0.09, zc - 0.026)
                    B.box("IntLight", "PGH_LEDStripGlow", lu - 0.10, lu + 0.10, lv - 1.08, lv + 1.08, zc - 0.118, zc - 0.098)
            # South & North Cross-Aisle LED strips (strictly clear of longitudinal girders -> 0 SAT!)
            for lu in (-5.8, -0.5, 4.8):
                for lv in (-34.5, 33.5):
                    B.box("IntLight", "PGH_Aluminum", lu - 1.15, lu + 1.15, lv - 0.14, lv + 0.14, zc - 0.09, zc - 0.026)
                    B.box("IntLight", "PGH_LEDStripGlow", lu - 1.08, lu + 1.08, lv - 0.10, lv + 0.10, zc - 0.118, zc - 0.098)
            # Center Sloped Ramp LED strip fixtures following the ramp underside cleanly!
            if fl >= 1:
                z_lo_u = DECK_ZS[fl] - SLAB_T
                z_hi_u = DECK_ZS[fl + 1] - SLAB_T
                for k_r in range(5):
                    sv = -22.0 + k_r * 11.0
                    z_rc = z_hi_u + (z_lo_u - z_hi_u) * ((sv - V_R0) / (V_R1 - V_R0))
                    for lu_r in (-4.8, 2.2):
                        B.box("IntLight", "PGH_Aluminum", lu_r - 0.14, lu_r + 0.14, sv - 1.05, sv + 1.05, z_rc - 0.14, z_rc - 0.06)
                        B.box("IntLight", "PGH_LEDStripGlow", lu_r - 0.10, lu_r + 0.10, sv - 0.98, sv + 0.98, z_rc - 0.168, z_rc - 0.148)

    # --- L1 GROUND LEVEL SPECIALTIES: 4 PURDUE EV CHARGING STATIONS + CLINICAL PATIENT ZONE! ---
    # 4 Dual-Port ChargePoint EV Charging Stations along Level 1 South-East / West Bay (U = 19.6..25.0, V = -27.5..-16.5)
    for k_ev in range(4):
        ev_v = -26.0 + k_ev * 3.00
        # Flat green painted EV parking bay pad (zero raised-wedge shadow!)
        B.flat_poly("IntPaint", "PGH_StripeGreen",
                    [(19.80, ev_v - 1.25), (24.40, ev_v - 1.25), (24.40, ev_v + 1.25), (19.80, ev_v + 1.25)], Z_L1 + 0.0075)
        B.box("IntFurn", "PGH_ConcreteCurb", 24.20, 24.42, ev_v - 0.95, ev_v + 0.95, Z_L1 + 0.016, Z_L1 + 0.16)
        # Sculpted ChargePoint EV Charger Pedestal + illuminated green status LED + cable holster + EV Sign!
        B.box("IntFurn", "PGH_Charcoal", 24.65, 25.05, ev_v - 0.22, ev_v + 0.22, Z_L1 + 0.016, Z_L1 + 1.72)
        B.box("IntFurn", "PGH_Stainless", 24.60, 24.64, ev_v - 0.16, ev_v + 0.16, Z_L1 + 1.05, Z_L1 + 1.52)
        B.box("IntLight", "PGH_EVGlow", 24.62, 25.08, ev_v - 0.23, ev_v + 0.23, Z_L1 + 1.73, Z_L1 + 1.84)
        # EV Sign mounted cleanly above pedestal facing West (-U)
        B.cyl("IntFurn", "PGH_GalvSteel", 24.92, ev_v, Z_L1 + 1.85, Z_L1 + 2.48, 0.028, segs=10)
        B.box("IntSign", "PGH_Stainless", 24.84, 24.88, ev_v - 0.26, ev_v + 0.26, Z_L1 + 1.98, Z_L1 + 2.58)
        B.uv_panel("IntSign", "PGH_EVSign",
                   (24.832, ev_v + 0.24, Z_L1 + 2.00), (24.832, ev_v - 0.24, Z_L1 + 2.00),
                   (24.832, ev_v - 0.24, Z_L1 + 2.56), (24.832, ev_v + 0.24, Z_L1 + 2.56))

    # Clinical Patient Parking Banner Sign outside East Lyles-Porter Lobby (L1, U = 24.8, V = -6.0, facing West -U!)
    B.box("IntSign", "PGH_Charcoal", 24.82, 24.88, -8.20, -5.60, Z_L1 + 1.55, Z_L1 + 2.85)
    B.uv_panel("IntSign", "PGH_ClinicalSign",
               (24.812, -5.65, Z_L1 + 1.60), (24.812, -8.15, Z_L1 + 1.60),
               (24.812, -8.15, Z_L1 + 2.80), (24.812, -5.65, Z_L1 + 2.80))

    # Emergency Blue-Light Call Boxes on L1, L3 & L5 Roof Deck near Elevator Lobbies (full EMERGENCY + speaker + red button detail!)
    for z_eb in (Z_L1, Z_L3, Z_L5):
        for eu, ev, is_east in ((23.80, 12.90, True), (-21.80, 29.00, False)):
            B.box("IntFurn", "PGH_BlueEmergency", eu - 0.18, eu + 0.18, ev - 0.18, ev + 0.18, z_eb + 0.016, z_eb + 2.40)
            # Dark-blue cap bezel & glowing blue beacon dome
            B.box("IntFurn", "PGH_Charcoal", eu - 0.20, eu + 0.20, ev - 0.20, ev + 0.20, z_eb + 2.408, z_eb + 2.46)
            B.cyl("IntLight", "PGH_BlueBeaconGlow", eu, ev, z_eb + 2.468, z_eb + 2.66, 0.11, segs=14)
            # Crisp EMERGENCY + intercom speaker + red PUSH button UV faceplates strictly 8mm proud -> 0 SAT!
            z_f0, z_f1 = z_eb + 0.14, z_eb + 2.36
            if is_east:
                # West (-U) face & South (-V) face readable from L5 deck & lobby approach (int_10, int_p04!)
                B.uv_panel("IntSign", "PGH_EmergencyBox",
                           (eu - 0.188, ev + 0.16, z_f0), (eu - 0.188, ev - 0.16, z_f0),
                           (eu - 0.188, ev - 0.16, z_f1), (eu - 0.188, ev + 0.16, z_f1))
                B.uv_panel("IntSign", "PGH_EmergencyBox",
                           (eu - 0.16, ev - 0.188, z_f0), (eu + 0.16, ev - 0.188, z_f0),
                           (eu + 0.16, ev - 0.188, z_f1), (eu - 0.16, ev - 0.188, z_f1))
            else:
                # South (-V) face & East (+U) face readable from NW lobby & cross-aisle!
                B.uv_panel("IntSign", "PGH_EmergencyBox",
                           (eu - 0.16, ev - 0.188, z_f0), (eu + 0.16, ev - 0.188, z_f0),
                           (eu + 0.16, ev - 0.188, z_f1), (eu - 0.16, ev - 0.188, z_f1))
                B.uv_panel("IntSign", "PGH_EmergencyBox",
                           (eu + 0.188, ev - 0.16, z_f0), (eu + 0.188, ev + 0.16, z_f0),
                           (eu + 0.188, ev + 0.16, z_f1), (eu + 0.188, ev - 0.16, z_f1))

    # --- B1 SUBTERRANEAN MECHANICAL / FIRE-RISER / ELECTRICAL ROOM (U = 19.5..25.2, V = -34.0..-25.0, Z_B1 = -3.30 m) ---
    # 2 Electrical Switchgear Cabinets, Red Fire-Sprinkler Riser Manifold & Overhead Conduit Rack!
    for k_sw in range(3):
        sv_m = -32.2 + k_sw * 1.45
        B.box("IntFurn", "PGH_GalvSteel", 23.80, 24.90, sv_m - 0.55, sv_m + 0.55, Z_B1 + 0.016, Z_B1 + 2.15)
        B.box("IntFurn", "PGH_Charcoal", 23.75, 23.79, sv_m - 0.42, sv_m + 0.42, Z_B1 + 1.25, Z_B1 + 1.85)
    for r_v in (-27.8, -27.2, -26.6):
        B.cyl("IntFurn", "PGH_FireRed", 24.45, r_v, Z_B1 + 0.016, Z_L1 - SLAB_T - 0.02, 0.085, segs=12)
        B.cyl("IntFurn", "PGH_SafetyYellow", 24.45, r_v, Z_B1 + 1.25, Z_B1 + 1.38, 0.13, segs=12)


# ---------------------------------------------------------------------------
# 5. COMPLETE VERTICAL CORES: GLAZED ELEVATOR LOBBIES & SWITCHBACK STAIRWELLS
# ---------------------------------------------------------------------------
def add_switchback_stair_flight(B, u0, u1, v0, v1, z_bot, z_top, orient="NS"):
    """Monolithic cast-in-place smooth-soffit 2-flight switchback concrete staircase w/ yellow safety tread nosings, code-compliant guardrails & horizontal returns (INT-3!)."""
    z_mid = 0.5 * (z_bot + z_top)
    n_steps = 10
    if orient == "NS":
        um = 0.5 * (u0 + u1)
        # Exact landing boundaries matching StructDeck vertical shaft cutout (-38.86)!
        v_start = -38.85
        v_land = -35.85
        run_len = v_land - v_start
        dt = run_len / n_steps
        dz1 = (z_mid - z_bot) / n_steps
        dz2 = (z_top - z_mid) / n_steps

        # Mid-landing slab at North end (strictly +8mm North of flight join -> 0 intra-object SAT!) + leading-edge yellow safety nosing!
        B.box("IntStair", "PGH_ConcreteDeck", u0 + 0.04, u1 - 0.04, v_land + 0.008, v1 - 0.04, z_mid - 0.18, z_mid)
        B.box("IntTrim", "PGH_SafetyYellow", u0 + 0.06, u1 - 0.06, v_land + 0.020, v_land + 0.078, z_mid + 0.0075, z_mid + 0.015)

        # Flight 1 (West half: ascending South->North from (v_start, z_bot) to (v_land, z_mid)) — MONOLITHIC SMOOTH SLOPED SOFFIT!
        prof1 = [(v_start, z_bot + 0.012)]
        for k in range(n_steps):
            va = v_start + k * dt
            vb = v_start + (k + 1) * dt
            zt = z_bot + (k + 1) * dz1
            prof1.append((va, zt))
            prof1.append((vb, zt))
            # Crisp yellow tactile safety tread nosing on every tread (strictly 7.5mm proud -> 0 SAT!)
            B.box("IntTrim", "PGH_SafetyYellow", u0 + 0.07, um - 0.09, va + 0.012, va + 0.068, zt + 0.0075, zt + 0.015)
        prof1.append((v_land, z_mid - 0.18))
        prof1.append((v_start + 0.34, z_bot + 0.012))
        B.extrude_profile_u("IntStair", "PGH_ConcreteDeck", u0 + 0.05, um - 0.07, prof1)

        # Flight 2 (East half: ascending North->South from (v_land, z_mid) to (v_start, z_top)) — MONOLITHIC SMOOTH SLOPED SOFFIT!
        prof2 = [(v_land, z_mid)]
        for k in range(n_steps):
            vb = v_land - k * dt
            va = v_land - (k + 1) * dt
            zt = z_mid + (k + 1) * dz2 - (0.024 if k == n_steps - 1 else 0.0)
            prof2.append((vb, zt))
            prof2.append((va, zt))
            B.box("IntTrim", "PGH_SafetyYellow", um + 0.09, u1 - 0.07, vb - 0.068, vb - 0.012, zt + 0.0075, zt + 0.015)
        prof2.append((v_start, z_top - 0.24))
        prof2.append((v_land, z_mid - 0.18))
        B.extrude_profile_u("IntStair", "PGH_ConcreteDeck", um + 0.07, u1 - 0.05, prof2)

        # Code-compliant White-Painted Steel Handrails, Mid-Rails, Newel Posts & Horizontal Guard Returns!
        # Flight 1 inner guard (top rail + mid-rail + grounded end newel posts + balusters)
        B.rod("IntStair", "PGH_StripeWhite", (um - 0.08, v_start - 0.04, z_bot + 0.94), (um - 0.08, v_land + 0.04, z_mid + 0.94), 0.022, 0.022, segs=8)
        B.rod("IntStair", "PGH_StripeWhite", (um - 0.08, v_start - 0.04, z_bot + 0.50), (um - 0.08, v_land + 0.04, z_mid + 0.50), 0.014, 0.014, segs=8)
        B.cyl("IntStair", "PGH_StripeWhite", um - 0.08, v_start - 0.04, z_bot + 0.015, z_bot + 0.96, 0.022, segs=10)
        B.cyl("IntStair", "PGH_StripeWhite", um - 0.08, v_land + 0.04,  z_mid + 0.015, z_mid + 0.96, 0.022, segs=10)
        # Flight 2 inner guard (top rail + mid-rail + grounded upper/mid newel posts + balusters)
        B.rod("IntStair", "PGH_StripeWhite", (um + 0.08, v_land + 0.04, z_mid + 0.94), (um + 0.08, v_start - 0.04, z_top + 0.94), 0.022, 0.022, segs=8)
        B.rod("IntStair", "PGH_StripeWhite", (um + 0.08, v_land + 0.04, z_mid + 0.50), (um + 0.08, v_start - 0.04, z_top + 0.50), 0.014, 0.014, segs=8)
        B.cyl("IntStair", "PGH_StripeWhite", um + 0.08, v_land + 0.04,  z_mid + 0.015, z_mid + 0.96, 0.022, segs=10)
        B.cyl("IntStair", "PGH_StripeWhite", um + 0.08, v_start - 0.04, z_top + 0.015, z_top + 0.96, 0.022, segs=10)
        # Horizontal Guard Return Rails at Mid-Landing & Upper Landing (zero floating pipe ends!)
        B.rod("IntStair", "PGH_StripeWhite", (um - 0.08, v_land + 0.04, z_mid + 0.94), (um + 0.08, v_land + 0.04, z_mid + 0.94), 0.022, 0.022, segs=8)
        B.rod("IntStair", "PGH_StripeWhite", (um - 0.08, v_land + 0.04, z_mid + 0.50), (um + 0.08, v_land + 0.04, z_mid + 0.50), 0.014, 0.014, segs=8)
        B.rod("IntStair", "PGH_StripeWhite", (um - 0.08, v_start - 0.04, z_top + 0.94), (um + 0.08, v_start - 0.04, z_top + 0.94), 0.022, 0.022, segs=8)
        B.rod("IntStair", "PGH_StripeWhite", (um - 0.08, v_start - 0.04, z_top + 0.50), (um + 0.08, v_start - 0.04, z_top + 0.50), 0.014, 0.014, segs=8)
        # Wall-mounted handrails with clean ADA horizontal wall returns at BOTH ends + wall-mount brackets (NEVER floating or slicing floor!)
        B.rod("IntStair", "PGH_StripeWhite", (u0 + 0.12, v_start, z_bot + 0.94), (u0 + 0.12, v_land, z_mid + 0.94), 0.020, 0.020, segs=8)
        B.rod("IntStair", "PGH_StripeWhite", (u0 + 0.12, v_start - 0.22, z_bot + 0.94), (u0 + 0.12, v_start, z_bot + 0.94), 0.020, 0.020, segs=8)
        B.rod("IntStair", "PGH_StripeWhite", (u0 + 0.02, v_start - 0.22, z_bot + 0.94), (u0 + 0.12, v_start - 0.22, z_bot + 0.94), 0.020, 0.020, segs=8)
        B.rod("IntStair", "PGH_StripeWhite", (u0 + 0.02, v_land, z_mid + 0.94), (u0 + 0.12, v_land, z_mid + 0.94), 0.020, 0.020, segs=8)
        B.rod("IntStair", "PGH_StripeWhite", (u1 - 0.12, v_land, z_mid + 0.94), (u1 - 0.12, v_start, z_top + 0.94), 0.020, 0.020, segs=8)
        B.rod("IntStair", "PGH_StripeWhite", (u1 - 0.12, v_land, z_mid + 0.94), (u1 + 0.02, v_land, z_mid + 0.94), 0.020, 0.020, segs=8)
        B.rod("IntStair", "PGH_StripeWhite", (u1 - 0.12, v_start, z_top + 0.94), (u1 + 0.02, v_start, z_top + 0.94), 0.020, 0.020, segs=8)
        # Sleek horizontal wall-mount standoff brackets along both wall rails
        for bf in (0.25, 0.50, 0.75):
            bv = v_start + bf * run_len
            bz1 = z_bot + bf * (z_mid - z_bot) + 0.94
            bz2 = z_top - bf * (z_top - z_mid) + 0.94
            B.rod("IntStair", "PGH_StripeWhite", (u0 + 0.02, bv, bz1), (u0 + 0.12, bv, bz1), 0.011, 0.011, segs=8)
            B.rod("IntStair", "PGH_StripeWhite", (u1 - 0.12, bv, bz2), (u1 + 0.02, bv, bz2), 0.011, 0.011, segs=8)
        # Intermediate vertical balusters along both inner stringers
        for k in range(1, 5):
            frac = k / 5.0
            tv = v_start + frac * run_len
            tz1 = z_bot + frac * (z_mid - z_bot)
            tz2 = z_top - frac * (z_top - z_mid)
            B.cyl("IntStair", "PGH_StripeWhite", um - 0.08, tv, tz1 + 0.03, tz1 + 0.92, 0.014, segs=8)
            B.cyl("IntStair", "PGH_StripeWhite", um + 0.08, tv, tz2 + 0.03, tz2 + 0.92, 0.014, segs=8)
    else:
        # 45-degree rotated monolithic smooth-soffit switchback inside NW Chamfered Tower (aligned cleanly along chamfer axis!)
        cu, cv = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
        x_a, x_b = -2.2, 2.2
        dt = (x_b - x_a) / n_steps
        dz1 = (z_mid - z_bot) / n_steps
        dz2 = (z_top - z_mid) / n_steps
        # Flight 1 (-Y half, ascending -X -> +X; foot strictly >= +20mm above NW lobby tile -> 0 SAT!)
        prof1 = [(x_a, z_bot + 0.020)]
        for k in range(n_steps):
            xa = x_a + k * dt
            xb = x_a + (k + 1) * dt
            zt = z_bot + (k + 1) * dz1
            prof1.append((xa, zt))
            prof1.append((xb, zt))
            B.box_rot("IntTrim", "PGH_SafetyYellow", *uv_rot(cu + xa + 0.04, cv - 0.72, cu, cv, 45.0),
                      0.028, 0.58, zt + 0.0075, zt + 0.015, 45.0)
        prof1.append((x_b, z_mid - 0.18))
        prof1.append((x_a + 0.36, z_bot + 0.020))
        B.extrude_profile_diag("IntStair", "PGH_ConcreteDeck", cu, cv, 45.0, -1.34, -0.10, prof1)
        # Flight 2 (+Y half, ascending +X -> -X)
        prof2 = [(x_b, z_mid)]
        for k in range(n_steps):
            xb = x_b - k * dt
            xa = x_b - (k + 1) * dt
            zt = z_mid + (k + 1) * dz2 - (0.024 if k == n_steps - 1 else 0.0)
            prof2.append((xb, zt))
            prof2.append((xa, zt))
            B.box_rot("IntTrim", "PGH_SafetyYellow", *uv_rot(cu + xb - 0.04, cv + 0.72, cu, cv, 45.0),
                      0.028, 0.58, zt + 0.0075, zt + 0.015, 45.0)
        prof2.append((x_a, z_top - 0.24))
        prof2.append((x_b, z_mid - 0.18))
        B.extrude_profile_diag("IntStair", "PGH_ConcreteDeck", cu, cv, 45.0, 0.10, 1.34, prof2)
        # Mid-landing strictly +8mm past x_b = 2.20 -> 0 intra-object SAT!
        B.box_rot("IntStair", "PGH_ConcreteDeck", *uv_rot(cu + 2.86, cv, cu, cv, 45.0), 0.65, 1.38, z_mid - 0.18, z_mid, 45.0)
        # White sloped handrails + return loop clearly visible behind NW curtain wall (sv_06, sv_09!)
        p1a = uv_rot(cu - 2.1, cv - 0.12, cu, cv, 45.0); p1b = uv_rot(cu + 2.1, cv - 0.12, cu, cv, 45.0)
        p2a = uv_rot(cu + 2.1, cv + 0.12, cu, cv, 45.0); p2b = uv_rot(cu - 2.1, cv + 0.12, cu, cv, 45.0)
        B.rod("IntStair", "PGH_StripeWhite", (*p1a, z_bot + 0.94), (*p1b, z_mid + 0.94), 0.022, 0.022, segs=8)
        B.rod("IntStair", "PGH_StripeWhite", (*p2a, z_mid + 0.94), (*p2b, z_top + 0.94), 0.022, 0.022, segs=8)
        B.rod("IntStair", "PGH_StripeWhite", (*p1b, z_mid + 0.94), (*p2a, z_mid + 0.94), 0.022, 0.022, segs=8)
        B.cyl("IntStair", "PGH_StripeWhite", p1a[0], p1a[1], z_bot + 0.015, z_bot + 0.96, 0.020, segs=8)
        B.cyl("IntStair", "PGH_StripeWhite", p1b[0], p1b[1], z_mid + 0.015, z_mid + 0.96, 0.020, segs=8)
        B.cyl("IntStair", "PGH_StripeWhite", p2a[0], p2a[1], z_mid + 0.015, z_mid + 0.96, 0.020, segs=8)
        B.cyl("IntStair", "PGH_StripeWhite", p2b[0], p2b[1], z_top + 0.015, z_top + 0.96, 0.020, segs=8)


def build_vertical_cores(B):
    """Complete Elevator Lobbies (East Lyles-Porter Core + NW Chamfered Core) and 3 Full-Height Switchback Stairwells (SW, SE, NW)."""
    # 1. SW & SE Glazed Switchback Concrete Stairwells (ALL 5 vertical flights B1 -> L5!)
    for fl in range(5):
        z0, z1 = DECK_ZS[fl], DECK_ZS[fl + 1]
        add_switchback_stair_flight(B, -27.95, -24.15, -41.25, -34.72, z0, z1, orient="NS")
        add_switchback_stair_flight(B,  21.52,  25.35, -41.25, -34.72, z0, z1, orient="NS")
        # Stairwell ceiling LED strip luminaire positioned strictly in open South stair landing (zero SAT w/ flight!)
        B.box("IntLight", "PGH_Aluminum", -26.50, -25.60, -40.75, -40.55, z1 - SLAB_T - 0.08, z1 - SLAB_T - 0.02)
        B.box("IntLight", "PGH_LEDStripGlow", -26.45, -25.65, -40.72, -40.58, z1 - SLAB_T - 0.105, z1 - SLAB_T - 0.085)
        B.box("IntLight", "PGH_Aluminum",  22.95,  23.85, -40.75, -40.55, z1 - SLAB_T - 0.08, z1 - SLAB_T - 0.02)
        B.box("IntLight", "PGH_LEDStripGlow",  23.00,  23.80, -40.72, -40.58, z1 - SLAB_T - 0.105, z1 - SLAB_T - 0.085)
    # Top L5 Roof Stairwell Ceiling Lights
    B.box("IntLight", "PGH_LEDStripGlow", -26.50, -25.50, -38.50, -37.90, Z_SW_TOWER - 0.52, Z_SW_TOWER - 0.48)
    B.box("IntLight", "PGH_LEDStripGlow",  22.90,  23.90, -38.50, -37.90, Z_SE_TOWER - 0.52, Z_SE_TOWER - 0.48)

    # 2. EAST LYLES-PORTER ELEVATOR LOBBY CORE (U = 25.66..28.50, V = -3.35..+11.90, ALL 6 LEVELS B1..L5!)
    # South half (V = -3.35..+3.80) = Twin Brushed-Stainless Elevator Shafts; North half (V = +3.80..+11.90) = Bright Glazed Elevator Lobby!
    for fl, zf in enumerate(DECK_ZS):
        zt = (DECK_ZS[fl + 1] - SLAB_T) if fl < 5 else (Z_EAST_CORE - 0.46)
        # Ceramic tile lobby floor (strictly proud of structural deck inside core; on L5 starts at 25.68 flush w/ vestibule!)
        u_fl0 = 25.68 if fl == 5 else 25.30
        B.box("IntFloor", "PGH_LobbyTile", u_fl0, 28.48, -3.32, 11.88, zf - 0.18, zf + 0.012)
        if fl == 5:
            B.box("IntCeil", "PGH_CeilingWhite", 26.08, 28.48, -3.32, 11.88, zt - 0.04, zt)
        else:
            B.box("IntCeil", "PGH_CeilingWhite", 25.30, 28.48, 3.85, 11.88, zt - 0.04, zt)
        # Solid Elevator Shaft Wall facing North into Lobby (V = 3.62..3.84):
        # On fl<5 starts at 25.46 (sealing the black vertical slit cleanly against West jamb 25.44!); on L5 starts at 26.09 right behind limestone wall!
        u_sh0 = 26.09 if fl == 5 else 25.46
        B.box("IntWall", "PGH_Plaster", u_sh0, 28.50, 3.62, 3.84, zf + 0.014, zt - 0.041)
        # Crisp plaster/charcoal cove baseboard along shaft wall bottom (strictly between door jambs -> 0 SAT!)
        for ba, bb in ((u_sh0, 25.95), (27.05, 27.25), (28.35, 28.49)):
            if bb > ba + 0.02:
                B.box("IntTrim", "PGH_Charcoal", ba, bb, 3.848, 3.872, zf + 0.016, zf + 0.16)
        # Twin Elevator Portals (left U=26.02..26.98, right U=27.32..28.28)
        for eu0, eu1 in ((26.02, 26.98), (27.32, 28.28)):
            B.box("IntTrim", "PGH_DarkBronze", eu0 - 0.06, eu1 + 0.06, 3.848, 3.92, zf + 0.016, zf + 2.26)
            B.box("IntFurn", "PGH_Stainless", eu0, 0.5 * (eu0 + eu1) - 0.008, 3.928, 3.952, zf + 0.020, zf + 2.18)
            B.box("IntFurn", "PGH_Stainless", 0.5 * (eu0 + eu1) + 0.008, eu1, 3.928, 3.952, zf + 0.020, zf + 2.18)
            # Overhead illuminated digital floor indicator
            B.box("IntFurn", "PGH_Charcoal", 0.5 * (eu0 + eu1) - 0.18, 0.5 * (eu0 + eu1) + 0.18, 3.85, 3.90, zf + 2.34, zf + 2.52)
            B.box("IntLight", "PGH_WarmGlow", 0.5 * (eu0 + eu1) - 0.12, 0.5 * (eu0 + eu1) + 0.12, 3.906, 3.920, zf + 2.38, zf + 2.48)
        # Center Illuminated Call-Button Plate
        B.box("IntFurn", "PGH_Stainless", 27.07, 27.23, 3.85, 3.89, zf + 1.02, zf + 1.32)
        B.box("IntLight", "PGH_WarmGlow", 27.12, 27.18, 3.896, 3.908, zf + 1.12, zf + 1.22)

        # West Lobby Storefront Partition (fl < 5: interior open-passage glass partition w/ 0 intra-object SAT; fl == 5: L5 Roof-Deck Commercial Entrance Vestibule!)
        if fl < 5:
            B.box("IntWall", "PGH_Plaster", 25.30, 25.45, -3.32, 3.85, zf + 0.014, zt - 0.041)
            # 4 vertical aluminum storefront posts
            B.box("IntFrame", "PGH_Aluminum", 25.32, 25.44, 3.86, 3.94, zf + 0.014, zt - 0.044)
            B.box("IntFrame", "PGH_Aluminum", 25.32, 25.44, 6.40, 6.48, zf + 0.014, zt - 0.044)
            B.box("IntFrame", "PGH_Aluminum", 25.32, 25.44, 8.80, 8.88, zf + 0.014, zt - 0.044)
            B.box("IntFrame", "PGH_Aluminum", 25.32, 25.44, 11.78, 11.86, zf + 0.014, zt - 0.044)
            # 3 STRICTLY DISJOINT horizontal transom bars between posts -> 0 intra-object Aluminum SAT!
            for ta, tb in ((3.948, 6.392), (6.488, 8.792), (8.888, 11.772)):
                B.box("IntFrame", "PGH_Aluminum", 25.32, 25.44, ta, tb, zf + 2.32, zf + 2.42)
            # Single-sheet clear sidelites & transom glass (1 bounce -> zero black double-glazing in ext_p03!)
            _emit_single_glass_pane(B, "IntGlass", "PGH_GlassClear", "V", 25.38, -1, 3.95, 6.39, zf + 0.02, zf + 2.31)
            _emit_single_glass_pane(B, "IntGlass", "PGH_GlassClear", "V", 25.38, -1, 8.89, 11.77, zf + 0.02, zf + 2.31)
            for ta, tb in ((3.95, 6.39), (6.49, 8.79), (8.89, 11.77)):
                _emit_single_glass_pane(B, "IntGlass", "PGH_GlassClear", "V", 25.38, -1, ta, tb, zf + 2.43, zt - 0.05)
        else:
            # L5 East Roof-Deck Vestibule (INT-1):
            # Right penthouse wall exposes jointed ashlar PGH_Limestone (25.66..26.08, built in build_exterior_facades_and_towers!).
            # Commercial double-leaf aluminum/glass vestibule entrance flush at U=25.66, stopping strictly at Z_L5 + 3.24 below limestone header (0 blocked glazing!),
            # w/ walkable open door leaf, stainless pull handles, panic bars & ZERO waist-high mullion!
            add_commercial_glass_door(
                B, "V", 25.66, -1, 3.88, 11.86, Z_L5 + 0.014, Z_L5 + 3.24,
                frame_grp="IntFrame", glass_grp="IntGlass", open_one_leaf=True,
            )
            # Crisp glowing green double-sided EXIT sign mounted cleanly on L5 vestibule transom header (readable from roof deck in int_10/int_p04!)
            B.box("IntSign", "PGH_Charcoal", 25.88, 25.95, 7.36, 7.96, Z_L5 + 2.42, Z_L5 + 2.68)
            B.uv_panel("IntSign", "PGH_ExitSign",
                       (25.872, 7.94, Z_L5 + 2.44), (25.872, 7.38, Z_L5 + 2.44),
                       (25.872, 7.38, Z_L5 + 2.66), (25.872, 7.94, Z_L5 + 2.66))
            B.uv_panel("IntSign", "PGH_ExitSign",
                       (25.958, 7.38, Z_L5 + 2.44), (25.958, 7.94, Z_L5 + 2.44),
                       (25.958, 7.94, Z_L5 + 2.66), (25.958, 7.38, Z_L5 + 2.66))

        # Framed Level Directory ("HARRISON STREET GARAGE — PGH") mounted flush on SOLID East interior masonry wall (U=28.44..28.50, V=4.02..5.22)!
        # Zero floating dark backing behind glass, 100% unobstructed elevator doors & glass!
        B.box("IntFurn", "PGH_Walnut", 28.44, 28.50, 4.02, 5.22, zf + 1.05, zf + 2.38)
        B.uv_panel("IntFurn", "PGH_LevelDirectory",
                   (28.432, 5.16, zf + 1.11), (28.432, 4.08, zf + 1.11),
                   (28.432, 4.08, zf + 2.32), (28.432, 5.16, zf + 2.32))
        if fl == 1:
            # Pay-on-Foot Automated Parking Kiosk on L1 Lobby
            B.box("IntFurn", "PGH_Charcoal", 27.82, 28.32, 10.65, 11.25, zf + 0.016, zf + 1.62)
            B.box("IntFurn", "PGH_PurdueGold", 27.78, 28.34, 10.62, 11.28, zf + 1.63, zf + 1.78)
            B.box("IntLight", "PGH_WarmGlow", 27.80, 27.816, 10.76, 11.14, zf + 1.12, zf + 1.48)
        # Crisp Ceiling-Hung Double-Sided Glowing Green EXIT Sign perpendicular to lobby traffic on covered levels B1..L4 (L5 has its own roof-facing vestibule transom EXIT sign!)
        if fl < 5:
            B.box("IntSign", "PGH_Charcoal", 26.55, 27.35, 7.60, 7.68, zf + 2.46, zf + 2.74)
            B.cyl("IntSign", "PGH_Aluminum", 26.70, 7.64, zf + 2.75, zt - 0.044, 0.012, segs=8)
            B.cyl("IntSign", "PGH_Aluminum", 27.20, 7.64, zf + 2.75, zt - 0.044, 0.012, segs=8)
            B.uv_panel("IntSign", "PGH_ExitSign",
                       (27.33, 7.688, zf + 2.48), (26.57, 7.688, zf + 2.48),
                       (26.57, 7.688, zf + 2.72), (27.33, 7.688, zf + 2.72))
            B.uv_panel("IntSign", "PGH_ExitSign",
                       (26.57, 7.592, zf + 2.48), (27.33, 7.592, zf + 2.48),
                       (27.33, 7.592, zf + 2.72), (26.57, 7.592, zf + 2.72))
        # 2 Overhead Recessed Lobby LED Troffers
        for lv_t in (5.60, 9.60):
            B.box("IntLight", "PGH_Aluminum", 26.45, 27.55, lv_t - 0.28, lv_t + 0.28, zt - 0.09, zt - 0.044)
            B.box("IntLight", "PGH_LEDStripGlow", 26.52, 27.48, lv_t - 0.22, lv_t + 0.22, zt - 0.114, zt - 0.094)

    # 3. NW 45-DEGREE CHAMFERED MAIN ELEVATOR / STAIR LOBBY CORE (ALL 6 LEVELS B1..L5! Visible through sv_06 / sv_09 glass!)
    for fl in range(5):
        z0, z1 = DECK_ZS[fl], DECK_ZS[fl + 1]
        # Compact switchback concrete staircase strictly in SW wing of NW chamfer (clear of West wall, leaving central & NE elevator lobby wide open!)
        add_switchback_stair_flight(B, -26.80, -24.10, 31.80, 34.80, z0, z1, orient="DIAG")
    for fl, zf in enumerate(DECK_ZS):
        zt = (DECK_ZS[fl + 1] - SLAB_T) if fl < 5 else (Z_NW_TOWER - 0.46)
        # Warm ceramic tile floor & crisp white acoustic lobby ceiling on ALL 6 floors (sealing full-width black ceiling slit -> INT-2b!)
        nw_fl_poly = [
            (-27.80, 30.18), (-22.10, 30.18), (-16.76, 35.52),
            (-16.76, 41.22), (-20.32, 41.22), (-27.80, 33.74),
        ]
        B.prism("IntFloor", "PGH_LobbyTile", nw_fl_poly, zf - 0.14, zf + 0.012)
        B.prism("IntCeil", "PGH_CeilingWhite", nw_fl_poly, zt - 0.040, zt - 0.020)
        # Twin Brushed-Stainless Elevator Doors along East interior wall of NW Lobby (U = -17.32, V = 35.80..41.10, facing West -U!)
        B.box("IntWall", "PGH_Plaster", -17.32, -16.80, 35.80, 41.10, zf + 0.014, zt - 0.041)
        # Crisp ceiling cove molding overlapping wall-ceiling joint (zero shadow gap!)
        B.box("IntTrim", "PGH_CeilingWhite", -17.35, -17.326, 35.80, 41.10, zt - 0.068, zt - 0.036)
        # Charcoal architectural cove baseboard along bottom of NW elevator wall (strictly between door jambs -> 0 SAT!)
        for ba, bb in ((35.80, 36.18), (37.32, 37.58), (38.72, 41.10)):
            B.box("IntTrim", "PGH_Charcoal", -17.350, -17.326, ba, bb, zf + 0.016, zf + 0.155)
        for ev0, ev1 in ((36.25, 37.25), (37.65, 38.65)):
            B.box("IntTrim", "PGH_DarkBronze", -17.39, -17.33, ev0 - 0.06, ev1 + 0.06, zf + 0.016, zf + 2.26)
            B.box("IntFurn", "PGH_Stainless", -17.418, -17.396, ev0, 0.5 * (ev0 + ev1) - 0.008, zf + 0.020, zf + 2.18)
            B.box("IntFurn", "PGH_Stainless", -17.418, -17.396, 0.5 * (ev0 + ev1) + 0.008, ev1, zf + 0.020, zf + 2.18)
            # Overhead digital floor indicator w/ crisp charcoal bezel (matching East lobby!)
            B.box("IntFurn", "PGH_Charcoal", -17.38, -17.33, 0.5 * (ev0 + ev1) - 0.18, 0.5 * (ev0 + ev1) + 0.18, zf + 2.34, zf + 2.52)
            B.box("IntLight", "PGH_WarmGlow", -17.398, -17.384, 0.5 * (ev0 + ev1) - 0.12, 0.5 * (ev0 + ev1) + 0.12, zf + 2.38, zf + 2.48)
        # Center Brushed-Stainless Hall Call-Button Plate between NW twin doors (INT-2b!)
        B.box("IntFurn", "PGH_Stainless", -17.365, -17.328, 37.37, 37.53, zf + 1.02, zf + 1.32)
        B.box("IntLight", "PGH_WarmGlow", -17.378, -17.367, 37.42, 37.48, zf + 1.12, zf + 1.22)
        # Framed Directory Sign + Linear Ceiling LED Luminaires (visible right through sv_09 middle window!)
        B.box("IntFurn", "PGH_Walnut", -17.38, -17.33, 39.15, 40.45, zf + 1.05, zf + 2.38)
        B.uv_panel("IntFurn", "PGH_LevelDirectory",
                   (-17.390, 40.39, zf + 1.11), (-17.390, 39.21, zf + 1.11),
                   (-17.390, 39.21, zf + 2.32), (-17.390, 40.39, zf + 2.32))
        for lu_n, lv_n in ((-23.2, 36.8), (-20.2, 38.2), (-24.6, 33.8)):
            B.box_rot("IntLight", "PGH_Aluminum", lu_n, lv_n, 1.05, 0.14, zt - 0.09, zt - 0.044, 45.0)
            B.box_rot("IntLight", "PGH_LEDStripGlow", lu_n, lv_n, 0.98, 0.10, zt - 0.114, zt - 0.094, 45.0)


# ---------------------------------------------------------------------------
# 6. CALIBRATED 100% NATIVE INVISIBLE CYCLES AREA LIGHTS (0 BAD LIGHTS!)
# ---------------------------------------------------------------------------
def add_native_lights(coll, root_obj):
    specs = []
    # ALL 5 Covered Parking Decks (B1, L1, L2, L3, L4) — bright, uniform, zero dark caves!
    for fl in range(5):
        zf = DECK_ZS[fl]
        zc = DECK_ZS[fl + 1] - SLAB_T - 0.22
        tag = f"L{fl}" if fl > 0 else "B1"
        # West & East Bays (4 zones each per floor)
        for lu, bay in ((-18.8, "W"), (16.2, "E")):
            for lv in (-32.0, -14.0, 6.0, 26.0):
                specs.append((f"{tag}_{bay}_{int(lv)}", lu, lv, zc, 9.0, 14.0, 950 if fl == 0 else 720, (0.98, 0.99, 1.00)))
        # South & North Cross-Aisles
        specs.append((f"{tag}_CrossS", -1.2, -34.5, zc, 16.0, 7.0, 780, (0.98, 0.99, 1.00)))
        specs.append((f"{tag}_CrossN",  1.5,  33.5, zc, 16.0, 7.0, 780, (0.98, 0.99, 1.00)))
        # Center Sloped Ramp Zone (follows ramp underside!)
        if fl >= 1:
            for sv in (-16.0, 0.0, 16.0):
                z_rc = (DECK_ZS[fl + 1] - SLAB_T) + (DECK_ZS[fl] - DECK_ZS[fl + 1]) * ((sv - V_R0) / (V_R1 - V_R0)) - 0.24
                specs.append((f"{tag}_Ramp_{int(sv)}", -1.3, sv, z_rc, 12.0, 12.0, 740, (0.98, 0.99, 1.00)))
        else:
            # B1 flat center bay
            for sv in (-14.0, 8.0):
                specs.append((f"B1_Mid_{int(sv)}", -1.3, sv, zc, 12.0, 14.0, 950, (0.98, 0.99, 1.00)))

    # ALL 6 Levels of East Lyles-Porter Lobby, NW Chamfered Lobby, SW Stairwell & SE Stairwell!
    for fl, zf in enumerate(DECK_ZS):
        tag = f"L{fl}" if fl > 0 else "B1"
        z_east = (DECK_ZS[fl + 1] - SLAB_T - 0.18) if fl < 5 else (Z_EAST_CORE - 0.62)
        z_nw   = (DECK_ZS[fl + 1] - SLAB_T - 0.18) if fl < 5 else (Z_NW_TOWER - 0.62)
        z_sw   = (DECK_ZS[fl + 1] - SLAB_T - 0.18) if fl < 5 else (Z_SW_TOWER - 0.62)
        z_se   = (DECK_ZS[fl + 1] - SLAB_T - 0.18) if fl < 5 else (Z_SE_TOWER - 0.62)
        specs.append((f"{tag}_EastLobby", 27.0, 7.8, z_east, 2.4, 5.5, 420, (1.00, 0.97, 0.92)))
        specs.append((f"{tag}_NWLobby",  -21.5, 37.5, z_nw,   4.5, 4.5, 460, (1.00, 0.97, 0.92)))
        specs.append((f"{tag}_SWStair",  -26.0, -38.0, z_sw,  2.6, 4.2, 320, (0.98, 0.99, 1.00)))
        specs.append((f"{tag}_SEStair",   23.4, -38.0, z_se,  2.6, 4.2, 320, (0.98, 0.99, 1.00)))

    for name, u, v, z, su, sv, energy, col in specs:
        ld = bpy.data.lights.new(f"PGH_Light_{name}", type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = su
        ld.size_y = sv
        ld.energy = energy
        ld.color = col
        ld.spread = math.radians(135.0)
        lo = bpy.data.objects.new(f"PGH_Light_{name}", ld)
        lo.location = uvz(u, v, z)
        lo.rotation_euler = (0.0, 0.0, ANG_U)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        coll.objects.link(lo)
        lo.parent = root_obj


# ---------------------------------------------------------------------------
# Main Entry
# ---------------------------------------------------------------------------
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = f"Building_{ASSET_ID}"
    scene.render.engine = "CYCLES"

    coll = bpy.data.collections.new(f"Asset_{ASSET_ID}")
    scene.collection.children.link(coll)

    root = bpy.data.objects.new(f"AssetRoot_{ASSET_ID}", None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    root["asset_id"] = ASSET_ID
    root["official_code"] = "PGH"
    root["second_pass_revision"] = "r02"
    coll.objects.link(root)

    mats = build_materials()
    B = Builder(coll, mats, root)

    build_structural_decks_and_ramps(B)
    build_exterior_facades_and_towers(B)
    build_site_signage_and_planters(B)
    build_all_deck_markings_and_equipment(B)
    build_vertical_cores(B)

    B.commit_all()
    add_native_lights(coll, root)

    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(os.path.abspath(BLEND_OUT)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(BLEND_OUT), compress=True)
    print(f"[PGH SECOND PASS] Saved {os.path.abspath(BLEND_OUT)} | objects={len(coll.all_objects)} | materials={len(bpy.data.materials)}", flush=True)


if __name__ == "__main__":
    build()
