"""Floor 1 Grand Social & Dining Interior for Rank 86: Sigma Pi (Foyer, Great Hall Fireplace/Billiards, Dining Hall, Solarium, Kitchen, Library & ADA Restroom)."""
from __future__ import annotations

from sp_core import (
    MeshBuilder,
    add_baseboard_strip_uv,
    add_ceiling_drum_uv,
    add_partition_with_doors_uv,
)
from sp_furniture import (
    add_ada_restroom_uv,
    add_armchair_uv,
    add_billiards_table_uv,
    add_bookcase_uv,
    add_chair_uv,
    add_open_laptop_uv,
    add_sofa_uv,
)


def build_interior_f1(mb_f1: MeshBuilder, mb_c1: MeshBuilder) -> None:
    """Build complete Floor 1 interior (Z = 1.20..3.98 m, strictly inside FID 776 exterior shell!)."""
    z0 = 1.20
    zc = 3.98

    # =========================================================================
    # 1. FLOOR 1 SLABS & SEPARATE CEILING OBJECT (for crisp dollhouse cutaways!)
    # =========================================================================
    mb_f1.add_box_uv(-9.42, 0.84, -7.45, -0.52, z0 - 0.014, z0, "herringbone")   # Grand Entry Foyer
    mb_f1.add_box_uv(-9.42, 0.84, -0.50, 10.76, z0 - 0.014, z0, "oak_floor")     # Great Hall South
    mb_f1.add_box_uv(-7.04, 0.84, 10.78, 13.54, z0 - 0.014, z0, "oak_floor")     # Great Hall North (inside NW porch recess!)
    mb_f1.add_box_uv(-9.42, -1.56, -16.26, -7.47, z0 - 0.014, z0, "oak_floor")   # SW Library / Study Parlor
    mb_f1.add_box_uv(-1.54, 0.84, -10.10, -7.47, z0 - 0.014, z0, "subway_tile")  # 1F ADA Restroom floor
    mb_f1.add_box_uv(0.86, 9.48, -10.10, 4.02, z0 - 0.014, z0, "oak_floor")      # East Formal Dining Hall
    mb_f1.add_box_uv(2.74, 9.48, -12.58, -10.12, z0 - 0.014, z0, "oak_floor")    # SE Dining Extension
    mb_f1.add_box_uv(-1.28, 2.70, -12.58, -10.12, z0 - 0.014, z0, "herringbone") # SE Glass Solarium
    mb_f1.add_box_uv(1.15, 7.08, 4.30, 8.98, z0 - 0.014, z0, "subway_tile")      # NE Commercial Kitchen (sealed to West wall!)

    # Separate Floor 1 Ceilings + Coffered Dark-Oak Beams (in mb_c1 so cutaways hide ceilings cleanly!)
    mb_c1.add_box_uv(-9.40, 0.82, -7.45, 10.74, zc, zc + 0.09, "ceiling_white")
    mb_c1.add_box_uv(-7.02, 0.82, 10.76, 13.52, zc, zc + 0.09, "ceiling_white")
    mb_c1.add_box_uv(-9.40, -1.61, -16.24, -7.47, zc, zc + 0.09, "ceiling_white")
    mb_c1.add_box_uv(-1.54, 0.82, -10.08, -7.47, zc, zc + 0.09, "ceiling_white")
    mb_c1.add_box_uv(0.86, 9.46, -12.56, 4.00, zc, zc + 0.09, "ceiling_white")
    mb_c1.add_box_uv(1.15, 7.08, 4.30, 8.98, zc, zc + 0.09, "ceiling_white")
    # Coffered dark-oak beams across Great Hall & Formal Dining Hall (10.50 beam stops cleanly West of stone chimney!)
    for bv in (1.50, 4.50, 7.50):
        mb_c1.add_box_uv(-9.38, 0.80, bv - 0.09, bv + 0.09, zc - 0.14, zc - 0.012, "walnut_dark")
    mb_c1.add_box_uv(-9.38, -0.04, 10.41, 10.59, zc - 0.14, zc - 0.012, "walnut_dark")
    for bv in (-8.0, -4.0, 0.0):
        mb_c1.add_box_uv(0.90, 9.44, bv - 0.09, bv + 0.09, zc - 0.14, zc - 0.012, "walnut_dark")

    # =========================================================================
    # 2. PIER-ALIGNED INTERIOR PARTITIONS (0 window hits, 0 sealed rooms!)
    # =========================================================================
    # Foyer <-> Great Hall arched cased opening (v = -0.50)
    add_partition_with_doors_uv(mb_f1, "v", -0.50, -9.40, 0.82, z0, zc, [(-6.40, -3.20, 2.55)], "plaster_warm")
    # Foyer <-> SW Library & 1F ADA Restroom (v = -7.45, manual baseboards so Restroom tile liner stays 0 SAT!)
    add_partition_with_doors_uv(mb_f1, "v", -7.45, -9.40, 0.82, z0, zc, [(-6.20, -4.60, 2.52), (-0.85, 0.25, 2.42)], "plaster_warm", add_baseboard=False)
    add_baseboard_strip_uv(mb_f1, "v", -7.38, +1, -9.35, 0.76, z0, skips=[(-6.22, -4.58), (-0.87, 0.27)])
    add_baseboard_strip_uv(mb_f1, "v", -7.52, -1, -9.35, -1.66, z0, skips=[(-6.22, -4.58)])
    # SW Library <-> 1F ADA Restroom divider (u = -1.55)
    add_partition_with_doors_uv(mb_f1, "u", -1.55, -10.10, -7.53, z0, zc, [], "plaster_warm", add_baseboard=False)
    add_baseboard_strip_uv(mb_f1, "u", -1.62, -1, -10.05, -7.58, z0)
    # Main West Block <-> East Formal Dining Hall spine wall (extended cleanly to v=+4.32 sealing NE Great Hall corner!)
    add_partition_with_doors_uv(mb_f1, "u", 0.92, -10.10, 4.32, z0, zc, [(-6.00, -3.60, 2.55), (1.80, 2.95, 2.45)], "plaster_warm", add_baseboard=False)
    add_baseboard_strip_uv(mb_f1, "u", 0.85, -1, -7.34, 4.26, z0, skips=[(-6.02, -3.58), (1.78, 2.97)])
    add_baseboard_strip_uv(mb_f1, "u", 0.99, +1, -10.04, 4.02, z0, skips=[(-6.02, -3.58), (1.78, 2.97)])
    # East Dining Hall <-> NE Commercial Kitchen partition (v = +4.16, double swing service door u = +2.8..+4.2!)
    add_partition_with_doors_uv(mb_f1, "v", 4.16, 1.00, 7.20, z0, zc, [(2.80, 4.20, 2.45)], "plaster_warm", add_baseboard=False)
    add_baseboard_strip_uv(mb_f1, "v", 4.09, -1, 1.06, 7.12, z0, skips=[(2.78, 4.22)])
    # 4-Wall White Subway-Tile Liner on Kitchen West, South & NW corner (100% covers ALL raw brick in 15_int!)
    mb_f1.add_box_uv(1.105, 1.145, 4.332, 8.985, z0 + 0.005, zc - 0.005, "subway_tile")
    mb_f1.add_box_uv(1.155, 1.372, 8.990, 9.094, z0 + 0.005, zc - 0.005, "subway_tile")
    mb_f1.add_box_uv(1.105, 2.78, 4.294, 4.324, z0 + 0.005, zc - 0.005, "subway_tile")
    mb_f1.add_box_uv(4.22, 7.08, 4.294, 4.324, z0 + 0.005, zc - 0.005, "subway_tile")
    mb_f1.add_box_uv(2.80, 4.20, 4.294, 4.324, z0 + 2.46, zc - 0.005, "subway_tile")
    # Commercial stainless cove baseboards along Kitchen West & South walls sealing all perimeter seams!
    add_baseboard_strip_uv(mb_f1, "u", 1.145, +1, 4.36, 8.94, z0, skips=[(5.42, 7.68)], mat="stainless_satin", height=0.095, thick=0.014)
    add_baseboard_strip_uv(mb_f1, "v", 4.324, +1, 1.18, 7.04, z0, skips=[(2.78, 4.22)], mat="stainless_satin", height=0.095, thick=0.014)
    # 4-Wall Subway Tile Liner inside 1F ADA Restroom + full 4-wall ceramic cove baseboard & corner seal (ZERO floor slits in 17_int!)
    zt0, zt1 = z0 + 0.005, zc - 0.005
    mb_f1.add_box_uv(-1.468, -1.442, -10.068, -7.54, zt0, zt1, "subway_tile")
    mb_f1.add_box_uv(0.815, 0.842, -10.068, -7.54, zt0, zt1, "subway_tile")
    mb_f1.add_box_uv(-1.434, 0.808, -10.068, -10.042, zt0, zt1, "subway_tile")
    mb_f1.add_box_uv(-1.434, -0.86, -7.568, -7.542, zt0, zt1, "subway_tile")
    mb_f1.add_box_uv(0.26, 0.808, -7.568, -7.542, zt0, zt1, "subway_tile")
    mb_f1.add_box_uv(-0.85, 0.25, -7.568, -7.542, z0 + 2.43, zt1, "subway_tile")
    # Ceramic cove baseboards & SE vertical corner seal inside 1F ADA Restroom (strictly clear of vanity & toilet -> 0 SAT!)
    add_baseboard_strip_uv(mb_f1, "u", 0.815, -1, -10.02, -7.60, z0, skips=[(-8.98, -8.56)], mat="porcelain_white", height=0.10, thick=0.014)
    add_baseboard_strip_uv(mb_f1, "u", -1.442, +1, -10.02, -7.60, z0, skips=[(-8.92, -8.44)], mat="porcelain_white", height=0.10, thick=0.014)
    add_baseboard_strip_uv(mb_f1, "v", -10.042, +1, -1.41, 0.78, z0, skips=[(-0.74, 0.48)], mat="porcelain_white", height=0.10, thick=0.014)
    mb_f1.add_box_uv(0.790, 0.806, -10.034, -10.018, z0 + 0.114, zt1, "porcelain_white")

    # Continuous Perimeter Walnut Baseboards on exterior interior walls (1F Foyer, Great Hall, Dining Hall & Library — cleanly skipping partitions!)
    add_baseboard_strip_uv(mb_f1, "u", -9.425, +1, -16.20, 10.72, z0, skips=[(-7.58, -7.32), (-6.50, -4.90), (-0.63, -0.37), (5.35, 6.45)])
    add_baseboard_strip_uv(mb_f1, "u", -7.04, +1, 10.82, 13.48, z0)
    add_baseboard_strip_uv(mb_f1, "v", 13.54, -1, -6.98, 0.78, z0)
    add_baseboard_strip_uv(mb_f1, "u", 0.833, -1, 4.38, 13.48, z0, skips=[(9.25, 11.75)])
    add_baseboard_strip_uv(mb_f1, "v", -16.278, +1, -9.36, -1.62, z0)
    add_baseboard_strip_uv(mb_f1, "u", 9.492, -1, -12.52, 3.98, z0)
    add_baseboard_strip_uv(mb_f1, "v", -12.586, +1, 2.78, 9.44, z0)

    # Continuous Walnut Crown Molding along Foyer & Great Hall partitions (12 mm clear of partition faces -> 0 SAT!)
    for u0, u1, v0, v1 in ((-9.38, 0.80, -0.614, -0.584), (-9.38, 0.80, -7.366, -7.336), (-9.38, 0.80, -0.416, -0.386)):
        mb_f1.add_box_uv(u0, u1, v0, v1, zc - 0.09, zc - 0.012, "walnut_dark")

    # =========================================================================
    # 3. GRAND ENTRY FOYER, HERITAGE WALL, TROPHY CASE & TUDOR OAK STAIRCASE!
    # =========================================================================
    # Hero Purple & Gold Sigma Pi Heritage Wall on East Foyer spine wall (facing main front door!)
    mb_f1.add_box_uv(0.76, 0.83, -3.35, -0.85, z0 + 1.15, z0 + 2.38, "walnut_dark")
    mb_f1.add_sign_quad_uv(0.748, -2.10, z0 + 1.765, 2.34, 1.08, "-u", "tex_heritage_wall")
    # Articulated Walnut & Brass Trophy Display Case along North Foyer wall (Shaker base doors, brass pulls & side stiles!)
    mb_f1.add_box_uv(-2.85, -0.65, -0.98, -0.60, z0 + 0.010, z0 + 0.72, "walnut_dark")
    for tu0, tu1 in ((-2.78, -2.14), (-2.08, -1.42), (-1.36, -0.72)):
        mb_f1.add_box_uv(tu0, tu1, -1.005, -0.990, z0 + 0.10, z0 + 0.64, "oak_warm")
        mb_f1.add_box_uv(0.5 * (tu0 + tu1) - 0.015, 0.5 * (tu0 + tu1) + 0.015, -1.022, -1.010, z0 + 0.48, z0 + 0.58, "brass_metal")
    mb_f1.add_box_uv(-2.85, -0.65, -0.68, -0.60, z0 + 0.728, z0 + 2.15, "walnut_dark")
    mb_f1.add_box_uv(-2.85, -2.80, -0.98, -0.69, z0 + 0.728, z0 + 2.15, "walnut_dark")
    mb_f1.add_box_uv(-0.70, -0.65, -0.98, -0.69, z0 + 0.728, z0 + 2.15, "walnut_dark")
    for sz in (1.18, 1.66, 2.15):
        mb_f1.add_box_uv(-2.79, -0.71, -0.96, -0.69, z0 + sz, z0 + sz + 0.032, "walnut_dark")
    # Sculpted varied stepped-plinth chapter trophies on Shelves 1 & 2 + framed memorabilia & championship cup on Top Shelf (11_int!)
    for idx, (tu, h_cup, mat_c) in enumerate(((-2.45, 0.22, "sigma_gold"), (-1.95, 0.28, "brass_metal"), (-1.45, 0.24, "sigma_gold"), (-1.00, 0.20, "brass_metal"))):
        # Shelf 1 (z0 + 0.72): walnut plinth -> slim brass stem -> flared gold cup!
        mb_f1.add_box_uv(tu - 0.075, tu + 0.075, -0.89, -0.75, z0 + 0.728, z0 + 0.79, "walnut_dark")
        mb_f1.add_cyl_uv(tu, -0.82, z0 + 0.798, z0 + 0.88, 0.022, 0.016, "brass_metal", segs=12)
        mb_f1.add_cyl_uv(tu, -0.82, z0 + 0.888, z0 + 0.888 + h_cup, 0.032, 0.082, mat_c, segs=16)
        # Shelf 2 (z0 + 1.212): stepped walnut plinth -> column -> globe/bowl trophy
        mb_f1.add_box_uv(tu - 0.068, tu + 0.068, -0.88, -0.76, z0 + 1.220, z0 + 1.275, "walnut_dark")
        mb_f1.add_cyl_uv(tu, -0.82, z0 + 1.283, z0 + 1.38 + (idx % 2) * 0.04, 0.026, 0.048, "brass_metal" if idx % 2 else "sigma_gold", segs=14)
        mb_f1.add_sphere_uv(tu, -0.82, z0 + 1.43 + (idx % 2) * 0.04, 0.042, "sigma_gold", segs=12, rings=8)
    # Top Shelf (z0 + 1.70..2.14): Grand central championship cup flanked by 2 framed Sigma Pi / Purdue memorabilia plaques!
    mb_f1.add_box_uv(-1.86, -1.64, -0.90, -0.74, z0 + 1.700, z0 + 1.78, "walnut_dark")
    mb_f1.add_cyl_uv(-1.75, -0.82, z0 + 1.788, z0 + 1.88, 0.028, 0.020, "brass_metal", segs=14)
    mb_f1.add_cyl_uv(-1.75, -0.82, z0 + 1.888, z0 + 2.09, 0.045, 0.105, "sigma_gold", segs=18)
    mb_f1.add_box_uv(-2.62, -2.14, -0.78, -0.72, z0 + 1.700, z0 + 2.11, "walnut_dark")
    mb_f1.add_sign_quad_uv(-2.38, -0.792, z0 + 1.905, 0.40, 0.34, "-v", "tex_crest_shield")
    mb_f1.add_box_uv(-1.36, -0.88, -0.78, -0.72, z0 + 1.700, z0 + 2.11, "walnut_dark")
    mb_f1.add_sign_quad_uv(-1.12, -0.792, z0 + 1.905, 0.40, 0.34, "-v", "tex_art_purdue")
    # Framed Eta Chapter Composite Photo Board on South Foyer wall
    mb_f1.add_box_uv(-3.80, -1.90, -7.36, -7.30, z0 + 1.12, z0 + 2.38, "walnut_dark")
    mb_f1.add_sign_quad_uv(-2.85, -7.288, z0 + 1.75, 1.74, 1.12, "+v", "tex_composite")
    # Connected Dark-Oak Tudor Staircase rising from Foyer to 2F (u = -8.6..-7.2, v = -5.6..-1.8 -> 12 solid treads + twin stringers + handrails!)
    for st in range(12):
        sv0 = -4.90 + st * 0.28
        sz1 = z0 + (st + 1) * 0.24
        mb_f1.add_box_uv(-8.45, -7.15, sv0, sv0 + 0.268, z0 + 0.010, sz1, "oak_warm")
    # Twin sloped oak side stringers & handrails cleanly grounded on bottom & top newel posts!
    for su in (-8.52, -7.08):
        mb_f1.add_box_uv(su - 0.055, su + 0.055, -5.04, -4.92, z0 + 0.010, z0 + 1.06, "walnut_dark")
        mb_f1.add_box_uv(su - 0.055, su + 0.055, -1.54, -1.42, z0 + 2.40, zc - 0.02, "walnut_dark")
        mb_f1.add_prism_vz([(-4.91, z0 + 0.96), (-1.55, zc - 0.14), (-1.55, zc - 0.04), (-4.91, z0 + 1.06)], su - 0.04, su + 0.04, "walnut_dark")
        for bk in range(10):
            bv = -4.72 + bk * 0.31
            bz0 = z0 + 0.28 + bk * 0.24
            mb_f1.add_box_uv(su - 0.018, su + 0.018, bv - 0.018, bv + 0.018, bz0, bz0 + 0.72, "walnut_dark")
    add_ceiling_drum_uv(mb_c1, -4.80, -4.20, zc, r=0.28)
    add_ceiling_drum_uv(mb_c1, -2.00, -4.20, zc, r=0.26)

    # =========================================================================
    # 4. GREAT HALL: BATTERED FIELDSTONE FIREPLACE LOUNGE & BILLIARDS ROOM!
    # =========================================================================
    # Battered Fieldstone Interior Fireplace Hearth (u = +0.18..+0.82, v = +9.45..+11.55 — aligned 1:1 with exterior chimney!)
    mb_f1.add_box_uv(0.02, 0.82, 9.30, 11.70, z0 + 0.010, z0 + 0.14, "limestone_cap")  # Raised stone hearth
    mb_f1.add_box_uv(0.16, 0.82, 9.45, 10.05, z0 + 0.148, zc - 0.012, "fieldstone")
    mb_f1.add_box_uv(0.16, 0.82, 10.95, 11.55, z0 + 0.148, zc - 0.012, "fieldstone")
    mb_f1.add_box_uv(0.16, 0.82, 10.06, 10.94, z0 + 1.25, zc - 0.012, "fieldstone")
    mb_f1.add_box_uv(0.68, 0.82, 10.06, 10.94, z0 + 0.148, z0 + 1.24, "charcoal_metal")  # Firebox back
    # Realistic glowing embers + crossed dark-bark firewood logs on iron grate!
    mb_f1.add_box_uv(0.36, 0.64, 10.22, 10.78, z0 + 0.158, z0 + 0.215, "fire_glow")
    mb_f1.add_box_rot_uv(0.49, 10.50, z0 + 0.225, z0 + 0.305, 0.10, 0.48, 18.0, "bark_brown")
    mb_f1.add_box_rot_uv(0.49, 10.50, z0 + 0.315, z0 + 0.385, 0.09, 0.44, -22.0, "bark_brown")
    mb_f1.add_box_uv(0.02, 0.24, 9.35, 11.65, z0 + 1.38, z0 + 1.52, "walnut_dark")       # Heavy oak mantel beam
    # Framed Purdue Bell Tower print above mantel
    mb_f1.add_box_uv(0.10, 0.15, 10.02, 10.98, z0 + 1.66, z0 + 2.66, "walnut_dark")
    mb_f1.add_sign_quad_uv(0.088, 10.50, z0 + 2.16, 0.86, 0.90, "-u", "tex_art_purdue")
    # Persian Rug + Tufted Cognac Leather Sofas & Club Chairs facing Fireplace!
    mb_f1.add_box_uv(-5.40, -0.50, 7.80, 12.80, z0 + 0.010, z0 + 0.020, "tex_persian_rug", stretch_uv=True)
    add_sofa_uv(mb_f1, -3.60, 10.50, z0 + 0.016, length=2.35, yaw_deg=0.0, mat="leather_cognac")
    add_sofa_uv(mb_f1, -1.95, 8.35, z0 + 0.016, length=2.10, yaw_deg=90.0, mat="leather_cognac")
    add_armchair_uv(mb_f1, -1.95, 12.40, z0 + 0.016, yaw_deg=-90.0, mat="leather_dark")
    # Walnut Coffee Table w/ books & mugs
    mb_f1.add_box_uv(-2.55, -1.35, 9.85, 11.15, z0 + 0.44, z0 + 0.48, "walnut_dark")
    for lu in (-2.46, -1.44):
        for lv in (9.94, 11.06):
            mb_f1.add_box_uv(lu - 0.028, lu + 0.028, lv - 0.028, lv + 0.028, z0 + 0.026, z0 + 0.432, "walnut_dark")
    mb_f1.add_box_uv(-2.20, -1.80, 10.20, 10.55, z0 + 0.488, z0 + 0.525, "sigma_purple")
    mb_f1.add_cyl_uv(-1.68, 10.75, z0 + 0.488, z0 + 0.60, 0.042, 0.042, "porcelain_white", segs=16)
    # Regulation Slate-Green Billiards Table + Overhead Brass Lamp + Wall-Mounted Cue Stick Rack in South Great Hall (13_int!)
    add_billiards_table_uv(mb_f1, -4.40, 3.20, z0, zc)
    add_bookcase_uv(mb_f1, 0.54, 5.40, z0, width=2.20, depth=0.36, height=2.10, face_dir="-u", seed=861)
    # Walnut Wall-Mounted Billiard Cue Rack w/ 5 tapered oak cue sticks on East spine wall (u = 0.78..0.84, v = 3.20..4.15!)
    mb_f1.add_box_uv(0.79, 0.84, 3.22, 4.12, z0 + 0.62, z0 + 0.68, "walnut_dark")
    mb_f1.add_box_uv(0.79, 0.84, 3.22, 4.12, z0 + 1.88, z0 + 1.94, "walnut_dark")
    mb_f1.add_box_uv(0.81, 0.84, 3.26, 4.08, z0 + 0.69, z0 + 1.87, "walnut_dark")
    for k in range(5):
        cv = 3.35 + k * 0.16
        mb_f1.add_cyl_uv(0.76, cv, z0 + 0.69, z0 + 1.48, 0.015, 0.011, "walnut_dark", segs=10)
        mb_f1.add_cyl_uv(0.76, cv, z0 + 1.488, z0 + 2.12, 0.011, 0.007, "oak_warm", segs=10)
    add_ceiling_drum_uv(mb_c1, -2.50, 9.00, zc, r=0.28)
    add_ceiling_drum_uv(mb_c1, -4.40, 6.00, zc, r=0.26)

    # =========================================================================
    # 5. FORMAL CHAPTER DINING HALL, SE GLASS SOLARIUM & NE COMMERCIAL KITCHEN!
    # =========================================================================
    for tv in (-7.20, -3.20, 0.80):
        mb_f1.add_box_uv(2.65, 7.65, tv - 0.62, tv + 0.62, z0 + 0.72, z0 + 0.768, "walnut_dark")
        for lu in (3.15, 5.15, 7.15):
            mb_f1.add_box_uv(lu - 0.08, lu + 0.08, tv - 0.44, tv + 0.44, z0 + 0.010, z0 + 0.712, "walnut_dark")
        for cu in (3.35, 4.55, 5.75, 6.95):
            add_chair_uv(mb_f1, cu, tv - 0.92, z0, yaw_deg=90.0)
            add_chair_uv(mb_f1, cu, tv + 0.92, z0, yaw_deg=-90.0)
            mb_f1.add_cyl_uv(cu, tv - 0.36, z0 + 0.776, z0 + 0.794, 0.12, 0.12, "porcelain_white", segs=16)
            mb_f1.add_cyl_uv(cu, tv + 0.36, z0 + 0.776, z0 + 0.794, 0.12, 0.12, "porcelain_white", segs=16)
        add_ceiling_drum_uv(mb_c1, 5.15, tv, zc, r=0.30)
    # Framed Chapter Composite Board on Dining West spine wall
    mb_f1.add_box_uv(1.01, 1.07, -1.80, 0.40, z0 + 1.15, z0 + 2.40, "walnut_dark")
    mb_f1.add_sign_quad_uv(1.082, -0.70, z0 + 1.775, 2.04, 1.12, "+u", "tex_composite")
    # SE Sunlit Glass Solarium Bistro Tables (u ∈ [-1.10, +2.50], v ∈ [-12.40, -10.20])
    for bu in (-0.30, 1.55):
        mb_f1.add_cyl_uv(bu, -11.45, z0 + 0.010, z0 + 0.71, 0.22, 0.04, "iron_black", segs=16)
        mb_f1.add_cyl_uv(bu, -11.45, z0 + 0.718, z0 + 0.755, 0.46, 0.46, "oak_warm", segs=22)
        add_chair_uv(mb_f1, bu - 0.65, -11.45, z0, yaw_deg=0.0)
        add_chair_uv(mb_f1, bu + 0.65, -11.45, z0, yaw_deg=180.0)

    # NE Commercial Chapter Kitchen (u ∈ [+1.38, +7.06], v ∈ [+4.30, +8.96]): stainless range/hood, island, HOLLOW double sink & cooler!
    # Articulated Commercial 6-Burner Stainless Range + Oven Doors/Handles + Ducted Exhaust Hood along West Kitchen wall!
    mb_f1.add_box_uv(1.18, 2.02, 5.45, 7.65, z0 + 0.010, z0 + 0.89, "stainless_satin")
    for ov0, ov1 in ((5.55, 6.50), (6.60, 7.55)):
        mb_f1.add_box_uv(2.03, 2.06, ov0, ov1, z0 + 0.14, z0 + 0.72, "stainless_brushed")
        mb_f1.add_box_uv(2.08, 2.11, ov0 + 0.08, ov1 - 0.08, z0 + 0.62, z0 + 0.66, "chrome_metal")
    for k in range(6):
        kv = 5.65 + k * 0.36
        mb_f1.add_cyl_uv(2.04, kv, z0 + 0.78, z0 + 0.82, 0.025, 0.025, "charcoal_metal", segs=12)
        mb_f1.add_box_uv(1.26, 1.94, kv - 0.14, kv + 0.14, z0 + 0.898, z0 + 0.935, "charcoal_metal")
    mb_f1.add_box_uv(1.18, 2.18, 5.35, 7.75, z0 + 1.98, z0 + 2.48, "stainless_brushed")
    mb_f1.add_box_uv(1.38, 1.98, 6.10, 7.00, z0 + 2.488, zc - 0.012, "stainless_satin")  # Exhaust duct to ceiling!
    # Central Stainless Chef Prep Island (u = 3.50..5.60, v = 5.80..6.90) dressed w/ oak cutting board, stockpot, bowls & plates (15_int!)
    mb_f1.add_box_uv(3.50, 5.60, 5.80, 6.90, z0 + 0.86, z0 + 0.91, "stainless_brushed")
    for lu in (3.60, 5.50):
        for lv in (5.90, 6.80):
            mb_f1.add_cyl_uv(lu, lv, z0 + 0.010, z0 + 0.852, 0.032, 0.032, "stainless_satin", segs=12)
    mb_f1.add_box_uv(3.62, 5.48, 5.92, 6.78, z0 + 0.24, z0 + 0.28, "stainless_satin")
    # Butcher-block oak cutting board + stainless chef knife + commercial stockpot + mixing bowls + stacked plates!
    mb_f1.add_box_uv(3.72, 4.38, 6.02, 6.52, z0 + 0.918, z0 + 0.962, "oak_warm")
    mb_f1.add_box_uv(3.86, 4.18, 6.26, 6.31, z0 + 0.970, z0 + 0.980, "chrome_metal")
    mb_f1.add_box_uv(4.19, 4.31, 6.27, 6.30, z0 + 0.970, z0 + 0.988, "charcoal_metal")
    mb_f1.add_cyl_uv(4.95, 6.36, z0 + 0.918, z0 + 1.24, 0.19, 0.19, "stainless_brushed", segs=22)
    mb_f1.add_cyl_uv(4.95, 6.36, z0 + 1.248, z0 + 1.275, 0.20, 0.18, "stainless_satin", segs=22)
    mb_f1.add_box_uv(4.91, 4.99, 6.34, 6.38, z0 + 1.283, z0 + 1.315, "chrome_metal")
    mb_f1.add_cyl_uv(4.52, 6.66, z0 + 0.918, z0 + 1.05, 0.09, 0.145, "stainless_brushed", segs=18)
    mb_f1.add_cyl_uv(5.32, 6.12, z0 + 0.918, z0 + 1.02, 0.075, 0.12, "stainless_brushed", segs=18)
    for pu in (3.95, 4.35, 4.75):
        mb_f1.add_cyl_uv(pu, 6.35, z0 + 0.288, z0 + 0.44, 0.14, 0.14, "porcelain_white", segs=18)
    # North Kitchen Counter w/ TRUE 5-WALL HOLLOW STAINLESS PREP SINK, CLOSED FRONT APRON & GOOSENECK FAUCET (15_int!)
    mb_f1.add_box_uv(2.60, 3.88, 8.28, 8.96, z0 + 0.010, z0 + 0.88, "stainless_satin")
    mb_f1.add_box_uv(4.62, 5.80, 8.28, 8.96, z0 + 0.010, z0 + 0.88, "stainless_satin")
    mb_f1.add_box_uv(3.888, 4.612, 8.28, 8.96, z0 + 0.010, z0 + 0.64, "stainless_satin")
    mb_f1.add_box_uv(3.888, 4.612, 8.28, 8.34, z0 + 0.648, z0 + 0.88, "stainless_satin")  # Solid front apron closing under-sink slot!
    mb_f1.add_box_uv(2.60, 3.88, 8.26, 8.96, z0 + 0.888, z0 + 0.93, "stainless_brushed")
    mb_f1.add_box_uv(4.62, 5.80, 8.26, 8.96, z0 + 0.888, z0 + 0.93, "stainless_brushed")
    mb_f1.add_box_uv(3.888, 4.612, 8.26, 8.38, z0 + 0.888, z0 + 0.93, "stainless_brushed")
    mb_f1.add_box_uv(3.888, 4.612, 8.82, 8.96, z0 + 0.888, z0 + 0.93, "stainless_brushed")
    mb_f1.add_box_uv(3.890, 4.610, 8.39, 8.81, z0 + 0.65, z0 + 0.68, "stainless_satin")
    mb_f1.add_box_uv(3.890, 3.914, 8.41, 8.79, z0 + 0.688, z0 + 0.922, "stainless_satin")
    mb_f1.add_box_uv(4.586, 4.610, 8.41, 8.79, z0 + 0.688, z0 + 0.922, "stainless_satin")
    mb_f1.add_box_uv(3.890, 4.610, 8.39, 8.414, z0 + 0.688, z0 + 0.922, "stainless_satin")
    mb_f1.add_box_uv(3.890, 4.610, 8.786, 8.81, z0 + 0.688, z0 + 0.922, "stainless_satin")
    mb_f1.add_cyl_uv(4.25, 8.60, z0 + 0.688, z0 + 0.696, 0.036, 0.036, "charcoal_metal", segs=16)
    mb_f1.add_cyl_uv(4.25, 8.89, z0 + 0.938, z0 + 1.28, 0.018, 0.015, "chrome_metal", segs=14)
    mb_f1.add_box_uv(4.236, 4.264, 8.68, 8.875, z0 + 1.255, z0 + 1.28, "chrome_metal")
    # Commercial Double-Door Stainless Reach-In Cooler (u = 5.92..7.02, v = 7.45..8.92)
    mb_f1.add_box_uv(5.96, 7.00, 7.50, 8.92, z0 + 0.010, z0 + 2.08, "stainless_satin")
    mb_f1.add_box_uv(5.91, 5.95, 7.54, 8.19, z0 + 0.14, z0 + 2.02, "stainless_brushed")
    mb_f1.add_box_uv(5.91, 5.95, 8.23, 8.88, z0 + 0.14, z0 + 2.02, "stainless_brushed")
    mb_f1.add_box_uv(5.86, 5.90, 8.12, 8.15, z0 + 0.90, z0 + 1.56, "charcoal_metal")
    mb_f1.add_box_uv(5.86, 5.90, 8.27, 8.30, z0 + 0.90, z0 + 1.56, "charcoal_metal")
    add_ceiling_drum_uv(mb_c1, 4.25, 6.60, zc, r=0.26)

    # =========================================================================
    # 6. SW CHAPTER LIBRARY / STUDY PARLOR & 1F 4-WALL ADA RESTROOM!
    # =========================================================================
    mb_f1.add_box_uv(-8.40, -2.50, -15.20, -8.50, z0 + 0.010, z0 + 0.020, "tex_persian_rug", stretch_uv=True)
    # Long walnut library reading table w/ 6 chairs & twin brass banker lamps!
    mb_f1.add_box_uv(-7.10, -3.70, -12.60, -11.30, z0 + 0.72, z0 + 0.768, "walnut_dark")
    for lu in (-6.60, -4.20):
        mb_f1.add_box_uv(lu - 0.10, lu + 0.10, -12.35, -11.55, z0 + 0.026, z0 + 0.712, "walnut_dark")
    for cu in (-6.45, -5.40, -4.35):
        add_chair_uv(mb_f1, cu, -12.92, z0 + 0.016, yaw_deg=90.0)
        add_chair_uv(mb_f1, cu, -10.98, z0 + 0.016, yaw_deg=-90.0)
    for lu in (-6.10, -4.70):
        mb_f1.add_cyl_uv(lu, -11.95, z0 + 0.776, z0 + 0.80, 0.075, 0.075, "brass_metal", segs=16)
        mb_f1.add_cyl_uv(lu, -11.95, z0 + 0.808, z0 + 1.06, 0.014, 0.014, "brass_metal", segs=10)
        mb_f1.add_box_uv(lu - 0.13, lu + 0.13, -12.03, -11.87, z0 + 1.068, z0 + 1.15, "felt_green")
    # Open laptops, stacked hardcover books & notebooks on 1F Library Reading Table (16_int!)
    add_open_laptop_uv(mb_f1, -6.55, -12.22, z0 + 0.768, yaw_deg=-90.0)
    add_open_laptop_uv(mb_f1, -4.25, -11.68, z0 + 0.768, yaw_deg=90.0)
    mb_f1.add_box_uv(-5.68, -5.36, -12.18, -11.94, z0 + 0.776, z0 + 0.815, "book_burgundy")
    mb_f1.add_box_uv(-5.65, -5.39, -12.16, -11.96, z0 + 0.823, z0 + 0.858, "book_navy")
    mb_f1.add_box_uv(-5.25, -4.98, -12.42, -12.16, z0 + 0.776, z0 + 0.796, "bed_white")
    # Framed Eta Chapter Composite Board on bare East partition wall left of bookcase (u = -1.62, v = -9.6..-7.9, 16_int!)
    mb_f1.add_box_uv(-1.68, -1.63, -9.60, -7.85, z0 + 1.12, z0 + 2.26, "walnut_dark")
    mb_f1.add_sign_quad_uv(-1.692, -8.725, z0 + 1.69, 1.60, 1.02, "-u", "tex_composite")
    # Floor-to-ceiling stocked walnut bookcases along East & North Library walls (100% clear of windows!)
    add_bookcase_uv(mb_f1, -1.86, -11.20, z0, width=2.40, depth=0.36, height=2.25, face_dir="-u", seed=862)
    add_bookcase_uv(mb_f1, -8.00, -7.82, z0, width=2.10, depth=0.36, height=2.25, face_dir="-v", seed=863)
    add_armchair_uv(mb_f1, -8.35, -14.80, z0 + 0.016, yaw_deg=45.0, mat="leather_cognac")
    add_armchair_uv(mb_f1, -2.95, -14.80, z0 + 0.016, yaw_deg=135.0, mat="leather_cognac")
    add_ceiling_drum_uv(mb_c1, -5.40, -11.95, zc, r=0.28)

    # 1F 4-Wall ADA Restroom (u ∈ [-1.43, +0.80], v ∈ [-10.03, -7.58])
    add_ada_restroom_uv(mb_f1, -1.43, 0.80, -10.03, -7.58, z0)
    add_ceiling_drum_uv(mb_c1, -0.30, -8.80, zc, r=0.20)
