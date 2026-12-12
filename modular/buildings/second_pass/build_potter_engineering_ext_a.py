"""Potter Engineering second pass: facades and stair towers (exterior part A)."""
import math

from build_potter_engineering_lib import (Frame, add_poly, box, bucket, fbox, fprism_dz, fquad, prism, rects_minus)

ZB, ZM, Z1, Z2, Z3, ZR = -4.06, -1.72, 0.61, 4.88, 9.14, 13.41
# r02: brief 1.5 below-grade ruling (2026-12-07): sp_render puts SP_Ground at the asset's lowest z, so nothing is
# modelled below grade (z 0). The basement (ZB) and mezzanine M060 (ZM) are documented in interior_layout.md,
# "Below grade (not modelled: sp_render ground constraint)". ZB/ZM stay defined for that documentation only.
ZF = 0.0  # bottom of exterior walls and foundations = grade
ZTOP = 14.2  # brick wall top under the coping (coping to 14.3)
BRICK, PRE, COP = "POTR_SP_Brick_RedBrown", "POTR_SP_Precast_Cream", "POTR_SP_Precast_Coping"
GL, GLS, FR = "POTR_SP_Glass_Window", "POTR_SP_Glass_Storefront", "POTR_SP_Frame_DarkBronze"
WALL, FOUND, CONC = "POTR_SP_Interior_Wall", "POTR_SP_Concrete_Foundation", "POTR_SP_Concrete"
WIN_ROWS = [(5.52, 6.25), (9.77, 10.50)]
EXPAGG = "POTR_SP_Interior_ExposedAggregate"  # r03: D-tower stairwell walls (interior_layout.md, study2016 pp. 159, 188)
HOODS = [(6.30, 6.45), (10.55, 10.70)]
HOOD_D = 0.15  # r04: brows project 0.15 m beyond the fin faces (review_r03 item 4; E: purdue_exterior, sv_east 2017)
# Outer frame from Purdue Archives 166. The 45 mm frame makes the clear pane
# 0.79 × 0.64 m (5.44 ft²), consistent with the 5.4 ft² reported in the study.
WIN_W, WIN_FRAME = 0.88, 0.045
PANEL_FACE, WINDOW_PLANE = -0.56, -0.65
COURSE_HEIGHTS = (4.43, 8.70)


def window_unit(acc_f, acc_g, acc_s, F, c, w, za, zb, dglass, sill=True, fw=0.04):
    """Frame + glass for an opening centred at s=c (width w, z za..zb); glass plane at d=dglass."""
    h = w / 2
    d0, d1 = dglass - 0.03, dglass + 0.03
    fbox(acc_f, F, c - h, c + h, d0, d1, za, za + fw, FR)
    fbox(acc_f, F, c - h, c + h, d0, d1, zb - fw, zb, FR)
    fbox(acc_f, F, c - h, c - h + fw, d0, d1, za, zb, FR)
    fbox(acc_f, F, c + h - fw, c + h, d0, d1, za, zb, FR)
    fquad(acc_g, F, c - h + fw, c + h - fw, dglass, za + fw, zb - fw, GL)
    if sill:
        fprism_dz(acc_s, F, [(dglass - 0.01, za - 0.07), (dglass + 0.17, za - 0.07), (dglass + 0.17, za - 0.04), (dglass - 0.01, za + 0.015)],
                  c - h - 0.04, c + h + 0.04, PRE)


def holes_wall(acc, F, s0, s1, d0, d1, z0, z1, holes, mat, mat_in=None):
    """Wall slab in (s, z) with rectangular holes (sa, sb, za, zb); pieces are boxes."""
    hs = [(a, za, b, zb) for a, b, za, zb in holes]
    for (a, za, b, zb) in rects_minus((s0, z0, s1, z1), hs):
        fbox(acc, F, a, b, d0, d1, za, zb, mat, mat_in=mat_in)


