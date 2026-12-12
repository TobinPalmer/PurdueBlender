"""r03 furniture library for Rank 104 Alpha Tau Omega (massing_house_301840870_c45a5f4).

LF = local frame (origin u0,v0,z0 + quarter-turn rot) so every piece is authored once in local x/y and placed in any
orientation.  Local +y is the piece's FRONT (sitter / user side).  rot 0: +y->+v, 1: +y->-u, 2: +y->-v, 3: +y->+u.
All parts are interpenetrating solids with >= 8 mm offsets between parallel faces (0 SAT by construction).
Pieces: rolled-arm sofa + patterned wingback (INT-R2-2), ceiling fan with bowl light, twin bed / desk / wardrobe /
nightstand (INT-R2-5 two-bed suites), compliant ADA single-user restroom (INT-R2-5), wall paddles (INT-R2-1).
"""
from __future__ import annotations

import math

from ato_core import MeshBuilder

FACE_ROT = {"+v": 0, "-u": 1, "-v": 2, "+u": 3}


class LF:
    def __init__(self, mb: MeshBuilder, u0: float, v0: float, z0: float, rot: int | str = 0) -> None:
        self.mb, self.u0, self.v0, self.z0 = mb, u0, v0, z0
        self.rot = FACE_ROT[rot] if isinstance(rot, str) else rot % 4

    def p(self, x: float, y: float) -> tuple[float, float]:
        r, u0, v0 = self.rot, self.u0, self.v0
        if r == 0:
            return (u0 + x, v0 + y)
        if r == 1:
            return (u0 - y, v0 + x)
        if r == 2:
            return (u0 - x, v0 - y)
        return (u0 + y, v0 - x)

    def yaw(self, dx: float, dy: float) -> float:
        """World yaw (deg, 0 = +u) of the local direction (dx, dy) - for the old add_chair_uv (sitter faces +u at 0)."""
        a = self.p(dx, dy)
        b = self.p(0.0, 0.0)
        return math.degrees(math.atan2(a[1] - b[1], a[0] - b[0]))

    def box(self, x0, x1, y0, y1, z0, z1, mat, uv=0.48) -> None:
        a, b = self.p(x0, y0), self.p(x1, y1)
        self.mb.add_box_uv(min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), self.z0 + z0, self.z0 + z1, mat, uv_scale=uv)

    def cyl(self, x, y, z0, z1, r0, r1, mat, segs=12) -> None:
        u, v = self.p(x, y)
        self.mb.add_cyl_uv(u, v, self.z0 + z0, self.z0 + z1, r0, r1, mat, segs=segs)

    def sph(self, x, y, z, r, mat, segs=12, rings=7) -> None:
        u, v = self.p(x, y)
        self.mb.add_sphere_uv(u, v, self.z0 + z, r, mat, segs=segs, rings=rings)

    def sign(self, x, y, z, w, h, mat) -> None:
        """Textured quad facing local +y, centred at (x, y, z)."""
        u, v = self.p(x, y)
        self.mb.add_sign_quad_uv(u, v, self.z0 + z, w, h, ("+v", "-u", "-v", "+u")[self.rot], mat)

    def rbox(self, x, y, z0, z1, lx, ly, yaw_local, mat) -> None:
        u, v = self.p(x, y)
        self.mb.add_box_rot_uv(u, v, self.z0 + z0, self.z0 + z1, lx, ly, yaw_local + 90.0 * self.rot, mat)

    def prism_yz(self, poly, x0, x1, mat, uv=0.48) -> None:
        r, u0, v0, z = self.rot, self.u0, self.v0, self.z0
        if r == 0:
            self.mb.add_prism_vz([(v0 + y, z + zz) for y, zz in poly], u0 + x0, u0 + x1, mat, uv)
        elif r == 1:
            self.mb.add_prism_uz([(u0 - y, z + zz) for y, zz in poly], v0 + x0, v0 + x1, mat, uv)
        elif r == 2:
            self.mb.add_prism_vz([(v0 - y, z + zz) for y, zz in poly], u0 - x1, u0 - x0, mat, uv)
        else:
            self.mb.add_prism_uz([(u0 + y, z + zz) for y, zz in poly], v0 - x1, v0 - x0, mat, uv)

    def prism_xz(self, poly, y0, y1, mat, uv=0.48) -> None:
        r, u0, v0, z = self.rot, self.u0, self.v0, self.z0
        if r == 0:
            self.mb.add_prism_uz([(u0 + x, z + zz) for x, zz in poly], v0 + y0, v0 + y1, mat, uv)
        elif r == 1:
            self.mb.add_prism_vz([(v0 + x, z + zz) for x, zz in poly], u0 - y1, u0 - y0, mat, uv)
        elif r == 2:
            self.mb.add_prism_uz([(u0 - x, z + zz) for x, zz in poly], v0 - y1, v0 - y0, mat, uv)
        else:
            self.mb.add_prism_vz([(v0 - x, z + zz) for x, zz in poly], u0 + y0, u0 + y1, mat, uv)

    def rod_x(self, x0, x1, y, z, r, mat) -> None:
        self.prism_yz([(y + r * math.cos(2 * math.pi * k / 10), z + r * math.sin(2 * math.pi * k / 10)) for k in range(10)], x0, x1, mat)

    def rod_y(self, y0, y1, x, z, r, mat) -> None:
        self.prism_xz([(x + r * math.cos(2 * math.pi * k / 10), z + r * math.sin(2 * math.pi * k / 10)) for k in range(10)], y0, y1, mat)


