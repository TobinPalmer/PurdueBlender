import math
from mathutils import Vector
from kdr_common import MeshBuilder, RING_UV

# Exact architectural coordinates in local (u, v) frame locked to Purdue GIS FID 801:
# Main Core: u in [-5.20, +6.41] (East wall +6.4085, West main center wall -5.546, NW/SW outer end bays -5.20)
# Wait: v16=(-5.4840, -4.7422), v17=(-5.6076, +6.5204) -> average u = -5.546
# To ensure exact GIS alignment + orthogonal clean wall thickness (0.34 m):
U_W_MAIN = -5.55
U_W_END  = -5.20
U_E      = 6.4085
V_S_MAIN = -9.67
V_N_MAIN = 11.50

# North Wing: u in [-2.57, +4.21], v in [+11.50, +13.64]
U_NW0, U_NW1 = -2.57, 4.21
V_NW1 = 13.64

# South Wing: u in [-3.99, +2.78], v in [-13.63, -9.67]
U_SW0, U_SW1 = -3.99, 2.78
V_SW0 = -13.63

T_WALL = 0.34
Z_F1 = 3.60
Z_F2 = 6.95
Z_TURRET = 7.30

def _add_window_axis(mb, gl, axis, coord_out, s0, s1, z0, z1, out_side="-", cols=2, rows=2, frosted=False, sill_mk="stone_trim"):
    """Add crisp framed Tudor multi-pane window with outward-normal single-sheet glass & stone sill."""
    sgn = -1.0 if out_side == "-" else 1.0
    # Frame sits slightly recessed inside wall thickness
    c_frm = coord_out - sgn * 0.08
    c_gls = coord_out - sgn * 0.14
    fw = 0.055; fd = 0.065
    gmk = "glass_frost" if frosted else "glass"

    def bx(ca, cb, sa, sb, za, zb, mk):
        if axis == "U":
            mb.box(ca, cb, sa, sb, za, zb, mk)
        else:
            mb.box(sa, sb, ca, cb, za, zb, mk)

    # Outer frame 4 bars inset 4mm inside masonry opening reveal (ZERO SAT overlap!)
    s0i, s1i, z0i, z1i = s0 + 0.004, s1 - 0.004, z0 + 0.004, z1 - 0.004
    bx(c_frm - fd, c_frm + fd, s0i, s1i, z0i, z0i + fw, "bronze")
    bx(c_frm - fd, c_frm + fd, s0i, s1i, z1i - fw, z1i, "bronze")
    bx(c_frm - fd, c_frm + fd, s0i, s0i + fw, z0i + fw + 0.002, z1i - fw - 0.002, "bronze")
    bx(c_frm - fd, c_frm + fd, s1i - fw, s1i, z0i + fw + 0.002, z1i - fw - 0.002, "bronze")

    # Projecting stone sill + subtle lintel header
    if sill_mk:
        bx(coord_out + sgn * 0.06, coord_out - sgn * 0.12, s0 - 0.06, s1 + 0.06, z0 - 0.08, z0 - 0.002, sill_mk)
        bx(coord_out + sgn * 0.03, coord_out - sgn * 0.10, s0 - 0.04, s1 + 0.04, z1 + 0.002, z1 + 0.11, sill_mk)

    # Mullions (vertical & horizontal) cleanly inset from frame
    in_s0, in_s1 = s0 + fw + 0.004, s1 - fw - 0.004
    in_z0, in_z1 = z0 + fw + 0.004, z1 - fw - 0.004
    for i in range(1, cols):
        ms = in_s0 + (in_s1 - in_s0) * i / cols
        bx(c_frm - 0.028, c_frm + 0.028, ms - 0.018, ms + 0.018, in_z0, in_z1, "bronze")
    for j in range(1, rows):
        mz = in_z0 + (in_z1 - in_z0) * j / rows
        # Split horizontal muntin cleanly around vertical mullions to guarantee 0 SAT overlap!
        for i in range(cols):
            xa = in_s0 + (in_s1 - in_s0) * i / cols + (0.020 if i > 0 else 0.0)
            xb = in_s0 + (in_s1 - in_s0) * (i + 1) / cols - (0.020 if i < cols - 1 else 0.0)
            bx(c_frm - 0.022, c_frm + 0.022, xa, xb, mz - 0.014, mz + 0.014, "bronze")

    # Per-lite single-sheet outward-normal glazing quads (zero mullion obstruction!)
    for i in range(cols):
        xa = in_s0 + (in_s1 - in_s0) * i / cols + (0.020 if i > 0 else 0.0)
        xb = in_s0 + (in_s1 - in_s0) * (i + 1) / cols - (0.020 if i < cols - 1 else 0.0)
        for j in range(rows):
            za = in_z0 + (in_z1 - in_z0) * j / rows + (0.016 if j > 0 else 0.0)
            zb = in_z0 + (in_z1 - in_z0) * (j + 1) / rows - (0.016 if j < rows - 1 else 0.0)
            if axis == "U":
                if out_side == "-":
                    gl.quad((c_gls, xb, za), (c_gls, xa, za), (c_gls, xa, zb), (c_gls, xb, zb), gmk)
                else:
                    gl.quad((c_gls, xa, za), (c_gls, xb, za), (c_gls, xb, zb), (c_gls, xa, zb), gmk)
            else:
                if out_side == "-":
                    gl.quad((xa, c_gls, za), (xb, c_gls, za), (xb, c_gls, zb), (xa, c_gls, zb), gmk)
                else:
                    gl.quad((xb, c_gls, za), (xa, c_gls, za), (xa, c_gls, zb), (xb, c_gls, zb), gmk)