def precast_face(tag, F, s0, s1, sa, sb, nmod, base_z0=2.7, windows=True, f1=None, foundation=True, skip_mods=(), thick=0.0):
    """Precast face between s0..s1 (bands/panels), fins evenly from sa..sb (nmod modules).
    f1: dict(kind='brick', piers=[s...], skip_bays=set()) or dict(kind='storefront', piers=[...]); a brick f1 may set
    'wall' (d of the F1 brick wall face, default -0.25) and 'pier' (d of the pier faces, default -0.07).
    thick: extra depth added on the inside of the bands, coping, panels and F1 wall, so that a face whose frame was moved
    outward by `thick` keeps its inner faces (slab edges, partitions, perimeter furniture) where they were."""
    t = thick
    ap = bucket(f"POTR_SP_Ext_{tag}_Precast_Panels", "M")
    af = bucket(f"POTR_SP_Ext_{tag}_Precast_Fins_Hoods", "E")
    afr = bucket(f"POTR_SP_Ext_{tag}_Window_Frames", "M")
    ag = bucket(f"POTR_SP_Ext_{tag}_Window_Glass", "M")
    asl = bucket(f"POTR_SP_Ext_{tag}_Precast_Sills", "Est")
    m = (sb - sa) / nmod
    cents = [sa + (i + 0.5) * m for i in range(nmod) if i not in skip_mods] if windows else []
    # bands
    fbox(ap, F, s0, s1, -0.6 - t, 0.0, base_z0, 3.5, PRE, mat_in=WALL)
    fbox(ap, F, s0, s1, -0.6 - t, 0.0, 13.2, ZTOP, PRE)
    fbox(ap, F, s0, s1, -0.63 - t, 0.03, ZTOP, ZTOP + 0.1, COP)
    # panels with window holes
    # Keep the independently measured west wall line. The other faces can
    # gain the visual depth inside the original exterior fin-tip envelope.
    face = -0.406 if thick else PANEL_FACE
    glass = WINDOW_PLANE + face - PANEL_FACE
    holes = [(c - WIN_W / 2, c + WIN_W / 2, za, zb) for c in cents for (za, zb) in WIN_ROWS]
    holes_wall(ap, F, s0, s1, -0.74 - t, face, 3.5, 13.2, holes, PRE, mat_in=WALL)
    # fins
    for k in range(nmod + 1):
        s = sa + k * m
        a, b = max(s0, s - 0.1), min(s1, s + 0.1)
        fbox(af, F, a, b, face, 0.0, 3.5, 13.2, PRE)
    for za, zb in HOODS:
        fbox(af, F, s0, s1, face, HOOD_D, za, zb, PRE)
    for c in cents:
        for za, zb in WIN_ROWS:
            window_unit(afr, ag, asl, F, c, WIN_W, za, zb, glass, sill=False, fw=WIN_FRAME)
            # The cream sill bridges the full cell and meets the vertical fins.
            fprism_dz(asl, F, [(glass, za - 0.13), (face + 0.27, za - 0.13),
                               (face + 0.27, za - 0.065), (glass, za + 0.008)],
                      c - m / 2 + 0.09, c + m / 2 - 0.09, PRE)
    # first floor
    ab = bucket(f"POTR_SP_Ext_{tag}_F1_Brick_Piers", "M")
    dw = f1.get("wall", -0.25) if f1 else -0.25
    e = dw + 0.25  # shift of the F1 wall face (and of the glass and sills set from it)
    if f1 and f1["kind"] == "brick":
        piers = f1["piers"]
        dp = f1.get("pier", -0.07)
        skip = f1.get("skip_bays", set())
        wide = f1.get("wide_bays", set())
        bays = [((piers[i] + piers[i + 1]) / 2) for i in range(len(piers) - 1)]
        wh = [(c - 0.375, c + 0.375, 1.325, 2.075) for i, c in enumerate(bays) if i not in skip and i not in wide]
        ww = [(piers[i] + 0.4, piers[i + 1] - 0.4, 0.75, 2.5) for i in range(len(bays)) if i in wide]
        holes_wall(ab, F, s0, s1, -0.6 - t, dw, 0.0, base_z0, wh + ww, BRICK, mat_in=WALL)
        for p in piers:
            fbox(ab, F, max(s0, p - 0.25), min(s1, p + 0.25), dw, dp, 0.0, base_z0, BRICK)
        for (a, b, za, zb) in wh:
            window_unit(afr, ag, asl, F, (a + b) / 2, 0.75, za, zb, -0.40 + e, sill=False)
            fbox(ab, F, a - 0.05, b + 0.05, -0.32 + e, -0.19 + e, za - 0.07, za, CONC)
        for (a, b, za, zb) in ww:
            # r03: full-bay storefront windows (room 102, RA7 c: photo dscf1157; z from the photo, Est)
            fbox(afr, F, a, b, -0.48, -0.40, za, za + 0.06, FR)
            fbox(afr, F, a, b, -0.48, -0.40, zb - 0.06, zb, FR)
            for s in (a, (a + b) / 2 - 0.03, b - 0.06):
                fbox(afr, F, s, s + 0.06, -0.48, -0.40, za + 0.06, zb - 0.06, FR)
            fquad(ag, F, a + 0.06, b - 0.06, -0.44, za + 0.06, zb - 0.06, GLS)
            fbox(ab, F, a - 0.05, b + 0.05, -0.32, -0.19, za - 0.07, za, CONC)
    elif f1 and f1["kind"] == "storefront":
        piers = f1["piers"]
        for i in range(len(piers) - 1):
            a, b = piers[i] + 0.25, piers[i + 1] - 0.25
            fbox(ab, F, a, b, -0.6, -0.25, 0.0, 0.7, BRICK, mat_in=WALL)
            fbox(afr, F, a, b, -0.48, -0.40, 0.7, 0.76, FR)
            fbox(afr, F, a, b, -0.48, -0.40, 2.58, 2.64, FR)
            fbox(afr, F, a, b, -0.48, -0.40, 3.24, base_z0, FR)
            n = 3
            for k in range(n + 1):
                s = a + (b - a) * k / n
                fbox(afr, F, max(a, s - 0.03), min(b, s + 0.03), -0.48, -0.40, 0.7, 3.3, FR)
            fquad(ag, F, a, b, -0.44, 0.76, 3.24, GLS)
        for p in piers:
            fbox(ab, F, max(s0, p - 0.25), min(s1, p + 0.25), -0.6, -0.07, 0.0, base_z0, BRICK, mat_in=WALL)
    if foundation:
        fbox(bucket("POTR_SP_Ext_Foundation_Walls", "Est"), F, s0, s1, -0.6 - t, dw, ZF, 0.0, FOUND, mat_in=WALL)


