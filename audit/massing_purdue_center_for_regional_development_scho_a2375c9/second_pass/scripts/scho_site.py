"""Authentic site grounds, curved North driveway, Purdue monument sign & botanical landscaping for Schowe House (Rank 219)."""
from __future__ import annotations

from scho_core import (
    MeshBuilder,
    add_deciduous_tree_uv,
    add_organic_shrub_uv,
    add_spruce_tree_uv,
)


def build_site(mb_site: MeshBuilder, mb_foliage: MeshBuilder) -> None:
    """Build manicured campus parcel within manifest bounds, North driveway, monument sign & signature trees."""
    # NOTE: Keep site ground pad nicely framed around building footprint so manifest bounds stay crisp & clean!
    # Main manicured lawn pad (z = -0.12..-0.004, strictly clear of retaining wall at u = 14.35!)
    mb_site.add_box_uv(-13.8, 14.34, -14.0, 14.2, -0.12, -0.004, "lawn_grass")

    # North concrete arrival driveway & parking court (matches esri_z19/z20 & 2025 PCRD photo!)
    mb_site.add_box_uv(-12.6, 14.6, 9.55, 13.85, 0.0, 0.045, "asphalt_drive")
    mb_site.add_box_uv(-9.10, -3.75, 8.67, 9.54, 0.0, 0.042, "concrete_walk")
    mb_site.add_box_uv(-3.70, 14.5, 9.35, 9.54, 0.0, 0.14, "concrete_walk")

    # Flagstone / concrete arrival walkway cleanly meeting entry limestone step at u = 3.34!
    mb_site.add_box_uv(1.95, 3.34, 4.85, 9.34, 0.0, 0.045, "concrete_walk")
    mb_site.add_box_uv(5.65, 8.45, -11.85, -10.55, 0.0, 0.042, "concrete_walk")
    # Retaining wall terrace edge along Northwestern Ave (+u = 14.35..14.78)
    mb_site.add_box_uv(14.35, 14.78, -13.8, 9.30, -0.12, 0.42, "limestone_coursed")
    mb_site.add_box_uv(14.30, 14.82, -13.8, 9.30, 0.424, 0.52, "limestone_trim")

    # Mulch foundation planting beds (strictly clear of foundation, chimneys, piers & walks!)
    mb_site.add_box_uv(5.45, 10.65, 7.52, 8.95, 0.0, 0.04, "mulch_bed")       # North gable planting bed
    mb_site.add_box_uv(11.55, 12.85, -6.95, -1.55, 0.0, 0.04, "mulch_bed")    # East Northwestern Ave bed
    mb_site.add_box_uv(2.25, 5.45, -12.05, -10.60, 0.0, 0.04, "mulch_bed")    # South Cherry Lane bed
    mb_site.add_box_uv(-3.20, -1.70, -11.75, -10.35, 0.0, 0.04, "mulch_bed")  # SW South shrub mulch bed (EXT-R1-1!)
    mb_site.add_box_uv(-10.95, -9.52, 0.20, 8.40, 0.0, 0.04, "mulch_bed")     # West wing bed

    # PURDUE BUILDING MONUMENT SIGN (clear of curb at v = 9.35!)
    su, sv = 12.15, 8.10
    # Limestone plinth base
    mb_site.add_box_uv(su - 0.32, su + 0.32, sv - 1.12, sv + 1.12, 0.0, 0.32, "limestone_coursed")
    # Black anodized Purdue monument cabinet
    mb_site.add_box_uv(su - 0.16, su + 0.16, sv - 1.02, sv + 1.02, 0.324, 1.46, "sign_black")
    # Gold/limestone cap rail
    mb_site.add_box_uv(su - 0.22, su + 0.22, sv - 1.08, sv + 1.08, 1.464, 1.56, "limestone_trim")
    # Crisp un-mirrored graphic sign faces on BOTH +u (facing Northwestern Ave) and -u (facing house/drive)!
    mb_site.add_sign_quad_uv(su + 0.165, sv, 0.89, 1.94, 0.97, "+u", "tex_monument")
    mb_site.add_sign_quad_uv(su - 0.165, sv, 0.89, 1.94, 0.97, "-u", "tex_monument")

    # =========================================================================
    # SIGNATURE BOTANICAL LANDSCAPING (never blocking windows or monument sign!)
    # =========================================================================
    # 1. Signature NE Norway Spruce shifted ~2.3 m SE clear of BOTH 1F/2F NE windows & "S" on monument sign (EXT-R1-1!)
    add_spruce_tree_uv(mb_foliage, 13.45, 2.25, 0.0, height=10.4, base_r=1.78, seed=21910)

    # 2. Mature campus deciduous hardwoods framing the parcel perimeter (100% clear of hero camera sightlines!)
    add_deciduous_tree_uv(mb_foliage, -11.9, -9.8, 0.0, height=11.0, crown_r=2.8, seed=21911)
    add_deciduous_tree_uv(mb_foliage, -12.2, 7.6, 0.0, height=10.4, crown_r=2.5, seed=21912)
    add_deciduous_tree_uv(mb_foliage, 15.8, -10.6, 0.0, height=10.6, crown_r=2.6, seed=21913)

    # 3. Low organic multi-frond foundation shrubs (kept <= 0.72 m tall & >= 0.65 m clear of all walls/glazing!)
    shrub_spots = [
        (6.05, 8.65, 0.48, 0.66, 101),
        (7.75, 8.65, 0.48, 0.64, 102),
        (9.55, 8.65, 0.48, 0.68, 103),
        (12.25, -2.55, 0.52, 0.68, 104),
        (12.25, -5.25, 0.52, 0.68, 105),
        (12.25, -6.95, 0.50, 0.66, 106),
        (3.15, -11.55, 0.52, 0.68, 107),
        (4.55, -11.55, 0.50, 0.66, 108),
        (-2.45, -11.05, 0.54, 0.70, 109),
        (-10.45, 2.65, 0.52, 0.68, 110),
        (-10.45, 5.35, 0.52, 0.68, 111),
        (1.05, 3.85, 0.48, 0.64, 112),
    ]
    for su_, sv_, sr, sh, sseed in shrub_spots:
        add_organic_shrub_uv(mb_foliage, su_, sv_, 0.04, sr, sh, sseed)