def _build_angled_wall_with_hole(mb, gl, pA, pB, z0, z1, thick, holes, mk_out, mk_in="plaster", is_door=False):
    """Build an exact canted/octagonal turret facet wall from pA -> pB (in UV) with outward normal pointing RIGHT of A->B (Wait: CCW exterior!).
    For West turrets, walking South->North (v increases): tangent T=(tu,tv), outward West normal N=(-tv, tu)!
    """
    du, dv = pB[0] - pA[0], pB[1] - pA[1]
    L = math.hypot(du, dv)
    tu, tv = du / L, dv / L
    # For ALL West turret facets (p13..p16 & p17..p00), outward normal ALWAYS has nu < 0 (pointing West!)
    nu, nv = -tv, tu
    if nu > 0:
        nu, nv = -nu, -nv
    # Right-hand tangent along outer face (so (q1-q0) x (0,0,1) = outward normal!)
    # If outward is (nu, nv), then horizontal tangent R going left-to-right when viewed from outside is (-nv, nu)
    ru, rv = -nv, nu
    # Order p0 -> p1 along R
    if (pB[0] - pA[0]) * ru + (pB[1] - pA[1]) * rv < 0:
        p0, p1 = pB, pA
    else:
        p0, p1 = pA, pB

    def pt(s, d, z):
        # s along p0->p1 (0..L), d inward along -N (0=outer, thick=inner)
        return (p0[0] + s * ru - d * nu, p0[1] + s * rv - d * nv, z)

    def emit_strip(sa, sb, za, zb):
        if sb - sa < 1e-4 or zb - za < 1e-4:
            return
        # Outer face (+N)
        mb.quad(pt(sa, 0.0, za), pt(sb, 0.0, za), pt(sb, 0.0, zb), pt(sa, 0.0, zb), mk_out)
        # Inner face (-N)
        mb.quad(pt(sb, thick, za), pt(sa, thick, za), pt(sa, thick, zb), pt(sb, thick, zb), mk_in)

    holes = sorted(holes, key=lambda h: h[0])
    cur = 0.0
    for hs0, hs1, hz0, hz1, kind in holes:
        if hs0 > cur + 1e-4:
            emit_strip(cur, hs0, z0, z1)
        if hz0 > z0 + 1e-4:
            emit_strip(hs0, hs1, z0, hz0)
        if z1 > hz1 + 1e-4:
            emit_strip(hs0, hs1, hz1, z1)
        # 4 reveal jambs
        if hz0 > z0 + 1e-4:
            mb.quad(pt(hs0, 0.0, hz0), pt(hs0, thick, hz0), pt(hs1, thick, hz0), pt(hs1, 0.0, hz0), "stone_trim")
        if z1 > hz1 + 1e-4:
            mb.quad(pt(hs1, 0.0, hz1), pt(hs1, thick, hz1), pt(hs0, thick, hz1), pt(hs0, 0.0, hz1), "stone_trim")
        mb.quad(pt(hs0, thick, hz0), pt(hs0, 0.0, hz0), pt(hs0, 0.0, hz1), pt(hs0, thick, hz1), "stone_trim")
        mb.quad(pt(hs1, 0.0, hz0), pt(hs1, thick, hz0), pt(hs1, thick, hz1), pt(hs1, 0.0, hz1), "stone_trim")

        # Window or arched oak front door inside hole!
        if kind == "door":
            # Carved limestone Tudor surround projecting slightly proud on outer face
            dd = -0.06
            for (a, b, za, zb) in [
                (hs0 - 0.14, hs0, hz0, hz1 + 0.18),
                (hs1, hs1 + 0.14, hz0, hz1 + 0.18),
                (hs0, hs1, hz1, hz1 + 0.22),
            ]:
                # 3D limestone molding bars
                mb.quad(pt(a, dd, za), pt(b, dd, za), pt(b, dd, zb), pt(a, dd, zb), "stone_trim")
                mb.quad(pt(a, dd, zb), pt(b, dd, zb), pt(b, 0.0, zb), pt(a, 0.0, zb), "stone_trim")
                mb.quad(pt(a, 0.0, za), pt(a, dd, za), pt(a, dd, zb), pt(a, 0.0, zb), "stone_trim")
                mb.quad(pt(b, dd, za), pt(b, 0.0, za), pt(b, 0.0, zb), pt(b, dd, zb), "stone_trim")
            # Recessed solid dark oak paneled door (with top vision lite)
            d_o, d_i = 0.15, 0.22
            # Lower solid oak door + rails around small upper vision window
            vs0, vs1, vz0, vz1 = hs0 + 0.24, hs1 - 0.24, hz1 - 0.72, hz1 - 0.24
            for a, b, za, zb in [
                (hs0 + 0.03, hs1 - 0.03, hz0 + 0.02, vz0),
                (hs0 + 0.03, hs1 - 0.03, vz1, hz1 - 0.03),
                (hs0 + 0.03, vs0, vz0, vz1),
                (vs1, hs1 - 0.03, vz0, vz1),
            ]:
                mb.quad(pt(a, d_o, za), pt(b, d_o, za), pt(b, d_o, zb), pt(a, d_o, zb), "oak_door")
                mb.quad(pt(b, d_i, za), pt(a, d_i, za), pt(a, d_i, zb), pt(b, d_i, zb), "oak_door")
            # Door glass vision pane (outward normal!)
            gl.quad(pt(vs0, 0.185, vz0), pt(vs1, 0.185, vz0), pt(vs1, 0.185, vz1), pt(vs0, 0.185, vz1), "glass")
            # Brass kickplate & handle
            mb.quad(pt(hs0 + 0.06, d_o - 0.008, hz0 + 0.03), pt(hs1 - 0.06, d_o - 0.008, hz0 + 0.03),
                    pt(hs1 - 0.06, d_o - 0.008, hz0 + 0.26), pt(hs0 + 0.06, d_o - 0.008, hz0 + 0.26), "brass")
            mb.quad(pt(hs1 - 0.18, d_o - 0.035, hz0 + 0.98), pt(hs1 - 0.11, d_o - 0.035, hz0 + 0.98),
                    pt(hs1 - 0.11, d_o - 0.035, hz0 + 1.18), pt(hs1 - 0.18, d_o - 0.035, hz0 + 1.18), "brass")
        else:
            # Dark bronze window frame + mullions + single-sheet outward glass
            cols = 2 if (hs1 - hs0) > 0.85 else 1
            fw = 0.05; d_f = 0.09; d_g = 0.14
            # Frame outline quads (front & inner edges)
            for a, b, za, zb in [
                (hs0, hs1, hz0, hz0 + fw),
                (hs0, hs1, hz1 - fw, hz1),
                (hs0, hs0 + fw, hz0 + fw, hz1 - fw),
                (hs1 - fw, hs1, hz0 + fw, hz1 - fw),
            ]:
                mb.quad(pt(a, d_f, za), pt(b, d_f, za), pt(b, d_f, zb), pt(a, d_f, zb), "bronze")
                mb.quad(pt(b, d_f + 0.08, za), pt(a, d_f + 0.08, za), pt(a, d_f + 0.08, zb), pt(b, d_f + 0.08, zb), "bronze")
            # Center mullion + horizontal transom bar
            in_s0, in_s1 = hs0 + fw, hs1 - fw
            in_z0, in_z1 = hz0 + fw, hz1 - fw
            if cols == 2:
                ms = 0.5 * (in_s0 + in_s1)
                mb.quad(pt(ms - 0.02, d_f, in_z0), pt(ms + 0.02, d_f, in_z0), pt(ms + 0.02, d_f, in_z1), pt(ms - 0.02, d_f, in_z1), "bronze")
                mb.quad(pt(ms + 0.02, d_f + 0.06, in_z0), pt(ms - 0.02, d_f + 0.06, in_z0), pt(ms - 0.02, d_f + 0.06, in_z1), pt(ms + 0.02, d_f + 0.06, in_z1), "bronze")
            mz = 0.5 * (in_z0 + in_z1)
            mb.quad(pt(in_s0, d_f + 0.01, mz - 0.016), pt(in_s1, d_f + 0.01, mz - 0.016), pt(in_s1, d_f + 0.01, mz + 0.016), pt(in_s0, d_f + 0.01, mz + 0.016), "bronze")
            # Projecting limestone sill
            mb.quad(pt(hs0 - 0.04, -0.05, hz0 - 0.08), pt(hs1 + 0.04, -0.05, hz0 - 0.08),
                    pt(hs1 + 0.04, -0.05, hz0), pt(hs0 - 0.04, -0.05, hz0), "stone_trim")
            mb.quad(pt(hs0 - 0.04, -0.05, hz0), pt(hs1 + 0.04, -0.05, hz0),
                    pt(hs1 + 0.04, 0.0, hz0), pt(hs0 - 0.04, 0.0, hz0), "stone_trim")
            # Per-lite single-sheet outward-normal glazing quads (clear of mullions!)
            s_cells = [(in_s0, 0.5 * (in_s0 + in_s1) - 0.022), (0.5 * (in_s0 + in_s1) + 0.022, in_s1)] if cols == 2 else [(in_s0, in_s1)]
            z_cells = [(in_z0, mz - 0.018), (mz + 0.018, in_z1)]
            for sa, sb in s_cells:
                for za, zb in z_cells:
                    gl.quad(pt(sa, d_g, za), pt(sb, d_g, za), pt(sb, d_g, zb), pt(sa, d_g, zb), "glass")
        cur = max(cur, hs1)
    if L > cur + 1e-4:
        emit_strip(cur, L, z0, z1)
    # Top cap buried inside overhanging turret parapet cornice & bottom rests on grade -> omit to eliminate mitered corner cap overlap!