def brick_face(tag, F, s0, s1, openings=(), z0=0.0, z1=ZTOP, foundation=True, dglass=-0.12, evidence="E"):
    """Full-height brick wall d -0.5..0 with openings [(sa, sb, za, zb, kind)]; kind 'win' | 'door' | 'none'."""
    aw = bucket(f"POTR_SP_Ext_{tag}_Brick_Wall", evidence)
    afr = bucket(f"POTR_SP_Ext_{tag}_Window_Frames", "M")
    ag = bucket(f"POTR_SP_Ext_{tag}_Window_Glass", "M")
    asl = bucket(f"POTR_SP_Ext_{tag}_Precast_Sills", "Est")
    holes = [(a, b, za, zb) for a, b, za, zb, k in openings]
    holes_wall(aw, F, s0, s1, -0.5, 0.0, z0, min(z1, ZR), holes, BRICK, mat_in=WALL)
    if z1 > ZR:
        holes_wall(aw, F, s0, s1, -0.5, 0.0, ZR, z1, [], BRICK)
        fbox(aw, F, s0, s1, -0.53, 0.03, z1, z1 + 0.1, COP)
    for a, b, za, zb, k in openings:
        if k == "win":
            window_unit(afr, ag, asl, F, (a + b) / 2, b - a, za, zb, dglass, sill=False)
            fbox(asl, F, a - 0.05, b + 0.05, -0.2, 0.05, za - 0.07, za, PRE)
        elif k == "door":
            door_unit(afr, ag, F, a, b, za, zb, dglass - 0.1)
    if foundation:
        fbox(bucket("POTR_SP_Ext_Foundation_Walls", "Est"), F, s0, s1, -0.5, 0.0, ZF, z0, FOUND, mat_in=WALL)


