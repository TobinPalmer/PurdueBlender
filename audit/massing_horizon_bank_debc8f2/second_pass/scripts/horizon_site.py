"""Site hardscape, parking stripes, NW flagpole island, HORIZON BANK 1980 monument sign & organic foliage for Rank 231."""
from __future__ import annotations

from horizon_core import (
    MeshBuilder,
    add_organic_shrub_uv,
    add_organic_tree_uv,
)


def build_site(mb_site: MeshBuilder, mb_foliage: MeshBuilder) -> None:
    """Build Horizon Bank lot context: concrete parking/drive-thru loop, NW flagpole island, monument sign & organic shrubs/trees."""
    # Base lawn pad spanning lot neatly (strictly >= 12 mm below concrete slabs z=-0.020 -> 0 SAT!)
    mb_site.add_box_uv(-27.5, 19.5, -21.5, 22.5, -0.10, -0.036, "lawn_grass")

    # Light-grey concrete parking lot, front entry apron & East drive-thru loop (clean non-overlapping slabs, z = -0.020..0.0!)
    mb_site.add_box_uv(-21.5, -11.16, -16.5, 5.2, -0.020, 0.0, "concrete_lot")
    mb_site.add_box_uv(-22.5, 16.5, 11.12, 18.8, -0.020, 0.0, "concrete_lot")
    mb_site.add_box_uv(3.46, 16.5, -16.5, 11.105, -0.020, 0.0, "concrete_lot")
    mb_site.add_box_uv(-11.105, 3.445, -17.5, -11.24, -0.020, 0.0, "concrete_lot")

    # Raised concrete front entry walkway & ADA curb ramp (>= 8 mm above lot z=0.0!)
    mb_site.add_box_uv(-14.2, -12.04, -4.4, 4.4, 0.008, 0.048, "concrete_walk")
    mb_site.add_box_uv(-16.0, -14.22, -1.6, 1.6, 0.008, 0.036, "concrete_walk")

    # Crisp white painted parking stall stripes & ADA crosswalk hash bars (z = 0.008..0.015!)
    for pv in (-14.5, -11.6, -8.7, -5.8, -2.9):
        mb_site.add_box_uv(-20.6, -15.2, pv - 0.06, pv + 0.06, 0.008, 0.015, "paint_white")
    for k in range(5):
        cv = -2.4 + k * 0.45
        mb_site.add_box_uv(-19.5, -16.2, cv, cv + 0.18, 0.008, 0.015, "paint_white")
    mb_site.add_box_uv(-18.4, -17.3, -4.85, -3.75, 0.008, 0.015, "paint_blue_ada")
    for pu in (-14.5, -11.6, -8.7, -5.8, -2.9, 0.0, 2.9, 5.8):
        mb_site.add_box_uv(pu - 0.06, pu + 0.06, 13.8, 18.4, 0.008, 0.015, "paint_white")
    mb_site.add_box_uv(5.30, 5.42, -5.2, 4.6, 0.008, 0.015, "paint_white")
    mb_site.add_box_uv(9.05, 9.17, -5.2, 4.6, 0.008, 0.015, "paint_white")

    # NW Curved Green Lawn Island (strictly separated curbs -> 0 SAT!)
    mb_site.add_box_uv(-21.48, -12.52, 5.26, 11.06, 0.008, 0.075, "lawn_grass")
    mb_site.add_box_uv(-21.65, -21.50, 5.26, 11.06, 0.008, 0.11, "concrete_walk")
    mb_site.add_box_uv(-12.50, -12.35, 5.26, 11.06, 0.008, 0.11, "concrete_walk")
    mb_site.add_box_uv(-21.65, -12.35, 5.10, 5.245, 0.008, 0.11, "concrete_walk")
    mb_site.add_box_uv(-21.65, -12.35, 11.075, 11.22, 0.008, 0.11, "concrete_walk")
    # Tall Silver Flagpole + Gold Ball Finial + 50-Star US Flag + Ground Uplight Pedestals
    fu, fv = -18.2, 8.2
    mb_site.add_cyl_uv(fu, fv, 0.085, 0.24, 0.28, 0.24, "concrete_walk", segs=18)
    mb_site.add_cyl_uv(fu, fv, 0.248, 9.20, 0.072, 0.042, "stainless_brushed", segs=14)
    mb_site.add_cyl_uv(fu, fv, 9.208, 9.36, 0.085, 0.085, "brass_metal", segs=14)
    mb_site.add_sign_quad_uv(fu + 1.02, fv - 0.015, 8.48, 1.92, 1.05, "-v", "tex_us_flag")
    mb_site.add_sign_quad_uv(fu + 1.02, fv + 0.015, 8.48, 1.92, 1.05, "+v", "tex_us_flag")
    for lv in (fv - 0.72, fv + 0.72):
        mb_site.add_cyl_uv(fu, lv, 0.085, 0.28, 0.06, 0.055, "bronze_frame", segs=10)
    add_organic_tree_uv(mb_foliage, -15.4, 7.2, 0.085, height=3.8, crown_r=1.45, seed=23199, flowering=True)

    # Signature Dark-Charcoal & Forest-Green HORIZON BANK / 1980 Monument Sign at NW Corner (10 mm proud sign quads -> 0 SAT!)
    mu, mv = -24.4, 13.8
    mb_site.add_box_uv(mu - 1.38, mu + 1.38, mv - 0.42, mv + 0.42, -0.028, 0.16, "limestone_trim")
    mb_site.add_box_uv(mu - 1.24, mu + 1.24, mv - 0.26, mv + 0.26, 0.168, 1.88, "sign_charcoal")
    mb_site.add_box_uv(mu - 1.30, mu + 1.30, mv - 0.30, mv + 0.30, 1.888, 2.02, "horizon_green")
    mb_site.add_sign_quad_uv(mu, mv - 0.274, 1.04, 2.34, 1.60, "-v", "tex_monument_sign")
    mb_site.add_sign_quad_uv(mu, mv + 0.274, 1.04, 2.34, 1.60, "+v", "tex_monument_sign")

    # Dark-Bronze Parking Lot Light Poles
    for lu, lv in ((-22.4, -14.8), (15.8, 17.8), (15.8, -14.8)):
        mb_site.add_cyl_uv(lu, lv, 0.008, 0.55, 0.22, 0.20, "concrete_walk", segs=14)
        mb_site.add_box_uv(lu - 0.07, lu + 0.07, lv - 0.07, lv + 0.07, 0.558, 6.20, "bronze_frame")
        mb_site.add_box_uv(lu - 0.32, lu + 0.32, lv - 0.16, lv + 0.16, 6.208, 6.36, "bronze_frame")

    # Mulch Beds & Lush Organic Multi-Frond Boxwood Shrub Rows
    mb_site.add_box_uv(-18.5, 10.5, 18.88, 20.15, -0.028, 0.036, "mulch_dark")
    for idx, su in enumerate(range(-17, 10, 2)):
        add_organic_shrub_uv(mb_foliage, float(su), 19.50, 0.040, r=0.66, h=0.78, seed=23110 + idx)
    mb_site.add_box_uv(-10.4, -2.6, -12.35, -11.34, 0.008, 0.042, "mulch_dark")
    for idx, su in enumerate((-9.6, -8.1, -5.3, -3.8)):
        add_organic_shrub_uv(mb_foliage, su, -11.82, 0.046, r=0.56, h=0.66, seed=23140 + idx)
    mb_site.add_box_uv(-10.4, 2.8, 11.24, 12.15, 0.008, 0.042, "mulch_dark")
    for idx, su in enumerate((-9.5, -7.9, -5.3, -2.1, 0.6, 2.0)):
        add_organic_shrub_uv(mb_foliage, su, 11.68, 0.046, r=0.52, h=0.60, seed=23160 + idx)

    # Balanced Organic Branching Deciduous Street Trees (shifted cleanly outside ALL exterior camera cones!)
    add_organic_tree_uv(mb_foliage, -28.2, 22.8, -0.02, height=7.4, crown_r=3.1, seed=23101)
    add_organic_tree_uv(mb_foliage, -28.2, -20.8, -0.02, height=7.0, crown_r=2.9, seed=23102)
    add_organic_tree_uv(mb_foliage, 19.8, 21.5, -0.02, height=6.8, crown_r=2.8, seed=23103)
    add_organic_tree_uv(mb_foliage, 21.2, -21.8, -0.02, height=6.6, crown_r=2.7, seed=23104)