def _arc(cy, cz, r, a0, a1, n=6):
    return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def rolled_sofa(mb, u, v, z0, face, length=2.10, mat="fabric_oxblood", leg="walnut_dark", n_cush=2, pillow="tex_persian_rug") -> None:
    """Traditional rolled-arm sofa: turned legs, deck, loose seat + leaning back cushions, scroll arms, toss pillows."""
    f = LF(mb, u, v, z0, face)
    hl = 0.5 * length
    for x in (-hl + 0.13, hl - 0.13):
        for y in (-0.33, 0.33):
            f.cyl(x, y, 0.012, 0.075, 0.024, 0.034, leg, 10)
            f.cyl(x, y, 0.075, 0.150, 0.034, 0.028, leg, 10)
    f.box(-hl + 0.16, hl - 0.16, -0.40, 0.42, 0.15, 0.36, mat)
    f.prism_yz([(-0.47, 0.30), (-0.24, 0.30), (-0.24, 0.83), (-0.30, 0.87), (-0.42, 0.875), (-0.47, 0.83)], -hl + 0.145, hl - 0.145, mat)
    cw = (length - 0.34 - 0.012 * (n_cush - 1)) / n_cush
    for k in range(n_cush):
        a = -hl + 0.17 + k * (cw + 0.012)
        f.box(a, a + cw, -0.22, 0.43, 0.33, 0.47, mat)
        f.prism_yz([(-0.25, 0.455), (-0.05, 0.475), (-0.13, 0.80), (-0.30, 0.78)], a + 0.010, a + cw - 0.010, mat)
    for s in (-1, 1):
        x0, x1 = (hl - 0.20, hl) if s > 0 else (-hl, -hl + 0.20)
        prof = [(-0.45, 0.14), (0.44, 0.14), (0.44, 0.50)] + _arc(0.40, 0.58, 0.085, -30, 180, 6)[1:] + [(-0.47, 0.64)]
        f.prism_yz(prof, x0, x1, mat)
        f.box(x0 + 0.02, x1 - 0.02, 0.448, 0.458, 0.20, 0.48, leg)  # wood arm-front panel
    if pillow:
        for s in (-1, 1):
            xa = hl - 0.58 if s > 0 else -hl + 0.22
            f.prism_yz([(-0.21, 0.47), (-0.07, 0.50), (-0.12, 0.75), (-0.26, 0.72)], xa, xa + 0.36, pillow, 2.6)


