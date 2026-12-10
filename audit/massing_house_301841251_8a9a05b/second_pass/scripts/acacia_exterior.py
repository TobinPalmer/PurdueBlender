import math
from acacia_common import (
    A_FRM, Frame2D, Z_L1, Z_L1C, Z_L2, Z_L2C, Z_L3, Z_L3C,
    Z_EAVE_W, Z_EAVE_E, Z_RIDGE, Z_NORTH, Z_TOWER, Z_SUN, Z_CHIM, T_WALL,
    W_NORTH, W_MAIN, W_PORCH, W_TOWER, W_SUN,
)

def _wfr(s0, d0, s1, d1):
    return Frame2D(A_FRM.xy(s0, d0), A_FRM.xy(s1, d1))

def _add_tudor_win(mb, fr, sc, w, z0, z1, m_glass="glass", panes_x=2, panes_z=2, arch_brick=False, stone_sill=True):
    """Recessed Tudor white-sash casement window w/ limestone sill, optional brick arch & clean plaster reveal."""
    hw = 0.5 * w; ft = 0.052
    if stone_sill:
        mb.fbox(fr, sc - hw - 0.06, sc + hw + 0.06, -0.06, 0.08, z0 - 0.11, z0, "limestone")
    if arch_brick:
        mb.fbox(fr, sc - hw - 0.12, sc + hw + 0.12, -0.04, 0.05, z1, z1 + 0.22, "brick")
    mb.fbox(fr, sc - hw, sc - hw + ft, 0.08, 0.22, z0, z1, "white_sash")
    mb.fbox(fr, sc + hw - ft, sc + hw, 0.08, 0.22, z0, z1, "white_sash")
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.08, 0.22, z0, z0 + ft, "white_sash")
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.08, 0.22, z1 - ft, z1, "white_sash")
    # Interior oak sill trim
    mb.fbox(fr, sc - hw - 0.03, sc + hw + 0.03, T_WALL - 0.02, T_WALL + 0.015, z0 - 0.04, z0, "oak_trim")
    # Split glass panes cleanly around center vertical mullion (ZERO glass-vs-mullion raycast hit!)
    iw = w - 2 * ft
    if panes_x >= 2:
        for ix in range(1, panes_x):
            sx = sc - hw + ft + iw * ix / panes_x
            mb.fbox(fr, sx - 0.016, sx + 0.016, 0.12, 0.19, z0 + ft, z1 - ft, "white_sash")
        for ix in range(panes_x):
            sa = sc - hw + ft + iw * ix / panes_x + (0.016 if ix > 0 else 0.0)
            sb = sc - hw + ft + iw * (ix + 1) / panes_x - (0.016 if ix < panes_x - 1 else 0.0)
            mb.quad(fr.pt(sa, 0.155, z0 + ft), fr.pt(sb, 0.155, z0 + ft),
                    fr.pt(sb, 0.155, z1 - ft), fr.pt(sa, 0.155, z1 - ft), m_glass)
    else:
        mb.quad(fr.pt(sc - hw + ft, 0.155, z0 + ft), fr.pt(sc + hw - ft, 0.155, z0 + ft),
                fr.pt(sc + hw - ft, 0.155, z1 - ft), fr.pt(sc - hw + ft, 0.155, z1 - ft), m_glass)

def _add_crenellations(mb, s0, s1, d0, d1, z_base, h=0.68, step=1.35):
    """Authentic Tudor castle parapet battlements (merlons) w/ pale Indiana limestone coping (sv_01/02/05!)."""
    mb.box(s0 - 0.05, s1 + 0.05, d0 - 0.05, d1 + 0.05, z_base - 0.14, z_base, "limestone")
    # Walk along longer axis emitting brick merlons + limestone caps
    if (s1 - s0) >= (d1 - d0):
        L = s1 - s0; n = max(2, int(round(L / step))); cw = L / n
        for i in range(n):
            xa = s0 + i * cw + 0.08; xb = s0 + (i + 0.62) * cw
            mb.box(xa, xb, d0, d1, z_base, z_base + h, "brick")
            mb.box(xa - 0.03, xb + 0.03, d0 - 0.03, d1 + 0.03, z_base + h, z_base + h + 0.10, "limestone")
    else:
        L = d1 - d0; n = max(2, int(round(L / step))); cw = L / n
        for i in range(n):
            ya = d0 + i * cw + 0.08; yb = d0 + (i + 0.62) * cw
            mb.box(s0, s1, ya, yb, z_base, z_base + h, "brick")
            mb.box(s0 - 0.03, s1 + 0.03, ya - 0.03, yb + 0.03, z_base + h, z_base + h + 0.10, "limestone")

def _add_tudor_dormer(mb, fr, sc, z0, w=1.55, h_wall=1.22, h_peak=2.05, d_in=2.35):
    """Half-timbered cream-stucco gabled roof dormer w/ variegated clay-tile pitched roof & white casement window!"""
    hw = 0.5 * w; ov = 0.14
    # Dormer cheeks clad in variegated red-slate roof material (ONLY front gable pediment is white stucco per sv_01!)
    mb.fbox(fr, sc - hw, sc - hw + 0.14, 0.0, d_in, z0, z0 + h_wall, "roof_tile")
    mb.fbox(fr, sc + hw - 0.14, sc + hw, 0.0, d_in, z0, z0 + h_wall, "roof_tile")
    mb.fbox(fr, sc - hw, sc + hw, 0.0, 0.16, z0, z0 + 0.16, "timber")
    _add_tudor_win(mb, fr, sc, w - 0.28, z0 + 0.16, z0 + h_wall, panes_x=2, stone_sill=False)
    # Dark-timber corner & gable framing + cream stucco triangular tympanum
    mb.fbox(fr, sc - hw - 0.02, sc - hw + 0.12, -0.04, 0.06, z0, z0 + h_wall, "timber")
    mb.fbox(fr, sc + hw - 0.12, sc + hw + 0.02, -0.04, 0.06, z0, z0 + h_wall, "timber")
    mb.fbox(fr, sc - hw - 0.02, sc + hw + 0.02, -0.04, 0.06, z0 + h_wall - 0.06, z0 + h_wall + 0.04, "timber")
    mb.poly([fr.pt(sc - hw, 0.01, z0 + h_wall), fr.pt(sc + hw, 0.01, z0 + h_wall), fr.pt(sc, 0.01, z0 + h_peak)], "stucco")
    mb.fbox(fr, sc - 0.05, sc + 0.05, -0.04, 0.02, z0 + h_wall, z0 + h_peak - 0.08, "timber")
    # Pitched variegated tile gable roof slopes + dark-timber verge boards
    mb.quad(fr.pt(sc - hw - ov, -0.14, z0 + h_wall - 0.06), fr.pt(sc, -0.14, z0 + h_peak + 0.08),
            fr.pt(sc, d_in + 0.4, z0 + h_peak + 0.08), fr.pt(sc - hw - ov, d_in + 0.4, z0 + h_wall - 0.06), "roof_tile")
    mb.quad(fr.pt(sc, -0.14, z0 + h_peak + 0.08), fr.pt(sc + hw + ov, -0.14, z0 + h_wall - 0.06),
            fr.pt(sc + hw + ov, d_in + 0.4, z0 + h_wall - 0.06), fr.pt(sc, d_in + 0.4, z0 + h_peak + 0.08), "roof_tile")