def door_unit(afr, ag, F, a, b, za, zb, dglass, leaves=2, transom=None):
    """Aluminium storefront doors: frame, leaves (glass), optional transom bar."""
    d0, d1 = dglass - 0.04, dglass + 0.04
    fbox(afr, F, a, b, d0, d1, zb - 0.06, zb, FR)
    fbox(afr, F, a, a + 0.06, d0, d1, za, zb, FR)
    fbox(afr, F, b - 0.06, b, d0, d1, za, zb, FR)
    top = transom if transom else zb - 0.06
    if transom:
        fbox(afr, F, a, b, d0, d1, transom, transom + 0.06, FR)
        fquad(ag, F, a + 0.06, b - 0.06, dglass, transom + 0.06, zb - 0.06, GLS)
    w = (b - a - 0.12) / leaves
    for i in range(leaves):
        la = a + 0.06 + i * w
        lb = la + w
        fbox(afr, F, la, lb, d0 + 0.01, d1 - 0.01, za, za + 0.18, FR)
        fbox(afr, F, la, lb, d0 + 0.01, d1 - 0.01, top - 0.08, top, FR)
        fbox(afr, F, la, la + 0.08, d0 + 0.01, d1 - 0.01, za, top, FR)
        fbox(afr, F, lb - 0.08, lb, d0 + 0.01, d1 - 0.01, za, top, FR)
        fbox(afr, F, la + 0.1, lb - 0.1, d1 - 0.01, d1 + 0.03, za + 0.95, za + 1.0, "POTR_SP_Rail_Metal")
        fquad(ag, F, la + 0.08, lb - 0.08, dglass, za + 0.18, top - 0.08, GLS)