def wingback(mb, u, v, z0, face, mat="tex_persian_rug", leg="walnut_dark") -> None:
    """Patterned wingback armchair (nrhp_photo_04): cabriole-ish legs, deck, cushion, tall back, scrolled wings."""
    f = LF(mb, u, v, z0, face)
    for x in (-0.33, 0.33):
        for y in (-0.31, 0.33):
            f.cyl(x, y, 0.012, 0.165, 0.022 if y > 0 else 0.026, 0.032, leg, 10)
    f.box(-0.40, 0.40, -0.38, 0.40, 0.16, 0.40, mat, 2.4)
    f.box(-0.31, 0.31, -0.30, 0.42, 0.37, 0.50, mat, 2.4)
    f.prism_yz([(-0.40, 0.36), (-0.24, 0.36), (-0.29, 1.10), (-0.36, 1.16), (-0.45, 1.12)], -0.34, 0.34, mat, 2.4)
    wing = [(-0.43, 0.36), (0.40, 0.36), (0.42, 0.60), (0.36, 0.665), (0.10, 0.665), (-0.02, 0.86), (-0.20, 1.06), (-0.40, 1.10)]
    for x0, x1 in ((0.33, 0.44), (-0.44, -0.33)):
        f.prism_yz(wing, x0, x1, mat, 2.4)
    for x0, x1 in ((0.32, 0.45), (-0.45, -0.32)):
        f.prism_yz(_arc(0.33, 0.62, 0.06, -60, 200, 6), x0, x1, mat, 2.4)


def ceiling_fan(mb, u, v, zc, blade="walnut_dark", body="brass_metal", bowl="lamp_shade") -> None:
    """5-blade ceiling fan with frosted bowl light (nrhp_photo_04, Evergreen 07/08/09/18/19)."""
    mb.add_cyl_uv(u, v, zc - 0.07, zc - 0.006, 0.075, 0.075, body, segs=16)
    mb.add_cyl_uv(u, v, zc - 0.30, zc - 0.07, 0.014, 0.014, body, segs=8)
    mb.add_cyl_uv(u, v, zc - 0.40, zc - 0.30, 0.12, 0.13, body, segs=20)
    for k in range(5):
        a = math.radians(18 + 72 * k)
        mb.add_box_rot_uv(u + 0.20 * math.cos(a), v + 0.20 * math.sin(a), zc - 0.365, zc - 0.355, 0.18, 0.035, math.degrees(a), body)
        mb.add_box_rot_uv(u + 0.50 * math.cos(a), v + 0.50 * math.sin(a), zc - 0.372, zc - 0.360, 0.60, 0.135, math.degrees(a), blade)
    mb.add_cyl_uv(u, v, zc - 0.44, zc - 0.405, 0.115, 0.125, body, segs=20)
    mb.add_cyl_uv(u, v, zc - 0.53, zc - 0.445, 0.05, 0.155, bowl, segs=20)
    mb.add_cyl_uv(u, v, zc - 0.62, zc - 0.54, 0.004, 0.004, body, segs=6)


def twin_bed(mb, u, v, z0, face, quilt="fabric_navy", frame="walnut_dark", fold="bed_white", full=False) -> None:
    """Bed with head at local -y (against a wall), foot toward local +y. full=True -> 1.40 m full bed."""
    f = LF(mb, u, v, z0, face)
    hw = 0.70 if full else 0.50
    for x in (-hw + 0.05, hw - 0.05):
        for y in (-0.92, 0.94):
            f.box(x - 0.022, x + 0.022, y - 0.022, y + 0.022, 0.016, 0.11, frame)
    f.box(-hw, hw, -0.97, 1.00, 0.10, 0.30, frame)
    f.box(-hw - 0.015, hw + 0.015, -1.05, -0.985, 0.016, 1.02, frame)
    f.box(-hw + 0.03, hw - 0.03, -1.06, -0.995, 1.028, 1.06, frame)
    f.box(-hw + 0.03, hw - 0.03, -0.95, 0.97, 0.29, 0.50, "bed_white")
    f.box(-hw - 0.012, hw + 0.012, -0.45, 0.988, 0.32, 0.53, quilt)
    f.box(-hw - 0.004, hw + 0.004, -0.46, -0.20, 0.335, 0.545, fold)
    for x0, x1 in (((-0.62, -0.06), (0.06, 0.62)) if full else ((-0.32, 0.32),)):
        f.prism_yz([(-0.93, 0.49), (-0.58, 0.49), (-0.56, 0.56), (-0.62, 0.62), (-0.90, 0.63), (-0.95, 0.57)], x0, x1, "bed_white")


