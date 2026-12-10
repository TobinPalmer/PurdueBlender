import math
from acacia_common import (
    A_FRM, Frame2D, Z_L2, Z_L2C, Z_L3, Z_L3C, Z_SUN,
    W_NORTH, W_MAIN, W_SUN, add_area_light,
)
from acacia_interior_l1 import (
    add_partition, add_ceiling_fixture, add_chair, add_sofa,
    add_laptop, add_bed_desk_set, add_hollow_bath, add_banker_lamp,
)

def build_interior_upper(ms, mf, lights_col, root):
    """Complete 2F & 3F matching acacia_plan_gallery_4/5.jpeg:
    - 2F: Open-to-Below Atrium Gallery w/ oak-and-iron balustrade, Alpha Room 201 & Rooms 202..211,
      4-Sink Community Bath, Laundry Room (washers/dryers + folding table), & SW Rooftop Balcony Seating!
    - 3F: Front & East Dormer Student Suites (301..315), Study Lounge & 3F Bath!
    """
    ins = 0.32; t = 0.14
    ns0, ns1, nd0, nd1 = W_NORTH; ms0, ms1, md0, md1 = W_MAIN

    # =========================================================================
    # LEVEL 2 (Z_L2=4.08 .. Z_L2C=6.92m)
    # =========================================================================
    z0, z1 = Z_L2, Z_L2C
    # Flush 2F floor slabs leaving 2-story Atrium Opening over Lobby (s=[-4.0..2.4], d=[-8.5..-2.2]) & strictly inside East roof (s<=7.45)!
    ms.box(ns0 + ins, ns1 - ins, nd0 + ins, nd1 - ins, z0 - t, z0, "oak_flr")
    ms.box(ms0 + ins, 7.45, -2.20, nd0 + ins, z0 - t, z0, "oak_flr")
    ms.box(2.40, 7.45, -8.50, -2.20, z0 - t, z0, "oak_flr")
    ms.box(ms0 + ins, 7.45, md0 + ins, -8.50, z0 - t, z0, "oak_flr")
    # Sealed oak fascia rim + continuous oak-and-iron safety balustrade around 2F Atrium Gallery!
    ms.box(2.38, 2.54, -8.52, -2.18, z0 - 0.18, z0 + 0.02, "oak_trim")
    ms.box(ms0 + ins, 2.54, -8.62, -8.48, z0 - 0.18, z0 + 0.02, "oak_trim")
    # Guardrail along East edge (s=2.46, d=[-8.50..-3.55] — open at stair landing d=[-3.55..-2.3]!) & South edge (d=-8.54)
    mf.box(2.42, 2.50, -8.50, -3.55, z0 + 0.92, z0 + 0.98, "walnut")
    mf.box(ms0 + 0.40, 2.50, -8.58, -8.50, z0 + 0.92, z0 + 0.98, "walnut")
    for k in range(11):
        py = -8.48 + k * (4.85 / 10.0)
        mf.cyl_z(*A_FRM.xy(2.46, py), z0, z0 + 0.92, 0.015, 0.015, segs=8, mk="iron")
    for k in range(12):
        px = -3.85 + k * (6.20 / 11.0)
        mf.cyl_z(*A_FRM.xy(px, -8.54), z0, z0 + 0.92, 0.015, 0.015, segs=8, mk="iron")
    # 2F Ceilings (North Wing + Main House strictly tucked inside East roof slope s<=7.45!)
    ms.box(ns0 + ins, ns1 - ins, nd0 + ins, nd1 - ins, z1, z1 + t, "ceiling")
    ms.box(ms0 + ins, 7.45, md0 + ins, nd0 + ins, z1, z1 + t, "ceiling")

    # 2F Partitions (Central Corridor spine s=[2.5..4.4], Rooms East<=7.45 & West + Central Bath + Enclosed Laundry!)
    add_partition(ms, -8.38, 2.55, 10.02, 2.55, z0, z1, doors=[(10.8, 12.6)], mk="plaster")
    for sx in (-4.8, -1.2, 2.4, 6.0):
        add_partition(ms, sx, 2.55, sx, 7.10, z0, z1, doors=[(0.3, 1.3)], mk="plaster")
    add_partition(ms, -4.00, -2.20, 2.45, -2.20, z0, z1, doors=[(4.9, 6.0)], mk="plaster")  # Enclosed 2F Laundry South wall!
    add_partition(ms, -4.00, 1.50, 2.45, 1.50, z0, z1, doors=(), mk="plaster")             # Clean plaster Laundry North wall!
    add_partition(ms, 2.45, -2.20, 2.45, 1.50, z0, z1, doors=[(1.2, 2.4)], mk="plaster")   # Laundry East wall w/ corridor door!
    add_partition(ms, 2.50, -20.32, 2.50, -8.55, z0, z1, doors=[(1.8, 3.0), (5.8, 7.0), (9.6, 10.8)], mk="plaster")
    add_partition(ms, 4.40, -20.32, 4.40, -8.55, z0, z1, doors=[(1.8, 3.0), (6.0, 7.2), (9.6, 10.8)], mk="plaster")
    for dy_r in (-16.6, -12.6):
        add_partition(ms, -4.00, dy_r, 2.50, dy_r, z0, z1, doors=(), mk="plaster")
        add_partition(ms, 4.40, dy_r, 7.40, dy_r, z0, z1, doors=(), mk="plaster")
    add_partition(ms, 4.40, -8.50, 4.40, -2.20, z0, z1, doors=[(2.4, 3.6)], mk="plaster")
    add_partition(ms, 4.40, -2.20, 7.40, -2.20, z0, z1, doors=(), mk="plaster")
    add_partition(ms, 4.40, -8.50, 7.40, -8.50, z0, z1, doors=(), mk="plaster")

    # 2F Central Community Bath (s=[4.48..7.40], d=[-8.42..-2.28], strictly inside East roof w/ open West doorway!)
    add_hollow_bath(ms, mf, 4.48, 7.40, -8.42, -2.28, z0, z1, n_sinks=3, lights_col=lights_col, root=root, tag="2F",
                    west_door=(-6.14, -4.86))

    # 2F Laundry Room (s=[-3.9..2.3], d=[-2.1..1.4] — 3 stainless Washers/Dryers, Shelves, Folded Linens & Oak Folding Table!)
    for sx in (-2.8, -1.7, -0.6):
        mf.box(sx - 0.36, sx + 0.36, 0.58, 1.34, z0, z0 + 0.96, "porcelain")
        mf.cyl_axis(A_FRM.pt(sx, 0.58, z0 + 0.54), A_FRM.pt(sx, 0.54, z0 + 0.54), 0.24, "charcoal", segs=18)
        mf.box(sx - 0.32, sx + 0.32, 0.56, 0.58, z0 + 0.84, z0 + 0.94, "stainless")
    # Floating walnut utility shelf above washers + detergent/towel stacks
    mf.box(-3.2, -0.2, 1.02, 1.40, z0 + 1.48, z0 + 1.53, "walnut")
    mf.box(-2.9, -2.4, 1.08, 1.34, z0 + 1.53, z0 + 1.72, "navy")
    mf.box(-1.9, -1.4, 1.08, 1.34, z0 + 1.53, z0 + 1.68, "bed_linen")
    mf.box(-2.4, 0.2, -1.45, -0.65, z0 + 0.78, z0 + 0.84, "oak_trim")
    mf.box(-1.6, -1.1, -1.22, -0.88, z0 + 0.84, z0 + 0.96, "bed_linen")
    mf.box(-0.9, -0.4, -1.22, -0.88, z0 + 0.84, z0 + 0.93, "navy")
    for ox in (-2.30, 0.10):
        mf.box(ox - 0.04, ox + 0.04, -1.38, -0.72, z0, z0 + 0.78, "walnut")
    add_ceiling_fixture(mf, -1.2, -0.3, z1, kind="troffer")
    lx_l, ly_l = A_FRM.xy(-1.2, -0.3)
    add_area_light("Light_Laundry2F", lights_col, root, lx_l, ly_l, z1 - 0.14, 2.2, 1.8, 220.0)

    # 2F Student Rooms (North Wing 201..205 & Main Wing 206..211) — ALL fully furnished!
    for sx in (-6.6, -3.0, 0.6, 4.2, 7.8):
        add_bed_desk_set(mf, sx, 5.75, z0, face="+E")
        mf.box(sx - 0.60, sx + 0.60, 2.95, 3.65, z0 + 0.72, z0 + 0.77, "oak_trim")
        for ox in (sx - 0.54, sx + 0.54):
            mf.box(ox - 0.03, ox + 0.03, 3.02, 3.58, z0, z0 + 0.72, "walnut")
        add_chair(mf, sx, 4.12, z0, yaw_deg=-90.0, mk="navy")
    for dy_r in (-18.6, -14.6, -10.6):
        add_bed_desk_set(mf, -2.55, dy_r, z0, face="+E")
        mf.box(0.40, 1.65, dy_r - 0.42, dy_r + 0.42, z0 + 0.72, z0 + 0.77, "oak_trim")
        for ox in (0.48, 1.57):
            mf.box(ox - 0.03, ox + 0.03, dy_r - 0.36, dy_r + 0.36, z0, z0 + 0.72, "walnut")
        add_chair(mf, 1.02, dy_r - 0.85, z0, yaw_deg=90.0, mk="navy")
        add_laptop(mf, Frame2D(A_FRM.xy(1.02, dy_r), A_FRM.xy(2.02, dy_r)), 0.0, 0.0, z0 + 0.77)
        add_ceiling_fixture(mf, -0.8, dy_r, z1, kind="drum")
        # East 2F Dormer Bedrooms (strictly inside East roof slope s<=7.40!)
        add_bed_desk_set(mf, 5.95, dy_r, z0, face="-E")
    # Showcase Room 208 Dressing (gold rug, walnut nightstand + bankers lamp, wardrobe & Framed Purdue Art!)
    mf.box(-1.60, 1.95, -15.85, -13.35, z0, z0 + 0.012, "rug_gold")
    mf.box(-3.60, -3.05, -13.65, -13.10, z0, z0 + 0.56, "walnut")
    add_banker_lamp(mf, -3.32, -13.38, z0 + 0.56)
    mf.box(1.70, 2.34, -16.40, -15.20, z0, z0 + 1.88, "walnut")
    fr_r2 = Frame2D(A_FRM.xy(-1.8, -12.72), A_FRM.xy(1.6, -12.72))
    mf.art_panel(fr_r2, 0.8, 2.6, 0.0, 0.05, z0 + 1.25, z0 + 2.25, "-D", "tex_purdue", "walnut")
    for sx, sy, nm in [(-0.8, -14.6, "2F_Rm"), (3.4, -14.6, "2F_Corr"), (0.6, 4.5, "2F_North")]:
        lx, ly = A_FRM.xy(sx, sy)
        add_area_light(f"Light_{nm}", lights_col, root, lx, ly, z1 - 0.14, 3.0, 2.6, 260.0)

    # 2F SW Rooftop Balcony Outdoor Bistro Seating (above Sun Room, Z_SUN=4.12!)
    bx, by = A_FRM.xy(-0.6, -22.2)
    mf.cyl_z(bx, by, Z_SUN, Z_SUN + 0.72, 0.035, 0.035, segs=10, mk="iron")
    mf.cyl_z(bx, by, Z_SUN + 0.72, Z_SUN + 0.76, 0.52, 0.52, segs=20, mk="walnut")
    add_chair(mf, -1.45, -22.2, Z_SUN, yaw_deg=0.0, mk="charcoal")
    add_chair(mf, 0.25, -22.2, Z_SUN, yaw_deg=180.0, mk="charcoal")

    # =========================================================================
    # LEVEL 3 (Z_L3=7.08 .. Z_L3C=9.65m — North Wing + Steep Gable Dormer Suites!)
    # =========================================================================
    z0, z1 = Z_L3, Z_L3C
    ms.box(ns0 + ins, ns1 - ins, nd0 + ins, nd1 - ins, z0 - t, z0, "oak_flr")
    ms.box(-1.50, 6.40, md0 + ins, nd0 + ins, z0 - t, z0, "oak_flr")
    ms.box(ns0 + ins, ns1 - ins, nd0 + ins, nd1 - ins, z1, z1 + t, "ceiling")
    ms.box(-0.40, 4.60, md0 + ins, nd0 + ins, z1, z1 + t, "ceiling")
    # 3F North Wing Student Rooms 301..305 + 3F Main Dormer Suites & Common Study Lounge
    add_partition(ms, -8.38, 2.55, 10.02, 2.55, z0, z1, doors=[(10.4, 12.2)], mk="plaster")
    for sx in (-4.8, -1.2, 2.4, 6.0):
        add_partition(ms, sx, 2.55, sx, 7.10, z0, z1, doors=[(0.3, 1.3)], mk="plaster")
    for sx in (-6.6, -3.0, 0.6, 4.2, 7.8):
        add_bed_desk_set(mf, sx, 5.75, z0, face="+E")
        mf.box(sx - 0.60, sx + 0.60, 2.95, 3.65, z0 + 0.72, z0 + 0.77, "oak_trim")
        for ox in (sx - 0.54, sx + 0.54):
            mf.box(ox - 0.03, ox + 0.03, 3.02, 3.58, z0, z0 + 0.72, "walnut")
        add_chair(mf, sx, 4.12, z0, yaw_deg=-90.0, mk="navy")
    # 3F Main Attic Dormer Suites (Rooms 306..315 along central corridor s=[1.6..3.2])
    add_partition(ms, 1.50, -20.32, 1.50, 2.48, z0, z1, doors=[(2.2, 3.4), (7.8, 9.0), (13.4, 14.6)], mk="plaster")
    add_partition(ms, 3.30, -20.32, 3.30, 2.48, z0, z1, doors=[(2.2, 3.4), (7.8, 9.0), (13.4, 14.6)], mk="plaster")
    for dy_r in (-17.5, -12.0, -6.5):
        add_bed_desk_set(mf, 0.0, dy_r, z0, face="+E")
        add_bed_desk_set(mf, 4.85, dy_r, z0, face="-E")
        add_ceiling_fixture(mf, 2.40, dy_r, z1, kind="drum")
    lx, ly = A_FRM.xy(2.4, -11.0)
    add_area_light("Light_3F_Attic", lights_col, root, lx, ly, z1 - 0.14, 3.6, 6.0, 300.0)
    lx2, ly2 = A_FRM.xy(0.6, 4.5)
    add_area_light("Light_3F_North", lights_col, root, lx2, ly2, z1 - 0.14, 6.0, 2.4, 260.0)
