"""Core geometry, MeshBuilder, furniture & organic foliage helpers for Hillenbrand Hall (R185)."""
import json
import math
import os
import bmesh
import bpy
from mathutils import Matrix, Vector

BASE = r"C:\Users\Tobin\Documents\Blender\PurdueMap"
if not os.path.exists(BASE):
    BASE = "/mnt/c/Users/Tobin/Documents/Blender/PurdueMap"

SRC_DIR = os.path.join(BASE, "audit", "massing_hillenbrand_hall_a71e418", "second_pass", "sources")
TEX_DIR = os.path.join(BASE, "audit", "massing_hillenbrand_hall_a71e418", "second_pass", "textures")

# Exact world campus bounds calibrated to baseline .blend (massing_hillenbrand_hall_a71e418.blend)
WORLD_X_MIN, WORLD_X_MAX = -1161.398, -1043.969
WORLD_Y_MIN, WORLD_Y_MAX = -137.015, -19.594

# Verified 2018 3DEP NDHM elevations (m)
Z_F1 = 0.0
H_F1 = 3.85
H_FLOOR = 3.10
NUM_FLOORS = 8
Z_TOWER_ROOF = H_F1 + (NUM_FLOORS - 1) * H_FLOOR  # 25.55 m
Z_TOWER_PARAPET = 25.85
Z_TOWER_PENTHOUSE = 30.25  # within 30.40 m manifest ceiling

# Verified NE & SW Octagonal Pavilion centers (exact apothem a=7.906 m, side s=6.550 m)
OCT_APOTHEM = 7.906
OCT_RADIUS = OCT_APOTHEM / math.cos(math.pi / 8.0)  # 8.5574 m circumradius
OCT_NW = (-1094.70, -47.48)
OCT_NE = (-1071.62, -47.49)
OCT_SE = (-1071.72, -70.60)
OCT_SW = (-1121.07, -122.62)

# Exact 45-deg Diagonal Central Bar frame (SW spine u_hat, SE cross v_hat)
DIAG_ORIGIN = (-1102.50, -78.50)
S2 = math.sqrt(0.5)
U_HAT = (-S2, -S2)  # points SW along diagonal bar
V_HAT = (S2, -S2)   # points SE perpendicular to diagonal bar


def diag_to_world(u, v):
    return (
        DIAG_ORIGIN[0] + u * U_HAT[0] + v * V_HAT[0],
        DIAG_ORIGIN[1] + u * U_HAT[1] + v * V_HAT[1],
    )


def load_gis_world_polygon():
    """Return 62 GIS footprint vertices mapped strictly to baseline .blend world bounds."""
    with open(os.path.join(SRC_DIR, "purdue_gis_hill.geojson"), "r", encoding="utf-8") as f:
        g = json.load(f)
    ring = g["features"][0]["geometry"]["coordinates"][0][:-1]
    lons = [p[0] for p in ring]
    lats = [p[1] for p in ring]
    sx = (WORLD_X_MAX - WORLD_X_MIN) / (max(lons) - min(lons))
    sy = (WORLD_Y_MAX - WORLD_Y_MIN) / (max(lats) - min(lats))
    ox = WORLD_X_MIN - min(lons) * sx
    oy = WORLD_Y_MIN - min(lats) * sy
    return [(lon * sx + ox, lat * sy + oy) for lon, lat in ring]


def oct_verts_2d(cx, cy, apothem):
    """Regular octagon vertices with flat N/S/E/W edges (matching Purdue GIS FID 210)."""
    r = apothem / math.cos(math.pi / 8.0)
    return [
        (cx + r * math.cos(math.radians(22.5 + 45.0 * k)),
         cy + r * math.sin(math.radians(22.5 + 45.0 * k)))
        for k in range(8)
    ]


