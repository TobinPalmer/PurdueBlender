"""High-Bay Main Chiller Hall: 4x 3,500-ton centrifugal chillers, 15-ton overhead crane, catwalk, ANSI piping & trusses."""
import math
from nwcp_core import (
    X_W, X_E, X_N, Y_S, Y_M, z_south_roof,
    add_beveled_box, add_framed_sign,
)
from nwcp_exterior import TW, SOUTH_WINS, SOUTH_OVERHEAD, WEST_HIGH_WINS, CLERESTORY


def _add_curved_liner_x(mb, x0, x1, y_a, y_b, z_bot, segs=16):
    """Interior off-white CMU curved gable liner inside South High Bay (0 raw brick indoors, 0 SAT!)."""
    dy = (y_b - y_a) / segs
    for i in range(segs):
        ya, yb = y_a + i * dy, y_a + (i + 1) * dy
        za, zb = z_south_roof(ya) - 0.24, z_south_roof(yb) - 0.24
        p = [
            (x0, ya, z_bot), (x1, ya, z_bot), (x1, yb, z_bot), (x0, yb, z_bot),
            (x0, ya, za),    (x1, ya, za),    (x1, yb, zb),    (x0, yb, zb),
        ]
        mb.add_quad(p[0], p[3], p[2], p[1], "NWCP_CMU")
        mb.add_quad(p[4], p[5], p[6], p[7], "NWCP_CMU")
        mb.add_quad(p[3], p[0], p[4], p[7], "NWCP_CMU")
        mb.add_quad(p[1], p[2], p[6], p[5], "NWCP_CMU")
        if i == 0:
            mb.add_quad(p[0], p[1], p[5], p[4], "NWCP_CMU")
        if i == segs - 1:
            mb.add_quad(p[2], p[3], p[7], p[6], "NWCP_CMU")