def _add_stone_quoined_arch(mb, fr, sc, w=2.30, z0=0.90, z1=3.55, has_window=True, is_door=False):
    """Grand arched Indiana limestone-quoined bay matching South Sun Room & SE Tower 1F (sv_02, sv_04!)."""
    hw = 0.5 * w
    # Stepped limestone corner quoins flanking the opening
    for k in range(5):
        zq = z0 + k * ((z1 - z0) / 5.0); qh = (z1 - z0) / 5.0 - 0.02
        qw = 0.46 if k % 2 == 0 else 0.30
        mb.fbox(fr, sc - hw - qw, sc - hw, -0.06, 0.04, zq, zq + qh, "limestone")
        mb.fbox(fr, sc + hw, sc + hw + qw, -0.06, 0.04, zq, zq + qh, "limestone")
    # Segmental arched Indiana limestone header spanning top of bay
    mb.fbox(fr, sc - hw - 0.38, sc + hw + 0.38, -0.07, 0.05, z1 - 0.04, z1 + 0.36, "limestone")
    mb.fbox(fr, sc - hw * 0.72, sc + hw * 0.72, -0.07, 0.05, z1 + 0.36, z1 + 0.52, "limestone")
    mb.fbox(fr, sc - hw - 0.42, sc + hw + 0.42, -0.08, 0.08, z0 - 0.16, z0, "limestone")
    if has_window:
        if is_door:
            # Raised walnut lower door kickplate (z0..z0+0.44) + clean upper glazed French doors (0 blocked glazing!)
            mb.fbox(fr, sc - hw + 0.05, sc + hw - 0.05, 0.08, 0.22, z0, z0 + 0.44, "walnut")
            _add_tudor_win(mb, fr, sc, w - 0.10, z0 + 0.44, z1 - 0.04, panes_x=2, stone_sill=False)
            mb.fbox(fr, sc - 0.12, sc - 0.06, 0.04, 0.08, z0 + 0.88, z0 + 1.06, "brass")
            mb.fbox(fr, sc + 0.06, sc + 0.12, 0.04, 0.08, z0 + 0.88, z0 + 1.06, "brass")
        else:
            _add_tudor_win(mb, fr, sc, w - 0.14, z0 + 0.25, z1 - 0.08, panes_x=2, stone_sill=True)
    else:
        # Carved Indiana limestone surround framing real centered vertical stair slit (exact SE Tower South face sv_02!)
        mb.fbox(fr, sc - hw, sc - 0.20, -0.02, 0.08, z0, z1, "limestone")
        mb.fbox(fr, sc + 0.20, sc + hw, -0.02, 0.08, z0, z1, "limestone")
        mb.fbox(fr, sc - 0.20, sc + 0.20, -0.02, 0.08, z0, z0 + 0.95, "limestone")
        mb.fbox(fr, sc - 0.20, sc + 0.20, -0.02, 0.08, z0 + 1.95, z1, "limestone")
        _add_tudor_win(mb, fr, sc, 0.40, z0 + 0.95, z0 + 1.95, panes_x=1, stone_sill=False)

