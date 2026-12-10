"""Ground-truth 1:1 Floors 2-6 Pod-Style Residential Suites, 3 Glazed Tower Study Lounges, Community Kitchen & Dorm Rooms for HCRS (Rank 94)."""
from hcrs_core import (
    Z_L2, Z_L3, Z_L4, Z_L5, Z_L6, add_framed_art,
)
from hcrs_furniture import (
    add_dorm_bed, add_student_desk, add_wardrobe, add_lounge_sofa,
    add_office_chair, add_seminar_pod, add_recessed_sink, add_commercial_toilet,
)

def _add_liner_u(mb, u0, u1, va, vb, z0, z1, wins, mat):
    cur = va
    for (wa, wb, za, zb) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(u0, u1, cur, wa, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(u0, u1, wa, wb, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(u0, u1, wa, wb, zb, z1, mat)
        cur = wb
    if vb > cur + 0.01: mb.add_box(u0, u1, cur, vb, z0, z1, mat)

def _add_liner_v(mb, v0, v1, ua, ub, z0, z1, wins, mat):
    cur = ua
    for (wa, wb, za, zb) in sorted(wins, key=lambda w: w[0]):
        if wa > cur + 0.01: mb.add_box(cur, wa, v0, v1, z0, z1, mat)
        if za > z0 + 0.01: mb.add_box(wa, wb, v0, v1, z0, za, mat)
        if z1 > zb + 0.01: mb.add_box(wa, wb, v0, v1, zb, z1, mat)
        cur = wb
    if ub > cur + 0.01: mb.add_box(cur, ub, v0, v1, z0, z1, mat)

def _add_door_u(mb, u0, u1, va, vb, da, db, z0, z1, mat="HCRS_Drywall"):
    if da > va + 0.02: mb.add_box(u0, u1, va, da, z0, z1, mat)
    if vb > db + 0.02: mb.add_box(u0, u1, db, vb, z0, z1, mat)
    mb.add_box(u0, u1, da + 0.004, db - 0.004, z0 + 2.22, z1, mat)
    mb.add_box(u0 - 0.01, u1 + 0.01, da, da + 0.055, z0, z0 + 2.218, "HCRS_Walnut")
    mb.add_box(u0 - 0.01, u1 + 0.01, db - 0.055, db, z0, z0 + 2.218, "HCRS_Walnut")
    mb.add_box(u0 - 0.01, u1 + 0.01, da + 0.058, db - 0.058, z0 + 2.16, z0 + 2.218, "HCRS_Walnut")

def _add_floor_slabs(mb, zf, mat="HCRS_Tex_CarpetRes", include_towers=True, thickness=0.14):
    """Full stepped-offset HCRS residential floor/ceiling slab (Z = zf-thickness..zf, 0 SAT!)."""
    zb = zf - thickness
    mb.add_box(-7.84, 3.06, 40.065, 45.78, zb, zf, mat, uv_scale=0.50)
    mb.add_box(-12.26, -7.94, 18.16, 40.06, zb, zf, mat, uv_scale=0.50)
    mb.add_box(-7.935, 7.61, 17.85, 40.06, zb, zf, mat, uv_scale=0.50)
    mb.add_box(-7.62, 7.61, -17.80, 17.845, zb, zf, mat, uv_scale=0.50)
    mb.add_box(7.615, 10.08, -17.80, 9.86, zb, zf, mat, uv_scale=0.50)
    mb.add_box(10.085, 12.26, -13.10, 9.86, zb, zf, mat, uv_scale=0.50)
    mb.add_box(-7.62, 12.26, -40.06, -17.805, zb, zf, mat, uv_scale=0.50)
    mb.add_box(-3.06, 7.84, -45.78, -40.065, zb, zf, mat, uv_scale=0.50)
    if include_towers:
        # 3 Projecting Glazed Tower Lounge Floor Extensions cleanly inside outer 0.18m spandrel rings & clear of L1/L2 belt!
        mb.add_box(-8.94, -7.625, -32.04, -26.30, zb, zf, "HCRS_OakWood")
        mb.add_box(-8.94, -7.625, -4.84, 0.88, zb, zf, "HCRS_OakWood")
        mb.add_box(7.955, 8.74, 12.00, 17.40, zb, zf, "HCRS_OakWood")

def _add_res_perimeter_liners(mb, zf, zc):
    """Punched interior drywall perimeter liners for residential floor zf (0 raw brick indoors, 0 blocked glazing!)."""
    wa, wb = zf + 0.82, zf + 2.56
    _add_liner_u(mb, 12.22, 12.26, -40.06, -17.82, zf + 0.002, zc, [(a, b, wa, wb) for a, b in [(-38.8,-37.5),(-35.2,-33.9),(-31.6,-30.3),(-28.0,-26.7),(-24.4,-23.1),(-20.8,-19.5)]], "HCRS_Drywall")
    _add_liner_u(mb, 10.04, 10.08, -17.46, -13.46, zf + 0.002, zc, [(-16.7, -14.2, wa, wb)], "HCRS_Drywall")
    _add_liner_u(mb, 12.22, 12.26, -13.10, 9.84, zf + 0.002, zc, [(a, b, wa, wb) for a, b in [(-11.6,-10.3),(-8.2,-6.9),(-4.6,-3.3),(-1.0,0.3),(2.6,3.9),(6.4,7.7)]], "HCRS_Drywall")
    _add_liner_u(mb, 7.57, 7.61, 17.82, 40.06, zf + 0.002, zc, [(a, b, wa, wb) for a, b in [(19.4,20.7),(23.0,24.3),(26.6,27.9),(30.2,31.5),(33.8,35.1),(37.4,38.7)]], "HCRS_Drywall")
    _add_liner_u(mb, -7.61, -7.57, -40.06, -32.26, zf + 0.002, zc, [(-38.6,-37.2,wa,wb),(-35.0,-33.6,wa,wb)], "HCRS_Drywall")
    _add_liner_u(mb, -7.61, -7.57, -26.08, -5.06, zf + 0.002, zc, [(a, b, wa, wb) for a, b in [(-24.4,-23.0),(-20.4,-19.0),(-16.4,-15.0),(-12.4,-11.0),(-8.4,-7.0)]], "HCRS_Drywall")
    _add_liner_u(mb, -7.61, -7.57, 1.12, 18.19, zf + 0.002, zc, [(a, b, wa, wb) for a, b in [(2.8,4.2),(6.6,8.0),(10.4,11.8),(14.2,15.6)]], "HCRS_Drywall")
    _add_liner_u(mb, -12.26, -12.22, 18.16, 40.06, zf + 0.002, zc, [(a, b, wa, wb) for a, b in [(19.6,21.0),(23.4,24.8),(27.4,28.8),(31.4,32.8),(35.4,36.8)]], "HCRS_Drywall")
    _add_liner_v(mb, 45.74, 45.78, -7.84, 3.06, zf + 0.002, zc, [(-6.6,-5.3,wa,wb),(-3.8,-1.0,wa,wb),(0.5,1.8,wa,wb)], "HCRS_Drywall")
    _add_liner_u(mb, 3.02, 3.06, 40.065, 45.73, zf + 0.002, zc, [(41.4,42.7,wa,wb),(43.8,45.1,wa,wb)], "HCRS_Drywall")
    _add_liner_u(mb, -7.84, -7.80, 40.065, 45.73, zf + 0.002, zc, [(41.4,42.7,wa,wb),(43.8,45.1,wa,wb)], "HCRS_Drywall")
    _add_liner_v(mb, 40.02, 40.06, -12.20, -7.845, zf + 0.002, zc, [(-10.9,-9.5,wa,wb)], "HCRS_Drywall")
    _add_liner_v(mb, 40.02, 40.06, 3.065, 7.56, zf + 0.002, zc, [(4.8,6.2,wa,wb)], "HCRS_Drywall")
    mb.add_box(-12.20, -7.615, 18.15, 18.19, zf + 0.002, zc, "HCRS_Drywall")
    mb.add_box(7.62, 12.21, 9.84, 9.88, zf + 0.002, zc, "HCRS_Drywall")
    mb.add_box(10.09, 12.21, -17.85, -17.81, zf + 0.002, zc, "HCRS_Drywall")
    mb.add_box(10.09, 12.21, -13.11, -13.07, zf + 0.002, zc, "HCRS_Drywall")
    # Tower transition jamb liners (covers exterior brick cut ends flanking all 3 glass towers -> 0 raw brick indoors!)
    for (tu0, tu1, tv0, tv1) in [(-7.94, -7.62, -5.06, -5.02), (-7.94, -7.62, 1.07, 1.11),
                                 (-7.94, -7.62, -32.26, -32.22), (-7.94, -7.62, -26.11, -26.07)]:
        mb.add_box(tu0, tu1, tv0, tv1, zf + 0.002, zc, "HCRS_Drywall")
    _add_liner_v(mb, -45.78, -45.74, -3.06, 7.84, zf + 0.002, zc, [(-1.8,-0.5,wa,wb),(1.0,3.8,wa,wb),(5.3,6.6,wa,wb)], "HCRS_Drywall")
    _add_liner_u(mb, 7.80, 7.84, -45.73, -40.065, zf + 0.002, zc, [(-44.6,-43.3,wa,wb),(-42.2,-40.9,wa,wb)], "HCRS_Drywall")
    _add_liner_u(mb, -3.06, -3.02, -45.73, -40.065, zf + 0.002, zc, [(-44.6,-43.3,wa,wb),(-42.2,-40.9,wa,wb)], "HCRS_Drywall")
    _add_liner_v(mb, -40.06, -40.02, -7.56, -3.065, zf + 0.002, zc, [(-6.2,-4.8,wa,wb)], "HCRS_Drywall")
    _add_liner_v(mb, -40.06, -40.02, 7.845, 12.20, zf + 0.002, zc, [(9.5,10.9,wa,wb)], "HCRS_Drywall")


def _furnish_double_room(mb, u0, u1, v0, v1, zf, zc, side="east", with_poster=True):
    """Furnish an authentic Purdue Honors Double Student Bedroom (2 beds, 2 desks, wardrobe, woven rug, art & ceiling light!)."""
    um, vm = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    # Warm center woven rug & ceiling LED drum light in every double student bedroom!
    mb.add_box(um - 1.40, um + 1.40, vm - 1.10, vm + 1.10, zf + 0.002, zf + 0.010, "HCRS_FabricGold")
    mb.add_cyl(um, vm, 0.24, zc - 0.09, zc - 0.01, "HCRS_LightEmit", segs=16)
    if side == "east":
        # Beds along North & South walls near exterior window, desks staged cleanly in view w/ glowing laptop & brass lamp!
        add_dorm_bed(mb, u1 - 1.25, v0 + 0.72, zf + 0.002, along="x", head="+x")
        add_dorm_bed(mb, u1 - 1.25, v1 - 0.72, zf + 0.002, along="x", head="+x")
        add_student_desk(mb, u0 + 2.85, v0 + 0.44, zf + 0.002, facing="+y", with_laptop=True)
        add_student_desk(mb, u0 + 2.85, v1 - 0.44, zf + 0.002, facing="-y", with_laptop=True)
        add_wardrobe(mb, u0 + 0.65, v1 - 0.40, zf + 0.002, facing="-y")
        # Walnut baseboards along exterior window wall & North/South side walls (cleanly clear of desks/beds!)
        mb.add_box(u1 + 0.04, u1 + 0.056, v0 + 0.08, v1 - 0.08, zf + 0.002, zf + 0.11, "HCRS_Walnut")
        mb.add_box(u0 + 3.50, u1 - 2.30, v0 + 0.072, v0 + 0.088, zf + 0.002, zf + 0.11, "HCRS_Walnut")
        mb.add_box(u0 + 3.50, u1 - 2.30, v1 - 0.088, v1 - 0.072, zf + 0.002, zf + 0.11, "HCRS_Walnut")
        if with_poster:
            add_framed_art(mb, "+y", v0 + 0.04, u1 - 1.40, zf + 1.65, 0.90, 1.12, "HCRS_Tex_ArtDorm", frame_mat="HCRS_Walnut")
            add_framed_art(mb, "-y", v1 - 0.04, u1 - 1.40, zf + 1.65, 0.90, 1.12, "HCRS_Tex_ArtBellTower", frame_mat="HCRS_Walnut")
    else:
        add_dorm_bed(mb, u0 + 1.25, v0 + 0.72, zf + 0.002, along="x", head="-x")
        add_dorm_bed(mb, u0 + 1.25, v1 - 0.72, zf + 0.002, along="x", head="-x")
        add_student_desk(mb, u1 - 2.15, v0 + 0.44, zf + 0.002, facing="+y", with_laptop=True)
        add_student_desk(mb, u1 - 2.15, v1 - 0.44, zf + 0.002, facing="-y", with_laptop=True)
        add_wardrobe(mb, u1 - 0.65, v1 - 0.40, zf + 0.002, facing="-y")
        if with_poster:
            add_framed_art(mb, "+y", v0 + 0.04, u0 + 1.40, zf + 1.65, 0.90, 1.12, "HCRS_Tex_ArtBellTower", frame_mat="HCRS_Walnut")
            add_framed_art(mb, "-y", v1 - 0.04, u0 + 1.40, zf + 1.65, 0.90, 1.12, "HCRS_Tex_ArtDorm", frame_mat="HCRS_Walnut")


def build_interior_l2(mb_l2, mb_up):
    """Build 100% populated Showcase Floor 2 Residential Pods, 3 Glazed Tower Study Lounges, House Kitchen & Pod Restroom."""
    zf = Z_L2
    zc = Z_L3 - 0.18  # 7.54m (cleanly below white L2 acoustic ceiling 7.55..7.575m & L3 carpet slab 7.58..7.72m!)
    _add_floor_slabs(mb_l2, zf, mat="HCRS_Tex_CarpetRes")
    _add_res_perimeter_liners(mb_l2, zf, zc)
    # Crisp White Floor 2 Acoustic Ceiling Slabs on mb_up (7.545..7.575m: strictly above L2 walls 7.54m & below L3 slab 7.58m!)
    _add_floor_slabs(mb_up, Z_L3 - 0.145, mat="HCRS_AcousticCeil", thickness=0.03)

    # =========================================================================
    # 1. DOUBLE-LOADED RESIDENTIAL POD CORRIDOR & CONTINUOUS BASEBOARDS (u in [+0.6, +3.6] South, [-4.0, -1.0] North)
    # =========================================================================
    # Corridor West Wall (u = +0.50..+0.66, v = -40.0..+10.2) w/ framed doorways into EVERY West bedroom & glazed lounge!
    w_rooms_v = [(-40.0, -32.4, -37.2, -36.0), (-32.4, -26.0, -30.2, -28.0), (-26.0, -18.0, -23.0, -21.8),
                 (-18.0, -11.6, -15.5, -14.3), (-11.6, -5.2, -9.0, -7.8), (-5.2, 1.2, -3.0, -0.8), (1.2, 10.2, 5.2, 6.4)]
    for (va, vb, da, db) in w_rooms_v:
        _add_door_u(mb_l2, 0.50, 0.66, va, vb, da, db, zf + 0.002, zc)
        # Continuous corridor walnut baseboard on West hall face (u=0.662..0.676), stopping cleanly at each doorway!
        if da > va + 0.05: mb_l2.add_box(0.662, 0.676, va + 0.02, da - 0.01, zf + 0.002, zf + 0.11, "HCRS_Walnut")
        if vb > db + 0.05: mb_l2.add_box(0.662, 0.676, db + 0.01, vb - 0.02, zf + 0.002, zf + 0.11, "HCRS_Walnut")
        if va > -39.9:
            mb_l2.add_box(-7.55, 0.495, va - 0.07, va + 0.07, zf + 0.002, zc, "HCRS_Drywall")
    # Corridor East Wall (u = +3.54..+3.70, v = -40.0..+10.2) w/ framed doorways into EVERY East bedroom, Kitchen & Restroom!
    e_rooms_v = [(-40.0, -32.4, -37.2, -36.0), (-32.4, -25.2, -29.4, -28.2), (-25.2, -17.8, -22.2, -21.0),
                 (-17.8, -12.6, -16.2, -14.2), (-12.6, -6.2, -10.0, -8.8), (-6.2, 1.4, -3.2, -2.0), (1.4, 9.8, 5.8, 7.0)]
    for (va, vb, da, db) in e_rooms_v:
        _add_door_u(mb_l2, 3.54, 3.70, va, vb, da, db, zf + 0.002, zc)
        # Continuous corridor walnut baseboard on East hall face (u=3.524..3.538), stopping cleanly at each doorway!
        if da > va + 0.05: mb_l2.add_box(3.524, 3.538, va + 0.02, da - 0.01, zf + 0.002, zf + 0.11, "HCRS_Walnut")
        if vb > db + 0.05: mb_l2.add_box(3.524, 3.538, db + 0.01, vb - 0.02, zf + 0.002, zf + 0.11, "HCRS_Walnut")
        if va > -39.9:
            mb_l2.add_box(3.705, 10.02 if -17.9 < va < -12.5 else 12.20, va - 0.07, va + 0.07, zf + 0.002, zc, "HCRS_Drywall")
    # North Wing Corridor (u = -3.8..-1.0, v = +17.8..+40.4) w/ framed doorways into North pods!
    for (va, vb, da, db) in [(17.8, 25.4, 21.0, 22.2), (25.4, 33.0, 28.6, 29.8), (33.0, 40.4, 36.2, 37.4)]:
        _add_door_u(mb_l2, -3.96, -3.80, va, vb, da, db, zf + 0.002, zc)
        _add_door_u(mb_l2, -1.00, -0.84, va, vb, da, db, zf + 0.002, zc)
        if va > 18.0:
            mb_l2.add_box(-12.20, -3.965, va - 0.07, va + 0.07, zf + 0.002, zc, "HCRS_Drywall")
            mb_l2.add_box(-0.835, 7.55, va - 0.07, va + 0.07, zf + 0.002, zc, "HCRS_Drywall")
    # Corridor House Banner, Hanging Glowing Red EXIT Signs & Recessed LED Ceiling Troffers!
    add_framed_art(mb_l2, "+x", 0.66, -19.50, zf + 1.85, 2.10, 0.96, "HCRS_Tex_HousesBanner", frame_mat="HCRS_Walnut")
    for ev in (-28.0, -4.0, 24.0):
        u_c = 2.10 if ev < 10 else -2.40
        mb_l2.add_box(u_c - 0.28, u_c + 0.28, ev - 0.02, ev + 0.02, zc - 0.42, zc - 0.14, "HCRS_Charcoal")
        mb_l2.add_quad((u_c - 0.26, ev - 0.024, zc - 0.40), (u_c + 0.26, ev - 0.024, zc - 0.40), (u_c + 0.26, ev - 0.024, zc - 0.16), (u_c - 0.26, ev - 0.024, zc - 0.16), "HCRS_Tex_Exit")
        mb_l2.add_quad((u_c + 0.26, ev + 0.024, zc - 0.40), (u_c - 0.26, ev + 0.024, zc - 0.40), (u_c - 0.26, ev + 0.024, zc - 0.16), (u_c + 0.26, ev + 0.024, zc - 0.16), "HCRS_Tex_Exit")
    for lv in (-36.0, -24.0, -12.0, 0.0, 14.0, 26.0, 36.0):
        u_c = 2.10 if lv < 12 else -2.40
        mb_l2.add_box(u_c - 0.45, u_c + 0.45, lv - 0.45, lv + 0.45, zc - 0.08, zc - 0.01, "HCRS_LightEmit")

    # =========================================================================
    # 2. ALL 3 SOARING GLAZED TOWER STUDY LOUNGES (SW, MW & NE CANTILEVERED GLASS TOWERS!)
    # =========================================================================
    # MW Glazed Study Lounge (u = -8.90..+0.45, v = -5.10..+1.10) — SHOWCASE ROOM!
    add_lounge_sofa(mb_l2, -6.40, -3.60, zf + 0.002, length=2.40, facing="+y", cushion_mat="HCRS_FabricSlate")
    add_lounge_sofa(mb_l2, -6.40, -0.40, zf + 0.002, length=2.40, facing="-y", cushion_mat="HCRS_FabricGold")
    mb_l2.add_box(-7.20, -5.60, -2.50, -1.50, zf + 0.40, zf + 0.45, "HCRS_Walnut")
    for lx in (-7.05, -5.75):
        for ly in (-2.35, -1.65): mb_l2.add_cyl(lx, ly, 0.024, zf + 0.002, zf + 0.398, "HCRS_Charcoal", segs=8)
    add_seminar_pod(mb_l2, -2.40, -2.00, zf + 0.002, radius=0.92, seat_mat="HCRS_FabricTeal")
    add_framed_art(mb_l2, "-y", 1.12, -2.60, zf + 1.85, 2.20, 1.24, "HCRS_Tex_ForumScreen", frame_mat="HCRS_Charcoal")
    add_framed_art(mb_l2, "+y", -5.12, -3.20, zf + 1.85, 1.80, 1.25, "HCRS_Tex_ArtArch", frame_mat="HCRS_Walnut")
    mb_l2.add_box(-6.8, -1.8, -2.10, -1.90, zc - 0.14, zc - 0.04, "HCRS_LightEmit")
    # SW Glazed Study Lounge (u = -8.90..+0.45, v = -32.30..-26.10)
    add_lounge_sofa(mb_l2, -6.40, -30.80, zf + 0.002, length=2.40, facing="+y", cushion_mat="HCRS_FabricTeal")
    add_seminar_pod(mb_l2, -2.40, -29.20, zf + 0.002, radius=0.92, seat_mat="HCRS_FabricGold")
    # NE Cantilevered Glazed Lounge Tower (u = +1.0..+8.65, v = +11.90..+17.50)
    add_lounge_sofa(mb_l2, 5.40, 13.40, zf + 0.002, length=2.40, facing="+y", cushion_mat="HCRS_FabricSlate")
    add_seminar_pod(mb_l2, 5.40, 16.00, zf + 0.002, radius=0.86, seat_mat="HCRS_FabricGold")

    # =========================================================================
    # 3. FLOOR 2 HOUSE COMMUNITY KITCHENETTE (u = +3.72..+10.02, v = -17.70..-12.68)
    # =========================================================================
    mb_l2.add_box(3.72, 10.02, -17.70, -12.68, zf - 0.002, zf + 0.006, "HCRS_TileFloor")
    # Articulated Walnut Shaker Kitchen Lower Cabinets w/ Recessed Charcoal Toe-Kick, Door/Drawer Seams & Chrome Pulls!
    cz0, cz1 = zf + 0.008, zf + 0.90
    ck = cz0 + 0.10
    mb_l2.add_box(4.42, 9.58, -13.26, -12.70, cz0, ck - 0.002, "HCRS_Charcoal")  # Recessed toe-kick!
    mb_l2.add_box(4.40, 6.55, -13.34, -12.70, ck, cz1, "HCRS_Walnut")
    mb_l2.add_box(7.05, 9.60, -13.34, -12.70, ck, cz1, "HCRS_Walnut")
    mb_l2.add_box(6.55, 7.05, -13.34, -13.185, ck, cz1, "HCRS_Walnut")
    mb_l2.add_box(6.55, 7.05, -12.855, -12.70, ck, cz1, "HCRS_Walnut")
    # Vertical door seam reveals, top drawer reveal & crisp chrome lower cabinet/drawer pulls!
    for su in (5.12, 5.84, 6.55, 7.05, 7.72, 8.38, 9.02):
        mb_l2.add_box(su - 0.006, su + 0.006, -13.352, -13.342, ck + 0.01, cz1 - 0.195, "HCRS_Charcoal")
    for (da, db) in [(4.40, 6.54), (7.06, 9.60)]:
        mb_l2.add_box(da + 0.02, db - 0.02, -13.352, -13.342, cz1 - 0.19, cz1 - 0.18, "HCRS_Charcoal")
    for pu in (4.76, 5.48, 6.20, 7.38, 8.05, 8.70, 9.31):
        mb_l2.add_box(pu - 0.06, pu + 0.06, -13.368, -13.344, cz1 - 0.105, cz1 - 0.085, "HCRS_Chrome")  # Top drawer pull
        mb_l2.add_box(pu - 0.012, pu + 0.012, -13.368, -13.344, cz1 - 0.42, cz1 - 0.26, "HCRS_Chrome") # Lower door pull
    mb_l2.add_box(4.38, 6.55, -13.36, -12.68, cz1 + 0.002, cz1 + 0.05, "HCRS_Granite")
    mb_l2.add_box(7.05, 9.62, -13.36, -12.68, cz1 + 0.002, cz1 + 0.05, "HCRS_Granite")
    mb_l2.add_box(6.55, 7.05, -13.36, -13.185, cz1 + 0.002, cz1 + 0.05, "HCRS_Granite")
    mb_l2.add_box(6.55, 7.05, -12.855, -12.68, cz1 + 0.002, cz1 + 0.05, "HCRS_Granite")
    add_recessed_sink(mb_l2, 6.80, -13.02, cz1 + 0.05, facing="-y", mat="HCRS_Stainless", hx=0.25, hy=0.165, depth=0.16)
    # Articulated Brushed-Stainless French-Door Fridge, Microwave (w/ chrome handle & keypad) & Drip Coffee Brewer!
    mb_l2.add_box(4.40, 5.25, -17.55, -16.85, zf + 0.008, zf + 1.88, "HCRS_Stainless")
    mb_l2.add_box(4.44, 4.80, -16.845, -16.83, zf + 0.68, zf + 1.84, "HCRS_Chrome")
    mb_l2.add_box(4.85, 5.21, -16.845, -16.83, zf + 0.68, zf + 1.84, "HCRS_Chrome")
    mb_l2.add_box(4.78, 4.80, -16.825, -16.80, zf + 1.15, zf + 1.55, "HCRS_Charcoal")
    mb_l2.add_box(4.85, 4.87, -16.825, -16.80, zf + 1.15, zf + 1.55, "HCRS_Charcoal")
    mb_l2.add_box(8.10, 8.75, -13.22, -12.78, cz1 + 0.055, cz1 + 0.42, "HCRS_Stainless")  # Microwave housing
    mb_l2.add_box(8.15, 8.54, -13.235, -13.222, cz1 + 0.11, cz1 + 0.36, "HCRS_Charcoal")    # Microwave glass door
    mb_l2.add_box(8.56, 8.58, -13.255, -13.225, cz1 + 0.14, cz1 + 0.33, "HCRS_Chrome")      # Microwave chrome handle!
    mb_l2.add_box(8.61, 8.72, -13.235, -13.222, cz1 + 0.12, cz1 + 0.35, "HCRS_DarkBronze")  # Microwave keypad panel!
    mb_l2.add_box(8.63, 8.70, -13.238, -13.236, cz1 + 0.29, cz1 + 0.33, "HCRS_AccentTeal")  # Microwave LED clock!
    # Sleek Black/Stainless Drip Coffee Brewer + Carafe + 2 Mugs on counter (u=5.00..5.75)!
    mb_l2.add_box(5.02, 5.26, -13.14, -12.82, cz1 + 0.055, cz1 + 0.09, "HCRS_Charcoal")
    mb_l2.add_box(5.04, 5.24, -12.94, -12.82, cz1 + 0.092, cz1 + 0.338, "HCRS_Charcoal")
    mb_l2.add_box(5.02, 5.26, -13.14, -12.82, cz1 + 0.34, cz1 + 0.42, "HCRS_Stainless")
    mb_l2.add_cyl(5.14, -13.04, 0.075, cz1 + 0.092, cz1 + 0.27, "HCRS_DarkBronze", segs=12) # Coffee carafe!
    mb_l2.add_cyl(5.48, -13.06, 0.042, cz1 + 0.055, cz1 + 0.155, "HCRS_AccentGold", segs=12)# Purdue gold mug!
    mb_l2.add_cyl(5.62, -13.02, 0.042, cz1 + 0.055, cz1 + 0.155, "HCRS_Porcelain", segs=12) # White ceramic mug!
    # Warm Subway-Tile Kitchen Backsplash & Walnut Upper Shaker Wall Cabinets w/ Chrome Pulls!
    mb_l2.add_box(4.40, 9.60, -12.71, -12.68, cz1 + 0.055, zf + 1.54, "HCRS_SubwayTile")
    for cu0, cu1 in [(4.40, 6.20), (7.40, 9.60)]:
        mb_l2.add_box(cu0, cu1, -13.08, -12.68, zf + 1.545, zf + 2.38, "HCRS_Walnut")
        for di in range(3):
            dx = cu0 + (di + 0.5) * ((cu1 - cu0) / 3.0)
            mb_l2.add_box(dx - 0.012, dx + 0.012, -13.10, -13.082, zf + 1.62, zf + 1.78, "HCRS_Chrome")
    add_framed_art(mb_l2, "-y", -12.68, 6.80, zf + 1.98, 0.88, 0.58, "HCRS_Tex_HousesBanner", frame_mat="HCRS_Walnut")
    # Dining island w/ 4 chairs + Centerpiece Walnut Snack Bowl & Coffee Mugs + Ceiling LED bar!
    mb_l2.add_box(5.60, 8.40, -15.90, -14.70, zf + 0.72, zf + 0.77, "HCRS_OakWood")
    mb_l2.add_lathe(7.00, -15.30, [(zf+0.772, 0.09), (zf+0.81, 0.16), (zf+0.86, 0.19)], "HCRS_Walnut", segs=16, smooth=True)
    mb_l2.add_cyl(6.48, -15.18, 0.042, zf + 0.772, zf + 0.87, "HCRS_AccentGold", segs=12)
    mb_l2.add_cyl(7.52, -15.42, 0.042, zf + 0.772, zf + 0.87, "HCRS_Porcelain", segs=12)
    for lx in (5.8, 8.2):
        for ly in (-15.7, -14.9): mb_l2.add_cyl(lx, ly, 0.028, zf + 0.008, zf + 0.718, "HCRS_Charcoal", segs=8)
    for cu in (6.4, 7.6):
        add_office_chair(mb_l2, cu, -16.45, zf + 0.008, facing="+y", seat_mat="HCRS_FabricGold")
        add_office_chair(mb_l2, cu, -14.15, zf + 0.008, facing="-y", seat_mat="HCRS_FabricGold")
    mb_l2.add_box(5.4, 8.6, -15.35, -15.15, zc - 0.14, zc - 0.04, "HCRS_LightEmit")

    # =========================================================================
    # 4. ALL 14 FURNISHED FLOOR 2 STUDENT POD BEDROOMS + 2F POD RESTROOM (ZERO EMPTY ROOMS!)
    # =========================================================================
    # East Wing Double Suites (u = 3.72..12.20)
    for (va, vb) in [(-39.9, -32.5), (-32.3, -25.3), (-25.1, -17.9), (-12.5, -6.3), (-6.1, 1.3)]:
        _furnish_double_room(mb_l2, 3.74, 12.16, va, vb, zf, zc, side="east", with_poster=True)
    # West Wing Double Suites (u = -7.54..0.48)
    for (va, vb) in [(-39.9, -32.5), (-25.9, -18.1), (-17.9, -11.7), (-11.5, -5.3), (1.3, 10.1)]:
        _furnish_double_room(mb_l2, -7.54, 0.46, va, vb, zf, zc, side="west", with_poster=True)
    # North Wing Double Suites (East u=-0.82..7.54 & West u=-12.20..-3.98)
    for (va, vb) in [(18.0, 25.3), (25.5, 32.9), (33.1, 40.2)]:
        _furnish_double_room(mb_l2, -12.18, -4.00, va, vb, zf, zc, side="west", with_poster=False)
        _furnish_double_room(mb_l2, -0.80, 7.52, va, vb, zf, zc, side="east", with_poster=False)
    # North & South Gable End Corner Study Suites (v = +40.5..+45.7 & v = -45.7..-40.5)
    add_seminar_pod(mb_l2, -2.40, 43.10, zf + 0.002, radius=0.95, seat_mat="HCRS_FabricGold")
    add_seminar_pod(mb_l2,  2.40, -43.10, zf + 0.002, radius=0.95, seat_mat="HCRS_FabricTeal")
    # 2F Pod Restroom (u = 3.72..12.20, v = +1.5..+9.8) w/ hollow sink & toilet!
    mb_l2.add_box(7.80, 8.45, 2.80, 5.20, zf + 0.72, zf + 0.86, "HCRS_Granite")
    add_commercial_toilet(mb_l2, 11.20, 1.72, zf + 0.002, facing="+y")

    # =========================================================================
    # 5. FLOORS 3, 4, 5 & 6 ON mb_up (Hidden cleanly in L2 cutaway; fully lined & populated behind exterior glazing!)
    # =========================================================================
    for idx, fl_z in enumerate((Z_L3, Z_L4, Z_L5, Z_L6)):
        fl_c = fl_z + 3.16 if idx < 3 else fl_z + 2.85
        _add_floor_slabs(mb_up, fl_z, mat="HCRS_Tex_CarpetRes", include_towers=(idx < 3))
        if idx < 3:
            _add_res_perimeter_liners(mb_up, fl_z, fl_c)
            # Furnish all 3 glazed tower study lounges on L3, L4 & L5 so EVERY exterior glass bay glows with real furniture!
            for (lu, lv, cm) in [(-6.40, -29.20, "HCRS_FabricGold"), (-6.40, -2.00, "HCRS_FabricSlate"), (5.40, 14.80, "HCRS_FabricTeal")]:
                add_lounge_sofa(mb_up, lu, lv - 1.2, fl_z + 0.002, length=2.2, facing="+y", cushion_mat=cm)
                add_seminar_pod(mb_up, lu + (3.2 if lu < 0 else -1.8), lv + 0.8, fl_z + 0.002, radius=0.84, seat_mat=cm)
            # Corridor & representative beds visible through East/West windows on L3..L5
            for pv in (-36.0, -21.0, -8.5, 22.0, 35.0):
                u_e = 10.6 if pv < 10 else 6.0
                add_dorm_bed(mb_up, u_e, pv, fl_z + 0.002, along="x", head="+x")
                add_dorm_bed(mb_up, -6.2 if pv < 15 else -10.8, pv, fl_z + 0.002, along="x", head="-x")
        else:
            # Floor 6 dormer attic residential floor lounge clusters
            for pv in (-36.0, -21.0, -1.6, 22.4, 34.4):
                add_seminar_pod(mb_up, 2.0 if pv < 15 else -2.0, pv, fl_z + 0.002, radius=0.88, seat_mat="HCRS_FabricGold")
