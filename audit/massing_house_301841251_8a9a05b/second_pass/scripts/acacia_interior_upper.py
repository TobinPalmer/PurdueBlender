import math
from acacia_common import (
    A_FRM, Frame2D, Z_L1, Z_L2, Z_L2C, Z_L3, Z_L3C, Z_SUN,
    W_NORTH, W_MAIN, W_SUN, W_TOWER, add_area_light,
)
from acacia_interior_l1 import add_partition, add_hollow_bath
from acacia_furniture import (
    add_ceiling_fixture, add_chair, add_laptop, add_banker_lamp,
    add_bed_desk_set, add_shaker_desk, add_wardrobe,
    add_washer_dryer, add_folded_towels,
)

def add_se_tower_stairs(ms, mf):
    """Grounded multi-flight oak & wrought-iron fire/service staircase inside SE Castle Tower linking L1 -> L2 -> L3!"""
    # SE Tower interior box: s=[4.20..7.85], d=[-23.70..-20.85]
    for z_bot, z_top in [(Z_L1, Z_L2), (Z_L2, Z_L3)]:
        z_mid = 0.5 * (z_bot + z_top)
        # Half-landing along South wall (s=[4.35..7.70], d=[-23.60..-22.55])
        ms.box(4.35, 7.70, -23.60, -22.55, z_mid - 0.12, z_mid, "oak_trim")
        # Flight A rising North->South on West half (s=[4.35..5.90], d=[-20.95..-22.55])
        n_a = 7; dy_a = 1.60 / n_a; dz_a = (z_mid - z_bot) / n_a
        for i in range(n_a):
            da = -20.95 - (i + 1) * dy_a; db = -20.95 - i * dy_a
            ms.box(4.40, 5.90, da, db, z_bot + i * dz_a, z_bot + (i + 1) * dz_a, "oak_trim")
        mf.cyl_axis(A_FRM.pt(5.88, -20.95, z_bot + 0.90), A_FRM.pt(5.88, -22.55, z_mid + 0.90), 0.022, "iron", segs=8)
        # Flight B rising South->North on East half (s=[6.15..7.70], d=[-22.55..-20.95])
        for i in range(n_a):
            da = -22.55 + i * dy_a; db = -22.55 + (i + 1) * dy_a
            ms.box(6.15, 7.68, da, db, z_mid + i * dz_a, z_mid + (i + 1) * dz_a, "oak_trim")
        mf.cyl_axis(A_FRM.pt(6.18, -22.55, z_mid + 0.90), A_FRM.pt(6.18, -20.95, z_top + 0.90), 0.022, "iron", segs=8)
    # L2 & L3 floor landings inside SE Tower connecting cleanly to main hallway
    ms.box(4.25, 7.80, -21.05, -20.45, Z_L2 - 0.14, Z_L2, "oak_flr")
    ms.box(4.25, 7.80, -21.05, -20.45, Z_L3 - 0.14, Z_L3, "oak_flr")

