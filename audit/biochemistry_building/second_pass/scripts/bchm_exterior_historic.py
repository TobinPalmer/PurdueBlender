import math
from bchm_common import (
    B_FRM, Frame2D, Z_BASE, Z_L1C, Z_L2, Z_L2C, Z_L3, Z_L3C, Z_CORN,
    Z_W81, Z_WLINK, Z_NW1, Z_IC1, T_WALL,
    W_EN, W_EP, W_SH, W_SP, W_CONN, W_W81, W_WN, W_NW1, W_IC1,
)

def _wall_fr(s0, d0, s1, d1):
    """Frame2D whose +s runs from (s0,d0)->(s1,d1) in B_FRM and +d points inward (left of vector)."""
    p0 = B_FRM.xy(s0, d0)
    p1 = B_FRM.xy(s1, d1)
    return Frame2D(p0, p1)

def _add_georgian_window(mb, fr, sc, w, z0, z1, m_sash="white_sash", m_glass="glass", panes_x=2, panes_z=3, sill_h=0.14):
    """Recessed Georgian Revival multi-pane white double-hung window w/ limestone sill & key-lintel."""
    hw = 0.5 * w
    # Limestone sill projecting slightly proud (-0.07 .. 0.08)
    mb.fbox(fr, sc - hw - 0.08, sc + hw + 0.08, -0.07, 0.08, z0 - sill_h, z0, "limestone")
    # Flat jack-arch limestone lintel above window
    mb.fbox(fr, sc - hw - 0.07, sc + hw + 0.07, -0.04, 0.06, z1, z1 + 0.22, "limestone")
    # Outer white frame (inset inside opening d = 0.08 .. 0.24)
    ft = 0.055
    mb.fbox(fr, sc - hw, sc - hw + ft, 0.08, 0.24, z0, z1, m_sash)
    mb.fbox(fr, sc + hw - ft, sc + hw, 0.08, 0.24, z0, z1, m_sash)
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.08, 0.24, z0, z0 + ft, m_sash)
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.08, 0.24, z1 - ft, z1, m_sash)
    # Interior recessed casing
    mb.fbox(fr, sc - hw - 0.04, sc + hw + 0.04, T_WALL - 0.02, T_WALL + 0.015, z0 - 0.05, z0, "oak_trim")
    # Center meeting rail + muntins
    zm = 0.5 * (z0 + z1)
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.13, 0.19, zm - 0.022, zm + 0.022, m_sash)
    iw = w - 2 * ft
    for ix in range(1, panes_x):
        sx = sc - hw + ft + iw * ix / panes_x
        mb.fbox(fr, sx - 0.012, sx + 0.012, 0.145, 0.175, z0 + ft, zm - 0.022, m_sash)
        mb.fbox(fr, sx - 0.012, sx + 0.012, 0.145, 0.175, zm + 0.022, z1 - ft, m_sash)
    for iz in range(1, panes_z):
        zz = z0 + ft + (z1 - z0 - 2 * ft) * iz / panes_z
        if abs(zz - zm) > 0.08:
            mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.145, 0.175, zz - 0.012, zz + 0.012, m_sash)
    # Single clean clear glazing plane strictly inside sash (ZERO overlapping faces!)
    mb.quad(fr.pt(sc - hw + ft, 0.16, z0 + ft), fr.pt(sc + hw - ft, 0.16, z0 + ft),
            fr.pt(sc + hw - ft, 0.16, z1 - ft), fr.pt(sc - hw + ft, 0.16, z1 - ft), m_glass)

def _add_bronze_slit_window(mb, fr, sc, w, z0, z1):
    """1981 Late-Modernist recessed dark-bronze vertical slit window."""
    hw = 0.5 * w; ft = 0.055
    mb.fbox(fr, sc - hw - 0.04, sc + hw + 0.04, -0.03, 0.08, z0 - 0.10, z0, "limestone")
    mb.fbox(fr, sc - hw, sc - hw + ft, 0.10, 0.28, z0, z1, "bronze")
    mb.fbox(fr, sc + hw - ft, sc + hw, 0.10, 0.28, z0, z1, "bronze")
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.10, 0.28, z0, z0 + ft, "bronze")
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.10, 0.28, z1 - ft, z1, "bronze")
    zm = 0.5 * (z0 + z1)
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.14, 0.24, zm - 0.025, zm + 0.025, "bronze")
    mb.quad(fr.pt(sc - hw + ft, 0.19, z0 + ft), fr.pt(sc + hw - ft, 0.19, z0 + ft),
            fr.pt(sc + hw - ft, 0.19, z1 - ft), fr.pt(sc - hw + ft, 0.19, z1 - ft), "glass")

