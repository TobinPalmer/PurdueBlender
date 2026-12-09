"""Clear-span indoor synthetic turf hall, tapered steel trusses, lighting, and sports props for TREC."""
from trec_core import (
    U_MIN, U_MAX, V_MIN, V_MAX,
    Z_L1, Z_CLER_BOT, Z_CLER_TOP, Z_EAVE, BAY_VS,
    roof_z, MeshBuilder, add_light,
)

# Interior wall inner faces (20 mm inward of exterior cavity + 0.10 m interior liner thickness)
U_EI = U_MAX - 0.34   # +21.220
U_WI = U_MIN + 0.34   # -21.158
V_SI = V_MIN + 0.34   # -36.540
V_NC = 24.20          # North support core / turf hall dividing line


def _add_soccer_goal(mb, uc, vc, facing_sign, width, height, depth, mats, frame_mat=None):
    """Portable aluminum soccer/lacrosse goal with open-cord rear net grid."""
    fm = frame_mat or mats["goal_white"]
    nm = mats["netting_black"]
    r = 0.055 if width > 5.0 else 0.04
    u0, u1 = uc - width * 0.5, uc + width * 0.5
    v_front = vc
    v_back = vc - facing_sign * depth
    v_topb = vc - facing_sign * (depth * 0.45)
    z0, z1 = Z_L1 + 0.005, Z_L1 + height
    # Front posts & crossbar
    mb.add_cyl(u0, v_front, z0, z1, r, fm, segs=8)
    mb.add_cyl(u1, v_front, z0, z1, r, fm, segs=8)
    mb.add_cyl_axis((u0, v_front, z1), (u1, v_front, z1), r, fm, segs=8)
    # Rear ground bar & side base bars
    mb.add_cyl_axis((u0, v_front, z0 + r), (u0, v_back, z0 + r), r * 0.78, fm, segs=8)
    mb.add_cyl_axis((u1, v_front, z0 + r), (u1, v_back, z0 + r), r * 0.78, fm, segs=8)
    mb.add_cyl_axis((u0, v_back, z0 + r), (u1, v_back, z0 + r), r * 0.78, fm, segs=8)
    # Top depth stays & angled backstays
    mb.add_cyl_axis((u0, v_front, z1), (u0, v_topb, z1), r * 0.7, fm, segs=8)
    mb.add_cyl_axis((u1, v_front, z1), (u1, v_topb, z1), r * 0.7, fm, segs=8)
    mb.add_cyl_axis((u0, v_topb, z1), (u1, v_topb, z1), r * 0.7, fm, segs=8)
    mb.add_cyl_axis((u0, v_topb, z1), (u0, v_back, z0 + r), r * 0.7, fm, segs=8)
    mb.add_cyl_axis((u1, v_topb, z1), (u1, v_back, z0 + r), r * 0.7, fm, segs=8)
    # Delicate open-cord net grid along back slope & sides
    n_u = 12 if width > 5.0 else 7
    for i in range(1, n_u):
        uu = u0 + (u1 - u0) * i / n_u
        mb.add_cyl_axis((uu, v_front, z1), (uu, v_topb, z1), 0.008, nm, segs=4)
        mb.add_cyl_axis((uu, v_topb, z1), (uu, v_back, z0 + r), 0.008, nm, segs=4)
    for k in range(1, 5):
        t = k / 5.0
        vv = v_topb + (v_back - v_topb) * t
        zz = z1 + (z0 + r - z1) * t
        mb.add_cyl_axis((u0, vv, zz), (u1, vv, zz), 0.008, nm, segs=4)
        mb.add_cyl_axis((u0, v_front, zz), (u0, vv, zz), 0.008, nm, segs=4)
        mb.add_cyl_axis((u1, v_front, zz), (u1, vv, zz), 0.008, nm, segs=4)