def _add_centrifugal_chiller(mb, cx, cy, z0, unit_num):
    """Monumental 3,500-ton York-style centrifugal water chiller on concrete housekeeping pad (0 SAT!)."""
    # Beveled concrete housekeeping pad (4.2m wide x 6.4m long x 0.20m tall)
    add_beveled_box(mb, cx - 2.10, cx + 2.10, cy - 3.20, cy + 3.20, z0, z0 + 0.20, 0.04, "NWCP_Concrete")
    zp = z0 + 0.20
    # Dual heavy steel cradle saddles supporting evaporator (West) & condenser (East) barrels
    for sy in (cy - 2.10, cy + 2.10):
        mb.add_box(cx - 1.55, cx + 1.55, sy - 0.14, sy + 0.14, zp, zp + 0.52, "NWCP_DarkSteel")
    # Evaporator pressure vessel (West barrel, insulated Chiller Blue, r=0.68m, length 5.2m)
    mb.add_cyl(cx - 0.82, cy - 2.60, 0.68, cy + 2.60, zp + 1.15, "NWCP_ChillerBlue", segs=16, axis="y")
    mb.add_cyl(cx - 0.82, cy - 2.86, 0.72, cy - 2.61, zp + 1.15, "NWCP_DarkSteel", segs=16, axis="y")
    mb.add_cyl(cx - 0.82, cy + 2.61, 0.72, cy + 2.86, zp + 1.15, "NWCP_DarkSteel", segs=16, axis="y")
    # Condenser pressure vessel (East barrel, heavy industrial blue-steel, r=0.62m, length 5.2m)
    mb.add_cyl(cx + 0.82, cy - 2.60, 0.62, cy + 2.60, zp + 1.10, "NWCP_ChillerBlue", segs=16, axis="y")
    mb.add_cyl(cx + 0.82, cy - 2.84, 0.66, cy - 2.61, zp + 1.10, "NWCP_DarkSteel", segs=16, axis="y")
    mb.add_cyl(cx + 0.82, cy + 2.61, 0.66, cy + 2.84, zp + 1.10, "NWCP_DarkSteel", segs=16, axis="y")
    # Elevated Centrifugal Compressor Volute + Hermetic Drive Motor perched cleanly on steel stanchions above barrels
    mb.add_box(cx - 0.16, cx + 0.16, cy - 1.50, cy + 1.50, zp + 0.53, zp + 2.02, "NWCP_DarkSteel")
    mb.add_cyl(cx, cy - 1.30, 0.56, cy + 0.35, zp + 2.58, "NWCP_CabinetGray", segs=16, axis="y")  # Drive motor
    mb.add_cyl(cx, cy + 0.38, 0.72, cy + 1.25, zp + 2.68, "NWCP_ChillerBlue", segs=16, axis="y")  # Volute scroll
    # Refrigerant discharge pipe bridging compressor to condenser + suction crossover
    mb.add_cyl(cx + 0.10, cx + 0.82, 0.16, cy + 0.80, zp + 2.05, "NWCP_GalvSteel", segs=10, axis="x")
    mb.add_cyl(cx - 0.82, cx - 0.10, 0.16, cy - 0.30, zp + 2.05, "NWCP_GalvSteel", segs=10, axis="x")
    # Local Operator Touchscreen PLC Control Pedestal at South front of chiller (facing -Y toward South aisle!)
    mb.add_box(cx - 0.45, cx + 0.45, cy - 3.12, cy - 2.92, zp, zp + 1.72, "NWCP_CabinetGray")
    mb.add_quad((cx - 0.36, cy - 3.132, zp + 1.02), (cx + 0.36, cy - 3.132, zp + 1.02),
                (cx + 0.36, cy - 3.132, zp + 1.56), (cx - 0.36, cy - 3.132, zp + 1.56), "NWCP_Tex_ChillerHMI")
    # Vertical color-coded ANSI chilled-water (CHWS blue, CHWR cyan) & condenser-water (green) pipe risers up to Z=5.10m!
    # CHWS Supply riser (Safety Blue, from South-West of evaporator up to overhead CHWS header at Z=5.15m)
    mb.add_cyl(cx - 0.82, cy + 1.55, 0.18, zp + 1.84, 5.10, "NWCP_PipeCHWS", segs=12)
    mb.add_cyl(cx - 0.82, cy + 1.55, 0.26, zp + 2.65, zp + 2.77, "NWCP_SafetyYellow", segs=12)  # Flanged butterfly valve
    # CHWR Return riser (Light Cyan, from North-West of evaporator up to overhead CHWR header at Z=4.55m)
    mb.add_cyl(cx - 0.82, cy + 2.20, 0.18, zp + 1.84, 4.50, "NWCP_PipeCHWR", segs=12)
    mb.add_cyl(cx - 0.82, cy + 2.20, 0.26, zp + 2.65, zp + 2.77, "NWCP_SafetyYellow", segs=12)
    # Condenser Supply/Return risers (Emerald Green, from East condenser barrel up to overhead CWS header at Z=5.65m)
    mb.add_cyl(cx + 0.82, cy + 1.55, 0.18, zp + 1.74, 5.55, "NWCP_PipeCondGreen", segs=12)
    mb.add_cyl(cx + 0.82, cy + 1.55, 0.26, zp + 2.65, zp + 2.77, "NWCP_PipeFireRed", segs=12)
    mb.add_cyl(cx + 0.82, cy + 2.20, 0.18, zp + 1.74, 5.10, "NWCP_PipeCondGreen", segs=12)