def build_exterior_shell(mats, col, root):
    mb = MeshBuilder("KDR_Ext_Shell", mats)
    gl = MeshBuilder("KDR_Ext_Glazing", mats)

    # 1. WEST CENTER WALL (between SW & NW turrets: v in [-4.74, +6.52])
    # 1F Limestone (Z=0..3.60): 3-part broad Tudor picture window + 2 flanking narrow lancets (gsv_01/02!)
    w1_holes = [
        (-3.68, -2.98, 1.32, 2.52),
        (-1.68,  2.18, 1.05, 2.68),
        ( 3.22,  3.92, 1.32, 2.52),
    ]
    mb.wall_with_holes("U", U_W_MAIN, T_WALL, -4.74, 6.52, 0.0, Z_F1, w1_holes, "limestone", "plaster", out_side="-", mk_jamb="stone_trim")
    _add_window_axis(mb, gl, "U", U_W_MAIN, -3.68, -2.98, 1.32, 2.52, "-", cols=1, rows=2)
    _add_window_axis(mb, gl, "U", U_W_MAIN, -1.68,  2.18, 1.05, 2.68, "-", cols=3, rows=2)
    _add_window_axis(mb, gl, "U", U_W_MAIN,  3.22,  3.92, 1.32, 2.52, "-", cols=1, rows=2)

    # 2F Cantilevered Cream Stucco + Dark Tudor Half-Timbering (Z=3.60..6.95)
    # 3 symmetric paired windows aligned directly under the 3 West roof dormers!
    w2_holes = [
        (-3.30, -1.90, 4.68, 6.32),
        (-0.05,  1.35, 4.68, 6.32),
        ( 3.20,  4.60, 4.68, 6.32),
    ]
    mb.wall_with_holes("U", U_W_MAIN - 0.06, T_WALL + 0.06, -4.74, 6.52, Z_F1 + 0.005, Z_F2, w2_holes, "stucco", "plaster", out_side="-", mk_jamb="timber")
    for s0, s1, z0, z1 in w2_holes:
        _add_window_axis(mb, gl, "U", U_W_MAIN - 0.06, s0, s1, z0, z1, "-", cols=2, rows=2, sill_mk="timber")

    # Iconic West 2F Dark Espresso-Brown Tudor Half-Timber Framing (exact match to gsv_01/02!)
    tu_out = U_W_MAIN - 0.13
    tu_in  = U_W_MAIN - 0.062
    # Horizontal bressummer jetty beam (bottom) & eave cornice beam (top)
    mb.box(tu_out - 0.02, U_W_MAIN - 0.002, -4.76, 6.54, Z_F1 - 0.08, Z_F1 + 0.24, "timber")
    mb.box(tu_out - 0.02, tu_in, -4.76, 6.54, Z_F2 - 0.28, Z_F2 + 0.02, "timber")
    # Vertical timber posts dividing stucco bays (10 crisp posts)
    v_posts = [-4.68, -3.98, -3.40, -1.80, -0.95, -0.15, 1.45, 2.30, 3.10, 4.70, 5.55, 6.42]
    for vp in v_posts:
        mb.box(tu_out, tu_in, vp - 0.075, vp + 0.075, Z_F1 + 0.242, Z_F2 - 0.282, "timber")
    # Under-window horizontal sill rails + twin vertical short timber struts beneath each 2F window (gsv_02!)
    for s0, s1, z0, z1 in w2_holes:
        mb.box(tu_out, tu_in, s0 - 0.02, s1 + 0.02, z0 - 0.18, z0 - 0.02, "timber")
        vm = 0.5 * (s0 + s1)
        mb.box(tu_out, tu_in, vm - 0.065, vm + 0.065, Z_F1 + 0.242, z0 - 0.182, "timber")

    # 2. TWIN OCTAGONAL / CANTED INDIANA LIMESTONE BAY TURRETS (exact Purdue GIS FID 801 vertices!)
    # Split cleanly into 1F (0..Z_F1) and 2F (Z_F1+0.003..Z_TURRET) so 1F & 2F stacked openings NEVER block each other!
    p13, p14, p15, p16 = RING_UV[13], RING_UV[14], RING_UV[15], RING_UV[16]
    _build_angled_wall_with_hole(mb, gl, p13, p14, 0.0, Z_F1, 0.34, [(0.40, 0.96, 1.25, 2.48, "win")], "limestone")
    _build_angled_wall_with_hole(mb, gl, p13, p14, Z_F1 + 0.003, Z_TURRET, 0.34, [(0.40, 0.96, 4.65, 6.18, "win")], "limestone")
    _build_angled_wall_with_hole(mb, gl, p14, p15, 0.0, Z_F1, 0.34, [(0.45, 1.65, 0.10, 2.65, "door")], "limestone")
    _build_angled_wall_with_hole(mb, gl, p14, p15, Z_F1 + 0.003, Z_TURRET, 0.34, [(0.38, 1.72, 4.65, 6.20, "win")], "limestone")
    _build_angled_wall_with_hole(mb, gl, p15, p16, 0.0, Z_F1, 0.34, [(0.28, 0.78, 1.25, 2.48, "win")], "limestone")
    _build_angled_wall_with_hole(mb, gl, p15, p16, Z_F1 + 0.003, Z_TURRET, 0.34, [(0.28, 0.78, 4.65, 6.18, "win")], "limestone")

    # Carved Circular Limestone KDR Crest Medallion above SW Entrance Door (Z=3.20..4.15, proud of p14->p15!)
    du, dv = p15[0] - p14[0], p15[1] - p14[1]
    L14 = math.hypot(du, dv)
    nu, nv = -dv / L14, du / L14
    if nu > 0: nu, nv = -nu, -nv
    ru, rv = -nv, nu
    mid_sw = (0.5 * (p14[0] + p15[0]), 0.5 * (p14[1] + p15[1]))
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    mb.quad(
        (mid_sw[0] - 0.42 * ru + 0.04 * nu, mid_sw[1] - 0.42 * rv + 0.04 * nv, 3.22),
        (mid_sw[0] + 0.42 * ru + 0.04 * nu, mid_sw[1] + 0.42 * rv + 0.04 * nv, 3.22),
        (mid_sw[0] + 0.42 * ru + 0.04 * nu, mid_sw[1] + 0.42 * rv + 0.04 * nv, 4.06),
        (mid_sw[0] - 0.42 * ru + 0.04 * nu, mid_sw[1] - 0.42 * rv + 0.04 * nv, 4.06),
        "tex_sw_crst", uvs=uv01,
    )

    # NW "ΚΔΡ" Turret: v17 -> v18 -> v19 -> v00 (split cleanly into 1F & 2F!)
    p17, p18, p19, p00 = RING_UV[17], RING_UV[18], RING_UV[19], RING_UV[0]
    _build_angled_wall_with_hole(mb, gl, p17, p18, 0.0, Z_F1, 0.34, [(0.32, 0.88, 1.15, 2.55, "win")], "limestone")
    _build_angled_wall_with_hole(mb, gl, p17, p18, Z_F1 + 0.003, Z_TURRET, 0.34, [(0.32, 0.88, 4.65, 6.20, "win")], "limestone")
    _build_angled_wall_with_hole(mb, gl, p18, p19, 0.0, Z_F1, 0.34, [(0.32, 1.64, 1.15, 2.55, "win")], "limestone")
    _build_angled_wall_with_hole(mb, gl, p18, p19, Z_F1 + 0.003, Z_TURRET, 0.34, [(0.32, 1.64, 4.65, 6.20, "win")], "limestone")
    _build_angled_wall_with_hole(mb, gl, p19, p00, 0.0, Z_F1, 0.34, [(0.42, 0.98, 1.15, 2.55, "win")], "limestone")
    _build_angled_wall_with_hole(mb, gl, p19, p00, Z_F1 + 0.003, Z_TURRET, 0.34, [(0.42, 0.98, 4.65, 6.20, "win")], "limestone")

    # Princeton Orange "ΚΔΡ" Spandrel Plaque on NW Turret Front Face (Z=3.05..4.15, matching gsv_02!)
    du2, dv2 = p19[0] - p18[0], p19[1] - p18[1]
    L18 = math.hypot(du2, dv2)
    nu2, nv2 = -dv2 / L18, du2 / L18
    if nu2 > 0: nu2, nv2 = -nu2, -nv2
    ru2, rv2 = -nv2, nu2
    mid_nw = (0.5 * (p18[0] + p19[0]), 0.5 * (p18[1] + p19[1]))
    mb.quad(
        (mid_nw[0] - 0.56 * ru2 + 0.03 * nu2, mid_nw[1] - 0.56 * rv2 + 0.03 * nv2, 3.02),
        (mid_nw[0] + 0.56 * ru2 + 0.03 * nu2, mid_nw[1] + 0.56 * rv2 + 0.03 * nv2, 3.02),
        (mid_nw[0] + 0.56 * ru2 + 0.03 * nu2, mid_nw[1] + 0.56 * rv2 + 0.03 * nv2, 4.14),
        (mid_nw[0] - 0.56 * ru2 + 0.03 * nu2, mid_nw[1] - 0.56 * rv2 + 0.03 * nv2, 4.14),
        "tex_nw_ltr", uvs=uv01,
    )

    # Molded Overhanging Limestone Parapet Cornices & Flat Roof Caps on BOTH Turrets (Z=7.02..7.36)!
    for pts_t in [
        [p13, p14, p15, p16, (-4.90, p16[1]), (-4.90, p13[1])],
        [p17, p18, p19, p00, (-4.90, p00[1]), (-4.90, p17[1])],
    ]:
        c_u = sum(p[0] for p in pts_t) / len(pts_t)
        c_v = sum(p[1] for p in pts_t) / len(pts_t)
        exp = []; ins = []
        for idx_p, (pu, pv) in enumerate(pts_t):
            dx, dy = pu - c_u, pv - c_v
            ln = math.hypot(dx, dy) + 1e-6
            if idx_p < 4:
                exp.append((pu + 0.14 * dx / ln, pv + 0.14 * dy / ln))
                ins.append((pu - 0.24 * dx / ln, pv - 0.24 * dy / ln))
            else:
                exp.append((pu, pv))
                ins.append((pu - 0.08, pv))
        mb.prism_uv(exp, Z_TURRET - 0.24, Z_TURRET + 0.06, "stone_trim")
        mb.prism_uv(ins, Z_TURRET - 0.10, Z_TURRET - 0.02, "epdm", skip_b=True)

    # 3. WEST NARROW OUTER END BAYS (SW v12..v13 & NW v00..v01) + Bronze Rainwater Downspouts!
    for va, vb in [(V_S_MAIN, p13[1]), (p00[1], V_N_MAIN)]:
        mb.wall_with_holes("U", U_W_END, T_WALL, va, vb, 0.0, Z_F1, [], "limestone", "plaster", out_side="-")
        mb.wall_with_holes("U", U_W_END - 0.06, T_WALL + 0.06, va, vb, Z_F1 + 0.005, Z_F2, [], "stucco", "plaster", out_side="-")
        # Tudor jetty & vertical center timber post + rainwater downspout (gsv_01/03!)
        mb.box(U_W_END - 0.14, U_W_END - 0.002, va, vb, Z_F1 - 0.08, Z_F1 + 0.24, "timber")
        mb.box(U_W_END - 0.14, U_W_END - 0.062, va, vb, Z_F2 - 0.26, Z_F2 + 0.02, "timber")
        vm = 0.5 * (va + vb)
        mb.box(U_W_END - 0.13, U_W_END - 0.062, vm - 0.07, vm + 0.07, Z_F1 + 0.242, Z_F2 - 0.262, "timber")
        mb.cyl_z(U_W_END - 0.19, vm, 0.02, Z_F2 - 0.12, 0.045, 0.045, segs=10, mk="bronze")

    # 4. EAST REAR LONG FACADE (u = +6.0685..+6.4085, v in [-9.67, +11.50])
    e1_holes = [
        (-7.60, -6.20, 1.15, 2.55),
        (-3.20, -1.50, 1.15, 2.55),
        ( 1.20,  2.90, 1.15, 2.55),
        ( 7.20,  8.30, 0.05, 2.35),  # Rear service/kitchen entry door!
    ]
    mb.wall_with_holes("U", U_E - T_WALL, T_WALL, V_S_MAIN, V_N_MAIN, 0.0, Z_F1, e1_holes, "limestone", "plaster", out_side="+", mk_jamb="stone_trim")
    for s0, s1, z0, z1 in e1_holes[:3]:
        _add_window_axis(mb, gl, "U", U_E, s0, s1, z0, z1, "+", cols=2, rows=2)
    # Rear dark oak service door w/ glass vision lite
    mb.box(U_E - 0.18, U_E - 0.11, 7.22, 8.28, 0.06, 1.50, "oak_door")
    mb.box(U_E - 0.18, U_E - 0.11, 7.22, 8.28, 2.15, 2.33, "oak_door")
    mb.box(U_E - 0.18, U_E - 0.11, 7.22, 7.44, 1.50, 2.15, "oak_door")
    mb.box(U_E - 0.18, U_E - 0.11, 8.06, 8.28, 1.50, 2.15, "oak_door")
    gl.quad((U_E - 0.145, 7.44, 1.50), (U_E - 0.145, 8.06, 1.50), (U_E - 0.145, 8.06, 2.15), (U_E - 0.145, 7.44, 2.15), "glass")

    # East 2F Cream Stucco + Vertical Tudor Half-Timbering (4 paired windows; v=+2.6..+4.0 is Frosted Bathroom Privacy Window!)
    e2_holes = [
        (-7.60, -6.20, 4.68, 6.22),
        (-2.60, -1.20, 4.68, 6.22),
        ( 2.60,  4.00, 4.95, 6.18),  # F2 Communal Bathroom Frosted Privacy Window!
        ( 7.60,  9.00, 4.68, 6.22),
    ]
    mb.wall_with_holes("U", U_E - T_WALL, T_WALL + 0.06, V_S_MAIN, V_N_MAIN, Z_F1 + 0.005, Z_F2, e2_holes, "stucco", "plaster", out_side="+", mk_jamb="timber")
    for idx_w, (s0, s1, z0, z1) in enumerate(e2_holes):
        _add_window_axis(mb, gl, "U", U_E + 0.06, s0, s1, z0, z1, "+", cols=2, rows=2, frosted=(idx_w == 2), sill_mk="timber")
    # East 2F Tudor timbering
    mb.box(U_E + 0.002, U_E + 0.13, V_S_MAIN, V_N_MAIN, Z_F1 - 0.08, Z_F1 + 0.24, "timber")
    mb.box(U_E + 0.062, U_E + 0.13, V_S_MAIN, V_N_MAIN, Z_F2 - 0.26, Z_F2 + 0.02, "timber")
    for vp in [-9.4, -7.8, -6.0, -4.4, -2.8, -1.0, 0.8, 2.4, 4.2, 5.9, 7.4, 9.2, 11.2]:
        mb.box(U_E + 0.062, U_E + 0.125, vp - 0.07, vp + 0.07, Z_F1 + 0.242, Z_F2 - 0.262, "timber")

    # 5. NORTH MAIN RETURN WALLS + PROJECTING NORTH WING 1F LIMESTONE (butted cleanly inside E/W walls -> 0 corner SAT!)
    mb.wall_with_holes("V", V_N_MAIN - T_WALL, T_WALL, U_W_END + T_WALL + 0.005, U_NW0, 0.0, Z_F1, [(-4.45, -3.25, 1.15, 2.55)], "limestone", "plaster", out_side="+", mk_jamb="stone_trim")
    _add_window_axis(mb, gl, "V", V_N_MAIN, -4.45, -3.25, 1.15, 2.55, "+", cols=2, rows=2)
    mb.wall_with_holes("V", V_N_MAIN - T_WALL, T_WALL, U_NW1, U_E - T_WALL - 0.005, 0.0, Z_F1, [], "limestone", "plaster", out_side="+")

    # Projecting North Wing 1F Limestone (Z=0..4.00m): 2 symmetrical paired windows on North face (gsv_08 & gsv_10!)
    Z_NW1 = 4.00
    nw_holes = [(-1.45, -0.05, 1.18, 2.62), (1.45, 2.85, 1.18, 2.62)]
    mb.wall_with_holes("V", V_NW1 - T_WALL, T_WALL, U_NW0, U_NW1, 0.0, Z_NW1, nw_holes, "limestone", "plaster", out_side="+", mk_jamb="stone_trim")
    for s0, s1, z0, z1 in nw_holes:
        _add_window_axis(mb, gl, "V", V_NW1, s0, s1, z0, z1, "+", cols=2, rows=2)
    # North Wing West & East return walls (v in [+11.505, +13.295])
    mb.wall_with_holes("U", U_NW0, T_WALL, V_N_MAIN + 0.005, V_NW1 - T_WALL - 0.005, 0.0, Z_NW1, [], "limestone", "plaster", out_side="-")
    mb.wall_with_holes("U", U_NW1 - T_WALL, T_WALL, V_N_MAIN + 0.005, V_NW1 - T_WALL - 0.005, 0.0, Z_NW1, [], "limestone", "plaster", out_side="+")

    # 6. SOUTH MAIN RETURN WALLS + PROJECTING SOUTH WING 1F LIMESTONE (butted cleanly inside E/W walls -> 0 corner SAT!)
    mb.wall_with_holes("V", V_S_MAIN, T_WALL, U_W_END + T_WALL + 0.005, U_SW0, 0.0, Z_F1, [], "limestone", "plaster", out_side="-")
    mb.wall_with_holes("V", V_S_MAIN, T_WALL, U_SW1, U_E - T_WALL - 0.005, 0.0, Z_F1, [(3.85, 5.25, 1.15, 2.55)], "limestone", "plaster", out_side="-", mk_jamb="stone_trim")
    _add_window_axis(mb, gl, "V", V_S_MAIN, 3.85, 5.25, 1.15, 2.55, "-", cols=2, rows=2)

    # Projecting South Sunroom/Library Wing 1F Limestone (Z=0..4.00m): paired windows on W, S, E (gsv_03/05!)
    Z_SW1 = 4.00
    mb.wall_with_holes("U", U_SW0, T_WALL, V_SW0 + T_WALL + 0.005, V_S_MAIN - 0.005, 0.0, Z_SW1, [(-12.35, -10.95, 1.18, 2.62)], "limestone", "plaster", out_side="-", mk_jamb="stone_trim")
    _add_window_axis(mb, gl, "U", U_SW0, -12.35, -10.95, 1.18, 2.62, "-", cols=2, rows=2)
    mb.wall_with_holes("U", U_SW1 - T_WALL, T_WALL, V_SW0 + T_WALL + 0.005, V_S_MAIN - 0.005, 0.0, Z_SW1, [(-12.35, -10.95, 1.18, 2.62)], "limestone", "plaster", out_side="+", mk_jamb="stone_trim")
    _add_window_axis(mb, gl, "U", U_SW1, -12.35, -10.95, 1.18, 2.62, "+", cols=2, rows=2)
    mb.wall_with_holes("V", V_SW0, T_WALL, U_SW0, U_SW1, 0.0, Z_SW1, [(-1.80, 0.60, 1.18, 2.62)], "limestone", "plaster", out_side="-", mk_jamb="stone_trim")
    _add_window_axis(mb, gl, "V", V_SW0, -1.80, 0.60, 1.18, 2.62, "-", cols=3, rows=2)

    o_shell = mb.to_object(col, root, recalc=False)
    o_glaze = gl.to_object(col, root, recalc=False)
    return o_shell, o_glaze