def _add_bleacher_bank(mb, u_front, v0, v1, mats):
    """3-tier portable aluminum spectator bleacher along East sideline facing West (-u)."""
    alum = mats["bleacher_alum"]
    steel = mats["metal_dark"]
    tiers = [
        (0.00, 0.45, 0.30, 0.16),
        (0.55, 0.85, 0.85, 0.56),
        (1.10, 1.25, 1.40, 0.96),
    ]
    # Aluminum seat planks & footboards (strictly disjoint -> 0 SAT!)
    for d_off, h_seat, d_foot, h_foot in tiers:
        mb.add_box(u_front + d_off, u_front + d_off + 0.32, v0, v1, Z_L1 + h_seat - 0.05, Z_L1 + h_seat, alum)
        if h_foot > 0.25:
            mb.add_box(u_front + d_off - 0.34, u_front + d_off - 0.04, v0, v1, Z_L1 + h_foot - 0.04, Z_L1 + h_foot, alum)
    # Steel A-frame riser supports every 2.0 m
    n_fr = max(3, int((v1 - v0) / 2.0) + 1)
    for i in range(n_fr):
        fv = v0 + 0.25 + (v1 - v0 - 0.50) * i / (n_fr - 1)
        mb.add_box(u_front + 0.05, u_front + 1.50, fv - 0.03, fv + 0.03, Z_L1 + 0.005, Z_L1 + 0.06, steel)
        for d_off, h_seat, _, _ in tiers:
            mb.add_box(u_front + d_off + 0.10, u_front + d_off + 0.18, fv - 0.025, fv + 0.025,
                       Z_L1 + 0.062, Z_L1 + h_seat - 0.052, steel)
    # Rear guardrail along top tier
    u_rail = u_front + 1.50
    for i in range(n_fr):
        fv = v0 + 0.25 + (v1 - v0 - 0.50) * i / (n_fr - 1)
        mb.add_cyl(u_rail, fv, Z_L1 + 0.06, Z_L1 + 2.15, 0.022, steel, segs=6)
    mb.add_cyl_axis((u_rail, v0 + 0.25, Z_L1 + 2.15), (u_rail, v1 - 0.25, Z_L1 + 2.15), 0.024, steel, segs=6)
    mb.add_cyl_axis((u_rail, v0 + 0.25, Z_L1 + 1.65), (u_rail, v1 - 0.25, Z_L1 + 1.65), 0.020, steel, segs=6)