def desk_set(mb, u, v, z0, face, top="walnut_dark", chair="mesh", width=1.20, lamp=True, laptop=True) -> None:
    """Desk against a wall at local -y; chair in front (local +y) facing the desk."""
    from ato_furniture import add_chair_uv, add_open_laptop_uv
    f = LF(mb, u, v, z0, face)
    hw = 0.5 * width
    f.box(-hw, hw, -0.32, 0.30, 0.735, 0.765, top)
    for x in (-hw + 0.04, hw - 0.04):
        f.box(x - 0.025, x + 0.025, -0.28, 0.26, 0.016, 0.728, top)
    f.box(-hw + 0.07, -hw + 0.47, -0.28, 0.24, 0.10, 0.70, top)
    for z in (0.30, 0.50):
        f.box(-hw + 0.10, -hw + 0.44, 0.25, 0.258, z - 0.004, z + 0.004, "brass_metal")
    f.box(-hw + 0.065, hw - 0.065, -0.30, -0.29, 0.40, 0.70, top)
    if lamp:
        f.cyl(hw - 0.18, -0.18, 0.758, 0.78, 0.07, 0.07, "brass_metal", 14)
        f.cyl(hw - 0.18, -0.18, 0.78, 1.10, 0.008, 0.008, "brass_metal", 6)
        f.cyl(hw - 0.18, -0.18, 1.10, 1.26, 0.13, 0.09, "lamp_shade", 16)
    if laptop:
        lu, lv = f.p(-0.05, -0.02)
        add_open_laptop_uv(mb, lu, lv, z0 + 0.765, yaw_deg=f.yaw(0, -1))
    for k, m in enumerate(("book_navy", "book_burgundy", "book_tan")):
        f.box(-hw + 0.10, -hw + 0.34, -0.26, -0.06, 0.772 + k * 0.034, 0.800 + k * 0.034, m)
    cu, cv = f.p(0.0, 0.48)
    if chair == "mesh":
        mesh_chair(mb, cu, cv, z0, f.yaw(0, -1))
    else:
        add_chair_uv(mb, cu, cv, z0, yaw_deg=f.yaw(0, -1))


def mesh_chair(mb, u, v, z0, yaw) -> None:
    """Black mesh task chair on a 5-star base (Evergreen 05 / 19). yaw = direction the sitter faces (deg, 0 = +u)."""
    mb.add_cyl_uv(u, v, z0 + 0.06, z0 + 0.42, 0.022, 0.022, "chrome_metal", segs=10)
    for k in range(5):
        a = math.radians(yaw + 36 + 72 * k)
        mb.add_box_rot_uv(u + 0.16 * math.cos(a), v + 0.16 * math.sin(a), z0 + 0.045, z0 + 0.075, 0.30, 0.04, math.degrees(a), "charcoal_metal")
        mb.add_sphere_uv(u + 0.29 * math.cos(a), v + 0.29 * math.sin(a), z0 + 0.03, 0.026, "rubber_black", segs=8, rings=5)
    r = math.radians(yaw)
    mb.add_box_rot_uv(u + 0.02 * math.cos(r), v + 0.02 * math.sin(r), z0 + 0.43, z0 + 0.50, 0.48, 0.48, yaw, "mesh_black")
    bu, bv = u - 0.24 * math.cos(r), v - 0.24 * math.sin(r)
    mb.add_box_rot_uv(bu, bv, z0 + 0.56, z0 + 1.02, 0.035, 0.44, yaw, "mesh_black")
    mb.add_box_rot_uv(u - 0.20 * math.cos(r), v - 0.20 * math.sin(r), z0 + 0.46, z0 + 0.60, 0.05, 0.06, yaw, "charcoal_metal")
    for s in (-1, 1):
        au, av = u + s * 0.235 * -math.sin(r), v + s * 0.235 * math.cos(r)
        mb.add_box_rot_uv(au, av, z0 + 0.66, z0 + 0.69, 0.30, 0.05, yaw, "charcoal_metal")
        mb.add_box_rot_uv(au, av, z0 + 0.505, z0 + 0.655, 0.04, 0.03, yaw, "charcoal_metal")


