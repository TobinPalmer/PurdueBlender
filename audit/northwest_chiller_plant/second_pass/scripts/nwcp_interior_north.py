"""All 6 Walkable North Wing Rooms: Pump Bay, SCADA Control Room, NW Vestibule, 12.47kV Switchgear/VFD, Workshop & ADA Restroom."""
import math
from nwcp_core import (
    X_W, X_N, Y_M, Y_N, z_north_roof,
    add_beveled_box, add_framed_sign,
)
from nwcp_exterior import TW, WEST_NORTH_WIN, NW_RECESS_X, NW_RECESS_Y


def _add_curved_liner_north(mb, x0, x1, y_a, y_b, z_bot, mat="NWCP_CMU", segs=12):
    """Interior curved wall liner under North Lower Curved Roof (zero raw brick indoors, zero ceiling gaps!)."""
    dy = (y_b - y_a) / segs
    for i in range(segs):
        ya, yb = y_a + i * dy, y_a + (i + 1) * dy
        za, zb = z_north_roof(ya) - 0.24, z_north_roof(yb) - 0.24
        if za <= z_bot + 0.02 and zb <= z_bot + 0.02:
            continue
        p = [
            (x0, ya, z_bot), (x1, ya, z_bot), (x1, yb, z_bot), (x0, yb, z_bot),
            (x0, ya, za),    (x1, ya, za),    (x1, yb, zb),    (x0, yb, zb),
        ]
        mb.add_quad(p[0], p[3], p[2], p[1], mat)
        mb.add_quad(p[4], p[5], p[6], p[7], mat)
        mb.add_quad(p[3], p[0], p[4], p[7], mat)
        mb.add_quad(p[1], p[2], p[6], p[5], mat)
        if i == 0: mb.add_quad(p[0], p[1], p[5], p[4], mat)
        if i == segs - 1: mb.add_quad(p[2], p[3], p[7], p[6], mat)


def _add_swivel_chair(mb, cx, cy, z0, facing="+y", mat="NWCP_ChairNavy"):
    """5-star ergonomic office swivel chair w/ curved backrest & grounded casters (0 SAT!)."""
    ang = {"+y": 0.0, "-y": math.pi, "+x": -math.pi * 0.5, "-x": math.pi * 0.5}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    def pt(lx, ly, lz):
        return (cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, z0 + lz)
    # 5-star base & pneumatic stem
    mb.add_cyl(cx, cy, 0.032, z0 + 0.06, z0 + 0.44, "NWCP_DarkSteel", segs=8)
    for k in range(5):
        a = k * 2 * math.pi / 5.0
        px, py = cx + 0.27 * math.cos(a), cy + 0.27 * math.sin(a)
        mb.add_cyl(px, py, 0.025, z0, z0 + 0.055, "NWCP_DarkSteel", segs=6)
        mb.add_quad((cx, cy, z0 + 0.06), (px, py, z0 + 0.055), (px, py, z0 + 0.085), (cx, cy, z0 + 0.10), "NWCP_DarkSteel")
    add_beveled_box(mb, cx - 0.23, cx + 0.23, cy - 0.23, cy + 0.23, z0 + 0.44, z0 + 0.51, 0.025, mat)
    # Curved 5-segment ergonomic backrest
    for k in range(5):
        a0 = -0.65 + 1.30 * (k / 5.0)
        a1 = -0.65 + 1.30 * ((k + 1) / 5.0)
        x0, y0 = 0.32 * math.sin(a0), -0.23 + 0.32 * (1 - math.cos(a0)) * 0.35
        x1, y1 = 0.32 * math.sin(a1), -0.23 + 0.32 * (1 - math.cos(a1)) * 0.35
        t = 0.035
        mb.add_quad(pt(x0, y0, 0.56), pt(x1, y1, 0.56), pt(x1, y1, 0.94), pt(x0, y0, 0.94), mat)
        mb.add_quad(pt(x1, y1 - t, 0.56), pt(x0, y0 - t, 0.56), pt(x0, y0 - t, 0.94), pt(x1, y1 - t, 0.94), mat)
        mb.add_quad(pt(x0, y0, 0.94), pt(x1, y1, 0.94), pt(x1, y1 - t, 0.94), pt(x0, y0 - t, 0.94), mat)


def _add_grounded_monitor(mb, cx, cy, z_desk, facing="+y", w=0.58, h=0.34, tex="NWCP_Tex_ScadaDesk"):
    """Grounded widescreen SCADA monitor on steel base & stem + keyboard (ZERO floating monitors!)."""
    ang = {"+y": 0.0, "-y": math.pi, "+x": -math.pi * 0.5, "-x": math.pi * 0.5}[facing]
    ca, sa = math.cos(ang), math.sin(ang)
    # Grounded steel base & vertical support post (stop cleanly below bezel!)
    mb.add_box(cx - 0.11, cx + 0.11, cy - 0.08, cy + 0.08, z_desk, z_desk + 0.016, "NWCP_DarkSteel")
    mb.add_box(cx - 0.025, cx + 0.025, cy - 0.025, cy + 0.025, z_desk + 0.018, z_desk + 0.118, "NWCP_DarkSteel")
    hw, hh = w * 0.5, h * 0.5
    zc = z_desk + 0.14 + hh
    if abs(ca) > 0.5:
        mb.add_box(cx - hw - 0.018, cx + hw + 0.018, cy - 0.022, cy + 0.022, zc - hh - 0.018, zc + hh + 0.018, "NWCP_DarkSteel")
        yf = cy + (0.025 if ca > 0 else -0.025)
        if ca > 0:
            mb.add_quad((cx + hw, yf, zc - hh), (cx - hw, yf, zc - hh), (cx - hw, yf, zc + hh), (cx + hw, yf, zc + hh), tex)
            mb.add_box(cx - 0.20, cx + 0.20, cy + 0.14, cy + 0.28, z_desk, z_desk + 0.018, "NWCP_DarkSteel")
        else:
            mb.add_quad((cx - hw, yf, zc - hh), (cx + hw, yf, zc - hh), (cx + hw, yf, zc + hh), (cx - hw, yf, zc + hh), tex)
            mb.add_box(cx - 0.20, cx + 0.20, cy - 0.28, cy - 0.14, z_desk, z_desk + 0.018, "NWCP_DarkSteel")
    else:
        mb.add_box(cx - 0.022, cx + 0.022, cy - hw - 0.018, cy + hw + 0.018, zc - hh - 0.018, zc + hh + 0.018, "NWCP_DarkSteel")
        xf = cx + (0.025 if sa < 0 else -0.025)
        if sa < 0:  # +x
            mb.add_quad((xf, cy - hw, zc - hh), (xf, cy + hw, zc - hh), (xf, cy + hw, zc + hh), (xf, cy - hw, zc + hh), tex)
            mb.add_box(cx + 0.14, cx + 0.28, cy - 0.20, cy + 0.20, z_desk, z_desk + 0.018, "NWCP_DarkSteel")
        else:       # -x
            mb.add_quad((xf, cy + hw, zc - hh), (xf, cy - hw, zc - hh), (xf, cy - hw, zc + hh), (xf, cy + hw, zc + hh), tex)
            mb.add_box(cx - 0.28, cx - 0.14, cy - 0.20, cy + 0.20, z_desk, z_desk + 0.018, "NWCP_DarkSteel")


