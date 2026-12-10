"""
Second-Pass Museum-Grade Builder — R228 Family Express #33 (1812 Northwestern Ave)
Asset: modular/buildings/massing_family_express_a07e1fb.blend
Primary Sources:
  - OSM way/374563309 (9-vertex stepped retail footprint, 380.32 m^2)
  - OSM way/860268807 (46.13 m x 7.72 m inline 6-bay fuel pump canopy)
  - Esri & Bing z=19/20 aerials (S01-S04) + 2048x1362 ground photo (S09)
Contract:
  - Direct campus world space (AssetRoot at identity (0,0,0), Z_min = 0.0000 m)
  - Scene: Building_massing_family_express_a07e1fb
  - Sole Collection: Asset_massing_family_express_a07e1fb
"""
import math
import os
import bpy
import bmesh
from mathutils import Vector

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSET_ID = "massing_family_express_a07e1fb"
SCENE_NAME = f"Building_{ASSET_ID}"
COL_NAME = f"Asset_{ASSET_ID}"
ROOT_NAME = f"AssetRoot_{ASSET_ID}"
BLEND_OUT = os.path.join(ROOT_DIR, "modular", "buildings", f"{ASSET_ID}.blend")
TEX_DIR = os.path.join(ROOT_DIR, "audit", ASSET_ID, "second_pass", "revision_r01", "textures")

# ==============================================================================
# 1. EXACT ORTHOGONAL LOCAL FRAME ANCHORED TO OSM WAY 374563309 (30.621 DEG CCW)
# ==============================================================================
# Origin = SW corner v3 (-565.898756, 1992.701632)
O_X, O_Y = -565.898756, 1992.701632
TH = math.radians(30.621)
CT, ST = math.cos(TH), math.sin(TH)  # +u = WSW->ENE depth, +v = SSE->NNW frontage

# Vertical datum constants (meters above grade Z = 0.000)
Z_F1 = 0.12         # Retail interior finished floor
Z_C1 = 3.45         # 2x4 ACT interior ceiling soffit
Z_BRK_TOP = 3.55    # Top of russet running-bond brick wall
Z_FRZ_TOP = 3.95    # Top of signature golden-yellow frieze band (S09!)
Z_EAVE = 4.15       # Top of white aluminum box cornice / gutter
Z_MANS_TOP = 6.35   # Top of brown-charcoal shingle hipped mansard roof
Z_WELL = 6.22       # Recessed white TPO mechanical roof well deck (S02!)
Z_PARAPET = 6.95    # Stepped white mechanical parapet screen top (S09!)
WALL_T = 0.34       # Exterior masonry + cavity + interior drywall depth
INT_T = 0.14        # Interior drywall partition thickness


def pt_xy(u, v):
    return (O_X + u * CT - v * ST, O_Y + u * ST + v * CT)


def pt(u, v, z):
    return Vector((O_X + u * CT - v * ST, O_Y + u * ST + v * CT, z))


# ==============================================================================
# 2. WATERTIGHT BMesh GEOMETRY BUILDER (0 NON-MANIFOLD, 0 INVERTED, 0 MIRROR UV)
# ==============================================================================
class GeomBuilder:
    def __init__(self):
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")

    def _add_face(self, verts, mat_idx, uv_coords=None, uv_scale=0.5, smooth=False):
        try:
            f = self.bm.faces.new(verts)
        except ValueError:
            return None
        f.material_index = mat_idx
        f.smooth = smooth
        f.normal_update()
        if uv_coords is not None:
            for lp, uv in zip(f.loops, uv_coords):
                lp[self.uv_layer].uv = uv
        else:
            n = f.normal
            if abs(n.z) > 0.72:
                for lp in f.loops:
                    co = lp.vert.co
                    du = (co.x - O_X) * CT + (co.y - O_Y) * ST
                    dv = -(co.x - O_X) * ST + (co.y - O_Y) * CT
                    lp[self.uv_layer].uv = (du * uv_scale, dv * uv_scale)
            else:
                hlen = math.hypot(n.x, n.y)
                tx, ty = (-n.y / hlen, n.x / hlen) if hlen > 1e-5 else (1.0, 0.0)
                for lp in f.loops:
                    co = lp.vert.co
                    lp[self.uv_layer].uv = ((co.x * tx + co.y * ty) * uv_scale, co.z * uv_scale)
            uvs = [lp[self.uv_layer].uv for lp in f.loops]
            a2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y
                     for i in range(len(uvs)))
            if a2 < 0.0:
                for lp in f.loops:
                    uv = lp[self.uv_layer].uv
                    lp[self.uv_layer].uv = (-uv.x, uv.y)
        return f

    def add_box(self, u0, u1, v0, v1, z0, z1, mat_idx, uv_scale=0.48):
        if u1 - u0 < 1e-4 or v1 - v0 < 1e-4 or z1 - z0 < 1e-4:
            return
        pts = [
            pt(u0, v0, z0), pt(u1, v0, z0), pt(u1, v1, z0), pt(u0, v1, z0),
            pt(u0, v0, z1), pt(u1, v0, z1), pt(u1, v1, z1), pt(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            self._add_face([vs[i] for i in idxs], mat_idx, uv_scale=uv_scale)

    def add_beveled_box(self, u0, u1, v0, v1, z0, z1, mat_idx, bevel_w=0.025, segs=3, uv_scale=0.48):
        """Convex beveled box (ALWAYS profile=0.5, segs>=2 -> zero Blender 5.3 concave ziggurat bug!)."""
        if u1 - u0 < 1e-3 or v1 - v0 < 1e-3 or z1 - z0 < 1e-3:
            return
        bw = min(bevel_w, 0.34 * min(u1 - u0, v1 - v0, z1 - z0))
        pts = [
            pt(u0, v0, z0), pt(u1, v0, z0), pt(u1, v1, z0), pt(u0, v1, z0),
            pt(u0, v0, z1), pt(u1, v0, z1), pt(u1, v1, z1), pt(u0, v1, z1),
        ]
        vs = [self.bm.verts.new(p) for p in pts]
        fs = []
        for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            f = self._add_face([vs[i] for i in idxs], mat_idx, uv_scale=uv_scale)
            if f:
                fs.append(f)
        edges = list({e for f in fs for e in f.edges})
        res = bmesh.ops.bevel(self.bm, geom=edges, offset=bw, segments=segs, profile=0.5,
                              affect="EDGES", clamp_overlap=True)
        for nf in res.get("faces", []):
            nf.material_index = mat_idx
            nf.smooth = False
            nf.normal_update()
            for lp in nf.loops:
                co = lp.vert.co
                lp[self.uv_layer].uv = (co.x * uv_scale, co.z * uv_scale)
            uvs = [lp[self.uv_layer].uv for lp in nf.loops]
            a2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y
                     for i in range(len(uvs)))
            if a2 < 0.0:
                for lp in nf.loops:
                    uv = lp[self.uv_layer].uv
                    lp[self.uv_layer].uv = (-uv.x, uv.y)

    def add_prism_uv(self, pts_uv, z0, z1, mat_idx, uv_scale=0.48):
        if z1 - z0 < 1e-4 or len(pts_uv) < 3:
            return
        pts_xy = [pt_xy(u, v) for u, v in pts_uv]
        s = sum(pts_xy[i][0] * pts_xy[(i + 1) % len(pts_xy)][1] -
                pts_xy[(i + 1) % len(pts_xy)][0] * pts_xy[i][1] for i in range(len(pts_xy)))
        ring = list(pts_xy) if s > 0 else list(reversed(pts_xy))
        n = len(ring)
        vb = [self.bm.verts.new(Vector((x, y, z0))) for x, y in ring]
        vt = [self.bm.verts.new(Vector((x, y, z1))) for x, y in ring]
        if n <= 4:
            self._add_face(list(reversed(vb)), mat_idx, uv_scale=uv_scale)
            self._add_face(vt, mat_idx, uv_scale=uv_scale)
        else:
            from mathutils.geometry import tessellate_polygon
            tris = tessellate_polygon([[Vector((x, y, 0.0)) for x, y in ring]])
            for a, b, c in tris:
                self._add_face((vb[c], vb[b], vb[a]), mat_idx, uv_scale=uv_scale)
                self._add_face((vt[a], vt[b], vt[c]), mat_idx, uv_scale=uv_scale)
        for i in range(n):
            j = (i + 1) % n
            self._add_face((vb[i], vb[j], vt[j], vt[i]), mat_idx, uv_scale=uv_scale)

    def add_quad_prism(self, p0, p1, p2, p3, q0, q1, q2, q3, mat_idx, uv_scale=0.55, eave_uv=False):
        vs = [self.bm.verts.new(p) for p in (p0, p1, p2, p3, q0, q1, q2, q3)]
        faces = []
        for idxs in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            f = self._add_face([vs[i] for i in idxs], mat_idx, uv_scale=uv_scale)
            if f:
                faces.append(f)
        cent = sum((v.co for v in vs), Vector()) / 8.0
        vol6 = sum((v0.co - cent).dot((v1.co - cent).cross(v2.co - cent))
                   for f in faces for v0, v1, v2 in [(f.verts[0], f.verts[k], f.verts[k + 1]) for k in range(1, len(f.verts) - 1)])
        if vol6 < 0:
            bmesh.ops.reverse_faces(self.bm, faces=faces)
            for f in faces:
                uvs = [lp[self.uv_layer].uv for lp in f.loops]
                a2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
                if a2 < 0.0:
                    for lp in f.loops:
                        uv = lp[self.uv_layer].uv
                        lp[self.uv_layer].uv = (-uv.x, uv.y)
        if eave_uv and len(faces) >= 2:
            # Explicit right-handed eave-horizontal shingle projection on top roof slope (q0->q1 = eave!)
            f_top = faces[1]
            f_top.normal_update()
            ex = (q1 - q0).normalized()
            n_t = f_top.normal.normalized()
            ey = n_t.cross(ex).normalized()
            for lp in f_top.loops:
                d = lp.vert.co - q0
                lp[self.uv_layer].uv = (d.dot(ex) * uv_scale, d.dot(ey) * uv_scale)
            uvs = [lp[self.uv_layer].uv for lp in f_top.loops]
            a2 = sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs)))
            if a2 < 0.0:
                for lp in f_top.loops:
                    uv = lp[self.uv_layer].uv
                    lp[self.uv_layer].uv = (-uv.x, uv.y)

    def add_cyl_z(self, cu, cv, z0, z1, r_bot, r_top, segs, mat_idx, smooth=False):
        if z1 - z0 < 1e-4:
            return
        vb, vt = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            vb.append(self.bm.verts.new(pt(cu + r_bot * ca, cv + r_bot * sa, z0)))
            vt.append(self.bm.verts.new(pt(cu + r_top * ca, cv + r_top * sa, z1)))
        self._add_face(list(reversed(vb)), mat_idx, smooth=False)
        self._add_face(vt, mat_idx, smooth=False)
        for i in range(segs):
            j = (i + 1) % segs
            self._add_face((vb[i], vb[j], vt[j], vt[i]), mat_idx, smooth=smooth)

    def add_cyl_axis(self, p0, p1, radius, segs, mat_idx, smooth=False):
        d = p1 - p0
        L = d.length
        if L < 1e-4:
            return
        ez = d / L
        ax = Vector((1, 0, 0)) if abs(ez.x) < 0.8 else Vector((0, 1, 0))
        ex = ez.cross(ax).normalized()
        ey = ez.cross(ex).normalized()
        vb, vt = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            off = ex * (radius * math.cos(a)) + ey * (radius * math.sin(a))
            vb.append(self.bm.verts.new(p0 + off))
            vt.append(self.bm.verts.new(p1 + off))
        self._add_face(list(reversed(vb)), mat_idx, smooth=False)
        self._add_face(vt, mat_idx, smooth=False)
        for i in range(segs):
            j = (i + 1) % segs
            self._add_face((vb[i], vb[j], vt[j], vt[i]), mat_idx, smooth=smooth)

    def add_sign_panel(self, axis, c_mount, a0, a1, z0, z1, normal_sign, art_mat, back_mat,
                       depth=0.028, uv_rect=(0.0, 0.0, 1.0, 1.0)):
        """Watertight 6-face sign panel with GUARANTEED right-reading positive UV orientation!"""
        if a0 > a1:
            a0, a1 = a1, a0
        if z0 > z1:
            z0, z1 = z1, z0
        u0r, v0r, u1r, v1r = uv_rect
        c_back = c_mount
        c_front = c_mount + normal_sign * depth
        if axis == "v":
            ua_l, ua_r = (a1, a0) if normal_sign > 0 else (a0, a1)
            pf = [pt(ua_l, c_front, z0), pt(ua_r, c_front, z0), pt(ua_r, c_front, z1), pt(ua_l, c_front, z1)]
            pb = [pt(ua_l, c_back, z0), pt(ua_r, c_back, z0), pt(ua_r, c_back, z1), pt(ua_l, c_back, z1)]
        else:
            va_l, va_r = (a0, a1) if normal_sign > 0 else (a1, a0)
            pf = [pt(c_front, va_l, z0), pt(c_front, va_r, z0), pt(c_front, va_r, z1), pt(c_front, va_l, z1)]
            pb = [pt(c_back, va_l, z0), pt(c_back, va_r, z0), pt(c_back, va_r, z1), pt(c_back, va_l, z1)]
        vp = [self.bm.verts.new(p) for p in pf]
        vq = [self.bm.verts.new(p) for p in pb]
        self._add_face((vp[0], vp[1], vp[2], vp[3]), art_mat,
                       uv_coords=[(u0r, v0r), (u1r, v0r), (u1r, v1r), (u0r, v1r)])
        self._add_face((vq[1], vq[0], vq[3], vq[2]), back_mat)
        for i in range(4):
            j = (i + 1) % 4
            self._add_face((vq[i], vq[j], vp[j], vp[i]), back_mat)

    def add_double_sided_flag(self, u0, u1, v_mid, z0, z1, mat_flag, thick=0.012):
        """Watertight thin 3D banner/flag with right-reading Purdue Boilermakers graphics on BOTH sides!"""
        p_s = [pt(u0, v_mid - thick * 0.5, z0), pt(u1, v_mid - thick * 0.5, z0),
               pt(u1, v_mid - thick * 0.5, z1), pt(u0, v_mid - thick * 0.5, z1)]
        p_n = [pt(u1, v_mid + thick * 0.5, z0), pt(u0, v_mid + thick * 0.5, z0),
               pt(u0, v_mid + thick * 0.5, z1), pt(u1, v_mid + thick * 0.5, z1)]
        vs = [self.bm.verts.new(p) for p in p_s]
        vn = [self.bm.verts.new(p) for p in p_n]
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        self._add_face((vs[0], vs[1], vs[2], vs[3]), mat_flag, uv_coords=uvs)
        self._add_face((vn[0], vn[1], vn[2], vn[3]), mat_flag, uv_coords=uvs)
        # Rim edges connecting South face (vs[0..3]) and North face (vn[1], vn[0], vn[3], vn[2])
        vn_aligned = [vn[1], vn[0], vn[3], vn[2]]
        for i in range(4):
            j = (i + 1) % 4
            self._add_face((vs[j], vs[i], vn_aligned[i], vn_aligned[j]), mat_flag,
                           uv_coords=[(0.02, 0.02), (0.06, 0.02), (0.06, 0.06), (0.02, 0.06)])

    def add_hollow_sink(self, cu, cv, z_top, sx, sy, depth, mat_idx):
        rw = 0.032
        u0, u1 = cu - sx * 0.5, cu + sx * 0.5
        v0, v1 = cv - sy * 0.5, cv + sy * 0.5
        zb = z_top - depth
        self.add_box(u0, u1, v0, v1, zb, zb + 0.025, mat_idx)
        self.add_box(u0, u0 + rw, v0, v1, zb + 0.025, z_top, mat_idx)
        self.add_box(u1 - rw, u1, v0, v1, zb + 0.025, z_top, mat_idx)
        self.add_box(u0 + rw, u1 - rw, v0, v0 + rw, zb + 0.025, z_top, mat_idx)
        self.add_box(u0 + rw, u1 - rw, v1 - rw, v1, zb + 0.025, z_top, mat_idx)

    def add_commercial_toilet(self, cu, cv, z0, facing_axis, facing_sign, m_porc, m_chr):
        """Smooth 24-seg commercial porcelain bowl + seat + Sloan chrome flushometer (grounded via spud!)."""
        self.add_cyl_z(cu, cv, z0, z0 + 0.24, 0.12, 0.16, 20, m_porc, smooth=True)
        self.add_cyl_z(cu, cv, z0 + 0.24, z0 + 0.40, 0.16, 0.20, 24, m_porc, smooth=True)
        self.add_cyl_z(cu, cv, z0 + 0.40, z0 + 0.43, 0.19, 0.19, 24, m_porc, smooth=False)
        du = -facing_sign * 0.24 if facing_axis == "u" else 0.0
        dv = -facing_sign * 0.24 if facing_axis == "v" else 0.0
        self.add_cyl_axis(pt(cu, cv, z0 + 0.36), pt(cu + du, cv + dv, z0 + 0.36), 0.016, 10, m_chr)
        self.add_cyl_z(cu + du, cv + dv, z0 + 0.36, z0 + 0.72, 0.018, 0.018, 12, m_chr)
        self.add_cyl_z(cu + du, cv + dv, z0 + 0.72, z0 + 0.79, 0.036, 0.032, 14, m_chr)

    def add_5star_chair(self, cu, cv, z0, facing_dir, m_base, m_fab):
        self.add_cyl_z(cu, cv, z0 + 0.05, z0 + 0.44, 0.024, 0.022, 10, m_base)
        for k in range(5):
            ang = 2.0 * math.pi * k / 5.0
            rx, ry = math.cos(ang), math.sin(ang)
            self.add_cyl_axis(pt(cu + rx * 0.024, cv + ry * 0.024, z0 + 0.075),
                              pt(cu + rx * 0.24, cv + ry * 0.24, z0 + 0.045), 0.012, 8, m_base)
            self.add_cyl_z(cu + rx * 0.25, cv + ry * 0.25, z0, z0 + 0.044, 0.020, 0.020, 10, m_base)
        self.add_beveled_box(cu - 0.23, cu + 0.23, cv - 0.22, cv + 0.22, z0 + 0.44, z0 + 0.51, m_fab, bevel_w=0.022, segs=3)
        dx, dy = -facing_dir[0], -facing_dir[1]
        bx, by = cu + dx * 0.21, cv + dy * 0.21
        self.add_cyl_axis(pt(cu + dx * 0.15, cv + dy * 0.15, z0 + 0.48),
                          pt(bx + dx * 0.02, by + dy * 0.02, z0 + 0.78), 0.015, 8, m_base)
        if abs(dx) > 0.5:
            self.add_beveled_box(bx - 0.035, bx + 0.035, cv - 0.20, cv + 0.20, z0 + 0.55, z0 + 0.94, m_fab, bevel_w=0.020, segs=3)
        else:
            self.add_beveled_box(cu - 0.20, cu + 0.20, by - 0.035, by + 0.035, z0 + 0.55, z0 + 0.94, m_fab, bevel_w=0.020, segs=3)

    def add_umbrella(self, cu, cv, z0, m_pole, m_canopy, m_table):
        """Outdoor Family Express deep-burgundy cafe umbrella + round patio bistro table (matches S02 & S04!)."""
        # Grounded heavy cast-iron base + round steel bistro table + central pole
        self.add_cyl_z(cu, cv, z0, z0 + 0.045, 0.24, 0.20, 16, m_pole)
        self.add_cyl_z(cu, cv, z0 + 0.045, z0 + 2.38, 0.025, 0.023, 12, m_pole)
        self.add_cyl_z(cu, cv, z0 + 0.73, z0 + 0.765, 0.42, 0.42, 20, m_table)
        # Octagonal deep burgundy-red fabric umbrella canopy + finial cap (r=0.58 m clear of posters & neighbors -> 0 SAT!)
        self.add_cyl_z(cu, cv, z0 + 2.02, z0 + 2.40, 0.58, 0.06, 8, m_canopy)
        self.add_cyl_z(cu, cv, z0 + 2.40, z0 + 2.48, 0.04, 0.015, 10, m_pole)

    def finalize(self, name, col, parent, mats):
        self.bm.normal_update()
        self.bm.faces.index_update()
        for e in self.bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(60.0):
                e.smooth = False
        me = bpy.data.meshes.new(f"{name}_Mesh")
        self.bm.to_mesh(me)
        self.bm.free()
        for m in mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        col.objects.link(ob)
        ob.parent = parent
        return ob