def build_chiller_hall(mb):
    """Build the complete walkable High-Bay Chiller Hall (South Bay, X=-16.65..20.15, Y=-18.18..3.90)."""
    x0, x1 = X_W + TW + 0.01, X_E - TW - 0.01   # -16.73 .. +20.22
    y0, y1 = Y_S + TW + 0.01, Y_M - TW - 0.01   # -18.26 .. +3.96
    z0 = 0.08  # Glossy industrial epoxy concrete floor slab (strictly above exterior ground 0.00!)
    mb.add_box(x0 + 0.09, x1 - 0.09, y0 + 0.09, y1 - 0.09, 0.0, z0, "NWCP_EpoxyFloor")

    # 1. INTERIOR PAINTED OFF-WHITE CMU PERIMETER LINERS (0 raw exterior brick indoors, 0 blocked glazing!)
    tl = 0.085
    # South CMU liner punched cleanly around BOTH 6x5 windows & central overhead truck door
    od_a, od_b, od_z0, od_z1 = SOUTH_OVERHEAD
    mb.add_box(x0 + tl, od_a, y0, y0 + tl, z0, 1.20, "NWCP_CMU")
    mb.add_box(od_b, x1 - tl, y0, y0 + tl, z0, 1.20, "NWCP_CMU")
    for xa, xb in [(x0 + tl, -14.20), (-7.40, od_a), (od_b, 9.20), (16.00, x1 - tl)]:
        mb.add_box(xa, xb, y0, y0 + tl, 1.20, 7.20, "NWCP_CMU")
    mb.add_box(od_a, od_b, y0, y0 + tl, od_z1, 7.20, "NWCP_CMU")
    for (wa, wb, za, zb, _, _) in SOUTH_WINS:
        mb.add_box(wa, wb, y0, y0 + tl, zb, 7.20, "NWCP_CMU")
    # West CMU liner punched cleanly around ALL 3 tall 4x5 windows + curved gable liner above 5.80m
    mb.add_box(x0, x0 + tl, y0, y1, z0, 1.20, "NWCP_CMU")
    for ya, yb in [(y0, -15.40), (-11.80, -7.80), (-4.20, -0.60), (3.00, y1)]:
        mb.add_box(x0, x0 + tl, ya, yb, 1.20, 5.80, "NWCP_CMU")
    _add_curved_liner_x(mb, x0, x0 + tl, y0, y1, 5.80, segs=16)
    # East CMU liner (full curved gable wall)
    mb.add_box(x1 - tl, x1, y0, y1, z0, 5.80, "NWCP_CMU")
    _add_curved_liner_x(mb, x1 - tl, x1, y0, y1, 5.80, segs=16)
    # North Chiller Hall separation wall at Y = y1 (solid CMU behind Restroom — NO restroom window! Open corridor & Pump Bay passages!)
    mb.add_box(x0 + tl, -6.80, y1 - tl, y1, z0, 7.25, "NWCP_CMU")
    mb.add_box(-6.80, -4.80, y1 - tl, y1, 2.60, 7.25, "NWCP_CMU")
    mb.add_box(-4.80, 2.40, y1 - tl, y1, z0, 7.25, "NWCP_CMU")
    mb.add_box(2.40, 6.40, y1 - tl, y1, 3.40, 7.25, "NWCP_CMU")
    mb.add_box(6.40, x1 - tl, y1 - tl, y1, z0, 7.25, "NWCP_CMU")
    # Clerestory side pilasters inside Chiller Hall (X_W..ca and cb..X_E above Z=7.25 -> clean CMU framing!)
    ca, cb, cz0, cz1, _, _ = CLERESTORY
    mb.add_box(x0 + tl, ca, y1 - tl, y1, 7.25, 10.55, "NWCP_CMU")
    mb.add_box(cb, x1 - tl, y1 - tl, y1, 7.25, 10.55, "NWCP_CMU")

    # 2. EXPOSED WHITE CURVED STEEL BOWSTRING ROOF TRUSSES & SUSPENDED HIGH-BAY LED LUMINAIRES
    for tx in (-13.5, -8.0, -2.5, 3.0, 8.5, 14.0, 18.0):
        # Curved top chord hugging roof underside + horizontal bottom chord at Z=7.05m + vertical truss webs
        mb.add_box(tx - 0.11, tx + 0.11, y0 + 0.15, y1 - 0.15, 6.95, 7.15, "NWCP_SteelWhite")
        for wy in (-15.0, -11.0, -7.0, -3.0, 1.0):
            zt = z_south_roof(wy) - 0.25
            if zt > 7.22:
                mb.add_box(tx - 0.07, tx + 0.07, wy - 0.07, wy + 0.07, 7.16, zt, "NWCP_SteelWhite")
        # Suspended High-Bay LED Luminaires hanging cleanly on stems from bottom truss chord (visible glowing fixtures!)
        for ly in (-14.0, -7.0, -0.5):
            mb.add_cyl(tx, ly, 0.018, 6.66, 6.94, "NWCP_GalvSteel", segs=6)
            mb.add_box(tx - 0.28, tx + 0.28, ly - 0.55, ly + 0.55, 6.58, 6.66, "NWCP_DarkSteel")
            mb.add_box(tx - 0.24, tx + 0.24, ly - 0.50, ly + 0.50, 6.56, 6.58, "NWCP_TrofferEmit")

    # 3. 4 MONUMENTAL 3,500-TON CENTRIFUGAL WATER CHILLERS (#1..#4) ALONG MAIN CHILLER HALL FLOOR!
    chiller_xs = [-11.8, -3.2, 5.8, 14.4]
    for idx, cx in enumerate(chiller_xs, 1):
        _add_centrifugal_chiller(mb, cx, -8.2, z0, idx)

    # 4. OVERHEAD ANSI COLOR-CODED 24-INCH CHILLED & CONDENSER WATER HEADER GALLERY (Y = -6.8..-5.6, Z = 4.50..5.65m)
    mb.add_cyl(-13.8, 18.2, 0.24, -6.65, 5.15, "NWCP_PipeCHWS", segs=14, axis="x")      # Main CHWS Safety-Blue header
    mb.add_cyl(-13.8, 18.2, 0.24, -6.00, 4.55, "NWCP_PipeCHWR", segs=14, axis="x")      # Main CHWR Cyan header
    mb.add_cyl(-13.8, 18.2, 0.24, -5.30, 5.60, "NWCP_PipeCondGreen", segs=14, axis="x") # Main Condenser Green header
    # Branch manifolds running North from headers through wall into Pump Bay and dropping cleanly down into Pump Bay headers!
    mb.add_cyl(3.2, -6.60, 0.20, 7.52, 5.15, "NWCP_PipeCHWS", segs=12, axis="y")
    mb.add_cyl(3.2, 7.52, 0.19, 3.72, 5.15, "NWCP_PipeCHWS", segs=12)
    mb.add_cyl(4.6, -5.95, 0.20, 7.52, 4.55, "NWCP_PipeCHWR", segs=12, axis="y")
    mb.add_cyl(4.6, 7.52, 0.19, 3.72, 4.55, "NWCP_PipeCHWR", segs=12)
    mb.add_cyl(5.6, -5.25, 0.20, 11.72, 5.60, "NWCP_PipeCondGreen", segs=12, axis="y")
    mb.add_cyl(5.6, 11.72, 0.19, 3.72, 5.60, "NWCP_PipeCondGreen", segs=12)

    # 5. 15-TON SAFETY-YELLOW DOUBLE-GIRDER OVERHEAD BRIDGE CRANE (Spanning full Chiller Hall at Z=6.05..6.60m!)
    # Steel crane runway rails along South (Y=-17.75) & North (Y=+3.45) walls on structural steel columns
    for ry in (-17.75, 3.45):
        mb.add_box(x0 + 0.14, x1 - 0.14, ry - 0.16, ry + 0.16, 5.75, 6.02, "NWCP_DarkSteel")
        for col_x in (-15.6, -7.2, 1.2, 9.6, 18.8):
            if ry < 0 and (-14.4 < col_x < -7.2 or -4.4 < col_x < 0.6 or 9.0 < col_x < 16.2):
                continue  # Keep strictly clear of South windows & overhead truck door!
            mb.add_box(col_x - 0.14, col_x + 0.14, ry - 0.14, ry + 0.14, z0, 5.74, "NWCP_DarkSteel")
    # Double-girder safety-yellow bridge spanning North-South at X = 0.8..2.6m (prominently visible across Chiller Hall!)
    for gx in (0.95, 2.35):
        mb.add_box(gx - 0.18, gx + 0.18, -17.65, 3.35, 6.04, 6.66, "NWCP_SafetyYellow")
    # Crisp UNMIRRORED crane capacity stencil banner mounted on West face of West girder (facing -X, left->right!)
    mb.add_quad((0.76, -4.0, 6.12), (0.76, -12.0, 6.12), (0.76, -12.0, 6.58), (0.76, -4.0, 6.58), "NWCP_Tex_CraneBanner")
    # Motorized hoist trolley, cable drum & hanging lifting hook at Y = -8.2m
    mb.add_box(0.85, 2.45, -9.20, -7.20, 6.67, 6.90, "NWCP_DarkSteel")
    mb.add_cyl(1.65, -8.20, 0.24, 5.55, 6.02, "NWCP_DarkSteel", segs=12)
    mb.add_cyl(1.65, -8.20, 0.03, 4.40, 5.54, "NWCP_GalvSteel", segs=8)
    mb.add_box(1.48, 1.82, -8.35, -8.05, 4.10, 4.40, "NWCP_SafetyYellow")

    # 6. ELEVATED GALVANIZED STEEL MAINTENANCE CATWALK & ACCESS STAIRCASE (East Bay X=+7.2..+19.2 -> 100% CLEAR of EXIT door, Piping Chart & Pipe Branches!)
    mb.add_box(7.2, 15.2, 1.65, 3.25, 3.35, 3.48, "NWCP_GalvSteel")
    for cx_p in (7.4, 11.3, 15.0):
        mb.add_box(cx_p - 0.08, cx_p + 0.08, 1.72, 1.88, z0, 3.34, "NWCP_DarkSteel")
        mb.add_cyl(cx_p, 1.72, 0.028, 3.49, 4.55, "NWCP_SafetyYellow", segs=8)
    # Continuous safety-yellow top & mid handrails along catwalk front + West return rail
    mb.add_cyl(7.35, 15.05, 0.028, 1.72, 4.55, "NWCP_SafetyYellow", segs=8, axis="x")
    mb.add_cyl(7.35, 15.05, 0.024, 1.72, 4.02, "NWCP_SafetyYellow", segs=8, axis="x")
    mb.add_cyl(7.35, 1.72, 0.028, 3.22, 4.55, "NWCP_SafetyYellow", segs=8, axis="y")
    mb.add_cyl(7.35, 1.72, 0.024, 3.22, 4.02, "NWCP_SafetyYellow", segs=8, axis="y")
    mb.add_box(7.2, 15.2, 1.65, 1.70, 3.49, 3.62, "NWCP_SafetyYellow")  # Kickplate toe-board
    # Sloped 14-tread industrial steel access stair ascending East-to-West from X=19.2 up to catwalk at X=15.2 (100% clear of all doors & signage!)
    for st in range(14):
        sx = 19.10 - st * 0.28
        sz = z0 + (st + 1) * ((3.42 - z0) / 14.0)
        mb.add_box(sx - 0.24, sx, 1.80, 3.10, sz - 0.04, sz, "NWCP_GalvSteel")
    mb.add_quad((15.20, 1.75, 3.38), (19.25, 1.75, z0), (19.25, 1.75, z0 + 0.17), (15.20, 1.75, 3.55), "NWCP_DarkSteel")
    mb.add_quad((15.20, 1.75, 4.44), (19.25, 1.75, z0 + 0.96), (19.25, 1.75, z0 + 1.02), (15.20, 1.75, 4.50), "NWCP_SafetyYellow")

    # 7. SOUTH ROLL-UP TRUCK BAY STAGING ZONE, SAFETY STRIPING, PALLET JACK, CRATE & WALL SIGNAGE!
    # Safety-yellow epoxy floor staging box lines inside South overhead door (-4.2..+0.4, Y=-17.8..-13.6)
    mb.add_box(-4.40, 0.60, -13.68, -13.56, z0 + 0.002, z0 + 0.008, "NWCP_SafetyYellow")
    mb.add_box(-4.40, -4.28, -17.80, -13.69, z0 + 0.002, z0 + 0.008, "NWCP_SafetyYellow")
    mb.add_box(0.48, 0.60, -17.80, -13.69, z0 + 0.002, z0 + 0.008, "NWCP_SafetyYellow")
    # Spare Chiller Impeller Wooden Crate + Orange Hydraulic Pallet Jack in staging bay
    mb.add_box(-1.60, -0.35, -15.80, -14.70, z0, z0 + 0.95, "NWCP_OakWood")
    mb.add_box(-3.56, -2.10, -15.55, -15.38, z0 + 0.08, z0 + 0.16, "NWCP_OrangeEquip")
    mb.add_box(-3.56, -2.10, -15.05, -14.88, z0 + 0.08, z0 + 0.16, "NWCP_OrangeEquip")
    mb.add_box(-3.82, -3.58, -15.58, -14.85, z0 + 0.08, z0 + 0.45, "NWCP_OrangeEquip")
    mb.add_cyl(-3.70, -15.22, 0.025, z0 + 0.46, z0 + 1.25, "NWCP_DarkSteel", segs=8)
    # Wall-mounted ANSI Piping Color Code Legend & Illuminated EXIT Sign inside Chiller Hall!
    add_framed_sign(mb, "-y", y1 - tl, -1.20, 1.95, 1.85, 1.15, "NWCP_Tex_PipeLegend", "NWCP_DarkSteel")
    add_framed_sign(mb, "-y", y1 - tl, -5.80, 2.88, 0.65, 0.32, "NWCP_Tex_Exit", "NWCP_DarkSteel", depth=0.04)