class MeshBuilder:
    """Clean bmesh builder supporting multi-material geometry, OBBs, prisms, and UV quads."""

    def __init__(self, name, mats_dict):
        self.name = name
        self.mats = mats_dict
        self.bm = bmesh.new()
        self.uv_layer = self.bm.loops.layers.uv.new("UVMap")
        self.mat_list = []
        self.mat_idx = {}

    def _mi(self, mat_key):
        if mat_key not in self.mat_idx:
            self.mat_idx[mat_key] = len(self.mat_list)
            self.mat_list.append(self.mats[mat_key])
        return self.mat_idx[mat_key]

    def _assign_box_uvs(self, faces, scale=1.0):
        for f in faces:
            n = f.normal
            ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
            for lp in f.loops:
                co = lp.vert.co
                if az >= ax and az >= ay:
                    u, v = co.x * scale, co.y * scale
                elif ax >= ay:
                    u, v = co.y * scale, co.z * scale
                else:
                    u, v = co.x * scale, co.z * scale
                lp[self.uv_layer].uv = (u, v)

    def _add_hex(self, corners, mat, uv_scale=0.5):
        """True O(1) hexahedron builder (zero bmesh.ops O(N^2) overhead!)."""
        mi = self._mi(mat)
        vs = [self.bm.verts.new(c) for c in corners]
        # 6 outward-facing quads: bottom, top, -Y, +Y, -X, +X
        quads = (
            (0, 3, 2, 1), (4, 5, 6, 7),
            (0, 1, 5, 4), (2, 3, 7, 6),
            (0, 4, 7, 3), (1, 2, 6, 5),
        )
        faces = []
        for q in quads:
            f = self.bm.faces.new((vs[q[0]], vs[q[1]], vs[q[2]], vs[q[3]]))
            f.material_index = mi
            faces.append(f)
        # Compute normals & planar box UVs directly
        for f in faces:
            f.normal_update()
        self._assign_box_uvs(faces, uv_scale)

    def box(self, x0, x1, y0, y1, z0, z1, mat, uv_scale=0.5):
        if x1 <= x0 or y1 <= y0 or z1 <= z0:
            return
        corners = (
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        )
        self._add_hex(corners, mat, uv_scale)

    def obox(self, cx, cy, cz, sx, sy, sz, yaw_rad, mat, uv_scale=0.5):
        if sx <= 0 or sy <= 0 or sz <= 0:
            return
        hx, hy, hz = 0.5 * sx, 0.5 * sy, 0.5 * sz
        ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)
        pts_xy = (
            (cx - hx * ca + hy * sa, cy - hx * sa - hy * ca),
            (cx + hx * ca + hy * sa, cy + hx * sa - hy * ca),
            (cx + hx * ca - hy * sa, cy + hx * sa + hy * ca),
            (cx - hx * ca - hy * sa, cy - hx * sa + hy * ca),
        )
        z0, z1 = cz - hz, cz + hz
        corners = tuple((x, y, z0) for x, y in pts_xy) + tuple((x, y, z1) for x, y in pts_xy)
        self._add_hex(corners, mat, uv_scale)

    def obox_diag(self, u0, u1, v0, v1, z0, z1, mat, uv_scale=0.5):
        """Box aligned with the 45-deg SW diagonal bar frame (u along SW, v along SE)."""
        cx, cy = diag_to_world(0.5 * (u0 + u1), 0.5 * (v0 + v1))
        yaw = math.radians(-135.0)
        self.obox(cx, cy, 0.5 * (z0 + z1), u1 - u0, v1 - v0, z1 - z0, yaw, mat, uv_scale)

    def cyl(self, cx, cy, z0, z1, r0, r1, segs, mat, cap=True):
        """True O(1) cylinder/frustum builder (zero bmesh.ops O(N^2) overhead!)."""
        if z1 <= z0:
            return
        mi = self._mi(mat)
        vb = []
        vt = []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            ca, sa = math.cos(a), math.sin(a)
            vb.append(self.bm.verts.new((cx + r0 * ca, cy + r0 * sa, z0)))
            vt.append(self.bm.verts.new((cx + r1 * ca, cy + r1 * sa, z1)))
        faces = []
        for k in range(segs):
            nk = (k + 1) % segs
            f = self.bm.faces.new((vb[k], vb[nk], vt[nk], vt[k]))
            f.material_index = mi
            f.smooth = segs >= 12
            f.normal_update()
            faces.append(f)
        if cap:
            fb = self.bm.faces.new(list(reversed(vb)))
            fb.material_index = mi
            fb.normal_update()
            faces.append(fb)
            ft = self.bm.faces.new(vt)
            ft.material_index = mi
            ft.normal_update()
            faces.append(ft)
        self._assign_box_uvs(faces, 0.5)

    def cyl_axis(self, p0, p1, r0, r1, segs, mat, cap=True):
        """True O(1) smooth cylinder/frustum between arbitrary 3D points p0 and p1."""
        v0, v1 = Vector(p0), Vector(p1)
        axis = v1 - v0
        L = axis.length
        if L < 1e-5:
            return
        w = axis / L
        ref = Vector((0.0, 0.0, 1.0)) if abs(w.z) < 0.92 else Vector((1.0, 0.0, 0.0))
        u = w.cross(ref).normalized()
        v = w.cross(u).normalized()
        mi = self._mi(mat)
        vb, vt = [], []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            ca, sa = math.cos(a), math.sin(a)
            d = u * ca + v * sa
            vb.append(self.bm.verts.new(tuple(v0 + d * r0)))
            vt.append(self.bm.verts.new(tuple(v1 + d * r1)))
        faces = []
        for k in range(segs):
            nk = (k + 1) % segs
            f = self.bm.faces.new((vb[k], vb[nk], vt[nk], vt[k]))
            f.material_index = mi
            f.smooth = segs >= 10
            f.normal_update()
            faces.append(f)
        if cap:
            fb = self.bm.faces.new(list(reversed(vb)))
            fb.material_index = mi
            fb.normal_update()
            faces.append(fb)
            ft = self.bm.faces.new(vt)
            ft.material_index = mi
            ft.normal_update()
            faces.append(ft)
        self._assign_box_uvs(faces, 0.5)

    def sphere(self, cx, cy, cz, r, segs=16, rings=10, mat="porcelain_white"):
        """True O(1) smooth UV sphere (for billiard balls, light globes, organic accents)."""
        mi = self._mi(mat)
        v_bot = self.bm.verts.new((cx, cy, cz - r))
        v_top = self.bm.verts.new((cx, cy, cz + r))
        ring_vs = []
        for ri in range(1, rings):
            phi = -0.5 * math.pi + math.pi * ri / rings
            cp, sp = math.cos(phi), math.sin(phi)
            row = []
            for si in range(segs):
                th = 2.0 * math.pi * si / segs
                row.append(self.bm.verts.new((cx + r * cp * math.cos(th), cy + r * cp * math.sin(th), cz + r * sp)))
            ring_vs.append(row)
        faces = []
        for si in range(segs):
            ns = (si + 1) % segs
            f1 = self.bm.faces.new((v_bot, ring_vs[0][ns], ring_vs[0][si]))
            f2 = self.bm.faces.new((ring_vs[-1][si], ring_vs[-1][ns], v_top))
            for f in (f1, f2):
                f.material_index = mi
                f.smooth = True
                f.normal_update()
                faces.append(f)
        for ri in range(len(ring_vs) - 1):
            for si in range(segs):
                ns = (si + 1) % segs
                f = self.bm.faces.new((ring_vs[ri][si], ring_vs[ri][ns], ring_vs[ri + 1][ns], ring_vs[ri + 1][si]))
                f.material_index = mi
                f.smooth = True
                f.normal_update()
                faces.append(f)
        self._assign_box_uvs(faces, 1.0)

    def leaf_frond(self, cx, cy, cz, sx, sy, sz, yaw, pitch, roll, mat):
        """True O(1) 3D-pitched botanical leaf cluster frond (zero Minecraft blocks!)."""
        hx, hy, hz = 0.5 * sx, 0.5 * sy, 0.5 * sz
        m = (
            Matrix.Translation((cx, cy, cz))
            @ Matrix.Rotation(yaw, 4, "Z")
            @ Matrix.Rotation(pitch, 4, "Y")
            @ Matrix.Rotation(roll, 4, "X")
        )
        local_c = (
            (-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz),
            (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz),
        )
        corners = tuple(tuple(m @ Vector(p)) for p in local_c)
        self._add_hex(corners, mat, 1.0)

    def prism_poly(self, pts2d, z0, z1, mat, uv_scale=0.5):
        """Extrude a 2D CCW polygon from z0 to z1 with top, bottom, and side faces."""
        if len(pts2d) < 3 or z1 <= z0:
            return
        mi = self._mi(mat)
        # Ensure CCW
        area = sum(pts2d[i][0] * pts2d[(i + 1) % len(pts2d)][1] - pts2d[(i + 1) % len(pts2d)][0] * pts2d[i][1]
                   for i in range(len(pts2d)))
        if area < 0:
            pts2d = list(reversed(pts2d))
        vb = [self.bm.verts.new((x, y, z0)) for x, y in pts2d]
        vt = [self.bm.verts.new((x, y, z1)) for x, y in pts2d]
        faces = []
        n = len(pts2d)
        try:
            faces.append(self.bm.faces.new(list(reversed(vb))))
        except ValueError:
            pass
        try:
            faces.append(self.bm.faces.new(vt))
        except ValueError:
            pass
        for i in range(n):
            j = (i + 1) % n
            try:
                faces.append(self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]]))
            except ValueError:
                pass
        for f in faces:
            f.material_index = mi
        self._assign_box_uvs(faces, uv_scale)

    def frustum_poly(self, pts_bot, z0, pts_top, z1, mat, cap_top=True, cap_bot=False):
        """Loft between two matching 2D polygons (e.g. octagonal pitched roof)."""
        mi = self._mi(mat)
        n = len(pts_bot)
        vb = [self.bm.verts.new((x, y, z0)) for x, y in pts_bot]
        vt = [self.bm.verts.new((x, y, z1)) for x, y in pts_top]
        faces = []
        for i in range(n):
            j = (i + 1) % n
            try:
                faces.append(self.bm.faces.new([vb[i], vb[j], vt[j], vt[i]]))
            except ValueError:
                pass
        if cap_top:
            try:
                faces.append(self.bm.faces.new(vt))
            except ValueError:
                pass
        if cap_bot:
            try:
                faces.append(self.bm.faces.new(list(reversed(vb))))
            except ValueError:
                pass
        for f in faces:
            f.material_index = mi
        self._assign_box_uvs(faces, 0.35)

    def quad_uv(self, p0, p1, p2, p3, mat):
        """Create a single textured quad with exact (0,0)-(1,1) UV mapping."""
        mi = self._mi(mat)
        vs = [self.bm.verts.new(p) for p in (p0, p1, p2, p3)]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return
        f.material_index = mi
        uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
        for lp, uv in zip(f.loops, uvs):
            lp[self.uv_layer].uv = uv

    def glass_sheet(self, p0, p1, p2, p3, mat="glass_arch"):
        """Single-sheet Backfacing architectural glass quad (zero double-pane darkening)."""
        self.quad_uv(p0, p1, p2, p3, mat)

    def finalize(self, collection, parent=None):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mat_list:
            me.materials.append(m)
        obj = bpy.data.objects.new(self.name, me)
        collection.objects.link(obj)
        if parent is not None:
            obj.parent = parent
        return obj