def build_interior_upper(ms, mf, lights_col, root):
    """Complete 2F & 3F matching acacia_plan_gallery_4/5.jpeg:
    - 100% drywall-lined interior envelope (ZERO raw exterior brick or roof underside visible anywhere!)
    - Safe enclosed 2F Atrium Gallery (NO unguarded drop-off doorway!), Suite 208 w/ articulated double-door
      walnut wardrobe & 3-drawer desk, detailed 2F Laundry w/ chrome-ring washers & layered towels,
      SE Castle Tower multi-flight stairs (L1-L3), & fully partitioned 3F Attic Dormer Suites!
    """
    ins = 0.32; t = 0.14
    ns0, ns1, nd0, nd1 = W_NORTH; ms0, ms1, md0, md1 = W_MAIN

    # =========================================================================
    # LEVEL 2 (Z_L2=4.08 .. Z_L2C=6.92m)
    # =========================================================================
    z0, z1 = Z_L2, Z_L2C
    ms.box(ns0 + ins, ns1 - ins, nd0 + ins, nd1 - ins, z0 - t, z0, "oak_flr")
    ms.box(ms0 + ins, 7.42, -2.20, nd0 + ins, z0 - t, z0, "oak_flr")
    ms.box(2.40, 7.42, -8.50, -2.20, z0 - t, z0, "oak_flr")
    ms.box(ms0 + ins, 7.42, md0 + ins, -8.50, z0 - t, z0, "oak_flr")
    # Sealed oak fascia rim + continuous oak-and-iron safety balustrade around 2F Atrium Gallery!
    ms.box(2.38, 2.54, -8.52, -2.18, z0 - 0.18, z0 + 0.02, "oak_trim")
    ms.box(ms0 + ins, 2.54, -8.62, -8.48, z0 - 0.18, z0 + 0.02, "oak_trim")
    mf.box(2.42, 2.50, -8.50, -3.55, z0 + 0.92, z0 + 0.98, "walnut")
    mf.box(ms0 + 0.40, 2.50, -8.58, -8.50, z0 + 0.92, z0 + 0.98, "walnut")
    for k in range(11):
        py = -8.48 + k * (4.85 / 10.0)
        mf.cyl_z(*A_FRM.xy(2.46, py), z0, z0 + 0.92, 0.015, 0.015, segs=8, mk="iron")
    for k in range(12):
        px = -3.85 + k * (6.20 / 11.0)
        mf.cyl_z(*A_FRM.xy(px, -8.54), z0, z0 + 0.92, 0.015, 0.015, segs=8, mk="iron")
    # 2F Ceilings (North Wing + Main House strictly tucked inside East roof slope s<=7.42!)
    ms.box(ns0 + ins, ns1 - ins, nd0 + ins, nd1 - ins, z1, z1 + t, "ceiling")
    ms.box(ms0 + ins, 7.42, md0 + ins, nd0 + ins, z1, z1 + t, "ceiling")

    # 2F Full Drywall Envelope & Partitions (ZERO raw brick or dark roof visible anywhere indoors!)
    add_partition(ms, -8.38, 2.55, 10.02, 2.55, z0, z1, doors=[(10.8, 12.6)], mk="plaster")
    for sx in (-4.8, -1.2, 2.4, 6.0):
        add_partition(ms, sx, 2.55, sx, 7.10, z0, z1, doors=[(0.3, 1.3)], mk="plaster")
    # SOLID 2F South Atrium wall (NO unguarded drop-off doorway!) — Laundry opens safely via its East hallway door!
    add_partition(ms, -4.00, -2.20, 2.45, -2.20, z0, z1, doors=(), mk="plaster")
    add_partition(ms, -4.00, 1.50, 2.45, 1.50, z0, z1, doors=(), mk="plaster")
    add_partition(ms, 4.40, 1.50, 7.42, 1.50, z0, z1, doors=(), mk="plaster")  # Seals North brick gable cleanly!
    add_partition(ms, 2.45, -2.20, 2.45, 1.50, z0, z1, doors=[(1.2, 2.4)], mk="plaster")
    # Full East drywall knee-wall at s=7.42 sealing sloping East roof cleanly from ALL 2F East rooms (fixes int_11!)
    add_partition(ms, 7.42, -20.32, 7.42, 1.50, z0, z1, doors=(), mk="plaster")
    # Large Framed Historic Charter Art centered on 2F South Atrium wall above Lobby (int_10!)
    fr_at = Frame2D(A_FRM.xy(1.60, -2.29), A_FRM.xy(-2.60, -2.29))
    mf.art_panel(fr_at, 1.0, 3.2, 0.0, 0.05, z0 + 0.90, z0 + 2.25, "+D", "tex_founders", "gold")

    add_partition(ms, 2.50, -20.32, 2.50, -8.55, z0, z1, doors=[(1.8, 3.0), (5.8, 7.0), (9.6, 10.8)], mk="plaster")
    add_partition(ms, 4.40, -20.32, 4.40, -8.55, z0, z1, doors=[(1.8, 3.0), (6.0, 7.2), (9.6, 10.8)], mk="plaster")
    for dy_r in (-16.6, -12.6):
        add_partition(ms, -4.00, dy_r, 2.50, dy_r, z0, z1, doors=(), mk="plaster")
        add_partition(ms, 4.40, dy_r, 7.36, dy_r, z0, z1, doors=(), mk="plaster")
    add_partition(ms, 4.40, -8.50, 4.40, -2.20, z0, z1, doors=[(2.4, 3.6)], mk="plaster")
    add_partition(ms, 4.40, -2.20, 7.36, -2.20, z0, z1, doors=(), mk="plaster")
    add_partition(ms, 4.40, -8.50, 7.36, -8.50, z0, z1, doors=(), mk="plaster")

    # 2F Central Community Bath w/ ajar 6-panel walnut door & 3 deep hollow porcelain basins
    add_hollow_bath(ms, mf, 4.48, 7.34, -8.42, -2.28, z0, z1, n_sinks=3, lights_col=lights_col, root=root, tag="2F",
                    west_door=(-6.14, -4.86))

    # 2F Laundry Room w/ detailed chrome-bezel front-load washers, iron shelf brackets, layered folded towels, detergent & hamper!
    for sx in (-2.8, -1.7, -0.6):
        add_washer_dryer(mf, sx, 0.58, z0)
    mf.box(-3.2, -0.2, 1.02, 1.40, z0 + 1.48, z0 + 1.53, "walnut")
    for bx in (-2.95, -1.70, -0.45):
        mf.box(bx - 0.015, bx + 0.015, 1.06, 1.40, z0 + 1.44, z0 + 1.48, "iron")
        mf.box(bx - 0.015, bx + 0.015, 1.36, 1.40, z0 + 1.24, z0 + 1.44, "iron")
    add_folded_towels(mf, -2.65, 1.20, z0 + 1.53, colors=("navy", "bed_linen", "navy"))
    # 2 cylindrical detergent bottles w/ caps on shelf
    for dx_b, mk_b in [(-1.35, "navy"), (-1.08, "gold")]:
        bx_d, by_d = A_FRM.xy(dx_b, 1.20)
        mf.cyl_z(bx_d, by_d, z0 + 1.53, z0 + 1.74, 0.055, 0.050, segs=14, mk=mk_b)
        mf.cyl_z(bx_d, by_d, z0 + 1.74, z0 + 1.79, 0.024, 0.024, segs=12, mk="porcelain")
    # Oak folding table w/ layered folded towel stacks & walnut laundry hamper beside table!
    mf.box(-2.4, 0.2, -1.45, -0.65, z0 + 0.78, z0 + 0.84, "oak_trim")
    for ox in (-2.30, 0.10):
        for oy in (-1.38, -0.72):
            mf.box(ox - 0.035, ox + 0.035, oy - 0.035, oy + 0.035, z0, z0 + 0.78, "walnut")
    add_folded_towels(mf, -1.45, -1.05, z0 + 0.84, colors=("bed_linen", "navy", "bed_linen"))
    add_folded_towels(mf, -0.65, -1.05, z0 + 0.84, colors=("navy", "bed_linen", "gold"))
    # Woven walnut laundry hamper w/ soft linen top
    mf.box(0.55, 1.05, -1.35, -0.85, z0, z0 + 0.62, "oak_trim")
    mf.box(0.59, 1.01, -1.31, -0.89, z0 + 0.62, z0 + 0.68, "bed_linen")
    add_ceiling_fixture(mf, -1.2, -0.3, z1, kind="troffer")
    lx_l, ly_l = A_FRM.xy(-1.2, -0.3)
    add_area_light("Light_Laundry2F", lights_col, root, lx_l, ly_l, z1 - 0.16, 1.8, 1.6, 220.0)

    # 2F Student Rooms (North Wing 201..205 & Main Wing 206..211) — ALL articulated!
    for sx in (-6.6, -3.0, 0.6, 4.2, 7.8):
        add_bed_desk_set(mf, sx, 5.75, z0, face="+E")
        add_shaker_desk(mf, sx - 0.62, sx + 0.62, 2.95, 3.65, z0)
        add_chair(mf, sx, 4.12, z0, yaw_deg=-90.0, mk="navy")
    for dy_r in (-18.6, -14.6, -10.6):
        add_bed_desk_set(mf, -2.55, dy_r, z0, face="+E")
        add_shaker_desk(mf, 0.35, 1.65, dy_r - 0.42, dy_r + 0.42, z0, with_lamp=(dy_r == -14.6))
        add_chair(mf, 1.00, dy_r - 0.85, z0, yaw_deg=90.0, mk="navy")
        add_laptop(mf, Frame2D(A_FRM.xy(1.02, dy_r), A_FRM.xy(2.02, dy_r)), 0.0, 0.0, z0 + 0.77)
        add_ceiling_fixture(mf, -0.8, dy_r, z1, kind="drum")
        add_bed_desk_set(mf, 5.95, dy_r, z0, face="-E")
    # Showcase Room 208 Dressing (gold rug, nightstand + lamp, ARTICULATED double-door walnut wardrobe & Purdue Bell Tower print!)
    mf.box(-1.60, 1.95, -15.85, -13.35, z0, z0 + 0.012, "rug_gold")
    mf.box(-3.60, -3.05, -13.65, -13.10, z0, z0 + 0.56, "walnut")
    add_banker_lamp(mf, -3.32, -13.38, z0 + 0.56)
    add_wardrobe(mf, 1.72, 2.34, -16.40, -15.20, z0, h=1.96, face="-E")
    fr_r2 = Frame2D(A_FRM.xy(-1.8, -12.72), A_FRM.xy(1.6, -12.72))
    mf.art_panel(fr_r2, 0.8, 2.6, 0.0, 0.05, z0 + 1.25, z0 + 2.25, "-D", "tex_purdue", "walnut")
    # Strictly contained 2F AREA lights (ZERO straddling of s=2.50 or s=4.40 corridor partitions -> ZERO ceiling light leak!)
    for sx, sy, wx_l, wy_l, nm in [
        (-0.8, -14.6, 2.4, 2.4, "2F_Rm"),
        (3.45, -14.6, 1.1, 4.2, "2F_Corr"),
        (0.6, 4.5, 5.4, 2.2, "2F_North"),
    ]:
        lx, ly = A_FRM.xy(sx, sy)
        add_area_light(f"Light_{nm}", lights_col, root, lx, ly, z1 - 0.16, wx_l, wy_l, 260.0)

    # 2F SW Rooftop Balcony Outdoor Bistro Seating
    bx, by = A_FRM.xy(-0.6, -22.2)
    mf.cyl_z(bx, by, Z_SUN, Z_SUN + 0.72, 0.035, 0.035, segs=10, mk="iron")
    mf.cyl_z(bx, by, Z_SUN + 0.72, Z_SUN + 0.76, 0.52, 0.52, segs=20, mk="walnut")
    add_chair(mf, -1.45, -22.2, Z_SUN, yaw_deg=0.0, mk="charcoal")
    add_chair(mf, 0.25, -22.2, Z_SUN, yaw_deg=180.0, mk="charcoal")

    # =========================================================================
    # LEVEL 3 (Z_L3=7.08 .. Z_L3C=9.65m — North Wing + Fully Partitioned Attic Dormer Suites!)
    # =========================================================================
    z0, z1 = Z_L3, Z_L3C
    ms.box(ns0 + ins, ns1 - ins, nd0 + ins, nd1 - ins, z0 - t, z0, "oak_flr")
    ms.box(-1.50, 6.40, md0 + ins, nd0 + ins, z0 - t, z0, "oak_flr")
    ms.box(ns0 + ins, ns1 - ins, nd0 + ins, nd1 - ins, z1, z1 + t, "ceiling")
    ms.box(-0.40, 4.60, md0 + ins, nd0 + ins, z1, z1 + t, "ceiling")
    add_partition(ms, -8.38, 2.55, 10.02, 2.55, z0, z1, doors=[(10.4, 12.2)], mk="plaster")
    for sx in (-4.8, -1.2, 2.4, 6.0):
        add_partition(ms, sx, 2.55, sx, 7.10, z0, z1, doors=[(0.3, 1.3)], mk="plaster")
    for sx in (-6.6, -3.0, 0.6, 4.2, 7.8):
        add_bed_desk_set(mf, sx, 5.75, z0, face="+E")
        add_shaker_desk(mf, sx - 0.62, sx + 0.62, 2.95, 3.65, z0)
        add_chair(mf, sx, 4.12, z0, yaw_deg=-90.0, mk="navy")
    # 3F Main Attic Dormer Suites (partitioned cleanly between EVERY West & East attic room!)
    add_partition(ms, 1.50, -20.32, 1.50, 2.48, z0, z1, doors=[(2.2, 3.4), (7.8, 9.0), (13.4, 14.6)], mk="plaster")
    add_partition(ms, 3.30, -20.32, 3.30, 2.48, z0, z1, doors=[(2.2, 3.4), (7.8, 9.0), (13.4, 14.6)], mk="plaster")
    for dy_div in (-14.8, -9.2, -3.6):
        add_partition(ms, -0.40, dy_div, 1.44, dy_div, z0, z1, doors=(), mk="plaster")
        add_partition(ms, 3.36, dy_div, 4.70, dy_div, z0, z1, doors=(), mk="plaster")
    for dy_r in (-17.5, -12.0, -6.5):
        add_bed_desk_set(mf, 0.0, dy_r, z0, face="+E")
        add_bed_desk_set(mf, 4.75, dy_r, z0, face="-E")
        add_ceiling_fixture(mf, 2.40, dy_r, z1, kind="drum")
    lx, ly = A_FRM.xy(2.40, -11.0)
    add_area_light("Light_3F_Attic", lights_col, root, lx, ly, z1 - 0.16, 1.1, 6.0, 300.0)
    lx2, ly2 = A_FRM.xy(0.6, 4.5)
    add_area_light("Light_3F_North", lights_col, root, lx2, ly2, z1 - 0.16, 5.4, 2.2, 260.0)

    # Populate SE Castle Stair Tower w/ grounded multi-flight L1->L2->L3 stairs!
    add_se_tower_stairs(ms, mf)