def wardrobe(mb, u, v, z0, face, width=1.0, height=2.0, mat="walnut_dark", knob="brass_metal") -> None:
    f = LF(mb, u, v, z0, face)
    hw = 0.5 * width
    f.box(-hw, hw, -0.30, 0.28, 0.06, height, mat)
    f.box(-hw + 0.02, hw - 0.02, -0.28, 0.27, 0.016, 0.07, "timber_espresso")
    f.box(-hw - 0.02, hw + 0.02, -0.32, 0.30, height + 0.008, height + 0.05, mat)
    f.box(-0.004, 0.004, 0.27, 0.288, 0.10, height - 0.04, "timber_espresso")
    for x in (-0.06, 0.06):
        f.box(x - 0.012, x + 0.012, 0.27, 0.31, 1.00, 1.18, knob)


def nightstand(mb, u, v, z0, face, mat="walnut_dark", lamp=True) -> None:
    f = LF(mb, u, v, z0, face)
    for x in (-0.20, 0.20):
        for y in (-0.16, 0.16):
            f.box(x - 0.018, x + 0.018, y - 0.018, y + 0.018, 0.016, 0.20, mat)
    f.box(-0.235, 0.235, -0.20, 0.20, 0.19, 0.55, mat)
    f.box(-0.18, 0.18, 0.19, 0.21, 0.42, 0.50, "timber_espresso")
    f.box(-0.03, 0.03, 0.21, 0.23, 0.455, 0.47, "brass_metal")
    if lamp:
        f.cyl(0.0, -0.04, 0.545, 0.70, 0.06, 0.04, "porcelain_white", 14)
        f.cyl(0.0, -0.04, 0.70, 0.86, 0.13, 0.10, "lamp_shade", 16)


