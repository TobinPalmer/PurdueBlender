"""Core geometry builder, procedural PBR shader library & reusable architectural helpers for Benjamin Harrison Hall."""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

TEX_DIR = Path(__file__).resolve().parent.parent / "textures"


class MeshBuilder:
    """Fast local-coordinate mesh builder with clean outward normals, UVs, and material slots."""

    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.mat_idx = []
        self.uvs = []
        self._mats = {}

    def _mi(self, mat_name):
        if mat_name not in self._mats:
            self._mats[mat_name] = len(self._mats)
        return self._mats[mat_name]

    def add_quad(self, p0, p1, p2, p3, mat, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
        base = len(self.verts)
        self.verts.extend([p0, p1, p2, p3])
        self.faces.append((base, base + 1, base + 2, base + 3))
        self.mat_idx.append(self._mi(mat))
        self.uvs.append(uv)

    def add_poly(self, pts, mat):
        if len(pts) < 3:
            return
        base = len(self.verts)
        self.verts.extend(pts)
        self.faces.append(tuple(range(base, base + len(pts))))
        self.mat_idx.append(self._mi(mat))
        self.uvs.append([(0.0, 0.0)] * len(pts))

    def add_box(self, x0, x1, y0, y1, z0, z1, mat):
        if x1 <= x0 + 1e-6 or y1 <= y0 + 1e-6 or z1 <= z0 + 1e-6:
            return
        b = len(self.verts)
        self.verts.extend([
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ])
        mi = self._mi(mat)
        uv = ((0, 0), (1, 0), (1, 1), (0, 1))
        for f in (
            (b + 0, b + 3, b + 2, b + 1),  # -Z
            (b + 4, b + 5, b + 6, b + 7),  # +Z
            (b + 0, b + 1, b + 5, b + 4),  # -Y
            (b + 2, b + 3, b + 7, b + 6),  # +Y
            (b + 3, b + 0, b + 4, b + 7),  # -X
            (b + 1, b + 2, b + 6, b + 5),  # +X
        ):
            self.faces.append(f)
            self.mat_idx.append(mi)
            self.uvs.append(uv)

    def add_cyl(self, cx, cy, r, z0, z1, mat, segs=12, axis="z"):
        if axis == "z":
            ring0, ring1 = [], []
            for k in range(segs):
                a = 2.0 * math.pi * k / segs
                ring0.append((cx + r * math.cos(a), cy + r * math.sin(a), z0))
                ring1.append((cx + r * math.cos(a), cy + r * math.sin(a), z1))
            for k in range(segs):
                kn = (k + 1) % segs
                self.add_quad(ring0[k], ring0[kn], ring1[kn], ring1[k], mat)
            self.add_poly(list(reversed(ring0)), mat)
            self.add_poly(ring1, mat)
        elif axis == "x":
            # cx=x0, cy=x1, r=radius, z0=cy_center, z1=cz_center
            x0, x1, yc, zc = cx, cy, z0, z1
            ring0, ring1 = [], []
            for k in range(segs):
                a = 2.0 * math.pi * k / segs
                dy, dz = r * math.cos(a), r * math.sin(a)
                ring0.append((x0, yc + dy, zc + dz))
                ring1.append((x1, yc + dy, zc + dz))
            for k in range(segs):
                kn = (k + 1) % segs
                self.add_quad(ring0[k], ring1[k], ring1[kn], ring0[kn], mat)
            self.add_poly(list(reversed(ring0)), mat)
            self.add_poly(ring1, mat)
        elif axis == "y":
            # cx=xc, cy=y0, r=radius, z0=y1, z1=zc
            xc, y0, y1, zc = cx, cy, z0, z1
            ring0, ring1 = [], []
            for k in range(segs):
                a = 2.0 * math.pi * k / segs
                dx, dz = r * math.cos(a), r * math.sin(a)
                ring0.append((xc + dx, y0, zc + dz))
                ring1.append((xc + dx, y1, zc + dz))
            for k in range(segs):
                kn = (k + 1) % segs
                self.add_quad(ring0[k], ring0[kn], ring1[kn], ring1[k], mat)
            self.add_poly(ring0, mat)
            self.add_poly(list(reversed(ring1)), mat)

    def add_lathe(self, cx, cy, profile, mat, segs=12):
        """profile = list of (z, radius) from bottom to top."""
        rings = []
        for z, r in profile:
            if r <= 1e-5:
                rings.append([(cx, cy, z)] * segs)
            else:
                rings.append([(cx + r * math.cos(2 * math.pi * k / segs), cy + r * math.sin(2 * math.pi * k / segs), z) for k in range(segs)])
        for i in range(len(rings) - 1):
            r0, r1 = rings[i], rings[i + 1]
            for k in range(segs):
                kn = (k + 1) % segs
                self.add_quad(r0[k], r0[kn], r1[kn], r1[k], mat)
        if profile[0][1] > 1e-4:
            self.add_poly(list(reversed(rings[0])), mat)
        if profile[-1][1] > 1e-4:
            self.add_poly(rings[-1], mat)

    def to_object(self, mat_dict, col, parent=None):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts, [], self.faces)
        uv_layer = mesh.uv_layers.new(name="UVMap")
        ordered_mats = [None] * len(self._mats)
        for mname, idx in self._mats.items():
            ordered_mats[idx] = mname
        for mname in ordered_mats:
            mesh.materials.append(mat_dict[mname])
        for fi, poly in enumerate(mesh.polygons):
            poly.material_index = self.mat_idx[fi]
            uvs = self.uvs[fi]
            for li, loop_idx in enumerate(poly.loop_indices):
                uv_layer.data[loop_idx].uv = uvs[li] if li < len(uvs) else (0.0, 0.0)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        col.objects.link(obj)
        if parent is not None:
            obj.parent = parent
        return obj