def add_invisible_area_light(name, collection, parent, loc, rot_euler, sx, sy, energy, color=(1.0, 0.94, 0.84)):
    """Add a 100% invisible native Cycles AREA light (diffuse only)."""
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.shape = "RECTANGLE"
    ldata.size = sx
    ldata.size_y = sy
    ldata.energy = energy
    ldata.color = color
    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    lobj.location = loc
    lobj.rotation_euler = rot_euler
    lobj.visible_camera = False
    lobj.visible_diffuse = True
    lobj.visible_glossy = False
    lobj.visible_transmission = False
    lobj.visible_volume_scatter = False
    lobj.visible_shadow = False
    collection.objects.link(lobj)
    if parent is not None:
        lobj.parent = parent
    return lobj


# ---- Reusable Museum-Grade Furniture & Foliage Primitives ----

def add_curved_chair(mb, cx, cy, z0, yaw_rad, seat_mat="upholstery_navy", wood_mat="oak_wood"):
    """Smooth ergonomically curved chair (4 tapered legs + seat cushion + curved wrap backrest)."""
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)

    def pt(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    # 4 legs (0.0 -> 0.44m)
    for lx, ly in ((-0.19, -0.19), (0.19, -0.19), (-0.19, 0.19), (0.19, 0.19)):
        px, py = pt(lx, ly)
        mb.cyl(px, py, z0, z0 + 0.44, 0.018, 0.014, 8, wood_mat)
    # Seat base + cushion (0.43 -> 0.48m)
    mb.obox(cx, cy, z0 + 0.455, 0.44, 0.44, 0.05, yaw_rad, seat_mat)
    # Curved wrap backrest (5 angled slats along rear arc, y=-0.20)
    for k in range(-2, 3):
        ang = k * 0.24
        lx = 0.22 * math.sin(ang)
        ly = -0.21 + 0.05 * (1.0 - math.cos(ang))
        px, py = pt(lx, ly)
        mb.obox(px, py, z0 + 0.69, 0.095, 0.032, 0.36, yaw_rad - ang, wood_mat)
    # Cushioned lumbar pad
    bx, by = pt(0.0, -0.185)
    mb.obox(bx, by, z0 + 0.68, 0.34, 0.035, 0.24, yaw_rad, seat_mat)


def add_plush_sofa(mb, cx, cy, z0, yaw_rad, length=2.10, fabric_mat="upholstery_navy", wood_mat="walnut_wood"):
    """Plush beveled lounge sofa with cylindrical rolled armrests, contoured cushions & throw pillows."""
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)

    def pt(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    half = 0.5 * length
    # 4 grounded tapered wood feet (0.0 -> 0.11m)
    for lx in (-half + 0.14, half - 0.14):
        for ly in (-0.34, 0.34):
            px, py = pt(lx, ly)
            mb.cyl(px, py, z0, z0 + 0.11, 0.030, 0.022, 10, wood_mat)
    # Recessed walnut trim plinth + lower deck & angled solid rear backrest frame
    mb.obox(cx, cy, z0 + 0.14, length - 0.08, 0.80, 0.055, yaw_rad, wood_mat)
    mb.obox(cx, cy, z0 + 0.24, length - 0.04, 0.84, 0.14, yaw_rad, fabric_mat)
    bx, by = pt(0.0, -0.35)
    mb.obox(bx, by, z0 + 0.56, length - 0.08, 0.14, 0.49, yaw_rad, fabric_mat)
    # Smooth cylindrical top bolster along backrest
    bl0 = pt(-half + 0.06, -0.35) + (z0 + 0.82,)
    bl1 = pt(half - 0.06, -0.35) + (z0 + 0.82,)
    mb.cyl_axis(bl0, bl1, 0.075, 0.075, 12, fabric_mat)
    # Left & right rounded armrests (lower panel + smooth cylindrical top roll, >=8mm clear -> 0 SAT!)
    for side in (-1.0, 1.0):
        ax, ay = pt(side * (half - 0.10), 0.05)
        mb.obox(ax, ay, z0 + 0.41, 0.16, 0.66, 0.18, yaw_rad, fabric_mat)
        a0 = pt(side * (half - 0.10), -0.28) + (z0 + 0.59,)
        a1 = pt(side * (half - 0.10), 0.38) + (z0 + 0.59,)
        mb.cyl_axis(a0, a1, 0.080, 0.080, 12, fabric_mat)
    # 3 plush beveled seat cushions + 3 angled plush back cushions (>=8mm clearances -> 0 SAT!)
    inner = length - 0.44
    cw = inner / 3.0 - 0.030
    for i in range(3):
        lx = -0.5 * inner + (i + 0.5) * (inner / 3.0)
        sx, sy = pt(lx, 0.04)
        mb.obox(sx, sy, z0 + 0.370, cw, 0.60, 0.096, yaw_rad, fabric_mat)
        mb.obox(sx, sy, z0 + 0.440, cw - 0.05, 0.54, 0.026, yaw_rad, fabric_mat)
        # Front cushion bolster roll cleanly proud of seat front (+0.34)
        f0 = pt(lx - 0.44 * cw, 0.395) + (z0 + 0.372,)
        f1 = pt(lx + 0.44 * cw, 0.395) + (z0 + 0.372,)
        mb.cyl_axis(f0, f1, 0.046, 0.046, 10, fabric_mat)
        px, py = pt(lx, -0.20)
        mb.leaf_frond(px, py, z0 + 0.63, cw, 0.13, 0.33, yaw_rad, 0.0, -0.18, fabric_mat)
    # Two contrasting Purdue throw pillows tucked nicely into the armrest corners!
    pill_mat = "upholstery_gold" if fabric_mat != "upholstery_gold" else "upholstery_navy"
    for side in (-1.0, 1.0):
        px, py = pt(side * (half - 0.30), -0.02)
        mb.leaf_frond(px, py, z0 + 0.56, 0.12, 0.30, 0.28, yaw_rad + side * 0.42, 0.18 * side, -0.15, pill_mat)


def add_recessed_sink_vanity(mb, cx, cy, z0, yaw_rad, width=1.60, bowls=2):
    """Grounded granite bathroom vanity with TRUE hollow 3D recessed porcelain bowls & chrome faucets."""
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)

    def pt(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    # Recessed toe-kick + cabinet base ending cleanly at z0+0.695 (BELOW z0+0.72 porcelain basin bottom -> 100% crisp white bowls!)
    mb.obox(cx, cy, z0 + 0.05, width - 0.06, 0.50, 0.10, yaw_rad, "walnut_wood")
    mb.obox(cx, cy, z0 + 0.40, width, 0.56, 0.59, yaw_rad, "walnut_wood")
    # Front/back/side apron skirts above z0+0.70 up to countertop (z0+0.82) keeping bowl interiors 100% hollow!
    apf_x, apf_y = pt(0.0, 0.25)
    mb.obox(apf_x, apf_y, z0 + 0.76, width, 0.05, 0.115, yaw_rad, "walnut_wood")
    apb_x, apb_y = pt(0.0, -0.25)
    mb.obox(apb_x, apb_y, z0 + 0.76, width, 0.05, 0.115, yaw_rad, "walnut_wood")
    for s_e in (-1.0, 1.0):
        ex, ey = pt(s_e * (0.5 * width - 0.025), 0.0)
        mb.obox(ex, ey, z0 + 0.76, 0.05, 0.44, 0.115, yaw_rad, "walnut_wood")
    # Granite countertop around bowls (0.82 -> 0.87m): back strip, front strip, dividers
    depth = 0.58
    bx, by = pt(0.0, -0.22)
    mb.obox(bx, by, z0 + 0.845, width + 0.04, 0.14, 0.05, yaw_rad, "counter_granite")
    fx, fy = pt(0.0, 0.24)
    mb.obox(fx, fy, z0 + 0.845, width + 0.04, 0.10, 0.05, yaw_rad, "counter_granite")
    # Backsplash
    spx, spy = pt(0.0, -0.28)
    mb.obox(spx, spy, z0 + 0.93, width + 0.04, 0.025, 0.12, yaw_rad, "counter_granite")
    # Bowl cutouts + dividers (full-width solid end strips closing cleanly to porcelain rims!)
    step = width / bowls
    bowl_w = 0.46
    for i in range(bowls + 1):
        lx = -0.5 * width + i * step
        if i == 0:
            edge_w = max(0.10, 0.5 * step - 0.5 * bowl_w + 0.04)
            dx, dy = pt(-0.5 * width + 0.5 * edge_w - 0.02, 0.02)
            mb.obox(dx, dy, z0 + 0.845, edge_w, 0.34, 0.05, yaw_rad, "counter_granite")
        elif i == bowls:
            edge_w = max(0.10, 0.5 * step - 0.5 * bowl_w + 0.04)
            dx, dy = pt(0.5 * width - 0.5 * edge_w + 0.02, 0.02)
            mb.obox(dx, dy, z0 + 0.845, edge_w, 0.34, 0.05, yaw_rad, "counter_granite")
        else:
            div_w = max(0.12, step - bowl_w + 0.02)
            dx, dy = pt(lx, 0.02)
            mb.obox(dx, dy, z0 + 0.845, div_w, 0.34, 0.05, yaw_rad, "counter_granite")
    # Articulated cabinet shaker panel doors & chrome pulls on vanity front (+y = +0.285)
    for i in range(max(2, bowls * 2)):
        dw = (width - 0.14) / max(2, bowls * 2)
        lx = -0.5 * (width - 0.14) + (i + 0.5) * dw
        px, py = pt(lx, 0.292)
        mb.obox(px, py, z0 + 0.46, dw - 0.04, 0.02, 0.60, yaw_rad, "oak_wood")
        hx, hy = pt(lx + (0.06 if i % 2 == 0 else -0.06), 0.312)
        mb.obox(hx, hy, z0 + 0.62, 0.018, 0.02, 0.12, yaw_rad, "stainless")
    for i in range(bowls):
        lx = -0.5 * width + (i + 0.5) * step
        # Hollow 3D recessed porcelain basin (bottom at 0.73, rim at 0.87)
        pcx, pcy = pt(lx, 0.02)
        mb.obox(pcx, pcy, z0 + 0.72, 0.46, 0.34, 0.03, yaw_rad, "porcelain_white")
        # 4 basin walls (cleanly below granite top z0+0.870 -> 0 SAT!)
        for wy in (-0.16, 0.16):
            wx, wyw = pt(lx, 0.02 + wy)
            mb.obox(wx, wyw, z0 + 0.792, 0.44, 0.024, 0.118, yaw_rad, "porcelain_white")
        for wx_o in (-0.21, 0.21):
            wx, wyw = pt(lx + wx_o, 0.02)
            mb.obox(wx, wyw, z0 + 0.792, 0.024, 0.30, 0.118, yaw_rad, "porcelain_white")
        # Chrome drain disc + gooseneck faucet + chrome soap pump dispenser
        mb.cyl(pcx, pcy, z0 + 0.735, z0 + 0.742, 0.028, 0.028, 10, "stainless")
        fpx, fpy = pt(lx, -0.20)
        mb.cyl(fpx, fpy, z0 + 0.87, z0 + 1.03, 0.014, 0.012, 10, "stainless")
        fnx, fny = pt(lx, -0.14)
        mb.obox(fnx, fny, z0 + 1.02, 0.024, 0.13, 0.022, yaw_rad, "stainless")
        # Chrome countertop soap dispenser beside each faucet
        sdx, sdy = pt(lx + 0.18, -0.20)
        mb.cyl(sdx, sdy, z0 + 0.872, z0 + 0.99, 0.026, 0.022, 10, "stainless")
        snx, sny = pt(lx + 0.18, -0.16)
        mb.obox(snx, sny, z0 + 0.985, 0.014, 0.075, 0.014, yaw_rad, "stainless")


def add_grounded_toilet(mb, cx, cy, z0, yaw_rad):
    """Sculpted grounded porcelain toilet (tapered pedestal, oval bowl, lid, close-coupled tank, lever & TP holder)."""
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)

    def pt(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    # Tapered pedestal footprint + sculpted curved lower waist + elongated oval rim & closed contoured lid (0 SAT!)
    px, py = pt(0.0, 0.03)
    mb.cyl(px, py, z0, z0 + 0.135, 0.145, 0.115, 16, "porcelain_white")
    bx, by = pt(0.0, 0.11)
    mb.cyl(bx, by, z0 + 0.145, z0 + 0.355, 0.120, 0.195, 18, "porcelain_white")
    # Rear bowl bridge cleanly separated >=12mm from top/bottom planes -> 0 SAT!
    brx, bry = pt(0.0, -0.08)
    mb.obox(brx, bry, z0 + 0.250, 0.22, 0.18, 0.17, yaw_rad, "porcelain_white")
    # Rim + toilet seat + slightly inset smooth lid
    mb.cyl(bx, by, z0 + 0.365, z0 + 0.405, 0.200, 0.205, 18, "porcelain_white")
    mb.cyl(bx, by, z0 + 0.415, z0 + 0.440, 0.192, 0.182, 18, "porcelain_white")
    # Close-coupled tank resting cleanly above rear bowl shelf -> 0 SAT!
    tx, ty = pt(0.0, -0.18)
    mb.obox(tx, ty, z0 + 0.568, 0.40, 0.185, 0.37, yaw_rad, "porcelain_white")
    mb.obox(tx, ty, z0 + 0.778, 0.43, 0.21, 0.034, yaw_rad, "porcelain_white")
    # Chrome flush lever on side of tank + floor-mounted/side chrome toilet paper roll holder
    fx, fy = pt(0.215, -0.12)
    mb.obox(fx, fy, z0 + 0.70, 0.028, 0.065, 0.018, yaw_rad, "stainless")
    tpx, tpy = pt(-0.34, 0.04)
    mb.cyl(tpx, tpy, z0 + 0.002, z0 + 0.56, 0.014, 0.012, 8, "stainless")
    mb.cyl(tpx, tpy, z0 + 0.002, z0 + 0.026, 0.085, 0.080, 12, "stainless")
    r0 = pt(-0.34, 0.04) + (z0 + 0.55,)
    r1 = pt(-0.22, 0.04) + (z0 + 0.55,)
    mb.cyl_axis(r0, r1, 0.055, 0.055, 12, "bed_linen")


def add_dining_table_set(mb, cx, cy, z0, yaw_rad, seats=4):
    """Warm oak dining table on dark-bronze pedestal + curved upholstered dining chairs."""
    ca, sa = math.cos(yaw_rad), math.sin(yaw_rad)

    def pt(lx, ly):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca)

    tw = 1.45 if seats >= 6 else 1.15
    td = 0.85
    # Pedestal base + column + oak top (0.74m)
    mb.obox(cx, cy, z0 + 0.025, 0.55, 0.55, 0.05, yaw_rad, "bronze_metal")
    mb.cyl(cx, cy, z0 + 0.05, z0 + 0.72, 0.055, 0.055, 10, "bronze_metal")
    mb.obox(cx, cy, z0 + 0.745, tw, td, 0.05, yaw_rad, "oak_wood")
    # Chairs around table
    xs = (-0.42, 0.42) if seats >= 6 else (-0.28, 0.28)
    for lx in xs:
        for side, ch_yaw in ((-1.0, yaw_rad), (1.0, yaw_rad + math.pi)):
            px, py = pt(lx, side * 0.66)
            add_curved_chair(mb, px, py, z0, ch_yaw, "upholstery_teal", "oak_wood")
    if seats >= 6:
        for side, ch_yaw in ((-1.0, yaw_rad - math.pi * 0.5), (1.0, yaw_rad + math.pi * 0.5)):
            px, py = pt(side * 0.94, 0.0)
            add_curved_chair(mb, px, py, z0, ch_yaw, "upholstery_teal", "oak_wood")