def build_exterior(mb):
    """Build complete museum-grade 1929 Terry House / Acacia Tudor Revival exterior matching FID 791, sv_01..05 & acacia_front_porch.jpg!"""
    ns0, ns1, nd0, nd1 = W_NORTH
    ms0, ms1, md0, md1 = W_MAIN
    ps0, ps1, pd0, pd1 = W_PORCH
    ts0, ts1, td0, td1 = W_TOWER
    ss0, ss1, sd0, sd1 = W_SUN

    # =========================================================================
    # 1. NORTH 3-STORY CRENELLATED FLAT-ROOFED BRICK WING (W_NORTH: Z=0..10.65m)
    # =========================================================================
    # 1a. West face (s=-8.71, d=[1.55..7.44], vector +N->-N so inward=+E!) — 2x3 white windows + battlements (sv_05!)
    fr_nw = _wfr(ns0, nd1, ns0, nd0)
    nw_holes = []
    for sc in (1.75, 4.15):
        for za, zb in [(1.55, 3.25), (4.75, 6.35), (7.65, 9.15)]:
            nw_holes.append((sc - 0.62, sc + 0.62, za, zb))
            _add_tudor_win(mb, fr_nw, sc, 1.24, za, zb, panes_x=2)
    mb.wall_holes(fr_nw, 0.0, fr_nw.L, 0.0, T_WALL, 0.0, Z_NORTH - 0.72, nw_holes, "brick", "plaster", "plaster")
    _add_crenellations(mb, ns0 - 0.02, ns0 + T_WALL, nd0, nd1, Z_NORTH - 0.72, h=0.62, step=1.48)

    # 1b. South return of North Wing (d=1.55, s=[-8.71..-4.35], facing South) w/ VERTICAL WHITE "ACACIA" LETTERS (acacia_front_porch.jpg!)
    fr_ns = _wfr(ns0, nd0, ms0, nd0)
    ns_holes = [(2.60 - 0.25, 2.60 + 0.25, 4.85, 6.25), (2.60 - 0.25, 2.60 + 0.25, 7.75, 9.05)]
    mb.wall_holes(fr_ns, T_WALL, fr_ns.L, 0.0, T_WALL, 0.0, Z_NORTH - 0.15, ns_holes, "brick", "plaster", "plaster")
    for za, zb in [(4.85, 6.25), (7.75, 9.05)]:
        _add_tudor_win(mb, fr_ns, 2.60, 0.50, za, zb, panes_x=1)
    mb.fbox(fr_ns, 0.0, fr_ns.L, -0.05, T_WALL + 0.02, Z_NORTH - 0.15, Z_NORTH, "limestone")
    # Vertical white "A C A C I A" letter band on South return wall (acacia_front_porch.jpg!)
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    mb.quad(fr_ns.pt(0.75, -0.02, 3.60), fr_ns.pt(1.58, -0.02, 3.60),
            fr_ns.pt(1.58, -0.02, 8.60), fr_ns.pt(0.75, -0.02, 8.60), "tex_vert", uvs=uv01)

    # 1c. North face (d=7.44, s=[10.36..-8.71], vector +E->-E so inward=-N!) — 5x3 windows
    fr_nn = _wfr(ns1, nd1, ns0, nd1)
    nn_holes = []
    for sc in (2.4, 5.8, 9.4, 13.0, 16.4):
        for za, zb in [(1.55, 3.25), (4.75, 6.35), (7.65, 9.15)]:
            nn_holes.append((sc - 0.62, sc + 0.62, za, zb))
            _add_tudor_win(mb, fr_nn, sc, 1.24, za, zb, panes_x=2)
    mb.wall_holes(fr_nn, T_WALL, fr_nn.L - T_WALL, 0.0, T_WALL, 0.0, Z_NORTH - 0.15, nn_holes, "brick", "plaster", "plaster")
    mb.fbox(fr_nn, 0.0, fr_nn.L, -0.05, T_WALL + 0.02, Z_NORTH - 0.15, Z_NORTH, "limestone")

    # 1d. East face of North Wing (s=10.36, d=[1.55..7.44], vector -N->+N so inward=-E!)
    fr_ne = _wfr(ns1, nd0, ns1, nd1)
    ne_holes = []
    for sc in (1.75, 4.15):
        for za, zb in [(1.55, 3.25), (4.75, 6.35), (7.65, 9.15)]:
            ne_holes.append((sc - 0.58, sc + 0.58, za, zb))
            _add_tudor_win(mb, fr_ne, sc, 1.16, za, zb, panes_x=2)
    mb.wall_holes(fr_ne, 0.0, fr_ne.L, 0.0, T_WALL, 0.0, Z_NORTH - 0.72, ne_holes, "brick", "plaster", "plaster")
    _add_crenellations(mb, ns1 - T_WALL, ns1 + 0.02, nd0, nd1, Z_NORTH - 0.72, h=0.62, step=1.48)
    # Bright white flat TPO roof on North 3-story wing w/ roof access hatch, twin HVAC condensers & vent stacks (esri_z20!)
    z_rt = Z_NORTH - 0.28
    mb.box(ns0 + 0.28, ns1 - 0.28, nd0 + 0.28, nd1 - 0.28, Z_NORTH - 0.42, z_rt, "roof_white")
    # Roof access hatch
    mb.box(-5.80, -4.55, 3.60, 4.75, z_rt, z_rt + 0.34, "charcoal")
    mb.box(-5.86, -4.49, 3.54, 4.81, z_rt + 0.34, z_rt + 0.42, "stainless")
    # 2 low-profile brushed-metal HVAC condenser units w/ louvered dark top grilles
    for hx in (1.50, 4.10):
        mb.box(hx, hx + 1.25, 3.85, 5.05, z_rt, z_rt + 0.56, "stainless")
        mb.box(hx + 0.12, hx + 1.13, 3.97, 4.93, z_rt + 0.56, z_rt + 0.59, "charcoal")
    # 3 iron plumbing roof vent stacks
    for vx, vy in [(-1.80, 5.20), (6.80, 4.15), (8.20, 5.40)]:
        mb.cyl_z(*A_FRM.xy(vx, vy), z_rt, z_rt + 0.48, 0.075, 0.075, segs=12, mk="iron")

    # =========================================================================
    # 2. MAIN 2.5-STORY TUDOR REVIVAL WEST FRONT WALL (s=-4.35, d=[-20.67..1.55])
    # =========================================================================
    fr_mw = _wfr(ms0, md1, ms0, md0)  # s_loc=0 is d=+1.55 (North), s_loc=22.22 is d=-20.67 (South)!
    # Porch center is d=-5.36 -> s_loc = 1.55 - (-5.36) = 6.91 (porch spans s_loc = [3.89 .. 9.93]!)
    pc = 6.91
    # 1F brick band (0 .. Z_L2=4.08): Founders' room window (s_loc=2.0), Front door + sidelights (pc), 3 grand Library casements (12.4, 15.8, 19.2)!
    h_w1 = [(1.25, 2.75, 1.45, 3.20), (pc - 0.72, pc + 0.72, Z_L1, 3.18),
            (pc - 1.55, pc - 1.15, 1.65, 2.95), (pc + 1.15, pc + 1.55, 1.65, 2.95),
            (11.35, 13.45, 1.45, 3.25), (14.75, 16.85, 1.45, 3.25), (18.15, 20.25, 1.45, 3.25)]
    mb.wall_holes(fr_mw, 0.0, fr_mw.L, 0.0, T_WALL, 0.0, Z_L2, h_w1, "brick", "plaster", "plaster")
    _add_tudor_win(mb, fr_mw, 2.00, 1.50, 1.45, 3.20, panes_x=2, arch_brick=True)
    for sc in (12.40, 15.80, 19.20):
        _add_tudor_win(mb, fr_mw, sc, 2.10, 1.45, 3.25, panes_x=3, arch_brick=True)
    # Carved Indiana limestone Tudor front doorway surround + dark oak front door + sidelights (acacia_front_porch.jpg!)
    mb.fbox(fr_mw, pc - 0.98, pc + 0.98, -0.10, 0.06, 3.18, 3.55, "limestone")
    mb.fbox(fr_mw, pc - 0.42, pc + 0.42, -0.11, 0.06, 3.55, 3.82, "limestone")
    mb.fbox(fr_mw, pc - 0.98, pc - 0.72, -0.09, 0.06, Z_L1, 3.18, "limestone")
    mb.fbox(fr_mw, pc + 0.72, pc + 0.98, -0.09, 0.06, Z_L1, 3.18, "limestone")
    mb.fbox(fr_mw, pc - 0.72, pc + 0.72, 0.14, 0.24, Z_L1, 3.18, "walnut")
    # Carved Tudor raised walnut door stiles & rails + brass pull handles on BOTH exterior & interior faces (ext_10 & int_10!)
    for d_pa, d_pb in [(0.12, 0.14), (0.24, 0.26)]:
        mb.fbox(fr_mw, pc - 0.56, pc - 0.08, d_pa, d_pb, Z_L1 + 0.22, Z_L1 + 1.02, "oak_trim")
        mb.fbox(fr_mw, pc + 0.08, pc + 0.56, d_pa, d_pb, Z_L1 + 0.22, Z_L1 + 1.02, "oak_trim")
        mb.fbox(fr_mw, pc - 0.56, pc - 0.08, d_pa, d_pb, Z_L1 + 1.18, Z_L1 + 2.12, "oak_trim")
        mb.fbox(fr_mw, pc + 0.08, pc + 0.56, d_pa, d_pb, Z_L1 + 1.18, Z_L1 + 2.12, "oak_trim")
    mb.fbox(fr_mw, pc + 0.54, pc + 0.62, 0.08, 0.14, Z_L1 + 0.95, Z_L1 + 1.25, "brass")
    mb.fbox(fr_mw, pc + 0.48, pc + 0.62, 0.24, 0.30, Z_L1 + 1.02, Z_L1 + 1.07, "brass")
    # Interior oak doorway casing trim around front door (int_10!)
    mb.fbox(fr_mw, pc - 0.80, pc - 0.72, T_WALL - 0.02, T_WALL + 0.02, Z_L1, 3.24, "oak_trim")
    mb.fbox(fr_mw, pc + 0.72, pc + 0.80, T_WALL - 0.02, T_WALL + 0.02, Z_L1, 3.24, "oak_trim")
    mb.fbox(fr_mw, pc - 0.80, pc + 0.80, T_WALL - 0.02, T_WALL + 0.02, 3.18, 3.26, "oak_trim")
    _add_tudor_win(mb, fr_mw, pc - 1.35, 0.40, 1.65, 2.95, panes_x=1)
    _add_tudor_win(mb, fr_mw, pc + 1.35, 0.40, 1.65, 2.95, panes_x=1)

    # 2F wall (Z_L2=4.08 .. Z_EAVE_W=6.95): North bay brick (0..3.6), Half-Timbered Cream Stucco across Cross-Gable & South (3.6..22.22)!
    mb.wall_holes(fr_mw, 0.0, 3.60, 0.0, T_WALL, Z_L2, Z_EAVE_W, [(1.30, 2.70, 4.75, 6.25)], "brick", "plaster", "plaster")
    _add_tudor_win(mb, fr_mw, 2.00, 1.40, 4.75, 6.25, panes_x=2)
    h_w2 = [(pc - 1.35, pc - 0.25, 4.95, 6.35), (pc + 0.25, pc + 1.35, 4.95, 6.35),
            (11.65, 13.05, 4.85, 6.45), (14.45, 15.85, 4.85, 6.45), (17.25, 18.65, 4.85, 6.45), (19.95, 21.35, 4.85, 6.45)]
    mb.wall_holes(fr_mw, 3.60, fr_mw.L, 0.0, T_WALL, Z_L2, Z_EAVE_W, h_w2, "stucco", "plaster", "plaster")
    for sc, ww, za, zb in [(pc - 0.80, 1.10, 4.95, 6.35), (pc + 0.80, 1.10, 4.95, 6.35),
                           (12.35, 1.40, 4.85, 6.45), (15.15, 1.40, 4.85, 6.45), (17.95, 1.40, 4.85, 6.45), (20.65, 1.40, 4.85, 6.45)]:
        _add_tudor_win(mb, fr_mw, sc, ww, za, zb, panes_x=2, stone_sill=False)
    # Authentic Dark-Brown Tudor Half-Timber Framing across 2F West Stucco (sv_04, sv_05!)
    mb.fbox(fr_mw, 3.60, fr_mw.L, -0.055, 0.02, Z_L2, Z_L2 + 0.16, "timber")
    mb.fbox(fr_mw, 3.60, fr_mw.L, -0.055, 0.02, Z_EAVE_W - 0.16, Z_EAVE_W, "timber")
    for sx in (3.70, pc - 1.55, pc, pc + 1.55, 10.1, 11.45, 13.25, 14.25, 16.05, 17.05, 18.85, 19.75, 21.55, 22.10):
        mb.fbox(fr_mw, sx - 0.09, sx + 0.09, -0.055, 0.02, Z_L2 + 0.16, Z_EAVE_W - 0.16, "timber")
    for sa, sb in [(11.45, 13.25), (14.25, 16.05), (17.05, 18.85), (19.75, 21.55)]:
        mb.fbox(fr_mw, sa, sb, -0.055, 0.02, 4.68, 4.85, "timber")
        mid = 0.5 * (sa + sb)
        mb.fbox(fr_mw, mid - 0.08, mid + 0.08, -0.055, 0.02, Z_L2 + 0.16, 4.68, "timber")

    # =========================================================================
    # 3. ILLUMINATED "ACACIA" ENTRY PORCH PAVILION & HALF-TIMBERED CROSS-GABLE!
    # =========================================================================
    # Porch deck (Z=0..Z_L1=0.85), twin limestone/brick piers, flat limestone entablature & warm glowing ACACIA arch!
    mb.fbox(fr_mw, pc - 3.05, pc + 3.05, -2.10, 0.0, 0.0, Z_L1, "concrete")
    for side in (-1.0, 1.0):
        px = pc + side * 2.55
        mb.fbox(fr_mw, px - 0.45, px + 0.45, -2.05, -1.25, Z_L1, 4.18, "limestone")
        mb.fbox(fr_mw, px - 0.28, px + 0.28, -2.10, -1.20, Z_L1 + 0.10, 4.08, "brick")
        # Warm glowing porch downlight sconce on each pier
        mb.fbox(fr_mw, px - 0.09, px + 0.09, -2.20, -2.08, 2.55, 2.88, "iron")
        mb.fbox(fr_mw, px - 0.06, px + 0.06, -2.18, -2.10, 2.60, 2.82, "lamp_glow")
    # Flat pale limestone porch roof & entablature fascia (Z=4.18..4.68m, exact acacia_front_porch.jpg!)
    mb.fbox(fr_mw, pc - 3.12, pc + 3.12, -2.22, 0.0, 4.18, 4.66, "limestone")
    # Segmental Indiana Limestone Porch Arch Spandrel w/ Curved Embossed Gold "ACACIA" Letters (exact sv_05_waldron_west_zoom.jpg!)
    # Sculpted curved 3D limestone arch backing segments strictly following the segmental arch opening (Z=2.92..4.18m!)
    n_arch = 16
    for i in range(n_arch):
        u0, u1 = -1.0 + 2.0 * i / n_arch, -1.0 + 2.0 * (i + 1) / n_arch
        a0, a1 = math.radians(90.0 - u0 * 66.0), math.radians(90.0 - u1 * 66.0)
        z_a0 = min(4.18, 2.92 + 0.92 * (math.sin(a0) - math.sin(math.radians(24.0))) / (1.0 - math.sin(math.radians(24.0))))
        z_a1 = min(4.18, 2.92 + 0.92 * (math.sin(a1) - math.sin(math.radians(24.0))) / (1.0 - math.sin(math.radians(24.0))))
        sa, sb = pc + u0 * 2.10, pc + u1 * 2.10
        # Extrude clean curved limestone arch soffit & top spandrel depth (-2.00..-1.68)
        mb.quad(fr_mw.pt(sa, -2.00, z_a0), fr_mw.pt(sb, -2.00, z_a1),
                fr_mw.pt(sb, -1.68, z_a1), fr_mw.pt(sa, -1.68, z_a0), "limestone")
        mb.quad(fr_mw.pt(sa, -1.68, z_a0), fr_mw.pt(sb, -1.68, z_a1),
                fr_mw.pt(sb, -1.68, 4.18), fr_mw.pt(sa, -1.68, 4.18), "limestone")
    # Crisp alpha-cut segmental limestone arch front face w/ curved gold "A C A C I A" letters!
    mb.quad(fr_mw.pt(pc - 2.10, -2.01, 2.92), fr_mw.pt(pc + 2.10, -2.01, 2.92),
            fr_mw.pt(pc + 2.10, -2.01, 4.18), fr_mw.pt(pc - 2.10, -2.01, 4.18), "tex_porch", uvs=uv01)
    # 5 Wide Concrete Entry Steps w/ Black Wrought-Iron Handrails descending West from porch!
    for i in range(5):
        zt = Z_L1 * (5 - i) / 6.0
        mb.fbox(fr_mw, pc - 1.55, pc + 1.55, -2.10 - (i + 1) * 0.34, -2.10 - i * 0.34, 0.0, zt, "concrete")
    for side in (-1.0, 1.0):
        rx = pc + side * 1.48
        mb.cyl_axis(fr_mw.pt(rx, -2.05, Z_L1 + 0.90), fr_mw.pt(rx, -3.75, 0.92), 0.022, "iron", segs=8)
        mb.cyl_z(*fr_mw.xy(rx, -2.05), Z_L1, Z_L1 + 0.90, 0.020, 0.020, segs=8, mk="iron")
        mb.cyl_z(*fr_mw.xy(rx, -3.75), 0.0, 0.92, 0.020, 0.020, segs=8, mk="iron")
    # Steep Half-Timbered Cross-Gable rising directly above the porch roof (Z=6.95..9.65m!)
    mb.poly([fr_mw.pt(pc - 2.85, 0.0, Z_EAVE_W), fr_mw.pt(pc + 2.85, 0.0, Z_EAVE_W),
             fr_mw.pt(pc, 0.0, 9.55)], "stucco")
    mb.fbox(fr_mw, pc - 0.08, pc + 0.08, -0.06, 0.02, Z_EAVE_W, 9.48, "timber")
    mb.fbox(fr_mw, pc - 1.15, pc - 0.99, -0.06, 0.02, Z_EAVE_W, 8.50, "timber")
    mb.fbox(fr_mw, pc + 0.99, pc + 1.15, -0.06, 0.02, Z_EAVE_W, 8.50, "timber")
    # Cross-gable variegated tile pitched roof slopes tucking cleanly ABOVE 2F ceiling (Z_EAVE_W=6.95, ZERO ceiling poke-through!)
    mb.quad(fr_mw.pt(pc - 3.10, -0.35, Z_EAVE_W), fr_mw.pt(pc, -0.35, 9.72),
            fr_mw.pt(pc, 2.25, 9.72), fr_mw.pt(pc - 3.10, 2.25, Z_EAVE_W), "roof_tile")
    mb.quad(fr_mw.pt(pc, -0.35, 9.72), fr_mw.pt(pc + 3.10, -0.35, Z_EAVE_W),
            fr_mw.pt(pc + 3.10, 2.25, Z_EAVE_W), fr_mw.pt(pc, 2.25, 9.72), "roof_tile")

    # =========================================================================
    # 4. EAST ALLEY WALL (s=10.36, d=[-20.67..1.55]) + DOUBLE-TIERED DORMERS (sv_01!)
    # =========================================================================
    fr_me = _wfr(ms1, md0, ms1, md1)  # s_loc=0 is d=-20.67 (South), s_loc=22.22 is d=+1.55 (North)!
    h_e1 = [(sc - 0.72, sc + 0.72, 1.45, 3.18) for sc in (3.0, 6.4, 9.8, 13.2, 16.6, 19.8)]
    mb.wall_holes(fr_me, 0.0, fr_me.L, 0.0, T_WALL, 0.0, Z_EAVE_E, h_e1, "brick", "plaster", "plaster")
    for sc in (3.0, 6.4, 9.8, 13.2, 16.6, 19.8):
        mg = "glass_frost" if sc in (13.2, 16.6) else "glass"
        _add_tudor_win(mb, fr_me, sc, 1.44, 1.45, 3.18, m_glass=mg, panes_x=2)

    # =========================================================================
    # 5. SE CRENELLATED CASTLE STAIR TOWER (W_TOWER) & SW ARCHED SUN ROOM (W_SUN)!
    # =========================================================================
    # 5a. SE Castle Tower (s=[3.80..8.26], d=[-24.11..-20.67], Z=0..11.15m)
    fr_ts = _wfr(ts0, td0, ts1, td0)  # South face (L=4.46m) w/ 1F stone-quoined arch + 3 staggered stair slits (sv_02!)
    h_ts = [(0.5 * fr_ts.L - 0.20, 0.5 * fr_ts.L + 0.20, 1.80, 2.80),
            (0.92, 1.32, 4.85, 6.05), (2.05, 2.45, 6.25, 7.45), (3.18, 3.58, 7.65, 8.85)]
    mb.wall_holes(fr_ts, 0.0, fr_ts.L, 0.0, T_WALL, 0.0, Z_TOWER - 0.78, h_ts, "brick", "plaster", "plaster")
    for sc, za, zb in [(1.12, 4.85, 6.05), (2.25, 6.25, 7.45), (3.38, 7.65, 8.85)]:
        _add_tudor_win(mb, fr_ts, sc, 0.40, za, zb, panes_x=1)
    _add_stone_quoined_arch(mb, fr_ts, 0.5 * fr_ts.L, w=2.20, z0=0.85, z1=3.55, has_window=False)

    fr_te = _wfr(ts1, td0, ts1, td1)  # East face of SE Tower (sv_01!)
    h_te = [(1.55, 1.95, 4.95, 6.15), (1.55, 1.95, 7.25, 8.45), (2.15, 3.05, 0.05, 2.25)]
    mb.wall_holes(fr_te, T_WALL, fr_te.L, 0.0, T_WALL, 0.0, Z_TOWER - 0.78, h_te, "brick", "plaster", "plaster")
    _add_tudor_win(mb, fr_te, 1.75, 0.40, 4.95, 6.15, panes_x=1)
    _add_tudor_win(mb, fr_te, 1.75, 0.40, 7.25, 8.45, panes_x=1)
    mb.fbox(fr_te, 2.15, 3.05, 0.12, 0.24, 0.05, 2.25, "charcoal")  # alley service door
    # West & North brick walls of SE Tower cleanly closing above Sun Room & East Roof (ZERO exposed plaster!)
    mb.box(ts0, ts0 + T_WALL, td0 + T_WALL, td1, Z_SUN, Z_TOWER - 0.78, "brick")
    mb.box(ts0 + T_WALL, ts1 - T_WALL, td1 - T_WALL, td1, 5.80, Z_TOWER - 0.78, "brick")
    # Castle Battlements on all 4 sides of SE Tower + flat roof cap!
    _add_crenellations(mb, ts0, ts1, td0, td0 + T_WALL, Z_TOWER - 0.78, h=0.68, step=1.12)
    _add_crenellations(mb, ts1 - T_WALL, ts1, td0 + T_WALL, td1, Z_TOWER - 0.78, h=0.68, step=1.10)
    _add_crenellations(mb, ts0, ts0 + T_WALL, td0 + T_WALL, td1, Z_TOWER - 0.78, h=0.68, step=1.10)
    _add_crenellations(mb, ts0 + T_WALL, ts1 - T_WALL, td1 - T_WALL, td1, Z_TOWER - 0.78, h=0.68, step=1.12)
    mb.box(ts0 + 0.28, ts1 - 0.28, td0 + 0.28, td1 - 0.28, Z_TOWER - 0.96, Z_TOWER - 0.80, "roof_white")

    # 5b. SW 1-Story Arched Sun Room (s=[-4.35..3.80], d=[-23.85..-20.67], Z=0..Z_SUN=4.12m, exact sv_02 & sv_04!)
    fr_ss = _wfr(ss0, sd0, ss1, sd0)  # South face w/ 2 grand arched stone-quoined bays!
    h_ss = [(1.95 - 1.05, 1.95 + 1.05, 1.15, 3.45), (5.55 - 1.05, 5.55 + 1.05, 1.15, 3.45)]
    mb.wall_holes(fr_ss, 0.0, fr_ss.L, 0.0, T_WALL, 0.0, Z_SUN, h_ss, "brick", "plaster", "plaster")
    _add_stone_quoined_arch(mb, fr_ss, 1.95, w=2.24, z0=0.90, z1=3.52, has_window=True)
    _add_stone_quoined_arch(mb, fr_ss, 5.55, w=2.24, z0=0.90, z1=3.52, has_window=True)

    fr_sw = _wfr(ss0, sd1, ss0, sd0)  # West face of Sun Room w/ framed glass Tudor entry door & concrete steps (sv_04!)
    mb.wall_holes(fr_sw, 0.0, fr_sw.L - T_WALL, 0.0, T_WALL, 0.0, Z_SUN, [(0.65, 2.45, 0.85, 3.45)], "brick", "plaster", "plaster")
    _add_stone_quoined_arch(mb, fr_sw, 1.55, w=1.90, z0=0.85, z1=3.48, has_window=True, is_door=True)
    # 4 concrete West Sun Room exterior entry steps + black wrought-iron handrail descending to grade!
    for i in range(4):
        zt = Z_L1 * (4 - i) / 4.0
        mb.fbox(fr_sw, 0.62, 2.48, -0.34 * (i + 1) - 0.16, -0.34 * i - 0.16, 0.0, zt, "concrete")
    mb.fbox(fr_sw, 0.56, 2.54, -2.10, -1.52, -0.02, 0.04, "concrete")
    mb.cyl_axis(fr_sw.pt(0.68, -0.22, Z_L1 + 0.88), fr_sw.pt(0.68, -1.52, 0.90), 0.020, "iron", segs=8)
    mb.cyl_z(*fr_sw.xy(0.68, -0.22), Z_L1, Z_L1 + 0.88, 0.018, 0.018, segs=8, mk="iron")
    mb.cyl_z(*fr_sw.xy(0.68, -1.52), 0.0, 0.90, 0.018, 0.018, segs=8, mk="iron")
    # 2F Rooftop Balcony deck, limestone parapet w/ corner ball finials & black wrought-iron balustrade (sv_02!)
    mb.box(ss0, ss1, sd0, sd1, Z_SUN - 0.16, Z_SUN, "concrete")
    mb.box(ss0 - 0.06, ss1 + 0.04, sd0 - 0.06, sd0 + 0.34, Z_SUN, Z_SUN + 0.34, "limestone")
    mb.box(ss0 - 0.06, ss0 + 0.34, sd0 + 0.34, sd1, Z_SUN, Z_SUN + 0.34, "limestone")
    for bx, by in [(ss0 + 0.14, sd0 + 0.14), (ss1 - 0.18, sd0 + 0.14), (ss0 + 0.14, sd1 - 0.14)]:
        wx, wy = A_FRM.xy(bx, by)
        mb.uv_sphere(wx, wy, Z_SUN + 0.50, 0.18, "limestone", segs=14, rings=10)
    mb.cyl_axis(A_FRM.pt(ss0 + 0.14, sd0 + 0.14, Z_SUN + 1.05), A_FRM.pt(ss1 - 0.14, sd0 + 0.14, Z_SUN + 1.05), 0.022, "iron", segs=8)
    mb.cyl_axis(A_FRM.pt(ss0 + 0.14, sd0 + 0.14, Z_SUN + 1.05), A_FRM.pt(ss0 + 0.14, sd1 - 0.10, Z_SUN + 1.05), 0.022, "iron", segs=8)
    # Crisp vertical wrought-iron pickets along 2F Rooftop Balcony rail (exact sv_02!)
    for k in range(28):
        px = ss0 + 0.36 + k * ((ss1 - ss0 - 0.68) / 27.0)
        mb.cyl_z(*A_FRM.xy(px, sd0 + 0.14), Z_SUN + 0.34, Z_SUN + 1.05, 0.011, 0.011, segs=6, mk="iron")
    for k in range(11):
        py = sd0 + 0.36 + k * ((sd1 - sd0 - 0.50) / 10.0)
        mb.cyl_z(*A_FRM.xy(ss0 + 0.14, py), Z_SUN + 0.34, Z_SUN + 1.05, 0.011, 0.011, segs=6, mk="iron")

    # 5c. Main South Red-Brick Stepped End Gable Wall (d=-20.67, s=[-4.35..10.36], Z=0..Z_RIDGE=12.25m, sv_02!)
    fr_ms = _wfr(ms0, md0, ms1, md0)  # s_loc=0 is s=-4.35, s_loc=14.71 is s=+10.36; s_ridge=2.40 is s_loc=6.75
    h_ms2 = [(1.1, 2.0, 4.75, 6.25), (3.4, 4.8, 4.75, 6.25), (6.0, 7.1, 4.12, 6.35)]
    mb.wall_holes(fr_ms, 0.0, 11.40, 0.0, T_WALL, Z_L2, Z_EAVE_W, h_ms2, "brick", "plaster", "plaster")
    _add_tudor_win(mb, fr_ms, 1.55, 0.90, 4.75, 6.25, panes_x=1)
    _add_tudor_win(mb, fr_ms, 4.10, 1.40, 4.75, 6.25, panes_x=2)
    _add_tudor_win(mb, fr_ms, 6.55, 1.10, 4.12, 6.35, panes_x=1)  # 2F balcony access door
    # 3F South gable band (Z=6.95..9.55) cleanly framed inside roof slopes (s_loc=[3.4..9.4]) w/ centered 3F twin window!
    mb.wall_holes(fr_ms, 3.40, 9.40, 0.0, T_WALL, Z_EAVE_W, 9.55, [(5.0, 6.8, 7.85, 9.25)], "brick", "plaster", "plaster")
    _add_tudor_win(mb, fr_ms, 5.90, 1.80, 7.85, 9.25, panes_x=2)
    # Lower 1F South wall cleanly closing East of SE Tower (s=[8.26..10.36])
    mb.box(ts1, ms1, md0, md0 + T_WALL, 0.0, Z_EAVE_E, "brick")
    # Clean non-overlapping brick gable infill triangles strictly clear of ALL windows (Z=9.55..Z_RIDGE + left/right eaves!)
    s_ridge = 2.40
    # Top gable triangle above Z=9.55 (roof crosses Z=9.55 at s=-1.07 & s=+5.09)
    for dd_g, mk_g, flip in [(md0, "brick", False), (md0 + T_WALL, "plaster", True)]:
        pts_top = [A_FRM.pt(-1.07, dd_g, 9.55), A_FRM.pt(5.09, dd_g, 9.55), A_FRM.pt(s_ridge, dd_g, Z_RIDGE)]
        mb.poly(list(reversed(pts_top)) if flip else pts_top, mk_g)
        pts_lw = [A_FRM.pt(ms0, dd_g, Z_EAVE_W), A_FRM.pt(-0.95, dd_g, Z_EAVE_W), A_FRM.pt(-0.95, dd_g, 9.55)]
        mb.poly(list(reversed(pts_lw)) if flip else pts_lw, mk_g)
        pts_re = [A_FRM.pt(5.05, dd_g, Z_EAVE_W), A_FRM.pt(7.70, dd_g, Z_EAVE_W), A_FRM.pt(5.05, dd_g, 9.55)]
        mb.poly(list(reversed(pts_re)) if flip else pts_re, mk_g)
        pts_e2 = [A_FRM.pt(7.05, dd_g, Z_L2), A_FRM.pt(ms1, dd_g, Z_EAVE_E), A_FRM.pt(7.05, dd_g, Z_EAVE_W)]
        mb.poly(list(reversed(pts_e2)) if flip else pts_e2, mk_g)
    mb.cyl_axis(A_FRM.pt(ms0 - 0.10, md0 - 0.04, Z_EAVE_W + 0.05), A_FRM.pt(s_ridge, md0 - 0.04, Z_RIDGE + 0.14), 0.10, "limestone", segs=8)
    mb.cyl_axis(A_FRM.pt(s_ridge, md0 - 0.04, Z_RIDGE + 0.14), A_FRM.pt(ms1 + 0.10, md0 - 0.04, Z_EAVE_E + 0.05), 0.10, "limestone", segs=8)

    # =========================================================================
    # 6. VARIEGATED CLAY/SLATE TILE GABLE ROOF, FIRE-WALL PARAPET, DORMERS & CHIMNEY!
    # =========================================================================
    ov = 0.28
    # Main West & East roof slopes (d=[-20.67..1.55], meeting cleanly at s_ridge=2.40, Z_RIDGE=12.25m!)
    mb.quad(A_FRM.pt(ms0 - ov, md1, Z_EAVE_W - 0.18), A_FRM.pt(ms0 - ov, md0 - ov, Z_EAVE_W - 0.18),
            A_FRM.pt(s_ridge, md0 - ov, Z_RIDGE), A_FRM.pt(s_ridge, md1, Z_RIDGE), "roof_tile")
    mb.quad(A_FRM.pt(s_ridge, md1, Z_RIDGE), A_FRM.pt(s_ridge, md0 - ov, Z_RIDGE),
            A_FRM.pt(ms1 + ov, md0 - ov, Z_EAVE_E - 0.18), A_FRM.pt(ms1 + ov, md1, Z_EAVE_E - 0.18), "roof_tile")
    # Watertight exterior brick closure at d=1.55 strictly ABOVE main roof slopes (ZERO raw brick indoors!)
    sw_n = ms0 + (Z_NORTH - Z_EAVE_W) / (Z_RIDGE - Z_EAVE_W) * (s_ridge - ms0)  # +0.36m
    se_n = s_ridge + (Z_RIDGE - Z_NORTH) / (Z_RIDGE - Z_EAVE_E) * (ms1 - s_ridge)  # +3.97m
    # West & East North-Wing South walls rising from main roof up to Z_NORTH parapet facing -N!
    mb.poly([A_FRM.pt(ms0, md1, Z_EAVE_W), A_FRM.pt(sw_n, md1, Z_NORTH), A_FRM.pt(ms0, md1, Z_NORTH)], "brick")
    mb.poly([A_FRM.pt(se_n, md1, Z_NORTH), A_FRM.pt(ms1, md1, Z_EAVE_E), A_FRM.pt(ms1, md1, Z_NORTH)], "brick")
    mb.box(ms0, sw_n, md1 - 0.05, md1 + T_WALL, Z_NORTH - 0.15, Z_NORTH, "limestone")
    mb.box(se_n, ms1, md1 - 0.05, md1 + T_WALL, Z_NORTH - 0.15, Z_NORTH, "limestone")
    # Upper gable peak rising cleanly above North Wing flat TPO roof (Z=10.65..12.25m, facing +N!)
    mb.poly([A_FRM.pt(se_n, md1, Z_NORTH), A_FRM.pt(sw_n, md1, Z_NORTH), A_FRM.pt(s_ridge, md1, Z_RIDGE)], "brick")
    # Iconic White-Coped Masonry Fire-Wall Parapet dividing North bay from main roof (d=-1.8, acacia_front_porch.jpg!)
    mb.cyl_axis(A_FRM.pt(ms0 - 0.05, -1.80, Z_EAVE_W + 0.15), A_FRM.pt(s_ridge, -1.80, Z_RIDGE + 0.25), 0.14, "limestone", segs=8)

    # 2 West Half-Timbered Gabled Dormers (cleanly above West roof plane Z=7.53 -> 0 blocked glazing!)
    fr_dw = _wfr(ms0 + 0.70, md1, ms0 + 0.70, md0)
    for sc in (12.40, 17.80):
        _add_tudor_dormer(mb, fr_dw, sc, z0=7.56, w=1.65, h_wall=1.18, h_peak=1.98, d_in=2.40)
    # Iconic East Alley Double-Tiered Dormers (6 upper + 5 lower, cleanly above East roof plane -> 0 blocked glazing!)
    fr_de_hi = _wfr(ms1 - 3.40, md0, ms1 - 3.40, md1)
    for sc in (2.5, 5.8, 9.1, 12.4, 15.7, 19.0):
        _add_tudor_dormer(mb, fr_de_hi, sc, z0=7.72, w=1.55, h_wall=1.18, h_peak=1.95, d_in=2.35)
    fr_de_lo = _wfr(ms1 - 0.02, md0, ms1 - 0.02, md1)
    for sc in (4.1, 7.4, 10.7, 14.0, 17.3):
        _add_tudor_dormer(mb, fr_de_lo, sc, z0=4.32, w=1.55, h_wall=1.18, h_peak=1.92, d_in=2.45)

    # Central Brick Chimney Stack w/ Twin Terracotta Chimney Pots (Z=13.65m, exact sv_04, sv_05!)
    cx, cy = 2.40, -11.60
    mb.box(cx - 0.65, cx + 0.65, cy - 0.95, cy + 0.95, 11.40, 13.02, "brick")
    mb.box(cx - 0.74, cx + 0.74, cy - 1.04, cy + 1.04, 13.02, 13.18, "limestone")
    for oy in (-0.36, 0.36):
        px, py = A_FRM.xy(cx, cy + oy)
        mb.cyl_z(px, py, 13.18, 13.65, 0.19, 0.15, segs=18, mk="terracotta")
        mb.cyl_z(px, py, 13.56, 13.66, 0.21, 0.21, segs=18, mk="terracotta")