def ada_restroom(mb, u0, u1, v0, v1, z0, toilet_wall="v0", side_wall="u1", lav_wall="u0") -> None:
    """Single-user ADA restroom (2010 ADA 604/606/609): toilet centred 0.44 m from the side wall, elongated bowl + seat
    + tank, 1.07 m side and 0.91 m rear grab bars at 0.86 m, wall-hung lavatory rim 0.84 m with knee clearance,
    mirror bottom 0.97 m, dispensers, ceramic floor + subway-tile wainscot.  Only toilet_wall='v0', side='u1' used."""
    ww = u1 - u0
    mb.add_box_uv(u0 + 0.006, u1 - 0.006, v0 + 0.006, v1 - 0.006, z0 + 0.0055, z0 + 0.009, "ceramic_floor")
    # toilet (rear wall at v0, side wall at u1): centreline 0.44 m from the side wall
    tu = u1 - 0.44
    f = LF(mb, tu, v0, z0, 0)
    f.box(-0.20, 0.20, 0.03, 0.22, 0.40, 0.78, "porcelain_white")      # tank
    f.box(-0.215, 0.215, 0.02, 0.235, 0.785, 0.83, "porcelain_white")  # tank lid
    f.box(0.10, 0.17, 0.225, 0.245, 0.70, 0.72, "chrome_metal")       # flush lever
    f.cyl(0.0, 0.40, 0.018, 0.36, 0.13, 0.17, "porcelain_white", 20)  # pedestal + bowl body
    f.cyl(0.0, 0.29, 0.03, 0.34, 0.10, 0.14, "porcelain_white", 16)
    f.prism_yz([(0.21, 0.35), (0.62, 0.35), (0.63, 0.43), (0.21, 0.43)], -0.205, 0.205, "porcelain_white")  # bowl rim
    for k in range(11):  # elongated open-front seat ring (segments skip the front gap)
        t = math.radians(-90 + 360 * (k + 0.5) / 12 + 15)
        f.rbox(0.165 * math.cos(t), 0.43 + 0.215 * math.sin(t), 0.436, 0.462, 0.105, 0.055, math.degrees(t) + 90, "porcelain_white")
    f.prism_yz([(0.24, 0.462), (0.25, 0.47), (0.24, 0.80), (0.235, 0.80)], -0.19, 0.19, "porcelain_white")  # raised lid
    # rear grab bar 0.91 m (0.30 m wall side / 0.61 m open side of the centreline) + 1.07 m side bar 0.30 m off the rear wall
    f.rod_x(-0.61, 0.30, 0.058, 0.86, 0.019, "stainless_brushed")
    for x in (-0.58, 0.27):
        f.box(x - 0.035, x + 0.035, 0.018, 0.040, 0.825, 0.895, "stainless_brushed")
    g = LF(mb, u1, v0, z0, 0)
    g.rod_y(0.30, 1.37, -0.058, 0.86, 0.019, "stainless_brushed")
    for y in (0.33, 1.34):
        g.box(-0.040, -0.018, y - 0.035, y + 0.035, 0.825, 0.895, "stainless_brushed")
    g.box(-0.13, -0.020, 0.75, 0.93, 0.62, 0.70, "stainless_satin")  # toilet-paper dispenser (below the bar)
    # wall-hung lavatory on the u0 wall, rim 0.84 m, open knee space (no cabinet), insulated trap
    lv = 0.5 * (v0 + v1) + 0.25
    h = LF(mb, u0, lv, z0, "+u")
    h.box(-0.28, 0.28, 0.008, 0.52, 0.76, 0.84, "porcelain_white")
    h.box(-0.20, 0.20, 0.12, 0.44, 0.70, 0.765, "porcelain_white")
    h.cyl(0.0, 0.10, 0.845, 0.95, 0.016, 0.016, "chrome_metal", 10)
    h.box(-0.016, 0.016, 0.10, 0.22, 0.93, 0.95, "chrome_metal")
    h.cyl(0.0, 0.12, 0.45, 0.70, 0.022, 0.022, "porcelain_white", 10)  # insulated drain wrap
    h.box(-0.27, 0.27, 0.008, 0.016, 0.95, 1.77, "stainless_brushed")
    h.box(-0.24, 0.24, 0.012, 0.026, 0.97, 1.75, "mirror_glass")
    h.box(0.34, 0.50, 0.008, 0.12, 0.95, 1.20, "stainless_satin")    # soap / towel dispenser
    h.box(-0.52, -0.32, 0.008, 0.11, 0.95, 1.30, "stainless_satin")
    h.box(-0.50, -0.34, 0.06, 0.30, 0.016, 0.60, "stainless_brushed")  # waste bin
    # subway-tile wainscot on the toilet + side walls (gapped off the wall plaster)
    mb.add_box_uv(u0 + 0.02, u1 - 0.02, v0 + 0.006, v0 + 0.016, z0 + 0.10, z0 + 1.22, "subway_tile")
    mb.add_box_uv(u1 - 0.016, u1 - 0.006, v0 + 0.03, v1 - 0.03, z0 + 0.10, z0 + 0.80, "subway_tile")


def paddle(mb, u_wall, v, zc, out=+1, length=0.80, mat="walnut_dark") -> None:
    """Fraternity paddle hung on a wall plane u=u_wall: long narrow blade + tapered handle (nrhp_photo_06)."""
    d0, d1 = (u_wall + 0.006, u_wall + 0.024) if out > 0 else (u_wall - 0.024, u_wall - 0.006)
    bl = 0.72 * length
    zb0 = zc - 0.5 * length
    mb.add_box_uv(d0, d1, v - 0.055, v + 0.055, zb0, zb0 + bl - 0.04, mat)
    mb.add_prism_vz([(v - 0.055, zb0 + bl - 0.045), (v + 0.055, zb0 + bl - 0.045), (v + 0.022, zb0 + bl + 0.03), (v - 0.022, zb0 + bl + 0.03)], d0, d1, mat)
    mb.add_box_uv(d0 + 0.002, d1 - 0.002, v - 0.020, v + 0.020, zb0 + bl + 0.025, zc + 0.5 * length - 0.04, mat)
    mb.add_cyl_uv(0.5 * (d0 + d1), v, zc + 0.5 * length - 0.045, zc + 0.5 * length, 0.022, 0.018, mat, segs=10)
    c0, c1 = (u_wall + 0.020, u_wall + 0.032) if out > 0 else (u_wall - 0.032, u_wall - 0.020)
    mb.add_box_uv(c0, c1, v - 0.03, v + 0.03, zb0 + 0.30, zb0 + 0.36, "ato_gold")
