"""Ground-truth 1:1 Floor 1 Academic Podium for HCRS (Rank 94): Grand Lobby, Reading Room, Innovation Forum (LED floor), Great Hall, Seminar, Collaboratory, STEAM Lab & ADA Restroom."""
import math
from hcrs_core import (
    Z_L1, Z_L1_C, Z_L2, add_beveled_box, add_framed_art,
)
from hcrs_furniture import (
    add_office_chair, add_lounge_sofa, add_seminar_pod,
    add_recessed_sink, add_commercial_toilet, add_lectern, add_potted_indoor_plant,
)

TW = 0.32
ZC = Z_L1_C  # 4.20m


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


def _add_framed_door_v(mb, v0, v1, ua, ub, da, db, z0, z1, mat="HCRS_Drywall"):
    """E-W partition wall w/ crisp dark walnut framed doorway (da..db, height 2.32m -> 0 SAT, 100% connected!)."""
    if da > ua + 0.02: mb.add_box(ua, da, v0, v1, z0, z1, mat)
    if ub > db + 0.02: mb.add_box(db, ub, v0, v1, z0, z1, mat)
    mb.add_box(da + 0.004, db - 0.004, v0, v1, z0 + 2.32, z1, mat)
    mb.add_box(da, da + 0.06, v0 - 0.01, v1 + 0.01, z0, z0 + 2.318, "HCRS_Walnut")
    mb.add_box(db - 0.06, db, v0 - 0.01, v1 + 0.01, z0, z0 + 2.318, "HCRS_Walnut")
    mb.add_box(da + 0.065, db - 0.065, v0 - 0.01, v1 + 0.01, z0 + 2.26, z0 + 2.318, "HCRS_Walnut")


def _add_framed_door_u(mb, u0, u1, va, vb, da, db, z0, z1, mat="HCRS_Drywall"):
    if da > va + 0.02: mb.add_box(u0, u1, va, da, z0, z1, mat)
    if vb > db + 0.02: mb.add_box(u0, u1, db, vb, z0, z1, mat)
    mb.add_box(u0, u1, da + 0.004, db - 0.004, z0 + 2.32, z1, mat)
    mb.add_box(u0 - 0.01, u1 + 0.01, da, da + 0.06, z0, z0 + 2.318, "HCRS_Walnut")
    mb.add_box(u0 - 0.01, u1 + 0.01, db - 0.06, db, z0, z0 + 2.318, "HCRS_Walnut")
    mb.add_box(u0 - 0.01, u1 + 0.01, da + 0.065, db - 0.065, z0 + 2.26, z0 + 2.318, "HCRS_Walnut")