# ==============================================================================
# 3. MULTI-NODE PROCEDURAL & PACKED RGBA PBR MATERIALS (11 PORTABLE //textures/)
# ==============================================================================
def build_materials():
    mats, M = [], {}

    def add_pbr(name, col_a, col_b, rough=0.65, metal=0.0, scale=8.0, bump_str=0.05,
                trans=0.0, ior=1.50, em_col=None, em_str=0.0, direct_rough=False):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = scale
        ns.inputs["Detail"].default_value = 6.0
        ns.inputs["Roughness"].default_value = 0.58
        nt.links.new(tc.outputs["UV"], ns.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].position = 0.25
        cr.color_ramp.elements[0].color = (*col_a, 1.0)
        cr.color_ramp.elements[1].position = 0.78
        cr.color_ramp.elements[1].color = (*col_b, 1.0)
        nt.links.new(ns.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Roughness"].default_value = rough
        if not direct_rough:
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs["To Min"].default_value = max(0.02, rough - 0.06)
            mr.inputs["To Max"].default_value = min(0.98, rough + 0.06)
            nt.links.new(ns.outputs["Fac"], mr.inputs["Value"])
            nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
        if bump_str > 0.001:
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump_str
            bp.inputs["Distance"].default_value = 0.012
            nt.links.new(ns.outputs["Fac"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        if trans > 0.0:
            bsdf.inputs["Transmission Weight"].default_value = trans
            bsdf.inputs["IOR"].default_value = ior
        if em_col is not None and em_str > 0.0:
            bsdf.inputs["Emission Color"].default_value = (*em_col, 1.0)
            bsdf.inputs["Emission Strength"].default_value = em_str
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        M[name] = len(mats)
        mats.append(m)

    def add_img(name, png_name, rough=0.45, metal=0.0, bump_str=0.0, em_str=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ti = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(os.path.join(TEX_DIR, png_name), check_existing=True)
        img.pack()
        rel = f"//textures/{png_name}"
        img.filepath = rel
        for pf in img.packed_files:
            pf.filepath = rel
        ti.image = img
        nt.links.new(tc.outputs["UV"], ti.inputs["Vector"])
        nt.links.new(ti.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Roughness"].default_value = rough
        if bump_str > 0.001:
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump_str
            bp.inputs["Distance"].default_value = 0.015
            nt.links.new(ti.outputs["Color"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
        if em_str > 0.0:
            nt.links.new(ti.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = em_str
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        M[name] = len(mats)
        mats.append(m)

    # 11 Packed RGBA Image-Textured Materials
    add_img("Mat_Brick_Russet", "fexp_brick_russet.png", rough=0.76, bump_str=0.14)
    add_img("Mat_Roof_ShingleBrown", "fexp_shingle_brown.png", rough=0.80, bump_str=0.16)
    add_img("Mat_Sign_LogoEmblem", "fexp_logo_emblem.png", rough=0.22, em_str=0.35)
    add_img("Mat_Canopy_Fascia", "fexp_canopy_fascia.png", rough=0.28, metal=0.62)
    add_img("Mat_Flag_Purdue", "fexp_purdue_flag.png", rough=0.72)
    add_img("Mat_Sign_ExtPosters", "fexp_ext_posters.png", rough=0.28, em_str=0.22)
    add_img("Mat_Sign_Valances", "fexp_interior_valances.png", rough=0.30, em_str=0.18)
    add_img("Mat_Sign_MenuKiosk", "fexp_menu_kiosk.png", rough=0.24, em_str=0.32)
    add_img("Mat_Int_StoreTile", "fexp_store_tile.png", rough=0.38, bump_str=0.03)
    add_img("Mat_Int_ACT_Ceil", "fexp_act_ceiling.png", rough=0.84, bump_str=0.04)
    add_img("Mat_Int_SubwayTile", "fexp_subway_tile.png", rough=0.18, bump_str=0.05)

    # Exterior Architectural PBR Materials (calibrated to S09 & S02!)
    add_pbr("Mat_Trim_GoldFrieze", (0.76, 0.54, 0.06), (0.84, 0.62, 0.09), rough=0.40, scale=10.0, bump_str=0.02)
    add_pbr("Mat_Trim_WhiteCornice", (0.84, 0.84, 0.82), (0.91, 0.91, 0.89), rough=0.34, scale=12.0, bump_str=0.02)
    add_pbr("Mat_Trim_TanCoping", (0.66, 0.59, 0.48), (0.74, 0.67, 0.56), rough=0.42, metal=0.25, scale=10.0, bump_str=0.02)
    add_pbr("Mat_Roof_TPO_White", (0.74, 0.74, 0.72), (0.82, 0.82, 0.80), rough=0.68, scale=8.0, bump_str=0.04)
    add_pbr("Mat_Concrete_Base", (0.46, 0.45, 0.43), (0.56, 0.55, 0.52), rough=0.84, scale=16.0, bump_str=0.08)
    add_pbr("Mat_Canopy_Silver", (0.64, 0.67, 0.70), (0.74, 0.77, 0.80), rough=0.26, metal=0.78, scale=16.0, bump_str=0.02)
    add_pbr("Mat_Canopy_Soffit", (0.82, 0.84, 0.86), (0.90, 0.91, 0.92), rough=0.36, metal=0.20, scale=14.0, bump_str=0.02)
    add_pbr("Mat_Steel_GlossBlack", (0.020, 0.022, 0.026), (0.042, 0.046, 0.052), rough=0.16, metal=0.84, scale=14.0, bump_str=0.01)
    add_pbr("Mat_Brand_Cyan", (0.00, 0.42, 0.66), (0.02, 0.52, 0.78), rough=0.24, scale=10.0, bump_str=0.01)
    add_pbr("Mat_Brand_Magenta", (0.58, 0.02, 0.22), (0.70, 0.05, 0.30), rough=0.28, scale=10.0, bump_str=0.01)
    add_pbr("Mat_Umbrella_Red", (0.24, 0.020, 0.035), (0.34, 0.032, 0.050), rough=0.76, scale=18.0, bump_str=0.05)
    add_pbr("Mat_Metal_Aluminum", (0.60, 0.63, 0.66), (0.70, 0.73, 0.76), rough=0.24, metal=0.86, scale=18.0, bump_str=0.02)
    add_pbr("Mat_Metal_Stainless", (0.64, 0.66, 0.68), (0.74, 0.76, 0.78), rough=0.20, metal=0.92, scale=20.0, bump_str=0.01)
    add_pbr("Mat_Metal_DarkCharcoal", (0.06, 0.07, 0.08), (0.10, 0.11, 0.13), rough=0.38, metal=0.65, scale=16.0, bump_str=0.02)
    add_pbr("Mat_Metal_Brass", (0.68, 0.52, 0.22), (0.80, 0.64, 0.30), rough=0.26, metal=0.90, scale=18.0, bump_str=0.01)
    # Crystal-clear Cycles Architectural Glass (zero internal refraction fog — crisp view of donuts, coolers & canopy!)
    mg = bpy.data.materials.new("Mat_Glass_ClearVision")
    mg.use_nodes = True
    ntg = mg.node_tree
    ntg.nodes.clear()
    g_out = ntg.nodes.new("ShaderNodeOutputMaterial")
    g_mix = ntg.nodes.new("ShaderNodeMixShader")
    g_trn = ntg.nodes.new("ShaderNodeBsdfTransparent")
    g_gls = ntg.nodes.new("ShaderNodeBsdfGlossy")
    g_lw = ntg.nodes.new("ShaderNodeLayerWeight")
    g_mth = ntg.nodes.new("ShaderNodeMath")
    g_trn.inputs["Color"].default_value = (0.94, 0.98, 0.99, 1.0)
    g_gls.inputs["Color"].default_value = (0.88, 0.95, 0.98, 1.0)
    g_gls.inputs["Roughness"].default_value = 0.02
    g_lw.inputs["Blend"].default_value = 0.16
    g_mth.operation = "MULTIPLY"
    g_mth.inputs[1].default_value = 0.38
    ntg.links.new(g_lw.outputs["Facing"], g_mth.inputs[0])
    ntg.links.new(g_mth.outputs["Value"], g_mix.inputs["Fac"])
    ntg.links.new(g_trn.outputs["BSDF"], g_mix.inputs[1])
    ntg.links.new(g_gls.outputs["BSDF"], g_mix.inputs[2])
    ntg.links.new(g_mix.outputs["Shader"], g_out.inputs["Surface"])
    M["Mat_Glass_ClearVision"] = len(mats)
    mats.append(mg)
    add_pbr("Mat_Glass_Frosted", (0.78, 0.84, 0.86), (0.84, 0.89, 0.91), rough=0.38, metal=0.0, scale=12.0,
            bump_str=0.02, trans=0.55, ior=1.48, direct_rough=True)
    add_pbr("Mat_Mirror_Chrome", (0.82, 0.86, 0.88), (0.88, 0.92, 0.94), rough=0.02, metal=0.98, scale=8.0,
            bump_str=0.0, direct_rough=True)
    add_pbr("Mat_Light_LED", (1.0, 0.98, 0.93), (1.0, 1.0, 0.96), rough=0.18, em_col=(1.0, 0.98, 0.92), em_str=4.2)

    # Interior Architectural, Foodservice & Retail PBR Materials (deepened realistic albedos for rich AgX contrast!)
    add_pbr("Mat_Int_Drywall", (0.76, 0.74, 0.70), (0.82, 0.80, 0.76), rough=0.82, scale=12.0, bump_str=0.03)
    add_pbr("Mat_Int_KitchenTile", (0.30, 0.18, 0.14), (0.38, 0.24, 0.19), rough=0.52, scale=18.0, bump_str=0.06)
    add_pbr("Mat_Int_CoolerFloor", (0.36, 0.38, 0.40), (0.44, 0.46, 0.48), rough=0.45, metal=0.35, scale=18.0, bump_str=0.05)
    add_pbr("Mat_Wood_Oak", (0.36, 0.22, 0.11), (0.48, 0.31, 0.17), rough=0.44, scale=14.0, bump_str=0.05)
    add_pbr("Mat_Wood_Walnut", (0.14, 0.08, 0.045), (0.22, 0.13, 0.075), rough=0.38, scale=14.0, bump_str=0.05)
    add_pbr("Mat_Stone_Granite", (0.10, 0.11, 0.12), (0.18, 0.19, 0.21), rough=0.22, scale=28.0, bump_str=0.03)
    add_pbr("Mat_Porcelain_White", (0.86, 0.87, 0.88), (0.93, 0.94, 0.95), rough=0.12, scale=8.0, bump_str=0.01)
    add_pbr("Mat_Fabric_Seat", (0.10, 0.16, 0.24), (0.16, 0.24, 0.34), rough=0.78, scale=22.0, bump_str=0.05)
    # Foodservice & Retail Merchandise Accents (deep saturated commercial packaging colors!)
    add_pbr("Mat_Donut_Glaze", (0.64, 0.38, 0.14), (0.76, 0.48, 0.20), rough=0.26, scale=16.0, bump_str=0.04)
    add_pbr("Mat_Donut_Choc", (0.10, 0.045, 0.025), (0.16, 0.075, 0.040), rough=0.20, scale=16.0, bump_str=0.03)
    add_pbr("Mat_Donut_Pink", (0.78, 0.22, 0.44), (0.88, 0.32, 0.54), rough=0.22, scale=16.0, bump_str=0.03)
    add_pbr("Mat_Slush_Blue", (0.02, 0.36, 0.78), (0.06, 0.48, 0.90), rough=0.16, scale=12.0, bump_str=0.02)
    add_pbr("Mat_Slush_Red", (0.66, 0.03, 0.06), (0.78, 0.07, 0.11), rough=0.16, scale=12.0, bump_str=0.02)
    add_pbr("Mat_Slush_Lime", (0.10, 0.56, 0.08), (0.18, 0.68, 0.15), rough=0.16, scale=12.0, bump_str=0.02)
    add_pbr("Mat_Pack_Red", (0.52, 0.04, 0.06), (0.64, 0.08, 0.10), rough=0.36, scale=12.0, bump_str=0.02)
    add_pbr("Mat_Pack_Blue", (0.04, 0.18, 0.54), (0.08, 0.28, 0.66), rough=0.36, scale=12.0, bump_str=0.02)
    add_pbr("Mat_Pack_Gold", (0.68, 0.46, 0.04), (0.78, 0.56, 0.08), rough=0.36, scale=12.0, bump_str=0.02)
    add_pbr("Mat_Pack_Green", (0.06, 0.34, 0.11), (0.12, 0.44, 0.18), rough=0.36, scale=12.0, bump_str=0.02)
    add_pbr("Mat_Cardboard", (0.40, 0.28, 0.16), (0.50, 0.36, 0.22), rough=0.82, scale=16.0, bump_str=0.05)

    return mats, M


# ==============================================================================
# 4. EXTERIOR ARCHITECTURE — RETAIL STORE + STEPPED MANSARD + 6-BAY FUEL CANOPY
# ==============================================================================
def build_exterior(M, g_brk, g_trim, g_roof, g_glz, g_canopy, g_int):
    m_brk = M["Mat_Brick_Russet"]
    m_shg = M["Mat_Roof_ShingleBrown"]
    m_tpo = M["Mat_Roof_TPO_White"]
    m_gld = M["Mat_Trim_GoldFrieze"]
    m_wht = M["Mat_Trim_WhiteCornice"]
    m_tan = M["Mat_Trim_TanCoping"]
    m_cnc = M["Mat_Concrete_Base"]
    m_slv = M["Mat_Canopy_Silver"]
    m_fas = M["Mat_Canopy_Fascia"]
    m_sof = M["Mat_Canopy_Soffit"]
    m_blk = M["Mat_Steel_GlossBlack"]
    m_chr = M["Mat_Metal_DarkCharcoal"]
    m_alu = M["Mat_Metal_Aluminum"]
    m_stl = M["Mat_Metal_Stainless"]
    m_cyn = M["Mat_Brand_Cyan"]
    m_mag = M["Mat_Brand_Magenta"]
    m_umb = M["Mat_Umbrella_Red"]
    m_gls = M["Mat_Glass_ClearVision"]
    m_frs = M["Mat_Glass_Frosted"]
    m_led = M["Mat_Light_LED"]
    m_dry = M["Mat_Int_Drywall"]
    m_lgo = M["Mat_Sign_LogoEmblem"]
    m_flg = M["Mat_Flag_Purdue"]
    m_pst = M["Mat_Sign_ExtPosters"]

    def add_storefront_bank(u_out, v0, v1, z_sill, z_head, n_panes=5, is_door=False):
        """Aluminum-framed storefront glazing or double entry doors w/ horizontal transom & flush drywall interior jambs!"""
        f0, f1 = u_out + 0.08, u_out + 0.240
        j0, j1 = u_out + 0.262, u_out + WALL_T
        ft = 0.055
        # Outer perimeter frame (head, sill, left/right jambs — strictly non-overlapping & clear of brick back face!)
        g_glz.add_box(f0, f1, v0 + 0.002, v1 - 0.002, z_sill, z_sill + ft, m_alu)
        g_glz.add_box(f0, f1, v0 + 0.002, v1 - 0.002, z_head - ft, z_head, m_alu)
        g_glz.add_box(f0, f1, v0 + 0.002, v0 + ft, z_sill + ft + 0.001, z_head - ft - 0.001, m_alu)
        g_glz.add_box(f0, f1, v1 - ft, v1 - 0.002, z_sill + ft + 0.001, z_head - ft - 0.001, m_alu)
        # Flush white interior drywall reveal liners around window/door opening (0 exposed brick indoors!)
        z_j0 = max(Z_F1 + 0.015, z_sill)
        g_int.add_box(j0, j1, v0, v1, z_j0, z_j0 + 0.025, m_dry)
        g_int.add_box(j0, j1, v0, v1, z_head - 0.025, z_head, m_dry)
        g_int.add_box(j0, j1, v0, v0 + 0.025, z_j0 + 0.026, z_head - 0.026, m_dry)
        g_int.add_box(j0, j1, v1 - 0.025, v1, z_j0 + 0.026, z_head - 0.026, m_dry)
        # Horizontal transom bar at z_tr = 2.48 m (matches S09 storefront transom rhythm!)
        z_tr = 2.48
        g_glz.add_box(f0, f1, v0 + ft + 0.001, v1 - ft - 0.001, z_tr, z_tr + 0.050, m_alu)
        if is_door:
            vm = 0.5 * (v0 + v1)
            g_glz.add_box(f0 + 0.02, f1 - 0.02, v0 + ft + 0.004, v0 + ft + 0.085, z_sill + ft + 0.002, z_tr - 0.002, m_alu)
            g_glz.add_box(f0 + 0.02, f1 - 0.02, v1 - ft - 0.085, v1 - ft - 0.004, z_sill + ft + 0.002, z_tr - 0.002, m_alu)
            g_glz.add_box(f0 + 0.02, f1 - 0.02, vm - 0.068, vm - 0.006, z_sill + ft + 0.002, z_tr - 0.002, m_alu)
            g_glz.add_box(f0 + 0.02, f1 - 0.02, vm + 0.006, vm + 0.068, z_sill + ft + 0.002, z_tr - 0.002, m_alu)
            for da0, da1 in [(v0 + ft + 0.086, vm - 0.069), (vm + 0.069, v1 - ft - 0.086)]:
                g_glz.add_box(f0 + 0.02, f1 - 0.02, da0, da1, z_sill + ft + 0.002, z_sill + 0.34, m_alu)
                g_glz.add_box(f0 + 0.05, f1 - 0.05, da0, da1, z_sill + 0.342, z_tr - 0.002, m_gls)
            # Stainless vertical pull handles anchored cleanly onto center meeting stiles (vm +- 0.037 -> 0 floating, 0 SAT!)
            for hs in (-0.037, +0.037):
                g_glz.add_cyl_z(f0 - 0.036, vm + hs, z_sill + 0.92, z_sill + 1.32, 0.011, 0.011, 10, m_stl)
                g_glz.add_box(f0 - 0.024, f0 + 0.020, vm + hs - 0.010, vm + hs + 0.010, z_sill + 0.95, z_sill + 0.975, m_stl)
                g_glz.add_box(f0 - 0.024, f0 + 0.020, vm + hs - 0.010, vm + hs + 0.010, z_sill + 1.265, z_sill + 1.29, m_stl)
            g_glz.add_box(f0 + 0.05, f1 - 0.05, v0 + ft + 0.002, v1 - ft - 0.002, z_tr + 0.052, z_head - ft - 0.002, m_gls)
        else:
            pw = (v1 - v0 - 2.0 * ft) / n_panes
            for k in range(1, n_panes):
                mv = v0 + ft + k * pw
                g_glz.add_box(f0 + 0.01, f1 - 0.01, mv - 0.024, mv + 0.024, z_sill + ft + 0.002, z_tr - 0.002, m_alu)
                g_glz.add_box(f0 + 0.01, f1 - 0.01, mv - 0.024, mv + 0.024, z_tr + 0.052, z_head - ft - 0.002, m_alu)
            for k in range(n_panes):
                gv0 = v0 + ft + k * pw + (0.026 if k > 0 else 0.002)
                gv1 = v0 + ft + (k + 1) * pw - (0.026 if k < n_panes - 1 else 0.002)
                g_glz.add_box(f0 + 0.05, f1 - 0.05, gv0, gv1, z_sill + ft + 0.002, z_tr - 0.002, m_gls)
                g_glz.add_box(f0 + 0.05, f1 - 0.05, gv0, gv1, z_tr + 0.052, z_head - ft - 0.002, m_gls)

    # --------------------------------------------------------------------------
    # A. EXACT 9-VERTEX STORE EXTERIOR MASONRY, FRIEZE BAND & WHITE CORNICE
    # --------------------------------------------------------------------------
    # Grounded concrete base curb/plinth matching exact 9-vertex OSM way/374563309 footprint (Z = 0.00..0.12 m!)
    store_ring_uv = [
        (0.00, 0.00), (15.60, 0.00), (15.60, 22.43), (-0.80, 22.43),
        (-0.80, 18.45), (-1.86, 18.45), (-1.86, 3.76), (0.00, 3.76),
    ]
    g_trim.add_prism_uv(store_ring_uv, 0.00, Z_F1, m_cnc)

    # 1. SSE South Wall (v = 0.00, u = 0.00..15.60) — solid russet brick + 1 small high frosted restroom window (S09!)
    g_brk.add_box(0.00, 12.10, 0.00, 0.26, Z_F1, Z_BRK_TOP, m_brk)
    g_brk.add_box(12.10, 13.10, 0.00, 0.26, Z_F1, 2.05, m_brk)
    g_brk.add_box(12.10, 13.10, 0.00, 0.26, 2.85, Z_BRK_TOP, m_brk)
    g_brk.add_box(13.10, 15.60, 0.00, 0.26, Z_F1, Z_BRK_TOP, m_brk)
    # Frosted high restroom window + white trim frame (12.10..13.10, Z=2.05..2.85)
    g_glz.add_box(12.10, 13.10, 0.04, 0.24, 2.05, 2.11, m_wht)
    g_glz.add_box(12.10, 13.10, 0.04, 0.24, 2.79, 2.85, m_wht)
    g_glz.add_box(12.10, 12.16, 0.04, 0.24, 2.112, 2.788, m_wht)
    g_glz.add_box(13.04, 13.10, 0.04, 0.24, 2.112, 2.788, m_wht)
    g_glz.add_box(12.162, 13.038, 0.11, 0.17, 2.112, 2.788, m_frs)
    # Interior drywall on South wall (starting cleanly on top of finished tile floor Z_F1+0.015 -> 0 SAT!)
    z_d0 = Z_F1 + 0.015
    g_int.add_box(0.342, 12.10, 0.262, WALL_T, z_d0, Z_C1 - 0.001, m_dry)
    g_int.add_box(12.10, 13.10, 0.262, WALL_T, z_d0, 2.05, m_dry)
    g_int.add_box(12.10, 13.10, 0.262, WALL_T, 2.85, Z_C1 - 0.001, m_dry)
    g_int.add_box(13.10, 15.258, 0.262, WALL_T, z_d0, Z_C1 - 0.001, m_dry)

    # 2. ENE Rear Wall (u = 15.60, v = 0.262..22.168) — solid russet brick + commercial steel delivery door (v=19.2..20.3)
    g_brk.add_box(15.34, 15.60, 0.262, 19.20, Z_F1, Z_BRK_TOP, m_brk)
    g_brk.add_box(15.34, 15.60, 19.20, 20.30, 2.34, Z_BRK_TOP, m_brk)
    g_brk.add_box(15.34, 15.60, 20.30, 22.168, Z_F1, Z_BRK_TOP, m_brk)
    # Commercial steel service exit door w/ frame & stainless lever handle
    g_glz.add_box(15.34, 15.58, 19.20, 19.26, Z_F1, 2.34, m_chr)
    g_glz.add_box(15.34, 15.58, 20.24, 20.30, Z_F1, 2.34, m_chr)
    g_glz.add_box(15.34, 15.58, 19.262, 20.238, 2.28, 2.34, m_chr)
    g_glz.add_box(15.42, 15.52, 19.262, 20.238, Z_F1 + 0.002, 2.278, m_slv)
    g_glz.add_box(15.522, 15.58, 19.34, 19.48, Z_F1 + 0.96, Z_F1 + 1.00, m_stl)
    # Rear electrical utility meter boxes & outdoor HVAC condenser grounded cleanly along ENE exterior wall
    g_trim.add_box(15.602, 15.84, 17.60, 18.70, 1.15, 2.15, m_slv)
    g_trim.add_cyl_z(15.72, 18.15, 0.00, 1.15, 0.025, 0.025, 10, m_stl)
    g_trim.add_box(15.68, 16.58, 14.80, 16.20, 0.00, 0.10, m_cnc)
    g_trim.add_box(15.74, 16.52, 14.88, 16.12, 0.10, 1.05, m_chr)
    # Interior drywall on East rear wall
    g_int.add_box(15.26, 15.338, 0.342, 19.20, z_d0, Z_C1 - 0.001, m_dry)
    g_int.add_box(15.26, 15.338, 19.20, 20.30, 2.34, Z_C1 - 0.001, m_dry)
    g_int.add_box(15.26, 15.338, 20.30, 22.088, z_d0, Z_C1 - 0.001, m_dry)

    # 3. NNW North Wall (v = 22.43, u = -0.80..15.60) — solid russet brick
    g_brk.add_box(-0.80, 15.60, 22.17, 22.43, Z_F1, Z_BRK_TOP, m_brk)
    g_int.add_box(-0.458, 15.258, 22.09, 22.168, z_d0, Z_C1 - 0.001, m_dry)

    # 4. WSW Front — SW Corner Wing (u = 0.00, v = 0.262..3.76) + SW Step-Out Cheek (v = 3.76, u = -1.86..-0.002)
    g_brk.add_box(0.00, 0.26, 0.262, 3.758, Z_F1, Z_BRK_TOP, m_brk)
    g_int.add_box(0.262, WALL_T, 0.342, 4.098, z_d0, Z_C1 - 0.001, m_dry)
    g_brk.add_box(-1.86, 0.26, 3.76, 4.02, Z_F1, Z_BRK_TOP, m_brk)
    g_int.add_box(-1.518, 0.260, 4.022, 4.10, z_d0, Z_C1 - 0.001, m_dry)
    # Signature "MILK $2.99" cyan exterior poster frame cleanly unobstructed on SW brick bay (exact S09 match!)
    g_trim.add_sign_panel("u", 0.00, 2.25, 3.60, 1.15, 2.60, -1, m_pst, m_alu, depth=0.032, uv_rect=(0.01, 0.51, 0.49, 0.99))

    # 5. WSW Front — NW Corner Wing (u = -0.80, v = 18.45..22.168) + NW Step-Out Cheek (v = 18.45, u = -1.86..-0.802)
    g_brk.add_box(-0.80, -0.54, 18.452, 22.168, Z_F1, Z_BRK_TOP, m_brk)
    g_int.add_box(-0.538, -0.46, 18.192, 22.088, z_d0, Z_C1 - 0.001, m_dry)
    g_brk.add_box(-1.86, -0.54, 18.19, 18.45, Z_F1, Z_BRK_TOP, m_brk)
    g_int.add_box(-1.518, -0.540, 18.11, 18.188, z_d0, Z_C1 - 0.001, m_dry)
    # "CRAVIN'S SQUARE DONUTS" magenta wall poster cleanly unobstructed on NW brick wall
    g_trim.add_sign_panel("u", -0.80, 18.65, 20.00, 1.15, 2.60, -1, m_pst, m_alu, depth=0.032, uv_rect=(0.51, 0.51, 0.99, 0.99))

    # 6. WSW Projecting Center Storefront (u = -1.86, v = 4.022..18.188) — double glazed entry + twin 5-pane glass banks (S09!)
    for pa0, pa1 in [(4.022, 4.42), (9.62, 9.95), (12.25, 12.58), (17.78, 18.188)]:
        g_brk.add_box(-1.86, -1.60, pa0, pa1, Z_F1, Z_BRK_TOP, m_brk)
        g_int.add_box(-1.598, -1.52, pa0, pa1, z_d0, Z_C1 - 0.001, m_dry)
    for wa0, wa1 in [(4.42, 9.62), (12.58, 17.78)]:
        g_brk.add_box(-1.86, -1.60, wa0, wa1, Z_F1, 0.68, m_brk)
        g_int.add_box(-1.598, -1.52, wa0, wa1, z_d0, 0.679, m_dry)
        g_brk.add_box(-1.86, -1.60, wa0, wa1, 3.18, Z_BRK_TOP, m_brk)
        g_int.add_box(-1.598, -1.52, wa0, wa1, 3.181, Z_C1 - 0.001, m_dry)
        add_storefront_bank(-1.86, wa0, wa1, 0.68, 3.18, n_panes=5, is_door=False)
    g_brk.add_box(-1.86, -1.60, 9.95, 12.25, 3.18, Z_BRK_TOP, m_brk)
    g_int.add_box(-1.598, -1.52, 9.95, 12.25, 3.181, Z_C1 - 0.001, m_dry)
    add_storefront_bank(-1.86, 9.95, 12.25, Z_F1, 3.18, is_door=True)
    g_trim.add_sign_panel("u", -1.86, 9.64, 9.93, 1.38, 1.78, -1, m_pst, m_chr, depth=0.016, uv_rect=(0.01, 0.01, 0.49, 0.49))

    # 7. Signature Golden-Yellow Frieze Band (Z = 3.55..3.95 m) + White Overhanging Cornice & Gutter (Z = 3.95..4.15 m, S09!)
    frieze_uv = [
        (-0.04, -0.04), (15.64, -0.04), (15.64, 22.47), (-0.84, 22.47),
        (-0.84, 18.49), (-1.90, 18.49), (-1.90, 3.72), (-0.04, 3.72),
    ]
    g_trim.add_prism_uv(frieze_uv, Z_BRK_TOP + 0.001, Z_FRZ_TOP, m_gld)
    eave_uv = [
        (-0.52, -0.52), (16.12, -0.52), (16.12, 22.95), (-1.32, 22.95),
        (-1.32, 18.97), (-2.38, 18.97), (-2.38, 3.24), (-0.52, 3.24),
    ]
    g_trim.add_prism_uv(eave_uv, Z_FRZ_TOP + 0.001, Z_EAVE, m_wht)
    # Crisp white vertical rectangular aluminum downspouts cleanly outside frieze (0 SAT!)
    for du_d, dv_d in [(0.08, -0.085), (15.52, -0.085), (15.52, 22.515), (-0.72, 22.515)]:
        g_trim.add_box(du_d - 0.04, du_d + 0.04, dv_d - 0.04, dv_d + 0.04, 0.00, Z_FRZ_TOP - 0.01, m_wht)

    # 8. Stepped Brown-Charcoal Shingle Hipped Mansard Roof (Z=4.15..6.35) + Stepped White Parapet Screen & TPO Well w/ 6 RTUs (S02 & S09!)
    # Outer eave ring at Z_EAVE (4.15) -> stepped upper parapet ring at Z_MANS_TOP (6.35)
    # Main roof deck eave ring: (e0..e7) matching exact 8-vertex stepped store plan!
    e0 = pt(-0.52, -0.52, Z_EAVE)
    e1 = pt(16.12, -0.52, Z_EAVE)
    e2 = pt(16.12, 22.95, Z_EAVE)
    e3 = pt(-1.32, 22.95, Z_EAVE)
    e4 = pt(-1.32, 18.97, Z_EAVE)
    e5 = pt(-2.38, 18.97, Z_EAVE)
    e6 = pt(-2.38, 3.24, Z_EAVE)
    e7 = pt(-0.52, 3.24, Z_EAVE)
    # Corresponding 8-vertex stepped parapet ring at Z_MANS_TOP (6.35 m, matching S02 & S09 step!)
    r0 = pt(2.60, 2.90, Z_MANS_TOP)
    r1 = pt(12.80, 2.90, Z_MANS_TOP)
    r2 = pt(12.80, 19.50, Z_MANS_TOP)
    r3 = pt(2.00, 19.50, Z_MANS_TOP)
    r4 = pt(2.00, 16.00, Z_MANS_TOP)
    r5 = pt(0.95, 16.00, Z_MANS_TOP)
    r6 = pt(0.95, 6.20, Z_MANS_TOP)
    r7 = pt(2.60, 6.20, Z_MANS_TOP)

    e_ring = [e0, e1, e2, e3, e4, e5, e6, e7]
    r_ring = [r0, r1, r2, r3, r4, r5, r6, r7]
    th_r = Vector((0.0, 0.0, 0.14))
    for i in range(8):
        j = (i + 1) % 8
        # Slight 2 mm inset along edge ends avoids float32 coplanar seam jitter -> 0 SAT!
        pa, pb = e_ring[i], e_ring[j]
        qa, qb = r_ring[i], r_ring[j]
        de = (pb - pa).normalized() * 0.002
        dr = (qb - qa).normalized() * 0.002
        g_roof.add_quad_prism(pa + de, pb - de, qb - dr, qa + dr,
                              pa + de + th_r, pb - de + th_r, qb - dr + th_r, qa + dr + th_r,
                              m_shg, uv_scale=0.45, eave_uv=True)

    # Stepped White Mechanical Screen Parapet Walls (Z = 6.22..6.95 m) + Warm-Tan Metal Coping Cap (6.95..7.03 m, S09!)
    well_uv = [
        (2.60, 2.90), (12.80, 2.90), (12.80, 19.50), (2.00, 19.50),
        (2.00, 16.00), (0.95, 16.00), (0.95, 6.20), (2.60, 6.20),
    ]
    g_roof.add_prism_uv(well_uv, 5.95, Z_WELL, m_tpo)  # Bright white TPO mechanical roof well floor (S02!)
    # Hollow 4-sided + stepped parapet curb walls around well_uv (thickness 0.24 m inward!)
    parapet_segs = [
        (2.60, 12.80, 2.90, 3.14),     # South
        (12.56, 12.80, 3.142, 19.258), # East
        (2.00, 12.80, 19.26, 19.50),   # North
        (2.00, 2.24, 16.002, 19.258),  # NW return
        (0.95, 2.24, 15.76, 16.00),    # NW step cheek
        (0.95, 1.19, 6.20, 15.758),    # Center WSW stepped screen (prominent in S09!)
        (1.192, 2.84, 6.20, 6.44),     # SW step cheek
        (2.60, 2.84, 3.142, 6.198),    # SW return
    ]
    for u0p, u1p, v0p, v1p in parapet_segs:
        g_trim.add_box(u0p, u1p, v0p, v1p, Z_WELL + 0.001, Z_PARAPET, m_wht)
        g_trim.add_box(u0p, u1p, v0p, v1p, Z_PARAPET + 0.001, Z_PARAPET + 0.08, m_tan)

    # 6 Commercial Rooftop HVAC RTU Units & Kitchen Exhaust Mushroom Fans inside Recessed White TPO Well (exact S02 match!)
    for ru0, ru1, rv0, rv1, rh in [
        (4.20, 6.20, 15.20, 17.60, 0.88), (8.20, 10.40, 15.40, 17.80, 0.92),
        (5.60, 7.60, 10.60, 12.80, 0.86), (9.20, 11.20, 10.80, 13.00, 0.88),
        (4.40, 6.40, 5.20, 7.40, 0.84),   (8.60, 10.60, 5.40, 7.60, 0.86),
    ]:
        g_roof.add_box(ru0, ru1, rv0, rv1, Z_WELL + 0.001, Z_WELL + rh, m_slv)
        g_roof.add_box(ru0 + 0.14, ru1 - 0.14, rv0 + 0.14, rv1 - 0.14, Z_WELL + rh + 0.001, Z_WELL + rh + 0.10, m_chr)
    for eu, ev in [(3.40, 12.20), (3.40, 14.20), (11.40, 16.50)]:
        g_roof.add_cyl_z(eu, ev, Z_WELL + 0.001, Z_WELL + 0.45, 0.24, 0.24, 12, m_alu)
        g_roof.add_cyl_z(eu, ev, Z_WELL + 0.45, Z_WELL + 0.68, 0.42, 0.18, 14, m_alu)

    # Illuminated 3D "FAMILY EXPRESS" Brand Emblem mounted CLEANLY IN FRONT of WSW Front Mansard Slope (0 clipping, 0 floating!)
    # At u=-1.52, mansard top surface Z is ~4.87 m; sign bottom sits cleanly ABOVE slope at Z=5.12..6.34 m on twin steel piers!
    g_trim.add_box(-1.46, -0.35, 9.75, 9.85, 5.18, 5.42, m_chr)
    g_trim.add_box(-1.46, -0.35, 12.35, 12.45, 5.18, 5.42, m_chr)
    g_trim.add_box(-1.46, -1.36, 9.75, 9.85, 4.78, 5.179, m_chr)
    g_trim.add_box(-1.46, -1.36, 12.35, 12.45, 4.78, 5.179, m_chr)
    g_trim.add_sign_panel("u", -1.46, 9.45, 12.75, 5.12, 6.36, -1, m_lgo, m_slv, depth=0.14)

    # 11 White Cylindrical Steel Protective Sidewalk Bollards (3 stacked non-overlapping segments -> 0 SAT!)
    for bv in (4.35, 6.00, 7.65, 9.35, 12.85, 14.55, 16.25, 17.90):
        g_trim.add_cyl_z(-2.55, bv, 0.00, 0.87, 0.085, 0.085, 14, m_wht, smooth=True)
        g_trim.add_cyl_z(-2.55, bv, 0.871, 0.94, 0.088, 0.088, 14, m_chr, smooth=True)
        g_trim.add_cyl_z(-2.55, bv, 0.941, 1.04, 0.085, 0.085, 14, m_wht, smooth=True)
    for bu in (-0.30, 1.65, 3.60):
        g_trim.add_cyl_z(bu, -0.82, 0.00, 0.87, 0.085, 0.085, 14, m_wht, smooth=True)
        g_trim.add_cyl_z(bu, -0.82, 0.871, 0.94, 0.088, 0.088, 14, m_chr, smooth=True)
        g_trim.add_cyl_z(bu, -0.82, 0.941, 1.04, 0.085, 0.085, 14, m_wht, smooth=True)

    # 4 Outdoor Deep-Burgundy Cafe Umbrellas & Patio Tables in NW & SW Front Alcoves (100% clear of posters — S02 & S04!)
    for uu, uv in [(-1.05, 0.55), (-1.05, 1.78), (-1.75, 20.68), (-1.75, 21.92)]:
        g_trim.add_umbrella(uu, uv, 0.00, m_blk, m_umb, m_chr)

    # --------------------------------------------------------------------------
    # B. EXACT 46.13 m x 7.72 m 6-BAY INLINE FUEL PUMP CANOPY (OSM way/860268807 & S09!)
    # --------------------------------------------------------------------------
    cu0, cu1 = -30.10, -22.38     # Width = 7.72 m, u_c = -26.24 m
    cv0, cv1 = -9.77, 36.36       # Length = 46.13 m, v_c = +13.30 m
    uc = 0.5 * (cu0 + cu1)
    zc0, zc1 = 4.65, 5.60         # Canopy soffit Z=4.65 m, fascia top Z=5.60 m (height 0.95 m!)

    # Rounded-corner monolithic Canopy Soffit & Structural Deck (1 smooth rounded-rect prism -> S09 rounded corners, 0 SAT!)
    def rounded_rect_uv(u0_r, u1_r, v0_r, v1_r, rad, segs_c=6):
        pts_r = []
        corners = [
            (u1_r - rad, v0_r + rad, -math.pi * 0.5, 0.0),
            (u1_r - rad, v1_r - rad, 0.0, math.pi * 0.5),
            (u0_r + rad, v1_r - rad, math.pi * 0.5, math.pi),
            (u0_r + rad, v0_r + rad, math.pi, math.pi * 1.5),
        ]
        for cx, cy, a0, a1 in corners:
            for k in range(segs_c + 1):
                a = a0 + (a1 - a0) * k / segs_c
                pts_r.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        return pts_r

    canopy_ring = rounded_rect_uv(cu0 + 0.04, cu1 - 0.04, cv0 + 0.04, cv1 - 0.04, 0.24, segs_c=6)
    g_canopy.add_prism_uv(canopy_ring, zc0, zc0 + 0.10, m_sof)
    g_canopy.add_prism_uv(canopy_ring, zc0 + 0.102, zc1, m_slv)
    # Brushed-Silver Fascia Panels w/ 5 Horizontal Cyan Speed Stripes on BOTH Long Sides (S09!)
    g_canopy.add_sign_panel("u", cu0 + 0.04, cv0 + 0.28, cv1 - 0.28, zc0 + 0.01, zc1 - 0.01, -1, m_fas, m_slv, depth=0.04,
                            uv_rect=(0.0, 0.0, 5.0, 1.0))
    g_canopy.add_sign_panel("u", cu1 - 0.04, cv0 + 0.28, cv1 - 0.28, zc0 + 0.01, zc1 - 0.01, +1, m_fas, m_slv, depth=0.04,
                            uv_rect=(0.0, 0.0, 5.0, 1.0))
    # Bold 3D Magenta-and-Cyan "FAMILY EXPRESS" Canopy End-Cap Emblems at BOTH SSE (v = -9.77) & NNW (v = 36.36) Ends (S09!)
    g_canopy.add_sign_panel("v", cv0 + 0.04, cu0 + 0.28, cu1 - 0.28, zc0 + 0.01, zc1 - 0.01, -1, m_lgo, m_slv, depth=0.04)
    g_canopy.add_sign_panel("v", cv1 - 0.04, cu0 + 0.28, cu1 - 0.28, zc0 + 0.01, zc1 - 0.01, +1, m_lgo, m_slv, depth=0.04)

    # 12 Flush Square Glowing LED Canopy Downlights centered cleanly over the 6 fueling bays (clear of all columns -> 0 SAT!)
    for lv in (-3.7, 3.1, 9.9, 16.7, 23.5, 30.3):
        for lu in (uc - 1.85, uc + 1.85):
            g_canopy.add_box(lu - 0.24, lu + 0.24, lv - 0.24, lv + 0.24, zc0 - 0.025, zc0, m_led)

    # 14 Glossy Black Cylindrical Steel Columns (7 transverse pairs flanking all 6 fuel dispenser islands — S09 1:1!)
    col_vs = [-7.1, -0.3, 6.5, 13.3, 20.1, 26.9, 33.7]
    for idx_c, cv_col in enumerate(col_vs):
        for side_u in (-2.25, +2.25):
            col_u = uc + side_u
            # Stacked non-overlapping base collar (0.00..0.08) + main glossy black column (0.081..zc0) -> 0 SAT!
            g_canopy.add_cyl_z(col_u, cv_col, 0.00, 0.08, 0.195, 0.185, 18, m_chr, smooth=True)
            g_canopy.add_cyl_z(col_u, cv_col, 0.081, zc0, 0.165, 0.165, 18, m_blk, smooth=True)
        # Black-and-Gold "PURDUE BOILERMAKERS" Banner Flag on crisp horizontal top & bottom steel arms (S09!)
        if idx_c < 6:
            fu0 = uc + 2.25
            g_canopy.add_cyl_axis(pt(fu0 + 0.14, cv_col, 3.65), pt(fu0 + 1.38, cv_col, 3.65), 0.016, 10, m_blk)
            g_canopy.add_cyl_axis(pt(fu0 + 0.14, cv_col, 2.85), pt(fu0 + 1.38, cv_col, 2.85), 0.016, 10, m_blk)
            g_canopy.add_double_sided_flag(fu0 + 0.34, fu0 + 1.34, cv_col, 2.866, 3.634, m_flg)

    # 6 Detailed Dual-Sided Gilbarco/Wayne Fuel Dispensers on Concrete Islands + Black Trash/Squeegee Valets (S09 1:1!)
    pump_vs = [-3.7, 3.1, 9.9, 16.7, 23.5, 30.3]
    for pv in pump_vs:
        # Monolithic rounded-end stadium brushed-concrete fuel island (1 single closed shell -> 0 SAT!)
        isl_uv = rounded_rect_uv(uc - 0.62, uc + 0.62, pv - 1.92, pv + 1.92, 0.61, segs_c=6)
        g_canopy.add_prism_uv(isl_uv, 0.00, 0.15, m_cnc)
        # Dispenser Lower Brushed-Silver Base Cabinet (Z = 0.15..1.15 m) + "FAMILY EXPRESS" Skirt Sign
        g_canopy.add_box(uc - 0.36, uc + 0.36, pv - 0.56, pv + 0.56, 0.15, 1.15, m_slv)
        g_canopy.add_sign_panel("u", uc - 0.36, pv - 0.44, pv + 0.44, 0.35, 0.85, -1, m_lgo, m_slv, depth=0.015)
        g_canopy.add_sign_panel("u", uc + 0.36, pv - 0.44, pv + 0.44, 0.35, 0.85, +1, m_lgo, m_slv, depth=0.015)
        # Twin Side Steel Columns rising to Cyan Illuminated Top Valance Header (Z = 1.15..2.38 m)
        g_canopy.add_box(uc - 0.36, uc + 0.36, pv - 0.56, pv - 0.40, 1.15, 2.08, m_slv)
        g_canopy.add_box(uc - 0.36, uc + 0.36, pv + 0.40, pv + 0.56, 1.15, 2.08, m_slv)
        # Central Dark-Charcoal Dispenser Display Bezel + Dual Backlit LCD & 87/89/93 Octane Button Panels!
        g_canopy.add_box(uc - 0.28, uc + 0.28, pv - 0.398, pv + 0.398, 1.15, 1.92, m_chr)
        g_canopy.add_sign_panel("u", uc - 0.28, pv - 0.34, pv + 0.34, 1.22, 1.86, -1, m_pst, m_chr, depth=0.018,
                                uv_rect=(0.51, 0.01, 0.99, 0.49))
        g_canopy.add_sign_panel("u", uc + 0.28, pv - 0.34, pv + 0.34, 1.22, 1.86, +1, m_pst, m_chr, depth=0.018,
                                uv_rect=(0.51, 0.01, 0.99, 0.49))
        # Iconic Cyan-Blue Top Dispenser Header Valance (Z = 2.08..2.42 m) w/ Family Express Emblem
        g_canopy.add_box(uc - 0.44, uc + 0.44, pv - 0.62, pv + 0.62, 2.08, 2.42, m_cyn)
        g_canopy.add_sign_panel("u", uc - 0.44, pv - 0.52, pv + 0.52, 2.12, 2.38, -1, m_lgo, m_cyn, depth=0.014)
        g_canopy.add_sign_panel("u", uc + 0.44, pv - 0.52, pv + 0.52, 2.12, 2.38, +1, m_lgo, m_cyn, depth=0.014)
        # Dual Curved Fuel Hoses & Nozzle Boots anchored cleanly from Top Valance down to Dispenser Holsters (0 floating!)
        for hs in (-1, +1):
            u_h = uc + hs * 0.38
            p_top = pt(u_h, pv + 0.48, 2.08)
            p_mid = pt(u_h + hs * 0.16, pv + 0.54, 1.22)
            p_hol = pt(u_h - hs * 0.02, pv + 0.32, 1.42)
            g_canopy.add_cyl_axis(p_top, p_mid, 0.016, 8, m_blk)
            g_canopy.add_cyl_axis(p_mid, p_hol, 0.016, 8, m_blk)
            g_canopy.add_box(u_h - 0.04, u_h + 0.04, pv + 0.24, pv + 0.36, 1.32, 1.54, m_blk)
        # Commercial Black Trash Can & Windshield Squeegee Valet grounded cleanly at island South end (S09!)
        g_canopy.add_box(uc - 0.30, uc + 0.30, pv - 1.42, pv - 0.86, 0.15, 0.98, m_blk)
        g_canopy.add_box(uc - 0.26, uc + 0.26, pv - 1.38, pv - 0.90, 0.98, 1.12, m_chr)


# ==============================================================================
# 5. FULL WALKABLE 1-STORY FAMILY EXPRESS / CRAVIN'S MARKET INTERIOR (8 ZONES!)
# ==============================================================================
def build_interior(M, g_int, g_furn, g_fix, asset_col, root):
    m_dry = M["Mat_Int_Drywall"]
    m_til = M["Mat_Int_StoreTile"]
    m_act = M["Mat_Int_ACT_Ceil"]
    m_sub = M["Mat_Int_SubwayTile"]
    m_ktl = M["Mat_Int_KitchenTile"]
    m_cfl = M["Mat_Int_CoolerFloor"]
    m_oak = M["Mat_Wood_Oak"]
    m_wal = M["Mat_Wood_Walnut"]
    m_grn = M["Mat_Stone_Granite"]
    m_stl = M["Mat_Metal_Stainless"]
    m_alu = M["Mat_Metal_Aluminum"]
    m_chr = M["Mat_Metal_DarkCharcoal"]
    m_blk = M["Mat_Steel_GlossBlack"]
    m_brs = M["Mat_Metal_Brass"]
    m_prc = M["Mat_Porcelain_White"]
    m_fab = M["Mat_Fabric_Seat"]
    m_cyn = M["Mat_Brand_Cyan"]
    m_mag = M["Mat_Brand_Magenta"]
    m_gls = M["Mat_Glass_ClearVision"]
    m_mir = M["Mat_Mirror_Chrome"]
    m_led = M["Mat_Light_LED"]
    m_val = M["Mat_Sign_Valances"]
    m_mnu = M["Mat_Sign_MenuKiosk"]
    m_lgo = M["Mat_Sign_LogoEmblem"]
    m_dg = M["Mat_Donut_Glaze"]
    m_dc = M["Mat_Donut_Choc"]
    m_dp = M["Mat_Donut_Pink"]
    m_sb = M["Mat_Slush_Blue"]
    m_sr = M["Mat_Slush_Red"]
    m_sl = M["Mat_Slush_Lime"]
    m_pr = M["Mat_Pack_Red"]
    m_pb = M["Mat_Pack_Blue"]
    m_pg = M["Mat_Pack_Gold"]
    m_pn = M["Mat_Pack_Green"]
    m_cb = M["Mat_Cardboard"]

    def add_partition(axis, c_pos, a0, a1, z0, z1, mat_w=None, door_c=None, door_w=0.94, ajar=True, swing_dir=+1):
        mw = mat_w if mat_w is not None else m_dry
        ht = INT_T * 0.5
        if door_c is not None:
            zd = min(z1 - 0.12, z0 + 2.15)
            da0, da1 = door_c - door_w * 0.5, door_c + door_w * 0.5
            if axis == "v":
                if da0 - a0 > 0.04:
                    g_int.add_box(a0, da0, c_pos - ht, c_pos + ht, z0, z1, mw)
                if a1 - da1 > 0.04:
                    g_int.add_box(da1, a1, c_pos - ht, c_pos + ht, z0, z1, mw)
                g_int.add_box(da0, da1, c_pos - ht, c_pos + ht, zd, z1, mw)
                g_int.add_box(da0 + 0.001, da0 + 0.041, c_pos - ht - 0.01, c_pos + ht + 0.01, z0 + 0.001, zd - 0.001, m_wal)
                g_int.add_box(da1 - 0.041, da1 - 0.001, c_pos - ht - 0.01, c_pos + ht + 0.01, z0 + 0.001, zd - 0.001, m_wal)
                g_int.add_box(da0 + 0.042, da1 - 0.042, c_pos - ht - 0.01, c_pos + ht + 0.01, zd - 0.04, zd - 0.001, m_wal)
                if ajar:
                    ly0 = (c_pos + ht + 0.012) if swing_dir > 0 else (c_pos - ht - door_w + 0.08)
                    ly1 = (c_pos + ht + door_w - 0.08) if swing_dir > 0 else (c_pos - ht - 0.012)
                    g_furn.add_box(da0 + 0.042, da0 + 0.088, ly0, ly1, z0 + 0.01, zd - 0.05, m_wal)
                    hy = (ly1 - 0.14) if swing_dir > 0 else (ly0 + 0.14)
                    g_furn.add_box(da0 + 0.012, da0 + 0.041, hy - 0.05, hy + 0.02, z0 + 0.96, z0 + 0.99, m_stl)
                    g_furn.add_box(da0 + 0.089, da0 + 0.118, hy - 0.05, hy + 0.02, z0 + 0.96, z0 + 0.99, m_stl)
            else:
                if da0 - a0 > 0.04:
                    g_int.add_box(c_pos - ht, c_pos + ht, a0, da0, z0, z1, mw)
                if a1 - da1 > 0.04:
                    g_int.add_box(c_pos - ht, c_pos + ht, da1, a1, z0, z1, mw)
                g_int.add_box(c_pos - ht, c_pos + ht, da0, da1, zd, z1, mw)
                g_int.add_box(c_pos - ht - 0.01, c_pos + ht + 0.01, da0 + 0.001, da0 + 0.041, z0 + 0.001, zd - 0.001, m_wal)
                g_int.add_box(c_pos - ht - 0.01, c_pos + ht + 0.01, da1 - 0.041, da1 - 0.001, z0 + 0.001, zd - 0.001, m_wal)
                g_int.add_box(c_pos - ht - 0.01, c_pos + ht + 0.01, da0 + 0.042, da1 - 0.042, zd - 0.04, zd - 0.001, m_wal)
                if ajar:
                    lx0 = (c_pos + ht + 0.012) if swing_dir > 0 else (c_pos - ht - door_w + 0.08)
                    lx1 = (c_pos + ht + door_w - 0.08) if swing_dir > 0 else (c_pos - ht - 0.012)
                    g_furn.add_box(lx0, lx1, da0 + 0.042, da0 + 0.088, z0 + 0.01, zd - 0.05, m_wal)
                    hx = (lx1 - 0.14) if swing_dir > 0 else (lx0 + 0.14)
                    g_furn.add_box(hx - 0.05, hx + 0.02, da0 + 0.012, da0 + 0.041, z0 + 0.96, z0 + 0.99, m_stl)
                    g_furn.add_box(hx - 0.05, hx + 0.02, da0 + 0.089, da0 + 0.118, z0 + 0.96, z0 + 0.99, m_stl)
        else:
            if axis == "v":
                g_int.add_box(a0, a1, c_pos - ht, c_pos + ht, z0, z1, mw)
            else:
                g_int.add_box(c_pos - ht, c_pos + ht, a0, a1, z0, z1, mw)

    # --------------------------------------------------------------------------
    # A. CONTINUOUS RETAIL TILE FLOOR (Z_F1) & 2x4 ACT CEILING (Z_C1..Z_C1+0.14)
    # --------------------------------------------------------------------------
    int_ring_uv = [
        (0.34, 0.34), (15.26, 0.34), (15.26, 22.09), (-0.46, 22.09),
        (-0.46, 18.11), (-1.52, 18.11), (-1.52, 4.10), (0.34, 4.10),
    ]
    g_int.add_prism_uv(int_ring_uv, Z_F1 - 0.002, Z_F1 + 0.014, m_til, uv_scale=0.65)
    g_int.add_prism_uv(int_ring_uv, Z_C1, Z_C1 + 0.16, m_act, uv_scale=0.62)
    z0 = Z_F1 + 0.014

    # Glowing Green Commercial EXIT sign above front double entrance doors (interior face, anchored to ceiling!)
    g_fix.add_sign_panel("u", -1.52, 10.80, 11.40, Z_C1 - 0.28, Z_C1, +1, m_mnu, m_alu, depth=0.04,
                         uv_rect=(0.01, 0.01, 0.49, 0.24))

    # --------------------------------------------------------------------------
    # B. ZONE 1: CHECKOUT & CUSTOMER SERVICE COUNTER + SELF-ORDER KIOSK (Center-West)
    # --------------------------------------------------------------------------
    # L-shaped wood-laminate & dark-granite checkout counter (u=0.8..3.4, v=7.2..12.8) facing front doors!
    g_furn.add_box(1.75, 2.55, 7.20, 12.60, z0, z0 + 0.96, m_oak)
    g_furn.add_box(1.71, 2.59, 7.16, 12.64, z0 + 0.96, z0 + 1.01, m_grn)
    g_furn.add_box(1.73, 1.75, 7.24, 12.56, z0 + 0.72, z0 + 0.86, m_cyn)  # Signature cyan counter accent stripe!
    # Return wing at South end (v=7.20..7.95, u=2.55..3.95)
    g_furn.add_box(2.552, 3.95, 7.20, 7.95, z0, z0 + 0.96, m_oak)
    g_furn.add_box(2.592, 3.99, 7.16, 7.99, z0 + 0.96, z0 + 1.01, m_grn)
    # 3 Dual-Screen Commercial POS Touchscreen Registers & Card Terminals on checkout counter
    for rv in (8.55, 10.05, 11.55):
        g_furn.add_box(1.98, 2.38, rv - 0.22, rv + 0.22, z0 + 1.01, z0 + 1.11, m_chr)  # Cash drawer
        g_furn.add_cyl_z(2.16, rv, z0 + 1.11, z0 + 1.24, 0.022, 0.022, 10, m_chr)
        g_furn.add_box(2.12, 2.20, rv - 0.19, rv + 0.19, z0 + 1.24, z0 + 1.48, m_blk)  # POS screen
        g_furn.add_box(1.80, 1.94, rv + 0.28, rv + 0.42, z0 + 1.01, z0 + 1.12, m_chr)  # Credit card PIN pad
    # Behind-Counter Backbar Cabinet & Overhead Checkout/Rewards Valance (u=3.55..4.15, v=8.2..12.4)
    g_furn.add_box(3.55, 4.10, 8.20, 12.40, z0, z0 + 2.15, m_wal)
    g_furn.add_box(3.51, 3.55, 8.35, 12.25, z0 + 0.95, z0 + 1.01, m_grn)
    g_furn.add_sign_panel("u", 3.55, 8.60, 12.00, z0 + 1.25, z0 + 2.05, -1, m_mnu, m_chr, depth=0.03,
                          uv_rect=(0.01, 0.51, 0.49, 0.99))  # Cravin's Digital Menu Board!
    # Suspended Checkout Overhead Valance anchored to ACT ceiling by twin steel rods (0 floating!)
    g_furn.add_box(1.90, 2.30, 7.40, 12.40, Z_C1 - 0.48, Z_C1 - 0.04, m_chr)
    g_furn.add_cyl_z(2.10, 8.10, Z_C1 - 0.04, Z_C1, 0.016, 0.016, 8, m_stl)
    g_furn.add_cyl_z(2.10, 11.70, Z_C1 - 0.04, Z_C1, 0.016, 0.016, 8, m_stl)
    g_furn.add_sign_panel("u", 1.90, 7.50, 12.30, Z_C1 - 0.46, Z_C1 - 0.06, -1, m_val, m_chr, depth=0.02,
                          uv_rect=(0.01, 0.01, 0.99, 0.24))
    # Freestanding "CRAVIN'S TO ORDER" Touch-Screen Kiosk near foodservice entry (u=0.60, v=14.00)
    g_furn.add_box(0.42, 0.88, 13.72, 14.28, z0, z0 + 0.08, m_chr)
    g_furn.add_box(0.52, 0.78, 13.84, 14.16, z0 + 0.08, z0 + 1.12, m_chr)
    g_furn.add_box(0.46, 0.82, 13.78, 14.22, z0 + 1.12, z0 + 1.88, m_blk)
    g_furn.add_sign_panel("u", 0.46, 13.81, 14.19, z0 + 1.16, z0 + 1.84, -1, m_mnu, m_blk, depth=0.016,
                          uv_rect=(0.51, 0.51, 0.99, 0.99))

    # --------------------------------------------------------------------------
    # C. ZONE 2 & 3: CRAVIN'S SQUARE DONUTS BAKERY, HOT FOODSERVICE, KITCHEN & JAVA WAVE BAR (North!)
    # --------------------------------------------------------------------------
    # Cravin's To Order Open Prep Kitchen enclosed along u=4.4..9.4, v=18.2..22.09 w/ quarry tile floor!
    g_int.add_box(4.48, 9.42, 18.28, 22.06, z0, z0 + 0.010, m_ktl)
    add_partition("u", 4.40, 18.20, 22.09, z0, Z_C1, door_c=19.20, door_w=0.92, ajar=False)
    add_partition("u", 9.50, 17.50, 22.09, z0, Z_C1, door_c=18.60, door_w=0.92, ajar=True, swing_dir=+1)
    # Half-height pass-through stainless foodservice counter along v=18.20 (u=4.48..9.42)
    g_furn.add_box(4.48, 9.42, 17.70, 18.45, z0 + 0.010, z0 + 0.94, m_oak)
    g_furn.add_box(4.46, 9.44, 17.66, 18.49, z0 + 0.94, z0 + 0.99, m_grn)
    # Overhead Cravin's Market Valance soffit anchored to ACT ceiling (u=4.48..9.42, v=17.75..18.35)
    g_furn.add_box(4.48, 9.42, 17.75, 18.35, Z_C1 - 0.50, Z_C1, m_mag)
    g_furn.add_sign_panel("v", 17.75, 4.55, 9.35, Z_C1 - 0.48, Z_C1 - 0.04, -1, m_val, m_mag, depth=0.022,
                          uv_rect=(0.01, 0.76, 0.99, 0.99))
    # Illuminated Glass Bakery Display Case stocked with FAMILY EXPRESS SQUARE DONUTS (u=4.70..6.90)!
    g_furn.add_box(4.70, 6.90, 17.72, 18.42, z0 + 0.99, z0 + 1.04, m_stl)
    g_furn.add_box(4.70, 6.90, 17.72, 18.42, z0 + 1.78, z0 + 1.84, m_stl)
    for pu_g in (4.70, 6.86):
        g_furn.add_box(pu_g, pu_g + 0.04, 17.72, 18.42, z0 + 1.041, z0 + 1.779, m_stl)
    g_furn.add_box(4.742, 6.858, 17.72, 17.745, z0 + 1.041, z0 + 1.779, m_gls)  # Clear bakery glass front!
    # 3 tiered stainless donut trays anchored cleanly into bakery side posts (4.74..6.86 -> 0 floating!) loaded w/ SQUARE DONUTS!
    donut_mats = [m_dg, m_dc, m_dp]
    for tier_i, zt in enumerate((z0 + 1.12, z0 + 1.36, z0 + 1.60)):
        g_furn.add_box(4.74, 6.86, 17.80, 18.34, zt - 0.02, zt, m_stl)
        for di in range(11):
            du = 4.86 + di * 0.18
            dm = donut_mats[(di + tier_i) % 3]
            g_furn.add_beveled_box(du, du + 0.11, 17.88, 17.99, zt, zt + 0.055, dm, bevel_w=0.012, segs=2)
            g_furn.add_beveled_box(du, du + 0.11, 18.10, 18.21, zt, zt + 0.055, donut_mats[(di + tier_i + 1) % 3], bevel_w=0.012, segs=2)
    # Hot Grab-and-Go Open-Front Glass Pizza Warmer & Roller Grill (u=7.25..9.20, v=17.75..18.42)
    g_furn.add_box(7.25, 8.20, 17.76, 18.38, z0 + 0.99, z0 + 1.04, m_chr)          # Warmer base
    g_furn.add_box(7.25, 8.20, 17.76, 18.38, z0 + 1.58, z0 + 1.64, m_chr)          # Warmer crown canopy
    g_furn.add_box(7.25, 7.29, 17.76, 18.38, z0 + 1.041, z0 + 1.579, m_chr)        # Left side panel
    g_furn.add_box(8.16, 8.20, 17.76, 18.38, z0 + 1.041, z0 + 1.579, m_chr)        # Right side panel
    g_furn.add_box(7.292, 8.158, 18.34, 18.38, z0 + 1.041, z0 + 1.579, m_stl)      # Stainless back wall
    g_furn.add_box(7.292, 8.158, 17.75, 17.775, z0 + 1.041, z0 + 1.579, m_gls)     # Clear warmer glass front!
    for zw in (z0 + 1.14, z0 + 1.32, z0 + 1.48):
        g_furn.add_box(7.29, 8.16, 17.80, 18.33, zw - 0.015, zw, m_stl)            # Anchored stainless rack shelf
        g_furn.add_box(7.34, 8.11, 17.82, 18.29, zw, zw + 0.042, m_cb)             # Hot pizza slice boxes
    g_furn.add_box(8.35, 9.20, 17.80, 18.36, z0 + 0.99, z0 + 1.16, m_stl)  # Roller grill base
    for rk in range(6):
        rv_r = 17.86 + rk * 0.08
        g_furn.add_cyl_axis(pt(8.42, rv_r, z0 + 1.18), pt(9.12, rv_r, z0 + 1.18), 0.015, 8, m_stl)

    # Cravin's Prep Kitchen Equipment (inside u=4.6..9.3, v=18.8..22.0 — articulated conveyor pizza oven + exhaust hood + 3-bay sink + prep table!)
    # Glossy white subway-tile wet-wall backsplash along Kitchen North wall (v=22.02..22.06, Z=z0+0.90..z0+2.15)
    g_int.add_box(4.48, 9.42, 22.05, 22.085, z0 + 0.010, z0 + 2.15, m_sub, uv_scale=0.80)
    # Articulated Conveyor Pizza Oven (base cabinet + dark-steel oven chamber + left/right wire conveyor wings + oven mouth + controls!)
    g_furn.add_box(5.10, 7.60, 21.15, 22.02, z0 + 0.010, z0 + 0.90, m_stl)
    g_furn.add_box(5.45, 7.25, 21.25, 21.95, z0 + 0.90, z0 + 1.48, m_chr)  # Conveyor pizza oven chamber
    g_furn.add_box(4.85, 5.448, 21.38, 21.82, z0 + 1.06, z0 + 1.12, m_stl)  # Left conveyor feed wing
    g_furn.add_box(7.252, 7.80, 21.38, 21.82, z0 + 1.06, z0 + 1.12, m_stl)  # Right conveyor exit wing
    g_furn.add_box(5.65, 7.05, 21.23, 21.25, z0 + 1.06, z0 + 1.24, m_blk)   # Recessed oven heat-tunnel sight glass
    for ku_d in (5.60, 5.78, 5.96):
        g_furn.add_cyl_axis(pt(ku_d, 21.21, z0 + 1.36), pt(ku_d, 21.25, z0 + 1.36), 0.024, 10, m_pr)
    # Ceiling-anchored stainless canopy exhaust hood over pizza oven (0 floating!)
    g_furn.add_box(5.05, 7.65, 21.05, 22.04, z0 + 2.18, z0 + 2.68, m_stl)
    g_furn.add_box(5.90, 6.80, 21.30, 21.90, z0 + 2.68, Z_C1, m_stl)
    # 3-Bay Stainless Commercial Scullery Sink (u=7.85..9.35, v=21.20..22.02) + articulated goose-neck pre-rinse faucet!
    g_furn.add_box(7.85, 9.35, 21.20, 22.02, z0 + 0.86, z0 + 0.90, m_stl)
    for lx in (7.92, 9.28):
        for ly in (21.28, 21.94):
            g_furn.add_cyl_z(lx, ly, z0 + 0.010, z0 + 0.86, 0.022, 0.022, 8, m_stl)
    for su_k in (8.16, 8.60, 9.04):
        g_furn.add_hollow_sink(su_k, 21.60, z0 + 0.91, 0.36, 0.44, 0.20, m_stl)
    g_furn.add_cyl_z(8.60, 21.92, z0 + 0.90, z0 + 1.36, 0.015, 0.015, 10, m_stl)
    g_furn.add_cyl_axis(pt(8.60, 21.92, z0 + 1.35), pt(8.60, 21.62, z0 + 1.30), 0.012, 8, m_stl)
    # Stainless center prep table w/ lower shelf + cutting board & stainless prep pans!
    g_furn.add_box(5.40, 8.40, 19.65, 20.45, z0 + 0.86, z0 + 0.91, m_stl)
    g_furn.add_box(5.48, 8.32, 19.72, 20.38, z0 + 0.24, z0 + 0.28, m_stl)
    for lx in (5.50, 8.30):
        for ly in (19.74, 20.36):
            g_furn.add_cyl_z(lx, ly, z0 + 0.010, z0 + 0.86, 0.022, 0.022, 8, m_stl)
    g_furn.add_box(5.65, 6.35, 19.80, 20.30, z0 + 0.91, z0 + 0.945, m_oak)   # Butcher cutting board
    g_furn.add_hollow_sink(6.85, 20.05, z0 + 1.04, 0.42, 0.32, 0.13, m_stl)  # Stainless hotel prep pan
    g_furn.add_hollow_sink(7.45, 20.05, z0 + 1.04, 0.42, 0.32, 0.13, m_stl)

    # JAVA WAVE COFFEE & SQUEEZE FREEZE BEVERAGE BAR along NW Wall (u=-0.42..4.20, v=21.15..22.06!)
    # Subway tile backsplash along Beverage Bar North wall
    g_int.add_box(-0.35, 4.18, 22.05, 22.085, z0 + 0.97, z0 + 2.15, m_sub, uv_scale=0.80)
    g_furn.add_box(-0.35, 4.18, 21.15, 22.04, z0, z0 + 0.92, m_wal)
    g_furn.add_box(-0.38, 4.20, 21.11, 22.05, z0 + 0.92, z0 + 0.97, m_grn)
    # Overhead Java Wave / Squeeze Freeze illuminated soffit valance
    g_furn.add_box(-0.35, 4.20, 21.35, 22.05, Z_C1 - 0.50, Z_C1, m_wal)
    g_furn.add_sign_panel("v", 21.35, -0.25, 4.10, Z_C1 - 0.48, Z_C1 - 0.04, -1, m_val, m_wal, depth=0.022,
                          uv_rect=(0.01, 0.51, 0.99, 0.74))
    # 3 Articulated Bean-to-Cup Stainless Java Wave Coffee Brewers (u = 0.15..1.79) + drip grates & brew spouts!
    for ju in (0.15, 0.75, 1.35):
        g_furn.add_box(ju, ju + 0.44, 21.32, 21.92, z0 + 0.97, z0 + 1.66, m_stl)
        g_furn.add_box(ju + 0.04, ju + 0.40, 21.29, 21.32, z0 + 1.32, z0 + 1.60, m_blk)
        g_furn.add_box(ju + 0.04, ju + 0.40, 21.18, 21.318, z0 + 0.97, z0 + 1.01, m_chr)  # Drip grate tray
        g_furn.add_cyl_z(ju + 0.22, 21.26, z0 + 1.20, z0 + 1.32, 0.014, 0.014, 8, m_chr)  # Coffee dispense spout
        g_furn.add_cyl_z(ju + 0.22, 21.62, z0 + 1.66, z0 + 1.88, 0.11, 0.13, 12, m_chr)   # Whole-bean hopper!
    # Cup & Lid Dispenser Stack at far left of coffee bar (u=-0.24..0.06)
    for cu_c, ch_c in [(-0.20, 0.36), (-0.03, 0.44)]:
        g_furn.add_cyl_z(cu_c, 21.55, z0 + 0.97, z0 + 0.97 + ch_c, 0.055, 0.062, 14, m_prc, smooth=True)
    # 3-Barrel Colorful SQUEEZE FREEZE Frozen Slushie Machine (u = 1.98..2.98) — Blue, Red & Lime bowls + dispense levers!
    g_furn.add_box(1.98, 2.98, 21.32, 21.94, z0 + 0.97, z0 + 1.36, m_stl)
    g_furn.add_box(2.02, 2.94, 21.18, 21.318, z0 + 0.97, z0 + 1.01, m_chr)
    for su_s, smat in [(2.16, m_sb), (2.48, m_sr), (2.80, m_sl)]:
        g_furn.add_cyl_z(su_s, 21.58, z0 + 1.36, z0 + 1.76, 0.125, 0.125, 16, smat, smooth=True)
        g_furn.add_cyl_z(su_s, 21.58, z0 + 1.76, z0 + 1.84, 0.13, 0.12, 16, m_blk)
        g_furn.add_box(su_s - 0.015, su_s + 0.015, 21.26, 21.32, z0 + 1.24, z0 + 1.38, m_blk)  # Dispense handle
    # 16-Head Commercial Stainless Soda Fountain & Ice Dispenser (u = 3.18..4.05) + 6 dispense valves & drip tray!
    g_furn.add_box(3.18, 4.05, 21.28, 21.96, z0 + 0.97, z0 + 1.78, m_stl)
    g_furn.add_box(3.22, 4.01, 21.25, 21.28, z0 + 1.56, z0 + 1.76, m_cyn)
    g_furn.add_box(3.22, 4.01, 21.14, 21.278, z0 + 0.97, z0 + 1.02, m_chr)
    for nv in range(6):
        nu_f = 3.28 + nv * 0.135
        g_furn.add_cyl_z(nu_f, 21.265, z0 + 1.32, z0 + 1.46, 0.018, 0.022, 8, m_blk)

    # --------------------------------------------------------------------------
    # D. ZONE 4: 4 STOCKED CENTRAL RETAIL GONDOLA AISLES (u = 5.0..10.4, v = 5.4..16.2)
    # --------------------------------------------------------------------------
    pack_mats = [m_pr, m_pb, m_pg, m_pn, m_cyn, m_mag, m_cb, m_oak]
    gondola_us = [5.40, 7.15, 8.90, 10.65]
    for gi, gu in enumerate(gondola_us):
        # Double-sided charcoal steel gondola spine + base plinth + 4 tiered display shelves + price-tag channel strips!
        g_furn.add_box(gu - 0.34, gu + 0.34, 6.20, 15.20, z0, z0 + 0.14, m_chr)          # Base plinth
        g_furn.add_box(gu - 0.03, gu + 0.03, 6.20, 15.20, z0 + 0.14, z0 + 1.56, m_chr)   # Center spine
        for sh_i, zsh in enumerate((z0 + 0.46, z0 + 0.80, z0 + 1.14, z0 + 1.48)):
            g_furn.add_box(gu - 0.32, gu - 0.032, 6.24, 15.16, zsh - 0.025, zsh, m_alu)  # West shelf
            g_furn.add_box(gu + 0.032, gu + 0.32, 6.24, 15.16, zsh - 0.025, zsh, m_alu)  # East shelf
            # Mixed realistic retail merchandise silhouettes: slim boxes, cartons & cylindrical cans/bottles!
            for side_s in (-1, +1):
                pu_c = (gu - 0.17) if side_s < 0 else (gu + 0.17)
                cur_v = 6.36
                pk_idx = 0
                while cur_v < 14.94:
                    kind = (pk_idx + gi + sh_i) % 3
                    pm = pack_mats[(pk_idx + gi * 3 + sh_i * 2 + (1 if side_s > 0 else 0)) % len(pack_mats)]
                    if kind == 0:  # Cylindrical bottle/can pair
                        if cur_v + 0.18 <= 15.05:
                            g_furn.add_cyl_z(pu_c, cur_v + 0.06, zsh, zsh + 0.17, 0.044, 0.040, 12, pm, smooth=True)
                            g_furn.add_cyl_z(pu_c, cur_v + 0.16, zsh, zsh + 0.17, 0.044, 0.040, 12, pm, smooth=True)
                        cur_v += 0.25
                    elif kind == 1:  # Slim cereal/cracker carton
                        if cur_v + 0.18 <= 15.05:
                            g_furn.add_box(pu_c - 0.055, pu_c + 0.055, cur_v, cur_v + 0.16, zsh, zsh + 0.23, pm)
                        cur_v += 0.21
                    else:  # Snack multi-pack box
                        if cur_v + 0.22 <= 15.05:
                            g_furn.add_box(pu_c - 0.085, pu_c + 0.085, cur_v, cur_v + 0.20, zsh, zsh + 0.15, pm)
                        cur_v += 0.25
                    pk_idx += 1

    # --------------------------------------------------------------------------
    # E. ZONE 5: 12-DOOR GLASS BEVERAGE COOLER WALL & WALK-IN COLD VAULT (East Wall u=12.1..15.25!)
    # --------------------------------------------------------------------------
    # Insulated Walk-In Cooler Vault (u = 12.25..15.24 cleanly East of 12.24 cooler wall -> 0 SAT!)
    g_int.add_box(12.25, 15.24, 4.73, 17.12, z0, z0 + 0.012, m_cfl)
    add_partition("v", 4.65, 12.15, 15.26, z0, Z_C1)
    add_partition("v", 17.20, 12.15, 15.26, z0, Z_C1, door_c=13.70, door_w=0.96, ajar=True, swing_dir=+1)
    # 12-Door Brushed-Aluminum Clear-Glass Reach-In Cooler Wall facing West into Sales Floor (u=12.15, v=5.00..16.80)
    g_int.add_box(12.08, 12.24, 4.72, 5.00, z0, Z_C1, m_stl)
    g_int.add_box(12.08, 12.24, 16.80, 17.13, z0, Z_C1, m_stl)
    g_int.add_box(12.08, 12.24, 5.00, 16.80, z0, z0 + 0.24, m_stl)
    g_int.add_box(12.08, 12.24, 5.00, 16.80, z0 + 2.24, Z_C1, m_cyn)
    # Illuminated "COLD DRINKS • BEER CAVE • DAIRY" Cooler Header Sign (v=5.10..16.70, Z=2.36..3.25)
    g_furn.add_sign_panel("u", 12.08, 5.20, 16.60, z0 + 2.38, Z_C1 - 0.14, -1, m_val, m_cyn, depth=0.026,
                          uv_rect=(0.01, 0.26, 0.99, 0.49))
    n_doors = 12
    dw_c = (16.80 - 5.00) / n_doors
    for kd in range(n_doors):
        dv0 = 5.00 + kd * dw_c
        dv1 = dv0 + dw_c
        g_furn.add_box(12.08, 12.22, dv0, dv0 + 0.055, z0 + 0.241, z0 + 2.239, m_alu)
        g_furn.add_box(12.08, 12.22, dv1 - 0.055, dv1, z0 + 0.241, z0 + 2.239, m_alu)
        g_furn.add_box(12.12, 12.16, dv0 + 0.056, dv1 - 0.056, z0 + 0.242, z0 + 2.238, m_gls)
        # Vertical stainless cooler door pull handle anchored cleanly onto aluminum door stile (dv0 + 0.028 -> 0 floating, 0 SAT!)
        g_furn.add_cyl_z(12.03, dv0 + 0.028, z0 + 0.95, z0 + 1.55, 0.011, 0.011, 8, m_stl)
        g_furn.add_box(12.042, 12.08, dv0 + 0.018, dv0 + 0.038, z0 + 0.97, z0 + 1.00, m_stl)
        g_furn.add_box(12.042, 12.08, dv0 + 0.018, dv0 + 0.038, z0 + 1.50, z0 + 1.53, m_stl)
    # Interior Walk-In Cooler 4-Tier Chrome Wire Beverage Racks stocked with smooth-shaded bottles + floor beverage cases!
    for sh_v in (z0 + 0.44, z0 + 0.88, z0 + 1.32, z0 + 1.76):
        g_furn.add_box(12.34, 13.05, 5.10, 16.70, sh_v - 0.025, sh_v, m_stl)
        for bi in range(28):
            bv_b = 5.25 + bi * 0.40
            bm_c = pack_mats[(bi + int(sh_v * 5)) % 6]
            g_furn.add_cyl_z(12.56, bv_b, sh_v, sh_v + 0.24, 0.052, 0.044, 14, bm_c, smooth=True)
            g_furn.add_cyl_z(12.56, bv_b, sh_v + 0.24, sh_v + 0.28, 0.024, 0.022, 10, m_prc, smooth=True)
            g_furn.add_cyl_z(12.84, bv_b, sh_v, sh_v + 0.24, 0.052, 0.044, 14, pack_mats[(bi + 2) % 6], smooth=True)
            g_furn.add_cyl_z(12.84, bv_b, sh_v + 0.24, sh_v + 0.28, 0.024, 0.022, 10, m_prc, smooth=True)
    for pv_r in (5.14, 8.00, 10.90, 13.80, 16.66):
        g_furn.add_cyl_z(12.38, pv_r, z0 + 0.012, z0 + 1.90, 0.018, 0.018, 8, m_stl)
        g_furn.add_cyl_z(13.00, pv_r, z0 + 0.012, z0 + 1.90, 0.018, 0.018, 8, m_stl)
    # Ceiling-mounted Aluminum Walk-In Evaporator Blower Unit (anchored cleanly to cooler ceiling!) + floor reserve cases!
    g_furn.add_box(14.35, 15.15, 9.80, 12.20, Z_C1 - 0.42, Z_C1, m_alu)
    for fv_e in (10.40, 11.60):
        g_furn.add_cyl_axis(pt(14.31, fv_e, Z_C1 - 0.21), pt(14.35, fv_e, Z_C1 - 0.21), 0.16, 14, m_chr)
    for cv_k in (6.50, 7.60, 8.70, 12.80, 13.90):
        g_furn.add_box(14.42, 15.14, cv_k, cv_k + 0.72, z0 + 0.012, z0 + 0.35, m_cb)
        g_furn.add_box(14.45, 15.10, cv_k + 0.04, cv_k + 0.68, z0 + 0.35, z0 + 0.68, m_cb)

    # --------------------------------------------------------------------------
    # F. ZONE 6: SW STOREFRONT WINDOW CAFE SEATING NOOK (u = -1.4..4.0, v = 0.5..6.4)
    # --------------------------------------------------------------------------
    # Warm oak window dining bar facing SW 5-pane storefront glazing (u=-1.42..-0.92, v=4.45..8.45) + 4 barstools!
    g_furn.add_box(-1.46, -0.92, 4.55, 8.45, z0 + 0.96, z0 + 1.02, m_oak)
    for bv_l in (4.65, 6.50, 8.35):
        g_furn.add_box(-1.44, -0.96, bv_l - 0.03, bv_l + 0.03, z0, z0 + 0.96, m_chr)
    for sv_b in (5.05, 6.00, 6.95, 7.90):
        g_furn.add_cyl_z(-0.56, sv_b, z0, z0 + 0.03, 0.20, 0.18, 16, m_chr)
        g_furn.add_cyl_z(-0.56, sv_b, z0 + 0.03, z0 + 0.68, 0.025, 0.025, 12, m_stl)
        g_furn.add_cyl_z(-0.56, sv_b, z0 + 0.68, z0 + 0.74, 0.18, 0.18, 20, m_fab, smooth=True)
    # 2 Indoor Square Oak Bistro Tables + 4 Contoured Beveled Cafe Chairs (SW nook u=1.4..3.8, v=1.2..3.6)
    for tu, tv in [(1.55, 2.05), (3.55, 2.05)]:
        g_furn.add_cyl_z(tu, tv, z0, z0 + 0.03, 0.26, 0.22, 16, m_chr)
        g_furn.add_cyl_z(tu, tv, z0 + 0.03, z0 + 0.72, 0.038, 0.038, 12, m_chr)
        g_furn.add_beveled_box(tu - 0.45, tu + 0.45, tv - 0.45, tv + 0.45, z0 + 0.72, z0 + 0.77, m_oak, bevel_w=0.015, segs=2)
        for sd in (-1, +1):
            cy = tv + sd * 0.68
            g_furn.add_beveled_box(tu - 0.22, tu + 0.22, cy - 0.21, cy + 0.21, z0 + 0.43, z0 + 0.49, m_fab, bevel_w=0.020, segs=3)
            by = cy + sd * 0.19
            g_furn.add_beveled_box(tu - 0.20, tu + 0.20, by - 0.03, by + 0.03, z0 + 0.492, z0 + 0.88, m_fab, bevel_w=0.018, segs=3)
            for lx in (-0.17, 0.17):
                for ly in (-0.16, 0.16):
                    g_furn.add_cyl_z(tu + lx, cy + ly, z0, z0 + 0.43, 0.014, 0.014, 8, m_chr)

    # --------------------------------------------------------------------------
    # G. ZONE 7: MEN'S & WOMEN'S COMMERCIAL ADA RESTROOMS (SE Corner, Recessed Privacy Corridor!)
    # --------------------------------------------------------------------------
    # Recessed Privacy Corridor along v=3.25..4.35 (u=6.40..15.26) — BOTH Women's & Men's enter off corridor,
    # separated by a 100% SOLID floor-to-ceiling wall at u=11.95 (ZERO pass-through, ZERO sales-floor sightline!)
    add_partition("v", 4.35, 6.40, 15.26, z0, Z_C1, door_c=7.40, door_w=1.20, ajar=False)
    add_partition("u", 6.40, 0.34, 4.28, z0, Z_C1)
    add_partition("u", 8.60, 0.34, 3.18, z0, Z_C1)                                                      # Solid West wall of Women's
    add_partition("u", 11.95, 0.34, 3.18, z0, Z_C1)                                                     # Solid wall between Women's & Men's!
    add_partition("v", 3.25, 8.60, 11.95, z0, Z_C1, door_c=9.55, door_w=0.92, ajar=True, swing_dir=-1)  # Women's entry off corridor
    add_partition("v", 3.25, 11.95, 15.26, z0, Z_C1, door_c=12.90, door_w=0.92, ajar=True, swing_dir=-1) # Men's entry off corridor
    # Restrooms Directional Plaque mounted on North wall beside entry alcove
    g_furn.add_sign_panel("v", 4.42, 8.80, 10.60, z0 + 1.55, z0 + 2.15, +1, m_mnu, m_chr, depth=0.024,
                          uv_rect=(0.01, 0.26, 0.49, 0.49))

    def add_ada_restroom(u0, u1, v0, v1, door_u0, door_u1):
        # 4-Wall Glossy White Subway Tile Wainscot (Z = z0..z0+1.35) + Dark Stone Bullnose Cap (1.35..1.39)!
        # Cleanly gapped at North corridor doorway [door_u0..door_u1] -> ZERO tile crossing any doorway!
        zw0, zw1, zwc = z0 + 0.002, z0 + 1.35, z0 + 1.39
        g_int.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.01, v0 + 0.026, zw0, zw1, m_sub, uv_scale=0.80)          # South wall
        g_int.add_box(u0 + 0.01, u1 - 0.01, v0 + 0.01, v0 + 0.032, zw1, zwc, m_grn)
        g_int.add_box(u0 + 0.01, u0 + 0.026, v0 + 0.034, v1 - 0.034, zw0, zw1, m_sub, uv_scale=0.80)        # West wall
        g_int.add_box(u0 + 0.01, u0 + 0.032, v0 + 0.034, v1 - 0.034, zw1, zwc, m_grn)
        g_int.add_box(u1 - 0.026, u1 - 0.01, v0 + 0.034, v1 - 0.034, zw0, zw1, m_sub, uv_scale=0.80)        # East wall
        g_int.add_box(u1 - 0.032, u1 - 0.01, v0 + 0.034, v1 - 0.034, zw1, zwc, m_grn)
        # North wall left & right of doorway jambs
        g_int.add_box(u0 + 0.01, door_u0 - 0.04, v1 - 0.026, v1 - 0.01, zw0, zw1, m_sub, uv_scale=0.80)
        g_int.add_box(u0 + 0.01, door_u0 - 0.04, v1 - 0.032, v1 - 0.01, zw1, zwc, m_grn)
        g_int.add_box(door_u1 + 0.04, u1 - 0.01, v1 - 0.026, v1 - 0.01, zw0, zw1, m_sub, uv_scale=0.80)
        g_int.add_box(door_u1 + 0.04, u1 - 0.01, v1 - 0.032, v1 - 0.01, zw1, zwc, m_grn)
        # Articulated Walnut Shaker Vanity + Granite Countertop & Backsplash cleanly East of doorway along North wall!
        vu0, vu1 = door_u1 + 0.22, u1 - 0.46
        g_furn.add_box(vu0 + 0.02, vu1 - 0.02, v1 - 0.50, v1 - 0.04, z0, z0 + 0.10, m_chr)
        g_furn.add_box(vu0, vu1, v1 - 0.56, v1 - 0.04, z0 + 0.10, z0 + 0.82, m_wal)
        g_furn.add_box(vu0 - 0.02, vu1 + 0.02, v1 - 0.60, v1 - 0.034, z0 + 0.82, z0 + 0.86, m_grn)
        g_furn.add_box(vu0 - 0.02, vu1 + 0.02, v1 - 0.07, v1 - 0.034, z0 + 0.86, z0 + 0.96, m_grn)
        sm = 0.5 * (vu0 + vu1)
        g_furn.add_hollow_sink(sm, v1 - 0.34, z0 + 0.87, 0.48, 0.34, 0.14, m_prc)
        g_furn.add_cyl_z(sm, v1 - 0.14, z0 + 0.86, z0 + 1.04, 0.014, 0.014, 10, m_stl)
        g_furn.add_box(sm - 0.014, sm + 0.014, v1 - 0.25, v1 - 0.155, z0 + 1.00, z0 + 1.03, m_stl)
        g_furn.add_cyl_z(sm + 0.30, v1 - 0.18, z0 + 0.86, z0 + 0.96, 0.020, 0.020, 10, m_stl)
        # High-gloss framed mirror above bullnose trim + stainless towel dispenser + open-top waste bin!
        g_furn.add_box(vu0 + 0.06, vu1 - 0.06, v1 - 0.045, v1 - 0.008, z0 + 1.40, z0 + 2.16, m_stl)
        g_furn.add_box(vu0 + 0.11, vu1 - 0.11, v1 - 0.060, v1 - 0.045, z0 + 1.45, z0 + 2.11, m_mir)
        g_furn.add_box(vu1 + 0.08, u1 - 0.08, v1 - 0.12, v1 - 0.008, z0 + 1.42, z0 + 1.84, m_stl)
        g_furn.add_hollow_sink(0.5 * (vu1 + 0.08 + u1 - 0.08), v1 - 0.22, z0 + 0.58, 0.28, 0.24, 0.58, m_stl)
        # Commercial ADA Toilet + Sloan Chrome Flushometer + Stainless Grab Bars + TP Dispenser (South-East corner!)
        tu, tv = u1 - 0.62, v0 + 0.56
        g_furn.add_commercial_toilet(tu, tv, z0, "v", +1, m_prc, m_stl)
        g_furn.add_cyl_axis(pt(tu - 0.42, v0 + 0.12, z0 + 0.86), pt(tu + 0.42, v0 + 0.12, z0 + 0.86), 0.019, 10, m_stl)
        g_furn.add_box(tu - 0.44, tu - 0.40, v0 + 0.027, v0 + 0.12, z0 + 0.84, z0 + 0.88, m_stl)
        g_furn.add_box(tu + 0.40, tu + 0.44, v0 + 0.027, v0 + 0.12, z0 + 0.84, z0 + 0.88, m_stl)
        g_furn.add_box(u1 - 0.12, u1 - 0.027, tv - 0.10, tv + 0.16, z0 + 0.66, z0 + 0.86, m_stl)

    add_ada_restroom(8.68, 11.88, 0.35, 3.18, 9.09, 10.01)
    add_ada_restroom(12.03, 15.24, 0.35, 3.18, 12.44, 13.36)

    # --------------------------------------------------------------------------
    # H. ZONE 8: BACK-OF-HOUSE MANAGER OFFICE & DRY STORAGE STOCKROOM (NE Rear!)
    # --------------------------------------------------------------------------
    add_partition("v", 17.50, 9.57, 15.26, z0, Z_C1, door_c=11.10, door_w=0.92, ajar=True, swing_dir=+1)
    add_partition("u", 12.60, 17.57, 22.09, z0, Z_C1, door_c=18.80, door_w=0.92, ajar=True, swing_dir=+1)
    # Manager Office (u=9.6..12.5, v=17.6..22.0): walnut desk, CCTV 4-cam security monitor, 5-star chair & floor safe!
    g_furn.add_box(10.20, 11.90, 20.90, 21.70, z0 + 0.70, z0 + 0.75, m_wal)
    for pu0, pu1 in [(10.24, 10.62), (11.48, 11.86)]:
        g_furn.add_box(pu0, pu1, 20.94, 21.66, z0, z0 + 0.70, m_wal)
        pm = 0.5 * (pu0 + pu1)
        for zd in (z0 + 0.16, z0 + 0.38, z0 + 0.58):
            g_furn.add_box(pm - 0.055, pm + 0.055, 20.922, 20.938, zd - 0.01, zd + 0.01, m_brs)
    g_furn.add_cyl_z(11.05, 21.40, z0 + 0.75, z0 + 0.90, 0.020, 0.020, 8, m_chr)
    g_furn.add_sign_panel("v", 21.40, 10.65, 11.45, z0 + 0.90, z0 + 1.42, -1, m_mnu, m_blk, depth=0.025,
                          uv_rect=(0.51, 0.01, 0.99, 0.49))  # Live 4-Cam CCTV Monitor!
    g_furn.add_5star_chair(11.05, 20.25, z0, (0, +1), m_chr, m_fab)
    g_furn.add_box(9.66, 10.14, 21.30, 21.85, z0, z0 + 0.68, m_chr)  # Heavy steel cash drop safe
    # Dry Storage Stockroom (u=12.7..15.2, v=17.6..22.0): chrome stock racks w/ cartons + electrical switchgear!
    for sh_z in (z0 + 0.32, z0 + 0.82, z0 + 1.32, z0 + 1.82):
        g_furn.add_box(12.80, 14.95, 21.30, 21.95, sh_z - 0.025, sh_z, m_stl)
        for ci in range(4):
            cu_b = 12.90 + ci * 0.50
            g_furn.add_box(cu_b, cu_b + 0.42, 21.38, 21.88, sh_z, sh_z + 0.34, m_cb)
    for pu_s in (12.84, 13.88, 14.91):
        for pv_s in (21.34, 21.91):
            g_furn.add_cyl_z(pu_s, pv_s, z0, z0 + 2.00, 0.018, 0.018, 8, m_stl)
    g_furn.add_box(14.95, 15.26, 17.75, 18.75, z0 + 0.85, z0 + 2.05, m_chr)  # Main electrical panel flush on East drywall!

    # --------------------------------------------------------------------------
    # I. FLUSH 2x4 RECESSED LED TROFFERS + CAMERA-INVISIBLE AREA LIGHTS (BRIGHT RETAIL INTERIOR!)
    # --------------------------------------------------------------------------
    def add_area_light(name, u, v, z, energy, sx, sy, col=(1.0, 0.97, 0.92)):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ld.energy = energy
        ld.color = col
        lo = bpy.data.objects.new(name, ld)
        lo.location = pt(u, v, z)
        lo.rotation_euler = (0.0, 0.0, TH)
        lo.visible_camera = False
        lo.visible_glossy = False
        lo.visible_transmission = False
        asset_col.objects.link(lo)
        lo.parent = root

    def add_troffer(cu, cv, du=0.30, dv=0.60):
        g_fix.add_box(cu - du, cu + du, cv - dv, cv + dv, Z_C1 - 0.025, Z_C1, m_led)

    # Sales Floor & Checkout Grid (balanced physical commercial LED troffers — crisp contrast, zero floor blowout!)
    for lu in (0.4, 3.0, 6.2, 9.6):
        for lv in (6.8, 10.6, 14.8):
            add_area_light(f"FEXP_Lt_Sales_{int(lu*10)}_{int(lv*10)}", lu, lv, Z_C1 - 0.14, 95.0, 2.2, 2.8)
            add_troffer(lu, lv)
    # SW Cafe Nook, Java Wave Bar, Cravin's Kitchen, Cooler Vault, Restrooms & BOH
    for nm, lu, lv, en, sx, sy in [
        ("CafeSW", 2.2, 2.2, 95.0, 2.4, 2.2),
        ("JavaWave", 1.8, 19.6, 105.0, 2.8, 2.0),
        ("Kitchen", 6.8, 20.0, 125.0, 3.0, 2.4),
        ("CoolerS", 13.6, 8.2, 90.0, 1.8, 3.8),
        ("CoolerN", 13.6, 13.8, 90.0, 1.8, 3.8),
        ("RestAlc", 7.4, 3.8, 70.0, 1.4, 0.8),
        ("RestW", 10.3, 1.8, 95.0, 2.0, 2.0),
        ("RestM", 13.6, 1.8, 95.0, 2.0, 2.0),
        ("Office", 11.1, 19.8, 95.0, 1.8, 2.6),
        ("Stock", 14.0, 19.8, 95.0, 1.8, 2.6),
    ]:
        add_area_light(f"FEXP_Lt_{nm}", lu, lv, Z_C1 - 0.14, en, sx, sy)
        if nm == "RestAlc":
            add_troffer(lu, lv, du=0.55, dv=0.25)
        else:
            add_troffer(lu, lv)


# ==============================================================================
# 6. MAIN SCENE ASSEMBLY & PORTABLE .BLEND EXPORT
# ==============================================================================
def build_family_express():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.data.scenes.new(SCENE_NAME)
    bpy.context.window.scene = scene
    for sc in list(bpy.data.scenes):
        if sc != scene:
            bpy.data.scenes.remove(sc)

    asset_col = bpy.data.collections.new(COL_NAME)
    scene.collection.children.link(asset_col)
    root = bpy.data.objects.new(ROOT_NAME, None)
    root.empty_display_type = "PLAIN_AXES"
    root.location = (0.0, 0.0, 0.0)
    asset_col.objects.link(root)

    mats, M = build_materials()

    g_brk = GeomBuilder()
    g_trim = GeomBuilder()
    g_roof = GeomBuilder()
    g_glz = GeomBuilder()
    g_canopy = GeomBuilder()
    g_int = GeomBuilder()
    g_furn = GeomBuilder()
    g_fix = GeomBuilder()

    build_exterior(M, g_brk, g_trim, g_roof, g_glz, g_canopy, g_int)
    build_interior(M, g_int, g_furn, g_fix, asset_col, root)

    g_brk.finalize("FEXP_Exterior_BrickWalls", asset_col, root, mats)
    g_trim.finalize("FEXP_Exterior_FriezeCorniceSignageSite", asset_col, root, mats)
    g_roof.finalize("FEXP_Exterior_SteppedMansardRoofAndRTUs", asset_col, root, mats)
    g_glz.finalize("FEXP_Exterior_StorefrontGlazingAndDoors", asset_col, root, mats)
    g_canopy.finalize("FEXP_Exterior_FuelCanopyAndDispensers", asset_col, root, mats)
    g_int.finalize("FEXP_Interior_SlabsCeilingsPartitions", asset_col, root, mats)
    g_furn.finalize("FEXP_Interior_FoodserviceGondolasFixtures", asset_col, root, mats)
    g_fix.finalize("FEXP_Interior_LightingAndLifeSafety", asset_col, root, mats)

    for img in bpy.data.images:
        if img.packed_file is None:
            img.pack()
        rel_p = f"//textures/{os.path.basename(img.name)}"
        img.filepath = rel_p
        for pf in img.packed_files:
            pf.filepath = rel_p
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    meshes = [o for o in asset_col.objects if o.type == "MESH"]
    lights = [o for o in asset_col.objects if o.type == "LIGHT"]
    verts = sum(len(o.data.vertices) for o in meshes)
    polys = sum(len(o.data.polygons) for o in meshes)
    print(f"SUCCESS: Saved {BLEND_OUT}")
    print(f"  Objects: {len(asset_col.objects)} ({len(meshes)} meshes, {len(lights)} invisible AREA lights, 1 root)")
    print(f"  Geometry: {verts:,} verts, {polys:,} polys, {len(mats)} mats, {len(bpy.data.images)} packed images")


if __name__ == "__main__":
    build_family_express()