def _add_bronze_double_door(mb, fr, sc, w=2.50, z0=Z_BASE, z1=4.25):
    """Monumental dark-bronze double entry doors w/ multi-pane glass transom & pulls."""
    hw = 0.5 * w; ft = 0.075; zt = z0 + 2.18
    mb.fbox(fr, sc - hw, sc - hw + ft, 0.06, 0.28, z0, z1, "bronze")
    mb.fbox(fr, sc + hw - ft, sc + hw, 0.06, 0.28, z0, z1, "bronze")
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.06, 0.28, z1 - ft, z1, "bronze")
    mb.fbox(fr, sc - hw + ft, sc + hw - ft, 0.06, 0.28, zt - 0.04, zt + 0.04, "bronze")
    # Center astragal + bottom bronze kickplates
    mb.fbox(fr, sc - 0.035, sc + 0.035, 0.10, 0.22, z0, zt - 0.04, "bronze")
    mb.fbox(fr, sc - hw + ft, sc - 0.035, 0.11, 0.20, z0, z0 + 0.42, "bronze")
    mb.fbox(fr, sc + 0.035, sc + hw - ft, 0.11, 0.20, z0, z0 + 0.42, "bronze")
    # Bronze door pulls
    for sx in (sc - 0.14, sc + 0.14):
        mb.fbox(fr, sx - 0.018, sx + 0.018, 0.02, 0.11, z0 + 0.90, z0 + 1.32, "brass")
    # Transom muntins
    for k in (-0.33, 0.0, 0.33):
        sx = sc + k * (w - 2 * ft)
        mb.fbox(fr, sx - 0.018, sx + 0.018, 0.13, 0.20, zt + 0.04, z1 - ft, "bronze")
    # Door & transom glazing
    mb.quad(fr.pt(sc - hw + ft, 0.16, z0 + 0.42), fr.pt(sc - 0.035, 0.16, z0 + 0.42),
            fr.pt(sc - 0.035, 0.16, zt - 0.04), fr.pt(sc - hw + ft, 0.16, zt - 0.04), "glass")
    mb.quad(fr.pt(sc + 0.035, 0.16, z0 + 0.42), fr.pt(sc + hw - ft, 0.16, z0 + 0.42),
            fr.pt(sc + hw - ft, 0.16, zt - 0.04), fr.pt(sc + 0.035, 0.16, zt - 0.04), "glass")
    mb.quad(fr.pt(sc - hw + ft, 0.16, zt + 0.04), fr.pt(sc + hw - ft, 0.16, zt + 0.04),
            fr.pt(sc + hw - ft, 0.16, z1 - ft), fr.pt(sc - hw + ft, 0.16, z1 - ft), "glass")

def _add_glass_block_stair_bay(mb, fr, sc, w=1.80):
    """Side secondary dark-bronze stairwell door (0..2.35m) topped by glowing glass-block stack (2.95..9.35m)."""
    hw = 0.5 * w
    # Limestone surround for side door
    mb.fbox(fr, sc - hw - 0.10, sc + hw + 0.10, -0.05, 0.06, 2.35, 2.62, "limestone")
    mb.fbox(fr, sc - hw, sc + hw, 0.10, 0.24, 0.02, 2.35, "bronze")
    mb.fbox(fr, sc - 0.10, sc + 0.10, 0.04, 0.10, 0.95, 1.35, "brass")
    # Glass-block stairwell window stack (matching sv_01 & sv_04!)
    mb.fbox(fr, sc - hw - 0.06, sc + hw + 0.06, -0.05, 0.08, 2.85, 2.98, "limestone")
    mb.fbox(fr, sc - hw - 0.06, sc + hw + 0.06, -0.05, 0.06, 9.35, 9.52, "limestone")
    mb.fbox(fr, sc - hw, sc + hw, 0.10, 0.28, 2.98, 9.35, "glass_block", skip=("-Z", "+Z", "-S", "+S"))