def build_facades():
    # South main face y 2.15, x 25.4 -> 48.3 (14 modules, storefront F1)
    F = Frame(25.4, 2.15, 1, 0)
    piers = [0.25, 3.03, 6.30, 9.58, 12.82, 16.06, 19.43, 22.66]
    precast_face("South", F, 0.0, 22.9, 0.1, 22.8, 14, base_z0=3.3, f1=dict(kind="storefront", piers=piers))
    # East face x 58.3, y 2.67 -> 51.19 (30 modules)
    F = Frame(58.3, 2.67, 0, 1)
    L = 51.19 - 2.67
    piers = [0.25 + i * (L - 0.5) / 15 for i in range(16)]
    # r03: F1 bays k0/k4/k13/k14 blank, k1-k3 full-bay storefronts of room 102 (RA7 c: dscf1157, plan p.53)
    precast_face("East", F, 0.0, L, 0.1, L - 0.1, 30, f1=dict(kind="brick", piers=piers, skip_bays={0, 4, 13, 14}, wide_bays={1, 2, 3}))
    # North face y 51.75, x 48.2 -> 18.3 (18 modules); F1 bays under the red lean-to (x 18.5-22.5) are blank
    F = Frame(48.2, 51.75, -1, 0)
    piers = [0.25, 3.35, 6.80, 10.04, 13.30, 16.60, 19.82, 23.10, 26.38, 29.65]
    precast_face("North", F, 0.0, 29.9, 0.1, 29.8, 18, f1=dict(kind="brick", piers=piers, skip_bays={7, 8}))
    # West precast zone y 19.15 -> -4.62 (14 modules, fins y 18.82 .. -4.26). r03 (2026-12-07 ~23:52Z) [M: 2016 CAD via research
    # answer RA9 c, commit a659c95d; LiDAR west roof edge x 8.32]: panels and spandrels on the x 8.70 line, the F2/F3
    # fins, hoods and cornice 0.406 m proud of them (outer face x 8.294), F1 brick wall face at 8.70 with piers 0.20 m
    # proud (x 8.50). The frame moves 0.406 m west and `thick` keeps the inner faces at x 9.30-9.42 as before (slab
    # edges, partitions and perimeter furniture unchanged). Until r03 the fin faces were on 8.70, flush with the brick.
    F = Frame(8.7 - 0.406, 19.15, 0, -1)
    piers = [0.42, 3.61, 6.88, 10.15, 13.41, 16.76, 19.94, 23.52]
    precast_face("West", F, 0.0, 23.77, 0.33, 23.41, 14, thick=0.406,
                 f1=dict(kind="brick", piers=piers, skip_bays={5}, wall=-0.406, pier=-0.206))
    # South projection precast strip x 18.44 -> 22.50 (2 modules). It projects 0.53 m from the brick face:
    # GIS ground outline has precast returns to y -8.03 at x 18.44-18.85 and 22.10-22.50, short piers to -7.72
    # at x 18.85-19.15 / 21.79-22.10, the recessed F1 window line at -7.52; LiDAR coping returns reach ~-8.2.
    F = Frame(8.7, -7.5, 1, 0)
    Fs = Frame(8.7, -8.035, 1, 0)
    precast_face("SouthProj_Strip", Fs, 9.74, 13.80, 9.95, 13.59, 2, f1=None, foundation=False)
    aps = bucket("POTR_SP_Ext_SouthProj_Strip_Precast_Panels", "M")
    for a, b in ((9.74, 10.15), (13.39, 13.80)):
        fbox(aps, Fs, a, b, -0.6, 0.0, 0.0, 2.7, PRE, mat_in=WALL)
    fbox(bucket("POTR_SP_Ext_Foundation_Walls", "Est"), Fs, 9.74, 13.80, -0.6, 0.0, ZF, 0.0, FOUND, mat_in=WALL)
    brick_face("SouthProj_Strip_F1", F, 10.15, 13.39, [(10.6, 12.94, 0.9, 2.6, "win")], z0=0.0, z1=2.7,
               foundation=False)
    abp = bucket("POTR_SP_Ext_SouthProj_Strip_F1_Brick_Wall", "E")
    for a, b in ((10.15, 10.45), (13.09, 13.39)):
        fbox(abp, F, a, b, 0.0, 0.22, 0.0, 2.7, BRICK)
    brick_face("SouthProj", F, 0.0, 9.74)
    brick_face("SouthProj", F, 13.80, 16.7)
    # South projection east face x 25.4, y -7.5 -> 2.15 (blank brick)
    brick_face("SouthProj_East", Frame(25.4, -7.5, 0, 1), 0.0, 9.65)
    # SE bay y 2.67, x 52.7 -> 58.3: brick with doors, precast return x 56.6-58.3
    F = Frame(52.7, 2.67, 1, 0)
    # r04: solid red brick to the SE corner; the r03 cream precast return (x 56.6-58.3) and its F1 window are gone
    # (review_r03 item 1; E: sv_southeast_entry_2017, purdue_exterior, cam68)
    brick_face("SE_Bay", F, 0.0, 5.6, [(1.3, 3.8, Z1, 3.3, "door")])
    # NE bay y 51.19, x 58.3 -> 52.7: precast return then brick with two door pairs
    F = Frame(58.3, 51.19, -1, 0)
    # r04: solid red brick to the NE corner (review_r03 item 1; E: north/NE Street View 2017)
    brick_face("NE_Bay", F, 0.0, 5.6, [(1.8, 3.25, Z1, 3.3, "door"), (3.35, 4.8, Z1, 3.3, "door")])
    for height in COURSE_HEIGHTS:
        course = bucket("POTR_SP_Ext_NE_Bay_Brick_Wall", "E")
        fquad(course, F, 0.0, 5.6, 0.0015, height, height + 0.027, "POTR_SP_Brick_Course_Mortar")
    # NW block west face x 18.3, y 51.75 -> 42 (blank brick, above the dock canopy)
    brick_face("NW_Block_West", Frame(18.3, 51.75, 0, -1), 0.0, 9.75)
    # North face of the NW part y 42, x 18.3 -> 8.7: dock doors + 3 small windows on F2/F3
    F = Frame(18.3, 42.0, -1, 0)
    # r04: two vertical windows per upper floor instead of three slits (review_r03 item 5; E:
    # streetview_northwest_loading_2017.png, ~0.5 x 0.85 m each, Est from the photo) and the overhead roll-up dock door
    # (cmp_study_loading_dock.jpg; s 3.7-6.5 = x 14.6-11.8, head 3.6 Est); the door panel is built in ext_b build_dock.
    ops = [(1.3, 3.0, Z1, 2.9, "door"), (3.7, 6.5, Z1, 3.6, "none")]
    for c in (4.1, 4.75):
        for za, zb in ((5.45, 6.30), (9.70, 10.55)):
            ops.append((c - 0.25, c + 0.25, za, zb, "win"))
    brick_face("NW_North", F, 0.0, 9.6, ops)
    # West brick zone x 8.7, y 42 -> 19.15. r03: two triplets of narrow windows on each of F1-F3 at y 23.63/24.55/25.48
    # and 28.55/29.46/30.37, 0.5 m wide [M: registered 2016 plans pp. 53-55, west-wall opening scan; E: cam18 2015
    # shows both triplets on F2/F3 and the tops of the F1 pair]. Solid wall north of y 31 on all floors (toilets F2/F3,
    # room 146 F1). Heads match the precast window heads; ~1.05 m tall [Est: cam18 proportions, 27 px/m].
    F = Frame(8.7, 42.0, 0, -1)
    ops = []
    for y in (23.63, 24.55, 25.48, 28.55, 29.46, 30.37):
        s = 42.0 - y
        for za, zb in ((1.1, 2.05), (5.2, 6.25), (9.45, 10.5)):
            ops.append((s - 0.25, s + 0.25, za, zb, "win"))
    brick_face("West_BrickZone", F, 0.0, 22.85, ops)
    brick_face("West_SouthEnd", Frame(8.7, -4.62, 0, -1), 0.0, 2.88)
    north_ac_units()