def add_organic_shrub(mb, cx, cy, z0, radius=0.75, height=0.72, seed=1):
    """Dense ground-hugging organic campus boxwood shrub built from 64 small 3D-tilted leaf fronds."""
    # Grounded inner mulch-to-stem core (zero floating!)
    mb.cyl(cx, cy, z0, z0 + height * 0.42, radius * 0.48, radius * 0.36, 8, "bark_wood")
    # 64 small 3D-pitched overlapping botanical leaf fronds forming a lush irregular rounded hedge
    for k in range(64):
        phi = seed * 2.31 + k * 2.39996  # golden angle distribution
        t = (k + 0.5) / 64.0
        # Dome profile hugging the ground cleanly from z0+0.06 up to z0+height
        elev = math.asin(0.10 + 0.88 * t)
        r_var = radius * (0.86 + 0.24 * math.sin(k * 3.7 + seed))
        rr = r_var * math.cos(elev)
        px = cx + rr * math.cos(phi)
        py = cy + rr * math.sin(phi)
        pz = z0 + 0.08 + (height - 0.08) * math.sin(elev) * (0.90 + 0.16 * math.cos(k * 2.9 + seed))
        mat = "foliage_dark" if (k % 3 != 0) else "foliage_mid"
        pitch = 0.35 * math.sin(k * 1.9 + seed)
        roll = 0.40 * math.cos(k * 2.3 + seed)
        mb.leaf_frond(px, py, pz, 0.24, 0.18, 0.08, phi + 0.6, pitch, roll, mat)