def _build_georgian_facade(mb, fr, s0, s1, bay_specs, mk_brick="brick_red", z_top=Z_CORN,
                           extra_holes=(), has_belt=True, has_cornice=True, basement_wins=True):
    """Build a full-height Georgian Revival exterior wall with limestone base, L1/L2/L3 windows, belt & cornice.
    bay_specs: list of (sc, w, levels_tuple) where levels_tuple has subset of (0,1,2,3) or ('frost1', 'frost2', 'frost3').
    """
    holes_base, holes_l1, holes_l2, holes_l3 = [], [], [], []
    for a, b, za, zb in extra_holes:
        if zb <= Z_BASE + 0.05: holes_base.append((a, b, za, zb))
        elif za >= Z_L3 - 0.10: holes_l3.append((a, b, za, zb))
        elif zb <= Z_L2 + 0.05: holes_l1.append((a, b, za, zb))
        elif za >= Z_L2 - 0.05: holes_l2.append((a, b, za, zb))
        else:
            holes_l1.append((a, b, za, min(zb, Z_L2)))
            holes_l2.append((a, b, max(za, Z_L2), zb))
    for sc, w, lvls in bay_specs:
        hw = 0.5 * w
        if basement_wins and (0 in lvls):
            holes_base.append((sc - hw, sc + hw, 0.45, 1.32))
            _add_georgian_window(mb, fr, sc, w, 0.45, 1.32, panes_x=3, panes_z=1, sill_h=0.10)
        if 1 in lvls or "frost1" in lvls:
            gm = "glass_frost" if "frost1" in lvls else "glass"
            holes_l1.append((sc - hw, sc + hw, 2.48, 4.92))
            _add_georgian_window(mb, fr, sc, w, 2.48, 4.92, m_glass=gm, panes_x=2, panes_z=3)
        if 2 in lvls or "frost2" in lvls:
            gm = "glass_frost" if "frost2" in lvls else "glass"
            holes_l2.append((sc - hw, sc + hw, 6.45, 8.95))
            _add_georgian_window(mb, fr, sc, w, 6.45, 8.95, m_glass=gm, panes_x=(3 if w > 2.0 else 2), panes_z=3)
        if 3 in lvls or "frost3" in lvls:
            gm = "glass_frost" if "frost3" in lvls else "glass"
            holes_l3.append((sc - hw, sc + hw, 10.35, 12.15))
            _add_georgian_window(mb, fr, sc, w, 10.35, 12.15, m_glass=gm, panes_x=2, panes_z=2, sill_h=0.10)
            # Flanking subtle limestone pilaster strips on L3 attic frieze (exact sv_01/02 detail!)
            mb.fbox(fr, sc - hw - 0.34, sc - hw - 0.14, -0.035, 0.0, 9.95, 12.60, "limestone")
            mb.fbox(fr, sc + hw + 0.14, sc + hw + 0.34, -0.035, 0.0, 9.95, 12.60, "limestone")

    # 1. Raised Indiana limestone daylight basement (0 .. Z_BASE=1.65) — limestone exterior, plaster inner liner!
    mb.wall_holes(fr, s0, s1, -0.03, T_WALL, 0.0, Z_BASE - 0.12, holes_base, "limestone", "plaster", "plaster")
    mb.fbox(fr, s0 - 0.02, s1 + 0.02, -0.07, 0.18, Z_BASE - 0.12, Z_BASE, "limestone")
    mb.fbox(fr, s0, s1, 0.18, T_WALL, Z_BASE - 0.12, Z_BASE, "plaster")
    # 2. L1 & L2 Red-brick facade bands separated cleanly at Z_L2=5.65 (clean white plaster window reveals indoors!)
    mb.wall_holes(fr, s0, s1, 0.0, T_WALL, Z_BASE, Z_L2, holes_l1, mk_brick, "plaster", "plaster")
    mb.wall_holes(fr, s0, s1, 0.0, T_WALL, Z_L2, 9.65, holes_l2, mk_brick, "plaster", "plaster")
    # 3. Continuous Indiana limestone belt course (9.65 .. 9.95) backed by white plaster indoors (zero raw stone in L3!)
    if has_belt:
        mb.fbox(fr, s0 - 0.02, s1 + 0.02, -0.10, 0.18, 9.65, 9.95, "limestone")
        mb.fbox(fr, s0, s1, 0.18, T_WALL, 9.65, 9.95, "plaster")
    else:
        mb.fbox(fr, s0, s1, 0.0, T_WALL, 9.65, 9.95, mk_brick)
    # 4. L3 Attic-frieze brick wall (9.95 .. 12.60, clean white plaster window reveals indoors!)
    mb.wall_holes(fr, s0, s1, 0.0, T_WALL, 9.95, 12.60, holes_l3, mk_brick, "plaster", "plaster")
    # 5. Projecting Indiana limestone cornice (12.60 .. z_top=12.95)
    if has_cornice:
        mb.fbox(fr, s0 - 0.03, s1 + 0.03, -0.12, T_WALL, 12.60, 12.76, "limestone")
        mb.fbox(fr, s0 - 0.05, s1 + 0.05, -0.24, T_WALL, 12.76, z_top, "limestone")