def build_interior_turf(col, mats):
    """Build synthetic turf pitch, finished perimeter walls, tapered steel trusses, HVAC, LEDs, and props."""
    objs = []

    # =========================================================================
    # 1. SYNTHETIC TURF PITCH & DISJOINT PERIMETER APRON (ZERO stacked slabs!)
    # 60 yd x 40 yd = 54.86 m (v in [-33.50, +21.36]) x 36.58 m (u in [-18.29, +18.29])
    # =========================================================================
    tf = MeshBuilder("Int_Turf_Field", col)
    pu0, pu1 = -18.29, 18.29
    pv0, pv1 = -33.50, 21.36
    # Center lined turf pitch box (skip top face, replace with exact UV-mapped turf quad!)
    tf.add_box(pu0, pu1, pv0, pv1, 0.0, Z_L1, mats["turf_apron"], skip_faces=("z+",))
    tf.add_quad((pu0, pv0, Z_L1), (pu1, pv0, Z_L1), (pu1, pv1, Z_L1), (pu0, pv1, Z_L1),
                mats["tex_turf"], uv_rect=(0.0, 0.0, 1.0, 1.0))
    # 4 completely disjoint perimeter green turf apron strips (strictly non-overlapping!)
    tf.add_box(U_WI + 0.005, U_EI - 0.005, V_SI + 0.005, pv0 - 0.003, 0.0, Z_L1, mats["turf_apron"])
    tf.add_box(U_WI + 0.005, U_EI - 0.005, pv1 + 0.003, V_NC - 0.005, 0.0, Z_L1, mats["turf_apron"])
    tf.add_box(U_WI + 0.005, pu0 - 0.003, pv0, pv1, 0.0, Z_L1, mats["turf_apron"])
    tf.add_box(pu1 + 0.003, U_EI - 0.005, pv0, pv1, 0.0, Z_L1, mats["turf_apron"])
    objs.append(tf.build())

    # =========================================================================
    # 2. INTERIOR FINISHED TURF HALL WALLS (ZERO RAW BRICK INDOORS!)
    # Offset 20 mm inward from exterior shell inner cavity -> 0/0 SAT!
    # =========================================================================
    iw = MeshBuilder("Int_Walls_Turf", col)
    z_in_top = lambda u: roof_z(u) - 0.18

    # East Interior Wall (u in [U_EI, U_EI + 0.10], v in [V_SI, V_NC])
    iw.add_box(U_EI, U_EI + 0.10, V_SI, -33.63, Z_L1, 4.00, mats["int_cmu"])
    iw.add_box(U_EI, U_EI + 0.10, -33.63, -31.70, 2.35, 4.00, mats["int_cmu"])
    iw.add_box(U_EI, U_EI + 0.10, -31.70, -5.40, Z_L1, 4.00, mats["int_cmu"])
    iw.add_box(U_EI, U_EI + 0.10, -5.40, -4.30, 2.25, 4.00, mats["int_cmu"])
    iw.add_box(U_EI, U_EI + 0.10, -4.30, V_NC, Z_L1, 4.00, mats["int_cmu"])
    # East Upper Interior Metal Liner (leaves clerestory Z = 7.35..8.95 100% open!)
    iw.add_box(U_EI, U_EI + 0.10, V_SI, V_NC, 4.002, Z_CLER_BOT, mats["int_liner"])
    iw.add_box(U_EI, U_EI + 0.10, V_SI, -35.20, Z_CLER_BOT + 0.002, Z_CLER_TOP - 0.002, mats["int_liner"])
    iw.add_box(U_EI, U_EI + 0.10, V_SI, V_NC, Z_CLER_TOP, Z_EAVE - 0.22, mats["int_liner"])

    # West Interior Wall (u in [U_WI - 0.10, U_WI], v in [V_SI, V_NC])
    iw.add_box(U_WI - 0.10, U_WI, V_SI, -33.40, Z_L1, 4.00, mats["int_cmu"])
    iw.add_box(U_WI - 0.10, U_WI, -33.40, -31.50, 2.35, 4.00, mats["int_cmu"])
    iw.add_box(U_WI - 0.10, U_WI, -31.50, 19.60, Z_L1, 4.00, mats["int_cmu"])
    iw.add_box(U_WI - 0.10, U_WI, 19.60, 23.20, 3.52, 4.00, mats["int_cmu"])
    iw.add_box(U_WI - 0.10, U_WI, 23.20, V_NC, Z_L1, 4.00, mats["int_cmu"])
    iw.add_box(U_WI - 0.10, U_WI, V_SI, V_NC, 4.002, Z_CLER_BOT, mats["int_liner"])
    iw.add_box(U_WI - 0.10, U_WI, V_SI, -35.20, Z_CLER_BOT + 0.002, Z_CLER_TOP - 0.002, mats["int_liner"])
    iw.add_box(U_WI - 0.10, U_WI, V_SI, V_NC, Z_CLER_TOP, Z_EAVE - 0.22, mats["int_liner"])

    # South Interior Gable Wall (v in [V_SI - 0.10, V_SI], u in [U_WI + 0.002, U_EI - 0.002])
    iw.add_box(U_WI + 0.002, -15.50, V_SI - 0.10, V_SI, Z_L1, 4.00, mats["int_cmu"])
    iw.add_box(-15.50, -13.50, V_SI - 0.10, V_SI, 2.35, 4.00, mats["int_cmu"])
    iw.add_box(-13.50, 13.50, V_SI - 0.10, V_SI, Z_L1, 4.00, mats["int_cmu"])
    iw.add_box(13.50, 15.50, V_SI - 0.10, V_SI, 2.35, 4.00, mats["int_cmu"])
    iw.add_box(15.50, U_EI - 0.002, V_SI - 0.10, V_SI, Z_L1, 4.00, mats["int_cmu"])
    iw.add_gable_prism_v(U_WI + 0.002, U_EI - 0.002, V_SI - 0.10, V_SI, 4.002, z_in_top, mats["int_liner"])

    # White protective vinyl kickboard along base of interior walls + dark charcoal padded bay columns!
    for bv in BAY_VS[:-1]:
        # Keep bay columns strictly inside [V_SI + 0.012, V_NC - 0.04] -> 0 SAT!
        pv0 = max(V_SI + 0.012, 23.64 if abs(bv - V_NC) < 0.05 else bv - 0.26)
        pv1 = 24.16 if abs(bv - V_NC) < 0.05 else bv + 0.26
        sv0 = max(V_SI + 0.020, 23.82 if abs(bv - V_NC) < 0.05 else bv - 0.16)
        sv1 = 24.14 if abs(bv - V_NC) < 0.05 else bv + 0.16
        # East & West perimeter structural steel columns wrapped in charcoal column padding (Z = 0.15..3.95)
        iw.add_box(U_EI - 0.36, U_EI - 0.012, pv0, pv1, Z_L1 + 0.005, 3.95, mats["pad_charcoal"])
        iw.add_box(U_WI + 0.012, U_WI + 0.36, pv0, pv1, Z_L1 + 0.005, 3.95, mats["pad_charcoal"])
        # Exposed steel upper column shaft (Z = 3.96..8.75) supporting tapered portal haunch
        iw.add_box(U_EI - 0.32, U_EI - 0.04, sv0, sv1, 3.96, 8.75, mats["steel_truss"])
        iw.add_box(U_WI + 0.04, U_WI + 0.32, sv0, sv1, 3.96, 8.75, mats["steel_truss"])
    # South wall intermediate padded pilasters (matching purduesports_trec_interior_02.jpg!)
    for su in (-9.0, -3.0, 3.0, 9.0):
        iw.add_box(su - 0.22, su + 0.22, V_SI + 0.012, V_SI + 0.26, Z_L1 + 0.005, 3.95, mats["pad_charcoal"])
    # White wall-to-turf kickboard pads cleanly segmented BETWEEN South pilasters -> 0 SAT!
    for ku0, ku1 in ((-13.20, -9.24), (-8.76, -3.24), (-2.76, 2.76), (3.24, 8.76), (9.24, 13.20)):
        iw.add_box(ku0, ku1, V_SI + 0.012, V_SI + 0.052, Z_L1 + 0.005, Z_L1 + 0.45, mats["pad_white"])
    objs.append(iw.build())

    # =========================================================================
    # 3. CLEAR-SPAN TAPERED STEEL PORTAL FRAMES, PURLINS & WHITE ROOF LINER
    # =========================================================================
    tr = MeshBuilder("Int_Trusses", col)
    pu = MeshBuilder("Int_Purlins", col)
    rl = MeshBuilder("Int_RoofLiner", col)

    # White insulated roof liner hugging underside of roof (Z = roof_z(u) - 0.16)
    rl.add_sloped_slab(U_WI, -0.02, V_SI, V_MAX - 0.34, roof_z(U_WI) - 0.16, roof_z(0.0) - 0.16, 0.05, mats["int_roof_liner"])
    rl.add_sloped_slab(0.02, U_EI, V_SI, V_MAX - 0.34, roof_z(0.0) - 0.16, roof_z(U_EI) - 0.16, 0.05, mats["int_roof_liner"])

    # Tapered haunched steel rigid portal rafters at every bay line
    for bv in BAY_VS:
        # West & East sloped I-beam rafters (top flange, bottom flange, web — zero overlap!)
        for u_a, u_b in ((U_WI + 0.08, -0.10), (0.10, U_EI - 0.08)):
            za_top, zb_top = roof_z(u_a) - 0.38, roof_z(u_b) - 0.38
            za_bot, zb_bot = za_top - 0.72, zb_top - 0.72
            # Top flange
            tr.add_sloped_slab(u_a, u_b, bv - 0.15, bv + 0.15, za_top - 0.05, zb_top - 0.05, 0.05, mats["steel_truss"])
            # Web (strictly between flanges)
            tr.add_sloped_slab(u_a, u_b, bv - 0.035, bv + 0.035, za_bot + 0.052, zb_bot + 0.052, 0.616, mats["steel_truss"])
            # Bottom flange
            tr.add_sloped_slab(u_a, u_b, bv - 0.15, bv + 0.15, za_bot, zb_bot, 0.05, mats["steel_truss"])
        # Ridge apex splice plate
        z_ap = roof_z(0.0) - 1.12
        tr.add_box(-0.095, 0.095, bv - 0.16, bv + 0.16, z_ap, z_ap + 0.76, mats["steel_truss"])

    # Continuous N-S steel Z-purlins sitting cleanly between rafters and roof liner
    for pk in range(-9, 10):
        up = pk * 2.15
        if abs(up) < 0.45:
            continue
        zp = roof_z(up) - 0.34
        pu.add_box(up - 0.05, up + 0.05, V_SI + 0.05, V_MAX - 0.38, zp, zp + 0.15, mats["steel_truss"])

    # Diagonal tension-rod X-bracing in alternating roof bays
    for bi in (0, 2, 4, 6):
        v0, v1 = BAY_VS[bi] + 0.18, BAY_VS[bi + 1] - 0.18
        for su in (-12.0, 12.0):
            z0 = roof_z(su - 4.0) - 0.44
            z1 = roof_z(su + 4.0) - 0.44
            pu.add_cyl_axis((su - 4.0, v0, z0), (su + 4.0, v1, z1), 0.018, mats["metal_dark"], segs=6)
            pu.add_cyl_axis((su + 4.0, v0, z1), (su - 4.0, v1, z0), 0.018, mats["metal_dark"], segs=6)

    objs.extend([tr.build(), pu.build(), rl.build()])

    # =========================================================================
    # 4. EXPOSED GALVANIZED HVAC DUCTS & 28 HIGH-BAY LED FIXTURES + NATIVE LIGHTS
    # =========================================================================
    hv = MeshBuilder("Int_HVAC_Turf", col)
    # Iconic transverse rectangular galvanized supply trunk across north turf bay (verified interior_02.jpg!)
    hv.add_box(-20.40, 20.40, 22.10, 23.05, 7.20, 7.98, mats["hvac_galv"])
    for hu in (-16.0, -8.0, 0.0, 8.0, 16.0):
        hv.add_cyl(hu, 22.58, 7.99, roof_z(hu) - 0.40, 0.018, mats["metal_dark"], segs=6)
    # Two longitudinal round galvanized supply ducts along East & West upper bays
    for du in (-15.5, 15.5):
        zd = roof_z(du) - 1.55
        hv.add_cyl_axis((du, -33.0, zd), (du, 22.05, zd), 0.32, mats["hvac_galv"], segs=12)
        for dv in (-28.0, -16.0, -4.0, 8.0, 18.0):
            hv.add_cyl(du, dv, zd + 0.33, roof_z(du) - 0.42, 0.016, mats["metal_dark"], segs=6)

    # 4 longitudinal rows x 7 bays = 28 High-Bay LED Luminaires
    led_us = [-14.2, -4.8, 4.8, 14.2]
    led_vs = [-32.2, -23.7, -15.1, -6.5, 2.1, 10.7, 19.6]
    for lu in led_us:
        zl = roof_z(lu) - 1.25
        for lv in led_vs:
            hv.add_box(lu - 0.55, lu + 0.55, lv - 0.28, lv + 0.28, zl + 0.02, zl + 0.12, mats["alum_silver"])
            hv.add_box(lu - 0.50, lu + 0.50, lv - 0.24, lv + 0.24, zl, zl + 0.018, mats["led_emissive"])
            hv.add_cyl(lu, lv, zl + 0.125, roof_z(lu) - 0.38, 0.012, mats["metal_dark"], segs=5)
    objs.append(hv.build())

    # 16 Native Invisible Cycles AREA Lights illuminating the entire 60x40 yd turf hall evenly
    for r_i, lu in enumerate((-12.5, -4.2, 4.2, 12.5)):
        zl = roof_z(lu) - 1.45
        for c_i, lv in enumerate((-29.0, -13.0, 3.0, 18.0)):
            add_light(col, f"Light_Turf_HB_{r_i}_{c_i}", "AREA", (lu, lv, zl),
                      energy=2400.0, color=(1.0, 0.99, 0.96), size=3.4, size_y=3.4)

    # =========================================================================
    # 5. SPORTS EQUIPMENT, GOALS, NETTING, BLEACHERS, SCOREBOARD & BANNERS
    # =========================================================================
    pr = MeshBuilder("Int_Turf_Props", col)
    # 2 Full-size white indoor soccer goals at South & North endlines
    _add_soccer_goal(pr, 0.0, -33.40, 1.0, 7.32, 2.44, 1.80, mats)
    _add_soccer_goal(pr, 0.0, 21.30, -1.0, 7.32, 2.44, 1.80, mats)
    # 2 Small-sided soccer goals + 2 Orange Lacrosse goals staged along West sideline apron
    _add_soccer_goal(pr, -19.35, -22.0, 1.0, 2.80, 1.85, 1.10, mats)
    _add_soccer_goal(pr, -19.35, 8.0, -1.0, 2.80, 1.85, 1.10, mats)
    _add_soccer_goal(pr, -19.55, -7.5, 1.0, 1.83, 1.83, 1.40, mats, frame_mat=mats["lax_orange"])
    _add_soccer_goal(pr, -19.55, -2.5, -1.0, 1.83, 1.83, 1.40, mats, frame_mat=mats["lax_orange"])

    # Retractable Midfield Divider Netting Overhead Track + Suspension Hanger Rods + Endzone Cords
    v_mid = -6.07
    pr.add_box(-20.4, 20.4, v_mid - 0.05, v_mid + 0.05, 8.65, 8.76, mats["metal_dark"])
    # Sleek retracted curtain bundle neatly gathered at top track + vertical steel suspension rods to roof!
    pr.add_box(-19.8, 19.8, v_mid - 0.09, v_mid + 0.09, 8.42, 8.64, mats["netting_black"])
    for hu in (-18.0, -13.5, -9.0, -4.5, 0.0, 4.5, 9.0, 13.5, 18.0):
        pr.add_cyl(hu, v_mid, 8.765, roof_z(hu) - 0.36, 0.014, mats["metal_dark"], segs=6)
    for nu in (-19.2, -12.8, -6.4, 0.0, 6.4, 12.8, 19.2):
        pr.add_cyl(nu, -35.80, Z_L1 + 0.05, 8.40, 0.009, mats["netting_black"], segs=4)
    pr.add_cyl_axis((-19.5, -35.80, 8.40), (19.5, -35.80, 8.40), 0.015, mats["metal_dark"], segs=6)

    # East Sideline Spectator Bleachers & Player Team Benches (u in [18.85, 20.60])
    _add_bleacher_bank(pr, 18.90, -18.5, -9.5, mats)
    _add_bleacher_bank(pr, 18.90, 2.5, 11.5, mats)
    for bv0, bv1 in ((-8.2, -3.6), (-2.4, 2.0)):
        pr.add_box(18.95, 19.35, bv0, bv1, Z_L1 + 0.44, Z_L1 + 0.49, mats["bleacher_alum"])
        for lv in (bv0 + 0.45, bv1 - 0.45):
            pr.add_box(19.02, 19.28, lv - 0.04, lv + 0.04, Z_L1 + 0.005, Z_L1 + 0.438, mats["metal_dark"])

    # Rolling Wire Soccer Ball Cart + Soccer Balls + Orange Agility Cones + Speed Hurdles
    cu, cv = 19.55, 14.20
    pr.add_box(cu - 0.45, cu + 0.45, cv - 0.55, cv + 0.55, Z_L1 + 0.12, Z_L1 + 0.16, mats["metal_dark"])
    for xu in (cu - 0.43, cu + 0.43):
        for yv in (cv - 0.53, cv + 0.53):
            pr.add_cyl(xu, yv, Z_L1 + 0.02, Z_L1 + 0.92, 0.016, mats["metal_dark"], segs=6)
    for k in range(3):
        zc = Z_L1 + 0.36 + k * 0.24
        pr.add_cyl_axis((cu - 0.43, cv - 0.53, zc), (cu + 0.43, cv - 0.53, zc), 0.012, mats["metal_dark"], segs=6)
        pr.add_cyl_axis((cu - 0.43, cv + 0.53, zc), (cu + 0.43, cv + 0.53, zc), 0.012, mats["metal_dark"], segs=6)
        pr.add_cyl_axis((cu - 0.43, cv - 0.53, zc), (cu - 0.43, cv + 0.53, zc), 0.012, mats["metal_dark"], segs=6)
        pr.add_cyl_axis((cu + 0.43, cv - 0.53, zc), (cu + 0.43, cv + 0.53, zc), 0.012, mats["metal_dark"], segs=6)
    for bx, by, bz in ((-0.2, -0.22, 0.28), (0.18, -0.20, 0.28), (-0.16, 0.18, 0.28), (0.20, 0.20, 0.28),
                       (0.0, 0.0, 0.50), (-0.18, 0.02, 0.52), (0.18, -0.02, 0.52)):
        pr.add_sphere(cu + bx, cv + by, Z_L1 + bz, 0.115, mats["goal_white"], segs=10, rings=6)
    # Training Cones & Hurdles near East Sideline
    for idx in range(5):
        kv = 16.0 + idx * 0.85
        pr.add_box(19.30, 19.62, kv - 0.16, kv + 0.16, Z_L1 + 0.005, Z_L1 + 0.04, mats["cone_orange"])
        pr.add_cyl(19.46, kv, Z_L1 + 0.042, Z_L1 + 0.38, 0.065, mats["cone_orange"], segs=8)
    for idx in range(4):
        hv_v = -22.0 - idx * 1.15
        pr.add_cyl(19.35, hv_v, Z_L1 + 0.01, Z_L1 + 0.42, 0.015, mats["bollard_yellow"], segs=6)
        pr.add_cyl(19.95, hv_v, Z_L1 + 0.01, Z_L1 + 0.42, 0.015, mats["bollard_yellow"], segs=6)
        pr.add_cyl_axis((19.35, hv_v, Z_L1 + 0.42), (19.95, hv_v, Z_L1 + 0.42), 0.015, mats["bollard_yellow"], segs=6)

    # Elevated Purdue RecWell TREC LED Scoreboard on South Interior Gable Wall (facing +v: +u is viewer-left!)
    pr.add_box(-2.60, 2.60, V_SI + 0.04, V_SI + 0.24, 5.25, 7.25, mats["metal_dark"])
    pr.add_quad((2.52, V_SI + 0.252, 5.33), (-2.52, V_SI + 0.252, 5.33),
                (-2.52, V_SI + 0.252, 7.17), (2.52, V_SI + 0.252, 7.17),
                mats["tex_scoreboard"], uv_rect=(0.0, 0.0, 1.0, 1.0))

    # Boiler Up Banners on South Wall flanking scoreboard (correct left-to-right orientation!)
    pr.add_box(-11.4, -5.8, V_SI + 0.03, V_SI + 0.08, 5.40, 7.15, mats["metal_dark"])
    pr.add_quad((-5.85, V_SI + 0.092, 5.45), (-11.35, V_SI + 0.092, 5.45),
                (-11.35, V_SI + 0.092, 7.10), (-5.85, V_SI + 0.092, 7.10),
                mats["tex_banner"], uv_rect=(0.0, 0.0, 1.0, 1.0))
    pr.add_box(5.8, 11.4, V_SI + 0.03, V_SI + 0.08, 5.40, 7.15, mats["metal_dark"])
    pr.add_quad((11.35, V_SI + 0.092, 5.45), (5.85, V_SI + 0.092, 5.45),
                (5.85, V_SI + 0.092, 7.10), (11.35, V_SI + 0.092, 7.10),
                mats["tex_banner"], uv_rect=(0.0, 0.0, 1.0, 1.0))

    # Field Rules Sign mounted near East turf entry door
    pr.add_box(U_EI - 0.06, U_EI - 0.015, 21.80, 23.10, 1.25, 2.85, mats["metal_dark"])
    pr.add_quad((U_EI - 0.072, 23.06, 1.29), (U_EI - 0.072, 21.84, 1.29),
                (U_EI - 0.072, 21.84, 2.81), (U_EI - 0.072, 23.06, 2.81),
                mats["tex_rules"], uv_rect=(0.0, 0.0, 1.0, 1.0))

    objs.append(pr.build())
    return objs
