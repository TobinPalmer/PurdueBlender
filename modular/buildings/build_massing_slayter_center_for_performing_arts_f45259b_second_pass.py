"""
Second-Pass Architectural Builder — Rank 151: Slayter Center of Performing Arts (SCPA)
Asset ID: massing_slayter_center_for_performing_arts_f45259b
Address:  1209 W. Stadium Avenue, West Lafayette, IN 47907
Architect: Joseph Baker & Associates (completed 1964, dedicated May 1, 1965)
GIS FID:  228 (exact 19-vertex symmetric podium envelope, THETA = +33.0383 deg)
LiDAR:    Indiana 2018 3DEP 5-ft NDHM (spire 25.40 m, tripod apex 23.60 m, flaring canopy 10.6->12.8 m)

100% Portable Procedural PBR + Packed RGBA Textures (0 external deps)
Zero True-2D Coplanar Polygon SAT Overlaps (<= 6.0 mm) | Zero Blocked Glazing
100% Invisible Native Cycles AREA Illumination | Manifest Contract Preserved
"""

import os
import math
import random
import bpy
import bmesh
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# Manifest Contract & Exact Calibrated Symmetric Coordinate Frame
# ---------------------------------------------------------------------------
ASSET_ID = "massing_slayter_center_for_performing_arts_f45259b"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
OUT_BLEND = os.path.join("modular", "buildings", f"{ASSET_ID}.blend")

# Calibrated from Purdue GIS FID 228 + Esri z20 aerial (0.00 deg exact symmetry!)
# +U = ENE (+33.0383 deg CCW from +X); +V = NNW (+123.0383 deg, facing UP Slayter Hill!)
CX = -750.4582
CY = 495.4768
THETA = math.radians(33.0383)
COS_T = math.cos(THETA)
SIN_T = math.sin(THETA)

# Verified vertical datums (meters above Stadium Ave walkout grade Z = 0.000)
Z_GND = 0.000
Z_B1 = 0.050          # Walkout lower-level backstage slab surface
Z_B1_CEIL = 3.450     # Lower-level finished ceiling (3.40 m clear height)
Z_FORE = 2.930        # Front curved concrete forecourt apron (flush w/ Slayter Hill lawn!)
Z_STAGE = 3.850       # Upper terrace podium deck & elevated performance stage floor (+0.92 m over forecourt!)
Z_COPING_TOP = 3.990  # Pale concrete/limestone terrace wall coping top
Z_APEX = 23.600       # Cor-Ten steel tripod apex hub center
Z_SPIRE_TOP = 25.400  # Tapered lightning spire tip (exact 2018 3DEP LiDAR peak = 25.40 m!)

# Tripod apex & buttress coordinates in symmetric (u, v) frame (calibrated from esri_uv_calibrated_grid.png!)
APEX_UV = (0.0, -1.50)
FOOT_W_UV = (-21.20, 11.20)
FOOT_E_UV = (21.20, 11.20)
FOOT_R_UV = (0.0, -12.80)


def uv_to_world(u, v, z):
    wx = CX + u * COS_T - v * SIN_T
    wy = CY + u * SIN_T + v * COS_T
    return (wx, wy, z)


def uv_vec_to_world(du, dv, dz=0.0):
    return (du * COS_T - dv * SIN_T, du * SIN_T + dv * COS_T, dz)