def _add_hero_portico(mb, fr, sc, sign_mk, has_globe_piers=True):
    """Monumental 4-pilaster Indiana limestone Classical entry pavilion (East & South porticos!).
    Width 9.40m centered at sc, projects proudly outward from d=0 to d=-0.42m, plus stone staircase!
    """
    hw = 4.70
    # Continuous limestone podium cheek & main landing at Z_BASE
    mb.fbox(fr, sc - hw, sc + hw, -0.34, 0.0, 0.0, Z_BASE, "limestone")
    # 4 giant-order fluted Indiana limestone pilasters (spanning Z_BASE .. 9.65m)
    pil_xs = [sc - 4.25, sc - 1.75, sc + 1.75, sc + 4.25]
    for px in pil_xs:
        mb.fbox(fr, px - 0.44, px + 0.44, -0.44, 0.0, Z_BASE, Z_BASE + 0.48, "limestone")  # plinth
        mb.fbox(fr, px - 0.36, px + 0.36, -0.38, 0.0, Z_BASE + 0.48, 9.22, "limestone")    # shaft
        mb.fbox(fr, px - 0.46, px + 0.46, -0.46, 0.0, 9.22, 9.65, "limestone")              # capital
    # Recessed limestone portal surround framing doorway (between inner pilasters)
    mb.fbox(fr, sc - 1.39, sc + 1.39, -0.18, 0.0, 4.25, 4.72, "limestone")
    # Carved Art Deco/Classical limestone relief spandrels between L1 & L2 (in all 3 bays!)
    uv01 = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for sa, sb in [(sc - 3.85, sc - 2.15), (sc - 1.35, sc + 1.35), (sc + 2.15, sc + 3.85)]:
        mb.fbox(fr, sa, sb, -0.14, 0.0, 5.15, 6.22, "limestone")
        mb.quad(fr.pt(sa + 0.06, -0.146, 5.20), fr.pt(sb - 0.06, -0.146, 5.20),
                fr.pt(sb - 0.06, -0.146, 6.17), fr.pt(sa + 0.06, -0.146, 6.17), "tex_spandrel", uvs=uv01)
    # Monumental engraved Indiana limestone entablature frieze (Z = 9.65 .. 10.65m)
    mb.fbox(fr, sc - hw - 0.14, sc + hw + 0.14, -0.48, 0.0, 9.65, 9.82, "limestone")
    mb.fbox(fr, sc - hw - 0.08, sc + hw + 0.08, -0.40, 0.0, 9.82, 10.48, "limestone")
    mb.fbox(fr, sc - hw - 0.22, sc + hw + 0.22, -0.58, 0.0, 10.48, 10.72, "limestone")
    # Engraved signage panel on entablature face (-0.406m facing outward)
    mb.quad(fr.pt(sc - 4.10, -0.408, 9.87), fr.pt(sc + 4.10, -0.408, 9.87),
            fr.pt(sc + 4.10, -0.408, 10.43), fr.pt(sc - 4.10, -0.408, 10.43), sign_mk, uvs=uv01)
    # Recessed monumental dark-bronze doorway + flanking L1/L2 portico windows
    _add_bronze_double_door(mb, fr, sc, w=2.50, z0=Z_BASE, z1=4.25)
    # Bronze heritage wall lanterns flanking the doorway
    for lx in (sc - 1.56, sc + 1.56):
        mb.fbox(fr, lx - 0.10, lx + 0.10, -0.26, -0.02, 2.95, 3.45, "bronze")
        mb.fbox(fr, lx - 0.07, lx + 0.07, -0.23, -0.05, 3.04, 3.36, "lamp_glow")
    # Wide Indiana limestone entry staircase (9 crisp treads rising from Z=0 to Z=1.65m)
    sw = 2.85; n_steps = 9; step_d = 0.30; land_d = 1.15
    mb.fbox(fr, sc - sw, sc + sw, -0.34 - land_d, -0.34, 0.0, Z_BASE, "limestone")
    for i in range(n_steps):
        z_t = Z_BASE * (n_steps - i) / (n_steps + 1)
        d_f = -0.34 - land_d - (i + 1) * step_d
        d_b = -0.34 - land_d - i * step_d
        mb.fbox(fr, sc - sw, sc + sw, d_f, d_b, 0.0, z_t, "limestone")
    # Cheek walls & wrought-iron handrails
    d_end = -0.34 - land_d - n_steps * step_d
    for side in (-1.0, 1.0):
        cx0 = sc + side * sw if side > 0 else sc + side * (sw + 0.44)
        cx1 = sc + side * (sw + 0.44) if side > 0 else sc + side * sw
        mb.fbox(fr, cx0, cx1, d_end - 0.10, -0.34, 0.0, 1.02, "limestone")
        # Wrought-iron top rail & posts
        rx = sc + side * (sw - 0.10)
        mb.cyl_axis(fr.pt(rx, -0.55, Z_BASE + 0.92), fr.pt(rx, d_end + 0.05, 0.96), 0.024, "iron", segs=10)
        for frac in (0.0, 0.5, 1.0):
            dd = -0.55 + frac * (d_end + 0.60)
            zz = Z_BASE * (1.0 - frac) + 0.04
            mb.cyl_z(*fr.xy(rx, dd), zz, zz + 0.92, 0.020, 0.020, segs=10, mk="iron")
    # Twin carved Indiana limestone pedestals topped by glowing milk-glass globe lanterns (exact sv_01/02!)
    if has_globe_piers:
        for side in (-1.0, 1.0):
            px = sc + side * (sw + 0.22); py = d_end - 0.42
            mb.fbox(fr, px - 0.34, px + 0.34, py - 0.34, py + 0.34, 0.0, 0.28, "limestone")
            mb.fbox(fr, px - 0.28, px + 0.28, py - 0.28, py + 0.28, 0.28, 1.62, "limestone")
            mb.fbox(fr, px - 0.36, px + 0.36, py - 0.36, py + 0.36, 1.62, 1.78, "limestone")
            gx, gy = fr.xy(px, py)
            mb.cyl_z(gx, gy, 1.78, 1.98, 0.14, 0.08, segs=16, mk="bronze")
            mb.uv_sphere(gx, gy, 2.22, 0.25, "lamp_glow", segs=18, rings=12)