def add_wall_with_openings(mb, axis, pos, thick, s0, s1, z0, z1, openings, mat):
    """Build seamless non-overlapping wall segments around rectangular openings [(oa, ob, za, zb), ...]."""
    openings = sorted(openings, key=lambda o: o[0])
    cur = s0
    for oa, ob, za, zb in openings:
        oa, ob = max(oa, s0), min(ob, s1)
        if oa > cur + 1e-4:
            _wall_box(mb, axis, pos, thick, cur, oa, z0, z1, mat)
        if za > z0 + 1e-4:
            _wall_box(mb, axis, pos, thick, oa, ob, z0, za, mat)
        if zb < z1 - 1e-4:
            _wall_box(mb, axis, pos, thick, oa, ob, zb, z1, mat)
        cur = max(cur, ob)
    if cur < s1 - 1e-4:
        _wall_box(mb, axis, pos, thick, cur, s1, z0, z1, mat)


def _wall_box(mb, axis, pos, thick, sa, sb, za, zb, mat):
    if axis == "x":
        mb.add_box(pos, pos + thick, sa, sb, za, zb, mat)
    else:
        mb.add_box(sa, sb, pos, pos + thick, za, zb, mat)


def add_framed_art(mb, facing, wall_coord, center_s, center_z, width, height, tex_mat, frame_mat="HARR_DarkWalnut", depth=0.025):
    """Mount upright non-mirrored framed signage/artwork cleanly proud of wall (0 SAT!)."""
    hw, hh = width * 0.5, height * 0.5
    ft = 0.032
    if facing == "+x":
        x0, x1, xf = wall_coord + 0.008, wall_coord + 0.008 + depth, wall_coord + 0.008 + depth + 0.002
        mb.add_box(x0, x1, center_s - hw - ft, center_s - hw, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(x0, x1, center_s + hw, center_s + hw + ft, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(x0, x1, center_s - hw, center_s + hw, center_z - hh - ft, center_z - hh, frame_mat)
        mb.add_box(x0, x1, center_s - hw, center_s + hw, center_z + hh, center_z + hh + ft, frame_mat)
        mb.add_box(x0, x1 - 0.012, center_s - hw, center_s + hw, center_z - hh, center_z + hh, frame_mat)
        mb.add_quad((xf, center_s - hw, center_z - hh), (xf, center_s + hw, center_z - hh),
                    (xf, center_s + hw, center_z + hh), (xf, center_s - hw, center_z + hh), tex_mat)
    elif facing == "-x":
        x1, x0, xf = wall_coord - 0.008, wall_coord - 0.008 - depth, wall_coord - 0.008 - depth - 0.002
        mb.add_box(x0, x1, center_s - hw - ft, center_s - hw, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(x0, x1, center_s + hw, center_s + hw + ft, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(x0, x1, center_s - hw, center_s + hw, center_z - hh - ft, center_z - hh, frame_mat)
        mb.add_box(x0, x1, center_s - hw, center_s + hw, center_z + hh, center_z + hh + ft, frame_mat)
        mb.add_box(x0 + 0.012, x1, center_s - hw, center_s + hw, center_z - hh, center_z + hh, frame_mat)
        mb.add_quad((xf, center_s + hw, center_z - hh), (xf, center_s - hw, center_z - hh),
                    (xf, center_s - hw, center_z + hh), (xf, center_s + hw, center_z + hh), tex_mat)
    elif facing == "+y":
        y0, y1, yf = wall_coord + 0.008, wall_coord + 0.008 + depth, wall_coord + 0.008 + depth + 0.002
        mb.add_box(center_s - hw - ft, center_s - hw, y0, y1, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(center_s + hw, center_s + hw + ft, y0, y1, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(center_s - hw, center_s + hw, y0, y1, center_z - hh - ft, center_z - hh, frame_mat)
        mb.add_box(center_s - hw, center_s + hw, y0, y1, center_z + hh, center_z + hh + ft, frame_mat)
        mb.add_box(center_s - hw, center_s + hw, y0, y1 - 0.012, center_z - hh, center_z + hh, frame_mat)
        mb.add_quad((center_s + hw, yf, center_z - hh), (center_s - hw, yf, center_z - hh),
                    (center_s - hw, yf, center_z + hh), (center_s + hw, yf, center_z + hh), tex_mat)
    elif facing == "-y":
        y1, y0, yf = wall_coord - 0.008, wall_coord - 0.008 - depth, wall_coord - 0.008 - depth - 0.002
        mb.add_box(center_s - hw - ft, center_s - hw, y0, y1, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(center_s + hw, center_s + hw + ft, y0, y1, center_z - hh - ft, center_z + hh + ft, frame_mat)
        mb.add_box(center_s - hw, center_s + hw, y0, y1, center_z - hh - ft, center_z - hh, frame_mat)
        mb.add_box(center_s - hw, center_s + hw, y0, y1, center_z + hh, center_z + hh + ft, frame_mat)
        mb.add_box(center_s - hw, center_s + hw, y0 + 0.012, y1, center_z - hh, center_z + hh, frame_mat)
        mb.add_quad((center_s - hw, yf, center_z - hh), (center_s + hw, yf, center_z - hh),
                    (center_s + hw, yf, center_z + hh), (center_s - hw, yf, center_z + hh), tex_mat)


def add_cased_door(mb, axis, pos, thick, sa, sb, z0, zh, closed=True, mat_trim="HARR_OakWood", mat_leaf="HARR_DarkWalnut"):
    """Add crisp wood-cased doorway architrave + optional closed paneled door w/ brass kickplate & chrome lever."""
    t_j = 0.05
    if axis == "x":
        mb.add_box(pos - 0.015, pos + thick + 0.015, sa, sa + t_j, z0, zh, mat_trim)
        mb.add_box(pos - 0.015, pos + thick + 0.015, sb - t_j, sb, z0, zh, mat_trim)
        mb.add_box(pos - 0.015, pos + thick + 0.015, sa + t_j, sb - t_j, zh - t_j, zh, mat_trim)
        if closed:
            xc = pos + thick * 0.5
            mb.add_box(xc - 0.02, xc + 0.02, sa + t_j + 0.008, sb - t_j - 0.008, z0 + 0.008, zh - t_j - 0.008, mat_leaf)
            mb.add_box(xc - 0.028, xc - 0.02, sa + t_j + 0.02, sb - t_j - 0.02, z0 + 0.016, z0 + 0.22, "HARR_Brass")
            mb.add_box(xc + 0.02, xc + 0.028, sa + t_j + 0.02, sb - t_j - 0.02, z0 + 0.016, z0 + 0.22, "HARR_Brass")
            mb.add_box(xc - 0.055, xc - 0.02, sb - 0.17, sb - 0.12, z0 + 0.96, z0 + 1.00, "HARR_Chrome")
            mb.add_box(xc + 0.02, xc + 0.055, sb - 0.17, sb - 0.12, z0 + 0.96, z0 + 1.00, "HARR_Chrome")
    else:
        mb.add_box(sa, sa + t_j, pos - 0.015, pos + thick + 0.015, z0, zh, mat_trim)
        mb.add_box(sb - t_j, sb, pos - 0.015, pos + thick + 0.015, z0, zh, mat_trim)
        mb.add_box(sa + t_j, sb - t_j, pos - 0.015, pos + thick + 0.015, zh - t_j, zh, mat_trim)
        if closed:
            yc = pos + thick * 0.5
            mb.add_box(sa + t_j + 0.008, sb - t_j - 0.008, yc - 0.02, yc + 0.02, z0 + 0.008, zh - t_j - 0.008, mat_leaf)
            mb.add_box(sa + t_j + 0.02, sb - t_j - 0.02, yc - 0.028, yc - 0.02, z0 + 0.016, z0 + 0.22, "HARR_Brass")
            mb.add_box(sa + t_j + 0.02, sb - t_j - 0.02, yc + 0.02, yc + 0.028, z0 + 0.016, z0 + 0.22, "HARR_Brass")
            mb.add_box(sb - 0.17, sb - 0.12, yc - 0.055, yc - 0.02, z0 + 0.96, z0 + 1.00, "HARR_Chrome")
            mb.add_box(sb - 0.17, sb - 0.12, yc + 0.02, yc + 0.055, z0 + 0.96, z0 + 1.00, "HARR_Chrome")


def add_sculpted_toilet(mb, cx, cy, z0, facing="+x"):
    """Multi-part sculpted porcelain toilet (pedestal base, contoured bowl, rim, rear tank, lid & flush lever)."""
    dx, dy = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}[facing]
    px, py = -dy, dx  # perpendicular
    # Tapered pedestal & contoured oval bowl
    bx, by = cx + dx * 0.28, cy + dy * 0.28
    mb.add_lathe(bx, by, [(z0, 0.11), (z0 + 0.18, 0.095), (z0 + 0.34, 0.175), (z0 + 0.40, 0.185)], "HARR_Porcelain", segs=12)
    mb.add_lathe(bx, by, [(z0 + 0.40, 0.19), (z0 + 0.43, 0.18)], "HARR_WhiteGloss", segs=12)
    # Rear ceramic tank + beveled lid + chrome flush handle
    tx, ty = cx + dx * 0.09, cy + dy * 0.09
    hx, hy = (0.09, 0.21) if abs(dx) > 0.5 else (0.21, 0.09)
    mb.add_box(tx - hx, tx + hx, ty - hy, ty + hy, z0 + 0.36, z0 + 0.78, "HARR_Porcelain")
    mb.add_box(tx - hx - 0.01, tx + hx + 0.01, ty - hy - 0.01, ty + hy + 0.01, z0 + 0.78, z0 + 0.82, "HARR_WhiteGloss")
    # Chrome flush lever on tank front-side
    lx, ly = tx + dx * (hx + 0.015) + px * 0.14, ty + dy * (hy + 0.015) + py * 0.14
    mb.add_box(lx - 0.012, lx + 0.012, ly - 0.012, ly + 0.012, z0 + 0.70, z0 + 0.73, "HARR_Chrome")


def add_gooseneck_faucet(mb, cx, cy, z_top, facing="+x"):
    """Curved chrome gooseneck faucet + sculpted oval porcelain basin rim (0 SAT!)."""
    dx, dy = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}[facing]
    mb.add_lathe(cx, cy, [(z_top, 0.20), (z_top + 0.025, 0.21)], "HARR_Porcelain", segs=14)
    # Vertical chrome riser strictly behind basin rim (0.245m -> 0 SAT!)
    fx, fy = cx - dx * 0.245, cy - dy * 0.245
    mb.add_cyl(fx, fy, 0.016, z_top, z_top + 0.16, "HARR_Chrome", segs=8)
    # Curved spout arching forward ON TOP of riser
    if abs(dx) > 0.5:
        x0, x1 = (fx - 0.012, fx + dx * 0.16) if dx > 0 else (fx + dx * 0.16, fx + 0.012)
        mb.add_box(x0, x1, fy - 0.012, fy + 0.012, z_top + 0.16, z_top + 0.185, "HARR_Chrome")
    else:
        y0, y1 = (fy - 0.012, fy + dy * 0.16) if dy > 0 else (fy + dy * 0.16, fy + 0.012)
        mb.add_box(fx - 0.012, fx + 0.012, y0, y1, z_top + 0.16, z_top + 0.185, "HARR_Chrome")
    mb.add_cyl(fx + dx * 0.145, fy + dy * 0.145, 0.012, z_top + 0.11, z_top + 0.16, "HARR_Chrome", segs=8)


def add_curved_chair(mb, cx, cy, z0, facing="+y", seat_mat="HARR_ChairBlue"):
    """Ergonomic chair with 4 grounded legs, contoured upholstered seat & smooth 6-segment curved backrest shell!"""
    ang = {"+y": 0.0, "-y": math.pi, "+x": -math.pi * 0.5, "-x": math.pi * 0.5}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(lx, ly, lz):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z0 + lz)
    # 4 slim grounded steel legs + seat pan
    for lx in (-0.20, 0.20):
        for ly in (-0.20, 0.20):
            p = pt(lx, ly, 0.0)
            mb.add_cyl(p[0], p[1], 0.016, z0, z0 + 0.44, "HARR_DarkSteel", segs=6)
    mb.add_box(cx - 0.22, cx + 0.22, cy - 0.22, cy + 0.22, z0 + 0.44, z0 + 0.49, seat_mat)
    # Two slim steel backrest posts
    for lx in (-0.15, 0.15):
        p = pt(lx, -0.20, 0.0)
        mb.add_cyl(p[0], p[1], 0.014, z0 + 0.49, z0 + 0.72, "HARR_DarkSteel", segs=6)
    # Smooth 6-segment curved ergonomic backrest shell
    segs = 6
    r_arc = 0.34
    for k in range(segs):
        a0 = -0.68 + 1.36 * (k / segs)
        a1 = -0.68 + 1.36 * ((k + 1) / segs)
        x0, y0 = r_arc * math.sin(a0), -0.22 + r_arc * (1.0 - math.cos(a0)) * 0.38
        x1, y1 = r_arc * math.sin(a1), -0.22 + r_arc * (1.0 - math.cos(a1)) * 0.38
        t = 0.025
        # Front & back & top & bottom faces of curved shell segment
        mb.add_quad(pt(x0, y0, 0.62), pt(x1, y1, 0.62), pt(x1, y1, 0.87), pt(x0, y0, 0.87), seat_mat)
        mb.add_quad(pt(x1, y1 - t, 0.62), pt(x0, y0 - t, 0.62), pt(x0, y0 - t, 0.87), pt(x1, y1 - t, 0.87), seat_mat)
        mb.add_quad(pt(x0, y0, 0.87), pt(x1, y1, 0.87), pt(x1, y1 - t, 0.87), pt(x0, y0 - t, 0.87), seat_mat)
        mb.add_quad(pt(x1, y1, 0.62), pt(x0, y0, 0.62), pt(x0, y0 - t, 0.62), pt(x1, y1 - t, 0.62), seat_mat)


def add_open_laptop(mb, cx, cy, z_top, facing="+y"):
    """Open angled laptop with silver chassis and glowing CAD/code screen."""
    ang = {"+y": 0.0, "-y": math.pi, "+x": -math.pi * 0.5, "-x": math.pi * 0.5}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(lx, ly, lz):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z_top + lz)
    # Base deck
    if abs(ca) > 0.5:
        mb.add_box(cx - 0.17, cx + 0.17, cy - 0.12, cy + 0.12, z_top, z_top + 0.014, "HARR_AlumFrame")
    else:
        mb.add_box(cx - 0.12, cx + 0.12, cy - 0.17, cy + 0.17, z_top, z_top + 0.014, "HARR_AlumFrame")
    # Angled screen back + glowing front
    mb.add_quad(pt(-0.16, -0.11, 0.014), pt(0.16, -0.11, 0.014), pt(0.16, -0.16, 0.22), pt(-0.16, -0.16, 0.22), "HARR_DarkSteel")
    mb.add_quad(pt(-0.15, -0.105, 0.022), pt(0.15, -0.105, 0.022), pt(0.15, -0.152, 0.21), pt(-0.15, -0.152, 0.21), "HARR_Tex_CAD")


def add_porthole_washer(mb, cx, cy, z0, facing="+x", stacked=False):
    """Commercial front-load circular-porthole washer (or stacked double dryer) with chrome ring & dark drum."""
    dx, dy = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}[facing]
    w, d = 0.68, 0.68
    h = 1.92 if stacked else 0.96
    mb.add_box(cx - w * 0.5, cx + w * 0.5, cy - d * 0.5, cy + d * 0.5, z0, z0 + h, "HARR_WhiteAppliance")
    zs = [z0 + 0.48, z0 + 1.40] if stacked else [z0 + 0.48]
    for zp in zs:
        if abs(dx) > 0.5:
            x0, x1 = (cx + d * 0.5, cx + d * 0.5 + 0.032) if dx > 0 else (cx - d * 0.5 - 0.032, cx - d * 0.5)
            mb.add_cyl(x0, x1, 0.21, cy, zp, "HARR_Chrome", segs=16, axis="x")
            x2, x3 = (x1, x1 + 0.014) if dx > 0 else (x0 - 0.014, x0)
            mb.add_cyl(x2, x3, 0.16, cy, zp, "HARR_DarkGlass", segs=16, axis="x")
            xc0, xc1 = (cx + d * 0.5, cx + d * 0.5 + 0.022) if dx > 0 else (cx - d * 0.5 - 0.022, cx - d * 0.5)
            mb.add_box(xc0, xc1, cy - 0.30, cy + 0.30, zp + 0.30, zp + 0.42, "HARR_DarkSteel")
        else:
            y0, y1 = (cy + d * 0.5, cy + d * 0.5 + 0.032) if dy > 0 else (cy - d * 0.5 - 0.032, cy - d * 0.5)
            mb.add_cyl(cx, y0, 0.21, y1, zp, "HARR_Chrome", segs=16, axis="y")
            y2, y3 = (y1, y1 + 0.014) if dy > 0 else (y0 - 0.014, y0)
            mb.add_cyl(cx, y2, 0.16, y3, zp, "HARR_DarkGlass", segs=16, axis="y")
            yc0, yc1 = (cy + d * 0.5, cy + d * 0.5 + 0.022) if dy > 0 else (cy - d * 0.5 - 0.022, cy - d * 0.5)
            mb.add_box(cx - 0.30, cx + 0.30, yc0, yc1, zp + 0.30, zp + 0.42, "HARR_DarkSteel")


def add_beveled_box(mb, x0, x1, y0, y1, z0, z1, b, mat):
    """Chamfered 3D beveled cushion/armrest/pillow block (26 clean outward faces, zero harsh 90° LEGO edges!)."""
    b = min(b, (x1 - x0) * 0.35, (y1 - y0) * 0.35, (z1 - z0) * 0.35)
    if b < 1e-4:
        mb.add_box(x0, x1, y0, y1, z0, z1, mat)
        return
    # Build 3-tier vertical profile: bottom inset [z0], middle full [z0+b..z1-b], top inset [z1]
    xa, xb, ya, yb = x0 + b, x1 - b, y0 + b, y1 - b
    za, zb = z0 + b, z1 - b
    # Bottom & top flat caps
    mb.add_quad((xa, ya, z0), (xa, yb, z0), (xb, yb, z0), (xb, ya, z0), mat)
    mb.add_quad((xa, ya, z1), (xb, ya, z1), (xb, yb, z1), (xa, yb, z1), mat)
    # 4 vertical side faces (inset by b along edges)
    mb.add_quad((xa, y0, za), (xb, y0, za), (xb, y0, zb), (xa, y0, zb), mat)  # -Y
    mb.add_quad((xb, y1, za), (xa, y1, za), (xa, y1, zb), (xb, y1, zb), mat)  # +Y
    mb.add_quad((x0, yb, za), (x0, ya, za), (x0, ya, zb), (x0, yb, zb), mat)  # -X
    mb.add_quad((x1, ya, za), (x1, yb, za), (x1, yb, zb), (x1, ya, zb), mat)  # +X
    # 4 vertical corner bevel strips
    mb.add_quad((x0, ya, za), (xa, y0, za), (xa, y0, zb), (x0, ya, zb), mat)
    mb.add_quad((xb, y0, za), (x1, ya, za), (x1, ya, zb), (xb, y0, zb), mat)
    mb.add_quad((x1, yb, za), (xb, y1, za), (xb, y1, zb), (x1, yb, zb), mat)
    mb.add_quad((xa, y1, za), (x0, yb, za), (x0, yb, zb), (xa, y1, zb), mat)
    # 4 top bevel edges + 4 bottom bevel edges
    for (p0, p1, q0, q1) in [
        ((xa, y0, zb), (xb, y0, zb), (xa, ya, z1), (xb, ya, z1)),
        ((xb, y1, zb), (xa, y1, zb), (xb, yb, z1), (xa, yb, z1)),
        ((x0, yb, zb), (x0, ya, zb), (xa, yb, z1), (xa, ya, z1)),
        ((x1, ya, zb), (x1, yb, zb), (xb, ya, z1), (xb, yb, z1)),
        ((xb, y0, za), (xa, y0, za), (xb, ya, z0), (xa, ya, z0)),
        ((xa, y1, za), (xb, y1, za), (xa, yb, z0), (xb, yb, z0)),
        ((x0, ya, za), (x0, yb, za), (xa, ya, z0), (xa, yb, z0)),
        ((x1, yb, za), (x1, ya, za), (xb, yb, z0), (xb, ya, z0)),
    ]:
        mb.add_quad(p0, p1, q1, q0, mat)
    # 8 corner triangles sealing top & bottom chamfer vertices
    for tri in [
        ((x0, ya, zb), (xa, y0, zb), (xa, ya, z1)),
        ((xb, y0, zb), (x1, ya, zb), (xb, ya, z1)),
        ((x1, yb, zb), (xb, y1, zb), (xb, yb, z1)),
        ((xa, y1, zb), (x0, yb, zb), (xa, yb, z1)),
        ((xa, y0, za), (x0, ya, za), (xa, ya, z0)),
        ((x1, ya, za), (xb, y0, za), (xb, ya, z0)),
        ((xb, y1, za), (x1, yb, za), (xb, yb, z0)),
        ((x0, yb, za), (xa, y1, za), (xa, yb, z0)),
    ]:
        mb.add_poly(tri, mat)


def add_organic_tree(mb, cx, cy, z0, height=7.5, crown_r=3.0, seed=1):
    """Balanced lush deciduous campus tree with tapered trunk, 6 symmetric boughs, 18 twigs & 960 pure multi-scale leaf cards (zero faceted blobs!)."""
    z_split = z0 + height * 0.42
    mb.add_lathe(cx, cy, [(z0, 0.27), (z0 + 1.2, 0.21), (z_split, 0.15), (z0 + height * 0.68, 0.07)], "HARR_Bark", segs=10)
    # 6 symmetrically balanced upward-spreading primary limbs + 18 fine secondary twigs
    for k in range(6):
        a = seed * 0.6 + k * (math.pi / 3.0)
        z_b = z_split + 0.10 * (k % 3)
        bx0, by0 = cx + math.cos(a) * 0.13, cy + math.sin(a) * 0.13
        bx1, by1 = cx + math.cos(a) * crown_r * 0.52, cy + math.sin(a) * crown_r * 0.52
        bz1 = z_b + height * 0.25
        pa = (-math.sin(a) * 0.045, math.cos(a) * 0.045)
        for sgn_p in (-1, 1):
            mb.add_quad((bx0 - pa[0], by0 - pa[1], z_b + sgn_p * 0.035), (bx0 + pa[0], by0 + pa[1], z_b + sgn_p * 0.035),
                        (bx1 + pa[0] * 0.55, by1 + pa[1] * 0.55, bz1 + sgn_p * 0.025), (bx1 - pa[0] * 0.55, by1 - pa[1] * 0.55, bz1 + sgn_p * 0.025), "HARR_Bark")
        for tw in (-1, 0, 1):
            at = a + tw * 0.42
            tx0, ty0, tz0 = 0.35 * bx0 + 0.65 * bx1, 0.35 * by0 + 0.65 * by1, 0.35 * z_b + 0.65 * bz1
            tx1, ty1, tz1 = tx0 + math.cos(at) * crown_r * 0.34, ty0 + math.sin(at) * crown_r * 0.34, tz0 + crown_r * (0.28 - 0.08 * abs(tw))
            pt = (-math.sin(at) * 0.022, math.cos(at) * 0.022)
            mb.add_quad((tx0 - pt[0], ty0 - pt[1], tz0), (tx0 + pt[0], ty0 + pt[1], tz0),
                        (tx1 + pt[0] * 0.5, ty1 + pt[1] * 0.5, tz1), (tx1 - pt[0] * 0.5, ty1 - pt[1] * 0.5, tz1), "HARR_Bark")
    # 7 balanced organic canopy lobes populated EXCLUSIVELY by 960 layered multi-scale leaf cards (zero faceted lathe domes!)
    cz_base = z0 + height * 0.70
    lobes = [(0.0, 0.0, 0.34 * crown_r, 0.58 * crown_r)]
    for k in range(6):
        a = seed * 0.6 + k * (math.pi / 3.0)
        r_off = crown_r * (0.44 + 0.05 * (k % 2))
        z_off = crown_r * (0.08 if k % 2 == 0 else -0.14)
        lobes.append((r_off * math.cos(a), r_off * math.sin(a), z_off, crown_r * 0.48))
    # Inner shaded volume leaves (360) + dense sunlit outer canopy leaves (600)
    for i in range(960):
        dx, dy, dz, lr = lobes[i % len(lobes)]
        is_inner = (i < 360)
        u = ((i * 0.6180339 + seed * 0.19) % 1.0)
        theta = i * 2.399963 + seed * 1.37
        phi = math.acos(1.0 - (1.88 if is_inner else 1.78) * u)
        if is_inner:
            rr = lr * (0.22 + 0.60 * ((i * 0.381966 + seed * 0.11) % 1.0))
            sz = 0.28 + 0.10 * (i % 3)
            m = "HARR_FoliageDark" if (i % 4 != 0) else "HARR_FoliageMid"
        else:
            rr = lr * (0.72 + 0.36 * ((i * 0.754877 + seed * 0.29) % 1.0))
            sz = 0.19 + 0.08 * (i % 3)
            m = "HARR_FoliageMid" if (i % 3 == 0) else ("HARR_FoliageLight" if (i % 3 == 1) else "HARR_FoliageDark")
        lx = cx + dx + rr * math.sin(phi) * math.cos(theta)
        ly = cy + dy + rr * math.sin(phi) * math.sin(theta)
        lz = cz_base + dz + rr * 0.74 * math.cos(phi)
        ca, sa = math.cos(theta + i * 0.71), math.sin(theta + i * 0.71)
        tilt = 0.11 + 0.05 * ((i % 5) - 2) / 2.0
        mb.add_quad((lx - sz * ca, ly - sz * sa, lz - tilt), (lx + sz * sa, ly - sz * ca, lz + tilt * 0.85),
                    (lx + sz * ca, ly + sz * sa, lz + tilt), (lx - sz * sa, ly + sz * ca, lz - tilt * 0.85), m)


def add_hedge_row(mb, x0, x1, y0, y1, z0, h=0.95, seed=1):
    """Lush continuous evergreen boxwood border built purely from 150 layered multi-scale leaf sprigs per mound (zero faceted domes!)."""
    dx, dy = max(0.3, x1 - x0), max(0.3, y1 - y0)
    span = max(dx, dy)
    n_shrubs = max(3, int(round(span / 0.88)))
    rad = min(0.56, min(dx, dy) * 0.52)
    for si in range(n_shrubs):
        frac = (si + 0.5) / n_shrubs
        sx = (x0 + frac * dx) if dx >= dy else (0.5 * (x0 + x1))
        sy = (0.5 * (y0 + y1)) if dx >= dy else (y0 + frac * dy)
        hr = h * (0.92 + 0.12 * ((si + seed) % 3) / 2.0)
        for i in range(150):
            is_inner = (i < 55)
            u = ((i * 0.6180339 + si * 0.23 + seed * 0.17) % 1.0)
            theta = i * 2.399963 + si * 1.93 + seed
            phi = math.acos(1.0 - 1.02 * u)
            if is_inner:
                rr = rad * (0.18 + 0.58 * ((i * 0.381966 + si * 0.13) % 1.0))
                sz = 0.13 + 0.04 * (i % 3)
                m = "HARR_FoliageDark"
            else:
                rr = rad * (0.66 + 0.40 * ((i * 0.754877 + si * 0.31) % 1.0))
                sz = 0.09 + 0.04 * (i % 3)
                m = "HARR_FoliageMid" if (i % 3 == 0) else ("HARR_FoliageLight" if (i % 7 == 0) else "HARR_FoliageDark")
            lx = sx + rr * math.sin(phi) * math.cos(theta)
            ly = sy + rr * math.sin(phi) * math.sin(theta)
            lz = z0 + 0.08 + (hr - 0.06) * (0.20 + 0.80 * math.cos(phi * 0.88)) * (0.65 + 0.35 * (not is_inner))
            ca, sa = math.cos(theta + i * 0.63), math.sin(theta + i * 0.63)
            mb.add_quad((lx - sz * ca, ly - sz * sa, lz - 0.05), (lx + sz * sa, ly - sz * ca, lz + 0.055),
                        (lx + sz * ca, ly + sz * sa, lz + 0.05), (lx - sz * sa, ly + sz * ca, lz - 0.055), m)


def build_materials():
    """Create complete procedural + packed-RGBA PBR shader library for Benjamin Harrison Hall."""
    mats = {}

    def pbr(name, color, rough=0.65, metal=0.0, spec=0.5, emit=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec
        if emit > 0.0 and "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emit
        mats[name] = m
        return m

    # 1. Variegated Purdue Russet-Red Brick (horizontal running bond on ALL vertical walls via X+Y, Z!)
    m_brk = bpy.data.materials.new("HARR_Brick")
    m_brk.use_nodes = True
    nt = m_brk.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    brk = nt.nodes.new("ShaderNodeTexBrick")
    brk.offset = 0.5
    brk.inputs["Color1"].default_value = (0.235, 0.068, 0.044, 1.0)  # rich warm Purdue russet-red brick (photo-matched!)
    brk.inputs["Color2"].default_value = (0.120, 0.044, 0.032, 1.0)  # clinker charcoal-russet variation
    brk.inputs["Mortar"].default_value = (0.50, 0.47, 0.43, 1.0)
    brk.inputs["Scale"].default_value = 3.2
    brk.inputs["Mortar Size"].default_value = 0.018
    brk.inputs["Brick Width"].default_value = 0.66
    brk.inputs["Row Height"].default_value = 0.22
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    nt.links.new(comb.outputs["Vector"], brk.inputs["Vector"])
    nt.links.new(brk.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brk.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    bsdf.inputs["Roughness"].default_value = 0.84
    mats["HARR_Brick"] = m_brk

    # 2. Indiana Bedford Limestone Ashlar (subtle coursed block tone + fine roughness)
    m_lst = bpy.data.materials.new("HARR_Limestone")
    m_lst.use_nodes = True
    nt = m_lst.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add_xy = nt.nodes.new("ShaderNodeMath")
    add_xy.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    ash = nt.nodes.new("ShaderNodeTexBrick")
    ash.offset = 0.5
    ash.inputs["Color1"].default_value = (0.76, 0.72, 0.64, 1.0)
    ash.inputs["Color2"].default_value = (0.70, 0.66, 0.58, 1.0)
    ash.inputs["Mortar"].default_value = (0.52, 0.49, 0.44, 1.0)
    ash.inputs["Scale"].default_value = 0.55
    ash.inputs["Mortar Size"].default_value = 0.008
    ash.inputs["Brick Width"].default_value = 1.4
    ash.inputs["Row Height"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add_xy.inputs[0])
    nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
    nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
    nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    nt.links.new(comb.outputs["Vector"], ash.inputs["Vector"])
    nt.links.new(ash.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.72
    mats["HARR_Limestone"] = m_lst

    # 3. Clear single-sheet Backfacing glazing (crisp exterior reflection, 100% transparent from interior!)
    m_gl = bpy.data.materials.new("HARR_ClearGlass")
    m_gl.use_nodes = True
    nt = m_gl.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    gl_bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    gl_bsdf.inputs["Base Color"].default_value = (0.68, 0.78, 0.86, 1.0)
    gl_bsdf.inputs["Roughness"].default_value = 0.06
    gl_bsdf.inputs["Alpha"].default_value = 0.28
    nt.links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
    nt.links.new(gl_bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    mats["HARR_ClearGlass"] = m_gl

    # 4. Frosted Privacy Glazing (restroom exterior windows)
    pbr("HARR_FrostedGlass", (0.78, 0.84, 0.88), rough=0.42, spec=0.45)

    # 5. Subway Wall Tile & Floor Ceramic Tile (procedural crisp tile grids!)
    for tname, c1, c2, mort, sc, bw, rh, is_floor in [
        ("HARR_TileWall",  (0.92, 0.93, 0.92), (0.88, 0.89, 0.88), (0.62, 0.64, 0.66), 4.8, 0.52, 0.24, False),
        ("HARR_TileFloor", (0.82, 0.81, 0.78), (0.78, 0.77, 0.74), (0.56, 0.56, 0.55), 2.6, 0.50, 0.50, True),
        ("HARR_CeilingACT",(0.91, 0.90, 0.88), (0.89, 0.88, 0.86), (0.66, 0.66, 0.66), 1.4, 1.20, 0.60, True),
    ]:
        mt = bpy.data.materials.new(tname)
        mt.use_nodes = True
        nt = mt.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        tb = nt.nodes.new("ShaderNodeTexBrick")
        tb.offset = 0.0 if (is_floor and tname != "HARR_TileWall") else 0.5
        tb.inputs["Color1"].default_value = (*c1, 1.0)
        tb.inputs["Color2"].default_value = (*c2, 1.0)
        tb.inputs["Mortar"].default_value = (*mort, 1.0)
        tb.inputs["Scale"].default_value = sc
        tb.inputs["Mortar Size"].default_value = 0.015
        tb.inputs["Brick Width"].default_value = bw
        tb.inputs["Row Height"].default_value = rh
        if is_floor:
            nt.links.new(tc.outputs["Object"], tb.inputs["Vector"])
        else:
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            add_xy = nt.nodes.new("ShaderNodeMath")
            add_xy.operation = "ADD"
            comb = nt.nodes.new("ShaderNodeCombineXYZ")
            nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
            nt.links.new(sep.outputs["X"], add_xy.inputs[0])
            nt.links.new(sep.outputs["Y"], add_xy.inputs[1])
            nt.links.new(add_xy.outputs["Value"], comb.inputs["X"])
            nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
            nt.links.new(comb.outputs["Vector"], tb.inputs["Vector"])
        nt.links.new(tb.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.25 if not is_floor else 0.35
        mats[tname] = mt

    # 6. Core architectural & interior PBR palette
    pbr("HARR_BlueSpandrel",   (0.32, 0.49, 0.62), rough=0.26, metal=0.12)   # iconic Harrison sky/slate-blue enamel!
    pbr("HARR_AlumFrame",      (0.76, 0.78, 0.80), rough=0.28, metal=0.82)
    pbr("HARR_DarkTealSteel",  (0.14, 0.24, 0.28), rough=0.38, metal=0.55)
    pbr("HARR_DarkSteel",      (0.14, 0.15, 0.17), rough=0.35, metal=0.78)
    pbr("HARR_Chrome",         (0.86, 0.88, 0.90), rough=0.12, metal=0.96)
    pbr("HARR_Stainless",      (0.74, 0.76, 0.78), rough=0.24, metal=0.88)
    pbr("HARR_Brass",          (0.78, 0.62, 0.26), rough=0.24, metal=0.88)
    pbr("HARR_Mirror",         (0.94, 0.96, 0.98), rough=0.03, metal=0.98)
    pbr("HARR_BreezeConcrete", (0.50, 0.46, 0.37), rough=0.82)
    pbr("HARR_SlotBlue",       (0.018, 0.075, 0.125), rough=0.30, metal=0.10)
    pbr("HARR_FlutedMetal",    (0.76, 0.79, 0.82), rough=0.36, metal=0.62)
    pbr("HARR_RoofEPDM",       (0.14, 0.15, 0.16), rough=0.88)
    pbr("HARR_RoofWhiteTPO",   (0.74, 0.75, 0.74), rough=0.76)
    pbr("HARR_Concrete",       (0.66, 0.64, 0.60), rough=0.84)
    pbr("HARR_LawnGrass",      (0.17, 0.28, 0.10), rough=0.92)
    pbr("HARR_Mulch",          (0.18, 0.12, 0.08), rough=0.95)
    pbr("HARR_Bark",           (0.22, 0.16, 0.11), rough=0.92)
    pbr("HARR_FoliageDark",    (0.08, 0.20, 0.07), rough=0.76)
    pbr("HARR_FoliageMid",     (0.13, 0.29, 0.09), rough=0.74)
    pbr("HARR_FoliageLight",   (0.22, 0.39, 0.13), rough=0.72)
    pbr("HARR_FireRed",        (0.68, 0.08, 0.08), rough=0.35)
    # Procedural Speckled Warm Terrazzo, Warm Wood-Plank Oak Floor & Commercial Carpet-Tile Weave (zero flat matte floors!)
    m_ter = bpy.data.materials.new("HARR_Terrazzo")
    m_ter.use_nodes = True
    nt = m_ter.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 34.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.56, 0.53, 0.48, 1.0)
    ramp.color_ramp.elements[1].position = 0.35
    ramp.color_ramp.elements[1].color = (0.79, 0.76, 0.70, 1.0)
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.24
    mats["HARR_Terrazzo"] = m_ter

    m_oakf = bpy.data.materials.new("HARR_OakFloor")
    m_oakf.use_nodes = True
    nt = m_oakf.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk_f = nt.nodes.new("ShaderNodeTexBrick")
    brk_f.offset = 0.5
    brk_f.inputs["Color1"].default_value = (0.52, 0.35, 0.19, 1.0)
    brk_f.inputs["Color2"].default_value = (0.44, 0.29, 0.15, 1.0)
    brk_f.inputs["Mortar"].default_value = (0.28, 0.18, 0.09, 1.0)
    brk_f.inputs["Scale"].default_value = 2.4
    brk_f.inputs["Mortar Size"].default_value = 0.008
    brk_f.inputs["Brick Width"].default_value = 1.65
    brk_f.inputs["Row Height"].default_value = 0.24
    nt.links.new(tc.outputs["Object"], brk_f.inputs["Vector"])
    nt.links.new(brk_f.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.36
    mats["HARR_OakFloor"] = m_oakf

    m_carp = bpy.data.materials.new("HARR_CarpetCorridor")
    m_carp.use_nodes = True
    nt = m_carp.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    brk_c = nt.nodes.new("ShaderNodeTexBrick")
    brk_c.offset = 0.0
    brk_c.inputs["Color1"].default_value = (0.26, 0.29, 0.35, 1.0)
    brk_c.inputs["Color2"].default_value = (0.22, 0.25, 0.31, 1.0)
    brk_c.inputs["Mortar"].default_value = (0.18, 0.20, 0.25, 1.0)
    brk_c.inputs["Scale"].default_value = 1.8
    brk_c.inputs["Mortar Size"].default_value = 0.010
    brk_c.inputs["Brick Width"].default_value = 0.60
    brk_c.inputs["Row Height"].default_value = 0.60
    nt.links.new(tc.outputs["Object"], brk_c.inputs["Vector"])
    nt.links.new(brk_c.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.88
    mats["HARR_CarpetCorridor"] = m_carp
    pbr("HARR_Drywall",        (0.88, 0.85, 0.80), rough=0.76)
    pbr("HARR_AccentGoldWall", (0.76, 0.64, 0.42), rough=0.62)
    pbr("HARR_OakWood",        (0.46, 0.30, 0.16), rough=0.44)
    pbr("HARR_DarkWalnut",     (0.24, 0.15, 0.09), rough=0.38)
    pbr("HARR_PianoGloss",     (0.03, 0.03, 0.035), rough=0.06, spec=0.8)
    pbr("HARR_Quartz",         (0.88, 0.87, 0.84), rough=0.22)
    pbr("HARR_Porcelain",      (0.95, 0.95, 0.94), rough=0.14)
    pbr("HARR_WhiteGloss",     (0.96, 0.96, 0.96), rough=0.12)
    pbr("HARR_WhiteAppliance", (0.91, 0.92, 0.93), rough=0.24)
    pbr("HARR_DarkGlass",      (0.05, 0.06, 0.08), rough=0.08, metal=0.2)
    pbr("HARR_SofaTan",        (0.48, 0.29, 0.18), rough=0.65)
    pbr("HARR_SofaSlate",      (0.24, 0.30, 0.38), rough=0.75)
    pbr("HARR_BoothCrimson",   (0.48, 0.12, 0.14), rough=0.62)
    pbr("HARR_ChairBlue",      (0.22, 0.34, 0.48), rough=0.68)
    pbr("HARR_BeddingNavy",    (0.14, 0.22, 0.38), rough=0.82)
    pbr("HARR_BeddingGold",    (0.72, 0.56, 0.24), rough=0.82)
    pbr("HARR_BeddingBurg",    (0.46, 0.14, 0.16), rough=0.82)
    pbr("HARR_PoolFelt",       (0.11, 0.44, 0.22), rough=0.84)
    pbr("HARR_PingPongBlue",   (0.10, 0.26, 0.52), rough=0.50)
    pbr("HARR_EmeraldShade",   (0.08, 0.52, 0.26), rough=0.22, emit=0.55)
    pbr("HARR_LampGlow",       (1.00, 0.97, 0.90), rough=0.20, emit=3.2)
    pbr("HARR_StallPanel",     (0.48, 0.46, 0.43), rough=0.45)

    # 7. Packed TrueType RGBA Image Textures
    tex_map = {
        "HARR_Tex_FrontDesk": ("tex_harr_front_desk.png", 0.35),
        "HARR_Tex_GrilleSign": ("tex_harr_grille_sign.png", 0.85),
        "HARR_Tex_GrilleMenu": ("tex_harr_grille_menu.png", 0.75),
        "HARR_Tex_Cavalier": ("tex_harr_cavalier_crest.png", 0.0),
        "HARR_Tex_TVSports": ("tex_harr_tv_sports.png", 0.95),
        "HARR_Tex_Whiteboard": ("tex_harr_whiteboard.png", 0.0),
        "HARR_Tex_CorkBoard": ("tex_harr_cork_board.png", 0.0),
        "HARR_Tex_Laundry": ("tex_harr_laundry_sign.png", 0.15),
        "HARR_Tex_DormPoster": ("tex_harr_dorm_poster.png", 0.0),
        "HARR_Tex_Rug": ("tex_harr_rug.png", 0.0),
        "HARR_Tex_CAD": ("tex_harr_cad_screen.png", 0.85),
        "HARR_Tex_Exit": ("tex_harr_exit_sign.png", 1.8),
        "HARR_Tex_RoomPlaque": ("tex_harr_room_plaque.png", 0.0),
        "HARR_Tex_Directory": ("tex_harr_directory.png", 0.2),
        "HARR_Tex_DormBoard": ("tex_harr_dorm_board.png", 0.0),
        "HARR_Tex_BoilerExpress": ("tex_harr_boilerexpress.png", 0.75),
    }
    for mname, (fname, emit) in tex_map.items():
        m = bpy.data.materials.new(mname)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        tex = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(str(TEX_DIR / fname))
        img.pack()
        tex.image = img
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.35
        if emit > 0.0:
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
            bsdf.inputs["Emission Strength"].default_value = emit
        mats[mname] = m

    return mats