def build_interior_l1(mb, mb_l2):
    """Build 1:1 92-meter Floor 1 Academic Podium (ceils on mb_l2 so L1 cutaway reveals every room cleanly!)."""
    # =========================================================================
    # 1. FLOOR 1 FINISHED FLOOR SLABS (Z = 0.02..Z_L1 = 0.12m, non-overlapping!)
    # =========================================================================
    # North Nose & Grand Entry Lobby Terrazzo (v = +31.0..+45.78)
    mb.add_box(-7.84, 3.06, 40.42, 45.78, 0.02, Z_L1, "HCRS_Terrazzo")
    mb.add_box(-12.26, 7.61, 31.00, 40.415, 0.02, Z_L1, "HCRS_Terrazzo")
    # Reading Room & Fireside Living Room Warm Academic Carpet (clear of v=17.82..18.14 step-out wall!)
    mb.add_box(-12.26, -7.94, 18.16, 30.995, 0.02, Z_L1, "HCRS_Tex_CarpetAcad", uv_scale=0.45)
    mb.add_box(-7.935, 7.61, 17.85, 30.995, 0.02, Z_L1, "HCRS_Tex_CarpetAcad", uv_scale=0.45)
    # Innovation Forum (v = +1.50..+17.845, u = -7.62..+7.61) + 1F ADA Restroom Tile (u = +7.62..+12.26, v = +2.02..+9.86)
    mb.add_box(-7.62, 7.61, 1.50, 17.845, 0.02, Z_L1, "HCRS_Terrazzo")
    mb.add_box(7.615, 12.26, 2.02, 9.86, 0.02, Z_L1, "HCRS_TileFloor")
    # Seminar Studio, Collaboratory, STEAM Lab & Faculty Suites (v = -32.25..+2.015)
    mb.add_box(-7.62, 7.61, -17.80, 1.495, 0.02, Z_L1, "HCRS_Tex_CarpetAcad", uv_scale=0.45)
    mb.add_box(7.615, 10.08, -17.80, 2.015, 0.02, Z_L1, "HCRS_Tex_CarpetAcad", uv_scale=0.45)
    mb.add_box(10.085, 12.26, -13.10, 2.015, 0.02, Z_L1, "HCRS_Tex_CarpetAcad", uv_scale=0.45)
    mb.add_box(-7.62, 12.26, -32.25, -17.805, 0.02, Z_L1, "HCRS_Tex_CarpetAcad", uv_scale=0.45)
    # West Stacked Glass Tower Alcoves (MW & SW L1 floor extensions)
    mb.add_box(-8.96, -7.625, -4.86, 0.90, 0.02, Z_L1, "HCRS_Terrazzo")
    mb.add_box(-8.96, -7.625, -32.06, -26.28, 0.02, Z_L1, "HCRS_Terrazzo")
    # South Honors Great Hall Warm Academic Carpet (v = -45.78..-32.255)
    mb.add_box(-7.62, 12.26, -40.06, -32.255, 0.02, Z_L1, "HCRS_Tex_CarpetAcad", uv_scale=0.45)
    mb.add_box(-3.06, 7.84, -45.78, -40.065, 0.02, Z_L1, "HCRS_Tex_CarpetAcad", uv_scale=0.45)

    # =========================================================================
    # 2. FULL INTERIOR PERIMETER DRYWALL/TILE LINERS (0 raw brick indoors, 0 blocked glazing!)
    # =========================================================================
    # East SE Wing liner (u = 12.22..12.26, v = -40.06..-17.82)
    _add_liner_u(mb, 12.22, 12.26, -40.06, -17.82, Z_L1 + 0.002, ZC, [
        (-38.8, -37.5, 1.05, 3.48), (-35.2, -33.9, 1.05, 3.48), (-31.6, -30.3, 1.05, 3.48),
        (-28.0, -26.7, 1.05, 3.48), (-24.4, -23.1, 1.05, 3.48), (-20.8, -19.5, 1.05, 3.48),
    ], "HCRS_Drywall")
    # East Mid-Recess liner (u = 10.04..10.08, v = -17.46..-13.46)
    _add_liner_u(mb, 10.04, 10.08, -17.46, -13.46, Z_L1 + 0.002, ZC, [(-16.9, -14.0, 0.12, 3.58)], "HCRS_Drywall")
    # Mid-East liner (Collaboratory v=-13.10..+2.00 drywall w/ full window 0.6..1.9; 1F ADA Restroom v=+2.02..+9.84 subway tile!)
    _add_liner_u(mb, 12.22, 12.26, -13.10, 2.00, Z_L1 + 0.002, ZC, [
        (-11.6, -10.3, 1.05, 3.48), (-8.4, -7.1, 1.05, 3.48), (-5.0, -1.6, 0.12, 3.58), (0.6, 1.9, 1.05, 3.48),
    ], "HCRS_Drywall")
    _add_liner_u(mb, 12.22, 12.26, 2.02, 9.84, Z_L1 + 0.002, ZC, [
        (4.0, 5.3, 1.05, 3.48), (7.4, 8.7, 1.05, 3.48),
    ], "HCRS_SubwayTile")
    # NE East wall liner (v = 9.865..40.06, u = 7.57..7.61 — closes corner gap cleanly!)
    _add_liner_u(mb, 7.57, 7.61, 9.865, 40.06, Z_L1 + 0.002, ZC, [
        (12.2, 16.8, 0.12, 3.58), (19.4, 20.7, 1.05, 3.48), (23.0, 24.3, 1.05, 3.48),
        (26.6, 27.9, 1.05, 3.48), (30.2, 31.5, 1.05, 3.48), (33.8, 35.1, 1.05, 3.48), (37.4, 38.7, 1.05, 3.48),
    ], "HCRS_Drywall")
    # West liners: South-West, Mid-West, Upper-West & North-West (leaving glass towers 100% open!)
    _add_liner_u(mb, -7.61, -7.57, -40.06, -32.26, Z_L1 + 0.002, ZC, [(-38.6, -37.2, 1.05, 3.48), (-35.0, -33.6, 1.05, 3.48)], "HCRS_Drywall")
    _add_liner_u(mb, -7.61, -7.57, -26.08, -5.06, Z_L1 + 0.002, ZC, [
        (-24.4, -23.0, 1.05, 3.48), (-20.8, -19.4, 1.05, 3.48), (-17.0, -13.6, 0.12, 3.58), (-11.2, -9.8, 1.05, 3.48), (-7.6, -6.2, 1.05, 3.48),
    ], "HCRS_Drywall")
    _add_liner_u(mb, -7.61, -7.57, 1.12, 18.19, Z_L1 + 0.002, ZC, [
        (2.8, 4.2, 1.05, 3.48), (6.4, 7.8, 1.05, 3.48), (10.0, 13.4, 0.12, 3.58), (15.0, 16.4, 1.05, 3.48),
    ], "HCRS_Drywall")
    _add_liner_u(mb, -12.26, -12.22, 18.16, 40.06, Z_L1 + 0.002, ZC, [
        (19.6, 21.0, 1.05, 3.48), (27.2, 30.6, 0.12, 3.58), (32.8, 34.2, 1.05, 3.48), (36.8, 38.2, 1.05, 3.48),
    ], "HCRS_Drywall")
    # North & South end nose, nose side walls, shoulders & step-out/mid-recess return liners (ZERO raw brick indoors!)
    _add_liner_v(mb, 45.74, 45.78, -7.84, 3.06, Z_L1 + 0.002, ZC, [(-7.2, -6.1, 1.05, 3.48), (-4.65, -2.90, 0.12, 3.58), (-1.90, -0.15, 0.12, 3.58), (1.3, 2.4, 1.05, 3.48)], "HCRS_Drywall")
    _add_liner_u(mb, 3.02, 3.06, 40.065, 45.73, Z_L1 + 0.002, ZC, [(41.4, 42.7, 1.05, 3.48), (43.8, 45.1, 1.05, 3.48)], "HCRS_Drywall")
    _add_liner_u(mb, -7.84, -7.80, 40.065, 45.73, Z_L1 + 0.002, ZC, [(41.4, 42.7, 1.05, 3.48), (43.8, 45.1, 1.05, 3.48)], "HCRS_Drywall")
    _add_liner_v(mb, 40.02, 40.06, -12.20, -7.845, Z_L1 + 0.002, ZC, [(-10.9, -9.5, 1.05, 3.48)], "HCRS_Drywall")
    _add_liner_v(mb, 40.02, 40.06, 3.065, 7.56, Z_L1 + 0.002, ZC, [(4.8, 6.2, 1.05, 3.48)], "HCRS_Drywall")
    mb.add_box(-12.20, -7.615, 18.15, 18.19, Z_L1 + 0.002, ZC, "HCRS_Drywall")  # West step-out interior return (sealed corner!)
    mb.add_box(10.09, 12.21, -17.85, -17.81, Z_L1 + 0.002, ZC, "HCRS_Drywall")  # East mid-recess South interior return
    mb.add_box(10.09, 12.21, -13.11, -13.07, Z_L1 + 0.002, ZC, "HCRS_Drywall")  # East mid-recess North interior return
    _add_liner_v(mb, -45.78, -45.74, -3.06, 7.84, Z_L1 + 0.002, ZC, [(-1.8, -0.5, 1.05, 3.48), (1.0, 3.8, 1.05, 3.48), (5.3, 6.6, 1.05, 3.48)], "HCRS_Drywall")
    _add_liner_u(mb, 7.80, 7.84, -45.73, -40.065, Z_L1 + 0.002, ZC, [(-44.6, -43.3, 1.05, 3.48), (-42.2, -40.9, 0.12, 3.58)], "HCRS_Drywall")
    mb.add_box(-3.06, -3.02, -45.73, -40.065, Z_L1 + 0.002, ZC, "HCRS_Drywall")
    mb.add_box(-7.56, -3.065, -40.06, -40.02, Z_L1 + 0.002, ZC, "HCRS_Drywall")
    _add_liner_v(mb, -40.06, -40.02, 7.845, 12.20, Z_L1 + 0.002, ZC, [(9.5, 10.9, 1.05, 3.48)], "HCRS_Drywall")

    # =========================================================================
    # 3. ZONE 1: NORTH GRAND ENTRY LOBBY & HONORS RECEPTION (v = +31.0..+45.7)
    # =========================================================================
    _add_framed_door_v(mb, 31.00, 31.18, -12.20, 7.55, -4.20, -1.60, Z_L1 + 0.002, ZC)
    # Warm Walnut Acoustic Feature Wall behind Reception Desk bearing glowing Honors Crest!
    mb.add_box(2.60, 7.20, 31.20, 31.32, Z_L1 + 0.002, ZC, "HCRS_Walnut")
    add_framed_art(mb, "+y", 31.32, 4.90, 2.35, 3.10, 1.50, "HCRS_Tex_LobbyCrest", frame_mat="HCRS_AccentGold")
    # Articulated Oak & Granite Honors Reception Desk w/ Dual Monitors
    mb.add_box(2.90, 6.90, 33.40, 34.15, Z_L1 + 0.002, Z_L1 + 0.98, "HCRS_OakWood")
    mb.add_box(2.84, 6.96, 33.34, 34.21, Z_L1 + 0.982, Z_L1 + 1.05, "HCRS_Granite")
    for mu in (4.10, 5.70):
        mb.add_box(mu - 0.14, mu + 0.14, 33.66, 33.88, Z_L1 + 1.052, Z_L1 + 1.07, "HCRS_Charcoal")
        mb.add_box(mu - 0.03, mu + 0.03, 33.74, 33.80, Z_L1 + 1.072, Z_L1 + 1.118, "HCRS_Charcoal")
        mb.add_box(mu - 0.30, mu + 0.30, 33.74, 33.80, Z_L1 + 1.12, Z_L1 + 1.48, "HCRS_Charcoal")
        mb.add_quad((mu + 0.28, 33.805, Z_L1 + 1.14), (mu - 0.28, 33.805, Z_L1 + 1.14), (mu - 0.28, 33.805, Z_L1 + 1.46), (mu + 0.28, 33.805, Z_L1 + 1.46), "HCRS_Tex_CollabScreen")
        add_office_chair(mb, mu, 32.85, Z_L1 + 0.002, facing="+y", seat_mat="HCRS_FabricSlate")
    # Center Lobby Honors Welcome Cluster (circular walnut table + 4 chairs + 2 branching multi-leaf indoor plants!)
    add_seminar_pod(mb, -0.60, 37.60, Z_L1 + 0.002, radius=0.92, seat_mat="HCRS_FabricGold")
    for idx, pu in enumerate((1.70, 7.15), 1):
        add_potted_indoor_plant(mb, pu, 32.10, Z_L1 + 0.002, seed=idx * 13)
    # Continuous walnut Lobby baseboards cleanly flanking doors & feature wall!
    mb.add_box(-1.58, 2.58, 31.182, 31.198, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(-12.20, -4.22, 31.182, 31.198, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(7.55, 7.568, 31.20, 40.00, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    # West Lobby Seating Alcove w/ Leather/Gold Sofas, Directory & Purdue Bell Tower Print!
    add_lounge_sofa(mb, -9.20, 35.80, Z_L1 + 0.002, length=2.80, facing="+x", cushion_mat="HCRS_FabricSlate")
    add_lounge_sofa(mb, -5.80, 38.60, Z_L1 + 0.002, length=2.40, facing="-y", cushion_mat="HCRS_FabricGold")
    mb.add_box(-7.70, -5.90, 35.10, 36.50, Z_L1 + 0.40, Z_L1 + 0.45, "HCRS_Walnut")
    for lx in (-7.55, -6.05):
        for ly in (35.25, 36.35): mb.add_cyl(lx, ly, 0.024, Z_L1 + 0.002, Z_L1 + 0.398, "HCRS_Charcoal", segs=8)
    add_framed_art(mb, "+y", 31.19, 0.60, 2.05, 1.35, 1.70, "HCRS_Tex_Directory", frame_mat="HCRS_Walnut")
    add_framed_art(mb, "+y", 31.19, -7.80, 2.05, 1.35, 1.70, "HCRS_Tex_ArtBellTower", frame_mat="HCRS_Walnut")
    for lv in (34.5, 38.5, 42.5):
        mb.add_box(-3.6, -1.0, lv - 0.10, lv + 0.10, ZC - 0.14, ZC - 0.04, "HCRS_LightEmit")

    # =========================================================================
    # 4. ZONE 2: READING ROOM & FIRESIDE COMMUNITY LIVING ROOM (v = +17.85..+31.0)
    # =========================================================================
    _add_framed_door_v(mb, 17.82, 18.00, -7.55, 7.55, -2.00, 0.60, Z_L1 + 0.002, ZC)
    # Sculpted Indiana Limestone Fireplace Hearth w/ Glowing Ember Bed & Walnut Mantel on West Wall!
    mb.add_box(-12.20, -11.45, 22.80, 26.20, Z_L1 + 0.002, Z_L1 + 0.44, "HCRS_Limestone")
    mb.add_box(-12.20, -11.65, 23.00, 23.75, Z_L1 + 0.442, ZC, "HCRS_Limestone")
    mb.add_box(-12.20, -11.65, 25.25, 26.00, Z_L1 + 0.442, ZC, "HCRS_Limestone")
    mb.add_box(-12.20, -11.65, 23.755, 25.245, Z_L1 + 1.38, ZC, "HCRS_Limestone")
    mb.add_box(-12.20, -11.98, 23.76, 25.24, Z_L1 + 0.442, Z_L1 + 1.375, "HCRS_Charcoal")
    # Black cast-iron fireplace grate + 3 crossed dark firewood logs over sculpted glowing amber embers (0 white block!)
    for gy in (23.92, 24.20, 24.50, 24.80, 25.08):
        mb.add_box(-11.94, -11.68, gy - 0.015, gy + 0.015, Z_L1 + 0.48, Z_L1 + 0.51, "HCRS_CastIron")
    for gx in (-11.90, -11.72):
        for gy in (23.96, 25.04):
            mb.add_box(gx - 0.016, gx + 0.016, gy - 0.016, gy + 0.016, Z_L1 + 0.442, Z_L1 + 0.478, "HCRS_CastIron")
    for (eu, ev, er, eh) in [(-11.84, 24.25, 0.14, 0.06), (-11.82, 24.52, 0.17, 0.08), (-11.85, 24.78, 0.13, 0.06), (-11.78, 24.42, 0.10, 0.05)]:
        mb.add_cyl(eu, ev, er, Z_L1 + 0.442, Z_L1 + 0.442 + eh, "HCRS_FireGlow", segs=10)
    mb.add_cyl(-11.84, 23.96, 0.068, 25.04, Z_L1 + 0.58, "HCRS_Bark", segs=10, axis="y")   # Lower back log
    mb.add_cyl(-11.74, 24.04, 0.062, 24.96, Z_L1 + 0.57, "HCRS_Bark", segs=10, axis="y")   # Lower front log
    mb.add_cyl(-11.80, 24.14, 0.058, 24.88, Z_L1 + 0.69, "HCRS_Bark", segs=10, axis="y")   # Upper charred log
    for fv in (24.30, 24.52, 24.72):
        mb.add_lathe(-11.80, fv, [(Z_L1+0.55, 0.05), (Z_L1+0.68, 0.04), (Z_L1+0.82, 0.005)], "HCRS_FireGlow", segs=8, smooth=True)
    mb.add_box(-11.64, -11.42, 22.90, 26.10, Z_L1 + 1.46, Z_L1 + 1.58, "HCRS_Walnut")    # Walnut fireplace mantel!
    # Reading Room walnut baseboards along South/North/West walls
    mb.add_box(-12.20, -7.62, 18.192, 18.208, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(-12.218, -12.202, 18.20, 22.78, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(-12.218, -12.202, 26.22, 27.18, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(-12.20, -4.22, 30.982, 30.998, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    add_framed_art(mb, "+x", -11.64, 24.50, 2.65, 1.85, 1.25, "HCRS_Tex_ArtArch", frame_mat="HCRS_Walnut")
    # Fireside Lounge Cluster w/ Warm Woven Rug, Floor Lamp + Walnut Reading Table w/ 6 Chairs + Stocked Bookcase!
    mb.add_box(-10.40, -6.20, 21.40, 27.60, Z_L1 + 0.002, Z_L1 + 0.012, "HCRS_FabricGold")
    add_lounge_sofa(mb, -8.40, 22.40, Z_L1 + 0.014, length=2.60, facing="+y", cushion_mat="HCRS_FabricSlate")
    add_lounge_sofa(mb, -8.40, 26.60, Z_L1 + 0.014, length=2.60, facing="-y", cushion_mat="HCRS_FabricGold")
    mb.add_box(-9.40, -7.40, 23.90, 25.10, Z_L1 + 0.41, Z_L1 + 0.46, "HCRS_OakWood")
    for lx in (-9.25, -7.55):
        for ly in (24.05, 24.95): mb.add_cyl(lx, ly, 0.024, Z_L1 + 0.014, Z_L1 + 0.408, "HCRS_Charcoal", segs=8)
    # Brass floor lamp beside fireside lounge + round study table bridging mid-room!
    mb.add_cyl(-6.60, 22.20, 0.16, Z_L1 + 0.014, Z_L1 + 0.04, "HCRS_AccentGold", segs=12)
    mb.add_cyl(-6.60, 22.20, 0.018, Z_L1 + 0.04, Z_L1 + 1.56, "HCRS_AccentGold", segs=8)
    mb.add_cyl(-6.60, 22.20, 0.18, Z_L1 + 1.56, Z_L1 + 1.84, "HCRS_LightEmit", segs=14)
    add_seminar_pod(mb, -3.20, 24.50, Z_L1 + 0.002, radius=0.88, seat_mat="HCRS_FabricGold")
    # East-side Reading Table (6 seats) + Open-Frame Stocked Library Bookcase against North wall (v=30.40..30.95)!
    mb.add_box(1.40, 5.60, 23.60, 25.20, Z_L1 + 0.72, Z_L1 + 0.77, "HCRS_Walnut")
    for tx in (2.2, 4.8): mb.add_cyl(tx, 24.40, 0.08, Z_L1 + 0.002, Z_L1 + 0.718, "HCRS_Charcoal", segs=10)
    for cu in (2.1, 3.5, 4.9):
        add_office_chair(mb, cu, 23.10, Z_L1 + 0.002, facing="+y", seat_mat="HCRS_FabricTeal")
        add_office_chair(mb, cu, 25.70, Z_L1 + 0.002, facing="-y", seat_mat="HCRS_FabricTeal")
    mb.add_box(1.20, 1.28, 30.38, 30.94, Z_L1 + 0.002, Z_L1 + 2.25, "HCRS_Walnut")
    mb.add_box(5.72, 5.80, 30.38, 30.94, Z_L1 + 0.002, Z_L1 + 2.25, "HCRS_Walnut")
    mb.add_box(1.285, 5.715, 30.88, 30.94, Z_L1 + 0.002, Z_L1 + 2.25, "HCRS_Walnut")
    mb.add_box(1.285, 5.715, 30.38, 30.875, Z_L1 + 2.20, Z_L1 + 2.25, "HCRS_Walnut")
    bmats = ["HCRS_AccentGold", "HCRS_AccentTeal", "HCRS_AccentCrimson", "HCRS_FabricSlate", "HCRS_Walnut"]
    for si, sz in enumerate((0.48, 0.98, 1.48, 1.94)):
        mb.add_box(1.285, 5.715, 30.40, 30.875, Z_L1 + sz, Z_L1 + sz + 0.03, "HCRS_OakWood")
        if sz < 1.80:
            for bi in range(14):
                bx = 1.42 + bi * 0.30
                bh = 0.24 + 0.04 * ((bi + si) % 3)
                mb.add_box(bx, bx + 0.24, 30.48, 30.82, Z_L1 + sz + 0.035, Z_L1 + sz + 0.035 + bh, bmats[(bi + si * 2) % len(bmats)])
    for lv in (21.5, 27.5):
        mb.add_box(-6.0, 4.0, lv - 0.10, lv + 0.10, ZC - 0.14, ZC - 0.04, "HCRS_LightEmit")

    # =========================================================================
    # 5. ZONE 3: ICONIC INNOVATION FORUM w/ GLOWING INTERACTIVE LED FLOOR (v = +1.5..+17.8)
    # =========================================================================
    _add_framed_door_v(mb, 1.40, 1.58, -7.55, 7.55, -2.00, 0.60, Z_L1 + 0.002, ZC)
    # Centerpiece Glowing Interactive Programmable LED Grid Floor!
    mb.add_quad((-5.00, 4.40, Z_L1 + 0.004), (5.00, 4.40, Z_L1 + 0.004), (5.00, 14.40, Z_L1 + 0.004), (-5.00, 14.40, Z_L1 + 0.004), "HCRS_Tex_LedFloor")
    # Giant Glowing Innovation Forum Presentation Screen on North Wall (v = 17.81, facing -y)
    add_framed_art(mb, "-y", 17.81, 3.60, 2.25, 3.20, 1.80, "HCRS_Tex_ForumScreen", frame_mat="HCRS_Charcoal")
    add_framed_art(mb, "-y", 17.81, -4.80, 2.25, 2.60, 1.45, "HCRS_Tex_HousesBanner", frame_mat="HCRS_Walnut")
    # 4 Active-Learning Innovation Pods framing the glowing LED floor!
    for (pu, pv) in [(-4.2, 6.2), (4.2, 6.2), (-4.2, 12.6), (4.2, 12.6)]:
        add_seminar_pod(mb, pu, pv, Z_L1 + 0.006, radius=0.88, seat_mat="HCRS_FabricGold")
    for lv in (6.2, 12.6):
        mb.add_box(-5.5, 5.5, lv - 0.10, lv + 0.10, ZC - 0.14, ZC - 0.04, "HCRS_LightEmit")

    # =========================================================================
    # 6. ZONE 4: 4-WALL SUBWAY-TILED 1F ADA RESTROOM w/ DUAL-LEAF DRYWALL EXTERIOR FACES (0 tile bleed into Forum/Collab!)
    # =========================================================================
    mb.add_box(7.56, 7.72, 1.585, 2.015, Z_L1 + 0.002, ZC, "HCRS_Drywall")
    # West wall: outside leaf (7.56..7.638) = HCRS_Drywall facing Innovation Forum; inside leaf (7.642..7.72) = HCRS_SubwayTile!
    mb.add_box(7.56, 7.638, 2.02, 7.595, Z_L1 + 0.002, ZC, "HCRS_Drywall")
    mb.add_box(7.56, 7.638, 8.755, 9.86, Z_L1 + 0.002, ZC, "HCRS_Drywall")
    mb.add_box(7.56, 7.638, 7.60, 8.75, Z_L1 + 2.38, ZC, "HCRS_Drywall")
    mb.add_box(7.642, 7.72, 2.02, 7.595, Z_L1 + 0.002, ZC, "HCRS_SubwayTile")
    mb.add_box(7.642, 7.72, 8.755, 9.86, Z_L1 + 0.002, ZC, "HCRS_SubwayTile")
    mb.add_box(7.642, 7.72, 7.60, 8.75, Z_L1 + 2.38, ZC, "HCRS_SubwayTile")
    mb.add_box(7.548, 7.732, 7.60, 7.66, Z_L1 + 0.002, Z_L1 + 2.378, "HCRS_Walnut")
    mb.add_box(7.548, 7.732, 8.69, 8.75, Z_L1 + 0.002, Z_L1 + 2.378, "HCRS_Walnut")
    mb.add_box(7.548, 7.732, 7.662, 8.688, Z_L1 + 2.31, Z_L1 + 2.378, "HCRS_Walnut")
    # South wall: outside leaf (2.02..2.088) = HCRS_Drywall facing Collaboratory; inside leaf (2.092..2.16) = HCRS_SubwayTile!
    mb.add_box(7.725, 12.21, 2.02, 2.088, Z_L1 + 0.002, ZC, "HCRS_Drywall")
    mb.add_box(7.725, 12.21, 2.092, 2.16, Z_L1 + 0.002, ZC, "HCRS_SubwayTile")
    mb.add_box(7.725, 12.21, 9.74, 9.88, Z_L1 + 0.002, ZC, "HCRS_SubwayTile")
    # Innovation Forum walnut baseboards along North, South & West drywall walls (0 overlap w/ doors!)
    mb.add_box(-7.55, -2.02, 17.802, 17.818, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(0.62, 7.55, 17.802, 17.818, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(7.542, 7.558, 1.60, 7.58, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    # West-wall floating granite vanity split cleanly around TWO genuine recessed hollow porcelain sinks + soap dispensers!
    vz0, vz1 = Z_L1 + 0.72, Z_L1 + 0.86
    vx0, vx1, sx_c, s1v, s2v, shx, shy = 7.74, 8.42, 8.10, 3.70, 5.05, 0.165, 0.25
    mb.add_box(vx0, vx1, 2.85, s1v - shy, vz0, vz1, "HCRS_Granite")
    mb.add_box(vx0, vx1, s1v + shy, s2v - shy, vz0, vz1, "HCRS_Granite")
    mb.add_box(vx0, vx1, s2v + shy, 5.95, vz0, vz1, "HCRS_Granite")
    for sv in (s1v, s2v):
        mb.add_box(vx0, sx_c - shx, sv - shy, sv + shy, vz0, vz1, "HCRS_Granite")
        mb.add_box(sx_c + shx, vx1, sv - shy, sv + shy, vz0, vz1, "HCRS_Granite")
        add_recessed_sink(mb, sx_c, sv, vz1, facing="+x", mat="HCRS_Porcelain", hx=shx, hy=shy, depth=0.14)
        mb.add_cyl(7.88, sv + 0.34, 0.032, vz1 + 0.002, vz1 + 0.14, "HCRS_Chrome", segs=12)
    mb.add_box(7.725, 7.755, 2.90, 5.90, Z_L1 + 1.08, Z_L1 + 2.08, "HCRS_Chrome")
    mb.add_quad((7.758, 2.94, Z_L1 + 1.12), (7.758, 5.86, Z_L1 + 1.12), (7.758, 5.86, Z_L1 + 2.04), (7.758, 2.94, Z_L1 + 2.04), "HCRS_Mirror")
    mb.add_box(7.73, 7.81, 3.05, 5.75, Z_L1 + 2.14, Z_L1 + 2.22, "HCRS_LightEmit")
    # Brushed-stainless paper towel dispenser & waste bin cleanly beside vanity
    mb.add_box(7.73, 7.91, 2.28, 2.70, Z_L1 + 1.16, Z_L1 + 1.66, "HCRS_Stainless")
    mb.add_box(7.912, 7.922, 2.34, 2.64, Z_L1 + 1.18, Z_L1 + 1.24, "HCRS_Charcoal")
    mb.add_box(7.74, 8.08, 2.26, 2.72, Z_L1 + 0.002, Z_L1 + 0.68, "HCRS_Stainless")
    mb.add_box(7.78, 8.04, 2.30, 2.68, Z_L1 + 0.682, Z_L1 + 0.70, "HCRS_Charcoal")
    # Complete Enclosed-Ajar SE ADA Stall facing North (+y) w/ top stainless headrail -> 100% clear sightline!
    mb.add_box(10.02, 10.08, 2.18, 3.88, Z_L1 + 0.30, Z_L1 + 2.00, "HCRS_StallSlate")
    mb.add_box(10.00, 10.12, 3.89, 3.99, Z_L1 + 0.142, Z_L1 + 2.06, "HCRS_StallSlate")
    mb.add_box(9.98, 10.14, 3.87, 4.01, Z_L1 + 0.002, Z_L1 + 0.14, "HCRS_Stainless")
    mb.add_box(12.08, 12.20, 3.89, 3.99, Z_L1 + 0.142, Z_L1 + 2.06, "HCRS_StallSlate")
    mb.add_box(12.06, 12.20, 3.87, 4.01, Z_L1 + 0.002, Z_L1 + 0.14, "HCRS_Stainless")
    mb.add_box(10.00, 12.20, 3.91, 3.98, Z_L1 + 2.065, Z_L1 + 2.12, "HCRS_Stainless")  # Commercial top headrail!
    d0, d1 = (10.06, 4.00), (9.78, 4.78)
    mb.add_quad((d0[0], d0[1], Z_L1 + 0.30), (d1[0], d1[1], Z_L1 + 0.30), (d1[0], d1[1], Z_L1 + 1.98), (d0[0], d0[1], Z_L1 + 1.98), "HCRS_StallSlate")
    mb.add_quad((d1[0] + 0.03, d1[1], Z_L1 + 0.30), (d0[0] + 0.03, d0[1], Z_L1 + 0.30), (d0[0] + 0.03, d0[1], Z_L1 + 1.98), (d1[0] + 0.03, d1[1], Z_L1 + 1.98), "HCRS_StallSlate")
    add_commercial_toilet(mb, 11.20, 2.20, Z_L1 + 0.002, facing="+y")
    mb.add_cyl(10.65, 11.75, 0.018, 2.26, Z_L1 + 0.88, "HCRS_Chrome", segs=10, axis="x")
    mb.add_cyl(12.14, 2.30, 0.018, 3.60, Z_L1 + 0.88, "HCRS_Chrome", segs=10, axis="y")
    mb.add_box(12.11, 12.20, 2.85, 3.05, Z_L1 + 0.62, Z_L1 + 0.74, "HCRS_Chrome")
    mb.add_cyl(9.60, 4.50, 0.28, ZC - 0.09, ZC - 0.01, "HCRS_LightEmit", segs=18)
    mb.add_cyl(10.80, 3.10, 0.28, ZC - 0.09, ZC - 0.01, "HCRS_LightEmit", segs=18)

    # =========================================================================
    # 7. ZONE 5: ACTIVE LEARNING SEMINAR STUDIO & COMPUTER COLLABORATORY (v = -17.8..+1.4)
    # =========================================================================
    _add_framed_door_u(mb, 2.00, 2.18, -17.61, 1.38, -9.20, -7.80, Z_L1 + 0.002, ZC)
    _add_framed_door_v(mb, -17.80, -17.62, -7.55, 10.02, -3.40, -1.60, Z_L1 + 0.002, ZC)
    # West: Active Learning Seminar Studio w/ Seminar Board CLEAR of doorway, Articulated Lectern & 4 Round Pods!
    add_framed_art(mb, "-x", 1.99, -3.60, 2.15, 2.80, 1.55, "HCRS_Tex_SeminarBoard", frame_mat="HCRS_Walnut")
    add_lectern(mb, 0.85, -4.85, Z_L1 + 0.002, facing="-x")  # Articulated sloped walnut lectern w/ mic!
    # Seminar Studio & Collaboratory walnut baseboards!
    mb.add_box(1.982, 1.998, -17.60, -9.22, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(1.982, 1.998, -7.78, 1.38, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(2.182, 2.198, -17.60, -9.22, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(2.182, 2.198, -7.78, 1.38, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(2.20, 7.54, 1.382, 1.398, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(7.74, 12.20, 2.002, 2.018, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    for (pu, pv) in [(-4.8, -13.2), (-1.2, -13.2), (-4.8, -4.2), (-1.2, -4.2)]:
        add_seminar_pod(mb, pu, pv, Z_L1 + 0.002, radius=0.88, seat_mat="HCRS_FabricTeal")
    # East: Computer Collaboratory w/ Dual Computing Islands & 8 Grounded Monitor Workstations (0 floating!)
    add_framed_art(mb, "+x", 2.19, -3.60, 2.10, 2.20, 1.24, "HCRS_Tex_ForumScreen", frame_mat="HCRS_Charcoal")
    for cu in (5.2, 8.6):
        mb.add_box(cu - 0.72, cu + 0.72, -12.40, -2.60, Z_L1 + 0.72, Z_L1 + 0.77, "HCRS_WhiteLam")
        for lv in (-12.0, -7.5, -3.0): mb.add_cyl(cu, lv, 0.08, Z_L1 + 0.002, Z_L1 + 0.718, "HCRS_Charcoal", segs=10)
        for mv in (-10.8, -8.6, -6.4, -4.2):
            mb.add_box(cu - 0.14, cu + 0.14, mv - 0.14, mv + 0.14, Z_L1 + 0.772, Z_L1 + 0.79, "HCRS_Charcoal")   # Monitor base
            mb.add_box(cu - 0.025, cu + 0.025, mv - 0.03, mv + 0.03, Z_L1 + 0.792, Z_L1 + 0.898, "HCRS_Charcoal") # Monitor neck
            mb.add_box(cu - 0.03, cu + 0.03, mv - 0.32, mv + 0.32, Z_L1 + 0.90, Z_L1 + 1.28, "HCRS_Charcoal")
            mb.add_box(cu - 0.56, cu - 0.28, mv - 0.20, mv + 0.20, Z_L1 + 0.772, Z_L1 + 0.785, "HCRS_Charcoal")   # West keyboard
            mb.add_box(cu + 0.28, cu + 0.56, mv - 0.20, mv + 0.20, Z_L1 + 0.772, Z_L1 + 0.785, "HCRS_Charcoal")   # East keyboard
            mb.add_quad((cu - 0.034, mv + 0.30, Z_L1 + 0.92), (cu - 0.034, mv - 0.30, Z_L1 + 0.92), (cu - 0.034, mv - 0.30, Z_L1 + 1.26), (cu - 0.034, mv + 0.30, Z_L1 + 1.26), "HCRS_Tex_CollabScreen")
            mb.add_quad((cu + 0.034, mv - 0.30, Z_L1 + 0.92), (cu + 0.034, mv + 0.30, Z_L1 + 0.92), (cu + 0.034, mv + 0.30, Z_L1 + 1.26), (cu + 0.034, mv - 0.30, Z_L1 + 1.26), "HCRS_Tex_CollabScreen")
            add_office_chair(mb, cu - 1.05, mv, Z_L1 + 0.002, facing="+x", seat_mat="HCRS_FabricSlate")
            add_office_chair(mb, cu + 1.05, mv, Z_L1 + 0.002, facing="-x", seat_mat="HCRS_FabricSlate")
    for lv in (-12.5, -4.5):
        mb.add_box(-5.8, 0.8, lv - 0.10, lv + 0.10, ZC - 0.14, ZC - 0.04, "HCRS_LightEmit")
        mb.add_box(3.8, 10.4, lv - 0.10, lv + 0.10, ZC - 0.14, ZC - 0.04, "HCRS_LightEmit")

    # =========================================================================
    # 8. ZONE 6: STEAM RESEARCH LAB (West) & FACULTY ADVISOR SUITES (East) (v = -32.25..-17.8)
    # =========================================================================
    _add_framed_door_u(mb, 2.20, 2.38, -32.06, -17.82, -25.00, -23.60, Z_L1 + 0.002, ZC)
    # Partition into Great Hall shifted to v=-32.25..-32.07 (on solid East brick pier -> 0 blocked glazing!) w/ TWO walnut doorways!
    mb.add_box(-7.55, -1.60, -32.25, -32.07, Z_L1 + 0.002, ZC, "HCRS_Drywall")
    mb.add_box( 0.80,  4.20, -32.25, -32.07, Z_L1 + 0.002, ZC, "HCRS_Drywall")
    mb.add_box( 5.60, 12.20, -32.25, -32.07, Z_L1 + 0.002, ZC, "HCRS_Drywall")
    for (da, db) in [(-1.60, 0.80), (4.20, 5.60)]:
        mb.add_box(da + 0.004, db - 0.004, -32.25, -32.07, Z_L1 + 2.38, ZC, "HCRS_Drywall")
        mb.add_box(da, da + 0.06, -32.262, -32.058, Z_L1 + 0.002, Z_L1 + 2.378, "HCRS_Walnut")
        mb.add_box(db - 0.06, db, -32.262, -32.058, Z_L1 + 0.002, Z_L1 + 2.378, "HCRS_Walnut")
        mb.add_box(da + 0.062, db - 0.062, -32.262, -32.058, Z_L1 + 2.31, Z_L1 + 2.378, "HCRS_Walnut")
    mb.add_box(2.182, 2.198, -32.05, -25.02, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(2.182, 2.198, -23.58, -17.82, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(-7.55, -1.62, -32.068, -32.052, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    add_framed_art(mb, "-x", 2.19, -21.20, 2.15, 2.80, 1.55, "HCRS_Tex_SteamBoard", frame_mat="HCRS_AccentGold")
    # 2 Heavy Black-Epoxy STEAM Lab Island Benches w/ Articulated Microscopes & Open-Frame 3D Printers (0 cubes!)
    for bi, bv in enumerate((-27.2, -21.8)):
        mb.add_box(-5.60, 0.20, bv - 0.65, bv + 0.65, Z_L1 + 0.82, Z_L1 + 0.88, "HCRS_Charcoal")
        mb.add_box(-5.50, 0.10, bv - 0.58, bv + 0.58, Z_L1 + 0.002, Z_L1 + 0.818, "HCRS_OakWood")
        mb.add_box(-5.4, 0.4, bv - 0.10, bv + 0.10, ZC - 0.14, ZC - 0.04, "HCRS_LightEmit")  # Lab ceiling LED bar!
        for ki, ku in enumerate((-4.4, -2.6, -0.8)):
            if (bi + ki) % 2 == 0:
                # Articulated Compound Stereo Microscope (base + stage + arm + dual chrome eyepieces!)
                mb.add_box(ku - 0.12, ku + 0.12, bv - 0.14, bv + 0.14, Z_L1 + 0.882, Z_L1 + 0.92, "HCRS_Charcoal")
                mb.add_box(ku - 0.08, ku + 0.08, bv - 0.08, bv + 0.055, Z_L1 + 0.99, Z_L1 + 1.01, "HCRS_DarkBronze")
                mb.add_box(ku - 0.025, ku + 0.025, bv + 0.06, bv + 0.11, Z_L1 + 0.922, Z_L1 + 1.18, "HCRS_WhiteLam")
                mb.add_box(ku - 0.04, ku + 0.04, bv - 0.04, bv + 0.10, Z_L1 + 1.182, Z_L1 + 1.24, "HCRS_WhiteLam")
                mb.add_cyl(ku - 0.022, bv - 0.05, 0.014, Z_L1 + 1.242, Z_L1 + 1.32, "HCRS_Chrome", segs=8)
                mb.add_cyl(ku + 0.022, bv - 0.05, 0.014, Z_L1 + 1.242, Z_L1 + 1.32, "HCRS_Chrome", segs=8)
                mb.add_cyl(ku, bv - 0.01, 0.018, Z_L1 + 1.06, Z_L1 + 1.18, "HCRS_Chrome", segs=8)
            else:
                # Articulated Open-Frame 3D Printer (base + 4 gantry posts + top beam + build plate + extruder + gold spool!)
                mb.add_box(ku - 0.18, ku + 0.18, bv - 0.16, bv + 0.16, Z_L1 + 0.882, Z_L1 + 0.93, "HCRS_Charcoal")
                mb.add_box(ku - 0.12, ku + 0.12, bv - 0.11, bv + 0.11, Z_L1 + 0.932, Z_L1 + 0.955, "HCRS_Stainless")
                for px in (ku - 0.16, ku + 0.16):
                    for py in (bv - 0.14, bv + 0.14):
                        mb.add_box(px - 0.014, px + 0.014, py - 0.014, py + 0.014, Z_L1 + 0.932, Z_L1 + 1.26, "HCRS_DarkBronze")
                mb.add_box(ku - 0.18, ku + 0.18, bv - 0.15, bv + 0.15, Z_L1 + 1.262, Z_L1 + 1.29, "HCRS_DarkBronze")
                mb.add_box(ku - 0.15, ku + 0.15, bv - 0.02, bv + 0.02, Z_L1 + 1.09, Z_L1 + 1.12, "HCRS_Chrome")
                mb.add_box(ku - 0.035, ku + 0.035, bv - 0.04, bv + 0.04, Z_L1 + 1.03, Z_L1 + 1.088, "HCRS_AccentTeal")
                mb.add_cyl(ku, bv, 0.065, Z_L1 + 1.292, Z_L1 + 1.33, "HCRS_AccentGold", segs=12)
            add_office_chair(mb, ku, bv - 1.05, Z_L1 + 0.002, facing="+y", seat_mat="HCRS_FabricGold")
            add_office_chair(mb, ku, bv + 1.05, Z_L1 + 0.002, facing="-y", seat_mat="HCRS_FabricGold")
    # East Faculty Advisor Suite w/ Executive Oak Desks, Chairs & Monitors
    for fv in (-27.6, -21.6):
        mb.add_box(5.80, 8.60, fv - 0.48, fv + 0.48, Z_L1 + 0.72, Z_L1 + 0.77, "HCRS_OakWood")
        mb.add_box(5.84, 6.32, fv - 0.45, fv + 0.45, Z_L1 + 0.002, Z_L1 + 0.718, "HCRS_Walnut")
        mb.add_box(8.08, 8.56, fv - 0.45, fv + 0.45, Z_L1 + 0.002, Z_L1 + 0.718, "HCRS_Walnut")
        add_office_chair(mb, 7.20, fv + 0.88, Z_L1 + 0.002, facing="-y", seat_mat="HCRS_FabricSlate")
        add_office_chair(mb, 6.60, fv - 0.92, Z_L1 + 0.002, facing="+y", seat_mat="HCRS_FabricTeal")
        add_office_chair(mb, 7.80, fv - 0.92, Z_L1 + 0.002, facing="+y", seat_mat="HCRS_FabricTeal")

    # =========================================================================
    # 9. ZONE 7: HONORS HALL / GREAT HALL COLLOQUIUM AUDITORIUM (v = -45.7..-32.25)
    # =========================================================================
    # Raised Oak Speaker Stage on South Wall (v = -45.2..-41.6) w/ Articulated Walnut Lectern & Centered Great Hall Screen!
    mb.add_box(-2.60, 7.40, -45.20, -41.60, Z_L1 + 0.002, Z_L1 + 0.34, "HCRS_OakWood")
    add_lectern(mb, 2.40, -42.30, Z_L1 + 0.342, facing="+y")  # Articulated sloped walnut lectern w/ gooseneck mic!
    # Narrowed centered walnut stage backdrop (u=0.10..4.70) cleanly 0.60m clear of BOTH side South windows!
    mb.add_box(0.10, 4.70, -44.60, -44.45, Z_L1 + 0.342, ZC - 0.10, "HCRS_Walnut")
    add_framed_art(mb, "+y", -44.44, 2.40, 2.45, 4.10, 2.25, "HCRS_Tex_GreatHallScreen", frame_mat="HCRS_AccentGold")
    # Great Hall walnut baseboards on South nose & side walls
    mb.add_box(-3.018, -3.002, -45.70, -40.08, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(7.782, 7.798, -45.70, -42.22, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(-7.55, -3.06, -40.018, -40.002, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    mb.add_box(7.84, 12.20, -40.018, -40.002, Z_L1 + 0.002, Z_L1 + 0.11, "HCRS_Walnut")
    # 4 Rows x 8 Collegiate Colloquium Chairs (32 seats w/ wide center aisle, shifted cleanly clear of v=-32.25 wall!)
    for rv in (-39.8, -37.8, -35.8, -33.8):
        for cu in (-4.4, -3.2, -2.0, -0.8, 5.4, 6.6, 7.8, 9.0):
            add_office_chair(mb, cu, rv, Z_L1 + 0.002, facing="-y", seat_mat="HCRS_FabricGold" if int(abs(rv)) % 2 == 0 else "HCRS_FabricSlate")
    for lv in (-39.2, -34.6):
        mb.add_box(-4.8, 9.4, lv - 0.12, lv + 0.12, ZC - 0.22, ZC - 0.10, "HCRS_LightEmit")

    # =========================================================================
    # 10. FLOOR 1 ACOUSTIC CEILING SLABS ON mb_l2 (4.21..4.25m, strictly below L2 slab 4.26..4.40m & clear of walls!)
    # =========================================================================
    mb_l2.add_box(-7.84, 3.06, 40.065, 45.78, ZC + 0.01, ZC + 0.05, "HCRS_AcousticCeil")
    mb_l2.add_box(-12.26, -7.94, 18.16, 40.06, ZC + 0.01, ZC + 0.05, "HCRS_AcousticCeil")
    mb_l2.add_box(-7.935, 7.61, 17.85, 40.06, ZC + 0.01, ZC + 0.05, "HCRS_AcousticCeil")
    mb_l2.add_box(-7.62, 7.61, -17.80, 17.845, ZC + 0.01, ZC + 0.05, "HCRS_AcousticCeil")
    mb_l2.add_box(7.615, 10.08, -17.80, 9.86, ZC + 0.01, ZC + 0.05, "HCRS_AcousticCeil")
    mb_l2.add_box(10.085, 12.26, -13.10, 9.86, ZC + 0.01, ZC + 0.05, "HCRS_AcousticCeil")
    mb_l2.add_box(-7.62, 12.26, -40.06, -17.805, ZC + 0.01, ZC + 0.05, "HCRS_AcousticCeil")
    mb_l2.add_box(-3.06, 7.84, -45.78, -40.065, ZC + 0.01, ZC + 0.05, "HCRS_AcousticCeil")