# ---------------------------------------------------------------------------
# Fast Clean Mesh Builder in Local (u, v, z) Transformed Directly to Campus World
# ---------------------------------------------------------------------------
class MeshBuilder:
    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.face_mats = []
        self.face_uvs = []
        self.face_smooth = []
        self.mat_map = {}
        self.mat_list = []

    def _mid(self, mat_name):
        if mat_name not in self.mat_map:
            self.mat_map[mat_name] = len(self.mat_list)
            self.mat_list.append(mat_name)
        return self.mat_map[mat_name]

    def _v(self, u, v, z):
        idx = len(self.verts)
        self.verts.append(uv_to_world(u, v, z))
        return idx

    def _auto_uvs(self, pts_uvz):
        """World-scaled planar UVs in local (u, v, z) so brick/stone/tile runs cleanly horizontally on every face!"""
        p0, p1, p2 = Vector(pts_uvz[0]), Vector(pts_uvz[1]), Vector(pts_uvz[2])
        n = (p1 - p0).cross(p2 - p0)
        if n.length < 1e-9:
            return [(0.0, 0.0)] * len(pts_uvz)
        n.normalize()
        if abs(n.z) > 0.72:
            return [(p[0], p[1]) for p in pts_uvz]
        # Horizontal tangent perpendicular to Z
        t_h = Vector((-n.y, n.x, 0.0))
        if t_h.length < 1e-6:
            t_h = Vector((1.0, 0.0, 0.0))
        else:
            t_h.normalize()
        return [(p[0] * t_h.x + p[1] * t_h.y, p[2]) for p in pts_uvz]

    def poly(self, pts_uvz, mat_name, uvs=None, smooth=False):
        if len(pts_uvz) < 3:
            return
        mid = self._mid(mat_name)
        idxs = [self._v(*p) for p in pts_uvz]
        self.faces.append(tuple(idxs))
        self.face_mats.append(mid)
        self.face_uvs.append(list(uvs) if uvs is not None else self._auto_uvs(pts_uvz))
        self.face_smooth.append(smooth)

    def quad(self, p0, p1, p2, p3, mat_name, uvs=None, smooth=False):
        self.poly([p0, p1, p2, p3], mat_name, uvs=uvs, smooth=smooth)

    def grid_surface(self, grid_pts, mat_name, flip=False, smooth=True, uv_scale=(1.0, 1.0)):
        """True shared-vertex smooth surface over a 2D list grid_pts[iu][iv] -> silky-smooth normals & 0 cracks!"""
        nu = len(grid_pts) - 1
        nv = len(grid_pts[0]) - 1
        mid = self._mid(mat_name)
        v_ids = [[self._v(*grid_pts[iu][iv]) for iv in range(nv + 1)] for iu in range(nu + 1)]
        for iu in range(nu):
            for iv in range(nv):
                a = v_ids[iu][iv]
                b = v_ids[iu + 1][iv]
                c = v_ids[iu + 1][iv + 1]
                d = v_ids[iu][iv + 1]
                u0, u1 = (iu / nu) * uv_scale[0], ((iu + 1) / nu) * uv_scale[0]
                v0, v1 = (iv / nv) * uv_scale[1], ((iv + 1) / nv) * uv_scale[1]
                if flip:
                    self.faces.append((a, d, c, b))
                    self.face_uvs.append([(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
                else:
                    self.faces.append((a, b, c, d))
                    self.face_uvs.append([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
                self.face_mats.append(mid)
                self.face_smooth.append(smooth)

    def loft_rings(self, rings, mat_name, closed=True, smooth=True, cap_top_pt=None, cap_bot_pt=None):
        """True shared-vertex loft across rings[ri][si] for silky-smooth stelae & curved grand piano rims!"""
        nr = len(rings) - 1
        ns = len(rings[0])
        mid = self._mid(mat_name)
        r_ids = [[self._v(*p) for p in ring] for ring in rings]
        n_seg = ns if closed else (ns - 1)
        for ri in range(nr):
            r0, r1 = r_ids[ri], r_ids[ri + 1]
            for si in range(n_seg):
                sj = (si + 1) % ns
                self.faces.append((r0[si], r0[sj], r1[sj], r1[si]))
                self.face_mats.append(mid)
                self.face_uvs.append([(si / ns, ri / nr), ((si + 1) / ns, ri / nr), ((si + 1) / ns, (ri + 1) / nr), (si / ns, (ri + 1) / nr)])
                self.face_smooth.append(smooth)
        if cap_top_pt is not None:
            tc = self._v(*cap_top_pt)
            rt = r_ids[-1]
            for si in range(n_seg):
                sj = (si + 1) % ns
                self.faces.append((rt[si], rt[sj], tc))
                self.face_mats.append(mid)
                self.face_uvs.append([(0.0, 0.0), (1.0, 0.0), (0.5, 1.0)])
                self.face_smooth.append(smooth)
        if cap_bot_pt is not None:
            bc = self._v(*cap_bot_pt)
            rb = r_ids[0]
            for si in range(n_seg):
                sj = (si + 1) % ns
                self.faces.append((rb[sj], rb[si], bc))
                self.face_mats.append(mid)
                self.face_uvs.append([(1.0, 0.0), (0.0, 0.0), (0.5, 1.0)])
                self.face_smooth.append(smooth)

    def rounded_cushion(self, u0, u1, v0, v1, z0, z1, mat_name, bevel=0.055, segs_corner=4):
        """Plush smooth-shaded 6-ring rounded beveled upholstery cushion/block (ZERO sharp 90-deg edges, 0 SAT!)."""
        ua, ub = min(u0, u1), max(u0, u1)
        va, vb = min(v0, v1), max(v0, v1)
        za, zb = min(z0, z1), max(z0, z1)
        du, dv, dz = ub - ua, vb - va, zb - za
        cu, cv = 0.5 * (ua + ub), 0.5 * (va + vb)
        rb = min(bevel, du * 0.32, dv * 0.32, dz * 0.34)
        # 2D rounded rectangle contour around (cu, cv)
        hu, hv = 0.5 * du - rb, 0.5 * dv - rb
        corners = [(hu, -hv, -0.5 * math.pi, 0.0), (hu, hv, 0.0, 0.5 * math.pi),
                   (-hu, hv, 0.5 * math.pi, math.pi), (-hu, -hv, math.pi, 1.5 * math.pi)]
        base_2d = []
        for cx_c, cy_c, a0, a1 in corners:
            for k in range(segs_corner):
                ang = a0 + (a1 - a0) * k / segs_corner
                base_2d.append((cx_c + rb * math.cos(ang), cy_c + rb * math.sin(ang)))
        # 6 vertical rings with smooth cosine edge bevel top & bottom
        z_prof = [
            (za, 0.86),
            (za + rb * 0.35, 0.96),
            (za + rb, 1.00),
            (zb - rb, 1.00),
            (zb - rb * 0.35, 0.96),
            (zb, 0.86),
        ]
        rings = []
        for zr, sc in z_prof:
            rings.append([(cu + x * sc, cv + y * sc, zr) for x, y in base_2d])
        self.loft_rings(rings, mat_name, closed=True, smooth=True,
                        cap_top_pt=(cu, cv, zb + rb * 0.08), cap_bot_pt=(cu, cv, za))

    def box(self, u0, u1, v0, v1, z0, z1, mat_name, skip=(), uv_scale=1.0):
        ua, ub = (u0, u1) if u0 <= u1 else (u1, u0)
        va, vb = (v0, v1) if v0 <= v1 else (v1, v0)
        za, zb = (z0, z1) if z0 <= z1 else (z1, z0)
        if ub - ua < 1e-5 or vb - va < 1e-5 or zb - za < 1e-5:
            return
        mid = self._mid(mat_name)
        c = [
            self._v(ua, va, za), self._v(ub, va, za), self._v(ub, vb, za), self._v(ua, vb, za),
            self._v(ua, va, zb), self._v(ub, va, zb), self._v(ub, vb, zb), self._v(ua, vb, zb),
        ]
        du, dv, dz = (ub - ua) * uv_scale, (vb - va) * uv_scale, (zb - za) * uv_scale
        spec = [
            ("B", (c[0], c[3], c[2], c[1]), [(0, 0), (0, dv), (du, dv), (du, 0)]),
            ("T", (c[4], c[5], c[6], c[7]), [(0, 0), (du, 0), (du, dv), (0, dv)]),
            ("S", (c[0], c[1], c[5], c[4]), [(0, 0), (du, 0), (du, dz), (0, dz)]),
            ("N", (c[2], c[3], c[7], c[6]), [(0, 0), (du, 0), (du, dz), (0, dz)]),
            ("W", (c[3], c[0], c[4], c[7]), [(0, 0), (dv, 0), (dv, dz), (0, dz)]),
            ("E", (c[1], c[2], c[6], c[5]), [(0, 0), (dv, 0), (dv, dz), (0, dz)]),
        ]
        for code, f, uvs in spec:
            if code in skip:
                continue
            self.faces.append(f)
            self.face_mats.append(mid)
            self.face_uvs.append(uvs)
            self.face_smooth.append(False)

    def prism_quad(self, bot4, top4, mat_name, skip=(), smooth_sides=False):
        """Arbitrary 8-vertex hexahedron (for battered walls, angled buttresses, sloped ramps) w/ outward normals."""
        # bot4 = [p0, p1, p2, p3] CCW when viewed from +Z; top4 = matching [t0, t1, t2, t3]
        if "B" not in skip:
            self.poly([bot4[0], bot4[3], bot4[2], bot4[1]], mat_name)
        if "T" not in skip:
            self.poly([top4[0], top4[1], top4[2], top4[3]], mat_name)
        for i in range(4):
            j = (i + 1) % 4
            if f"S{i}" in skip:
                continue
            self.poly([bot4[i], bot4[j], top4[j], top4[i]], mat_name, smooth=smooth_sides)

    def cyl(self, uc, vc, z0, z1, r0, r1, segs, mat_name, cap_b=True, cap_t=True, smooth=True):
        mid = self._mid(mat_name)
        b_idx, t_idx = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            b_idx.append(self._v(uc + r0 * ca, vc + r0 * sa, z0))
            t_idx.append(self._v(uc + r1 * ca, vc + r1 * sa, z1))
        for i in range(segs):
            j = (i + 1) % segs
            self.faces.append((b_idx[i], b_idx[j], t_idx[j], t_idx[i]))
            self.face_mats.append(mid)
            self.face_uvs.append([(i / segs, z0), ((i + 1) / segs, z0), ((i + 1) / segs, z1), (i / segs, z1)])
            self.face_smooth.append(smooth)
        if cap_b and r0 > 1e-5:
            self.faces.append(tuple(reversed(b_idx)))
            self.face_mats.append(mid)
            self.face_uvs.append([(0.5 + 0.5 * math.cos(2 * math.pi * i / segs), 0.5 + 0.5 * math.sin(2 * math.pi * i / segs)) for i in range(segs)])
            self.face_smooth.append(False)
        if cap_t and r1 > 1e-5:
            self.faces.append(tuple(t_idx))
            self.face_mats.append(mid)
            self.face_uvs.append([(0.5 + 0.5 * math.cos(2 * math.pi * i / segs), 0.5 + 0.5 * math.sin(2 * math.pi * i / segs)) for i in range(segs)])
            self.face_smooth.append(False)

    def tube(self, p0, p1, r0, mat_name, r1=None, segs=8, cap=True, smooth=True):
        """3D cylinder/cable/pipe from p0=(u,v,z) to p1=(u,v,z) in local UVZ space."""
        if r1 is None:
            r1 = r0
        a, b = Vector(p0), Vector(p1)
        d = b - a
        L = d.length
        if L < 1e-5:
            return
        ez = d / L
        ref = Vector((0, 0, 1)) if abs(ez.z) < 0.92 else Vector((1, 0, 0))
        ex = ref.cross(ez).normalized()
        ey = ez.cross(ex).normalized()
        mid = self._mid(mat_name)
        b_idx, t_idx = [], []
        for i in range(segs):
            ang = 2.0 * math.pi * i / segs
            ca, sa = math.cos(ang), math.sin(ang)
            v0 = a + (ex * ca + ey * sa) * r0
            v1 = b + (ex * ca + ey * sa) * r1
            b_idx.append(self._v(v0.x, v0.y, v0.z))
            t_idx.append(self._v(v1.x, v1.y, v1.z))
        for i in range(segs):
            j = (i + 1) % segs
            self.faces.append((b_idx[i], b_idx[j], t_idx[j], t_idx[i]))
            self.face_mats.append(mid)
            self.face_uvs.append([(i / segs, 0.0), ((i + 1) / segs, 0.0), ((i + 1) / segs, L), (i / segs, L)])
            self.face_smooth.append(smooth)
        if cap:
            if r0 > 1e-5:
                self.faces.append(tuple(reversed(b_idx)))
                self.face_mats.append(mid)
                self.face_uvs.append([(0.5, 0.5)] * segs)
                self.face_smooth.append(False)
            if r1 > 1e-5:
                self.faces.append(tuple(t_idx))
                self.face_mats.append(mid)
                self.face_uvs.append([(0.5, 0.5)] * segs)
                self.face_smooth.append(False)

    def ellipsoid(self, uc, vc, zc, ru, rv, rz, mat_name, segs=10, rings=5, ang_deg=0.0):
        """Smooth closed UV ellipsoid in local UVZ space."""
        mid = self._mid(mat_name)
        ca0, sa0 = math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg))
        ring_ids = []
        v_bot = self._v(uc, vc, zc - rz)
        v_top = self._v(uc, vc, zc + rz)
        for ri in range(1, rings):
            phi = -0.5 * math.pi + math.pi * ri / rings
            cp, sp = math.cos(phi), math.sin(phi)
            row = []
            for si in range(segs):
                th = 2.0 * math.pi * si / segs
                lu = ru * cp * math.cos(th)
                lv = rv * cp * math.sin(th)
                du = lu * ca0 - lv * sa0
                dv = lu * sa0 + lv * ca0
                row.append(self._v(uc + du, vc + dv, zc + rz * sp))
            ring_ids.append(row)
        for si in range(segs):
            sj = (si + 1) % segs
            self.faces.append((v_bot, ring_ids[0][sj], ring_ids[0][si]))
            self.face_mats.append(mid); self.face_uvs.append([(0.5, 0), (1, 0.2), (0, 0.2)]); self.face_smooth.append(True)
            self.faces.append((v_top, ring_ids[-1][si], ring_ids[-1][sj]))
            self.face_mats.append(mid); self.face_uvs.append([(0.5, 1), (0, 0.8), (1, 0.8)]); self.face_smooth.append(True)
        for ri in range(len(ring_ids) - 1):
            r0, r1 = ring_ids[ri], ring_ids[ri + 1]
            for si in range(segs):
                sj = (si + 1) % segs
                self.faces.append((r0[si], r0[sj], r1[sj], r1[si]))
                self.face_mats.append(mid); self.face_uvs.append([(0, 0), (1, 0), (1, 1), (0, 1)]); self.face_smooth.append(True)

    def wall_with_openings(self, axis, c_outer, s0, s1, z0, z1, wall_t, openings, mat_ext, mat_int, normal_sign=1):
        """Disjoint strip wall builder with true 3D cutouts (0 SAT overlaps, separate exterior & interior mats!)."""
        sa, sb = min(s0, s1), max(s0, s1)
        c_in = c_outer - normal_sign * wall_t
        c0, c1 = min(c_outer, c_in), max(c_outer, c_in)
        c_mid = 0.5 * (c0 + c1)

        s_cuts = sorted(set([sa, sb] + [max(sa, min(sb, o[k])) for o in openings for k in (0, 1)]))
        z_cuts = sorted(set([z0, z1] + [max(z0, min(z1, o[k])) for o in openings for k in (2, 3)]))

        def is_open(sm, zm):
            for oa, ob, oza, ozb in openings:
                if oa + 1e-4 < sm < ob - 1e-4 and oza + 1e-4 < zm < ozb - 1e-4:
                    return True
            return False

        for iz in range(len(z_cuts) - 1):
            za, zb = z_cuts[iz], z_cuts[iz + 1]
            if zb - za < 1e-4:
                continue
            for is_ in range(len(s_cuts) - 1):
                xa, xb = s_cuts[is_], s_cuts[is_ + 1]
                if xb - xa < 1e-4:
                    continue
                if is_open(0.5 * (xa + xb), 0.5 * (za + zb)):
                    continue
                if mat_ext == mat_int:
                    if axis == "U":
                        self.box(xa, xb, c0, c1, za, zb, mat_ext)
                    else:
                        self.box(c0, c1, xa, xb, za, zb, mat_ext)
                else:
                    # Clean dual-leaf split with 0 internal duplicate faces!
                    if axis == "U":
                        if normal_sign > 0:
                            self.box(xa, xb, c_mid, c1, za, zb, mat_ext, skip=("S",))
                            self.box(xa, xb, c0, c_mid, za, zb, mat_int, skip=("N",))
                        else:
                            self.box(xa, xb, c0, c_mid, za, zb, mat_ext, skip=("N",))
                            self.box(xa, xb, c_mid, c1, za, zb, mat_int, skip=("S",))
                    else:
                        if normal_sign > 0:
                            self.box(c_mid, c1, xa, xb, za, zb, mat_ext, skip=("W",))
                            self.box(c0, c_mid, xa, xb, za, zb, mat_int, skip=("E",))
                        else:
                            self.box(c0, c_mid, xa, xb, za, zb, mat_ext, skip=("E",))
                            self.box(c_mid, c1, xa, xb, za, zb, mat_int, skip=("W",))

    def build_object(self, col, root):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts, [], self.faces)
        for mname in self.mat_list:
            mesh.materials.append(bpy.data.materials[mname])
        uv_layer = mesh.uv_layers.new(name="UVMap")
        for fi, poly in enumerate(mesh.polygons):
            poly.material_index = self.face_mats[fi]
            poly.use_smooth = self.face_smooth[fi]
            fuv = self.face_uvs[fi]
            for li, loop_idx in enumerate(poly.loop_indices):
                uv_layer.data[loop_idx].uv = fuv[li % len(fuv)]
        mesh.validate(verbose=False)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        col.objects.link(obj)
        obj.parent = root
        return obj


# ---------------------------------------------------------------------------
# Load & Pack High-Resolution Bespoke RGBA Textures (0 External Deps!)
# ---------------------------------------------------------------------------
TEX_DIR = os.path.join("audit", ASSET_ID, "second_pass", "textures")


def generate_packed_textures():
    """Load all 12 generated RGBA textures and pack 100% into the .blend file (0 external paths!)."""
    names = [
        "SCPA_Fieldstone_Tex",
        "SCPA_DalleDeVerre_Tex",
        "SCPA_Plaque_Dedication_Tex",
        "SCPA_Poster_Concert_Tex",
        "SCPA_Poster_Arch_Tex",
        "SCPA_Backstage_Sign_Tex",
        "SCPA_Rug_Tex",
        "SCPA_Console_Screen_Tex",
        "SCPA_SheetMusic_Tex",
        "SCPA_Exit_Sign_Tex",
        "SCPA_Wayfinding_Tex",
        "SCPA_Callboard_Tex",
    ]
    for nm in names:
        path = os.path.abspath(os.path.join(TEX_DIR, f"{nm}.png"))
        if nm in bpy.data.images:
            bpy.data.images.remove(bpy.data.images[nm])
        bimg = bpy.data.images.load(path, check_existing=False)
        bimg.name = nm
        bimg.pack()
        bimg.use_fake_user = False


# ---------------------------------------------------------------------------
# Portable Procedural PBR Material Library (Calibrated to AgX bg=0.16!)
# ---------------------------------------------------------------------------
def build_materials():
    def _new_mat(name):
        if name in bpy.data.materials:
            bpy.data.materials.remove(bpy.data.materials[name])
        m = bpy.data.materials.new(name=name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return m, nt, bsdf, out

    def make_mat(name, color, rough=0.55, metallic=0.0, spec=0.45, noise_scale=12.0, bump=0.0,
                 emission=None, emis_strength=0.0, coat=0.0):
        m, nt, bsdf, _ = _new_mat(name)
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metallic
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec
        if coat > 0.0 and "Coat Weight" in bsdf.inputs:
            bsdf.inputs["Coat Weight"].default_value = coat
        if emission is not None and emis_strength > 0.0:
            bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emis_strength
        if bump > 0.0:
            tc = nt.nodes.new("ShaderNodeTexCoord")
            ns = nt.nodes.new("ShaderNodeTexNoise")
            ns.inputs["Scale"].default_value = noise_scale
            ns.inputs["Detail"].default_value = 6.0
            ns.inputs["Roughness"].default_value = 0.65
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump
            bmp.inputs["Distance"].default_value = 0.015
            nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
            nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    def make_wood_mat(name, col_a, col_b, scale=4.0, rough=0.36):
        """Natural stretched 3D noise wood grain (zero zebra striping!)."""
        m, nt, bsdf, _ = _new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale * 0.6, scale * 3.8, scale * 1.2)
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 2.6
        ns.inputs["Detail"].default_value = 6.0
        ns.inputs["Roughness"].default_value = 0.55
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.25
        cr.color_ramp.elements[0].color = (*col_a, 1.0)
        cr.color_ramp.elements[1].position = 0.78
        cr.color_ramp.elements[1].color = (*col_b, 1.0)
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.05
        bmp.inputs["Distance"].default_value = 0.008
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = rough
        return m

    def make_tile_mat(name, col_tile, col_grout, tw=0.25, th=0.12, grout=0.006, rough=0.24):
        m, nt, bsdf, _ = _new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = 0.5 if tw > th * 1.3 else 0.0
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Brick Width"].default_value = tw
        br.inputs["Row Height"].default_value = th
        br.inputs["Mortar Size"].default_value = grout
        br.inputs["Mortar Smooth"].default_value = 0.1
        br.inputs["Color1"].default_value = (*col_tile, 1.0)
        br.inputs["Color2"].default_value = (col_tile[0] * 0.96, col_tile[1] * 0.96, col_tile[2] * 0.96, 1.0)
        br.inputs["Mortar"].default_value = (*col_grout, 1.0)
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.08
        bmp.inputs["Distance"].default_value = 0.005
        nt.links.new(tc.outputs["UV"], br.inputs["Vector"])
        nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(br.outputs["Fac"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        bsdf.inputs["Roughness"].default_value = rough
        return m

    def make_thin_glass_mat(name, tint, refl_min=0.06, refl_max=0.30, rough=0.025):
        """Thin-sheet non-TIR glazing (LayerWeight Facing -> Mix Transparent + Glossy!)."""
        m, nt, _, out = _new_mat(name)
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr.inputs["Color"].default_value = (*tint, 1.0)
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Color"].default_value = (0.94, 0.97, 1.0, 1.0)
        gl.inputs["Roughness"].default_value = rough
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.25
        mp = nt.nodes.new("ShaderNodeMapRange")
        mp.inputs["To Min"].default_value = refl_min
        mp.inputs["To Max"].default_value = refl_max
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lw.outputs["Facing"], mp.inputs["Value"])
        nt.links.new(mp.outputs["Result"], mix.inputs["Fac"])
        nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
        nt.links.new(gl.outputs["BSDF"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
        return m

    def make_tex_mat(name, img_name, rough=0.35, metallic=0.0, uv_scale=(1.0, 1.0), bump=0.0, emis=0.0):
        m, nt, bsdf, _ = _new_mat(name)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
        ti = nt.nodes.new("ShaderNodeTexImage")
        ti.image = bpy.data.images[img_name]
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], ti.inputs["Vector"])
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metallic
        if emis > 0.0:
            nt.links.new(ti.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emis
        if bump > 0.0:
            bmp = nt.nodes.new("ShaderNodeBump")
            bmp.inputs["Strength"].default_value = bump
            bmp.inputs["Distance"].default_value = 0.025
            nt.links.new(ti.outputs["Alpha"], bmp.inputs["Height"])
            nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    generate_packed_textures()

    # 1. Signature Slayter Exterior Materials (calibrated to official_02_wikimedia_2016.jpg & sv_01..07!)
    # Fieldstone podium rubble wall (deep weathered Indiana granite/slate rubble w/ strong mortar relief!)
    make_tex_mat("SCPA_Fieldstone", "SCPA_Fieldstone_Tex", rough=0.86, uv_scale=(0.34, 0.34), bump=0.62)

    # Faceted Amber/Yellow French Dalle-de-Verre stained glass in matte-black epoxy (translucent + transparent + LightPath shadow-ray bypass!)
    m_dv, nt_dv, _, _ = _new_mat("SCPA_DalleDeVerre")
    nt_dv.nodes.clear()
    out_dv = nt_dv.nodes.new("ShaderNodeOutputMaterial")
    tc_dv = nt_dv.nodes.new("ShaderNodeTexCoord")
    mp_dv = nt_dv.nodes.new("ShaderNodeMapping")
    mp_dv.inputs["Scale"].default_value = (0.75, 0.38, 1.0)
    ti_dv = nt_dv.nodes.new("ShaderNodeTexImage")
    ti_dv.image = bpy.data.images["SCPA_DalleDeVerre_Tex"]
    # Matte black epoxy Principled vs sparkling backlit translucent+transparent amber French glass!
    bsdf_ep = nt_dv.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf_ep.inputs["Base Color"].default_value = (0.015, 0.014, 0.013, 1.0)
    bsdf_ep.inputs["Roughness"].default_value = 0.74
    bsdf_gl = nt_dv.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf_gl.inputs["Roughness"].default_value = 0.12
    bsdf_gl.inputs["Specular IOR Level"].default_value = 0.78
    bsdf_gl.inputs["Coat Weight"].default_value = 0.55
    bsdf_gl.inputs["Emission Strength"].default_value = 0.32
    tr_gl = nt_dv.nodes.new("ShaderNodeBsdfTranslucent")
    tp_gl = nt_dv.nodes.new("ShaderNodeBsdfTransparent")
    mix_gl1 = nt_dv.nodes.new("ShaderNodeMixShader")
    mix_gl1.inputs["Fac"].default_value = 0.36
    mix_gl = nt_dv.nodes.new("ShaderNodeMixShader")
    mix_gl.inputs["Fac"].default_value = 0.24
    mix_fin = nt_dv.nodes.new("ShaderNodeMixShader")
    # LightPath Is-Shadow-Ray bypass: golden light streams through glass blocks while epoxy casts crisp shadow!
    lp_dv = nt_dv.nodes.new("ShaderNodeLightPath")
    mix_sh_ep = nt_dv.nodes.new("ShaderNodeMixShader")
    mix_lp = nt_dv.nodes.new("ShaderNodeMixShader")
    bmp_dv = nt_dv.nodes.new("ShaderNodeBump")
    bmp_dv.inputs["Strength"].default_value = 0.30
    bmp_dv.inputs["Distance"].default_value = 0.018
    nt_dv.links.new(tc_dv.outputs["UV"], mp_dv.inputs["Vector"])
    nt_dv.links.new(mp_dv.outputs["Vector"], ti_dv.inputs["Vector"])
    nt_dv.links.new(ti_dv.outputs["Color"], bsdf_gl.inputs["Base Color"])
    nt_dv.links.new(ti_dv.outputs["Color"], bsdf_gl.inputs["Emission Color"])
    nt_dv.links.new(ti_dv.outputs["Color"], tr_gl.inputs["Color"])
    nt_dv.links.new(ti_dv.outputs["Color"], tp_gl.inputs["Color"])
    nt_dv.links.new(ti_dv.outputs["Alpha"], bmp_dv.inputs["Height"])
    nt_dv.links.new(bmp_dv.outputs["Normal"], bsdf_gl.inputs["Normal"])
    nt_dv.links.new(bsdf_gl.outputs["BSDF"], mix_gl1.inputs[1])
    nt_dv.links.new(tr_gl.outputs["BSDF"], mix_gl1.inputs[2])
    nt_dv.links.new(mix_gl1.outputs["Shader"], mix_gl.inputs[1])
    nt_dv.links.new(tp_gl.outputs["BSDF"], mix_gl.inputs[2])
    nt_dv.links.new(ti_dv.outputs["Alpha"], mix_fin.inputs["Fac"])
    nt_dv.links.new(bsdf_ep.outputs["BSDF"], mix_fin.inputs[1])
    nt_dv.links.new(mix_gl.outputs["Shader"], mix_fin.inputs[2])
    nt_dv.links.new(ti_dv.outputs["Alpha"], mix_sh_ep.inputs["Fac"])
    nt_dv.links.new(bsdf_ep.outputs["BSDF"], mix_sh_ep.inputs[1])
    nt_dv.links.new(tp_gl.outputs["BSDF"], mix_sh_ep.inputs[2])
    nt_dv.links.new(lp_dv.outputs["Is Shadow Ray"], mix_lp.inputs["Fac"])
    nt_dv.links.new(mix_fin.outputs["Shader"], mix_lp.inputs[1])
    nt_dv.links.new(mix_sh_ep.outputs["Shader"], mix_lp.inputs[2])
    nt_dv.links.new(mix_lp.outputs["Shader"], out_dv.inputs["Surface"])

    # Sculpted Concrete Stelae (matte off-white/warm cream architectural precast concrete matching official_02!)
    make_mat("SCPA_Stelae_White", (0.76, 0.74, 0.69), rough=0.72, noise_scale=16.0, bump=0.05)
    # Floating Concrete Cloud Canopy Soffit (smooth warm-white acoustic concrete!)
    make_mat("SCPA_Canopy_White", (0.78, 0.77, 0.73), rough=0.64, noise_scale=10.0, bump=0.04)
    # Dark Weathered Charcoal-Slate Elastomeric Canopy Roof Top Membrane (matches esri_z20_aerial_clean.png 1:1!)
    make_mat("SCPA_Roof_Membrane", (0.045, 0.048, 0.052), rough=0.86, noise_scale=12.0, bump=0.12)
    # Weathered Self-Oxidizing Cor-Ten Steel Tripod (deep dark rust-brown metallic oxide matching official_02 & sv_01!)
    m_ct, nt_ct, bsdf_ct, _ = _new_mat("SCPA_CorTen_Steel")
    tc_ct = nt_ct.nodes.new("ShaderNodeTexCoord")
    ns_ct = nt_ct.nodes.new("ShaderNodeTexNoise")
    ns_ct.inputs["Scale"].default_value = 3.2
    ns_ct.inputs["Detail"].default_value = 7.0
    ns_ct.inputs["Roughness"].default_value = 0.72
    cr_ct = nt_ct.nodes.new("ShaderNodeValToRGB")
    cr_ct.color_ramp.elements[0].position = 0.25
    cr_ct.color_ramp.elements[0].color = (0.065, 0.036, 0.025, 1.0)
    cr_ct.color_ramp.elements[1].position = 0.78
    cr_ct.color_ramp.elements[1].color = (0.145, 0.068, 0.036, 1.0)
    bmp_ct = nt_ct.nodes.new("ShaderNodeBump")
    bmp_ct.inputs["Strength"].default_value = 0.12
    bmp_ct.inputs["Distance"].default_value = 0.010
    nt_ct.links.new(tc_ct.outputs["Object"], ns_ct.inputs["Vector"])
    nt_ct.links.new(ns_ct.outputs["Fac"], cr_ct.inputs["Fac"])
    nt_ct.links.new(cr_ct.outputs["Color"], bsdf_ct.inputs["Base Color"])
    nt_ct.links.new(ns_ct.outputs["Fac"], bmp_ct.inputs["Height"])
    nt_ct.links.new(bmp_ct.outputs["Normal"], bsdf_ct.inputs["Normal"])
    bsdf_ct.inputs["Metallic"].default_value = 0.58
    bsdf_ct.inputs["Roughness"].default_value = 0.62

    # Canopy Bronze-Gray Fascia Rim (weathered bronze-patinated metal matching official_02!)
    make_mat("SCPA_Canopy_Fascia", (0.22, 0.18, 0.15), rough=0.46, metallic=0.55, noise_scale=8.0, bump=0.05)
    # Brushed Stainless Suspension Cables & Flagpole
    make_mat("SCPA_Stainless_Cable", (0.68, 0.70, 0.73), rough=0.22, metallic=0.92, spec=0.65)
    # Upper Terrace & Stage Brushed Concrete w/ 2.4m Expansion-Joint Control Grid & Subtle Weathering (`EXT-R2-2`!)
    m_st, nt_st, bsdf_st, _ = _new_mat("SCPA_Concrete_Stage")
    tc_st = nt_st.nodes.new("ShaderNodeTexCoord")
    br_st = nt_st.nodes.new("ShaderNodeTexBrick")
    br_st.offset = 0.0
    br_st.inputs["Scale"].default_value = 1.0
    br_st.inputs["Brick Width"].default_value = 2.40
    br_st.inputs["Row Height"].default_value = 2.40
    br_st.inputs["Mortar Size"].default_value = 0.012
    br_st.inputs["Mortar Smooth"].default_value = 0.25
    br_st.inputs["Color1"].default_value = (0.43, 0.415, 0.39, 1.0)
    br_st.inputs["Color2"].default_value = (0.38, 0.365, 0.345, 1.0)
    br_st.inputs["Mortar"].default_value = (0.20, 0.195, 0.185, 1.0)
    ns_st = nt_st.nodes.new("ShaderNodeTexNoise")
    ns_st.inputs["Scale"].default_value = 0.45
    ns_st.inputs["Detail"].default_value = 7.0
    ns_st.inputs["Roughness"].default_value = 0.68
    mix_st = nt_st.nodes.new("ShaderNodeMix")
    mix_st.data_type = "RGBA"
    mix_st.blend_type = "MULTIPLY"
    mix_st.inputs["Factor"].default_value = 0.22
    bmp_st = nt_st.nodes.new("ShaderNodeBump")
    bmp_st.inputs["Strength"].default_value = 0.14
    bmp_st.inputs["Distance"].default_value = 0.012
    nt_st.links.new(tc_st.outputs["UV"], br_st.inputs["Vector"])
    nt_st.links.new(tc_st.outputs["Object"], ns_st.inputs["Vector"])
    nt_st.links.new(br_st.outputs["Color"], mix_st.inputs["A"])
    nt_st.links.new(ns_st.outputs["Color"], mix_st.inputs["B"])
    nt_st.links.new(mix_st.outputs["Result"], bsdf_st.inputs["Base Color"])
    nt_st.links.new(br_st.outputs["Fac"], bmp_st.inputs["Height"])
    nt_st.links.new(bmp_st.outputs["Normal"], bsdf_st.inputs["Normal"])
    bsdf_st.inputs["Roughness"].default_value = 0.80
    make_mat("SCPA_Concrete_Forecourt", (0.34, 0.345, 0.35), rough=0.84, noise_scale=12.0, bump=0.10)
    make_mat("SCPA_Concrete_Coping", (0.56, 0.54, 0.50), rough=0.72, noise_scale=16.0, bump=0.06)
    make_mat("SCPA_Stage_Skirt_Dark", (0.042, 0.042, 0.045), rough=0.80, noise_scale=14.0, bump=0.06)
    make_mat("SCPA_Buttress_Dark", (0.055, 0.053, 0.054), rough=0.76, noise_scale=10.0, bump=0.14)
    make_mat("SCPA_Iron_Black", (0.032, 0.034, 0.038), rough=0.38, metallic=0.78, spec=0.50)
    make_mat("SCPA_Door_Steel_Gray", (0.28, 0.33, 0.38), rough=0.40, metallic=0.48)

    # Verdant Slayter Hill Turf, Mulch & Arborvitae Evergreens (calibrated to official_02 & sv_03/sv_06!)
    m_gr, nt_gr, bsdf_gr, _ = _new_mat("SCPA_Grass_Hill")
    tc_gr = nt_gr.nodes.new("ShaderNodeTexCoord")
    ns_gr = nt_gr.nodes.new("ShaderNodeTexNoise")
    ns_gr.inputs["Scale"].default_value = 0.65
    ns_gr.inputs["Detail"].default_value = 8.0
    ns_gr.inputs["Roughness"].default_value = 0.72
    cr_gr = nt_gr.nodes.new("ShaderNodeValToRGB")
    cr_gr.color_ramp.elements[0].position = 0.25
    cr_gr.color_ramp.elements[0].color = (0.045, 0.125, 0.024, 1.0)
    cr_gr.color_ramp.elements[1].position = 0.80
    cr_gr.color_ramp.elements[1].color = (0.105, 0.210, 0.038, 1.0)
    bmp_gr = nt_gr.nodes.new("ShaderNodeBump")
    bmp_gr.inputs["Strength"].default_value = 0.16
    bmp_gr.inputs["Distance"].default_value = 0.02
    nt_gr.links.new(tc_gr.outputs["Object"], ns_gr.inputs["Vector"])
    nt_gr.links.new(ns_gr.outputs["Fac"], cr_gr.inputs["Fac"])
    nt_gr.links.new(cr_gr.outputs["Color"], bsdf_gr.inputs["Base Color"])
    nt_gr.links.new(ns_gr.outputs["Fac"], bmp_gr.inputs["Height"])
    nt_gr.links.new(bmp_gr.outputs["Normal"], bsdf_gr.inputs["Normal"])
    bsdf_gr.inputs["Roughness"].default_value = 0.90

    def make_evergreen_mat(name, col_lo, col_hi):
        """Rich matte evergreen foliage shader w/ dual-scale Voronoi+Noise leafy micro-bump & AO crevices (zero clay sheen!)."""
        m, nt, bsdf, _ = _new_mat(name)
        bsdf.inputs["Roughness"].default_value = 0.94
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.08
        tc = nt.nodes.new("ShaderNodeTexCoord")
        n_mac = nt.nodes.new("ShaderNodeTexNoise")
        n_mac.inputs["Scale"].default_value = 4.2
        n_mac.inputs["Detail"].default_value = 7.0
        n_mac.inputs["Roughness"].default_value = 0.70
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 24.0
        n_fine = nt.nodes.new("ShaderNodeTexNoise")
        n_fine.inputs["Scale"].default_value = 46.0
        n_fine.inputs["Detail"].default_value = 12.0
        n_fine.inputs["Roughness"].default_value = 0.80
        mix_c = nt.nodes.new("ShaderNodeMix")
        mix_c.data_type = "RGBA"
        mix_c.inputs["A"].default_value = (*col_lo, 1.0)
        mix_c.inputs["B"].default_value = (*col_hi, 1.0)
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.inputs["Distance"].default_value = 0.35
        mix_ao = nt.nodes.new("ShaderNodeMix")
        mix_ao.data_type = "RGBA"
        mix_ao.blend_type = "MULTIPLY"
        mix_ao.inputs["Factor"].default_value = 0.62
        math_b = nt.nodes.new("ShaderNodeMath")
        math_b.operation = "MULTIPLY_ADD"
        math_b.inputs[1].default_value = 0.55
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = 0.88
        bmp.inputs["Distance"].default_value = 0.055
        nt.links.new(tc.outputs["Object"], n_mac.inputs["Vector"])
        nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
        nt.links.new(tc.outputs["Object"], n_fine.inputs["Vector"])
        nt.links.new(n_mac.outputs["Fac"], mix_c.inputs["Factor"])
        nt.links.new(mix_c.outputs["Result"], ao.inputs["Color"])
        nt.links.new(ao.outputs["Color"], mix_ao.inputs["A"])
        nt.links.new(vor.outputs["Distance"], mix_ao.inputs["B"])
        nt.links.new(mix_ao.outputs["Result"], bsdf.inputs["Base Color"])
        nt.links.new(vor.outputs["Distance"], math_b.inputs[0])
        nt.links.new(n_fine.outputs["Fac"], math_b.inputs[2])
        nt.links.new(math_b.outputs["Value"], bmp.inputs["Height"])
        nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
        return m

    make_mat("SCPA_Mulch", (0.055, 0.036, 0.022), rough=0.95, noise_scale=28.0, bump=0.28)
    make_evergreen_mat("SCPA_Arborvitae_Dark", (0.006, 0.020, 0.005), (0.020, 0.050, 0.011))
    make_evergreen_mat("SCPA_Arborvitae_Mid", (0.012, 0.034, 0.008), (0.030, 0.068, 0.015))

    # 2. Packed Plaques, Framed Archival Posters, Woven Rug, AV Telemetry, Sheet Music, Exit & Callboard
    make_tex_mat("SCPA_Plaque_Dedication_Mat", "SCPA_Plaque_Dedication_Tex", rough=0.34, metallic=0.68)
    make_tex_mat("SCPA_Poster_Concert_Mat", "SCPA_Poster_Concert_Tex", rough=0.28)
    make_tex_mat("SCPA_Poster_Arch_Mat", "SCPA_Poster_Arch_Tex", rough=0.30)
    make_tex_mat("SCPA_Backstage_Sign_Mat", "SCPA_Backstage_Sign_Tex", rough=0.32, metallic=0.25)
    make_tex_mat("SCPA_Rug_Mat", "SCPA_Rug_Tex", rough=0.90)
    make_tex_mat("SCPA_Console_Screen_Mat", "SCPA_Console_Screen_Tex", rough=0.18, emis=1.25)
    make_tex_mat("SCPA_SheetMusic_Mat", "SCPA_SheetMusic_Tex", rough=0.62)
    make_tex_mat("SCPA_Exit_Sign_Mat", "SCPA_Exit_Sign_Tex", rough=0.20, emis=2.4)
    make_tex_mat("SCPA_Wayfinding_Mat", "SCPA_Wayfinding_Tex", rough=0.30, metallic=0.20)
    make_tex_mat("SCPA_Callboard_Mat", "SCPA_Callboard_Tex", rough=0.68)
    make_mat("SCPA_Acoustic_Fabric", (0.19, 0.21, 0.25), rough=0.92, noise_scale=32.0, bump=0.10)
    make_mat("SCPA_Safety_Yellow", (0.86, 0.68, 0.08), rough=0.42)
    make_mat("SCPA_Fire_Red", (0.64, 0.05, 0.05), rough=0.26, metallic=0.35, coat=0.45)

    # 3. Stage Musical Instruments & Backstage Architectural Interior Materials
    make_mat("SCPA_Piano_Ebony", (0.015, 0.015, 0.018), rough=0.07, spec=0.72, coat=0.85)
    make_mat("SCPA_Ivory", (0.90, 0.88, 0.82), rough=0.25)
    make_mat("SCPA_Brass", (0.72, 0.54, 0.18), rough=0.20, metallic=0.94, spec=0.65)
    make_mat("SCPA_Copper_Timpani", (0.64, 0.28, 0.14), rough=0.22, metallic=0.92, spec=0.65)
    make_mat("SCPA_Chrome", (0.84, 0.86, 0.88), rough=0.10, metallic=0.96, spec=0.70)
    make_mat("SCPA_Drywall_Warm", (0.76, 0.74, 0.69), rough=0.82, noise_scale=18.0, bump=0.025)
    make_mat("SCPA_CMU_Painted", (0.66, 0.65, 0.62), rough=0.84, noise_scale=16.0, bump=0.06)
    make_mat("SCPA_Ceiling_Acoustic", (0.84, 0.83, 0.80), rough=0.88, noise_scale=26.0, bump=0.03)
    make_mat("SCPA_Baseboard_Dark", (0.075, 0.075, 0.080), rough=0.45)
    make_mat("SCPA_Trim_White", (0.86, 0.85, 0.82), rough=0.38)
    make_mat("SCPA_Concrete_Polished", (0.34, 0.34, 0.33), rough=0.34, spec=0.52, noise_scale=10.0, bump=0.03)
    make_wood_mat("SCPA_Wood_Oak", (0.48, 0.33, 0.18), (0.35, 0.22, 0.11), scale=4.0, rough=0.36)
    make_wood_mat("SCPA_Wood_Walnut", (0.24, 0.14, 0.08), (0.14, 0.08, 0.04), scale=4.2, rough=0.34)
    make_wood_mat("SCPA_Wood_Floor", (0.44, 0.30, 0.16), (0.32, 0.20, 0.10), scale=5.0, rough=0.34)
    make_tile_mat("SCPA_Tile_Slate", (0.26, 0.28, 0.30), (0.16, 0.17, 0.18), tw=0.30, th=0.30, grout=0.006, rough=0.38)
    make_tile_mat("SCPA_Subway_Tile", (0.86, 0.85, 0.83), (0.64, 0.63, 0.61), tw=0.22, th=0.10, grout=0.005, rough=0.20)
    make_mat("SCPA_Quartz_Light", (0.82, 0.80, 0.77), rough=0.20, spec=0.55)
    make_mat("SCPA_Porcelain", (0.91, 0.91, 0.90), rough=0.12, spec=0.60, coat=0.40)
    make_mat("SCPA_Stall_Slate", (0.18, 0.20, 0.23), rough=0.42, metallic=0.25)
    make_mat("SCPA_Locker_Steel", (0.18, 0.22, 0.28), rough=0.44, metallic=0.62)
    make_mat("SCPA_Fabric_Charcoal", (0.12, 0.13, 0.15), rough=0.88, noise_scale=28.0, bump=0.06)
    make_mat("SCPA_Fabric_Gold", (0.66, 0.48, 0.14), rough=0.84, noise_scale=24.0, bump=0.05)
    make_mat("SCPA_Fabric_Burgundy", (0.34, 0.07, 0.08), rough=0.86, noise_scale=24.0, bump=0.05)
    make_mat("SCPA_Carpet_Rug", (0.20, 0.22, 0.26), rough=0.92, noise_scale=34.0, bump=0.10)
    make_mat("SCPA_Mirror", (0.95, 0.96, 0.97), rough=0.02, metallic=0.98, spec=0.80)
    make_mat("SCPA_HVAC_Galv", (0.50, 0.52, 0.55), rough=0.38, metallic=0.78)
    make_mat("SCPA_Screen_Blue", (0.10, 0.30, 0.58), rough=0.15, emission=(0.18, 0.48, 0.88), emis_strength=1.6)
    make_mat("SCPA_Light_Warm", (1.0, 0.94, 0.82), rough=0.18, emission=(1.0, 0.93, 0.80), emis_strength=6.0)
    make_mat("SCPA_Light_Cool", (0.95, 0.98, 1.0), rough=0.18, emission=(0.94, 0.97, 1.0), emis_strength=5.2)
    make_mat("SCPA_Exit_Red", (0.85, 0.08, 0.08), rough=0.24, emission=(0.95, 0.10, 0.10), emis_strength=3.6)
    make_thin_glass_mat("SCPA_Glass_Clear", (0.82, 0.89, 0.94), refl_min=0.06, refl_max=0.32, rough=0.025)


# ---------------------------------------------------------------------------
# Strict Invisible Native Cycles AREA Light Helper (0 Bad Visible Lights!)
# ---------------------------------------------------------------------------
def add_light(col, root, name, u, v, z, energy, size_x=1.2, size_y=1.2, color=(1.0, 0.95, 0.88)):
    ld = bpy.data.lights.new(name=name, type="AREA")
    ld.energy = energy
    ld.shape = "RECTANGLE"
    ld.size = size_x
    ld.size_y = size_y
    ld.color = color
    lo = bpy.data.objects.new(name=name, object_data=ld)
    lo.location = uv_to_world(u, v, z)
    lo.rotation_euler = (0.0, 0.0, THETA)
    lo.visible_camera = False
    lo.visible_glossy = False
    lo.visible_transmission = False
    lo.visible_diffuse = True
    col.objects.link(lo)
    lo.parent = root
    return lo


# ---------------------------------------------------------------------------
# Architectural Geometry Helpers (Zero SAT by Construction!)
# ---------------------------------------------------------------------------
def canopy_surface_point(su, sv):
    """Parametric smooth undulating concrete cloud canopy matching esri_uv_calibrated_grid.png, official_02 & sv_03!
    su in [-1, 1] (West -> East), sv in [0, 1] (Rear SSE -> Front NNW horn opening!)."""
    # Exact curved shield plan matching Esri z20 aerial:
    # Rear width half = 6.2 m at v = -7.8; Front width half = 13.0 m at v = +6.5..+11.2!
    # Smooth flaring width:
    half_w = 6.20 + 6.85 * (sv ** 0.88)
    u = su * half_w
    # Rear edge gently convex backward (-7.8 -> -8.25); Front edge sweeps boldly forward (+6.5 at wingtips -> +11.25 at center!)
    v_rear = -7.85 - 0.35 * (1.0 - su * su)
    v_front = 6.45 + 4.75 * ((1.0 - su * su) ** 0.82)
    v = v_rear + sv * (v_front - v_rear)

    # Flaring acoustic horn elevation profile (matching sv_03 & 2018 3DEP LiDAR!):
    # Rises cleanly from 10.50 m rear -> 12.60 m front center, dipping subtly -0.62 m toward outer front wingtips!
    z_horn = 10.50 + 2.15 * (sv ** 1.15) - 0.62 * (su * su) * (0.35 + 0.65 * sv)
    # Sculpted scalloped poly-undulant acoustic pillow waves along soffit (7 gentle rhythmic crests matching official_02 & official_03!)
    wave = 0.135 * math.cos(su * 3.5 * math.pi) * (0.25 + 0.75 * sv) * (1.0 - 0.20 * (su ** 4))
    z_bot = z_horn + wave
    # Structural shell thickness: ~0.26 m at perimeter rim thickening slightly to 0.38 m at central suspension spine
    thick = 0.26 + 0.14 * (1.0 - su * su) * math.sin(sv * math.pi)
    z_top = z_horn + thick
    return u, v, z_bot, z_top


def build_cor_ten_ibeam_leg(mb, p_base, p_apex, depth0=0.90, depth1=0.44, fw0=0.46, fw1=0.30, ft=0.065, wt=0.055):
    """True 3D tapered wide-flange I-beam Cor-Ten steel tripod leg (3 disjoint clean components: top flange, bottom flange, web -> 0 SAT!)."""
    a, b = Vector(p_base), Vector(p_apex)
    axis = (b - a).normalized()
    # In-plane vertical normal (depth direction lies in vertical plane containing leg & Z!)
    side = axis.cross(Vector((0, 0, 1))).normalized()
    up_n = side.cross(axis).normalized()
    if up_n.z < 0:
        up_n = -up_n

    def emit_tapered_bar(off_u0, off_u1, h0, h1, w0, w1):
        # 4 corners at base & 4 corners at apex (CCW looking from base -> apex)
        hw0, hh0 = 0.5 * w0, 0.5 * h0
        hw1, hh1 = 0.5 * w1, 0.5 * h1
        c0 = a + up_n * off_u0
        c1 = b + up_n * off_u1
        b4 = [
            tuple(c0 - side * hw0 - up_n * hh0),
            tuple(c0 + side * hw0 - up_n * hh0),
            tuple(c0 + side * hw0 + up_n * hh0),
            tuple(c0 - side * hw0 + up_n * hh0),
        ]
        t4 = [
            tuple(c1 - side * hw1 - up_n * hh1),
            tuple(c1 + side * hw1 - up_n * hh1),
            tuple(c1 + side * hw1 + up_n * hh1),
            tuple(c1 - side * hw1 + up_n * hh1),
        ]
        mb.prism_quad(b4, t4, "SCPA_CorTen_Steel")

    # Top flange, bottom flange, and cleanly inset central web (10 mm clearance from flange inner faces -> 0 SAT!)
    emit_tapered_bar(0.5 * (depth0 - ft), 0.5 * (depth1 - ft), ft, ft, fw0, fw1)
    emit_tapered_bar(-0.5 * (depth0 - ft), -0.5 * (depth1 - ft), ft, ft, fw0, fw1)
    emit_tapered_bar(0.0, 0.0, depth0 - 2 * ft - 0.020, depth1 - 2 * ft - 0.020, wt, wt)


def build_thrust_buttress(mb_conc, mb_site, foot_uv, dir_to_apex_uv, light_top_reveal=True):
    """Dark weathered charcoal/bronze-slate trapezoidal tripod thrust buttress w/ crisp narrow light top reveal (`official_02`, `sv_01`, `sv_03`!)."""
    fu, fv = foot_uv
    du, dv = dir_to_apex_uv
    L = math.hypot(du, dv)
    ex, ey = du / L, dv / L      # Forward toward apex
    sx, sy = -ey, ex             # Transverse width

    def pt(along, across, z):
        return (fu + ex * along + sx * across, fv + ey * along + sy * across, z)

    # Massive dark charcoal-bronze weathered concrete abutment pier seated cleanly on Z_STAGE + 0.008 (0 SAT!)
    b4 = [pt(-1.75, -0.96, Z_STAGE + 0.008), pt(1.55, -0.96, Z_STAGE + 0.008),
          pt(1.55, 0.96, Z_STAGE + 0.008), pt(-1.75, 0.96, Z_STAGE + 0.008)]
    t4 = [pt(-1.45, -0.60, Z_STAGE + 0.56), pt(0.85, -0.60, Z_STAGE + 2.18),
          pt(0.85, 0.60, Z_STAGE + 2.18), pt(-1.45, 0.60, Z_STAGE + 0.56)]
    mb_conc.prism_quad(b4, t4, "SCPA_Buttress_Dark", skip=("B",))

    # Crisp narrow pale-concrete sloped top saddle reveal along the inclined outer spine (`official_02`!)
    if light_top_reveal:
        rb4 = [pt(-1.44, -0.52, Z_STAGE + 0.57), pt(-0.32, -0.52, Z_STAGE + 1.38),
               pt(-0.32,  0.52, Z_STAGE + 1.38), pt(-1.44,  0.52, Z_STAGE + 0.57)]
        rt4 = [pt(-1.40, -0.48, Z_STAGE + 0.64), pt(-0.30, -0.48, Z_STAGE + 1.44),
               pt(-0.30,  0.48, Z_STAGE + 1.44), pt(-1.40,  0.48, Z_STAGE + 0.64)]
        mb_conc.prism_quad(rb4, rt4, "SCPA_Concrete_Coping", skip=("B",))

    # Steel anchor shoe plate embedded at buttress crown
    sb4 = [pt(-0.30, -0.44, Z_STAGE + 1.46), pt(0.75, -0.44, Z_STAGE + 2.12),
           pt(0.75, 0.44, Z_STAGE + 2.12), pt(-0.30, 0.44, Z_STAGE + 1.46)]
    st4 = [pt(-0.24, -0.40, Z_STAGE + 1.62), pt(0.70, -0.40, Z_STAGE + 2.26),
           pt(0.70, 0.40, Z_STAGE + 2.26), pt(-0.24, 0.40, Z_STAGE + 1.62)]
    mb_conc.prism_quad(sb4, st4, "SCPA_CorTen_Steel", skip=("B",))


def add_railing_segment(mb_metal, p0_uv, p1_uv, z_base, h=1.06, picket_step=0.14):
    """Black vertical-picket wrought-iron terrace guardrail w/ clean 4cm corner insets (0 SAT!)."""
    u0, v0 = p0_uv; u1, v1 = p1_uv
    L = math.hypot(u1 - u0, v1 - v0)
    if L < 0.20:
        return
    # Trim 3.5 cm from each end so adjacent perimeter segments never share coincident posts!
    du, dv = (u1 - u0) / L, (v1 - v0) / L
    u0, v0 = u0 + du * 0.035, v0 + dv * 0.035
    u1, v1 = u1 - du * 0.035, v1 - dv * 0.035
    L = math.hypot(u1 - u0, v1 - v0)
    mb_metal.tube((u0, v0, z_base + h), (u1, v1, z_base + h), 0.022, "SCPA_Iron_Black", segs=6)
    mb_metal.tube((u0, v0, z_base + 0.10), (u1, v1, z_base + 0.10), 0.015, "SCPA_Iron_Black", segs=6)
    n_p = max(2, int(round(L / picket_step)))
    for i in range(n_p + 1):
        t = i / n_p
        u = u0 + (u1 - u0) * t
        v = v0 + (v1 - v0) * t
        is_post = (i == 0 or i == n_p or i % 15 == 0)
        r = 0.020 if is_post else 0.0085
        za = z_base + 0.008 if is_post else z_base + 0.112
        zb = z_base + h - 0.018
        mb_metal.cyl(u, v, za, zb, r, r, 6, "SCPA_Iron_Black", smooth=False)


def add_arborvitae(mb_site, uc, vc, z_base, h=2.15, r=0.52, seed=0):
    """Fine 28-cluster layered dark cedar arborvitae evergreen strictly >= z_base (crisp organic silhouette, zero smooth cones!)."""
    rng = random.Random(seed + 41)
    for ti in range(28):
        fr = ti / 27.0
        rt = r * (1.06 - 0.78 * (fr ** 1.10))
        rz_t = h * (0.125 - 0.055 * fr)
        zt = z_base + rz_t + 0.02 + fr * (h - 2.0 * rz_t - 0.04)
        ang_off = ti * 137.508 + seed * 31.0
        rad_off = rt * 0.46 * (1.0 - 0.65 * fr)
        ox = rad_off * math.cos(math.radians(ang_off))
        oy = rad_off * math.sin(math.radians(ang_off))
        mat = "SCPA_Arborvitae_Dark" if ti % 3 != 0 else "SCPA_Arborvitae_Mid"
        mb_site.ellipsoid(uc + ox, vc + oy, zt, rt * rng.uniform(0.52, 0.76), rt * rng.uniform(0.46, 0.68),
                          rz_t * rng.uniform(0.85, 1.15), mat, segs=9, rings=4, ang_deg=ang_off)


def add_flight_case(mb_furn, mb_metal, uc, vc, zf, du=0.84, dv=0.60, h=0.68, casters=True):
    """Detailed ATA touring road/flight case w/ aluminum edge extrusions, 8 chrome ball corners, butterfly latches, handles & casters!"""
    hu, hv = 0.5 * du, 0.5 * dv
    z0 = zf + (0.09 if casters else 0.008)
    z1 = z0 + h
    mb_furn.box(uc - hu, uc + hu, vc - hv, vc + hv, z0, z1, "SCPA_Iron_Black")
    # Center aluminum lid valance split strip + chrome butterfly latches on front/back
    z_split = z0 + h * 0.74
    mb_metal.box(uc - hu - 0.008, uc + hu + 0.008, vc - hv - 0.008, vc + hv + 0.008, z_split - 0.018, z_split + 0.018, "SCPA_Chrome")
    for su_l in (-0.42 * hu, 0.42 * hu):
        for sv_l in (-hv - 0.014, hv + 0.014):
            mb_metal.box(uc + su_l - 0.036, uc + su_l + 0.036, vc + sv_l - 0.008, vc + sv_l + 0.008, z_split - 0.055, z_split + 0.055, "SCPA_Chrome")
    # Recessed spring pull handles on left/right sides
    for su_h in (-hu - 0.012, hu + 0.012):
        mb_metal.box(uc + su_h - 0.006, uc + su_h + 0.006, vc - 0.065, vc + 0.065, z0 + h * 0.42, z0 + h * 0.54, "SCPA_Chrome")
    # 8 rounded chrome ball corner protectors
    for cu in (-hu, hu):
        for cv in (-hv, hv):
            for cz in (z0 + 0.02, z1 - 0.02):
                mb_metal.ellipsoid(uc + cu, vc + cv, cz, 0.028, 0.028, 0.028, "SCPA_Chrome", segs=8, rings=4)
    if casters:
        for cu in (-hu * 0.76, hu * 0.76):
            for cv in (-hv * 0.72, hv * 0.72):
                mb_metal.cyl(uc + cu, vc + cv, zf + 0.008, z0 - 0.004, 0.032, 0.032, 8, "SCPA_Iron_Black")


def add_organic_bush(mb_site, uc, vc, z_base, rad=0.95, h=1.10, seed=0):
    """Asymmetric multi-lobed evergreen shrub flanking Slayter's front corners (matching official_02!)."""
    ang0 = (seed * 53.0) % 360.0
    ca, sa = math.cos(math.radians(ang0)), math.sin(math.radians(ang0))
    lobes = [
        (0.0, 0.0, 0.48, 0.62, 0.58, 0.46, "SCPA_Arborvitae_Dark", 12),
        (0.35, 0.22, 0.36, 0.45, 0.40, 0.34, "SCPA_Arborvitae_Mid", 38),
        (-0.34, -0.20, 0.38, 0.44, 0.46, 0.35, "SCPA_Arborvitae_Dark", 65),
        (-0.22, 0.36, 0.42, 0.40, 0.38, 0.36, "SCPA_Arborvitae_Mid", 94),
        (0.28, -0.34, 0.32, 0.40, 0.38, 0.30, "SCPA_Arborvitae_Dark", 128),
        (0.06, 0.10, 0.72, 0.38, 0.35, 0.28, "SCPA_Arborvitae_Mid", 160),
        (-0.14, -0.10, 0.66, 0.34, 0.38, 0.28, "SCPA_Arborvitae_Dark", 195),
    ]
    for dx0, dy0, dzf, rxf, ryf, rzf, mat, ang in lobes:
        dx = (dx0 * ca - dy0 * sa) * rad
        dy = (dx0 * sa + dy0 * ca) * rad
        mb_site.ellipsoid(uc + dx, vc + dy, z_base + h * dzf, rad * rxf, rad * ryf, h * rzf,
                          mat, segs=9, rings=4, ang_deg=ang + ang0)


def add_linear_pendant(mb_lum, uc, vc, z_ceil, length=2.4, drop=0.45, axis="U"):
    """Physical matte-black linear LED pendant suspended from ceiling on twin rods."""
    zb = z_ceil - drop
    if axis == "U":
        mb_lum.box(uc - 0.5 * length, uc + 0.5 * length, vc - 0.045, vc + 0.045, zb + 0.015, zb + 0.075, "SCPA_Iron_Black")
        mb_lum.box(uc - 0.5 * length + 0.02, uc + 0.5 * length - 0.02, vc - 0.036, vc + 0.036, zb, zb + 0.012, "SCPA_Light_Warm")
        for sgn in (-1, 1):
            mb_lum.cyl(uc + sgn * (0.42 * length), vc, zb + 0.078, z_ceil - 0.008, 0.008, 0.008, 6, "SCPA_Iron_Black")
    else:
        mb_lum.box(uc - 0.045, uc + 0.045, vc - 0.5 * length, vc + 0.5 * length, zb + 0.015, zb + 0.075, "SCPA_Iron_Black")
        mb_lum.box(uc - 0.036, uc + 0.036, vc - 0.5 * length + 0.02, vc + 0.5 * length - 0.02, zb, zb + 0.012, "SCPA_Light_Warm")
        for sgn in (-1, 1):
            mb_lum.cyl(uc, vc + sgn * (0.42 * length), zb + 0.078, z_ceil - 0.008, 0.008, 0.008, 6, "SCPA_Iron_Black")


def add_ceiling_drum(mb_lum, uc, vc, z_ceil, rad=0.18, cool=False):
    mb_lum.cyl(uc, vc, z_ceil - 0.065, z_ceil - 0.010, rad, rad, 14, "SCPA_Iron_Black")
    mb_lum.cyl(uc, vc, z_ceil - 0.088, z_ceil - 0.068, rad * 0.88, rad * 0.88, 14, "SCPA_Light_Cool" if cool else "SCPA_Light_Warm")


def add_cased_door(mb_trim, axis, wall_c, sc, hw, zf, h=2.16, wall_t=0.16, leaf=True, open_deg=0.0):
    """3-sided architectural interior doorway casing strictly inside reveal (0 SAT!) + optional wood door leaf & brass lever."""
    ht = wall_t * 0.5 + 0.018
    if axis == "U":
        mb_trim.box(sc - hw + 0.008, sc - hw + 0.052, wall_c - ht, wall_c + ht, zf + 0.008, zf + h - 0.055, "SCPA_Trim_White")
        mb_trim.box(sc + hw - 0.052, sc + hw - 0.008, wall_c - ht, wall_c + ht, zf + 0.008, zf + h - 0.055, "SCPA_Trim_White")
        mb_trim.box(sc - hw + 0.008, sc + hw - 0.008, wall_c - ht, wall_c + ht, zf + h - 0.050, zf + h - 0.008, "SCPA_Trim_White")
        if leaf and abs(open_deg) < 1.0:
            mb_trim.box(sc - hw + 0.058, sc + hw - 0.058, wall_c - 0.022, wall_c + 0.022, zf + 0.012, zf + h - 0.058, "SCPA_Wood_Walnut")
            mb_trim.box(sc + hw - 0.18, sc + hw - 0.09, wall_c - 0.052, wall_c + 0.052, zf + 0.98, zf + 1.01, "SCPA_Brass")
    else:
        mb_trim.box(wall_c - ht, wall_c + ht, sc - hw + 0.008, sc - hw + 0.052, zf + 0.008, zf + h - 0.055, "SCPA_Trim_White")
        mb_trim.box(wall_c - ht, wall_c + ht, sc + hw - 0.052, sc + hw - 0.008, zf + 0.008, zf + h - 0.055, "SCPA_Trim_White")
        mb_trim.box(wall_c - ht, wall_c + ht, sc - hw + 0.008, sc + hw - 0.008, zf + h - 0.050, zf + h - 0.008, "SCPA_Trim_White")
        if leaf and abs(open_deg) < 1.0:
            mb_trim.box(wall_c - 0.022, wall_c + 0.022, sc - hw + 0.058, sc + hw - 0.058, zf + 0.012, zf + h - 0.058, "SCPA_Wood_Walnut")
            mb_trim.box(wall_c - 0.052, wall_c + 0.052, sc + hw - 0.18, sc + hw - 0.09, zf + 0.98, zf + 1.01, "SCPA_Brass")


def add_concert_chair(mb, uc, vc, zf, yaw_deg=0.0, seat_mat="SCPA_Fabric_Charcoal"):
    """Wenger-style contoured cushioned concert posture chair w/ splayed tubular steel frame & curved backrest."""
    ca, sa = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))

    def rot(lu, lv):
        return (uc + lu * ca - lv * sa, vc + lu * sa + lv * ca)

    # Splayed tubular steel legs & angled backrest uprights
    for lu, lv in [(-0.19, -0.19), (0.19, -0.19), (0.19, 0.19), (-0.19, 0.19)]:
        p_bot = rot(lu * 1.08, lv * 1.08)
        p_mid = rot(lu, lv)
        mb.tube((*p_bot, zf + 0.006), (*p_mid, zf + 0.44), 0.011, "SCPA_Iron_Black", segs=6)
        if lv < 0:
            p_top = rot(lu, lv - 0.045)
            mb.tube((*p_mid, zf + 0.44), (*p_top, zf + 0.81), 0.011, "SCPA_Iron_Black", segs=6)
    # Softly contoured cushioned seat pan (slightly sloped + smooth waterfall front edge)
    pts_b = [(*rot(lu, lv), zf + 0.442) for lu, lv in [(-0.21, -0.19), (0.21, -0.19), (0.21, 0.21), (-0.21, 0.21)]]
    pts_t = [(*rot(lu, lv), zf + (0.486 if lv > 0 else 0.478)) for lu, lv in [(-0.20, -0.18), (0.20, -0.18), (0.20, 0.20), (-0.20, 0.20)]]
    mb.prism_quad(pts_b, pts_t, seat_mat, smooth_sides=True)
    # Gently curved 3-panel ergonomic backrest (reclined 8 deg, cupped softly around performer's back!)
    bk_xs = [-0.21, -0.09, 0.09, 0.21]
    bk_ys = [-0.195, -0.228, -0.228, -0.195]
    for si in range(3):
        xa, xb = bk_xs[si], bk_xs[si + 1]
        ya, yb = bk_ys[si], bk_ys[si + 1]
        bb = [(*rot(xa, ya - 0.016), zf + 0.61), (*rot(xb, yb - 0.016), zf + 0.61),
              (*rot(xb, yb + 0.016), zf + 0.61), (*rot(xa, ya + 0.016), zf + 0.61)]
        bt = [(*rot(xa, ya - 0.042), zf + 0.83), (*rot(xb, yb - 0.042), zf + 0.83),
              (*rot(xb, yb - 0.010), zf + 0.83), (*rot(xa, ya - 0.010), zf + 0.83)]
        mb.prism_quad(bb, bt, seat_mat, smooth_sides=True)


def add_music_stand(mb, uc, vc, zf, yaw_deg=0.0, mb_art=None, printed_score=False):
    """Black orchestral Manhasset-style metal music stand w/ tripod base, telescopic pole, tilted desk & crisp sheet music."""
    ca, sa = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))
    for i in range(3):
        a = math.radians(yaw_deg + i * 120.0)
        mb.tube((uc, vc, zf + 0.08), (uc + 0.22 * math.cos(a), vc + 0.22 * math.sin(a), zf + 0.012), 0.011, "SCPA_Iron_Black", segs=6)
    mb.cyl(uc, vc, zf + 0.05, zf + 0.96, 0.012, 0.010, 6, "SCPA_Iron_Black", smooth=False)

    def rot(lu, lv, z):
        return (uc + lu * ca - lv * sa, vc + lu * sa + lv * ca, z)

    db = [rot(-0.25, -0.02, zf + 0.92), rot(0.25, -0.02, zf + 0.92), rot(0.25, 0.01, zf + 0.93), rot(-0.25, 0.01, zf + 0.93)]
    dt = [rot(-0.25, 0.14, zf + 1.20), rot(0.25, 0.14, zf + 1.20), rot(0.25, 0.17, zf + 1.21), rot(-0.25, 0.17, zf + 1.21)]
    mb.prism_quad(db, dt, "SCPA_Iron_Black")
    # Crisp printed two-page orchestral score (`SCPA_SheetMusic_Mat`) or ivory score resting slightly proud of desk!
    tgt = mb_art if (printed_score and mb_art is not None) else mb
    smat = "SCPA_SheetMusic_Mat" if printed_score else "SCPA_Ivory"
    tgt.quad(rot(-0.21, -0.032, zf + 0.94), rot(0.21, -0.032, zf + 0.94),
             rot(0.21, 0.125, zf + 1.17), rot(-0.21, 0.125, zf + 1.17),
             smat, uvs=((0, 0), (1, 0), (1, 1), (0, 1)))