def add_birch_tree(mb, cx, cy, z0, height=6.5, seed=1):
    """Natural multi-trunk Purdue campus tree w/ gracefully curving angled limbs & dense organic canopy."""
    canopy_centers = []
    # 3 gracefully leaning multi-stems built from continuous angled cyl_axis segments (zero vertical poles!)
    for t in range(3):
        a = seed * 1.37 + t * 2.09
        p0 = (cx + 0.10 * math.cos(a), cy + 0.10 * math.sin(a), z0)
        p1 = (cx + 0.34 * math.cos(a), cy + 0.34 * math.sin(a), z0 + height * 0.32)
        p2 = (cx + 0.88 * math.cos(a + 0.18), cy + 0.88 * math.sin(a + 0.18), z0 + height * 0.60)
        p3 = (cx + 1.35 * math.cos(a + 0.32), cy + 1.35 * math.sin(a + 0.32), z0 + height * 0.82)
        mb.cyl_axis(p0, p1, 0.095, 0.072, 8, "birch_bark")
        mb.cyl_axis(p1, p2, 0.070, 0.044, 7, "birch_bark")
        mb.cyl_axis(p2, p3, 0.042, 0.018, 6, "birch_bark")
        canopy_centers.append((p2[0], p2[1], p2[2] + 0.25, 1.30))
        canopy_centers.append((p3[0], p3[1], p3[2], 1.25))
        # Diverging lateral branch from mid-trunk
        pb = (p1[0] + 1.05 * math.cos(a - 0.72), p1[1] + 1.05 * math.sin(a - 0.72), z0 + height * 0.56)
        mb.cyl_axis(p1, pb, 0.046, 0.018, 6, "birch_bark")
        canopy_centers.append((pb[0], pb[1], pb[2], 1.15))
    canopy_centers.append((cx, cy, z0 + height * 0.86, 1.48))

    # Cohesive feathery multi-frond botanical foliage clusters tightly enveloping each branch crown!
    for idx_c, (ccx, ccy, ccz, crad) in enumerate(canopy_centers):
        n_sprigs = 42
        for k in range(n_sprigs):
            phi = seed * 1.9 + idx_c * 2.7 + k * 2.39996
            u_z = -0.55 + 1.35 * ((k + 0.5) / n_sprigs)
            r_shell = crad * 0.74 * (0.26 + 0.74 * ((k * 5 + idx_c) % 4) / 3.0) * math.sqrt(max(0.12, 1.0 - 0.52 * u_z * u_z))
            px = ccx + r_shell * math.cos(phi)
            py = ccy + r_shell * math.sin(phi)
            pz = ccz + crad * 0.54 * u_z
            mat = "foliage_mid" if (k % 3 != 0) else ("foliage_dark" if (k % 2 == 0) else "foliage_gold")
            pitch = 0.50 * math.sin(k * 2.1 + idx_c)
            roll = 0.50 * math.cos(k * 1.7 + seed)
            mb.leaf_frond(px, py, pz, 0.25, 0.17, 0.040, phi + 0.5, pitch, roll, mat)