def north_ac_units():
    """r02: two white through-window AC units in the north F3 window row [E: Street View 2017, north panels and
    northwest loading views]: the westmost module (next to the brick return at x 18.3) and module 6 from the west
    (+/-1 module; modules 2-3 and 7+ are hidden by trees). Chassis sits on the bottom frame, inside the 0.85 m
    opening, and stands ~0.13 m proud of the panel face (d -0.406); darker front grille."""
    F = Frame(48.2, 51.75, -1, 0)
    m = (29.8 - 0.1) / 18
    acc = bucket("POTR_SP_Ext_North_Window_AC_Units", "E")
    za = WIN_ROWS[1][0]
    for i in (17, 12):
        c = 0.1 + (i + 0.5) * m
        fbox(acc, F, c - 0.32, c + 0.32, -0.74, -0.29, za + 0.04, za + 0.44, "POTR_SP_AC_Unit_White")
        fbox(acc, F, c - 0.28, c + 0.28, -0.29, -0.275, za + 0.08, za + 0.40, "POTR_SP_AC_Unit_Grille")


# ----------------------------------------------------------------------------------------------
# D-shaped stair towers
# ----------------------------------------------------------------------------------------------

def tower(tag, x0, x1, cy, ym_w, ym_e, sgn, slot_deg, door_y=None, slot_y=None):
    cx, r = (x0 + x1) / 2, (x1 - x0) / 2
    t_out, t_in = 0.12, 0.40
    acc = bucket(f"POTR_SP_Ext_Tower_{tag}_Brick", "E")
    accw = bucket(f"POTR_SP_Interior_Tower_{tag}_Walls", "Est")
    accf = bucket("POTR_SP_Ext_Foundation_Walls", "Est")
    accg = bucket(f"POTR_SP_Ext_Tower_{tag}_Slot_Glass", "E")
    N = 48

    def path(rr):
        pts = [(cx - rr, ym_w), (cx - rr, cy)]
        for k in range(1, N):
            th = math.pi - math.pi * k / N
            pts.append((cx + rr * math.cos(th), cy + sgn * rr * math.sin(th)))
        pts += [(cx + rr, cy), (cx + rr, ym_e)]
        return pts

    def uvf(p, n):
        if abs(n.z) > 0.7:
            return (p.x, p.y)
        q = (p.y - cy) * sgn
        if q >= -1e-6:
            th = math.atan2(q, p.x - cx)
            return (r * (math.pi - th), p.z)
        return (q if p.x < cx else math.pi * r - q, p.z)

    P0, P1, P2 = path(r), path(r - t_out), path(r - t_in)
    slot_c = [Z1 + 2.135, Z2 + 2.135, Z3 + 2.135]
    # r03: no slots on the curve. One slot stack (F2, F3) ~1.3 m from the re-entrant corner and the F1 egress door
    # sit on the straight east wall [M: 2016 plan p.53 door openings; E: cam68 2020 + DSCF1157 slot stack]
    holes_e = []
    if door_y:
        holes_e.append((door_y[0], Z1, door_y[1], Z1 + 2.25))
    if slot_y is not None:
        # r04: shorter, wider slots ~0.3 x 1.1 m (review_r03 item 5; E: cam68, DSCF1157; Est size)
        holes_e += [(slot_y - 0.24, c - 0.55, slot_y + 0.24, c + 0.55) for c in slot_c[1:]]

    def uvr(p, n):
        return (p.x, p.z) if abs(n.y) > 0.7 else uvf(p, n)
    for i in range(len(P0) - 1):
        # slot test on arc segments (angles measured CCW from +x, world convention)
        mx_, my_ = (P0[i][0] + P0[i + 1][0]) / 2 - cx, (P0[i][1] + P0[i + 1][1]) / 2 - cy
        ang = math.degrees(math.atan2(my_, mx_)) % 360
        is_arc = 0 < i < len(P0) - 2
        slot = is_arc and any(abs(((ang - a + 180) % 360) - 180) < 1.9 for a in slot_deg)
        ivs = [(0.0, ZR)]
        if slot:
            ivs, lo = [], 0.0
            for c in slot_c:
                ivs.append((lo, c - 1.2))
                lo = c + 1.2
            ivs.append((lo, ZR))
            q = [P0[i], P0[i + 1]]
            for c in slot_c:
                mid = [((P0[j][0] + P2[j][0]) / 2, (P0[j][1] + P2[j][1]) / 2) for j in (i, i + 1)]
                add_poly(accg, [(mid[0][0], mid[0][1], c - 1.2), (mid[1][0], mid[1][1], c - 1.2), (mid[1][0], mid[1][1], c + 1.2), (mid[0][0], mid[0][1], c + 1.2)], GL)
        quad_o = [(P0[i][0], P0[i][1]), (P0[i + 1][0], P0[i + 1][1]), (P1[i + 1][0], P1[i + 1][1]), (P1[i][0], P1[i][1])]
        quad_i = [(P1[i][0], P1[i][1]), (P1[i + 1][0], P1[i + 1][1]), (P2[i + 1][0], P2[i + 1][1]), (P2[i][0], P2[i][1])]
        if i == len(P0) - 2 and holes_e:
            ylo, yhi = sorted((P0[i][1], P0[i + 1][1]))
            xo, xm, xi = P0[i][0], P1[i][0], P2[i][0]
            for (ya, za, yb, zb) in rects_minus((ylo, 0.0, yhi, ZR), holes_e):
                prism(acc, [(xo, ya, za), (xo, yb, za), (xm, yb, za), (xm, ya, za)], (0, 0, zb - za), BRICK, uvfn=uvr)
                prism(accw, [(xm, ya, za), (xm, yb, za), (xi, yb, za), (xi, ya, za)], (0, 0, zb - za), EXPAGG)
            tower_openings(tag, xo, holes_e, accg)
        else:
            for za, zb in ivs:
                prism(acc, [(x, y, za) for x, y in quad_o], (0, 0, zb - za), BRICK, uvfn=uvf)
                prism(accw, [(x, y, za) for x, y in quad_i], (0, 0, zb - za), EXPAGG)
        if i < len(P0) - 2 or not holes_e:
            for height in COURSE_HEIGHTS:
                p0, p1 = [tuple(a + 0.014 * (a - b) for a, b in zip(P0[j], P1[j]))
                          for j in (i, i + 1)]
                add_poly(acc, [(*p0, height), (*p1, height), (*p1, height + 0.027),
                               (*p0, height + 0.027)], "POTR_SP_Brick_Course_Mortar", uvfn=uvf)
        else:
            for height in COURSE_HEIGHTS:
                for a, _, b, _ in rects_minus((ylo, height, yhi, height + 0.027), holes_e):
                    add_poly(acc, [(xo + 0.0015, a, height), (xo + 0.0015, b, height),
                                   (xo + 0.0015, b, height + 0.027), (xo + 0.0015, a, height + 0.027)], "POTR_SP_Brick_Course_Mortar", uvfn=uvr)
        full = [(P0[i][0], P0[i][1]), (P0[i + 1][0], P0[i + 1][1]), (P2[i + 1][0], P2[i + 1][1]), (P2[i][0], P2[i][1])]
        prism(acc, [(x, y, ZR) for x, y in full], (0, 0, ZTOP - ZR), BRICK, uvfn=uvf)
        if ZF < -1e-6:
            prism(accf, [(x, y, ZF) for x, y in full], (0, 0, -ZF), FOUND)
        cop = [(x, y, ZTOP) for x, y in full]
        prism(acc, cop, (0, 0, 0.1), COP)
    # roof slab (top 13.5) inside the walls, extended over the mouth
    inner = path(r - t_in)
    ext = 0.6 * (-sgn)
    roof = [(inner[0][0], inner[0][1] + ext)] + inner[1:-1] + [(inner[-1][0], inner[-1][1] + ext)]
    prism(bucket("POTR_SP_Ext_Roof_Membrane", "E"), [(x, y, 13.2) for x, y in roof], (0, 0, 0.3), "POTR_SP_Roof_Membrane")
    return dict(cx=cx, r=r, rin=r - t_in, cy=cy, ym=min(ym_w, ym_e) if sgn > 0 else max(ym_w, ym_e), sgn=sgn, inner=inner)