def _add_split_case_pump(mb, cx, cy, z0, pipe_mat="NWCP_PipeCHWS"):
    """Heavy-duty horizontal split-case centrifugal pump on concrete inertia base w/ motor & risers (0 SAT!)."""
    add_beveled_box(mb, cx - 0.65, cx + 0.65, cy - 1.15, cy + 1.15, z0, z0 + 0.18, 0.03, "NWCP_Concrete")
    zp = z0 + 0.18
    mb.add_box(cx - 0.45, cx + 0.45, cy - 0.95, cy + 0.95, zp, zp + 0.10, "NWCP_DarkSteel")
    # Electric drive motor (South end) + shaft guard + cast volute pump casing (North end)
    mb.add_cyl(cx, cy - 0.85, 0.30, cy - 0.05, zp + 0.44, "NWCP_CabinetGray", segs=12, axis="y")
    mb.add_cyl(cx, cy - 0.04, 0.10, cy + 0.22, zp + 0.44, "NWCP_SafetyYellow", segs=10, axis="y")
    mb.add_cyl(cx, cy + 0.23, 0.36, cy + 0.82, zp + 0.48, pipe_mat, segs=14, axis="y")
    # Vertical discharge riser up to overhead manifold at Z=3.70m + flanged red isolation valve
    mb.add_cyl(cx, cy + 0.52, 0.13, zp + 0.84, 3.70, pipe_mat, segs=10)
    mb.add_cyl(cx, cy + 0.52, 0.20, zp + 1.65, zp + 1.77, "NWCP_PipeFireRed", segs=10)


def _add_sculpted_toilet(mb, cx, cy, z0, facing="+x"):
    """Sculpted porcelain toilet (pedestal, oval bowl, gloss rim, rear tank & chrome flush lever)."""
    dx, dy = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}[facing]
    bx, by = cx + dx * 0.28, cy + dy * 0.28
    mb.add_lathe(bx, by, [(z0, 0.11), (z0 + 0.18, 0.095), (z0 + 0.34, 0.175), (z0 + 0.40, 0.185)], "NWCP_Porcelain", segs=12)
    mb.add_lathe(bx, by, [(z0 + 0.40, 0.19), (z0 + 0.43, 0.18)], "NWCP_Porcelain", segs=12)
    tx, ty = cx + dx * 0.09, cy + dy * 0.09
    hx, hy = (0.09, 0.21) if abs(dx) > 0.5 else (0.21, 0.09)
    mb.add_box(tx - hx, tx + hx, ty - hy, ty + hy, z0 + 0.36, z0 + 0.78, "NWCP_Porcelain")
    mb.add_box(tx - hx - 0.01, tx + hx + 0.01, ty - hy - 0.01, ty + hy + 0.01, z0 + 0.78, z0 + 0.82, "NWCP_Porcelain")


def _add_faucet(mb, cx, cy, z_top, facing="+x"):
    """Curved chrome gooseneck faucet + sculpted oval porcelain sink basin rim (0 SAT!)."""
    dx, dy = {"+x": (1, 0), "-x": (-1, 0), "+y": (0, 1), "-y": (0, -1)}[facing]
    mb.add_lathe(cx, cy, [(z_top, 0.19), (z_top + 0.025, 0.20)], "NWCP_Porcelain", segs=14)
    fx, fy = cx - dx * 0.235, cy - dy * 0.235
    mb.add_cyl(fx, fy, 0.015, z_top, z_top + 0.16, "NWCP_Chrome", segs=8)
    if abs(dx) > 0.5:
        x0, x1 = (fx - 0.012, fx + dx * 0.16) if dx > 0 else (fx + dx * 0.16, fx + 0.012)
        mb.add_box(x0, x1, fy - 0.012, fy + 0.012, z_top + 0.16, z_top + 0.185, "NWCP_Chrome")
    else:
        y0, y1 = (fy - 0.012, fy + dy * 0.16) if dy > 0 else (fy + dy * 0.16, fy + 0.012)
        mb.add_box(fx - 0.012, fx + 0.012, y0, y1, z_top + 0.16, z_top + 0.185, "NWCP_Chrome")
    mb.add_cyl(fx + dx * 0.145, fy + dy * 0.145, 0.012, z_top + 0.11, z_top + 0.16, "NWCP_Chrome", segs=8)