def build_exterior_historic(mb):
    """Build complete watertight exterior walls for BCHM: 1938/1952 Georgian Revival L-wing,
    both Classical Indiana limestone porticos, SE glass connector, 1981 West Wing, NW & Inner-Court annexes.
    """
    en_s0, en_s1, en_d0, en_d1 = W_EN
    ep_s0, ep_s1, ep_d0, ep_d1 = W_EP
    sh_s0, sh_s1, sh_d0, sh_d1 = W_SH
    sp_s0, sp_s1, sp_d0, sp_d1 = W_SP
    cn_s0, cn_s1, cn_d0, cn_d1 = W_CONN
    w8_s0, w8_s1, w8_d0, w8_d1 = W_W81
    wn_s0, wn_s1, wn_d0, wn_d1 = W_WN
    nw_s0, nw_s1, nw_d0, nw_d1 = W_NW1
    ic_s0, ic_s1, ic_d0, ic_d1 = W_IC1

    # 1. EAST FACADE (S. University St) — 3 stepped bays matching V04..V09
    # 1a. North East bay (s=22.14, d=[21.33..37.05], facing +E -> vector +N to keep inward = -E!)
    fr_en = _wall_fr(en_s1, ep_d1, en_s1, en_d1)
    _build_georgian_facade(mb, fr_en, 0.0, fr_en.L,
        [(3.2, 1.55, (0,1,2,3)), (7.6, 1.55, (0,1,2,3)), (12.0, 1.55, (0,1,2,3))])
    # Short North & South returns of the 0.78m proud East center bay
    mb.box(ep_s0, ep_s1, ep_d1 - T_WALL, ep_d1, 0.0, Z_BASE, "limestone")
    mb.box(ep_s0, ep_s1, ep_d1 - T_WALL, ep_d1, Z_BASE, Z_CORN, "brick_red")
    mb.box(ep_s0, ep_s1, ep_d0, ep_d0 + T_WALL, 0.0, Z_BASE, "limestone")
    mb.box(ep_s0, ep_s1, ep_d0, ep_d0 + T_WALL, Z_BASE, Z_CORN, "brick_red")

    # 1b. Center Proud East Bay (s=22.92, d=[-6.88..21.33], L=28.21m) w/ East Hero Portico at s_loc=14.10!
    fr_ep = _wall_fr(ep_s1, ep_d0, ep_s1, ep_d1)
    sc_e = 14.10
    _build_georgian_facade(mb, fr_ep, 0.0, fr_ep.L,
        [(2.6, 1.55, (0,1,2,3)), (6.6, 1.55, (0,1,2,3)),
         (sc_e - 3.00, 1.35, (1,2,3)), (sc_e, 2.20, (2,)), (sc_e, 1.65, (3,)), (sc_e + 3.00, 1.35, (1,2,3)),
         (21.6, 1.55, (0,1,2,3)), (25.6, 1.55, (0,1,2,3))],
        extra_holes=[(sc_e - 1.25, sc_e + 1.25, Z_BASE, 4.25)])
    _add_hero_portico(mb, fr_ep, sc_e, "tex_sign_e", has_globe_piers=True)

    # 1c. South East bay (s=22.14, d=[-22.63..-6.88], L=15.75m) w/ secondary glass-block stairwell bay!
    fr_es = _wall_fr(en_s1, en_d0, en_s1, ep_d0)
    _build_georgian_facade(mb, fr_es, 0.0, fr_es.L,
        [(7.6, 1.55, (0,1,2,3)), (12.0, 1.55, (0,1,2,3))],
        extra_holes=[(2.4, 4.2, 0.02, 2.35), (2.4, 4.2, 2.98, 9.35)])
    _add_glass_block_stair_bay(mb, fr_es, 3.30, w=1.80)

    # 2. NORTH FACADE (facing State St, d=37.05, s=[3.62..22.14], vector +E->+W so inward = -N!)
    fr_n = _wall_fr(en_s1, en_d1, en_s0, en_d1)
    _build_georgian_facade(mb, fr_n, T_WALL, fr_n.L - T_WALL,
        [(3.2, 1.55, (0,1,2,3)), (7.2, 1.55, (0,1,2,3)), (11.2, 1.55, (0,1,2,3)), (15.2, 1.55, (0,1,2,3))])

    # 3. SOUTH FACADE (1938 Historic Wing + South Portico Pavilion W_SP)
    # 3a. East of South Portico (d=-22.63, s=[10.14..22.14], vector +W->+E so inward = +N!)
    fr_se = _wall_fr(sp_s1, en_d0, en_s1, en_d0)
    _build_georgian_facade(mb, fr_se, 0.0, fr_se.L - T_WALL,
        [(2.6, 1.55, (0,1,2,3)), (6.0, 1.55, (0,1,2,3)), (9.4, 1.55, (0,1,2,3))])

    # 3b. South Portico Projection Pavilion W_SP (s=[0.16..10.14], d=[-26.02..-22.63])
    fr_sp_e = _wall_fr(sp_s1, sp_d0, sp_s1, sp_d1)
    _build_georgian_facade(mb, fr_sp_e, 0.0, fr_sp_e.L, [(1.70, 1.20, (1,2,3))], basement_wins=False)
    fr_sp_w = _wall_fr(sp_s0, sp_d1, sp_s0, sp_d0)
    _build_georgian_facade(mb, fr_sp_w, 0.0, fr_sp_w.L, [(1.70, 1.20, (1,2,3))], basement_wins=False)
    fr_sp_s = _wall_fr(sp_s0, sp_d0, sp_s1, sp_d0)
    sc_s = 0.5 * fr_sp_s.L
    _build_georgian_facade(mb, fr_sp_s, T_WALL, fr_sp_s.L - T_WALL,
        [(sc_s - 3.00, 1.35, (1,2,3)), (sc_s, 2.20, (2,)), (sc_s, 1.65, (3,)), (sc_s + 3.00, 1.35, (1,2,3))],
        extra_holes=[(sc_s - 1.25, sc_s + 1.25, Z_BASE, 4.25)], basement_wins=False)
    _add_hero_portico(mb, fr_sp_s, sc_s, "tex_sign_s", has_globe_piers=False)

    # 3c. West of South Portico (d=-22.63, s=[-12.06..0.16]) w/ secondary glass-block stairwell bay!
    fr_sw = _wall_fr(sh_s0, sh_d0, sp_s0, sh_d0)
    _build_georgian_facade(mb, fr_sw, T_WALL, fr_sw.L,
        [(6.0, 1.55, (0,1,2,3)), (9.4, 1.55, (0,1,2,3))],
        extra_holes=[(1.8, 3.6, 0.02, 2.35), (1.8, 3.6, 2.98, 9.35)])
    _add_glass_block_stair_bay(mb, fr_sw, 2.70, w=1.80)

    # 4. INNER-COURT & WEST FACADES OF 1938/1952 L-WING (strictly ZERO blocked glazing above 1-story annexes!)
    # 4a. West face of East-North Wing (s=3.62, d=[-6.00..37.05]) + interior doorway into Inner-Court Cold Room!
    fr_enw = _wall_fr(en_s0, en_d1, en_s0, sh_d1)
    # d_local=0 is d=37.05 (North); IC1 interior doorway at d=[-2.8..-1.0] -> s_loc=[38.05..39.85]
    _build_georgian_facade(mb, fr_enw, 0.0, fr_enw.L,
        [(4.2, 1.45, (2,3)), (11.5, 1.45, (0,1,2,3)), (16.2, 1.45, (0,1,2,3)),
         (21.0, 1.45, (0,1,2,3)), (26.2, 1.45, (0,1,2,3)), (30.5, 1.45, ("frost1","frost2","frost3")),
         (36.0, 1.45, (2,3)), (40.2, 1.45, (2,3))],
        extra_holes=[(38.05, 39.85, Z_BASE, Z_BASE + 2.35)], basement_wins=False)

    # 4b. North face of South Historic Wing (d=-6.00, s=[-12.06..3.62], vector +E->-E so inward = -N!)
    fr_shn = _wall_fr(sh_s1, sh_d1, sh_s0, sh_d1)
    # s_loc=0 is s=3.62; IC1 occupies s=[-4.65..3.62] -> s_loc=[0.0..8.27] (only L2/L3 windows!)
    _build_georgian_facade(mb, fr_shn, T_WALL, fr_shn.L - T_WALL,
        [(2.6, 1.45, (2,3)), (6.2, 1.45, (2,3)), (10.4, 1.45, (1,2,3)), (13.6, 1.45, (1,2,3))], basement_wins=False)

    # 4c. West face of South Historic Wing (s=-12.06, d=[-22.63..-6.00]) framing SE Connector
    # Solid return cheeks outside connector (d=[-22.63..-21.23] & d=[-7.38..-6.00]) + corridor openings inside!
    mb.box(sh_s0, sh_s0 + T_WALL, sh_d0, cn_d0, 0.0, Z_BASE, "limestone")
    mb.box(sh_s0, sh_s0 + T_WALL, sh_d0, cn_d0, Z_BASE, Z_CORN, "brick_red")
    mb.box(sh_s0, sh_s0 + T_WALL, cn_d1, sh_d1, 0.0, Z_BASE, "limestone")
    mb.box(sh_s0, sh_s0 + T_WALL, cn_d1, sh_d1, Z_BASE, Z_CORN, "brick_red")

    # 5. SE RECESSED DARK-BRONZE GLASS CONNECTOR (W_CONN: s=[-14.27..-12.06], d=[-21.23..-7.38])
    for dd, vec_flip in [(cn_d0, False), (cn_d1, True)]:
        fr_c = _wall_fr(cn_s0, dd, cn_s1, dd) if not vec_flip else _wall_fr(cn_s1, dd, cn_s0, dd)
        mb.fbox(fr_c, 0.0, fr_c.L, 0.0, 0.24, 0.0, Z_BASE, "limestone")
        mid = 0.5 * fr_c.L
        # 3-story dark-bronze curtain wall w/ vertical mullions & spandrel bands (split left/right of center mullion!)
        for za, zb in [(Z_BASE, 5.15), (5.75, 9.15), (9.85, 12.50)]:
            for sa, sb in [(0.085, mid - 0.045), (mid + 0.045, fr_c.L - 0.085)]:
                mb.quad(fr_c.pt(sa, 0.14, za), fr_c.pt(sb, 0.14, za),
                        fr_c.pt(sb, 0.14, zb), fr_c.pt(sa, 0.14, zb), "glass")
        for za, zb in [(5.15, 5.75), (9.15, 9.85), (12.50, Z_CORN)]:
            mb.fbox(fr_c, 0.0, fr_c.L, 0.04, 0.24, za, zb, "bronze")
        for sx in (0.04, mid, fr_c.L - 0.04):
            mb.fbox(fr_c, sx - 0.045, sx + 0.045, 0.02, 0.24, Z_BASE, Z_CORN, "bronze")

    # 6. 1981 LATE-MODERNIST RED-BRICK WEST WING (W_W81: s=[-35.65..-14.27], d=[-23.32..0.16], Z=0..13.20m)
    def _build_1981_wall(fr, s0, s1, slit_xs, relief_xs, entry_door=None):
        holes = []
        for sx in slit_xs:
            holes.append((sx - 0.38, sx + 0.38, 6.20, 9.15))
            holes.append((sx - 0.38, sx + 0.38, 10.10, 12.25))
            _add_bronze_slit_window(mb, fr, sx, 0.76, 6.20, 9.15)
            _add_bronze_slit_window(mb, fr, sx, 0.76, 10.10, 12.25)
        if entry_door is not None:
            sc_d = entry_door
            holes.append((sc_d - 1.35, sc_d + 1.35, 0.05, 3.35))
            _add_bronze_double_door(mb, fr, sc_d, w=2.70, z0=0.05, z1=3.35)
            mb.fbox(fr, sc_d - 1.75, sc_d + 1.75, -0.75, 0.0, 3.35, 3.65, "bronze")
        # Low limestone plinth (0..0.65m) + monolithic 1981 brick wall + bronze coping
        mb.wall_holes(fr, s0, s1, -0.02, T_WALL, 0.0, 0.65, holes, "limestone", "plaster", "limestone")
        mb.wall_holes(fr, s0, s1, 0.0, T_WALL, 0.65, Z_W81 - 0.18, holes, "brick_1981", "plaster", "bronze")
        mb.fbox(fr, s0 - 0.03, s1 + 0.03, -0.08, T_WALL + 0.02, Z_W81 - 0.18, Z_W81 + 0.04, "bronze")
        # Iconic vertical blind relief piers (matching sv_04 & sv_05!)
        for rx in relief_xs:
            mb.fbox(fr, rx - 0.38, rx + 0.38, -0.14, 0.0, 0.65, Z_W81 - 0.18, "brick_1981")

    # South 1981 face (d=-23.32, s=[-35.65..-14.27], L=21.38m) — 5 narrow high bronze slits (exact sv_04/05!)
    fr_81s = _wall_fr(w8_s0, w8_d0, w8_s1, w8_d0)
    _build_1981_wall(fr_81s, 0.0, fr_81s.L, [3.0, 6.8, 10.7, 14.6, 18.4], [1.1, 4.9, 8.75, 12.65, 16.5, 20.3])
    # North 1981 face (d=0.16, s=[-14.27..-35.65]) w/ North Lecture Hall bronze entry canopy (clear of entry door!)
    fr_81n = _wall_fr(w8_s1, w8_d1, w8_s0, w8_d1)
    _build_1981_wall(fr_81n, T_WALL, fr_81n.L - T_WALL, [3.2, 7.2, 11.2, 15.2, 18.6], [1.4, 9.2, 13.2, 17.0], entry_door=4.8)
    # East 1981 face outside SE connector (s=-14.27, d=[-23.32..-21.23] & d=[-7.38..0.16])
    fr_81e1 = _wall_fr(w8_s1, w8_d0, w8_s1, cn_d0)
    _build_1981_wall(fr_81e1, T_WALL, fr_81e1.L, [], [1.0])
    fr_81e2 = _wall_fr(w8_s1, cn_d1, w8_s1, w8_d1)
    _build_1981_wall(fr_81e2, 0.0, fr_81e2.L - T_WALL, [3.8], [1.6, 5.8])
    # West 1981 face (s=-35.65, d=[0.16..-23.32]) split cleanly around Projecting Stair Nose W_WN!
    fr_81w1 = _wall_fr(w8_s0, w8_d1, w8_s0, wn_d1)
    _build_1981_wall(fr_81w1, T_WALL, fr_81w1.L, [3.4, 7.6], [1.5, 5.5, 9.8])
    fr_81w2 = _wall_fr(w8_s0, wn_d0, w8_s0, w8_d0)
    _build_1981_wall(fr_81w2, 0.0, fr_81w2.L - T_WALL, [3.8], [1.8, 5.8])

    # 6b. 1981 West Projecting Stair/Connector Nose W_WN (s=[-40.48..-35.65], d=[-15.59..-12.12], Z=0..14.85m)
    mb.box(wn_s0, wn_s1, wn_d0, wn_d0 + T_WALL, 0.0, Z_WLINK - 0.16, "brick_1981")
    mb.box(wn_s0, wn_s1, wn_d1 - T_WALL, wn_d1, 0.0, Z_WLINK - 0.16, "brick_1981")
    fr_wn = _wall_fr(wn_s0, wn_d1, wn_s0, wn_d0)
    mb.wall_holes(fr_wn, T_WALL, fr_wn.L - T_WALL, 0.0, T_WALL, 0.0, Z_WLINK - 0.16,
                  [(1.25, 2.22, 2.20, 12.80)], "brick_1981", "plaster", "bronze")
    _add_bronze_slit_window(mb, fr_wn, 1.735, 0.97, 2.20, 12.80)
    mb.box(wn_s0 - 0.05, wn_s1 + 0.05, wn_d0 - 0.05, wn_d1 + 0.05, Z_WLINK - 0.16, Z_WLINK + 0.04, "bronze")

    # 7. NW 1-STORY BRICK RECEIVING ANNEX (W_NW1: s=[-8.30..3.62], d=[28.47..36.12], Z=0..4.65m — exact sv_03!)
    fr_nwn = _wall_fr(nw_s1, nw_d1, nw_s0, nw_d1)
    nw_holes = [(x - 0.65, x + 0.65, 1.35, 3.45) for x in (2.2, 4.8, 7.4, 10.0)]
    mb.fbox(fr_nwn, 0.0, fr_nwn.L, -0.02, T_WALL, 0.0, 0.95, "limestone")
    mb.wall_holes(fr_nwn, 0.0, fr_nwn.L, 0.0, T_WALL, 0.95, Z_NW1 - 0.20, nw_holes, "brick_red", "plaster", "limestone")
    for x in (2.2, 4.8, 7.4, 10.0):
        _add_georgian_window(mb, fr_nwn, x, 1.30, 1.35, 3.45, panes_x=2, panes_z=2, sill_h=0.10)
    mb.fbox(fr_nwn, -0.04, fr_nwn.L + 0.04, -0.08, T_WALL + 0.02, Z_NW1 - 0.20, Z_NW1 + 0.04, "limestone")
    # West & South walls of NW Annex (West face has bronze receiving doors)
    fr_nww = _wall_fr(nw_s0, nw_d1, nw_s0, nw_d0)
    mb.wall_holes(fr_nww, T_WALL, fr_nww.L - T_WALL, 0.0, T_WALL, 0.0, Z_NW1 - 0.20,
                  [(2.6, 5.0, 0.02, 2.75)], "brick_red", "plaster", "bronze")
    _add_bronze_double_door(mb, fr_nww, 3.80, w=2.40, z0=0.02, z1=2.75)
    mb.fbox(fr_nww, 0.0, fr_nww.L, -0.08, T_WALL + 0.02, Z_NW1 - 0.20, Z_NW1 + 0.04, "limestone")
    mb.box(nw_s0, nw_s1, nw_d0, nw_d0 + T_WALL, 0.0, 0.95, "limestone")
    mb.box(nw_s0, nw_s1, nw_d0, nw_d0 + T_WALL, 0.95, Z_NW1 - 0.20, "brick_red")
    mb.box(nw_s0 - 0.04, nw_s1, nw_d0 - 0.08, nw_d0 + T_WALL + 0.02, Z_NW1 - 0.20, Z_NW1 + 0.04, "limestone")

    # 8. INNER-COURT 1-STORY COLD-ROOM ANNEX (W_IC1: s=[-4.65..3.62], d=[-6.00..4.13], Z=0..5.30m)
    mb.box(ic_s0, ic_s0 + T_WALL, ic_d0 + T_WALL, ic_d1, 0.0, 0.95, "limestone")
    mb.box(ic_s0, ic_s0 + T_WALL, ic_d0 + T_WALL, ic_d1, 0.95, Z_IC1 - 0.20, "brick_red")
    mb.box(ic_s0 - 0.06, ic_s0 + T_WALL, ic_d0 + T_WALL, ic_d1 + 0.06, Z_IC1 - 0.20, Z_IC1 + 0.04, "limestone")
    mb.box(ic_s0 + T_WALL, ic_s1, ic_d1 - T_WALL, ic_d1, 0.0, 0.95, "limestone")
    mb.box(ic_s0 + T_WALL, ic_s1, ic_d1 - T_WALL, ic_d1, 0.95, Z_IC1 - 0.20, "brick_red")
    mb.box(ic_s0 + T_WALL, ic_s1, ic_d1 - T_WALL, ic_d1 + 0.06, Z_IC1 - 0.20, Z_IC1 + 0.04, "limestone")
    # Dark-bronze mechanical louver grille on West court wall of IC1
    mb.box(ic_s0 - 0.03, ic_s0 + 0.02, -1.8, 0.8, 1.85, 3.65, "bronze")