def tower_openings(tag, xo, holes, accg):
    """r03: east-wall openings of a stair tower (outer face x = xo, facing +x). Slots: dark frame + glass 0.1 m behind
    the brick face. Door: dark painted hollow-metal pair in a dark frame, 0.15 m behind the face [E: RA10 d (commit
    b724f5c8): opaque flush dark-bronze hollow-metal leaves with vertical pulls, no glass; Est: hardware size]."""
    afr = bucket(f"POTR_SP_Ext_Tower_{tag}_Door_Frames", "E")
    for (ya, za, yb, zb) in holes:
        if za > Z1 + 2.25:
            xg = xo - 0.10
            for (a, b, c, d) in ((ya, yb, za, za + 0.04), (ya, yb, zb - 0.04, zb), (ya, ya + 0.03, za, zb), (yb - 0.03, yb, za, zb)):
                box(afr, xg - 0.03, a, c, xg + 0.03, b, d, FR)
            add_poly(accg, [(xg, ya + 0.03, za + 0.04), (xg, yb - 0.03, za + 0.04), (xg, yb - 0.03, zb - 0.04), (xg, ya + 0.03, zb - 0.04)], GL)
            continue
        xd = xo - 0.15
        for (a, b, c, d) in ((ya, yb, zb - 0.06, zb), (ya, ya + 0.06, za, zb), (yb - 0.06, yb, za, zb)):
            box(afr, xd - 0.05, a, c, xd + 0.05, b, d, FR)
        w = (yb - ya - 0.12 - 0.006) / 2
        for k in range(2):
            la = ya + 0.06 + k * (w + 0.006)
            box(afr, xd - 0.0225, la, za, xd + 0.0225, la + w, zb - 0.06, FR)
            hy = la + w - 0.12 if k == 0 else la + 0.12
            box(afr, xd + 0.0225, hy - 0.015, za + 0.9, xd + 0.06, hy + 0.015, za + 1.25, "POTR_SP_Rail_Metal")


def build_towers():
    # r03: arc slots removed (slot_deg empty); east-wall door + slot stack [M: plan p.53 door y 52.0-53.46 / 0.46-2.0]
    ne = tower("NE", 48.2, 52.7, 57.12, 51.75, 51.19, +1, [], door_y=(52.0, 53.46), slot_y=52.5)
    se = tower("SE", 48.3, 52.7, -3.25, 2.15, 2.67, -1, [], door_y=(0.46, 2.0), slot_y=1.3)
    return ne, se