def add_concert_grand_piano(mb, uc, vc, zf, yaw_deg=-25.0):
    """Silky-smooth 24-point glossy ebony 9-ft Steinway concert grand piano w/ shared-vertex curved rim, open angled lid, golden harp, strings, music desk, 88-key keyboard, 3 legs, brass lyre & bench!"""
    ca, sa = math.cos(math.radians(yaw_deg)), math.sin(math.radians(yaw_deg))

    def rot(lu, lv, z):
        return (uc + lu * ca - lv * sa, vc + lu * sa + lv * ca, z)

    # Smooth 22-point Steinway S-curve contour (local +lu = width 1.54m, +lv = tail length 2.55m)
    rim_pts = [
        (-0.77, -0.95), (0.00, -0.95), (0.77, -0.95), (0.77, -0.58), (0.77, -0.22),
        (0.74,  0.04), (0.67,  0.26), (0.56,  0.48), (0.47,  0.72), (0.43,  0.98),
        (0.38,  1.22), (0.28,  1.40), (0.12,  1.52), (-0.08, 1.57), (-0.28, 1.56),
        (-0.48, 1.49), (-0.63, 1.36), (-0.73, 1.14), (-0.77, 0.84), (-0.77, 0.42),
        (-0.77, -0.05), (-0.77, -0.50),
    ]
    z_bot, z_top = zf + 0.72, zf + 1.02
    b_ring = [rot(u, v, z_bot) for u, v in rim_pts]
    t_ring = [rot(u, v, z_top) for u, v in rim_pts]
    mb.poly(list(reversed(b_ring)), "SCPA_Piano_Ebony")
    mb.poly(t_ring, "SCPA_Wood_Oak")  # Warm spruce soundboard inside rim!
    # True shared-vertex silky-smooth glossy ebony rim!
    mb.loft_rings([b_ring, t_ring], "SCPA_Piano_Ebony", closed=True, smooth=True)
    # Golden cast-iron Steinway harp plate + diagonal copper bass/treble strings strictly proud of soundboard (+12mm -> 0 SAT!)
    harp_pts = [
        (-0.62, -0.68), (0.60, -0.68), (0.58, -0.18), (0.42, 0.44),
        (0.24, 1.12), (-0.08, 1.38), (-0.48, 1.24), (-0.62, 0.68),
    ]
    mb.poly([rot(u, v, z_top + 0.012) for u, v in harp_pts], "SCPA_Brass")
    for si_str in range(9):
        su_a = -0.52 + si_str * 0.12
        su_b = -0.45 + si_str * 0.09
        sv_b = 1.25 - si_str * 0.14
        mb.tube(rot(su_a, -0.62, z_top + 0.024), rot(su_b, sv_b, z_top + 0.024), 0.004, "SCPA_Copper_Timpani", segs=5)
    # Upright glossy ebony music desk + open ivory concert score behind keyboard!
    mb.prism_quad(
        [rot(-0.44, -0.78, z_top + 0.02), rot(0.44, -0.78, z_top + 0.02), rot(0.44, -0.75, z_top + 0.02), rot(-0.44, -0.75, z_top + 0.02)],
        [rot(-0.44, -0.72, z_top + 0.28), rot(0.44, -0.72, z_top + 0.28), rot(0.44, -0.69, z_top + 0.28), rot(-0.44, -0.69, z_top + 0.28)],
        "SCPA_Piano_Ebony"
    )
    mb.quad(rot(-0.34, -0.79, z_top + 0.04), rot(0.34, -0.79, z_top + 0.04),
            rot(0.34, -0.73, z_top + 0.26), rot(-0.34, -0.73, z_top + 0.26),
            "SCPA_SheetMusic_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))

    # Open angled glossy ebony grand lid propped at 34 deg on brass stick (shared-vertex smooth rim!)
    lid_b, lid_t = [], []
    ang_lid = math.radians(34.0)
    for lu, lv in rim_pts:
        dx_h = lu + 0.77  # Hinged along bass left edge lu = -0.77!
        lx = -0.77 + dx_h * math.cos(ang_lid)
        lz = z_top + 0.025 + dx_h * math.sin(ang_lid)
        lid_b.append(rot(lx, lv, lz))
        lid_t.append(rot(lx - 0.032 * math.sin(ang_lid), lv, lz + 0.032 * math.cos(ang_lid)))
    mb.poly(list(reversed(lid_b)), "SCPA_Piano_Ebony")
    mb.poly(lid_t, "SCPA_Piano_Ebony")
    mb.loft_rings([lid_b, lid_t], "SCPA_Piano_Ebony", closed=True, smooth=True)
    # Brass lid prop stick
    mb.tube(rot(0.55, 0.05, z_top + 0.01), rot(0.32, 0.05, z_top + 0.78), 0.012, "SCPA_Brass", segs=8)

    # 88-key ivory/ebony keyboard ledge at front (lv in [-1.18..-0.95])
    kb_b = [rot(-0.75, -1.20, z_bot + 0.02), rot(0.75, -1.20, z_bot + 0.02), rot(0.75, -0.96, z_bot + 0.02), rot(-0.75, -0.96, z_bot + 0.02)]
    kb_t = [rot(-0.75, -1.20, z_bot + 0.11), rot(0.75, -1.20, z_bot + 0.11), rot(0.75, -0.96, z_bot + 0.11), rot(-0.75, -0.96, z_bot + 0.11)]
    mb.prism_quad(kb_b, kb_t, "SCPA_Piano_Ebony")
    # Ivory white keybed + black sharps
    mb.quad(rot(-0.68, -1.17, z_bot + 0.118), rot(0.68, -1.17, z_bot + 0.118),
            rot(0.68, -1.01, z_bot + 0.118), rot(-0.68, -1.01, z_bot + 0.118), "SCPA_Ivory")
    for ki in range(26):
        if ki % 7 in (2, 6):
            continue
        kx = -0.64 + ki * 0.049
        mb.prism_quad(
            [rot(kx - 0.010, -1.09, z_bot + 0.120), rot(kx + 0.010, -1.09, z_bot + 0.120),
             rot(kx + 0.010, -1.01, z_bot + 0.120), rot(kx - 0.010, -1.01, z_bot + 0.120)],
            [rot(kx - 0.010, -1.09, z_bot + 0.136), rot(kx + 0.010, -1.09, z_bot + 0.136),
             rot(kx + 0.010, -1.01, z_bot + 0.136), rot(kx - 0.010, -1.01, z_bot + 0.136)],
            "SCPA_Piano_Ebony"
        )

    # 3 sturdy tapered ebony legs + brass casters + pedal lyre
    for lu, lv in [(-0.62, -0.82), (0.62, -0.82), (-0.18, 1.25)]:
        p_leg = rot(lu, lv, zf)
        mb.cyl(p_leg[0], p_leg[1], zf + 0.06, z_bot - 0.008, 0.036, 0.058, 10, "SCPA_Piano_Ebony")
        mb.cyl(p_leg[0], p_leg[1], zf + 0.006, zf + 0.056, 0.030, 0.030, 10, "SCPA_Brass")
    # Pedal lyre & 3 brass pedals
    for sx in (-0.10, 0.10):
        mb.tube(rot(sx, -0.62, zf + 0.12), rot(sx, -0.62, z_bot - 0.01), 0.016, "SCPA_Piano_Ebony", segs=6)
    mb.prism_quad(
        [rot(-0.16, -0.68, zf + 0.08), rot(0.16, -0.68, zf + 0.08), rot(0.16, -0.56, zf + 0.08), rot(-0.16, -0.56, zf + 0.08)],
        [rot(-0.16, -0.68, zf + 0.13), rot(0.16, -0.68, zf + 0.13), rot(0.16, -0.56, zf + 0.13), rot(-0.16, -0.56, zf + 0.13)],
        "SCPA_Piano_Ebony"
    )
    for px in (-0.08, 0.0, 0.08):
        mb.tube(rot(px, -0.68, zf + 0.10), rot(px, -0.78, zf + 0.09), 0.012, "SCPA_Brass", segs=6)

    # Upholstered piano bench in front of keyboard
    for lx, ly in [(-0.36, -1.78), (0.36, -1.78), (0.36, -1.44), (-0.36, -1.44)]:
        pl = rot(lx, ly, zf)
        mb.cyl(pl[0], pl[1], zf + 0.006, zf + 0.45, 0.022, 0.028, 8, "SCPA_Piano_Ebony")
    mb.prism_quad(
        [rot(-0.40, -1.82, zf + 0.45), rot(0.40, -1.82, zf + 0.45), rot(0.40, -1.40, zf + 0.45), rot(-0.40, -1.40, zf + 0.45)],
        [rot(-0.40, -1.82, zf + 0.52), rot(0.40, -1.82, zf + 0.52), rot(0.40, -1.40, zf + 0.52), rot(-0.40, -1.40, zf + 0.52)],
        "SCPA_Fabric_Charcoal"
    )


def add_restroom_suite(mb_bath, mb_trim, mb_glass, u0, u1, v0, v1, zf, zc, door_side="E"):
    """4-wall tiled ADA Performer Restroom w/ 2 TRUE 3D hollow recessed porcelain vanity basins, unsplit mirror, floor-pilastered stalls w/ 1 ajar door showing 3D porcelain toilet!"""
    # Slate tile floor (skip B -> 0 SAT!)
    mb_bath.box(u0 + 0.010, u1 - 0.010, v0 + 0.010, v1 - 0.010, zf + 0.008, zf + 0.018, "SCPA_Tile_Slate", skip=("B",))
    # 4-wall subway tile wainscot (Z = zf + 0.022 .. zf + 1.55) split cleanly at doorway!
    mb_bath.box(u0 + 0.012, u1 - 0.012, v1 - 0.038, v1 - 0.012, zf + 0.022, zf + 1.55, "SCPA_Subway_Tile")
    mb_bath.box(u0 + 0.012, u1 - 0.012, v0 + 0.012, v0 + 0.038, zf + 0.022, zf + 1.55, "SCPA_Subway_Tile")
    if door_side == "E":
        mb_bath.box(u0 + 0.012, u0 + 0.038, v0 + 0.045, v1 - 0.045, zf + 0.022, zf + 1.55, "SCPA_Subway_Tile")
        mb_bath.box(u1 - 0.038, u1 - 0.012, v0 + 0.045, v0 + 0.50, zf + 0.022, zf + 1.55, "SCPA_Subway_Tile")
        mb_bath.box(u1 - 0.038, u1 - 0.012, v0 + 1.60, v1 - 0.045, zf + 0.022, zf + 1.55, "SCPA_Subway_Tile")
    else:
        mb_bath.box(u1 - 0.038, u1 - 0.012, v0 + 0.045, v1 - 0.045, zf + 0.022, zf + 1.55, "SCPA_Subway_Tile")
        mb_bath.box(u0 + 0.012, u0 + 0.038, v0 + 0.045, v0 + 0.50, zf + 0.022, zf + 1.55, "SCPA_Subway_Tile")
        mb_bath.box(u0 + 0.012, u0 + 0.038, v0 + 1.60, v1 - 0.045, zf + 0.022, zf + 1.55, "SCPA_Subway_Tile")

    # ADA Twin-Basin Quartz Vanity along South wall (v0 + 0.05 .. v0 + 0.62) w/ Open Knee-Clearance Slanted Walnut Apron, Chrome P-Traps/Supply Pipes & Deep 3D Hollow Porcelain Bowls (`INT-R2-3`!)
    vu0, vu1 = u0 + 0.35, u1 - 0.35
    if vu1 - vu0 > 1.8:
        b1, b2 = vu0 + 0.55, vu1 - 0.55
        basins = [b1, b2]
    else:
        basins = [0.5 * (vu0 + vu1)]
    # Left & right walnut end piers + slanted ADA under-counter walnut knee-clearance apron (zero blotchy solid box!)
    mb_bath.box(vu0, vu0 + 0.10, v0 + 0.05, v0 + 0.58, zf + 0.022, zf + 0.80, "SCPA_Wood_Walnut")
    mb_bath.box(vu1 - 0.10, vu1, v0 + 0.05, v0 + 0.58, zf + 0.022, zf + 0.80, "SCPA_Wood_Walnut")
    mb_bath.prism_quad(
        [(vu0 + 0.105, v0 + 0.05, zf + 0.62), (vu1 - 0.105, v0 + 0.05, zf + 0.62),
         (vu1 - 0.105, v0 + 0.36, zf + 0.62), (vu0 + 0.105, v0 + 0.36, zf + 0.62)],
        [(vu0 + 0.105, v0 + 0.05, zf + 0.80), (vu1 - 0.105, v0 + 0.05, zf + 0.80),
         (vu1 - 0.105, v0 + 0.58, zf + 0.80), (vu0 + 0.105, v0 + 0.58, zf + 0.80)],
        "SCPA_Wood_Walnut"
    )
    # Recessed walnut backsplash trim strip above quartz counter
    mb_bath.box(vu0 - 0.02, vu1 + 0.02, v0 + 0.045, v0 + 0.072, zf + 0.852, zf + 0.94, "SCPA_Quartz_Light")
    # Seamless quartz rim segments cleanly framing each 0.44x0.32m hollow cutout (0 SAT!)
    mb_bath.box(vu0 - 0.02, vu1 + 0.02, v0 + 0.045, v0 + 0.16, zf + 0.806, zf + 0.848, "SCPA_Quartz_Light")
    mb_bath.box(vu0 - 0.02, vu1 + 0.02, v0 + 0.48, v0 + 0.62, zf + 0.806, zf + 0.848, "SCPA_Quartz_Light")
    cur_u = vu0 - 0.02
    for bu in basins:
        mb_bath.box(cur_u, bu - 0.22, v0 + 0.166, v0 + 0.474, zf + 0.806, zf + 0.848, "SCPA_Quartz_Light")
        # Deep 3D hollow recessed porcelain basin (Z = zf + 0.64 .. zf + 0.844!)
        mb_bath.box(bu - 0.215, bu + 0.215, v0 + 0.170, v0 + 0.470, zf + 0.64, zf + 0.665, "SCPA_Porcelain")
        mb_bath.box(bu - 0.215, bu - 0.195, v0 + 0.170, v0 + 0.470, zf + 0.665, zf + 0.844, "SCPA_Porcelain")
        mb_bath.box(bu + 0.195, bu + 0.215, v0 + 0.170, v0 + 0.470, zf + 0.665, zf + 0.844, "SCPA_Porcelain")
        mb_bath.box(bu - 0.195, bu + 0.195, v0 + 0.170, v0 + 0.190, zf + 0.665, zf + 0.844, "SCPA_Porcelain")
        mb_bath.box(bu - 0.195, bu + 0.195, v0 + 0.450, v0 + 0.470, zf + 0.665, zf + 0.844, "SCPA_Porcelain")
        # Crisp chrome drain flange + arched gooseneck chrome faucet + lever handle
        mb_trim.cyl(bu, v0 + 0.32, zf + 0.668, zf + 0.676, 0.028, 0.028, 12, "SCPA_Iron_Black")
        mb_trim.cyl(bu, v0 + 0.11, zf + 0.852, zf + 1.03, 0.015, 0.013, 10, "SCPA_Chrome")
        mb_trim.tube((bu, v0 + 0.11, zf + 1.03), (bu, v0 + 0.20, zf + 1.08), 0.012, "SCPA_Chrome", segs=8)
        mb_trim.tube((bu, v0 + 0.20, zf + 1.08), (bu, v0 + 0.27, zf + 1.01), 0.011, "SCPA_Chrome", segs=8)
        # Exposed brushed-chrome ADA P-trap & twin hot/cold supply risers under each sink!
        mb_trim.cyl(bu, v0 + 0.32, zf + 0.42, zf + 0.635, 0.022, 0.022, 10, "SCPA_Chrome")
        mb_trim.tube((bu, v0 + 0.32, zf + 0.43), (bu, v0 + 0.06, zf + 0.46), 0.022, "SCPA_Chrome", segs=10)
        for sp_off in (-0.11, 0.11):
            mb_trim.cyl(bu + sp_off, v0 + 0.14, zf + 0.46, zf + 0.635, 0.009, 0.009, 8, "SCPA_Chrome")
            mb_trim.tube((bu + sp_off, v0 + 0.14, zf + 0.46), (bu + sp_off, v0 + 0.06, zf + 0.46), 0.009, "SCPA_Chrome", segs=8)
        cur_u = bu + 0.22
    mb_bath.box(cur_u, vu1 + 0.02, v0 + 0.166, v0 + 0.474, zf + 0.806, zf + 0.848, "SCPA_Quartz_Light")

    # Wide unsplit walnut-framed mirror + overhead LED vanity bar + chrome soap pumps!
    mb_bath.box(vu0 + 0.05, vu1 - 0.05, v0 + 0.045, v0 + 0.075, zf + 1.05, zf + 2.02, "SCPA_Wood_Walnut")
    mb_bath.quad((vu0 + 0.10, v0 + 0.082, zf + 1.10), (vu1 - 0.10, v0 + 0.082, zf + 1.10),
                 (vu1 - 0.10, v0 + 0.082, zf + 1.97), (vu0 + 0.10, v0 + 0.082, zf + 1.97), "SCPA_Mirror")
    mb_trim.box(vu0 + 0.15, vu1 - 0.15, v0 + 0.05, v0 + 0.13, zf + 2.08, zf + 2.16, "SCPA_Light_Warm")
    for bu in basins:
        mb_trim.cyl(bu + 0.19, v0 + 0.14, zf + 0.852, zf + 0.96, 0.022, 0.022, 8, "SCPA_Chrome")
    # Stainless paper towel dispenser & brushed-black waste bin mounted cleanly on ADJACENT outer side wall (clear of mirror corner!)
    if door_side == "E":
        mb_trim.box(u0 + 0.042, u0 + 0.16, v0 + 1.05, v0 + 1.38, zf + 1.16, zf + 1.56, "SCPA_Chrome")
        mb_bath.box(u0 + 0.055, u0 + 0.30, v0 + 1.04, v0 + 1.40, zf + 0.024, zf + 0.58, "SCPA_Iron_Black")
    else:
        mb_trim.box(u1 - 0.16, u1 - 0.042, v0 + 1.05, v0 + 1.38, zf + 1.16, zf + 1.56, "SCPA_Chrome")
        mb_bath.box(u1 - 0.30, u1 - 0.055, v0 + 1.04, v0 + 1.40, zf + 0.024, zf + 0.58, "SCPA_Iron_Black")

    # 2 Commercial Floor-Pilastered Toilet Stalls along North wall w/ continuous chrome headrail & 1 door swung WIDE 78 deg OUTWARD (full view of 3D porcelain toilet & grab bars!)
    su_mid = 0.5 * (u0 + u1)
    mb_trim.box(u0 + 0.06, u1 - 0.06, v1 - 1.55, v1 - 1.49, zf + 2.085, zf + 2.135, "SCPA_Chrome")
    stalls = [(u0 + 0.06, su_mid - 0.03, True), (su_mid + 0.03, u1 - 0.06, False)]
    for idx_st, (sa, sb, ajar) in enumerate(stalls):
        mb_bath.box(sa, sa + 0.14, v1 - 1.55, v1 - 1.49, zf + 0.022, zf + 2.08, "SCPA_Stall_Slate")
        mb_bath.box(sb - 0.14, sb, v1 - 1.55, v1 - 1.49, zf + 0.022, zf + 2.08, "SCPA_Stall_Slate")
        if idx_st == 0:
            mb_bath.box(su_mid - 0.025, su_mid + 0.025, v1 - 1.48, v1 - 0.05, zf + 0.24, zf + 1.96, "SCPA_Stall_Slate")
        dw = (sb - 0.16) - (sa + 0.16)
        if ajar:
            # Swing WIDE 78 deg OUTWARD (-V) from left pilaster -> wide unobstructed sightline to 3D toilet, flush valve & ADA grab bars!
            ang = math.radians(-78.0)
            p_h = (sa + 0.16, v1 - 1.52)
            p_e = (p_h[0] + dw * math.cos(ang), p_h[1] + dw * math.sin(ang))
            nx, ny = -0.022 * math.sin(ang), 0.022 * math.cos(ang)
            mb_bath.prism_quad(
                [(p_h[0] - nx, p_h[1] - ny, zf + 0.26), (p_e[0] - nx, p_e[1] - ny, zf + 0.26),
                 (p_e[0] + nx, p_e[1] + ny, zf + 0.26), (p_h[0] + nx, p_h[1] + ny, zf + 0.26)],
                [(p_h[0] - nx, p_h[1] - ny, zf + 1.94), (p_e[0] - nx, p_e[1] - ny, zf + 1.94),
                 (p_e[0] + nx, p_e[1] + ny, zf + 1.94), (p_h[0] + nx, p_h[1] + ny, zf + 1.94)],
                "SCPA_Stall_Slate"
            )
            # Chrome barrel hinges + slide latch + coat hook on ajar door
            for hz in (zf + 0.52, zf + 1.66):
                mb_trim.cyl(p_h[0], p_h[1], hz - 0.04, hz + 0.04, 0.016, 0.016, 8, "SCPA_Chrome")
            p_lt = (p_h[0] + (dw - 0.08) * math.cos(ang), p_h[1] + (dw - 0.08) * math.sin(ang))
            mb_trim.cyl(p_lt[0] + nx * 1.4, p_lt[1] + ny * 1.4, zf + 1.06, zf + 1.14, 0.018, 0.018, 8, "SCPA_Chrome")
            p_hk = (p_h[0] + 0.50 * dw * math.cos(ang), p_h[1] + 0.50 * dw * math.sin(ang))
            mb_trim.cyl(p_hk[0] + nx * 1.5, p_hk[1] + ny * 1.5, zf + 1.68, zf + 1.75, 0.012, 0.012, 8, "SCPA_Chrome")
        else:
            mb_bath.box(sa + 0.16, sb - 0.16, v1 - 1.54, v1 - 1.50, zf + 0.26, zf + 1.94, "SCPA_Stall_Slate")
        tu = 0.5 * (sa + sb)
        mb_bath.cyl(tu, v1 - 0.44, zf + 0.022, zf + 0.39, 0.13, 0.17, 16, "SCPA_Porcelain")
        mb_bath.ellipsoid(tu, v1 - 0.47, zf + 0.41, 0.18, 0.21, 0.055, "SCPA_Porcelain", segs=16, rings=6)
        mb_bath.box(tu - 0.20, tu + 0.20, v1 - 0.28, v1 - 0.08, zf + 0.40, zf + 0.80, "SCPA_Porcelain")
        mb_trim.tube((tu - 0.18, v1 - 0.29, zf + 0.72), (tu - 0.25, v1 - 0.29, zf + 0.72), 0.010, "SCPA_Chrome", segs=6)  # Flush lever!
        mb_trim.tube((tu - 0.42, v1 - 0.10, zf + 0.88), (tu + 0.42, v1 - 0.10, zf + 0.88), 0.016, "SCPA_Chrome", segs=8)
        mb_trim.tube((sa + 0.06, v1 - 1.15, zf + 0.88), (sa + 0.06, v1 - 0.20, zf + 0.88), 0.016, "SCPA_Chrome", segs=8)  # Side ADA grab bar!
        mb_trim.cyl(sa + 0.07, v1 - 0.65, zf + 0.64, zf + 0.78, 0.055, 0.055, 10, "SCPA_Chrome")


# ---------------------------------------------------------------------------
# Main Slayter Center Builder
# ---------------------------------------------------------------------------
def build_slayter_center():
    # Reset scene cleanly
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.name = SCENE_NAME
    scene.render.engine = "CYCLES"

    # Neutral World (no external HDRI!)
    w = bpy.data.worlds.new("SCPA_World")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.04, 0.04, 0.045, 1.0)
        bg.inputs["Strength"].default_value = 0.2
    scene.world = w

    col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    col.objects.link(root)

    build_materials()

    # Organized logical procedural PBR mesh groups
    mb_podium = MeshBuilder("SCPA_Ext_Fieldstone_Podium")
    mb_site   = MeshBuilder("SCPA_Site_Turf_Shrubs_Apron")
    mb_shell  = MeshBuilder("SCPA_Ext_Canopy_Cloud_Shell")
    mb_tripod = MeshBuilder("SCPA_Ext_CorTen_Tripod_Cables")
    mb_stelae = MeshBuilder("SCPA_Ext_Stelae_Monoliths")
    mb_glass  = MeshBuilder("SCPA_Ext_DalleDeVerre_Glass")
    mb_metal  = MeshBuilder("SCPA_Ext_Railings_Trim_Plaque")
    mb_stage  = MeshBuilder("SCPA_Int_Stage_Concert_Props")
    mb_floor  = MeshBuilder("SCPA_Int_Slabs_Ceilings")
    mb_part   = MeshBuilder("SCPA_Int_Backstage_Partitions")
    mb_furn   = MeshBuilder("SCPA_Int_Backstage_Furnishings")
    mb_bath   = MeshBuilder("SCPA_Int_Performer_Restrooms")
    mb_lum    = MeshBuilder("SCPA_Int_Luminaires")
    mb_art    = MeshBuilder("SCPA_Art_Plaques_Posters")

    # =========================================================================
    # 1. MONUMENTAL BATTERED FIELDSTONE LOWER-LEVEL PODIUM (EXACT FID 228!)
    # =========================================================================
    # Outer FID 228 base perimeter at Z = 0.0 (battered inward 0.36 m at Z = Z_STAGE = 3.85 m!)
    # Rear wall: v = -16.22, u in [-14.23, +14.23], with 3 REAL recessed walkout backstage doors!
    # Door openings in Rear SE Wall (sv_01, sv_02, sv_04!):
    #   Center double loading doors: u in [-1.45, +1.45], Z in [0.05, 2.38]
    #   Left single service door:    u in [-6.55, -5.45], Z in [0.05, 2.20]
    #   Right single service door:   u in [+5.45, +6.55], Z in [0.05, 2.20]
    # Build rear wall as clean battered trapezoidal masonry pier sections + recessed door reveals (0 SAT!)
    rear_ops = [(-6.55, -5.45, 0.05, 2.20), (-1.45, 1.45, 0.05, 2.38), (5.45, 6.55, 0.05, 2.20)]

    def emit_battered_rear_panel(ua, ub, za, zb, skip=()):
        # Outer face batters from v=-16.22 at z=0 to v=-15.86 at z=3.85; inner wall face vertical at v=-15.52!
        v_out_a = -16.22 + 0.36 * (za / Z_STAGE)
        v_out_b = -16.22 + 0.36 * (zb / Z_STAGE)
        v_in = -15.52
        b4 = [(ua, v_out_a, za), (ub, v_out_a, za), (ub, v_in, za), (ua, v_in, za)]
        t4 = [(ua, v_out_b, zb), (ub, v_out_b, zb), (ub, v_in, zb), (ua, v_in, zb)]
        mb_podium.prism_quad(b4, t4, "SCPA_Fieldstone", skip=skip)

    # Disjoint grid strips across rear SE wall (u in [-14.23, +14.23], Z in [0.0, 3.85])
    ru_cuts = [-14.23, -6.55, -5.45, -1.45, 1.45, 5.45, 6.55, 14.23]
    rz_cuts = [0.0, 2.20, 2.38, Z_STAGE]
    for iz in range(len(rz_cuts) - 1):
        za, zb = rz_cuts[iz], rz_cuts[iz + 1]
        for iu in range(len(ru_cuts) - 1):
            ua, ub = ru_cuts[iu], ru_cuts[iu + 1]
            um, zm = 0.5 * (ua + ub), 0.5 * (za + zb)
            if any(oa < um < ob and oza < zm < ozb for oa, ob, oza, ozb in rear_ops):
                continue
            emit_battered_rear_panel(ua, ub, za, zb, skip=("B",) if za < 0.01 else ())

    # Deep-recessed rear steel walkout doors, pale concrete lintels, dark-bronze frames, paneled double loading doors & HVAC louvers (`sv_01`, `sv_02`, `sv_04`!)
    for idx_d, (da, db, dza, dzb) in enumerate(rear_ops):
        # Pale concrete lintel seated cleanly in stone reveal
        v_l = -16.22 + 0.36 * (dzb / Z_STAGE)
        mb_podium.box(da - 0.14, db + 0.14, v_l - 0.03, -15.56, dzb + 0.008, dzb + 0.22, "SCPA_Concrete_Coping")
        # Deeply recessed dark-steel frame jambs & header (v = -15.78..-15.54)
        mb_metal.box(da + 0.012, da + 0.082, -15.78, -15.54, dza, dzb - 0.008, "SCPA_Iron_Black")
        mb_metal.box(db - 0.082, db - 0.012, -15.78, -15.54, dza, dzb - 0.008, "SCPA_Iron_Black")
        mb_metal.box(da + 0.088, db - 0.088, -15.78, -15.54, dzb - 0.074, dzb - 0.008, "SCPA_Iron_Black")
        if idx_d == 1:
            # Deeply recessed double equipment loading doors w/ center astragal, pressed-steel upper/lower inset panels, kickplates & panic bars (`sv_01`!)
            dm = 0.5 * (da + db)
            mb_metal.box(da + 0.090, dm - 0.014, -15.62, -15.56, dza + 0.010, dzb - 0.080, "SCPA_Door_Steel_Gray")
            mb_metal.box(dm + 0.014, db - 0.090, -15.62, -15.56, dza + 0.010, dzb - 0.080, "SCPA_Door_Steel_Gray")
            mb_metal.box(dm - 0.012, dm + 0.012, -15.65, -15.622, dza + 0.010, dzb - 0.080, "SCPA_Iron_Black")  # Astragal
            for la, lb in [(da + 0.22, dm - 0.14), (dm + 0.14, db - 0.22)]:
                # Recessed pressed-steel panel frame trim & stainless kickplate
                mb_metal.box(la, lb, -15.64, -15.628, dza + 1.25, dzb - 0.22, "SCPA_Stall_Slate")
                mb_metal.box(la, lb, -15.64, -15.628, dza + 0.34, dza + 0.92, "SCPA_Stall_Slate")
                mb_metal.box(la - 0.08, lb + 0.08, -15.635, -15.626, dza + 0.018, dza + 0.24, "SCPA_Chrome")
                mb_metal.tube((la + 0.06, -15.68, dza + 1.06), (lb - 0.06, -15.68, dza + 1.06), 0.015, "SCPA_Chrome", segs=6)
        else:
            mb_metal.box(da + 0.090, db - 0.090, -15.62, -15.56, dza + 0.010, dzb - 0.080, "SCPA_Door_Steel_Gray")
            mb_metal.box(da + 0.14, db - 0.14, -15.635, -15.626, dza + 0.018, dza + 0.24, "SCPA_Chrome")
            mb_metal.box(db - 0.26, db - 0.15, -15.68, -15.63, dza + 0.96, dza + 1.08, "SCPA_Iron_Black")
            mb_metal.box(db - 0.28, db - 0.16, -15.70, -15.682, dza + 0.99, dza + 1.02, "SCPA_Chrome")

    # Rear SE louvered HVAC vents (w/ crisp horizontal blades!) & dark wrought-iron bike rack (`sv_01` & `sv_04` — NO invented rear wall plaque!)
    for lu in (-3.6, 3.6, 9.2):
        v_lv = -16.22 + 0.36 * (2.65 / Z_STAGE)
        mb_metal.box(lu - 0.40, lu + 0.40, v_lv - 0.04, v_lv + 0.04, 2.35, 2.95, "SCPA_Iron_Black")
        for bi in range(6):
            zb_l = 2.40 + bi * 0.09
            mb_metal.box(lu - 0.36, lu + 0.36, v_lv - 0.06, v_lv - 0.042, zb_l, zb_l + 0.032, "SCPA_Door_Steel_Gray")
    # Seal both rear battered fieldstone corners cleanly where flank walls meet rear wall (0 corner notch & 0 SAT!)
    for sgn in (-1.0, 1.0):
        u_a, u_b = sorted([sgn * 14.23, sgn * 14.56])
        mb_podium.prism_quad(
            [(sgn * 14.24, -16.20, Z_GND), (sgn * 14.58, -15.22, Z_GND), (sgn * 14.00, -15.22, Z_GND), (sgn * 13.75, -15.52, Z_GND)] if sgn > 0 else
            [(-14.58, -15.22, Z_GND), (-14.24, -16.20, Z_GND), (-13.75, -15.52, Z_GND), (-14.00, -15.22, Z_GND)],
            [(sgn * 13.94, -15.86, Z_STAGE - 0.008), (sgn * 14.24, -15.22, Z_STAGE - 0.008), (sgn * 13.86, -15.22, Z_STAGE - 0.008), (sgn * 13.75, -15.52, Z_STAGE - 0.008)] if sgn > 0 else
            [(-14.24, -15.22, Z_STAGE - 0.008), (-13.94, -15.86, Z_STAGE - 0.008), (-13.75, -15.52, Z_STAGE - 0.008), (-13.86, -15.22, Z_STAGE - 0.008)],
            "SCPA_Fieldstone", skip=("B", "T")
        )
    # Wrought-iron bike rack near left rear door (`sv_01`!)
    mb_metal.box(-9.2, -7.2, -16.85, -16.25, 0.010, 0.045, "SCPA_Iron_Black")
    for bu in (-9.0, -8.55, -8.1, -7.65, -7.2):
        mb_metal.cyl(bu, -16.55, 0.048, 0.76, 0.014, 0.014, 6, "SCPA_Iron_Black")
    mb_metal.tube((-9.05, -16.55, 0.76), (-7.15, -16.55, 0.76), 0.015, "SCPA_Iron_Black", segs=6)

    # Rear Stadium Ave concrete entry apron & sidewalk leading straight to center loading doors (sv_02!)
    mb_site.box(-7.2, 7.2, -17.80, -16.24, 0.004, 0.048, "SCPA_Concrete_Forecourt", skip=("B",))
    mb_site.box(-2.4, 2.4, -20.50, -17.82, 0.004, 0.048, "SCPA_Concrete_Forecourt", skip=("B",))

    # Flanking SW (West) & East flaring battered fieldstone retaining walls cleanly butting rear & front walls (0 SAT!)
    for sgn in (-1.0, 1.0):
        # Start flank wall cleanly North of rear wall (v = -15.48 -> +15.56) along exact FID 228 flare line!
        def fid_u(vv):
            return sgn * (14.23 + ((vv + 16.22) / 32.44) * (25.40 - 14.23))
        p0_b = (fid_u(-15.20), -15.20); p1_b = (fid_u(15.50), 15.50)
        du_w, dv_w = p1_b[0] - p0_b[0], p1_b[1] - p0_b[1]
        Lw = math.hypot(du_w, dv_w)
        nx_in = -sgn * abs(dv_w / Lw)
        ny_in = abs(du_w / Lw) * (-1.0)
        t_in = 0.72
        b4 = [
            (p0_b[0], p0_b[1], Z_GND),
            (p1_b[0], p1_b[1], Z_GND),
            (p1_b[0] + nx_in * t_in, p1_b[1] + ny_in * t_in, Z_GND),
            (p0_b[0] + nx_in * t_in, p0_b[1] + ny_in * t_in, Z_GND),
        ]
        t4 = [
            (p0_b[0] + nx_in * 0.36, p0_b[1] + ny_in * 0.36, Z_STAGE),
            (p1_b[0] + nx_in * 0.36, p1_b[1] + ny_in * 0.36, Z_STAGE),
            (p1_b[0] + nx_in * t_in, p1_b[1] + ny_in * t_in, Z_STAGE),
            (p0_b[0] + nx_in * t_in, p0_b[1] + ny_in * t_in, Z_STAGE),
        ]
        if sgn < 0:
            b4 = [b4[1], b4[0], b4[3], b4[2]]
            t4 = [t4[1], t4[0], t4[3], t4[2]]
        mb_podium.prism_quad(b4, t4, "SCPA_Fieldstone", skip=("B",))

        # Front wing return wall (u = ±25.40 -> ±18.02 at v = +16.22) & step-out wall (u = ±17.44 -> ±12.88 at v = +18.58)!
        u_a, u_b = sorted([sgn * 25.40, sgn * 18.02])
        mb_podium.prism_quad(
            [(u_a, 15.60, Z_GND), (u_b, 15.60, Z_GND), (u_b, 16.22, Z_GND), (u_a, 16.22, Z_GND)],
            [(u_a, 15.60, Z_STAGE), (u_b, 15.60, Z_STAGE), (u_b, 16.08, Z_STAGE), (u_a, 16.08, Z_STAGE)],
            "SCPA_Fieldstone", skip=("B",)
        )
        u_ja, u_jb = sorted([sgn * 18.00, sgn * 17.46])
        mb_podium.box(u_ja, u_jb, 16.12, 18.58, Z_GND, Z_STAGE, "SCPA_Fieldstone", skip=("B",))
        u_ia, u_ib = sorted([sgn * 17.44, sgn * 12.88])
        mb_podium.prism_quad(
            [(u_ia, 17.96, Z_GND), (u_ib, 17.96, Z_GND), (u_ib, 18.58, Z_GND), (u_ia, 18.58, Z_GND)],
            [(u_ia, 17.96, Z_STAGE), (u_ib, 17.96, Z_STAGE), (u_ib, 18.46, Z_STAGE), (u_ia, 18.46, Z_STAGE)],
            "SCPA_Fieldstone", skip=("B",)
        )
        u_ca, u_cb = sorted([sgn * 12.88, sgn * 12.38])
        mb_podium.box(u_ca, u_cb, 10.20, 17.94, Z_FORE - 0.15, Z_STAGE, "SCPA_Fieldstone")

        # Flanking 5-Step Concrete Wing Stairway descending from Terrace (Z_STAGE=3.85) down to Forecourt (Z_FORE=2.93) (`official_02`!)
        u_sa, u_sb = sorted([sgn * 15.60, sgn * 13.10])
        for st_i in range(5):
            st_z1 = Z_FORE + (st_i + 1) * ((Z_STAGE - Z_FORE) / 5.0)
            st_v0 = 18.60 + (4 - st_i) * 0.34
            st_v1 = st_v0 + 0.33
            mb_podium.box(u_sa, u_sb, st_v0, st_v1, Z_FORE - 0.10, st_z1, "SCPA_Concrete_Coping")
        for hu in (u_sa + 0.08, u_sb - 0.08):
            mb_metal.cyl(hu, 18.62, Z_STAGE + 0.008, Z_STAGE + 0.96, 0.016, 0.016, 6, "SCPA_Iron_Black")
            mb_metal.cyl(hu, 20.15, Z_FORE + 0.008, Z_FORE + 0.96, 0.016, 0.016, 6, "SCPA_Iron_Black")
            mb_metal.tube((hu, 18.62, Z_STAGE + 0.94), (hu, 20.15, Z_FORE + 0.94), 0.018, "SCPA_Iron_Black", segs=6)

    # Pale Concrete Coping Cap + Continuous Black Wrought-Iron Perimeter Guardrail (strictly disjoint corners -> 0 SAT!)
    mb_podium.box(-14.08, 14.08, -15.92, -15.44, Z_STAGE + 0.008, Z_COPING_TOP, "SCPA_Concrete_Coping")
    add_railing_segment(mb_metal, (-13.85, -15.68), (13.85, -15.68), Z_COPING_TOP)
    for sgn in (-1.0, 1.0):
        # Flank coping cleanly trimmed between rear coping (v=-15.42) & front wing coping (v=15.54)!
        p0_t = (sgn * 14.25, -15.15); p1_t = (sgn * 24.75, 15.45)
        du_w, dv_w = p1_t[0] - p0_t[0], p1_t[1] - p0_t[1]
        Lw = math.hypot(du_w, dv_w)
        nx_in, ny_in = -sgn * abs(dv_w / Lw), -abs(du_w / Lw)
        c_pts = [
            (p0_t[0] - nx_in * 0.04, p0_t[1] - ny_in * 0.04),
            (p1_t[0] - nx_in * 0.04, p1_t[1] - ny_in * 0.04),
            (p1_t[0] + nx_in * 0.44, p1_t[1] + ny_in * 0.44),
            (p0_t[0] + nx_in * 0.44, p0_t[1] + ny_in * 0.44),
        ]
        if sgn < 0:
            c_pts = [c_pts[1], c_pts[0], c_pts[3], c_pts[2]]
        mb_podium.prism_quad([(u, v, Z_STAGE + 0.008) for u, v in c_pts],
                             [(u, v, Z_COPING_TOP) for u, v in c_pts], "SCPA_Concrete_Coping")
        add_railing_segment(mb_metal,
                            (p0_t[0] + nx_in * 0.20, p0_t[1] + ny_in * 0.20),
                            (p1_t[0] + nx_in * 0.20, p1_t[1] + ny_in * 0.20), Z_COPING_TOP)
        u_a, u_b = sorted([sgn * 25.00, sgn * 17.80])
        mb_podium.box(u_a, u_b, 15.56, 16.14, Z_STAGE + 0.008, Z_COPING_TOP, "SCPA_Concrete_Coping")
        add_railing_segment(mb_metal, (sgn * 24.75, 15.85), (sgn * 17.85, 15.85), Z_COPING_TOP)
        u_ia, u_ib = sorted([sgn * 17.44, sgn * 15.64])
        mb_podium.box(u_ia, u_ib, 17.92, 18.52, Z_STAGE + 0.008, Z_COPING_TOP, "SCPA_Concrete_Coping")
        add_railing_segment(mb_metal, (sgn * 17.40, 18.22), (sgn * 15.70, 18.22), Z_COPING_TOP)

    # Upper Terrace Concrete Deck & Performance Stage Slab (`Z_STAGE = 3.85 m`, cleanly notched for the 2 rear backstage stairwells!)
    # Flaring polygon deck (Z = 3.55..3.85 m, leaving clean 3.45 m lower-level ceiling below!)
    def emit_stage_terrace_slab():
        # Main trapezoidal terrace deck (v in [-15.48, +10.20]) + left/right front wing terraces (v in [+10.20, +15.58])!
        # Left & right backstage stair shaft openings behind rear stelae: u in [±7.2, ±9.0], v in [-9.0, -4.6]
        # Split cleanly into non-overlapping horizontal strips in v -> 0 SAT!
        # Strip 1: Rear terrace strip behind stairs (v in [-15.48, -9.02])
        def flank_u(v):
            t = (v + 16.22) / 32.44
            return 14.23 + t * (25.40 - 14.23) - 0.72
        strips = [(-15.48, -9.02, None), (-9.02, -4.58, (7.15, 9.05)), (-4.58, 10.20, None)]
        for va, vb, notch in strips:
            ua0, ub0 = flank_u(va), flank_u(vb)
            if notch is None:
                b4 = [(-ua0, va, 3.52), (ua0, va, 3.52), (ub0, vb, 3.52), (-ub0, vb, 3.52)]
                t4 = [(-ua0, va, Z_STAGE), (ua0, va, Z_STAGE), (ub0, vb, Z_STAGE), (-ub0, vb, Z_STAGE)]
                mb_floor.prism_quad(b4, t4, "SCPA_Concrete_Stage")
            else:
                na, nb = notch
                # Center strip [-na, +na]
                mb_floor.box(-na, na, va, vb, 3.52, Z_STAGE, "SCPA_Concrete_Stage")
                # Outer left/right strips past stairwells
                for sgn in (-1.0, 1.0):
                    p_b = [(sgn * nb, va, 3.52), (sgn * ua0, va, 3.52), (sgn * ub0, vb, 3.52), (sgn * nb, vb, 3.52)]
                    p_t = [(sgn * nb, va, Z_STAGE), (sgn * ua0, va, Z_STAGE), (sgn * ub0, vb, Z_STAGE), (sgn * nb, vb, Z_STAGE)]
                    if sgn < 0:
                        p_b = [p_b[1], p_b[0], p_b[3], p_b[2]]
                        p_t = [p_t[1], p_t[0], p_t[3], p_t[2]]
                    mb_floor.prism_quad(p_b, p_t, "SCPA_Concrete_Stage")
        # Front wing terraces flanking the lower forecourt (v in [10.22, 15.58], u in [±12.90..±flank_u(v)])
        for sgn in (-1.0, 1.0):
            ua0, ub0 = flank_u(10.22), flank_u(15.58)
            pb = [(sgn * 12.90, 10.22, 3.52), (sgn * ua0, 10.22, 3.52), (sgn * ub0, 15.58, 3.52), (sgn * 12.90, 15.58, 3.52)]
            pt = [(sgn * 12.90, 10.22, Z_STAGE), (sgn * ua0, 10.22, Z_STAGE), (sgn * ub0, 15.58, Z_STAGE), (sgn * 12.90, 15.58, Z_STAGE)]
            if sgn < 0:
                pb = [pb[1], pb[0], pb[3], pb[2]]
                pt = [pt[1], pt[0], pt[3], pt[2]]
            mb_floor.prism_quad(pb, pt, "SCPA_Concrete_Stage")
            u_ia, u_ib = sorted([sgn * 12.90, sgn * 17.42])
            mb_floor.box(u_ia, u_ib, 15.60, 17.93, 3.52, Z_STAGE, "SCPA_Concrete_Stage")

        # Recessed Dark-Charcoal Stage Front Riser Skirt + Overhanging Stage Lip (`official_02_wikimedia_2016.jpg`!, 0 SAT!)
        mb_podium.box(-12.36, 12.36, 9.85, 10.12, Z_FORE + 0.008, 3.74, "SCPA_Stage_Skirt_Dark")
        mb_podium.box(-12.36, 12.36, 10.21, 10.46, 3.74, Z_STAGE, "SCPA_Concrete_Stage")

        # Curved Gray Brushed-Concrete Front Forecourt Apron (`Z_FORE = 2.93 m`, arcing smoothly from v=10.14 to v=22.33!)
        n_arc = 16
        arc_u = [-12.36 + 24.72 * i / n_arc for i in range(n_arc + 1)]
        arc_v = [20.15 + 2.18 * math.cos(0.5 * math.pi * (u / 12.36)) for u in arc_u]
        for i in range(n_arc):
            u0_a, u1_a = arc_u[i], arc_u[i + 1]
            v0_a, v1_a = arc_v[i], arc_v[i + 1]
            mb_site.prism_quad(
                [(u0_a, 10.14, Z_FORE - 0.18), (u1_a, 10.14, Z_FORE - 0.18), (u1_a, v1_a, Z_FORE - 0.18), (u0_a, v0_a, Z_FORE - 0.18)],
                [(u0_a, 10.14, Z_FORE), (u1_a, 10.14, Z_FORE), (u1_a, v1_a, Z_FORE), (u0_a, v0_a, Z_FORE)],
                "SCPA_Concrete_Forecourt", skip=("B",)
            )

    emit_stage_terrace_slab()

    # =========================================================================
    # 2. INTEGRATED VERDANT SLAYTER HILL TURF EMBANKMENT & CONICAL ARBORVITAE SHRUBS
    # (Seamlessly grounds the Z_FORE=2.93m uphill forecourt down to Z=0.0 campus ground!)
    # =========================================================================
    # Smooth curved green grass hillside apron wrapping front curved forecourt & tapering gently down flanks to Z=0.0!
    # Stays tightly around FID 228 so it looks natural from every single angle (front, flanks, rear & aerial!).
    n_turf = 28
    # Smooth monotonic 36-point contour wrapping front forecourt & flanks w/ smooth outward normals (ZERO pinch creases below stairs & tightened uphill footprint!)
    def sample_poly(pts, subs=3):
        out = []
        for idx_s in range(len(pts) - 1):
            a, b = pts[idx_s], pts[idx_s + 1]
            for k in range(subs):
                t = k / subs
                out.append((a[0] * (1 - t) + b[0] * t, a[1] * (1 - t) + b[1] * t, a[2] * (1 - t) + b[2] * t))
        out.append(pts[-1])
        return out

    west_flank = [(-16.10, -10.80, 0.02), (-19.30, -1.80, 1.05), (-22.40, 7.20, 1.95), (-25.44, 16.24, Z_FORE - 0.12)]
    front_arc = [(-22.20, 17.50, Z_FORE - 0.08), (-18.20, 18.80, Z_FORE - 0.05), (-14.80, 19.85, Z_FORE - 0.03)]
    for i in range(13):
        t = i / 12.0
        u = -12.60 + 25.20 * t
        v = 20.15 + 2.18 * math.cos(0.5 * math.pi * (u / 12.88))
        front_arc.append((u, v + 0.04, Z_FORE - 0.02))
    front_arc.extend([(14.80, 19.85, Z_FORE - 0.03), (18.20, 18.80, Z_FORE - 0.05), (22.20, 17.50, Z_FORE - 0.08)])
    east_flank = [(25.44, 16.24, Z_FORE - 0.12), (22.40, 7.20, 1.95), (19.30, -1.80, 1.05), (16.10, -10.80, 0.02)]
    raw_inner = sample_poly(west_flank, 2)[:-1] + front_arc + sample_poly(east_flank, 2)[1:]
    # Gentle 1-pass Laplacian XY smoothing on interior vertices around stair transitions so outer normals never pinch!
    full_inner = list(raw_inner)
    for _ in range(2):
        nxt = [full_inner[0]]
        for i in range(1, len(full_inner) - 1):
            if abs(full_inner[i][0]) > 13.0 and full_inner[i][1] > 16.4:
                p_prev, p_cur, p_next = full_inner[i - 1], full_inner[i], full_inner[i + 1]
                nxt.append((0.25 * p_prev[0] + 0.5 * p_cur[0] + 0.25 * p_next[0],
                            0.25 * p_prev[1] + 0.5 * p_cur[1] + 0.25 * p_next[1], p_cur[2]))
            else:
                nxt.append(full_inner[i])
        nxt.append(full_inner[-1])
        full_inner = nxt

    # Smooth outward-normal toe at Z = 0.0 (tightened 4.1 m front overhang -> zero pinch creases & clean FID footprint!)
    outer_ring = []
    n_fi = len(full_inner)
    for i, (u, v, z_in) in enumerate(full_inner):
        p_prev = full_inner[max(0, i - 1)]
        p_next = full_inner[min(n_fi - 1, i + 1)]
        tx, ty = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        tl = math.hypot(tx, ty) + 1e-6
        # Outward normal pointing away from building center (0, 2): (-ty/tl, tx/tl)
        nx_o, ny_o = -ty / tl, tx / tl
        if nx_o * u + ny_o * (v - 2.0) < 0:
            nx_o, ny_o = -nx_o, -ny_o
        r_off = 0.75 + (z_in / Z_FORE) * 3.95
        outer_ring.append((u + nx_o * r_off, v + ny_o * r_off, 0.005))

    # Emit silky-smooth shared-vertex 8-tier curved hill slope from inner_ring down to outer_ring (ZERO facet or stair pinch creases!)
    turf_grid = []
    for i in range(len(full_inner)):
        p0, q0 = full_inner[i], outer_ring[i]
        row_t = []
        for k in range(9):
            t = k / 8.0
            tz = 0.5 * (1.0 + math.cos(math.pi * t))
            row_t.append((p0[0] * (1 - t) + q0[0] * t, p0[1] * (1 - t) + q0[1] * t, p0[2] * tz + q0[2] * (1 - tz)))
        turf_grid.append(row_t)
    mb_site.grid_surface(turf_grid, "SCPA_Grass_Hill", flip=False, smooth=True, uv_scale=(4.0, 2.0))
    for i in range(len(full_inner) - 1):
        p0, p1 = full_inner[i], full_inner[i + 1]
        if p0[2] > 0.10 or p1[2] > 0.10:
            mb_site.quad((p1[0], p1[1], 0.005), (p0[0], p0[1], 0.005), p0, p1, "SCPA_Grass_Hill")

    # Iconic Row of Conical Arborvitae Evergreens along East & SW Flank Walls (`sv_03`, `sv_04`, `sv_06`, `sv_07`!)
    for sgn in (-1.0, 1.0):
        for ia in range(6):
            fr = ia / 5.0
            va_s = -13.5 + fr * 25.0
            ua_s = sgn * (14.23 + ((va_s + 16.22) / 32.44) * (25.40 - 14.23) + 0.95)
            za_s = max(0.01, (va_s + 10.8) / 27.0 * (Z_FORE - 0.15)) if va_s > -10.8 else 0.01
            add_arborvitae(mb_site, ua_s, va_s, za_s, h=2.05 + 0.25 * (ia % 2), r=0.44, seed=int(ia + (20 if sgn > 0 else 0)))
        # Lush corner evergreen shrubs flanking the front stone corners (`official_02_wikimedia_2016.jpg`!)
        add_organic_bush(mb_site, sgn * 25.8, 17.6, Z_FORE - 0.18, rad=1.18, h=1.45, seed=int(5 + (10 if sgn > 0 else 0)))
        add_organic_bush(mb_site, sgn * 23.6, 18.8, Z_FORE - 0.25, rad=0.72, h=0.82, seed=int(8 + (10 if sgn > 0 else 0)))

    # Tall Silver-Aluminum Flagpole at Front-East Forecourt Corner (`official_01`, `official_02`, `official_03`!)
    mb_metal.cyl(13.25, 19.35, Z_FORE + 0.005, Z_FORE + 0.18, 0.14, 0.12, 12, "SCPA_Concrete_Coping")
    mb_metal.cyl(13.25, 19.35, Z_FORE + 0.186, Z_FORE + 10.85, 0.068, 0.036, 12, "SCPA_Stainless_Cable")
    mb_metal.ellipsoid(13.25, 19.35, Z_FORE + 10.95, 0.11, 0.11, 0.11, "SCPA_Brass", segs=12, rings=6)

    # =========================================================================
    # 3. MONUMENTAL COR-TEN STEEL TRIPOD, 3 THRUST BUTTRESSES, APEX SPIRE & 32 CABLES
    # =========================================================================
    build_thrust_buttress(mb_podium, mb_site, FOOT_W_UV, (APEX_UV[0] - FOOT_W_UV[0], APEX_UV[1] - FOOT_W_UV[1]), light_top_reveal=True)
    build_thrust_buttress(mb_podium, mb_site, FOOT_E_UV, (APEX_UV[0] - FOOT_E_UV[0], APEX_UV[1] - FOOT_E_UV[1]), light_top_reveal=True)
    build_thrust_buttress(mb_podium, mb_site, FOOT_R_UV, (APEX_UV[0] - FOOT_R_UV[0], APEX_UV[1] - FOOT_R_UV[1]), light_top_reveal=False)

    # 3 Massive Tapered Wide-Flange Cor-Ten Steel Tripod Legs anchored deeply inside concrete thrust buttresses!
    build_cor_ten_ibeam_leg(mb_tripod, (FOOT_W_UV[0], FOOT_W_UV[1], Z_STAGE + 1.15), (APEX_UV[0], APEX_UV[1], Z_APEX),
                            depth0=0.92, depth1=0.46, fw0=0.48, fw1=0.30)
    build_cor_ten_ibeam_leg(mb_tripod, (FOOT_E_UV[0], FOOT_E_UV[1], Z_STAGE + 1.15), (APEX_UV[0], APEX_UV[1], Z_APEX),
                            depth0=0.92, depth1=0.46, fw0=0.48, fw1=0.30)
    build_cor_ten_ibeam_leg(mb_tripod, (FOOT_R_UV[0], FOOT_R_UV[1], Z_STAGE + 1.15), (APEX_UV[0], APEX_UV[1], Z_APEX),
                            depth0=0.92, depth1=0.46, fw0=0.48, fw1=0.30)

    # Heavy Cor-Ten Steel Apex Collar Cap + Tapered Lightning Spire reaching EXACT LiDAR Z = 25.40 m!
    mb_tripod.cyl(APEX_UV[0], APEX_UV[1], Z_APEX - 0.35, Z_APEX + 0.32, 0.56, 0.50, 16, "SCPA_CorTen_Steel")
    mb_tripod.cyl(APEX_UV[0], APEX_UV[1], Z_APEX + 0.33, Z_SPIRE_TOP, 0.14, 0.014, 12, "SCPA_CorTen_Steel")
    # Suspended Flared Steel Cable-Collector Bell Hub (`official_02` & `official_03`!)
    mb_tripod.cyl(APEX_UV[0], APEX_UV[1], Z_APEX - 1.55, Z_APEX - 0.38, 0.20, 0.24, 12, "SCPA_CorTen_Steel")
    mb_tripod.cyl(APEX_UV[0], APEX_UV[1], Z_APEX - 1.85, Z_APEX - 1.52, 0.86, 0.38, 24, "SCPA_CorTen_Steel")

    # =========================================================================
    # 4. FLOATING UPWARD-FLARING UNDULATING CONCRETE CLOUD CANOPY + 32 CABLES + 24 DOWNLIGHTS
    # =========================================================================
    NU, NV = 28, 16
    grid_b = [[None] * (NV + 1) for _ in range(NU + 1)]
    grid_t = [[None] * (NV + 1) for _ in range(NU + 1)]
    for iu in range(NU + 1):
        su = -1.0 + 2.0 * iu / NU
        for iv in range(NV + 1):
            sv = iv / NV
            u, v, zb, zt = canopy_surface_point(su, sv)
            grid_b[iu][iv] = (u, v, zb)
            grid_t[iu][iv] = (u, v, zt)

    # Emit silky-smooth shared-vertex white concrete cloud soffit, dark-gray roof membrane top, and bronze-gray perimeter fascia rim!
    mb_shell.grid_surface(grid_b, "SCPA_Canopy_White", flip=True, smooth=True, uv_scale=(2.0, 2.0))
    mb_shell.grid_surface(grid_t, "SCPA_Roof_Membrane", flip=False, smooth=True, uv_scale=(2.0, 2.0))
    # Perimeter bronze-gray fascia band cleanly closing all 4 curved rims (`official_02`!)
    mb_shell.loft_rings([[grid_b[iu][0] for iu in range(NU + 1)], [grid_t[iu][0] for iu in range(NU + 1)]],
                        "SCPA_Canopy_Fascia", closed=False, smooth=True)
    mb_shell.loft_rings([[grid_b[iu][NV] for iu in range(NU, -1, -1)], [grid_t[iu][NV] for iu in range(NU, -1, -1)]],
                        "SCPA_Canopy_Fascia", closed=False, smooth=True)
    mb_shell.loft_rings([[grid_b[0][iv] for iv in range(NV, -1, -1)], [grid_t[0][iv] for iv in range(NV, -1, -1)]],
                        "SCPA_Canopy_Fascia", closed=False, smooth=True)
    mb_shell.loft_rings([[grid_b[NU][iv] for iv in range(NV + 1)], [grid_t[NU][iv] for iv in range(NV + 1)]],
                        "SCPA_Canopy_Fascia", closed=False, smooth=True)

    # 32 Taut Brushed-Stainless Steel Suspension Cables fanning radially from Collector Bell to Top Canopy!
    cable_anchors = []
    # 14 along front horn arc (sv = 0.90)
    for ic in range(14):
        su_c = -0.90 + 1.80 * ic / 13.0
        cable_anchors.append((su_c, 0.90))
    # 10 along mid canopy spine (sv = 0.52)
    for ic in range(10):
        su_c = -0.84 + 1.68 * ic / 9.0
        cable_anchors.append((su_c, 0.52))
    # 8 along rear arc (sv = 0.14)
    for ic in range(8):
        su_c = -0.80 + 1.60 * ic / 7.0
        cable_anchors.append((su_c, 0.14))

    for su_c, sv_c in cable_anchors:
        u_a, v_a, _, z_t = canopy_surface_point(su_c, sv_c)
        # Anchor ring point on bell hub aligned radially toward (u_a, v_a)
        ang_c = math.atan2(v_a - APEX_UV[1], u_a - APEX_UV[0])
        p_hub = (APEX_UV[0] + 0.72 * math.cos(ang_c), APEX_UV[1] + 0.72 * math.sin(ang_c), Z_APEX - 1.80)
        p_can = (u_a, v_a, z_t + 0.04)
        mb_tripod.tube(p_hub, p_can, 0.018, "SCPA_Stainless_Cable", segs=6)
        mb_tripod.cyl(u_a, v_a, z_t + 0.008, z_t + 0.11, 0.075, 0.055, 8, "SCPA_CorTen_Steel")

    # 24 Recessed Circular Warm Stage Downlights arrayed cleanly across the white concrete cloud soffit (`official_02`!)
    for sv_l in (0.28, 0.56, 0.82):
        for il in range(8):
            su_l = -0.80 + 1.60 * il / 7.0
            ul, vl, zbl, _ = canopy_surface_point(su_l, sv_l)
            mb_lum.cyl(ul, vl, zbl - 0.035, zbl - 0.008, 0.13, 0.13, 12, "SCPA_Iron_Black")
            mb_lum.cyl(ul, vl, zbl - 0.046, zbl - 0.036, 0.105, 0.105, 12, "SCPA_Light_Warm")
    # 4 Invisible Native Cycles AREA Stage Lights tucked right under the canopy soffit illuminating the orchestra!
    for lu_s, lv_s in [(-4.2, 4.8), (4.2, 4.8), (-3.2, -0.5), (3.2, -0.5)]:
        add_light(col, root, f"L_StageCanopy_{lu_s:+.0f}_{lv_s:+.0f}", lu_s, lv_s, 10.2, 420.0, 2.8, 2.4, color=(1.0, 0.94, 0.84))

    # =========================================================================
    # 5. 17 SCULPTED POLY-CYLINDRICAL TAPERED WHITE CONCRETE STELAE + 16 AMBER DALLE-DE-VERRE PANELS
    # Exact Purdue Stage Dimensions: 56 ft front (17.07 m) x 34 ft rear (10.36 m) x 46 ft depth (14.02 m)!
    # =========================================================================
    # Parametric horseshoe-trapezoid perimeter of 17 stelae (u_front=±8.53, v_front=+9.8; u_rear=±5.18, v_rear=-4.2)
    stela_specs = []
    # Bold Monumental Stonehenge Proportions matching official_02_wikimedia_2016.jpg & official_03_wikimedia_side.jpg!
    # West flank (5 wider tapered stelae -> crisp slender ~0.65m vertical dalle-de-verre stained-glass slots!)
    w_pts = [
        (-8.60,  9.35, 1.92, 5.80, 0.0),
        (-8.02,  6.55, 1.78, 5.58, 0.0),
        (-7.42,  3.75, 1.66, 5.88, 0.0),
        (-6.80,  0.95, 1.74, 5.48, 0.0),
        (-6.15, -1.85, 1.64, 5.72, 0.0),
    ]
    # Rear gently curving SE arc (7 bold wide tapered stelae West -> East!)
    r_pts = [
        (-5.15, -4.15, 1.48, 5.52, 0.0),
        (-3.60, -4.85, 1.38, 5.80, 0.0),
        (-1.85, -5.28, 1.44, 5.46, 0.0),
        ( 0.00, -5.42, 1.68, 5.85, 0.0),   # Prominent wide central stela!
        ( 1.85, -5.28, 1.44, 5.46, 0.0),
        ( 3.60, -4.85, 1.38, 5.80, 0.0),
        ( 5.15, -4.15, 1.48, 5.52, 0.0),
    ]
    # East flank (5 wider tapered stelae back -> front, mirror symmetric!)
    e_pts = [
        ( 6.15, -1.85, 1.64, 5.72, 0.0),
        ( 6.80,  0.95, 1.74, 5.48, 0.0),
        ( 7.42,  3.75, 1.66, 5.88, 0.0),
        ( 8.02,  6.55, 1.78, 5.58, 0.0),
        ( 8.60,  9.35, 1.92, 5.80, 0.0),
    ]
    all_st = w_pts + r_pts + e_pts

    # Compute smooth tangent along horseshoe perimeter for each stela
    st_centers = [(p[0], p[1]) for p in all_st]
    st_tangents = []
    for i in range(len(all_st)):
        p_prev = st_centers[max(0, i - 1)]
        p_next = st_centers[min(len(all_st) - 1, i + 1)]
        tx, ty = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
        L = math.hypot(tx, ty)
        st_tangents.append((tx / L, ty / L))

    def emit_sculpted_stela(uc, vc, tx, ty, w_base, h_stela, depth_base=0.52):
        """Silky-smooth 20-segment shared-vertex convex-elliptical tapered Stonehenge concrete monolith (0 SAT!)."""
        nx, ny = -ty, tx
        if nx * (0.0 - uc) + ny * (3.0 - vc) < 0:
            nx, ny = -nx, -ny
        segs = 20
        n_rings = 6
        rings = []
        for ri in range(n_rings + 1):
            fr = ri / n_rings
            taper_w = 1.0 - 0.36 * (fr ** 1.15)
            taper_d = 1.0 - 0.28 * (fr ** 1.15)
            z = Z_STAGE + 0.008 + fr * h_stela
            hw = 0.5 * w_base * taper_w
            hd = 0.5 * depth_base * taper_d
            ring_pts = []
            for si in range(segs):
                a = 2.0 * math.pi * si / segs
                ca, sa = math.cos(a), math.sin(a)
                u_p = uc + tx * (hw * ca) + nx * (hd * sa)
                v_p = vc + ty * (hw * ca) + ny * (hd * sa)
                ring_pts.append((u_p, v_p, z))
            rings.append(ring_pts)
        top_c = (uc, vc, Z_STAGE + 0.008 + h_stela + 0.07)
        mb_stelae.loft_rings(rings, "SCPA_Stelae_White", closed=True, smooth=True, cap_top_pt=top_c)

    for i, (uc, vc, wb, hs, _) in enumerate(all_st):
        tx, ty = st_tangents[i]
        emit_sculpted_stela(uc, vc, tx, ty, wb, hs)

    # 16 Faceted Amber/Yellow Dalle-de-Verre French Stained-Glass & Black Epoxy Infill Panels between every adjacent pair!
    for i in range(len(all_st) - 1):
        u0, v0, w0, h0, _ = all_st[i]
        u1, v1, w1, h1, _ = all_st[i + 1]
        du, dv = u1 - u0, v1 - v0
        dist = math.hypot(du, dv)
        tx, ty = du / dist, dv / dist
        # Outward normal (recess glass slightly behind stage centerline so it never intersects convex stelae!)
        nx, ny = -ty, tx
        if nx * (0.0 - 0.5 * (u0 + u1)) + ny * (3.0 - 0.5 * (v0 + v1)) > 0:
            nx, ny = -nx, -ny
        # Span strictly inside the open slot between adjacent stelae (leaving 18 mm clean reveal -> 0 SAT!)
        gap_a = 0.5 * w0 * 0.88 + 0.02
        gap_b = dist - (0.5 * w1 * 0.88 + 0.02)
        if gap_b - gap_a < 0.15:
            continue
        za_g = Z_STAGE + 0.04
        zb_g = Z_STAGE + min(h0, h1) - 0.35
        pa_u, pa_v = u0 + tx * gap_a + nx * 0.05, v0 + ty * gap_a + ny * 0.05
        pb_u, pb_v = u0 + tx * gap_b + nx * 0.05, v0 + ty * gap_b + ny * 0.05
        # Solid 45 mm thick faceted stained-glass & black-epoxy slab (double-sided visible from inside stage & outside!)
        t_g = 0.024
        mb_glass.prism_quad(
            [(pa_u - nx * t_g, pa_v - ny * t_g, za_g), (pb_u - nx * t_g, pb_v - ny * t_g, za_g),
             (pb_u + nx * t_g, pb_v + ny * t_g, za_g), (pa_u + nx * t_g, pa_v + ny * t_g, za_g)],
            [(pa_u - nx * t_g, pa_v - ny * t_g, zb_g), (pb_u - nx * t_g, pb_v - ny * t_g, zb_g),
             (pb_u + nx * t_g, pb_v + ny * t_g, zb_g), (pa_u + nx * t_g, pa_v + ny * t_g, zb_g)],
            "SCPA_DalleDeVerre"
        )

    # Bronze Games & Marie Slayter 1965 Dedication Plaque cleanly framed on West Front Stela w/ true left-to-right +V orientation!
    mb_metal.box(-8.92, -8.28, 9.60, 9.66, Z_STAGE + 0.90, Z_STAGE + 1.28, "SCPA_CorTen_Steel")
    mb_art.quad((-8.30, 9.675, Z_STAGE + 0.92), (-8.90, 9.675, Z_STAGE + 0.92),
                (-8.90, 9.675, Z_STAGE + 1.26), (-8.30, 9.675, Z_STAGE + 1.26),
                "SCPA_Plaque_Dedication_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))

    # =========================================================================
    # 6. ONSTAGE PURDUE BANDS & ORCHESTRAS CONCERT DRESSING (Z = Z_STAGE = 3.85 m)
    # =========================================================================
    # Ebony Gloss Concert Grand Piano (Stage Left / West front!)
    add_concert_grand_piano(mb_stage, -4.40, 6.20, Z_STAGE, yaw_deg=-38.0)

    # Conductor's Two-Tier Carpeted Oak Podium + Brass Safety Rail + Conductor's Music Stand (Front Center!)
    mb_stage.box(-0.72, 0.72, 6.85, 8.25, Z_STAGE + 0.008, Z_STAGE + 0.16, "SCPA_Wood_Oak")
    mb_stage.box(-0.62, 0.62, 6.95, 8.15, Z_STAGE + 0.166, Z_STAGE + 0.24, "SCPA_Carpet_Rug")
    # Curved brass conductor back rail (facing audience +V!)
    for ru in (-0.58, 0.58):
        mb_stage.cyl(ru, 8.08, Z_STAGE + 0.246, Z_STAGE + 1.12, 0.016, 0.016, 8, "SCPA_Brass")
    mb_stage.tube((-0.58, 8.08, Z_STAGE + 1.10), (0.58, 8.08, Z_STAGE + 1.10), 0.018, "SCPA_Brass", segs=8)
    add_music_stand(mb_stage, 0.0, 7.12, Z_STAGE + 0.24, yaw_deg=180.0, mb_art=mb_art, printed_score=True)

    # 28 Orchestral Performer Chairs & 20 Music Stands arrayed cleanly in 3 concentric symphony arcs!
    arc_cfg = [
        (3.2, 6, -50, 50),
        (5.4, 10, -56, 56),
        (7.6, 12, -52, 52),
    ]
    for rad_a, n_ch, a0, a1 in arc_cfg:
        for ic in range(n_ch):
            ang_deg = a0 + (a1 - a0) * ic / (n_ch - 1)
            ang = math.radians(ang_deg)
            cu = rad_a * math.sin(ang)
            cv = 7.40 - rad_a * math.cos(ang)
            # Keep clear of grand piano on West front
            if cu < -2.3 and cv > 4.2:
                continue
            yaw = -ang_deg
            add_concert_chair(mb_stage, cu, cv, Z_STAGE, yaw_deg=yaw)
            if ic % 2 == 0 or rad_a < 4.0:
                # Music stand positioned cleanly 0.68 m in front of chair toward conductor
                su = cu - 0.68 * math.sin(ang)
                sv = cv + 0.68 * math.cos(ang)
                add_music_stand(mb_stage, su, sv, Z_STAGE, yaw_deg=yaw)

    # 3 Copper Kettle Timpani Drums at Rear-East of Stage!
    for ti, (tu, tv, tr) in enumerate([(2.4, -2.5, 0.42), (3.4, -2.1, 0.37), (4.2, -1.4, 0.32)]):
        mb_stage.cyl(tu, tv, Z_STAGE + 0.22, Z_STAGE + 0.78, tr * 0.55, tr, 16, "SCPA_Copper_Timpani")
        mb_stage.cyl(tu, tv, Z_STAGE + 0.784, Z_STAGE + 0.81, tr * 0.96, tr * 0.96, 16, "SCPA_Ivory")
        mb_stage.cyl(tu, tv, Z_STAGE + 0.008, Z_STAGE + 0.22, tr * 0.48, tr * 0.52, 12, "SCPA_Iron_Black")

    # Twin Matte-Black PA Speaker Stacks flanking Front Stelae + 4 Angled Stage Floor Monitors!
    for sgn in (-1.0, 1.0):
        u_pa0, u_pa1 = sorted([sgn * 7.20, sgn * 7.95])
        mb_stage.box(u_pa0, u_pa1, 8.60, 9.35, Z_STAGE + 0.008, Z_STAGE + 1.05, "SCPA_Iron_Black")
        mb_stage.box(u_pa0 + 0.08, u_pa1 - 0.08, 8.68, 9.28, Z_STAGE + 1.06, Z_STAGE + 1.85, "SCPA_Fabric_Charcoal")
    for mu in (-3.2, -1.1, 1.1, 3.2):
        mb_stage.prism_quad(
            [(mu - 0.28, 8.85, Z_STAGE + 0.008), (mu + 0.28, 8.85, Z_STAGE + 0.008),
             (mu + 0.28, 9.25, Z_STAGE + 0.008), (mu - 0.28, 9.25, Z_STAGE + 0.008)],
            [(mu - 0.28, 8.95, Z_STAGE + 0.14), (mu + 0.28, 8.95, Z_STAGE + 0.14),
             (mu + 0.28, 9.25, Z_STAGE + 0.32), (mu - 0.28, 9.25, Z_STAGE + 0.32)],
            "SCPA_Iron_Black"
        )

    # =========================================================================
    # 7. COMPLETE WALKOUT LOWER-LEVEL BACKSTAGE FACILITY (Z = 0.05..3.45 m!)
    # 100% Watertight, Partitioned, Furnished & Natively Lit!
    # =========================================================================
    # Lower-Level Perimeter Enclosure (u in [-13.55, +13.55], v in [-15.50, +9.80]) — cleanly inside the battered fieldstone podium!
    # Floor slabs (strictly disjoint by room zone -> 0 SAT!)
    # Central Backstage Loading Corridor: u in [-3.25, +3.25], v in [-15.50, -3.50]
    mb_floor.box(-3.25, 3.25, -15.50, -3.50, 0.00, Z_B1, "SCPA_Concrete_Polished", skip=("B",))
    # Main Ensemble Rehearsal & Green Room: u in [-9.60, +9.60], v in [-3.50, +9.75]
    mb_floor.box(-9.60, 9.60, -3.50, 9.75, 0.00, Z_B1, "SCPA_Wood_Floor", skip=("B",))
    # West & East Dressing Rooms + Restrooms: u in [±3.25..±13.50], v in [-10.60, -3.50]
    mb_floor.box(-13.50, -3.25, -10.60, -3.50, 0.00, Z_B1, "SCPA_Wood_Floor", skip=("B",))
    mb_floor.box(3.25, 13.50, -10.60, -3.50, 0.00, Z_B1, "SCPA_Wood_Floor", skip=("B",))
    # SW Storage Vault & SE AV/Dimmer/Mechanical Room: u in [±3.25..±13.50], v in [-15.50, -10.60]
    mb_floor.box(-13.50, -3.25, -15.50, -10.60, 0.00, Z_B1, "SCPA_Concrete_Polished", skip=("B",))
    mb_floor.box(3.25, 13.50, -15.50, -10.60, 0.00, Z_B1, "SCPA_Concrete_Polished", skip=("B",))

    # Lower-Level Finished Acoustic Ceiling (Z_B1_CEIL = 3.45..3.50 m, cleanly notched around twin backstage stair shafts u in [±7.15..±9.05], v in [-9.02..-4.58]!)
    mb_floor.box(-13.50, 13.50, -15.50, -9.04, Z_B1_CEIL, Z_B1_CEIL + 0.04, "SCPA_Ceiling_Acoustic")
    mb_floor.box(-7.13, 7.13, -9.04, -4.56, Z_B1_CEIL, Z_B1_CEIL + 0.04, "SCPA_Ceiling_Acoustic")
    mb_floor.box(-13.50, -9.07, -9.04, -4.56, Z_B1_CEIL, Z_B1_CEIL + 0.04, "SCPA_Ceiling_Acoustic")
    mb_floor.box(9.07, 13.50, -9.04, -4.56, Z_B1_CEIL, Z_B1_CEIL + 0.04, "SCPA_Ceiling_Acoustic")
    mb_floor.box(-13.50, 13.50, -4.56, -3.50, Z_B1_CEIL, Z_B1_CEIL + 0.04, "SCPA_Ceiling_Acoustic")
    mb_floor.box(-9.60, 9.60, -3.50, 9.75, Z_B1_CEIL, Z_B1_CEIL + 0.04, "SCPA_Ceiling_Acoustic")

    # Watertight Interior Drywall/CMU Perimeter Lining Walls enclosing the entire Lower-Level Backstage (0 raw exterior stone indoors!)
    # North wall under stage front (v = +9.75)
    mb_part.box(-9.65, 9.65, 9.60, 9.80, Z_B1, Z_B1_CEIL, "SCPA_Drywall_Warm")
    # West & East perimeter walls of Rehearsal Room (u = ±9.60, v in [-3.50, +9.60])
    mb_part.box(-9.75, -9.55, -3.50, 9.60, Z_B1, Z_B1_CEIL, "SCPA_Drywall_Warm")
    mb_part.box(9.55, 9.75, -3.50, 9.60, Z_B1, Z_B1_CEIL, "SCPA_Drywall_Warm")
    # Outer West & East walls of Dressing/Storage/Mechanical wings (u = ±13.50, v in [-15.50, -3.50])
    mb_part.box(-13.62, -13.45, -15.50, -3.50, Z_B1, Z_B1_CEIL, "SCPA_CMU_Painted")
    mb_part.box(13.45, 13.62, -15.50, -3.50, Z_B1, Z_B1_CEIL, "SCPA_CMU_Painted")
    # Rear interior lining wall cleanly 20 mm inside rear fieldstone face v_in=-15.52 (0 DIFF SAT!)
    mb_part.wall_with_openings("U", -15.38, -13.44, 13.44, Z_B1, Z_B1_CEIL, 0.12,
                               [(-6.55, -5.45, Z_B1, 2.20), (-1.45, 1.45, Z_B1, 2.38), (5.45, 6.55, Z_B1, 2.20)],
                               "SCPA_CMU_Painted", "SCPA_CMU_Painted", normal_sign=+1)

    # Interior Demising Partitions separating ALL 6 Lower-Level Suites (strictly disjoint T-junctions -> 0 SAT!)
    mb_part.wall_with_openings("V", -3.25, -15.36, -3.68, Z_B1, Z_B1_CEIL, 0.16,
                               [(-13.20, -12.00, Z_B1, Z_B1 + 2.16), (-6.80, -5.60, Z_B1, Z_B1 + 2.16)],
                               "SCPA_Drywall_Warm", "SCPA_Drywall_Warm", normal_sign=+1)
    mb_part.wall_with_openings("V", 3.25, -15.36, -3.68, Z_B1, Z_B1_CEIL, 0.16,
                               [(-13.20, -12.00, Z_B1, Z_B1 + 2.16), (-6.80, -5.60, Z_B1, Z_B1 + 2.16)],
                               "SCPA_Drywall_Warm", "SCPA_Drywall_Warm", normal_sign=-1)
    add_cased_door(mb_metal, "V", -3.33, -12.60, 0.60, Z_B1, h=2.16, wall_t=0.16, leaf=False)
    add_cased_door(mb_metal, "V", -3.33, -6.20, 0.60, Z_B1, h=2.16, wall_t=0.16, leaf=False)
    add_cased_door(mb_metal, "V", 3.33, -12.60, 0.60, Z_B1, h=2.16, wall_t=0.16, leaf=False)
    add_cased_door(mb_metal, "V", 3.33, -6.20, 0.60, Z_B1, h=2.16, wall_t=0.16, leaf=False)

    # 2) North wall of Corridor / Dressing Wings separating Main Rehearsal Room (v in [-3.66, -3.50])
    mb_part.wall_with_openings("U", -3.50, -13.44, 13.44, Z_B1, Z_B1_CEIL, 0.16,
                               [(-1.20, 1.20, Z_B1, Z_B1 + 2.30)],
                               "SCPA_Drywall_Warm", "SCPA_Drywall_Warm", normal_sign=+1)
    add_cased_door(mb_metal, "U", -3.58, 0.0, 1.20, Z_B1, h=2.30, wall_t=0.16, leaf=False)

    # 3) Partitions separating Storage/AV (v < -10.60) from Dressing Rooms (strictly clear of u=±3.41 & ±13.45 -> 0 SAT!)
    mb_part.box(-13.44, -3.43, -10.68, -10.52, Z_B1, Z_B1_CEIL, "SCPA_Drywall_Warm")
    mb_part.box(3.43, 13.44, -10.68, -10.52, Z_B1, Z_B1_CEIL, "SCPA_Drywall_Warm")

    # 4) Partitions enclosing Twin Backstage Access Stairwells & Dedicated Performer Restrooms (0 SAT!)
    for sgn in (-1.0, 1.0):
        u_in, u_out = sorted([sgn * 7.15, sgn * 9.05])
        mb_part.box(u_in - 0.14, u_in, -9.04, -4.56, Z_B1, Z_B1_CEIL, "SCPA_Drywall_Warm")
        mb_part.box(u_out, u_out + 0.14, -9.04, -4.56, Z_B1, Z_B1_CEIL, "SCPA_Drywall_Warm")
        n_st = 18
        for si in range(n_st):
            t0, t1 = si / n_st, (si + 1) / n_st
            vs0, vs1 = -8.90 + t0 * 4.20, -8.90 + t1 * 4.20
            zs1 = Z_B1 + t1 * (Z_STAGE - Z_B1)
            zs0 = max(Z_B1 + 0.006, zs1 - 0.36)
            mb_part.box(u_in + 0.02, u_out - 0.02, vs0, vs1, zs0, zs1, "SCPA_Concrete_Stage")
        mb_metal.tube((u_in + 0.08, -8.80, Z_B1 + 0.92), (u_in + 0.08, -4.75, Z_STAGE + 0.92), 0.020, "SCPA_Wood_Oak", segs=8)
        mb_metal.tube((u_out - 0.08, -8.80, Z_B1 + 0.92), (u_out - 0.08, -4.75, Z_STAGE + 0.92), 0.020, "SCPA_Wood_Oak", segs=8)
        # Raised concrete safety curbs framing all 3 sides of each upper-terrace stairwell cutout (`EXT-R2-2`!) + guardrails atop curbs
        mb_podium.box(u_in - 0.18, u_out + 0.18, -9.20, -9.03, Z_STAGE + 0.008, Z_STAGE + 0.16, "SCPA_Concrete_Coping")
        mb_podium.box(u_in - 0.18, u_in - 0.01, -9.02, -4.58, Z_STAGE + 0.008, Z_STAGE + 0.16, "SCPA_Concrete_Coping")
        mb_podium.box(u_out + 0.01, u_out + 0.18, -9.02, -4.58, Z_STAGE + 0.008, Z_STAGE + 0.16, "SCPA_Concrete_Coping")
        add_railing_segment(mb_metal, (u_in - 0.09, -9.11), (u_out + 0.09, -9.11), Z_STAGE + 0.166)
        add_railing_segment(mb_metal, (u_in - 0.09, -9.04), (u_in - 0.09, -4.60), Z_STAGE + 0.166)
        add_railing_segment(mb_metal, (u_out + 0.09, -9.04), (u_out + 0.09, -4.60), Z_STAGE + 0.166)

        # Restroom demising wall strictly clear of stair wall (u_out+0.14=9.19) & North/South walls (-3.68, -10.50)!
        u_rw = sgn * 9.35
        mb_part.wall_with_openings("V", u_rw, -10.50, -3.68, Z_B1, Z_B1_CEIL, 0.14,
                                   [(-10.10, -9.15, Z_B1, Z_B1 + 2.16)],
                                   "SCPA_Drywall_Warm", "SCPA_Drywall_Warm", normal_sign=(-1 if sgn > 0 else 1))
        add_cased_door(mb_metal, "V", u_rw + (0.07 if sgn > 0 else -0.07), -9.625, 0.475, Z_B1, h=2.16, wall_t=0.14, leaf=False)
        ru0, ru1 = sorted([sgn * 9.50, sgn * 13.43])
        add_restroom_suite(mb_bath, mb_metal, mb_glass, ru0, ru1, -10.50, -3.68, Z_B1, Z_B1_CEIL,
                           door_side=("W" if sgn > 0 else "E"))
        add_ceiling_drum(mb_lum, 0.5 * (ru0 + ru1), -5.6, Z_B1_CEIL, 0.20, cool=True)
        add_ceiling_drum(mb_lum, 0.5 * (ru0 + ru1), -8.4, Z_B1_CEIL, 0.20, cool=True)
        add_light(col, root, f"L_Restroom_{'E' if sgn > 0 else 'W'}", 0.5 * (ru0 + ru1), -7.0, Z_B1_CEIL - 0.16, 165.0, 1.8, 2.4, color=(1.0, 0.98, 0.95))

    # Continuous Dark Cove Baseboards across ALL Lower-Level non-tiled interior walls (0 gaps!)
    # Corridor walls
    for sgn in (-1.0, 1.0):
        u_bb = sgn * 3.16
        for va_b, vb_b in [(-15.32, -13.22), (-11.98, -6.82), (-5.58, -3.60)]:
            mb_metal.box(u_bb - 0.012, u_bb + 0.012, va_b, vb_b, Z_B1 + 0.006, Z_B1 + 0.12, "SCPA_Baseboard_Dark")
    # Rehearsal room perimeter baseboards
    mb_metal.box(-9.52, 9.52, 9.57, 9.595, Z_B1 + 0.006, Z_B1 + 0.12, "SCPA_Baseboard_Dark")
    mb_metal.box(-9.545, -9.52, -3.42, 9.56, Z_B1 + 0.006, Z_B1 + 0.12, "SCPA_Baseboard_Dark")
    mb_metal.box(9.52, 9.545, -3.42, 9.56, Z_B1 + 0.006, Z_B1 + 0.12, "SCPA_Baseboard_Dark")
    mb_metal.box(-9.52, -1.24, -3.415, -3.39, Z_B1 + 0.006, Z_B1 + 0.12, "SCPA_Baseboard_Dark")
    mb_metal.box(1.24, 9.52, -3.415, -3.39, Z_B1 + 0.006, Z_B1 + 0.12, "SCPA_Baseboard_Dark")

    # --- A. CENTRAL BACKSTAGE LOADING VESTIBULE & CORRIDOR (u in [-3.1, +3.1], v in [-15.3, -3.6]) ---
    # Framed Purdue Bands Concert Poster (West wall, facing +U) & Slayter Facility Plaque (East wall, facing -U)
    mb_metal.box(-3.16, -3.11, -10.30, -8.70, Z_B1 + 1.15, Z_B1 + 2.65, "SCPA_Wood_Walnut")
    mb_art.quad((-3.095, -10.24, Z_B1 + 1.21), (-3.095, -8.76, Z_B1 + 1.21),
                (-3.095, -8.76, Z_B1 + 2.59), (-3.095, -10.24, Z_B1 + 2.59),
                "SCPA_Poster_Concert_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    mb_metal.box(3.11, 3.16, -10.60, -8.40, Z_B1 + 1.45, Z_B1 + 2.25, "SCPA_Wood_Walnut")
    mb_art.quad((3.095, -8.46, Z_B1 + 1.51), (3.095, -10.54, Z_B1 + 1.51),
                (3.095, -10.54, Z_B1 + 2.19), (3.095, -8.46, Z_B1 + 2.19),
                "SCPA_Backstage_Sign_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    # North Corridor Wall (v = -3.68): Framed Backstage Directional Directory (right), Fire Extinguisher Cabinet (left) & Glowing < EXIT > Sign above Rehearsal Doorway!
    mb_metal.box(1.48, 2.92, -3.72, -3.68, Z_B1 + 1.32, Z_B1 + 2.04, "SCPA_Wood_Walnut")
    mb_art.quad((1.54, -3.732, Z_B1 + 1.38), (2.86, -3.732, Z_B1 + 1.38),
                (2.86, -3.732, Z_B1 + 1.98), (1.54, -3.732, Z_B1 + 1.98),
                "SCPA_Wayfinding_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    # Recessed Fire Extinguisher Cabinet w/ 4-Bar Red Bezel Frame, White Interior Backbox & Visible Red Extinguisher Cylinder + Brass Valve!
    mb_furn.box(-2.40, -1.98, -3.72, -3.67, Z_B1 + 1.14, Z_B1 + 1.86, "SCPA_Trim_White")
    mb_metal.box(-2.43, -1.95, -3.76, -3.72, Z_B1 + 1.82, Z_B1 + 1.88, "SCPA_Fire_Red")
    mb_metal.box(-2.43, -1.95, -3.76, -3.72, Z_B1 + 1.12, Z_B1 + 1.18, "SCPA_Fire_Red")
    mb_metal.box(-2.43, -2.37, -3.76, -3.72, Z_B1 + 1.18, Z_B1 + 1.82, "SCPA_Fire_Red")
    mb_metal.box(-2.01, -1.95, -3.76, -3.72, Z_B1 + 1.18, Z_B1 + 1.82, "SCPA_Fire_Red")
    mb_metal.cyl(-2.19, -3.75, Z_B1 + 1.20, Z_B1 + 1.66, 0.068, 0.068, 12, "SCPA_Fire_Red")
    mb_metal.cyl(-2.19, -3.75, Z_B1 + 1.665, Z_B1 + 1.75, 0.025, 0.020, 8, "SCPA_Brass")
    mb_metal.box(-2.00, -1.97, -3.78, -3.762, Z_B1 + 1.44, Z_B1 + 1.56, "SCPA_Chrome")
    # Crisp Glowing Red-on-White < EXIT > Sign mounted visibly above North Rehearsal Doorway (`int_04`!) + South Loading Door
    mb_metal.box(-0.34, 0.34, -3.76, -3.67, Z_B1 + 2.48, Z_B1 + 2.76, "SCPA_Iron_Black")
    mb_art.quad((-0.30, -3.772, Z_B1 + 2.51), (0.30, -3.772, Z_B1 + 2.51),
                (0.30, -3.772, Z_B1 + 2.73), (-0.30, -3.772, Z_B1 + 2.73),
                "SCPA_Exit_Sign_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    # Slightly ajar walnut doors w/ brushed-brass levers inside the side dressing-room doorways (`v = -6.20`)!
    for sgn_d in (-1.0, 1.0):
        u_hd = sgn_d * 3.33
        v_hd = -5.66
        ang_d = math.radians(52.0 if sgn_d < 0 else 128.0)
        dw_d = 1.04
        pe_u, pe_v = u_hd + dw_d * math.cos(ang_d), v_hd - dw_d * math.sin(ang_d)
        nx_d, ny_d = -0.022 * math.sin(ang_d), -0.022 * math.cos(ang_d)
        mb_furn.prism_quad(
            [(u_hd - nx_d, v_hd - ny_d, Z_B1 + 0.012), (pe_u - nx_d, pe_v - ny_d, Z_B1 + 0.012),
             (pe_u + nx_d, pe_v + ny_d, Z_B1 + 0.012), (u_hd + nx_d, v_hd + ny_d, Z_B1 + 0.012)],
            [(u_hd - nx_d, v_hd - ny_d, Z_B1 + 2.10), (pe_u - nx_d, pe_v - ny_d, Z_B1 + 2.10),
             (pe_u + nx_d, pe_v + ny_d, Z_B1 + 2.10), (u_hd + nx_d, v_hd + ny_d, Z_B1 + 2.10)],
            "SCPA_Wood_Walnut"
        )
        pl_u, pl_v = u_hd + 0.88 * dw_d * math.cos(ang_d), v_hd - 0.88 * dw_d * math.sin(ang_d)
        mb_metal.cyl(pl_u, pl_v, Z_B1 + 0.96, Z_B1 + 1.02, 0.022, 0.022, 8, "SCPA_Brass")
    # 4 Detailed ATA Touring Road Cases (chrome ball corners, butterfly latches, handles & casters!) along corridor sides
    for rc_u, rc_v in [(-2.45, -14.2), (2.45, -14.2), (2.45, -9.2), (-2.45, -10.6)]:
        add_flight_case(mb_furn, mb_metal, rc_u, rc_v, Z_B1, du=0.84, dv=0.60, h=0.68, casters=True)
    # Glowing Red EXIT Sign over Center Loading Doors + 3 Suspended Linear Pendants & Bright Native AREA Lights!
    mb_lum.box(-0.24, 0.24, -15.32, -15.24, Z_B1 + 2.48, Z_B1 + 2.66, "SCPA_Exit_Red")
    for lv_c in (-13.2, -9.5, -5.8):
        add_linear_pendant(mb_lum, 0.0, lv_c, Z_B1_CEIL, 2.2, 0.38, "V")
        add_light(col, root, f"L_BackCorr_{lv_c:.0f}", 0.0, lv_c, Z_B1_CEIL - 0.48, 185.0, 2.2, 2.2)

    # --- B. MAIN ENSEMBLE REHEARSAL & GREEN ROOM (u in [-9.5, +9.5], v in [-3.4, +9.5]) ---
    # Vertical Acoustic Walnut Slat Feature Wall along North Wall (v = +9.55)!
    for su_sl in range(-88, 89, 4):
        uu = su_sl * 0.10
        mb_furn.box(uu - 0.035, uu + 0.035, 9.50, 9.56, Z_B1 + 0.14, Z_B1_CEIL - 0.08, "SCPA_Wood_Walnut")
    # Framed Architectural Blueprint Plate centered on North Acoustic Wall!
    mb_metal.box(-1.55, 1.55, 9.42, 9.48, Z_B1 + 1.25, Z_B1 + 2.95, "SCPA_Wood_Oak")
    mb_art.quad((-1.48, 9.405, Z_B1 + 1.32), (1.48, 9.405, Z_B1 + 1.32),
                (1.48, 9.405, Z_B1 + 2.88), (-1.48, 9.405, Z_B1 + 2.88),
                "SCPA_Poster_Arch_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    # 4 Walnut-Framed Acoustic Fabric Wall Panels + Framed Archival Purdue Bands Poster along East Wall (`INT-R2-2`!)
    for ev_p in (-1.6, 0.6, 5.8, 7.8):
        mb_furn.box(9.48, 9.54, ev_p - 0.72, ev_p + 0.72, Z_B1 + 1.10, Z_B1 + 2.68, "SCPA_Wood_Walnut")
        mb_furn.box(9.44, 9.476, ev_p - 0.64, ev_p + 0.64, Z_B1 + 1.18, Z_B1 + 2.60, "SCPA_Acoustic_Fabric")
    # Framed Callboard / Concert Poster on East Wall flanking Upright Piano (strictly clear of acoustic panel at v>=5.08 -> 0 SAT!)
    mb_metal.box(9.49, 9.54, 4.20, 4.96, Z_B1 + 1.30, Z_B1 + 2.50, "SCPA_Wood_Walnut")
    mb_art.quad((9.475, 4.91, Z_B1 + 1.35), (9.475, 4.25, Z_B1 + 1.35),
                (9.475, 4.25, Z_B1 + 2.45), (9.475, 4.91, Z_B1 + 2.45),
                "SCPA_Poster_Concert_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    # 6 Suspended Acoustic Ceiling Cloud Baffles floating cleanly between linear LED pendants (`INT-R2-2`!)
    for bu_c in (-6.0, 0.0, 6.0):
        for bv_c in (-1.8, 2.9, 7.6):
            mb_furn.box(bu_c - 1.15, bu_c + 1.15, bv_c - 0.55, bv_c + 0.55, Z_B1_CEIL - 0.24, Z_B1_CEIL - 0.18, "SCPA_Acoustic_Fabric")
            for sx_b in (-0.95, 0.95):
                mb_metal.cyl(bu_c + sx_b, bv_c, Z_B1_CEIL - 0.175, Z_B1_CEIL - 0.008, 0.006, 0.006, 5, "SCPA_Chrome")
    # Glossy Ebony Studio Upright Piano along East Wall (u = +8.85, v = +3.2) w/ 88 keys, black sharps, brass pedals & printed musical score!
    mb_furn.box(8.85, 9.45, 2.45, 3.95, Z_B1 + 0.008, Z_B1 + 1.28, "SCPA_Piano_Ebony")
    mb_furn.box(8.56, 8.85, 2.48, 3.92, Z_B1 + 0.68, Z_B1 + 0.77, "SCPA_Piano_Ebony")
    mb_furn.quad((8.58, 2.56, Z_B1 + 0.778), (8.83, 2.56, Z_B1 + 0.778),
                 (8.83, 3.84, Z_B1 + 0.778), (8.58, 3.84, Z_B1 + 0.778), "SCPA_Ivory")
    for ki_u in range(24):
        if ki_u % 7 in (2, 6):
            continue
        ky_u = 2.60 + ki_u * 0.050
        mb_furn.box(8.70, 8.83, ky_u - 0.010, ky_u + 0.010, Z_B1 + 0.782, Z_B1 + 0.798, "SCPA_Piano_Ebony")
    mb_art.quad((8.835, 3.45, Z_B1 + 0.90), (8.835, 2.95, Z_B1 + 0.90),
                (8.835, 2.95, Z_B1 + 1.18), (8.835, 3.45, Z_B1 + 1.18),
                "SCPA_SheetMusic_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    for py_u in (3.08, 3.20, 3.32):
        mb_metal.box(8.76, 8.85, py_u - 0.016, py_u + 0.016, Z_B1 + 0.04, Z_B1 + 0.07, "SCPA_Brass")
    mb_furn.box(7.92, 8.32, 2.80, 3.60, Z_B1 + 0.44, Z_B1 + 0.50, "SCPA_Fabric_Charcoal")
    for bu, bv in [(7.96, 2.84), (8.28, 2.84), (8.28, 3.56), (7.96, 3.56)]:
        mb_furn.cyl(bu, bv, Z_B1 + 0.008, Z_B1 + 0.44, 0.018, 0.022, 6, "SCPA_Piano_Ebony")
    # Percussion & Instrument Stand Rack near Upright Piano (u = +7.8..+9.0, v = -1.2..+1.5): rolling trap table, snare drum & twin brass concert cymbals!
    mb_furn.box(8.30, 9.10, -0.80, 0.60, Z_B1 + 0.80, Z_B1 + 0.85, "SCPA_Iron_Black")
    mb_furn.box(8.34, 9.06, -0.76, 0.56, Z_B1 + 0.854, Z_B1 + 0.88, "SCPA_Fabric_Charcoal")
    for tu_p in (8.36, 9.04):
        for tv_p in (-0.74, 0.54):
            mb_metal.cyl(tu_p, tv_p, Z_B1 + 0.008, Z_B1 + 0.798, 0.016, 0.016, 6, "SCPA_Iron_Black")
    # Concert snare drum & twin crash cymbals on chrome stands beside trap table
    mb_metal.cyl(7.65, 0.85, Z_B1 + 0.008, Z_B1 + 0.76, 0.014, 0.014, 8, "SCPA_Chrome")
    mb_furn.cyl(7.65, 0.85, Z_B1 + 0.76, Z_B1 + 0.92, 0.19, 0.19, 16, "SCPA_Chrome")
    mb_furn.cyl(7.65, 0.85, Z_B1 + 0.924, Z_B1 + 0.94, 0.185, 0.185, 16, "SCPA_Ivory")
    for cv_c in (1.35, -1.25):
        mb_metal.cyl(8.15, cv_c, Z_B1 + 0.008, Z_B1 + 1.28, 0.012, 0.012, 8, "SCPA_Chrome")
        mb_metal.cyl(8.15, cv_c, Z_B1 + 1.28, Z_B1 + 1.31, 0.24, 0.04, 18, "SCPA_Brass")

    # Full 18-Chair 3-Row Symphony Ensemble Rehearsal Arc + 12 Music Stands + Conductor's Oak Podium & Stand (`INT-R2-2`!)
    mb_furn.box(2.45, 3.65, 6.95, 8.05, Z_B1 + 0.008, Z_B1 + 0.14, "SCPA_Wood_Oak")
    mb_furn.box(2.53, 3.57, 7.03, 7.97, Z_B1 + 0.146, Z_B1 + 0.18, "SCPA_Carpet_Rug")
    add_music_stand(mb_furn, 3.05, 7.20, Z_B1 + 0.18, yaw_deg=0.0, mb_art=mb_art, printed_score=True)
    for r_i, (rad_r, n_c) in enumerate([(2.3, 4), (3.8, 6), (5.4, 8)]):
        for ic in range(n_c):
            ang_d = -48.0 + 96.0 * ic / (n_c - 1)
            ang = math.radians(ang_d)
            cu = 3.05 + rad_r * math.sin(ang)
            cv = 7.40 - rad_r * math.cos(ang)
            if cu < -1.8 or cu > 7.2 or cv < -2.2:
                continue
            add_concert_chair(mb_furn, cu, cv, Z_B1, yaw_deg=-ang_d, seat_mat="SCPA_Fabric_Burgundy")
            if ic % 2 == 0 or r_i == 0:
                add_music_stand(mb_furn, cu - 0.65 * math.sin(ang), cv + 0.65 * math.cos(ang), Z_B1, yaw_deg=-ang_d)

    # Visiting Conductor / Soloist Green-Room Lounge Cluster (West Half: u in [-8.6, -2.5], v in [0.5, 7.2]!)
    # Bespoke Mid-Century Woven Geometric Rug + Plush Smooth Rounded Sofa & Armchairs + Soft Angled Cushions + Lush 18-Frond Palm + Paneled Credenza!
    mb_furn.box(-8.2, -3.2, 1.5, 6.2, Z_B1 + 0.006, Z_B1 + 0.016, "SCPA_Carpet_Rug", skip=("B", "T"))
    mb_art.quad((-8.2, 1.5, Z_B1 + 0.016), (-3.2, 1.5, Z_B1 + 0.016),
                (-3.2, 6.2, Z_B1 + 0.016), (-8.2, 6.2, Z_B1 + 0.016),
                "SCPA_Rug_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    # Plush 3-seat charcoal sofa w/ smooth-beveled rounded_cushion base, back, arms & cushions (`INT-R2-2`!)
    mb_furn.rounded_cushion(-7.80, -6.95, 2.40, 5.20, Z_B1 + 0.14, Z_B1 + 0.32, "SCPA_Fabric_Charcoal", bevel=0.045)
    mb_furn.rounded_cushion(-7.82, -7.48, 2.40, 5.20, Z_B1 + 0.33, Z_B1 + 0.88, "SCPA_Fabric_Charcoal", bevel=0.065)
    mb_furn.rounded_cushion(-7.50, -6.94, 2.38, 2.63, Z_B1 + 0.33, Z_B1 + 0.68, "SCPA_Fabric_Charcoal", bevel=0.065)
    mb_furn.rounded_cushion(-7.50, -6.94, 4.97, 5.22, Z_B1 + 0.33, Z_B1 + 0.68, "SCPA_Fabric_Charcoal", bevel=0.065)
    for ci in range(3):
        vy0 = 2.66 + ci * 0.78
        mb_furn.rounded_cushion(-7.48, -6.92, vy0, vy0 + 0.74, Z_B1 + 0.33, Z_B1 + 0.49, "SCPA_Fabric_Charcoal", bevel=0.048)
        mb_furn.rounded_cushion(-7.48, -7.26, vy0 + 0.03, vy0 + 0.71, Z_B1 + 0.50, Z_B1 + 0.85, "SCPA_Fabric_Charcoal", bevel=0.055)
    # 3 soft angled pillow cushions resting naturally at a slight tilt against sofa back (NOT vertical circular pancakes!)
    for pv_p, pmat_p in [(2.92, "SCPA_Fabric_Gold"), (3.80, "SCPA_Fabric_Burgundy"), (4.68, "SCPA_Fabric_Gold")]:
        mb_furn.rounded_cushion(-7.26, -7.12, pv_p - 0.19, pv_p + 0.19, Z_B1 + 0.50, Z_B1 + 0.80, pmat_p, bevel=0.055)
    for lu, lv in [(-7.72, 2.48), (-7.02, 2.48), (-7.72, 5.12), (-7.02, 5.12)]:
        mb_furn.cyl(lu, lv, Z_B1 + 0.008, Z_B1 + 0.138, 0.022, 0.028, 8, "SCPA_Wood_Walnut")
    # Sleek Mid-Century Brass Floor Lamp beside North end of Sofa!
    mb_metal.cyl(-7.45, 5.65, Z_B1 + 0.022, Z_B1 + 0.055, 0.18, 0.16, 16, "SCPA_Brass")
    mb_metal.cyl(-7.45, 5.65, Z_B1 + 0.058, Z_B1 + 1.56, 0.014, 0.012, 10, "SCPA_Brass")
    mb_lum.cyl(-7.45, 5.65, Z_B1 + 1.48, Z_B1 + 1.76, 0.22, 0.17, 18, "SCPA_Light_Warm", cap_b=False, cap_t=False)
    # Grounded Walnut Coffee Table w/ 4 Legs + Concert Programs, Ceramic Mugs & Brass Tray!
    mb_furn.box(-6.20, -5.20, 3.05, 4.55, Z_B1 + 0.42, Z_B1 + 0.47, "SCPA_Wood_Walnut")
    for lu, lv in [(-6.12, 3.12), (-5.28, 3.12), (-6.12, 4.48), (-5.28, 4.48)]:
        mb_furn.cyl(lu, lv, Z_B1 + 0.018, Z_B1 + 0.418, 0.022, 0.022, 8, "SCPA_Iron_Black")
    mb_art.quad((-5.92, 3.30, Z_B1 + 0.478), (-5.52, 3.30, Z_B1 + 0.478),
                (-5.52, 3.68, Z_B1 + 0.478), (-5.92, 3.68, Z_B1 + 0.478),
                "SCPA_SheetMusic_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    mb_metal.cyl(-5.68, 4.10, Z_B1 + 0.478, Z_B1 + 0.495, 0.18, 0.18, 16, "SCPA_Brass")
    mb_furn.cyl(-5.74, 4.04, Z_B1 + 0.500, Z_B1 + 0.60, 0.042, 0.045, 12, "SCPA_Porcelain")
    mb_furn.cyl(-5.60, 4.15, Z_B1 + 0.500, Z_B1 + 0.60, 0.042, 0.045, 12, "SCPA_Porcelain")
    # 2 Plush Smooth-Beveled Burgundy Lounge Armchairs (`rounded_cushion` — ZERO razor-sharp 90-deg boxes!)
    for ac_v, s_bk in [(1.85, -1.0), (5.75, 1.0)]:
        mb_furn.rounded_cushion(-6.16, -5.24, ac_v - 0.42, ac_v + 0.42, Z_B1 + 0.14, Z_B1 + 0.34, "SCPA_Fabric_Burgundy", bevel=0.05)
        v_bk0, v_bk1 = (ac_v - 0.44, ac_v - 0.19) if s_bk < 0 else (ac_v + 0.19, ac_v + 0.44)
        v_st0, v_st1 = (ac_v - 0.18, ac_v + 0.42) if s_bk < 0 else (ac_v - 0.42, ac_v + 0.18)
        mb_furn.rounded_cushion(-6.16, -5.24, v_bk0, v_bk1, Z_B1 + 0.348, Z_B1 + 0.86, "SCPA_Fabric_Burgundy", bevel=0.065)
        mb_furn.rounded_cushion(-5.98, -5.42, v_st0, v_st1, Z_B1 + 0.348, Z_B1 + 0.50, "SCPA_Fabric_Burgundy", bevel=0.05)
        mb_furn.rounded_cushion(-6.18, -5.99, v_st0, v_st1, Z_B1 + 0.348, Z_B1 + 0.64, "SCPA_Fabric_Burgundy", bevel=0.06)
        mb_furn.rounded_cushion(-5.41, -5.22, v_st0, v_st1, Z_B1 + 0.348, Z_B1 + 0.64, "SCPA_Fabric_Burgundy", bevel=0.06)
        # Soft plump gold lumbar cushion leaning naturally against armchair back
        pv_l = ac_v + (-0.11 if s_bk < 0 else 0.11)
        mb_furn.rounded_cushion(-5.92, -5.48, pv_l - 0.065, pv_l + 0.065, Z_B1 + 0.51, Z_B1 + 0.74, "SCPA_Fabric_Gold", bevel=0.048)
        for lu_a in (-6.08, -5.32):
            for lv_a in (ac_v - 0.36, ac_v + 0.36):
                mb_furn.cyl(lu_a, lv_a, Z_B1 + 0.018, Z_B1 + 0.138, 0.020, 0.025, 8, "SCPA_Wood_Walnut")
    # Framed Slayter Hill Concert Poster on West Green-Room Wall above Sofa
    mb_metal.box(-9.54, -9.49, 2.95, 4.65, Z_B1 + 1.25, Z_B1 + 2.80, "SCPA_Wood_Walnut")
    mb_art.quad((-9.475, 3.01, Z_B1 + 1.31), (-9.475, 4.59, Z_B1 + 1.31),
                (-9.475, 4.59, Z_B1 + 2.74), (-9.475, 3.01, Z_B1 + 2.74),
                "SCPA_Poster_Concert_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    # Lush 18-Frond Arching Parlor Palm in Sculpted Ceramic Planter beside Credenza (`INT-R2-2`!)
    mb_furn.cyl(-9.05, 1.25, Z_B1 + 0.008, Z_B1 + 0.48, 0.19, 0.24, 16, "SCPA_Quartz_Light")
    mb_furn.cyl(-9.05, 1.25, Z_B1 + 0.46, Z_B1 + 0.49, 0.21, 0.21, 14, "SCPA_Mulch")
    for tier_p, (n_fr, r_fr, z_fr) in enumerate([(8, 0.38, 0.92), (10, 0.56, 1.34)]):
        for fi_p in range(n_fr):
            ang_p = math.radians(fi_p * (360.0 / n_fr) + tier_p * 18.0)
            p_m = (-9.05 + r_fr * 0.45 * math.cos(ang_p), 1.25 + r_fr * 0.45 * math.sin(ang_p), Z_B1 + z_fr * 0.86)
            p_t = (-9.05 + r_fr * math.cos(ang_p), 1.25 + r_fr * math.sin(ang_p), Z_B1 + z_fr - 0.08 * tier_p)
            mb_site.tube((-9.05, 1.25, Z_B1 + 0.48), p_m, 0.011, "SCPA_Arborvitae_Dark", r1=0.007, segs=6)
            mb_site.tube(p_m, p_t, 0.007, "SCPA_Arborvitae_Mid", r1=0.004, segs=5)
            # 3 layered broad palm foliage fronds fanning along each arching stem!
            for lf_k in (0.55, 0.80, 1.00):
                lu_f = p_m[0] + (p_t[0] - p_m[0]) * lf_k
                lv_f = p_m[1] + (p_t[1] - p_m[1]) * lf_k
                lz_f = p_m[2] + (p_t[2] - p_m[2]) * lf_k + 0.03 * (1.0 - lf_k)
                mb_site.ellipsoid(lu_f, lv_f, lz_f, 0.16, 0.075, 0.032,
                                  "SCPA_Arborvitae_Mid" if (fi_p + tier_p) % 2 == 0 else "SCPA_Arborvitae_Dark",
                                  segs=8, rings=4, ang_deg=math.degrees(ang_p))
    # Detailed Refreshment Credenza w/ Recessed Dark Toe-Kick, 4 Framed Inset-Panel Doors, Brass Pulls & 3D Coffee Station (`INT-R2-2`!)
    mb_furn.box(-9.45, -8.92, -2.48, 0.48, Z_B1 + 0.008, Z_B1 + 0.10, "SCPA_Baseboard_Dark")  # Recessed toe-kick!
    mb_furn.box(-9.45, -8.86, -2.50, 0.50, Z_B1 + 0.106, Z_B1 + 0.88, "SCPA_Wood_Oak")
    for di_c in range(4):
        dv0 = -2.44 + di_c * 0.73
        dv1 = dv0 + 0.68
        mb_furn.box(-8.854, -8.832, dv0, dv1, Z_B1 + 0.14, Z_B1 + 0.84, "SCPA_Wood_Walnut")
        mb_furn.box(-8.830, -8.820, dv0 + 0.04, dv1 - 0.04, Z_B1 + 0.18, Z_B1 + 0.80, "SCPA_Wood_Oak")
        mb_metal.box(-8.816, -8.802, (dv1 - 0.07) if di_c % 2 == 0 else (dv0 + 0.05),
                     (dv1 - 0.05) if di_c % 2 == 0 else (dv0 + 0.07), Z_B1 + 0.62, Z_B1 + 0.78, "SCPA_Brass")
    mb_furn.box(-9.46, -8.80, -2.54, 0.54, Z_B1 + 0.886, Z_B1 + 0.93, "SCPA_Quartz_Light")
    # Real 3D coffee brewer (tower body, upper brew head, warming plate, glass carafe w/ dark coffee) + stainless water urn + stacked mugs!
    mb_furn.box(-9.40, -9.18, -1.60, -1.24, Z_B1 + 0.936, Z_B1 + 1.34, "SCPA_Iron_Black")
    mb_furn.box(-9.18, -8.94, -1.58, -1.26, Z_B1 + 1.22, Z_B1 + 1.34, "SCPA_Iron_Black")
    mb_furn.box(-9.18, -8.94, -1.58, -1.26, Z_B1 + 0.936, Z_B1 + 0.97, "SCPA_Iron_Black")
    mb_furn.cyl(-9.06, -1.42, Z_B1 + 0.974, Z_B1 + 1.15, 0.095, 0.075, 14, "SCPA_CorTen_Steel")
    mb_metal.cyl(-9.15, -0.35, Z_B1 + 0.936, Z_B1 + 1.30, 0.13, 0.13, 16, "SCPA_Chrome")
    mb_metal.cyl(-9.15, -0.35, Z_B1 + 1.306, Z_B1 + 1.34, 0.14, 0.10, 16, "SCPA_Iron_Black")
    for my_c in (-0.88, -0.74, -0.60):
        mb_furn.cyl(-9.05, my_c, Z_B1 + 0.936, Z_B1 + 1.03, 0.042, 0.046, 12, "SCPA_Porcelain")
    # 6 Suspended Linear LED Pendants + 6 Bright Native AREA Lights across Rehearsal & Green Room!
    for lu_r in (-6.0, 0.0, 6.0):
        for lv_r in (0.2, 5.6):
            add_linear_pendant(mb_lum, lu_r, lv_r, Z_B1_CEIL, 2.6, 0.42, "U")
            add_light(col, root, f"L_Rehearsal_{lu_r:+.0f}_{lv_r:+.0f}", lu_r, lv_r, Z_B1_CEIL - 0.52, 240.0, 3.0, 2.6)

    # --- C. WOMEN'S (WEST) & MEN'S (EAST) PERFORMER DRESSING ROOMS (u in [±3.4..±7.0], v in [-10.4..-3.6]) ---
    for sgn in (-1.0, 1.0):
        tag = "E" if sgn > 0 else "W"
        # Long Hollywood Makeup Vanity Counter along North wall (v = -4.25..-3.65, u in [±3.65..±6.85])
        vu0, vu1 = sorted([sgn * 3.65, sgn * 6.85])
        mb_furn.box(vu0, vu1, -4.22, -3.66, Z_B1 + 0.72, Z_B1 + 0.78, "SCPA_Quartz_Light")
        for su_leg in (vu0 + 0.08, 0.5 * (vu0 + vu1), vu1 - 0.08):
            mb_furn.box(su_leg - 0.04, su_leg + 0.04, -4.18, -3.68, Z_B1 + 0.008, Z_B1 + 0.715, "SCPA_Wood_Walnut")
        # Wide unsplit Hollywood mirror + brushed-chrome bulb light bar + 8 glowing warm frosted vanity globes!
        mb_furn.box(vu0 + 0.08, vu1 - 0.08, -3.68, -3.65, Z_B1 + 0.90, Z_B1 + 2.02, "SCPA_Wood_Walnut")
        mb_furn.quad((vu0 + 0.14, -3.695, Z_B1 + 0.96), (vu1 - 0.14, -3.695, Z_B1 + 0.96),
                     (vu1 - 0.14, -3.695, Z_B1 + 1.96), (vu0 + 0.14, -3.695, Z_B1 + 1.96), "SCPA_Mirror")
        mb_metal.box(vu0 + 0.12, vu1 - 0.12, -3.72, -3.66, Z_B1 + 2.035, Z_B1 + 2.10, "SCPA_Chrome")
        for bi in range(8):
            bu_g = vu0 + 0.25 + (vu1 - vu0 - 0.50) * bi / 7.0
            mb_lum.ellipsoid(bu_g, -3.765, Z_B1 + 2.068, 0.044, 0.044, 0.044, "SCPA_Light_Warm", segs=10, rings=5)
        # Richly Dressed Dressing Counter Props across ALL 3 Stations (`INT-R2-1`: makeup case, brush cup, tissue box, bottles & trays!)
        # Station 1 (Left): Tissue box + popped white tissue + brass brush cup w/ 4 slender brushes
        mb_furn.box(vu0 + 0.22, vu0 + 0.46, -4.04, -3.88, Z_B1 + 0.786, Z_B1 + 0.87, "SCPA_Ivory")
        mb_furn.quad((vu0 + 0.30, -3.96, Z_B1 + 0.872), (vu0 + 0.38, -3.96, Z_B1 + 0.872),
                     (vu0 + 0.40, -3.94, Z_B1 + 0.95), (vu0 + 0.28, -3.94, Z_B1 + 0.95), "SCPA_Porcelain")
        mb_metal.cyl(vu0 + 0.62, -3.86, Z_B1 + 0.786, Z_B1 + 0.89, 0.038, 0.042, 12, "SCPA_Brass")
        for bk_i in range(4):
            mb_furn.tube((vu0 + 0.62, -3.86, Z_B1 + 0.86), (vu0 + 0.59 + bk_i * 0.02, -3.84 - (bk_i % 2) * 0.03, Z_B1 + 0.98), 0.005, "SCPA_Iron_Black", segs=5)
        # Station 2 (Center): Open hinged black makeup palette case + mirror lid + hairspray bottle
        uc_v = 0.5 * (vu0 + vu1)
        mb_furn.box(uc_v - 0.16, uc_v + 0.16, -4.08, -3.84, Z_B1 + 0.786, Z_B1 + 0.84, "SCPA_Iron_Black")
        mb_furn.prism_quad(
            [(uc_v - 0.16, -3.85, Z_B1 + 0.84), (uc_v + 0.16, -3.85, Z_B1 + 0.84), (uc_v + 0.16, -3.83, Z_B1 + 0.84), (uc_v - 0.16, -3.83, Z_B1 + 0.84)],
            [(uc_v - 0.16, -3.77, Z_B1 + 1.04), (uc_v + 0.16, -3.77, Z_B1 + 1.04), (uc_v + 0.16, -3.75, Z_B1 + 1.04), (uc_v - 0.16, -3.75, Z_B1 + 1.04)],
            "SCPA_Iron_Black"
        )
        mb_metal.cyl(uc_v + 0.28, -3.88, Z_B1 + 0.786, Z_B1 + 0.98, 0.028, 0.028, 10, "SCPA_Chrome")
        # Station 3 (Right): Brass cosmetic tray + porcelain lotion bottle + burgundy pouch + water bottle
        mb_metal.box(vu1 - 0.76, vu1 - 0.34, -4.08, -3.80, Z_B1 + 0.786, Z_B1 + 0.806, "SCPA_Brass")
        mb_furn.cyl(vu1 - 0.62, -3.90, Z_B1 + 0.810, Z_B1 + 0.94, 0.032, 0.026, 12, "SCPA_Porcelain")
        mb_furn.rounded_cushion(vu1 - 0.54, vu1 - 0.38, -4.02, -3.90, Z_B1 + 0.810, Z_B1 + 0.89, "SCPA_Fabric_Burgundy", bevel=0.025)
        mb_furn.cyl(vu1 - 0.22, -3.90, Z_B1 + 0.786, Z_B1 + 0.97, 0.034, 0.028, 12, "SCPA_Glass_Clear")
        # Framed Performer Callboard on Inner Wall North of Doorway (`v = -5.45..-4.15`, 100% framed in `int_07`!)
        u_dr_in = sgn * 3.43
        u_cb = u_dr_in + (-0.015 if sgn < 0 else 0.015)
        mb_metal.box(u_cb - 0.018, u_cb + 0.018, -5.45, -4.15, Z_B1 + 1.28, Z_B1 + 2.28, "SCPA_Wood_Walnut")
        if sgn < 0:
            mb_art.quad((u_cb - 0.022, -4.20, Z_B1 + 1.33), (u_cb - 0.022, -5.40, Z_B1 + 1.33),
                        (u_cb - 0.022, -5.40, Z_B1 + 2.23), (u_cb - 0.022, -4.20, Z_B1 + 2.23),
                        "SCPA_Callboard_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
        else:
            mb_art.quad((u_cb + 0.022, -5.40, Z_B1 + 1.33), (u_cb + 0.022, -4.20, Z_B1 + 1.33),
                        (u_cb + 0.022, -4.20, Z_B1 + 2.23), (u_cb + 0.022, -5.40, Z_B1 + 2.23),
                        "SCPA_Callboard_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
        # 3 Swivel Vanity Stools w/ plush rounded seats & chrome footrest rings
        for si_s in range(3):
            su_s = vu0 + 0.55 + (vu1 - vu0 - 1.10) * si_s / 2.0
            mb_furn.cyl(su_s, -4.72, Z_B1 + 0.008, Z_B1 + 0.04, 0.19, 0.19, 14, "SCPA_Chrome")
            mb_furn.cyl(su_s, -4.72, Z_B1 + 0.045, Z_B1 + 0.50, 0.025, 0.025, 10, "SCPA_Chrome")
            mb_furn.ellipsoid(su_s, -4.72, Z_B1 + 0.53, 0.185, 0.185, 0.045, "SCPA_Fabric_Burgundy" if sgn < 0 else "SCPA_Fabric_Charcoal", segs=16, rings=6)
        # Bank of 6 Full-Height Steel Performer Lockers along South wall (v = -10.48..-9.98)!
        for li in range(6):
            lu0 = vu0 + li * 0.48
            mb_furn.box(lu0 + 0.01, lu0 + 0.46, -10.48, -9.98, Z_B1 + 0.008, Z_B1 + 1.92, "SCPA_Locker_Steel")
            mb_metal.box(lu0 + 0.36, lu0 + 0.41, -9.97, -9.95, Z_B1 + 1.05, Z_B1 + 1.18, "SCPA_Chrome")
        # Brushed-Chrome Garment Rack positioned neatly in mid-ground along Outer Stair Wall (`v = -7.65..-5.95`, 1.55m clear of `int_07` lens!) w/ Sculpted Contoured Concert Jackets/Gowns
        gr_u = sgn * 6.58
        mb_metal.tube((gr_u, -7.65, Z_B1 + 0.04), (gr_u, -5.95, Z_B1 + 0.04), 0.016, "SCPA_Chrome", segs=6)
        mb_metal.cyl(gr_u, -7.60, Z_B1 + 0.04, Z_B1 + 1.68, 0.015, 0.015, 6, "SCPA_Chrome")
        mb_metal.cyl(gr_u, -6.00, Z_B1 + 0.04, Z_B1 + 1.68, 0.015, 0.015, 6, "SCPA_Chrome")
        mb_metal.tube((gr_u, -7.65, Z_B1 + 1.66), (gr_u, -5.95, Z_B1 + 1.66), 0.016, "SCPA_Chrome", segs=6)
        for gi in range(5):
            gv_c = -7.42 + gi * 0.31
            mb_metal.tube((gr_u, gv_c, Z_B1 + 1.66), (gr_u - 0.16, gv_c, Z_B1 + 1.54), 0.005, "SCPA_Chrome", segs=5)
            mb_metal.tube((gr_u, gv_c, Z_B1 + 1.66), (gr_u + 0.16, gv_c, Z_B1 + 1.54), 0.005, "SCPA_Chrome", segs=5)
            gmat = "SCPA_Fabric_Charcoal" if gi % 2 == 0 else "SCPA_Fabric_Burgundy"
            # Sculpted contoured draped concert jacket/gown (rounded shoulders, narrowed waist, flared hem, angled sleeves & white dress collar!)
            mb_furn.ellipsoid(gr_u, gv_c, Z_B1 + 1.51, 0.18, 0.042, 0.06, gmat, segs=12, rings=5)       # Rounded sculpted shoulders
            mb_furn.ellipsoid(gr_u, gv_c, Z_B1 + 1.54, 0.055, 0.032, 0.032, "SCPA_Ivory", segs=10, rings=4)  # Crisp white collar
            z_hem = Z_B1 + (0.62 if gi % 2 == 1 else 0.92)  # Longer gowns alternating w/ concert tux jackets!
            mb_furn.cyl(gr_u, gv_c, z_hem, Z_B1 + 1.49, 0.13 if gi % 2 == 1 else 0.11, 0.12, 12, gmat)  # Softly draped torso/skirt
            # Left & right draped hanging jacket sleeves!
            mb_furn.tube((gr_u - 0.16, gv_c, Z_B1 + 1.50), (gr_u - 0.21, gv_c, Z_B1 + 0.98), 0.036, gmat, r1=0.028, segs=8)
            mb_furn.tube((gr_u + 0.16, gv_c, Z_B1 + 1.50), (gr_u + 0.21, gv_c, Z_B1 + 0.98), 0.036, gmat, r1=0.028, segs=8)
        # Continuous dark cove baseboards inside Dressing Rooms!
        mb_metal.box(min(vu0, vu1), max(vu0, vu1), -3.68, -3.655, Z_B1 + 0.006, Z_B1 + 0.12, "SCPA_Baseboard_Dark")
        mb_metal.box(u_dr_in - 0.012, u_dr_in + 0.012, -10.48, -6.82, Z_B1 + 0.006, Z_B1 + 0.12, "SCPA_Baseboard_Dark")
        mb_metal.box(u_dr_in - 0.012, u_dr_in + 0.012, -5.58, -3.68, Z_B1 + 0.006, Z_B1 + 0.12, "SCPA_Baseboard_Dark")
        # 2 Suspended Linear Pendants + Bright Native AREA Lights in each Dressing Room!
        for lv_d in (-8.4, -5.2):
            add_linear_pendant(mb_lum, sgn * 5.2, lv_d, Z_B1_CEIL, 2.2, 0.36, "U")
            add_light(col, root, f"L_Dressing_{tag}_{lv_d:.0f}", sgn * 5.2, lv_d, Z_B1_CEIL - 0.46, 175.0, 2.2, 2.0)

    # --- D. SW INSTRUMENT & RISER STORAGE VAULT (u in [-13.3, -3.5], v in [-15.3, -10.7]) ---
    # 2 Heavy Steel Racking Units loaded w/ Detailed ATA Flight Cases & Labeled Storage Bins + Chair Cart, Nested Concert Risers, Stand Rack & Wall Cable Hooks (`INT-R2-4`!)
    for idx_r, ru_st in enumerate((-12.3, -9.3)):
        for c_u in (ru_st - 0.80, ru_st + 0.80):
            for c_v in (-13.65, -12.75):
                mb_metal.cyl(c_u, c_v, Z_B1 + 0.008, Z_B1 + 2.24, 0.025, 0.025, 6, "SCPA_Iron_Black")
        for si_sh, sz in enumerate((0.42, 1.14, 1.84)):
            mb_furn.box(ru_st - 0.82, ru_st + 0.82, -13.68, -12.72, Z_B1 + sz, Z_B1 + sz + 0.04, "SCPA_Wood_Oak")
            if (idx_r + si_sh) % 2 == 0:
                add_flight_case(mb_furn, mb_metal, ru_st, -13.20, Z_B1 + sz + 0.042, du=1.18, dv=0.66, h=0.44, casters=False)
            else:
                # Paired varied-color equipment totes (slate gray + amber gold!)
                mb_furn.box(ru_st - 0.68, ru_st - 0.06, -13.52, -12.88, Z_B1 + sz + 0.046, Z_B1 + sz + 0.40, "SCPA_Stall_Slate")
                mb_furn.box(ru_st - 0.70, ru_st - 0.04, -13.54, -12.86, Z_B1 + sz + 0.404, Z_B1 + sz + 0.45, "SCPA_Iron_Black")
                mb_furn.box(ru_st + 0.06, ru_st + 0.68, -13.52, -12.88, Z_B1 + sz + 0.046, Z_B1 + sz + 0.36, "SCPA_Fabric_Gold")
                mb_furn.box(ru_st + 0.04, ru_st + 0.70, -13.54, -12.86, Z_B1 + sz + 0.364, Z_B1 + sz + 0.41, "SCPA_Iron_Black")
    # Rolling Nested Concert Riser Dolly along North Storage Wall (`u = -7.6..-5.2, v = -11.5..-10.85`): 3 stacked black/oak choral risers!
    mb_metal.box(-7.55, -5.25, -11.55, -10.85, Z_B1 + 0.09, Z_B1 + 0.14, "SCPA_Iron_Black")
    for cu_d in (-7.40, -5.40):
        for cv_d in (-11.45, -10.95):
            mb_metal.cyl(cu_d, cv_d, Z_B1 + 0.008, Z_B1 + 0.088, 0.036, 0.036, 8, "SCPA_Iron_Black")
    for ri_s in range(3):
        zr = Z_B1 + 0.15 + ri_s * 0.22
        mb_furn.box(-7.50, -5.30, -11.50, -10.90, zr, zr + 0.14, "SCPA_Iron_Black")
        mb_furn.box(-7.46, -5.34, -11.46, -10.94, zr + 0.144, zr + 0.18, "SCPA_Wood_Oak")
    # Rolling Folding-Chair Storage Cart (`u = -10.9..-9.1, v = -11.6..-10.9`) loaded w/ 8 stacked concert chairs!
    mb_metal.box(-10.85, -9.15, -11.55, -10.90, Z_B1 + 0.08, Z_B1 + 0.12, "SCPA_Iron_Black")
    for cu_c in (-10.80, -9.20):
        mb_metal.cyl(cu_c, -11.50, Z_B1 + 0.12, Z_B1 + 1.05, 0.016, 0.016, 6, "SCPA_Iron_Black")
        mb_metal.cyl(cu_c, -10.95, Z_B1 + 0.12, Z_B1 + 1.05, 0.016, 0.016, 6, "SCPA_Iron_Black")
    for ci_st in range(8):
        cu_ch = -10.68 + ci_st * 0.19
        mb_furn.box(cu_ch - 0.04, cu_ch + 0.04, -11.48, -10.98, Z_B1 + 0.14, Z_B1 + 0.96,
                    "SCPA_Fabric_Burgundy" if ci_st % 2 == 0 else "SCPA_Fabric_Charcoal")
    # Rolling Music-Stand Rack Cart (`u = -7.3..-5.8, v = -14.8..-14.1`) holding 6 nested black music stands!
    mb_metal.box(-7.25, -5.85, -14.75, -14.15, Z_B1 + 0.08, Z_B1 + 0.12, "SCPA_Iron_Black")
    mb_metal.tube((-7.20, -14.45, Z_B1 + 0.95), (-5.90, -14.45, Z_B1 + 0.95), 0.018, "SCPA_Chrome", segs=6)
    for si_m in range(6):
        su_m = -7.08 + si_m * 0.21
        mb_furn.box(su_m - 0.02, su_m + 0.02, -14.68, -14.22, Z_B1 + 0.96, Z_B1 + 1.24, "SCPA_Iron_Black")
        mb_metal.cyl(su_m, -14.45, Z_B1 + 0.12, Z_B1 + 0.95, 0.011, 0.011, 6, "SCPA_Iron_Black")
    # Wall-Mounted Steel Cable-Hook Rack along North Storage Wall (`v = -10.72`) holding 5 coiled black XLR/power cable loops!
    mb_metal.box(-12.80, -11.20, -10.76, -10.70, Z_B1 + 1.56, Z_B1 + 1.66, "SCPA_Chrome")
    for ci_cb in range(5):
        uc_cb = -12.60 + ci_cb * 0.30
        mb_metal.tube((uc_cb, -10.76, Z_B1 + 1.61), (uc_cb, -10.88, Z_B1 + 1.61), 0.010, "SCPA_Chrome", segs=6)
        mb_furn.cyl(uc_cb, -10.84, Z_B1 + 1.26, Z_B1 + 1.60, 0.095, 0.095, 12, "SCPA_Iron_Black")
        mb_furn.cyl(uc_cb, -10.84, Z_B1 + 1.28, Z_B1 + 1.58, 0.055, 0.055, 10, "SCPA_Safety_Yellow")
    # Storage vault perimeter dark cove baseboards
    mb_metal.box(-13.42, -3.45, -10.70, -10.68, Z_B1 + 0.006, Z_B1 + 0.12, "SCPA_Baseboard_Dark")
    mb_metal.box(-13.44, -13.42, -15.32, -10.70, Z_B1 + 0.006, Z_B1 + 0.12, "SCPA_Baseboard_Dark")
    add_linear_pendant(mb_lum, -8.8, -13.0, Z_B1_CEIL, 2.6, 0.35, "U")
    add_light(col, root, "L_Storage_SW", -8.8, -13.0, Z_B1_CEIL - 0.45, 220.0, 3.2, 2.6, color=(1.0, 0.97, 0.92))

    # --- E. SE AV SOUND-CONTROL, LIGHTING DIMMER & MECHANICAL ROOM (u in [+3.5, +13.3], v in [-15.3, -10.7]) ---
    # Theatrical Lighting Dimmer & Audio Amplifier Racks w/ Chrome Rack-Unit Faceplates, Status LEDs & Vertical Conduits!
    for ru_rk in (8.6, 9.8, 11.0):
        mb_furn.box(ru_rk - 0.42, ru_rk + 0.42, -11.55, -10.80, Z_B1 + 0.008, Z_B1 + 2.15, "SCPA_Iron_Black")
        mb_metal.cyl(ru_rk, -10.95, Z_B1 + 2.16, Z_B1_CEIL - 0.01, 0.022, 0.022, 8, "SCPA_HVAC_Galv")
        for rui in range(6):
            rz_u = Z_B1 + 0.40 + rui * 0.24
            mb_metal.box(ru_rk - 0.36, ru_rk + 0.36, -11.57, -11.555, rz_u, rz_u + 0.16, "SCPA_Stall_Slate")
            mb_metal.box(ru_rk - 0.32, ru_rk - 0.24, -11.59, -11.575, rz_u + 0.05, rz_u + 0.11, "SCPA_Chrome")
            mb_metal.box(ru_rk + 0.24, ru_rk + 0.32, -11.59, -11.575, rz_u + 0.05, rz_u + 0.11, "SCPA_Chrome")
        mb_lum.box(ru_rk - 0.30, ru_rk + 0.30, -11.58, -11.565, Z_B1 + 1.92, Z_B1 + 1.98, "SCPA_Screen_Blue")
    # Digital Sound Mixing Console Desk w/ Sloped Fader Deck, Knobs, LED Meter Strip, Dual OLED Monitors & Nearfield Studio Speakers (`INT-R2-4`!)
    mb_furn.box(4.4, 7.2, -12.2, -11.2, Z_B1 + 0.74, Z_B1 + 0.80, "SCPA_Wood_Oak")
    for du_l in (4.5, 7.1):
        for dv_l in (-12.1, -11.3):
            mb_metal.cyl(du_l, dv_l, Z_B1 + 0.008, Z_B1 + 0.735, 0.025, 0.025, 6, "SCPA_Iron_Black")
    # Sloped ergonomic mixing console body
    mb_furn.prism_quad(
        [(4.75, -12.10, Z_B1 + 0.806), (6.85, -12.10, Z_B1 + 0.806), (6.85, -11.46, Z_B1 + 0.806), (4.75, -11.46, Z_B1 + 0.806)],
        [(4.75, -12.10, Z_B1 + 0.87), (6.85, -12.10, Z_B1 + 0.87), (6.85, -11.46, Z_B1 + 0.96), (4.75, -11.46, Z_B1 + 0.96)],
        "SCPA_Iron_Black"
    )
    for fi_m in range(14):
        fu_m = 4.88 + fi_m * 0.14
        # Recessed channel fader track + white fader cap + rotary EQ knob!
        fv_cap = -12.00 + 0.09 * ((fi_m * 3) % 4) / 3.0
        fz_cap = Z_B1 + 0.885 + (fv_cap + 12.10) * 0.14
        mb_metal.box(fu_m - 0.016, fu_m + 0.016, fv_cap - 0.016, fv_cap + 0.016, fz_cap, fz_cap + 0.024, "SCPA_Ivory")
        mb_metal.cyl(fu_m, -11.74, Z_B1 + 0.918, Z_B1 + 0.945, 0.014, 0.014, 8, "SCPA_Chrome")
        mb_metal.cyl(fu_m, -11.62, Z_B1 + 0.935, Z_B1 + 0.962, 0.014, 0.014, 8, "SCPA_Brass")
    # Glowing console status strip & flanking nearfield studio monitor speakers on desk corners!
    mb_lum.box(4.85, 6.75, -11.54, -11.50, Z_B1 + 0.955, Z_B1 + 0.972, "SCPA_Screen_Blue")
    for su_sp in (4.56, 7.04):
        mb_furn.box(su_sp - 0.12, su_sp + 0.12, -11.68, -11.34, Z_B1 + 0.806, Z_B1 + 1.14, "SCPA_Iron_Black")
        mb_metal.cyl(su_sp, -11.69, Z_B1 + 0.88, Z_B1 + 0.89, 0.065, 0.065, 12, "SCPA_Safety_Yellow")
    # Two sleek thin-bezel OLED studio monitors w/ DAW/DMX telemetry screens on slim pedestals at back of desk!
    for mu_c in (5.35, 6.25):
        mb_metal.cyl(mu_c, -11.32, Z_B1 + 0.806, Z_B1 + 0.98, 0.022, 0.022, 8, "SCPA_Iron_Black")
        mb_furn.box(mu_c - 0.34, mu_c + 0.34, -11.34, -11.30, Z_B1 + 0.98, Z_B1 + 1.38, "SCPA_Iron_Black")
        mb_art.quad((mu_c - 0.31, -11.350, Z_B1 + 1.01), (mu_c + 0.31, -11.350, Z_B1 + 1.01),
                    (mu_c + 0.31, -11.350, Z_B1 + 1.35), (mu_c - 0.31, -11.350, Z_B1 + 1.35),
                    "SCPA_Console_Screen_Mat", uvs=((0, 0), (1, 0), (1, 1), (0, 1)))
    # Contoured Ergonomic Studio Operator Chair w/ Curved Lumbar Backrest, Padded T-Armrests & 5-Star Base (`INT-R2-4`!)
    cu_op, cv_op = 5.80, -12.78
    mb_metal.cyl(cu_op, cv_op, Z_B1 + 0.05, Z_B1 + 0.44, 0.026, 0.022, 10, "SCPA_Chrome")
    for fi_ch in range(5):
        a_ch = math.radians(fi_ch * 72.0)
        mb_metal.tube((cu_op, cv_op, Z_B1 + 0.08), (cu_op + 0.28 * math.cos(a_ch), cv_op + 0.28 * math.sin(a_ch), Z_B1 + 0.03), 0.015, "SCPA_Iron_Black", segs=6)
    mb_furn.ellipsoid(cu_op, cv_op, Z_B1 + 0.46, 0.24, 0.23, 0.045, "SCPA_Fabric_Charcoal", segs=16, rings=6)
    # Curved 4-segment contoured ergonomic lumbar backrest + tubular spine + dual padded T-armrests!
    mb_metal.tube((cu_op, cv_op - 0.14, Z_B1 + 0.42), (cu_op, cv_op - 0.24, Z_B1 + 0.62), 0.016, "SCPA_Iron_Black", segs=6)
    cb_xs = [-0.22, -0.11, 0.0, 0.11, 0.22]
    cb_ys = [-0.18, -0.23, -0.25, -0.23, -0.18]
    for si_c in range(4):
        xa, xb = cb_xs[si_c], cb_xs[si_c + 1]
        ya, yb = cb_ys[si_c], cb_ys[si_c + 1]
        mb_furn.prism_quad(
            [(cu_op + xa, cv_op + ya - 0.022, Z_B1 + 0.56), (cu_op + xb, cv_op + yb - 0.022, Z_B1 + 0.56),
             (cu_op + xb, cv_op + yb + 0.022, Z_B1 + 0.56), (cu_op + xa, cv_op + ya + 0.022, Z_B1 + 0.56)],
            [(cu_op + xa, cv_op + ya - 0.045, Z_B1 + 0.96), (cu_op + xb, cv_op + yb - 0.045, Z_B1 + 0.96),
             (cu_op + xb, cv_op + yb - 0.005, Z_B1 + 0.96), (cu_op + xa, cv_op + ya - 0.005, Z_B1 + 0.96)],
            "SCPA_Fabric_Charcoal", smooth_sides=True
        )
    for sa_o in (-0.25, 0.25):
        mb_metal.cyl(cu_op + sa_o, cv_op - 0.02, Z_B1 + 0.44, Z_B1 + 0.66, 0.014, 0.014, 6, "SCPA_Iron_Black")
        mb_furn.rounded_cushion(cu_op + sa_o - 0.032, cu_op + sa_o + 0.032, cv_op - 0.14, cv_op + 0.10, Z_B1 + 0.66, Z_B1 + 0.70, "SCPA_Iron_Black", bevel=0.015)
    # Detailed Galvanized HVAC Air-Handler Unit w/ Recessed Access Panels, Slatted Intake Louvers, Gauges, Flanged Copper Risers, Red Valves & NEMA Disconnect Boxes (`INT-R2-4`!)
    mb_furn.box(11.9, 13.3, -14.8, -12.4, Z_B1 + 0.008, Z_B1 + 1.95, "SCPA_HVAC_Galv")
    mb_furn.box(12.2, 13.0, -13.9, -13.1, Z_B1 + 1.96, Z_B1_CEIL - 0.02, "SCPA_HVAC_Galv")
    mb_metal.box(12.16, 13.04, -13.94, -13.06, Z_B1 + 2.48, Z_B1 + 2.54, "SCPA_Stall_Slate")  # Duct flange collar
    # 2 Recessed bolted service access panels + chrome latches on West face of HVAC unit (u = 11.88)
    for pv_hv in (-14.15, -13.05):
        mb_metal.box(11.875, 11.895, pv_hv - 0.44, pv_hv + 0.44, Z_B1 + 0.24, Z_B1 + 1.24, "SCPA_Stall_Slate")
        mb_furn.box(11.862, 11.874, pv_hv - 0.38, pv_hv + 0.38, Z_B1 + 0.30, Z_B1 + 1.18, "SCPA_HVAC_Galv")
        mb_metal.box(11.845, 11.860, pv_hv + 0.24, pv_hv + 0.32, Z_B1 + 0.68, Z_B1 + 0.80, "SCPA_Chrome")
    # Slatted intake louver grille + twin circular brass pressure gauges on upper HVAC face
    mb_metal.box(11.875, 11.895, -14.60, -13.45, Z_B1 + 1.38, Z_B1 + 1.82, "SCPA_Iron_Black")
    for li_hv in range(5):
        mb_metal.box(11.860, 11.874, -14.56, -13.49, Z_B1 + 1.42 + li_hv * 0.075, Z_B1 + 1.45 + li_hv * 0.075, "SCPA_Door_Steel_Gray")
    for gv_p in (-13.10, -12.82):
        mb_metal.cyl(11.86, gv_p, Z_B1 + 1.56, Z_B1 + 1.66, 0.065, 0.065, 12, "SCPA_Brass")
        mb_furn.cyl(11.85, gv_p, Z_B1 + 1.57, Z_B1 + 1.65, 0.050, 0.050, 12, "SCPA_Ivory")
    # Twin vertical copper risers w/ bolted pipe flanges & red handwheel shutoff valves!
    for pv_cu in (-14.5, -14.2):
        mb_metal.cyl(11.72, pv_cu, Z_B1 + 0.01, Z_B1_CEIL - 0.02, 0.032, 0.032, 10, "SCPA_Copper_Timpani")
        mb_metal.cyl(11.72, pv_cu, Z_B1 + 1.15, Z_B1 + 1.22, 0.056, 0.056, 10, "SCPA_Brass")
        mb_metal.cyl(11.63, pv_cu, Z_B1 + 1.38, Z_B1 + 1.46, 0.055, 0.055, 12, "SCPA_Fire_Red")  # Red valve wheel!
    # 2 Wall-Mounted NEMA Electrical Disconnect Panels w/ Yellow Safety Decals & Steel EMT Conduits on North Wall (`u = 12.1..13.1`)
    for eu_bx in (12.15, 12.85):
        mb_furn.box(eu_bx - 0.22, eu_bx + 0.22, -10.92, -10.72, Z_B1 + 1.25, Z_B1 + 1.98, "SCPA_Door_Steel_Gray")
        mb_metal.box(eu_bx - 0.10, eu_bx + 0.10, -10.935, -10.922, Z_B1 + 1.68, Z_B1 + 1.82, "SCPA_Safety_Yellow")
        mb_metal.cyl(eu_bx, -10.80, Z_B1 + 1.99, Z_B1_CEIL - 0.01, 0.018, 0.018, 8, "SCPA_HVAC_Galv")
    mb_metal.box(3.45, 13.42, -10.70, -10.68, Z_B1 + 0.006, Z_B1 + 0.12, "SCPA_Baseboard_Dark")
    mb_metal.box(13.42, 13.44, -15.32, -10.70, Z_B1 + 0.006, Z_B1 + 0.12, "SCPA_Baseboard_Dark")
    add_linear_pendant(mb_lum, 8.4, -13.0, Z_B1_CEIL, 2.6, 0.35, "U")
    add_light(col, root, "L_AVMech_SE", 8.4, -13.0, Z_B1_CEIL - 0.45, 220.0, 3.2, 2.6, color=(1.0, 0.97, 0.92))

    # =========================================================================
    # FINALIZE MESHES, VERIFY PACKING & SAVE BLEND
    # =========================================================================
    builders = [
        mb_podium, mb_site, mb_shell, mb_tripod, mb_stelae, mb_glass,
        mb_metal, mb_stage, mb_floor, mb_part, mb_furn, mb_bath, mb_lum, mb_art
    ]
    total_v = total_f = 0
    for b in builders:
        if b.faces:
            o = b.build_object(col, root)
            total_v += len(o.data.vertices)
            total_f += len(o.data.polygons)

    bpy.ops.file.pack_all()
    os.makedirs(os.path.dirname(OUT_BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT_BLEND))

    lights = [o for o in col.objects if o.type == "LIGHT"]
    print(f"[SLAYTER BUILD COMPLETE] Saved {os.path.abspath(OUT_BLEND)}")
    print(f"  Objects: {len(col.objects)} | Meshes: {len([o for o in col.objects if o.type=='MESH'])} "
          f"({total_v:,} verts, {total_f:,} faces) | Native Lights: {len(lights)} | Packed Images: {len(bpy.data.images)}")


if __name__ == "__main__":
    build_slayter_center()
