"""NRHP #02000197-Authentic Floor 1 Interior for Rank 104: Alpha Tau Omega (Flagstone Foyer, Octagonal-Newel Paddle Stair, Limestone Inglenook Living Room, Billiards, Dining, Commercial Kitchen, Library & ADA Restroom)."""
from __future__ import annotations

from ato_core import (
    MeshBuilder,
    add_baseboard_strip_uv,
    add_ceiling_drum_uv,
    add_partition_with_doors_uv,
)
from ato_furniture import (
    add_ada_restroom_uv,
    add_armchair_uv,
    add_billiards_table_uv,
    add_bookcase_uv,
    add_chair_uv,
    add_open_laptop_uv,
    add_sofa_uv,
)


def build_interior_f1(mb_f1: MeshBuilder, mb_c1: MeshBuilder) -> None:
    """Build complete Floor 1 interior (Z = 1.15..4.15 m, strictly inside FID 785 shell!)."""
    z0 = 1.15
    zc = 4.15

    # =========================================================================
    # 1. FLOOR 1 SLABS & SEPARATE CEILING OBJECT (for multi-floor cutaways!)
    # =========================================================================
    # Iconic NRHP polygonal Indiana limestone flagstone Grand Entry Foyer (nrhp_photo_05!)
    mb_f1.add_box_uv(-11.24, -2.42, -0.572, 3.592, z0 - 0.014, z0, "flagstone_foyer")
    mb_f1.add_box_uv(-9.38, 5.36, 3.62, 18.50, z0 - 0.014, z0, "oak_floor")       # 1920 Formal Living Room & Inglenook
    mb_f1.add_box_uv(-2.40, 4.26, -4.85, 3.60, z0 - 0.014, z0, "oak_floor")       # Billiards & Trophy Lounge
    mb_f1.add_box_uv(-7.90, -2.42, -4.85, -0.60, z0 - 0.014, z0, "oak_floor")     # South Foyer Stair Hall
    mb_f1.add_box_uv(-7.90, 4.26, -13.65, -4.87, z0 - 0.014, z0, "oak_floor")     # Formal Chapter Dining Hall
    mb_f1.add_box_uv(-7.90, -1.62, -18.45, -13.67, z0 - 0.014, z0, "oak_floor")   # SW Chapter Study Library
    mb_f1.add_box_uv(-1.60, 1.48, -18.45, -13.67, z0 - 0.014, z0, "subway_tile")  # 1F 4-Wall ADA Guest Restroom
    mb_f1.add_box_uv(1.50, 4.26, -18.45, -13.67, z0 - 0.014, z0, "oak_floor")     # SE Alumni Parlor
    mb_f1.add_box_uv(5.38, 11.56, 10.20, 17.24, z0 - 0.014, z0, "subway_tile")    # 1940s Commercial Kitchen

    # Separate Floor 1 Ceilings w/ TRUE OPEN STAIRWELL CUT-OUT (u ∈ [-4.08, -2.48], v ∈ [-4.02, -0.46]!) & Coffered Oak Beams!
    mb_c1.add_box_uv(-11.22, -8.16, -0.56, 3.58, zc, zc + 0.07, "ceiling_white")
    mb_c1.add_box_uv(-9.36, 5.44, 3.62, 18.51, zc, zc + 0.07, "ceiling_white")
    # Split mid-south ceiling cleanly around the Grand Stairwell shaft (ZERO solid ceiling blocking stairs!)
    mb_c1.add_box_uv(-7.88, 4.24, -18.43, -4.03, zc, zc + 0.07, "ceiling_white")
    mb_c1.add_box_uv(-7.88, 4.24, -0.45, 3.60, zc, zc + 0.07, "ceiling_white")
    mb_c1.add_box_uv(-7.88, -4.09, -4.02, -0.46, zc, zc + 0.07, "ceiling_white")
    mb_c1.add_box_uv(-2.47, 4.24, -4.02, -0.46, zc, zc + 0.07, "ceiling_white")
    mb_c1.add_box_uv(5.52, 11.56, 10.20, 17.24, zc, zc + 0.07, "ceiling_white")
    # Coffered dark-oak beams across Formal Living Room & Formal Dining Hall (strictly clear of all ceiling drums! nrhp_photo_04!)
    for bv in (6.5, 10.5, 14.5):
        mb_c1.add_box_uv(-9.34, 5.32, bv - 0.10, bv + 0.10, zc - 0.15, zc - 0.012, "walnut_dark")
    for bv in (-9.40, -6.10):
        mb_c1.add_box_uv(-7.86, 4.22, bv - 0.10, bv + 0.10, zc - 0.15, zc - 0.012, "walnut_dark")

    # =========================================================================
    # 2. PIER-ALIGNED INTERIOR PARTITIONS (0 window hits, 0 sealed rooms!)
    # =========================================================================
    # Foyer/Billiards <-> 1920 Formal Living Room grand arched cased opening (v = +3.70)
    add_partition_with_doors_uv(mb_f1, "v", 3.70, -9.36, 4.24, z0, zc, [(-6.40, -3.20, 2.55), (0.60, 2.80, 2.55)], "plaster_warm")
    # Foyer <-> Billiards Lounge structural divider aligned vertically with 2F/3F West corridor wall (u = -2.40! 0 SAT!)
    add_partition_with_doors_uv(mb_f1, "u", -2.40, -4.750, 3.600, z0, zc, [(0.10, 2.80, 2.55)], "plaster_warm")
    # Billiards/Foyer <-> Formal Dining Hall divider (v = -4.85, twin wide openings clearly offset from East staircase!)
    add_partition_with_doors_uv(mb_f1, "v", -4.85, -7.88, 4.24, z0, zc, [(-7.20, -5.00, 2.55), (0.20, 2.60, 2.55)], "plaster_warm")
    # Formal Dining Hall <-> SW Library, 1F ADA Restroom & SE Alumni Parlor (v = -13.65)
    add_partition_with_doors_uv(mb_f1, "v", -13.65, -7.88, 4.24, z0, zc, [(-5.40, -3.80, 2.50), (-0.50, 0.55, 2.40), (2.20, 3.50, 2.50)], "plaster_warm", add_baseboard=False)
    add_baseboard_strip_uv(mb_f1, "v", -13.58, +1, -7.80, 4.16, z0, skips=[(-5.42, -3.78), (-0.52, 0.57), (2.18, 3.52)])
    add_baseboard_strip_uv(mb_f1, "v", -13.72, -1, -7.80, -1.70, z0, skips=[(-5.42, -3.78)])
    add_baseboard_strip_uv(mb_f1, "v", -13.72, -1, 1.62, 4.16, z0, skips=[(2.18, 3.52)])
    # SW Library <-> 1F ADA Restroom <-> SE Alumni Parlor dividers (u = -1.60, u = +1.50)
    add_partition_with_doors_uv(mb_f1, "u", -1.60, -18.43, -13.74, z0, zc, [], "plaster_warm", add_baseboard=False)
    add_baseboard_strip_uv(mb_f1, "u", -1.67, -1, -18.36, -13.80, z0)
    add_partition_with_doors_uv(mb_f1, "u", 1.50, -18.43, -13.74, z0, zc, [], "plaster_warm", add_baseboard=False)
    add_baseboard_strip_uv(mb_f1, "u", 1.57, +1, -18.36, -13.80, z0)
    # 1920 Living Room <-> 1940s Commercial Kitchen divider (u = +5.50, double service doorway v = 11.40..12.80! Extends to 17.56 sealing NE Living corner!)
    add_partition_with_doors_uv(mb_f1, "u", 5.50, 10.10, 17.56, z0, zc, [(11.40, 12.80, 2.45)], "plaster_warm", add_baseboard=False)
    add_baseboard_strip_uv(mb_f1, "u", 5.43, -1, 10.16, 17.52, z0, skips=[(11.38, 12.82)])

    # 100% 4-Wall White Subway-Tile Liner on Kitchen West wall & Stainless Cove Baseboards (ZERO raw brick indoors!)
    mb_f1.add_box_uv(5.585, 5.615, 10.22, 11.38, z0 + 0.005, zc - 0.005, "subway_tile")
    mb_f1.add_box_uv(5.585, 5.615, 12.82, 17.24, z0 + 0.005, zc - 0.005, "subway_tile")
    mb_f1.add_box_uv(5.585, 5.615, 11.40, 12.80, z0 + 2.46, zc - 0.005, "subway_tile")
    add_baseboard_strip_uv(mb_f1, "u", 5.615, +1, 10.26, 17.20, z0, skips=[(11.38, 12.82), (13.80, 16.25)], mat="stainless_satin", height=0.095, thick=0.012)
    add_baseboard_strip_uv(mb_f1, "v", 10.19, +1, 5.65, 11.50, z0, mat="stainless_satin", height=0.095, thick=0.012)

    # 4-Wall Subway Tile Liner + Porcelain Cove Baseboards inside 1F ADA Restroom (u ∈ [-1.52, +1.42], v ∈ [-18.42, -13.74], ZERO light slits!)
    zt0, zt1 = z0 + 0.005, zc - 0.005
    mb_f1.add_box_uv(-1.515, -1.490, -18.42, -13.74, zt0, zt1, "subway_tile")
    mb_f1.add_box_uv(1.395, 1.420, -18.42, -13.74, zt0, zt1, "subway_tile")
    mb_f1.add_box_uv(-1.482, 1.388, -18.42, -18.395, zt0, zt1, "subway_tile")
    mb_f1.add_box_uv(-1.482, -0.52, -13.765, -13.74, zt0, zt1, "subway_tile")
    mb_f1.add_box_uv(0.57, 1.388, -13.765, -13.74, zt0, zt1, "subway_tile")
    mb_f1.add_box_uv(-0.50, 0.55, -13.765, -13.74, z0 + 2.41, zt1, "subway_tile")
    add_baseboard_strip_uv(mb_f1, "u", 1.395, -1, -18.38, -13.78, z0, skips=[(-17.40, -16.90)], mat="porcelain_white", height=0.10, thick=0.014)
    add_baseboard_strip_uv(mb_f1, "u", -1.490, +1, -18.38, -13.78, z0, skips=[(-17.35, -16.80)], mat="porcelain_white", height=0.10, thick=0.014)
    add_baseboard_strip_uv(mb_f1, "v", -18.395, +1, -1.45, 1.36, z0, skips=[(-0.50, 0.72)], mat="porcelain_white", height=0.10, thick=0.014)
    mb_f1.add_box_uv(1.370, 1.386, -18.386, -18.370, z0 + 0.118, zt1, "porcelain_white")

    # Continuous Perimeter Walnut Baseboards on exterior drywall walls (cleanly skipping doors, hearth & partitions!)
    add_baseboard_strip_uv(mb_f1, "u", -9.39, +1, 3.82, 18.48, z0)
    add_baseboard_strip_uv(mb_f1, "v", 18.53, -1, -9.34, 5.32, z0, skips=[(-0.35, 2.35)])
    add_baseboard_strip_uv(mb_f1, "u", 5.37, -1, 3.82, 9.95, z0)
    add_baseboard_strip_uv(mb_f1, "u", -7.92, +1, -18.40, -0.92, z0, skips=[(-13.78, -13.52), (-4.98, -4.72)])
    add_baseboard_strip_uv(mb_f1, "v", -18.47, +1, -7.86, -1.68, z0)
    add_baseboard_strip_uv(mb_f1, "u", 4.27, -1, -18.40, 3.60, z0, skips=[(-13.78, -13.52), (-4.98, -4.72)])

    # Continuous Walnut Crown Molding along Grand Foyer & Living Room partitions + Interior Corner Trim Sealing Brick Edges (0 SAT!)
    for u0, u1, v0, v1 in ((-9.34, 4.20, 3.584, 3.614), (-9.34, 4.20, 3.786, 3.816), (-7.84, 4.20, -4.966, -4.936)):
        mb_f1.add_box_uv(u0, u1, v0, v1, zc - 0.09, zc - 0.012, "walnut_dark")
    # Seal Tower SW/NW return corners & NE Living corner cleanly in warm plaster so ZERO raw brick peeks indoors (10 mm clear -> 0 SAT!)
    mb_f1.add_box_uv(-8.16, -7.935, -0.825, -0.585, z0 + 0.006, zc - 0.006, "plaster_warm")
    mb_f1.add_box_uv(-9.63, -9.405, 3.605, 3.84, z0 + 0.006, zc - 0.006, "plaster_warm")
    mb_f1.add_box_uv(5.32, 5.360, 18.48, 18.515, z0 + 0.006, zc - 0.006, "plaster_warm")

    # =========================================================================
    # 3. GRAND FLAGSTONE FOYER, OCTAGONAL-NEWEL STAIRCASE & 6 ASCENDING ATO PADDLES! (nrhp_photo_05 & 06!)
    # =========================================================================
    # Hero Azure-Blue & Old-Gold "ALPHA TAU OMEGA / GAMMA OMICRON CHAPTER" Heritage Plaque mounted on SOLID North Foyer wall!
    mb_f1.add_box_uv(-9.05, -6.55, 3.54, 3.60, z0 + 1.15, z0 + 2.38, "walnut_dark")
    mb_f1.add_sign_quad_uv(-7.80, 3.528, z0 + 1.765, 2.34, 1.08, "-v", "tex_heritage_wall")
    # Framed Azure & Gold Maltese Cross Chapter Crest mounted on SOLID South Foyer wall beside Dining archway!
    mb_f1.add_box_uv(-4.90, -3.70, -4.75, -4.69, z0 + 1.25, z0 + 2.35, "walnut_dark")
    mb_f1.add_sign_quad_uv(-4.30, -4.678, z0 + 1.80, 1.04, 0.96, "+v", "tex_maltese_crest")
    # Articulated Walnut & Brass Chapter Trophy Cabinet on North Foyer wall west of Billiards wall (u = -3.75..-2.58!)
    mb_f1.add_box_uv(-3.75, -2.58, 3.22, 3.60, z0 + 0.010, z0 + 0.72, "walnut_dark")
    for tu0, tu1 in ((-3.68, -3.18), (-3.14, -2.64)):
        mb_f1.add_box_uv(tu0, tu1, 3.195, 3.210, z0 + 0.10, z0 + 0.64, "oak_warm")
        mb_f1.add_box_uv(0.5 * (tu0 + tu1) - 0.015, 0.5 * (tu0 + tu1) + 0.015, 3.178, 3.190, z0 + 0.48, z0 + 0.58, "brass_metal")
    mb_f1.add_box_uv(-3.75, -2.58, 3.52, 3.60, z0 + 0.728, z0 + 2.15, "walnut_dark")
    mb_f1.add_box_uv(-3.75, -3.70, 3.22, 3.51, z0 + 0.728, z0 + 2.15, "walnut_dark")
    mb_f1.add_box_uv(-2.63, -2.58, 3.22, 3.51, z0 + 0.728, z0 + 2.15, "walnut_dark")
    for sz in (1.18, 1.66, 2.15):
        mb_f1.add_box_uv(-3.69, -2.64, 3.24, 3.51, z0 + sz, z0 + sz + 0.032, "walnut_dark")
    for idx, tu in enumerate((-3.46, -3.16, -2.86)):
        mb_f1.add_box_uv(tu - 0.06, tu + 0.06, 3.31, 3.43, z0 + 0.728, z0 + 0.79, "walnut_dark")
        mb_f1.add_cyl_uv(tu, 3.37, z0 + 0.798, z0 + 0.87, 0.02, 0.015, "brass_metal", segs=12)
        mb_f1.add_cyl_uv(tu, 3.37, z0 + 0.878, z0 + 1.09 + (idx % 2) * 0.05, 0.03, 0.072, "ato_gold", segs=14)
        mb_f1.add_box_uv(tu - 0.055, tu + 0.055, 3.32, 3.42, z0 + 1.22, z0 + 1.27, "walnut_dark")
        mb_f1.add_sphere_uv(tu, 3.37, z0 + 1.40, 0.042, "ato_gold", segs=12, rings=8)
    # Top shelf memorabilia plaques flanking central cup!
    mb_f1.add_box_uv(-3.26, -3.06, 3.30, 3.44, z0 + 1.70, z0 + 1.77, "walnut_dark")
    mb_f1.add_cyl_uv(-3.16, 3.37, z0 + 1.778, z0 + 2.08, 0.038, 0.095, "ato_gold", segs=16)
    mb_f1.add_box_uv(-3.66, -3.32, 3.44, 3.49, z0 + 1.70, z0 + 2.09, "walnut_dark")
    mb_f1.add_sign_quad_uv(-3.49, 3.428, z0 + 1.895, 0.28, 0.30, "-v", "tex_maltese_crest")
    mb_f1.add_box_uv(-3.00, -2.66, 3.44, 3.49, z0 + 1.70, z0 + 2.09, "walnut_dark")
    mb_f1.add_sign_quad_uv(-2.83, 3.428, z0 + 1.895, 0.28, 0.30, "-v", "tex_art_purdue")

    # ICONIC NRHP FULL-HEIGHT OCTAGONAL DARK-OAK NEWEL POST STAIRCASE + 6 ASCENDING WALNUT ATO PADDLES! (nrhp_photo_06!)
    # Staircase rises cleanly up through the OPEN 1F/2F STAIRWELL SHAFT (u ∈ [-3.86, -2.54], v ∈ [-3.92, -0.56]) to 2F floor (4.25 m)!
    for st in range(13):
        sv1 = -0.56 - st * 0.258
        sv0 = sv1 - 0.248
        sz1 = z0 + (st + 1) * 0.238
        mb_f1.add_box_uv(-3.86, -2.54, sv0, sv1, z0 + 0.010, sz1, "oak_warm")
        mb_f1.add_box_uv(-3.72, -2.68, sv0 + 0.02, sv1 - 0.02, sz1 + 0.006, sz1 + 0.018, "ato_azure")  # Azure stair runner!
    # Iconic FULL-HEIGHT OCTAGONAL Carved Dark-Oak Newel Column rising cleanly from Foyer floor into the open 2F Landing! (nrhp_photo_06!)
    mb_f1.add_cyl_uv(-3.98, -0.45, z0 + 0.010, z0 + 0.26, 0.165, 0.135, "walnut_dark", segs=8)
    mb_f1.add_cyl_uv(-3.98, -0.45, z0 + 0.268, 5.02, 0.118, 0.118, "walnut_dark", segs=8)
    mb_f1.add_cyl_uv(-3.98, -0.45, 5.028, 5.20, 0.145, 0.155, "walnut_dark", segs=8)
    # Sloped dark-oak stair handrail & 11 turned oak balusters rising smoothly into the open 2F stairwell guardrail!
    mb_f1.add_prism_vz([(-0.62, z0 + 0.96), (-3.95, 5.10), (-3.95, 5.18), (-0.62, z0 + 1.05)], -4.04, -3.92, "walnut_dark")
    for bk in range(11):
        bv = -0.82 - bk * 0.285
        bz0 = z0 + 0.26 + bk * 0.265
        mb_f1.add_cyl_uv(-3.98, bv, bz0, bz0 + 0.72, 0.022, 0.016, "walnut_dark", segs=8)
    # 6 Ascending Framed Dark-Walnut ATO Fraternity Paddles on SOLID structural stair wall (u = -2.51, rising into bright open stairwell! nrhp_photo_06!)
    for pk in range(6):
        pv = -0.86 - pk * 0.48
        pz = z0 + 0.88 + pk * 0.28
        mb_f1.add_box_uv(-2.53, -2.49, pv - 0.072, pv + 0.072, pz, pz + 0.62, "walnut_dark")
        mb_f1.add_box_uv(-2.53, -2.49, pv - 0.028, pv + 0.028, pz + 0.628, pz + 0.84, "walnut_dark")
        mb_f1.add_box_uv(-2.544, -2.536, pv - 0.036, pv + 0.036, pz + 0.42, pz + 0.50, "ato_gold")
    add_ceiling_drum_uv(mb_c1, -6.80, 1.50, zc, r=0.28)
    add_ceiling_drum_uv(mb_c1, -4.10, 1.50, zc, r=0.26)

    # =========================================================================
    # 4. 1920 FORMAL LIVING ROOM & MONUMENTAL LIMESTONE TUDOR-ARCH INGLENOOK FIREPLACE! (nrhp_photo_04!)
    # =========================================================================
    # Floor-to-ceiling Dressed Indiana Limestone Inglenook Fireplace on North wall (aligned w/ 15.25 m North Chimney!)
    mb_f1.add_box_uv(-0.35, 2.35, 17.35, 18.50, z0 + 0.010, z0 + 0.16, "limestone_trim")      # Raised limestone hearth
    mb_f1.add_box_uv(-0.15, 0.50, 17.55, 18.50, z0 + 0.168, zc - 0.012, "limestone_ashlar")   # Left jamb
    mb_f1.add_box_uv(1.50, 2.15, 17.55, 18.50, z0 + 0.168, zc - 0.012, "limestone_ashlar")    # Right jamb
    mb_f1.add_box_uv(0.508, 1.492, 17.55, 18.50, z0 + 1.32, zc - 0.012, "limestone_ashlar")   # Overmantel chimney breast
    mb_f1.add_box_uv(0.508, 1.492, 18.28, 18.50, z0 + 0.168, z0 + 1.31, "charcoal_metal")     # Soot firebox back
    # Pointed Tudor-arch limestone haunches + glowing embers + crossed firewood logs!
    mb_f1.add_prism_uz([(0.51, z0 + 1.05), (0.51, z0 + 1.312), (0.98, z0 + 1.312)], 17.56, 17.78, "limestone_trim")
    mb_f1.add_prism_uz([(1.49, z0 + 1.05), (1.02, z0 + 1.312), (1.49, z0 + 1.312)], 17.56, 17.78, "limestone_trim")
    mb_f1.add_box_uv(0.68, 1.32, 17.85, 18.20, z0 + 0.178, z0 + 0.235, "fire_glow")
    mb_f1.add_box_rot_uv(1.00, 18.02, z0 + 0.245, z0 + 0.325, 0.48, 0.10, 18.0, "bark_brown")
    mb_f1.add_box_rot_uv(1.00, 18.02, z0 + 0.335, z0 + 0.405, 0.44, 0.09, -22.0, "bark_brown")
    # Carved Dark-Bronze ATO Motto Plaque mounted above Tudor arch (literally photographed in nrhp_photo_04!)
    mb_f1.add_box_uv(0.55, 1.45, 17.48, 17.54, z0 + 1.62, z0 + 2.52, "walnut_dark")
    mb_f1.add_sign_quad_uv(1.00, 17.468, z0 + 2.07, 0.80, 0.80, "-v", "tex_fireplace_motto")
    # Flanking Full-Height Paneled Dark-Oak Inglenook Columns (nrhp_photo_04!)
    for cu in (-0.30, 2.30):
        mb_f1.add_box_uv(cu - 0.14, cu + 0.14, 17.36, 17.64, z0 + 0.168, zc - 0.012, "walnut_dark")
    # Azure/Burgundy/Gold Persian Rug + Tufted Cognac Leather Sofas, Wingbacks & Walnut Coffee Table facing Inglenook!
    mb_f1.add_box_uv(-2.80, 4.40, 11.40, 16.80, z0 + 0.010, z0 + 0.020, "tex_persian_rug", stretch_uv=True)
    add_sofa_uv(mb_f1, 1.00, 13.00, z0 + 0.016, length=2.45, yaw_deg=90.0, mat="leather_cognac")
    add_sofa_uv(mb_f1, -1.65, 15.10, z0 + 0.016, length=2.15, yaw_deg=0.0, mat="leather_cognac")
    add_armchair_uv(mb_f1, 3.35, 15.10, z0 + 0.016, yaw_deg=180.0, mat="leather_dark")
    add_armchair_uv(mb_f1, 3.35, 13.40, z0 + 0.016, yaw_deg=155.0, mat="leather_dark")
    mb_f1.add_box_uv(0.30, 1.70, 14.60, 15.65, z0 + 0.44, z0 + 0.48, "walnut_dark")
    for lu in (0.40, 1.60):
        for lv in (14.70, 15.55):
            mb_f1.add_box_uv(lu - 0.028, lu + 0.028, lv - 0.028, lv + 0.028, z0 + 0.026, z0 + 0.432, "walnut_dark")
    mb_f1.add_box_uv(0.55, 0.92, 14.90, 15.22, z0 + 0.488, z0 + 0.525, "ato_azure")
    mb_f1.add_cyl_uv(1.32, 15.20, z0 + 0.488, z0 + 0.60, 0.042, 0.042, "porcelain_white", segs=16)
    # West Parlor Seating Group + Stocked Bookcase & Framed Living Room Artwork!
    mb_f1.add_box_uv(-8.40, -3.80, 6.20, 11.40, z0 + 0.010, z0 + 0.020, "tex_persian_rug", stretch_uv=True)
    add_sofa_uv(mb_f1, -6.10, 7.60, z0 + 0.016, length=2.20, yaw_deg=90.0, mat="leather_dark")
    add_armchair_uv(mb_f1, -7.85, 9.60, z0 + 0.016, yaw_deg=-25.0, mat="leather_cognac")
    add_armchair_uv(mb_f1, -4.45, 9.60, z0 + 0.016, yaw_deg=205.0, mat="leather_cognac")
    add_bookcase_uv(mb_f1, 4.96, 8.20, z0, width=2.20, depth=0.36, height=2.20, face_dir="-u", seed=1041)
    # Framed Purdue Bell Tower Print on East Living Room wall north of Kitchen doorway (u = 5.38, v = 13.6..15.0)
    mb_f1.add_box_uv(5.36, 5.41, 13.70, 14.90, z0 + 1.25, z0 + 2.35, "walnut_dark")
    mb_f1.add_sign_quad_uv(5.348, 14.30, z0 + 1.80, 1.04, 0.96, "-u", "tex_art_purdue")
    # Twin Warm Brass Wall Sconces mounted on the front face of the dark-oak Inglenook Columns (100% clear of North windows!)
    for su in (-0.30, 2.30):
        mb_f1.add_box_uv(su - 0.055, su + 0.055, 17.31, 17.35, z0 + 1.82, z0 + 2.12, "brass_metal")
        mb_f1.add_cyl_uv(su, 17.25, z0 + 1.94, z0 + 2.18, 0.045, 0.045, "lamp_shade", segs=12)
    add_ceiling_drum_uv(mb_c1, 1.00, 12.50, zc, r=0.28)
    add_ceiling_drum_uv(mb_c1, -6.10, 8.50, zc, r=0.28)

    # =========================================================================
    # 5. BILLIARDS LOUNGE, FORMAL CHAPTER DINING HALL & 1940s COMMERCIAL KITCHEN!
    # =========================================================================
    add_billiards_table_uv(mb_f1, 1.15, -0.75, z0, zc)
    # Walnut Wall-Mounted Billiard Cue Rack w/ 5 Tapered Oak Cues on West Billiards divider (u = -2.30, v = -3.4..-2.5!)
    mb_f1.add_box_uv(-2.31, -2.26, -3.45, -2.55, z0 + 0.62, z0 + 0.68, "walnut_dark")
    mb_f1.add_box_uv(-2.31, -2.26, -3.45, -2.55, z0 + 1.88, z0 + 1.94, "walnut_dark")
    mb_f1.add_box_uv(-2.31, -2.28, -3.41, -2.59, z0 + 0.69, z0 + 1.87, "walnut_dark")
    for k in range(5):
        cv = -3.32 + k * 0.16
        mb_f1.add_cyl_uv(-2.23, cv, z0 + 0.69, z0 + 1.48, 0.015, 0.011, "walnut_dark", segs=10)
        mb_f1.add_cyl_uv(-2.23, cv, z0 + 1.488, z0 + 2.12, 0.011, 0.007, "oak_warm", segs=10)
    add_bookcase_uv(mb_f1, -1.10, -4.40, z0, width=1.40, depth=0.36, height=2.05, face_dir="+v", seed=1042)
    add_ceiling_drum_uv(mb_c1, 1.15, -2.80, zc, r=0.26)

    # Formal Chapter Dining Hall (u ∈ [-7.85, +4.22], v ∈ [-13.60, -4.90]): 3 Walnut Banquet Tables + 24 Chairs!
    for tv in (-11.60, -7.20):
        mb_f1.add_box_uv(-5.60, 1.60, tv - 0.64, tv + 0.64, z0 + 0.72, z0 + 0.768, "walnut_dark")
        for lu in (-4.80, -2.00, 0.80):
            mb_f1.add_box_uv(lu - 0.09, lu + 0.09, tv - 0.46, tv + 0.46, z0 + 0.010, z0 + 0.712, "walnut_dark")
        for cu in (-4.80, -3.40, -2.00, -0.60, 0.80):
            add_chair_uv(mb_f1, cu, tv - 0.94, z0, yaw_deg=90.0)
            add_chair_uv(mb_f1, cu, tv + 0.94, z0, yaw_deg=-90.0)
            mb_f1.add_cyl_uv(cu, tv - 0.36, z0 + 0.776, z0 + 0.794, 0.12, 0.12, "porcelain_white", segs=16)
            mb_f1.add_cyl_uv(cu, tv + 0.36, z0 + 0.776, z0 + 0.794, 0.12, 0.12, "porcelain_white", segs=16)
        add_ceiling_drum_uv(mb_c1, -2.00, tv, zc, r=0.30)
    # Framed Gamma Omicron Composite Board on North Dining wall
    mb_f1.add_box_uv(-2.60, -0.40, -5.00, -4.94, z0 + 1.15, z0 + 2.40, "walnut_dark")
    mb_f1.add_sign_quad_uv(-1.50, -5.012, z0 + 1.775, 2.04, 1.12, "-v", "tex_composite")

    # 1940s Commercial Chapter Kitchen (u ∈ [+5.64, +11.54], v ∈ [+10.20, +17.24]): Range, Hood, Dressed Prep Island, Hollow Sink & Cooler!
    mb_f1.add_box_uv(5.65, 6.48, 13.85, 16.05, z0 + 0.010, z0 + 0.89, "stainless_satin")
    for ov0, ov1 in ((13.95, 14.90), (15.00, 15.95)):
        mb_f1.add_box_uv(6.49, 6.52, ov0, ov1, z0 + 0.14, z0 + 0.72, "stainless_brushed")
        mb_f1.add_box_uv(6.54, 6.57, ov0 + 0.08, ov1 - 0.08, z0 + 0.62, z0 + 0.66, "chrome_metal")
    for k in range(6):
        kv = 14.05 + k * 0.36
        mb_f1.add_cyl_uv(6.50, kv, z0 + 0.78, z0 + 0.82, 0.025, 0.025, "charcoal_metal", segs=12)
        mb_f1.add_box_uv(5.73, 6.40, kv - 0.14, kv + 0.14, z0 + 0.898, z0 + 0.935, "charcoal_metal")
    mb_f1.add_box_uv(5.65, 6.65, 13.75, 16.15, z0 + 1.98, z0 + 2.48, "stainless_brushed")
    mb_f1.add_box_uv(5.85, 6.45, 14.50, 15.40, z0 + 2.488, zc - 0.012, "stainless_satin")
    # Dressed Central Stainless Chef Prep Island (u = 7.90..10.00, v = 13.20..14.30)
    mb_f1.add_box_uv(7.90, 10.00, 13.20, 14.30, z0 + 0.86, z0 + 0.91, "stainless_brushed")
    for lu in (8.00, 9.90):
        for lv in (13.30, 14.20):
            mb_f1.add_cyl_uv(lu, lv, z0 + 0.010, z0 + 0.852, 0.032, 0.032, "stainless_satin", segs=12)
    mb_f1.add_box_uv(8.02, 9.88, 13.32, 14.18, z0 + 0.24, z0 + 0.28, "stainless_satin")
    mb_f1.add_box_uv(8.12, 8.78, 13.42, 13.92, z0 + 0.918, z0 + 0.962, "oak_warm")
    mb_f1.add_box_uv(8.26, 8.58, 13.66, 13.71, z0 + 0.970, z0 + 0.980, "chrome_metal")
    mb_f1.add_box_uv(8.59, 8.71, 13.67, 13.70, z0 + 0.970, z0 + 0.988, "charcoal_metal")
    mb_f1.add_cyl_uv(9.35, 13.76, z0 + 0.918, z0 + 1.24, 0.19, 0.19, "stainless_brushed", segs=22)
    mb_f1.add_cyl_uv(9.35, 13.76, z0 + 1.248, z0 + 1.275, 0.20, 0.18, "stainless_satin", segs=22)
    mb_f1.add_box_uv(9.31, 9.39, 13.74, 13.78, z0 + 1.283, z0 + 1.315, "chrome_metal")
    mb_f1.add_cyl_uv(8.92, 14.06, z0 + 0.918, z0 + 1.05, 0.09, 0.145, "stainless_brushed", segs=18)
    for pu in (8.35, 8.75, 9.15):
        mb_f1.add_cyl_uv(pu, 13.75, z0 + 0.288, z0 + 0.44, 0.14, 0.14, "porcelain_white", segs=18)
    # North Kitchen Counter w/ TRUE 5-WALL HOLLOW STAINLESS SINK & CLOSED APRON FRONT (v = 16.54..17.22, u = 7.00..10.20)
    mb_f1.add_box_uv(7.00, 8.28, 16.54, 17.22, z0 + 0.010, z0 + 0.88, "stainless_satin")
    mb_f1.add_box_uv(9.02, 10.20, 16.54, 17.22, z0 + 0.010, z0 + 0.88, "stainless_satin")
    mb_f1.add_box_uv(8.288, 9.012, 16.54, 17.22, z0 + 0.010, z0 + 0.64, "stainless_satin")
    mb_f1.add_box_uv(8.288, 9.012, 16.54, 16.60, z0 + 0.648, z0 + 0.88, "stainless_satin")
    mb_f1.add_box_uv(7.00, 8.28, 16.52, 17.22, z0 + 0.888, z0 + 0.93, "stainless_brushed")
    mb_f1.add_box_uv(9.02, 10.20, 16.52, 17.22, z0 + 0.888, z0 + 0.93, "stainless_brushed")
    mb_f1.add_box_uv(8.288, 9.012, 16.52, 16.64, z0 + 0.888, z0 + 0.93, "stainless_brushed")
    mb_f1.add_box_uv(8.288, 9.012, 17.08, 17.22, z0 + 0.888, z0 + 0.93, "stainless_brushed")
    mb_f1.add_box_uv(8.290, 9.010, 16.65, 17.07, z0 + 0.65, z0 + 0.68, "stainless_satin")
    mb_f1.add_box_uv(8.290, 8.314, 16.678, 17.042, z0 + 0.688, z0 + 0.922, "stainless_satin")
    mb_f1.add_box_uv(8.986, 9.010, 16.678, 17.042, z0 + 0.688, z0 + 0.922, "stainless_satin")
    mb_f1.add_box_uv(8.290, 9.010, 16.65, 16.674, z0 + 0.688, z0 + 0.922, "stainless_satin")
    mb_f1.add_box_uv(8.290, 9.010, 17.046, 17.07, z0 + 0.688, z0 + 0.922, "stainless_satin")
    mb_f1.add_cyl_uv(8.65, 16.86, z0 + 0.688, z0 + 0.696, 0.036, 0.036, "charcoal_metal", segs=16)
    mb_f1.add_cyl_uv(8.65, 17.15, z0 + 0.938, z0 + 1.28, 0.018, 0.015, "chrome_metal", segs=14)
    mb_f1.add_box_uv(8.636, 8.664, 16.94, 17.135, z0 + 1.255, z0 + 1.28, "chrome_metal")
    # Commercial Double-Door Stainless Cooler (u = 10.42..11.48, v = 15.65..17.15)
    mb_f1.add_box_uv(10.44, 11.48, 15.65, 17.15, z0 + 0.010, z0 + 2.08, "stainless_satin")
    mb_f1.add_box_uv(10.39, 10.43, 15.69, 16.38, z0 + 0.14, z0 + 2.02, "stainless_brushed")
    mb_f1.add_box_uv(10.39, 10.43, 16.42, 17.11, z0 + 0.14, z0 + 2.02, "stainless_brushed")
    mb_f1.add_box_uv(10.34, 10.38, 16.31, 16.34, z0 + 0.90, z0 + 1.56, "charcoal_metal")
    mb_f1.add_box_uv(10.34, 10.38, 16.46, 16.49, z0 + 0.90, z0 + 1.56, "charcoal_metal")
    add_ceiling_drum_uv(mb_c1, 8.65, 13.75, zc, r=0.26)

    # =========================================================================
    # 6. SW CHAPTER STUDY LIBRARY, 1F 4-WALL ADA RESTROOM & SE ALUMNI PARLOR!
    # =========================================================================
    mb_f1.add_box_uv(-7.35, -2.25, -17.85, -14.30, z0 + 0.010, z0 + 0.020, "tex_persian_rug", stretch_uv=True)
    mb_f1.add_box_uv(-6.40, -3.20, -16.70, -15.40, z0 + 0.72, z0 + 0.768, "walnut_dark")
    for lu in (-5.90, -3.70):
        mb_f1.add_box_uv(lu - 0.10, lu + 0.10, -16.45, -15.65, z0 + 0.026, z0 + 0.712, "walnut_dark")
    for cu in (-5.80, -4.80, -3.80):
        add_chair_uv(mb_f1, cu, -17.02, z0 + 0.016, yaw_deg=90.0)
        add_chair_uv(mb_f1, cu, -15.08, z0 + 0.016, yaw_deg=-90.0)
    for lu in (-5.45, -4.15):
        mb_f1.add_cyl_uv(lu, -16.05, z0 + 0.776, z0 + 0.80, 0.075, 0.075, "brass_metal", segs=16)
        mb_f1.add_cyl_uv(lu, -16.05, z0 + 0.808, z0 + 1.06, 0.014, 0.014, "brass_metal", segs=10)
        mb_f1.add_box_uv(lu - 0.13, lu + 0.13, -16.13, -15.97, z0 + 1.068, z0 + 1.15, "felt_green")
    add_open_laptop_uv(mb_f1, -5.95, -16.32, z0 + 0.768, yaw_deg=-90.0)
    add_open_laptop_uv(mb_f1, -3.65, -15.78, z0 + 0.768, yaw_deg=90.0)
    mb_f1.add_box_uv(-5.05, -4.72, -16.25, -16.00, z0 + 0.776, z0 + 0.815, "book_burgundy")
    mb_f1.add_box_uv(-5.02, -4.75, -16.23, -16.02, z0 + 0.823, z0 + 0.858, "book_navy")
    add_bookcase_uv(mb_f1, -1.94, -16.10, z0, width=2.20, depth=0.36, height=2.25, face_dir="-u", seed=1043)
    mb_f1.add_box_uv(-1.74, -1.69, -14.78, -13.92, z0 + 1.18, z0 + 2.18, "walnut_dark")
    mb_f1.add_sign_quad_uv(-1.752, -14.35, z0 + 1.68, 0.76, 0.88, "-u", "tex_art_purdue")
    add_ceiling_drum_uv(mb_c1, -4.80, -16.05, zc, r=0.28)

    # 1F 4-Wall ADA Guest Restroom (u ∈ [-1.48, +1.38], v ∈ [-18.38, -13.78])
    add_ada_restroom_uv(mb_f1, -1.48, 1.38, -18.38, -13.78, z0)
    add_ceiling_drum_uv(mb_c1, -0.05, -16.08, zc, r=0.20)
    # SE Alumni Parlor (u ∈ [+1.60, +4.22], v ∈ [-18.38, -13.78])
    add_sofa_uv(mb_f1, 2.90, -17.40, z0 + 0.016, length=1.85, yaw_deg=90.0, mat="leather_cognac")
    add_bookcase_uv(mb_f1, 1.88, -16.10, z0, width=1.80, depth=0.36, height=2.10, face_dir="+u", seed=1044)
    add_ceiling_drum_uv(mb_c1, 2.90, -16.08, zc, r=0.22)