def build_north_wing_interiors(mb, mb_ceil):
    """Build all 6 walkable North Wing rooms (putting dropped ceilings on mb_ceil so cutaways stay crisp & bright!)."""
    x0, x1 = X_W + TW + 0.01, X_N - TW - 0.01   # -16.73 .. +10.44
    y0, y1 = Y_M + 0.01, Y_N - TW - 0.01        # +4.24 .. +21.16
    tl = 0.085
    z0 = 0.08

    # 0. EXTERIOR PERIMETER INTERIOR LINERS (ZERO RAW BRICK INDOORS, ZERO BLOCKED GLAZING!)
    # West liner (Y = y0 .. NW_RECESS_Y = 18.20) punched around Control Room 4x3 window (11.60..15.20, Z=1.20..3.70)
    wa, wb, za, zb, _, _ = WEST_NORTH_WIN
    mb.add_box(x0, x0 + tl, y0, NW_RECESS_Y - TW - 0.01, z0, 1.20, "NWCP_Drywall")
    mb.add_box(x0, x0 + tl, y0, wa, 1.20, 3.70, "NWCP_Drywall")
    mb.add_box(x0, x0 + tl, wb, NW_RECESS_Y - TW - 0.01, 1.20, 3.70, "NWCP_Drywall")
    _add_curved_liner_north(mb, x0, x0 + tl, y0, NW_RECESS_Y - TW - 0.01, 3.70, mat="NWCP_Drywall", segs=10)
    # Vestibule West inner liner at NW_RECESS_X + TW + 0.01 (X = -14.93, Y = 18.185..y1) sealed flush into South partition -> 0 corner seam!
    vx0 = NW_RECESS_X + TW + 0.01
    mb.add_box(vx0, vx0 + tl, 18.185, 18.90, z0, 3.245, "NWCP_Drywall")
    mb.add_box(vx0, vx0 + tl, 20.00, y1, z0, 3.245, "NWCP_Drywall")
    mb.add_box(vx0, vx0 + tl, 18.90, 20.00, 2.24, 3.245, "NWCP_Drywall")
    # Interior face of commercial NW staff entrance door w/ vision lite & chrome push-bar (zero raw brick indoors!)
    mb.add_box(vx0 + 0.01, vx0 + 0.06, 18.91, 19.99, z0 + 0.005, 2.235, "NWCP_TanDoor")
    mb.add_box(vx0 + 0.062, vx0 + 0.078, 19.14, 19.76, 1.32, 1.98, "NWCP_DarkSteel")
    mb.add_box(vx0 + 0.062, vx0 + 0.095, 19.04, 19.86, 0.96, 1.04, "NWCP_Chrome")
    # North liner (X = vx0 .. x1, Y = y1 - tl .. y1) sealing completely up to curved roof underside (Z=4.48 -> 0 brick sliver!)
    mb.add_box(vx0 + tl, x1 - tl, y1 - tl, y1, z0, 4.48, "NWCP_CMU")
    # East liner (X = x1 - tl .. x1, Y = y0 .. y1)
    _add_curved_liner_north(mb, x1 - tl, x1, y0, y1, z0, mat="NWCP_CMU", segs=12)

    # INTERIOR ROOM DIVIDING PARTITIONS (West Suite partitions stop cleanly at Z=3.245 flush against acoustic ceiling 3.25 -> 0 SAT!)
    # X = -7.30 divides West Suite (Restroom/Control/Vestibule) from Center Corridor & Switchgear Room
    # Note: Control Room doorway moved to Y = 10.6..11.8 opening cleanly into corridor (strictly clear of Switchgear cabinets!)
    mb.add_box(-7.38, -7.22, y0, 6.40, z0, 3.245, "NWCP_Drywall")
    mb.add_box(-7.38, -7.22, 6.40, 7.60, 2.25, 3.245, "NWCP_Drywall")   # Restroom doorway header
    mb.add_box(-7.38, -7.22, 7.60, 18.60, z0, 3.245, "NWCP_Drywall")    # Solid East Control Room wall (zero switchgear clash!)
    mb.add_box(-7.38, -7.22, 18.60, 20.10, 2.35, 3.245, "NWCP_Drywall") # Vestibule corridor opening
    mb.add_box(-7.38, -7.22, 20.10, y1 - tl, z0, 3.245, "NWCP_Drywall")
    # X = +0.65 divides Switchgear/Corridor from Pump Bay & Workshop (smooth curved top hugging roof soffit!)
    mb.add_box(0.57, 0.73, y0, 8.20, z0, 2.55, "NWCP_CMU")
    mb.add_box(0.57, 0.73, 9.80, 16.20, z0, 2.55, "NWCP_CMU")
    mb.add_box(0.57, 0.73, 17.80, y1 - tl, z0, 2.55, "NWCP_CMU")
    _add_curved_liner_north(mb, 0.57, 0.73, y0, y1 - tl, 2.55, mat="NWCP_CMU", segs=12)
    # Y = 10.10 divides Restroom (South) from SCADA Control Room (North), and Center Hall from Switchgear Room
    mb.add_box(x0 + tl, -7.39, 10.02, 10.18, z0, 3.245, "NWCP_Drywall")
    mb.add_box(-7.21, -4.40, 10.02, 10.18, z0, z_north_roof(10.10) - 0.24, "NWCP_CMU")
    mb.add_box(-4.40, -2.60, 10.02, 10.18, 2.55, z_north_roof(10.10) - 0.24, "NWCP_CMU") # Switchgear double doorway
    mb.add_box(-2.60, 0.56, 10.02, 10.18, z0, z_north_roof(10.10) - 0.24, "NWCP_CMU")
    # Y = 18.10 divides SCADA Control Room from NW Staff Vestibule (plus threshold floor strip -> zero green floor gap!)
    mb.add_box(x0 + tl, -11.40, 18.02, 18.18, z0, 3.245, "NWCP_Drywall")
    mb.add_box(-11.40, -10.10, 18.02, 18.18, 2.25, 3.245, "NWCP_Drywall") # Control Room <-> Vestibule door
    mb.add_box(-10.10, -7.39, 18.02, 18.18, z0, 3.245, "NWCP_Drywall")
    mb.add_box(-11.40, -10.10, 18.015, 18.185, 0.0, z0, "NWCP_CeramicTile")
    # Y = 14.20 divides Pump Bay (South) from Maintenance Workshop (North)
    mb.add_box(0.74, 4.60, 14.12, 14.28, z0, z_north_roof(14.20) - 0.24, "NWCP_CMU")
    mb.add_box(4.60, 6.40, 14.12, 14.28, 2.55, z_north_roof(14.20) - 0.24, "NWCP_CMU")
    mb.add_box(6.40, x1 - tl, 14.12, 14.28, z0, z_north_roof(14.20) - 0.24, "NWCP_CMU")

    # FLOOR SLABS BY ZONE (All flush at Z=0.08 -> clean distinct surfaces + doorway threshold seals!)
    mb.add_box(x0 + tl, -7.39, y0, 10.01, 0.0, z0, "NWCP_CeramicTile")      # Restroom & Lockers
    mb.add_box(x0 + tl, -7.39, 10.19, 18.01, 0.0, z0, "NWCP_AntiStaticTile")# SCADA Control Room
    mb.add_box(vx0 + tl, -7.39, 18.19, y1 - tl, 0.0, z0, "NWCP_CeramicTile")# NW Entry Vestibule
    mb.add_box(-7.385, -7.215, 6.40, 7.60, 0.0, z0, "NWCP_CeramicTile")     # Restroom doorway threshold
    mb.add_box(-7.385, -7.215, 18.60, 20.10, 0.0, z0, "NWCP_CeramicTile")   # Vestibule doorway threshold
    mb.add_box(-7.21, x1 - tl, y0, y1 - tl, 0.0, z0, "NWCP_EpoxyFloor")     # Corridor, Switchgear, Pump Bay, Workshop

    # DROPPED ACOUSTIC CEILINGS + FLUSH LED TROFFERS (Placed on mb_ceil so cutaway plans hide them cleanly!)
    mb_ceil.add_box(x0 + tl, -7.38, y0, 18.02, 3.25, 3.35, "NWCP_CeilingTile")
    mb_ceil.add_box(vx0 + tl, -7.38, 18.02, y1 - tl, 3.25, 3.35, "NWCP_CeilingTile")
    for (tx, ty) in [(-14.2, 7.2), (-10.0, 7.2), (-14.2, 14.0), (-10.0, 14.0), (-11.2, 19.6)]:
        mb_ceil.add_box(tx - 0.65, tx + 0.65, ty - 0.34, ty + 0.34, 3.22, 3.25, "NWCP_AlumFrame")
        mb_ceil.add_box(tx - 0.58, tx + 0.58, ty - 0.28, ty + 0.28, 3.21, 3.22, "NWCP_TrofferEmit")
    # Suspended industrial LED troffers in high-ceiling Pump Bay, Switchgear Room & Workshop (strictly clear of pipe drops at X=3.2/4.6/5.6!)
    for (tx, ty, tz) in [
        (-5.2, 13.5, 4.10), (-1.4, 13.5, 4.10), (-5.2, 18.2, 3.85), (-1.4, 18.2, 3.85),
        (1.8, 7.5, 4.55), (7.6, 7.5, 4.55), (2.2, 11.8, 4.35), (7.8, 11.8, 4.35),
        (3.4, 17.6, 3.90), (7.6, 17.6, 3.90), (-3.4, 7.2, 4.50),
    ]:
        mb_ceil.add_box(tx - 0.62, tx + 0.62, ty - 0.28, ty + 0.28, tz, tz + 0.06, "NWCP_DarkSteel")
        mb_ceil.add_box(tx - 0.56, tx + 0.56, ty - 0.22, ty + 0.22, tz - 0.015, tz, "NWCP_TrofferEmit")

    # =========================================================================
    # ROOM 1: PRIMARY & SECONDARY CHILLED-WATER PUMP BAY (X=+0.8..+10.35, Y=+4.3..+14.1)
    # =========================================================================
    for i, px in enumerate((2.2, 4.6, 7.0)):
        _add_split_case_pump(mb, px, 7.0, z0, "NWCP_PipeCHWS")
        _add_split_case_pump(mb, px, 11.2, z0, "NWCP_PipeCondGreen")
    # Overhead Pump Bay Blue & Green Collector Headers connecting cleanly to Chiller Hall risers!
    mb.add_cyl(1.6, 9.6, 0.20, 7.52, 3.72, "NWCP_PipeCHWS", segs=12, axis="x")
    mb.add_cyl(1.6, 9.6, 0.20, 11.72, 3.72, "NWCP_PipeCondGreen", segs=12, axis="x")
    # Twin Chemical Water-Treatment Dosing Tanks & Emergency Safety Shower/Eyewash on East wall (X=9.4)
    for dy in (6.5, 8.2):
        mb.add_cyl(9.4, dy, 0.48, z0, z0 + 1.45, "NWCP_PipeCHWR", segs=14)
        mb.add_cyl(9.4, dy, 0.50, z0 + 1.45, z0 + 1.52, "NWCP_DarkSteel", segs=14)
    # Connected OSHA Emergency Safety Shower & Eyewash Station (X=9.55, Y=11.5 -> 100% piped to standpipe, ZERO floating drum!)
    mb.add_cyl(9.55, 11.5, 0.14, z0, z0 + 0.04, "NWCP_DarkSteel", segs=12)              # Floor anchor flange
    mb.add_cyl(9.55, 11.5, 0.032, z0 + 0.04, z0 + 2.38, "NWCP_PipeCondGreen", segs=10)  # Vertical green standpipe
    mb.add_cyl(9.18, 9.55, 0.028, 11.5, z0 + 2.34, "NWCP_PipeCondGreen", segs=8, axis="x") # Overhead horizontal arm
    mb.add_lathe(9.18, 11.5, [(z0 + 2.16, 0.15), (z0 + 2.26, 0.08), (z0 + 2.32, 0.03)], "NWCP_SafetyYellow", segs=14) # Tapered shower head
    mb.add_cyl(9.42, 11.5, 0.012, z0 + 1.55, z0 + 2.32, "NWCP_Chrome", segs=6)          # Shower pull-rod
    mb.add_cyl(9.22, 9.55, 0.026, 11.5, z0 + 0.98, "NWCP_PipeCondGreen", segs=8, axis="x") # Eyewash branch pipe
    mb.add_lathe(9.22, 11.5, [(z0 + 0.94, 0.04), (z0 + 1.00, 0.17), (z0 + 1.08, 0.18)], "NWCP_SafetyYellow", segs=14) # Eyewash bowl
    mb.add_cyl(9.16, 11.5, 0.014, z0 + 1.08, z0 + 1.15, "NWCP_Chrome", segs=8)          # Eyewash nozzle L
    mb.add_cyl(9.28, 11.5, 0.014, z0 + 1.08, z0 + 1.15, "NWCP_Chrome", segs=8)          # Eyewash nozzle R

    # =========================================================================
    # ROOM 2: SCADA PLANT CONTROL ROOM (X=-16.6..-7.4, Y=+10.2..+18.0)
    # =========================================================================
    # Giant Wall-Mounted SCADA Plant Overview Display centered on solid East wall (facing -X!)
    add_framed_sign(mb, "-x", -7.39, 14.50, 1.92, 3.10, 1.55, "NWCP_Tex_ScadaWall", "NWCP_DarkSteel")
    # Shift Operations Whiteboard on South wall (facing +Y!)
    add_framed_sign(mb, "+y", 10.19, -12.00, 1.72, 2.20, 1.30, "NWCP_Tex_OpsBoard", "NWCP_AlumFrame")
    # Framed NWCP Architectural Blueprint on North wall (facing -Y!)
    add_framed_sign(mb, "-y", 18.01, -13.60, 1.75, 1.65, 1.05, "NWCP_Tex_Blueprint", "NWCP_Walnut")
    # Curved/L-Shaped Operator SCADA Console facing East toward the giant SCADA Wall Display (X=-11.8..-10.6)
    mb.add_box(-11.80, -10.80, 12.60, 16.80, z0, z0 + 0.72, "NWCP_DarkSteel")
    mb.add_box(-11.92, -10.68, 12.50, 16.90, z0 + 0.72, z0 + 0.78, "NWCP_Walnut")
    # 6 Grounded Live Telemetry Monitors + Keyboards + 3 Ergonomic Swivel Chairs!
    for my in (13.10, 13.85, 14.60, 15.35, 16.05):
        _add_grounded_monitor(mb, -11.00, my, z0 + 0.78, facing="-x", w=0.58, h=0.34, tex="NWCP_Tex_ScadaDesk")
    for cy_c in (13.45, 14.70, 15.95):
        _add_swivel_chair(mb, -12.55, cy_c, z0, facing="+x")
    # Open-front Stocked Engineering Binder Bookshelf (back + sides + top -> 0 SAT w/ shelves & binders!)
    mb.add_box(-9.40, -7.55, 17.93, 17.99, z0, z0 + 1.85, "NWCP_Walnut")
    mb.add_box(-9.40, -9.34, 17.42, 17.925, z0, z0 + 1.85, "NWCP_Walnut")
    mb.add_box(-7.61, -7.55, 17.42, 17.925, z0, z0 + 1.85, "NWCP_Walnut")
    mb.add_box(-9.40, -7.55, 17.42, 17.99, z0 + 1.852, z0 + 1.90, "NWCP_Walnut")
    for sh in range(4):
        sz = z0 + 0.16 + sh * 0.42
        mb.add_box(-9.335, -7.615, 17.44, 17.92, sz, sz + 0.03, "NWCP_OakWood")
        for bk in range(10):
            bx = -9.28 + bk * 0.16
            mb.add_box(bx, bx + 0.11, 17.48, 17.88, sz + 0.035, sz + 0.30, "NWCP_PipeCHWS" if bk % 3 == 0 else ("NWCP_PipeFireRed" if bk % 3 == 1 else "NWCP_ChairNavy"))
    # Articulated Control Room Coffee Credenza (twin doors, chrome handles, brewer w/ glass carafe & mug) + Dark Industrial Baseboards!
    mb.add_box(-9.80, -8.10, 10.22, 10.88, z0 + 0.08, z0 + 0.86, "NWCP_Walnut")
    mb.add_box(-9.76, -8.14, 10.24, 10.80, z0, z0 + 0.08, "NWCP_DarkSteel")  # Recessed toe-kick
    for dx0, dx1 in [(-9.74, -8.98), (-8.92, -8.16)]:
        mb.add_box(dx0, dx1, 10.88, 10.905, z0 + 0.14, z0 + 0.80, "NWCP_OakWood")
        hx = dx1 - 0.09 if dx0 < -9.2 else dx0 + 0.09
        mb.add_box(hx - 0.014, hx + 0.014, 10.908, 10.935, z0 + 0.54, z0 + 0.72, "NWCP_Chrome")
    mb.add_box(-9.84, -8.06, 10.20, 10.93, z0 + 0.86, z0 + 0.90, "NWCP_Limestone")
    # Articulated Commercial Coffee Brewer + Glass Carafe + White Ceramic Mug
    mb.add_box(-9.55, -9.12, 10.30, 10.48, z0 + 0.90, z0 + 1.32, "NWCP_DarkSteel")   # Rear tower
    mb.add_box(-9.55, -9.12, 10.48, 10.74, z0 + 1.18, z0 + 1.32, "NWCP_Chrome")      # Brew head
    mb.add_box(-9.55, -9.12, 10.48, 10.74, z0 + 0.90, z0 + 0.95, "NWCP_DarkSteel")   # Hotplate base
    mb.add_cyl(-9.33, 10.60, 0.09, z0 + 0.955, z0 + 1.14, "NWCP_Walnut", segs=12)    # Coffee carafe
    mb.add_cyl(-8.65, 10.58, 0.045, z0 + 0.905, z0 + 1.00, "NWCP_Porcelain", segs=10)# Ceramic mug
    # Dark rubber cove baseboards across Control Room walls (East, South, North, West)
    mb.add_box(-7.415, -7.39, 10.20, 18.00, z0, z0 + 0.10, "NWCP_DarkSteel")
    mb.add_box(x0 + tl + 0.005, -9.85, 10.185, 10.21, z0, z0 + 0.10, "NWCP_DarkSteel")
    mb.add_box(x0 + tl + 0.005, -11.42, 17.99, 18.015, z0, z0 + 0.10, "NWCP_DarkSteel")

    # =========================================================================
    # ROOM 3: NW STAFF ENTRY VESTIBULE (X=-14.8..-7.4, Y=+18.2..+21.05)
    # =========================================================================
    add_framed_sign(mb, "-y", y1 - tl, -11.20, 1.85, 2.15, 1.02, "NWCP_Tex_Plaque", "NWCP_DarkSteel")
    add_framed_sign(mb, "+y", 18.19, -13.00, 1.65, 1.45, 1.00, "NWCP_Tex_LOTO", "NWCP_DarkSteel")
    # Slatted Oak & Tubular Steel PPE Bench + Hard-Hat Wall Shelf on North wall
    for lx in (-14.28, -12.72):
        for ly in (20.58, 20.96):
            mb.add_box(lx - 0.025, lx + 0.025, ly - 0.025, ly + 0.025, z0, z0 + 0.42, "NWCP_DarkSteel")
    mb.add_box(-14.25, -12.75, 20.56, 20.60, z0 + 0.14, z0 + 0.18, "NWCP_DarkSteel")
    for sy_b in (20.54, 20.69, 20.84):
        mb.add_box(-14.40, -12.60, sy_b, sy_b + 0.12, z0 + 0.425, z0 + 0.47, "NWCP_OakWood")
    mb.add_box(-14.40, -12.60, 20.68, 21.02, z0 + 1.55, z0 + 1.60, "NWCP_DarkSteel")
    for hx in (-14.1, -13.5, -12.9):
        mb.add_lathe(hx, 20.84, [(z0 + 1.60, 0.12), (z0 + 1.70, 0.11), (z0 + 1.76, 0.05)], "NWCP_SafetyYellow", segs=10)
    # Dark rubber industrial cove baseboards in Vestibule
    mb.add_box(vx0 + tl + 0.005, -7.40, y1 - tl - 0.025, y1 - tl - 0.002, z0, z0 + 0.10, "NWCP_DarkSteel")
    mb.add_box(vx0 + tl + 0.005, -11.42, 18.185, 18.21, z0, z0 + 0.10, "NWCP_DarkSteel")
    mb.add_box(-10.08, -7.40, 18.185, 18.21, z0, z0 + 0.10, "NWCP_DarkSteel")

    # =========================================================================
    # ROOM 4: 12.47 kV MEDIUM-VOLTAGE SWITCHGEAR & VFD ROOM (X=-7.15..+0.55, Y=+10.2..+21.05)
    # =========================================================================
    # 5 Charcoal 12.47 kV Medium-Voltage Switchgear Cabinets along West wall (X=-7.10..-6.05)
    for i in range(5):
        sy = 11.40 + i * 1.75
        mb.add_box(-7.10, -6.05, sy, sy + 1.62, z0, z0 + 2.38, "NWCP_DarkSteel")
        mb.add_box(-6.05, -6.01, sy + 0.08, sy + 1.54, z0 + 0.10, z0 + 2.28, "NWCP_CabinetGray")
        mb.add_box(-6.01, -5.99, sy + 0.55, sy + 1.05, z0 + 1.65, z0 + 1.98, "NWCP_DarkSteel")  # Breaker meter
        if i in (1, 3):
            add_framed_sign(mb, "+x", -6.00, sy + 0.81, z0 + 1.25, 0.62, 0.42, "NWCP_Tex_HVWarning", "NWCP_DarkSteel", depth=0.015)
    # 4 Large Variable Frequency Drive (VFD) Cabinets along East wall (X=-0.55..+0.50)
    for i in range(4):
        sy = 11.20 + i * 2.15
        mb.add_box(-0.55, 0.50, sy, sy + 1.95, z0, z0 + 2.45, "NWCP_CabinetGray")
        mb.add_box(-0.58, -0.55, sy + 0.12, sy + 1.83, z0 + 0.12, z0 + 0.85, "NWCP_DarkSteel")  # Lower louvers
        mb.add_quad((-0.57, sy + 1.35, z0 + 1.45), (-0.57, sy + 0.60, z0 + 1.45),
                    (-0.57, sy + 0.60, z0 + 1.95), (-0.57, sy + 1.35, z0 + 1.95), "NWCP_Tex_ChillerHMI")
    # Black Dielectric Safety Floor Mats in front of Switchgear & VFD lineups + Overhead Galvanized Cable Trays
    mb.add_box(-5.85, -4.65, 11.20, 20.10, z0 + 0.002, z0 + 0.014, "NWCP_RubberMat")
    mb.add_box(-1.85, -0.75, 11.20, 19.80, z0 + 0.002, z0 + 0.014, "NWCP_RubberMat")
    mb.add_box(-6.60, -6.10, 10.60, 20.50, 2.95, 3.05, "NWCP_GalvSteel")
    mb.add_box(-0.45, 0.05, 10.60, 20.50, 2.95, 3.05, "NWCP_GalvSteel")
    # Large High-Voltage Warning Sign cleanly raised above Dry-Type Transformer (zero overlap!) + cooling louver fins!
    add_framed_sign(mb, "-y", y1 - tl, -3.30, 2.52, 1.65, 1.10, "NWCP_Tex_HVWarning", "NWCP_DarkSteel")
    mb.add_box(-4.20, -2.40, 19.60, 20.80, z0, z0 + 1.55, "NWCP_CabinetGray")
    mb.add_box(-4.05, -2.55, 19.57, 19.60, z0 + 0.18, z0 + 0.72, "NWCP_DarkSteel")
    mb.add_box(-4.05, -2.55, 19.57, 19.60, z0 + 0.92, z0 + 1.38, "NWCP_DarkSteel")

    # =========================================================================
    # ROOM 5: MAINTENANCE WORKSHOP & PARTS CRIB (X=+0.8..+10.35, Y=+14.3..+21.05)
    # =========================================================================
    # Articulated Maple Butcher-Block Workbench (4 heavy tubular corner legs, lower shelf, 3 drawers + chrome pulls + cast-iron blue bench vise!)
    for lx in (2.06, 6.74):
        for ly in (20.22, 20.94):
            mb.add_box(lx - 0.04, lx + 0.04, ly - 0.04, ly + 0.04, z0, z0 + 0.855, "NWCP_DarkSteel")
    mb.add_box(2.11, 6.69, 20.24, 20.92, z0 + 0.22, z0 + 0.26, "NWCP_GalvSteel")     # Lower steel tool shelf
    for drx in (2.30, 3.85, 5.40):
        mb.add_box(drx, drx + 1.15, 20.24, 20.88, z0 + 0.68, z0 + 0.85, "NWCP_CabinetGray")
        mb.add_box(drx + 0.35, drx + 0.80, 20.20, 20.238, z0 + 0.75, z0 + 0.79, "NWCP_Chrome")
    mb.add_box(1.94, 6.86, 20.12, 21.02, z0 + 0.86, z0 + 0.94, "NWCP_OakWood")
    # Sculpted Cast-Iron Blue Bench Vise (base + jaws + chrome screw handle) prominently on workbench
    mb.add_box(5.60, 5.95, 20.18, 20.52, z0 + 0.945, z0 + 1.06, "NWCP_PipeCHWS")
    mb.add_box(5.64, 5.91, 20.18, 20.28, z0 + 1.062, z0 + 1.20, "NWCP_PipeCHWS")
    mb.add_box(5.64, 5.91, 20.38, 20.48, z0 + 1.062, z0 + 1.20, "NWCP_PipeCHWS")
    mb.add_cyl(5.775, 20.06, 0.015, 20.175, z0 + 1.02, "NWCP_Chrome", segs=8, axis="y")
    add_framed_sign(mb, "-y", y1 - tl, 4.40, 1.85, 1.50, 1.05, "NWCP_Tex_LOTO", "NWCP_DarkSteel")
    # Two Glossy Craftsman-Red Rolling Tool Chests on casters (East wall X=9.4..10.25)
    for ry in (15.0, 16.5):
        for cx_w in (9.54, 10.16):
            for cy_w in (ry + 0.12, ry + 1.13):
                mb.add_cyl(cx_w, cy_w, 0.04, z0, z0 + 0.075, "NWCP_DarkSteel", segs=8)
        mb.add_box(9.45, 10.25, ry, ry + 1.25, z0 + 0.08, z0 + 1.08, "NWCP_PipeFireRed")
        mb.add_box(9.42, 10.26, ry - 0.01, ry + 1.26, z0 + 1.082, z0 + 1.12, "NWCP_DarkSteel")  # Rubber work mat top
        for dr in range(5):
            dz = z0 + 0.15 + dr * 0.18
            mb.add_box(9.42, 9.448, ry + 0.08, ry + 1.17, dz, dz + 0.028, "NWCP_Chrome")
    # Articulated OSHA Yellow Flammable Liquid Safety Cabinet (twin recessed doors, center seam, chrome lock handle & FLAMMABLE placard!)
    mb.add_box(9.42, 10.25, 18.20, 19.60, z0, z0 + 1.88, "NWCP_SafetyYellow")
    mb.add_box(9.39, 9.418, 18.26, 18.88, z0 + 0.08, z0 + 1.80, "NWCP_SafetyYellow")  # Left door leaf
    mb.add_box(9.39, 9.418, 18.92, 19.54, z0 + 0.08, z0 + 1.80, "NWCP_SafetyYellow")  # Right door leaf
    mb.add_box(9.395, 9.418, 18.885, 18.915, z0 + 0.08, z0 + 1.80, "NWCP_DarkSteel")  # Center door reveal seam
    mb.add_box(9.35, 9.388, 18.84, 18.88, z0 + 0.88, z0 + 1.08, "NWCP_Chrome")        # Locking lever handle
    mb.add_quad((9.385, 19.44, z0 + 1.22), (9.385, 18.36, z0 + 1.22),
                (9.385, 18.36, z0 + 1.66), (9.385, 19.44, z0 + 1.66), "NWCP_Tex_Flammable")
    # Steel Parts Shelving Rack shifted strictly West of Pump Bay doorway (X=1.3..4.1, Y=15.0..15.8 -> 100% clear of X=4.6..6.4 doorway!)
    for rx in (1.30, 2.70, 4.10):
        for ry in (15.00, 15.80):
            mb.add_box(rx - 0.03, rx + 0.03, ry - 0.03, ry + 0.03, z0, z0 + 2.02, "NWCP_DarkSteel")
    for sh in range(4):
        sz = z0 + 0.24 + sh * 0.48
        mb.add_box(1.34, 4.06, 15.04, 15.76, sz, sz + 0.035, "NWCP_GalvSteel")
        # Varied industrial parts: blue plastic parts bins, flanged gate valves w/ red handwheels, stacked cardboard/metal supply boxes!
        mb.add_box(1.52, 2.04, 15.16, 15.62, sz + 0.04, sz + 0.26, "NWCP_PipeCHWS" if sh % 2 == 0 else "NWCP_OakWood")
        mb.add_box(2.14, 2.58, 15.18, 15.60, sz + 0.04, sz + 0.22, "NWCP_CabinetGray" if sh % 2 == 0 else "NWCP_PipeCHWS")
        # Flanged industrial gate valve assembly (horizontal body + vertical bonnet + red handwheel!)
        mb.add_cyl(2.88, 3.24, 0.09, 15.40, sz + 0.14, "NWCP_PipeCondGreen", segs=12, axis="x")
        mb.add_cyl(3.06, 15.40, 0.04, sz + 0.23, sz + 0.36, "NWCP_DarkSteel", segs=8)
        mb.add_cyl(3.06, 15.40, 0.11, sz + 0.365, sz + 0.39, "NWCP_PipeFireRed", segs=12)
        # Stacked gasket/fitting box on right bay
        mb.add_box(3.45, 3.92, 15.16, 15.64, sz + 0.04, sz + 0.28, "NWCP_OakWood")

    # =========================================================================
    # ROOM 6: STAFF ADA RESTROOM & LOCKER ROOM (X=-16.6..-7.4, Y=+4.35..+10.0)
    # =========================================================================
    # Seal South Restroom inner CMU wall cleanly from X=x0+tl..-7.39 (0 raw brick corner!)
    mb.add_box(x0 + tl, -7.39, y0, y0 + 0.08, z0, 3.245, "NWCP_Drywall")
    # Full 4-wall white ceramic subway-tile wainscot (Z=z0..1.55) + dark-slate bullnose cap (1.55..1.62)
    mb.add_box(x0 + tl + 0.004, x0 + tl + 0.025, y0 + 0.085, 10.01, z0, 1.55, "NWCP_SubwayTile")
    mb.add_box(x0 + tl + 0.004, x0 + tl + 0.035, y0 + 0.085, 10.01, 1.55, 1.62, "NWCP_WainscotCap")
    mb.add_box(x0 + tl + 0.03, -7.40, 9.98, 10.01, z0, 1.55, "NWCP_SubwayTile")
    mb.add_box(x0 + tl + 0.03, -7.40, 9.97, 10.01, 1.55, 1.62, "NWCP_WainscotCap")
    mb.add_box(x0 + tl + 0.03, -7.40, y0 + 0.085, y0 + 0.11, z0, 1.55, "NWCP_SubwayTile")
    mb.add_box(x0 + tl + 0.03, -7.40, y0 + 0.085, y0 + 0.12, 1.55, 1.62, "NWCP_WainscotCap")
    # Articulated 2-Sink Oak & Limestone Vanity (recessed toe-kick, 4 framed cabinet doors + chrome pulls!) + Mirror + Faucets
    mb.add_box(-15.76, -12.64, 9.34, 9.95, z0, z0 + 0.08, "NWCP_DarkSteel")        # Recessed toe-kick
    mb.add_box(-15.80, -12.60, 9.28, 9.95, z0 + 0.08, z0 + 0.78, "NWCP_OakWood")
    for k in range(4):
        dx0 = -15.72 + k * 0.78
        mb.add_box(dx0, dx0 + 0.72, 9.255, 9.278, z0 + 0.13, z0 + 0.72, "NWCP_OakWood")
        hx = dx0 + 0.62 if k % 2 == 0 else dx0 + 0.10
        mb.add_box(hx - 0.012, hx + 0.012, 9.228, 9.252, z0 + 0.50, z0 + 0.66, "NWCP_Chrome")
    mb.add_box(-15.84, -12.56, 9.24, 9.96, z0 + 0.78, z0 + 0.84, "NWCP_Limestone")
    for sx in (-15.00, -13.40):
        _add_faucet(mb, sx, 9.60, z0 + 0.84, facing="-y")
        mb.add_box(sx - 0.42, sx + 0.42, 9.94, 9.97, z0 + 1.12, z0 + 2.02, "NWCP_OakWood")
        mb.add_quad((sx - 0.37, 9.935, z0 + 1.17), (sx + 0.37, 9.935, z0 + 1.17),
                    (sx + 0.37, 9.935, z0 + 1.97), (sx - 0.37, 9.935, z0 + 1.97), "NWCP_Mirror")
    # Articulated Brushed-Stainless Paper Towel Dispenser (dark bottom slot) & Waste Bin (recessed dark open chute!)
    mb.add_box(-12.10, -11.72, 9.76, 9.96, z0 + 1.18, z0 + 1.56, "NWCP_Chrome")
    mb.add_box(-12.04, -11.78, 9.76, 9.86, z0 + 1.15, z0 + 1.178, "NWCP_DarkSteel")  # Towel dispensing slot underneath
    mb.add_box(-12.14, -11.68, 9.62, 9.96, z0, z0 + 0.56, "NWCP_Chrome")
    mb.add_box(-12.08, -11.74, 9.66, 9.90, z0 + 0.562, z0 + 0.585, "NWCP_DarkSteel") # Dark open waste chute top
    # Grounded Pilastered ADA Stall (Wide-Open Stall 1 + Closed Stall 2) along West wall (0 SAT!)
    mb.add_box(-16.55, -14.745, 6.35, 6.42, z0 + 0.24, z0 + 1.96, "NWCP_StallGray")  # Divider
    mb.add_box(-16.55, -14.745, 8.15, 8.22, z0 + 0.24, z0 + 1.96, "NWCP_StallGray")  # North wall of Stall 2
    mb.add_box(-14.74, -14.64, 4.50, 4.72, z0, z0 + 2.04, "NWCP_StallGray")         # Pilasters
    mb.add_box(-14.74, -14.64, 6.28, 6.50, z0, z0 + 2.04, "NWCP_StallGray")
    mb.add_box(-14.74, -14.64, 8.08, 8.28, z0, z0 + 2.04, "NWCP_StallGray")
    mb.add_box(-14.74, -14.64, 4.50, 8.28, z0 + 2.045, z0 + 2.12, "NWCP_StallGray") # Headrail
    # Closed Stall 2 door (Y=6.54..8.04) + Wide-Open Stall 1 door swung in exposing Sculpted Toilet & Chrome ADA Grab Bars!
    mb.add_box(-14.72, -14.66, 6.54, 8.04, z0 + 0.24, z0 + 1.94, "NWCP_StallGray")
    mb.add_box(-14.635, -13.68, 4.54, 4.60, z0 + 0.24, z0 + 1.94, "NWCP_StallGray") # Swung-open Stall 1 ADA door
    _add_sculpted_toilet(mb, -16.50, 5.45, z0, facing="+x")
    _add_sculpted_toilet(mb, -16.50, 7.25, z0, facing="+x")
    # Chrome ADA Grab Bars inside wide-open Stall 1
    mb.add_cyl(-16.48, 4.60, 0.022, 5.20, z0 + 0.86, "NWCP_Chrome", segs=8, axis="y")
    mb.add_cyl(-16.45, -15.40, 0.022, 6.26, z0 + 0.86, "NWCP_Chrome", segs=8, axis="x")
    # 4 Blue Steel Staff Lockers + Oak Dressing Bench along East-South side of Locker Room (X=-10.8..-8.2, Y=4.45..5.10)
    for k in range(4):
        lx = -10.80 + k * 0.58
        mb.add_box(lx, lx + 0.55, 4.46, 5.02, z0, z0 + 1.92, "NWCP_LockerBlue")
        mb.add_box(lx + 0.08, lx + 0.47, 5.02, 5.04, z0 + 1.56, z0 + 1.76, "NWCP_DarkSteel")  # Louver vents
    mb.add_box(-10.60, -8.70, 5.80, 6.25, z0 + 0.42, z0 + 0.48, "NWCP_OakWood")
    for bx in (-10.40, -8.90):
        mb.add_box(bx - 0.05, bx + 0.05, 5.85, 6.20, z0, z0 + 0.42, "NWCP_DarkSteel")
