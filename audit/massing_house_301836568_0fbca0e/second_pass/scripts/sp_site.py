"""Ground-truth site context for Rank 86: Sigma Pi — North Sand Volleyball Court, NW ΣΠ Monument Sign & Flagpole, Purple ΣΠ Bench, Basketball Hoop & Parking."""
from __future__ import annotations

from sp_core import (
    MeshBuilder,
    add_organic_shrub_uv,
    add_organic_tree_uv,
)


def build_site(mb_site: MeshBuilder, mb_foliage: MeshBuilder) -> None:
    """Build Sigma Pi site strictly inside 130 N. Russell St. parcel (> 8 m clear of ALL manifest neighbors!)."""
    # Base green lawn pad spanning chapter parcel cleanly (X=[-446,-412], Y=[-190,-133] -> 0 neighbor collisions!)
    mb_site.add_box_uv(-16.8, 16.5, -26.5, 29.5, -0.10, -0.036, "lawn_grass")

    # West N. Russell St. Public Concrete Sidewalk + Dual Front Concrete Walkways to Terrace Steps (gsv_01/05!)
    mb_site.add_box_uv(-16.6, -14.8, -26.4, 29.4, -0.022, 0.004, "concrete_walk")
    mb_site.add_box_uv(-14.78, -13.36, -6.55, -4.85, -0.022, 0.004, "concrete_walk")
    mb_site.add_box_uv(-14.78, -13.36, 5.10, 6.70, -0.022, 0.004, "concrete_walk")
    # North W. 4th St. Concrete Sidewalk along North edge of parcel
    mb_site.add_box_uv(-14.78, 16.4, 27.6, 29.4, -0.022, 0.004, "concrete_walk")

    # ICONIC NORTH SAND VOLLEYBALL COURT along W. 4th St. (u ∈ [-9.6, +3.2], v ∈ [+18.2, +26.8], gsv_02/05 & esri_z20!)
    mb_site.add_box_uv(-9.80, 3.40, 18.00, 18.28, -0.022, 0.24, "limestone_cap")
    mb_site.add_box_uv(-9.80, 3.40, 26.72, 27.00, -0.022, 0.24, "limestone_cap")
    mb_site.add_box_uv(-9.80, -9.52, 18.30, 26.70, -0.022, 0.24, "limestone_cap")
    mb_site.add_box_uv(3.12, 3.40, 18.30, 26.70, -0.022, 0.24, "limestone_cap")
    mb_site.add_box_uv(-9.50, 3.10, 18.30, 26.70, -0.022, 0.14, "sand_court")
    # Crisp white PVC boundary lines around sand court (gsv_02/05!)
    mb_site.add_box_uv(-9.10, 2.70, 18.65, 18.75, 0.148, 0.20, "paint_white")
    mb_site.add_box_uv(-9.10, 2.70, 26.25, 26.35, 0.148, 0.20, "paint_white")
    mb_site.add_box_uv(-9.10, -9.00, 18.76, 26.24, 0.148, 0.20, "paint_white")
    mb_site.add_box_uv(2.60, 2.70, 18.76, 26.24, 0.148, 0.20, "paint_white")
    # Twin wooden volleyball net posts + taut white top/bottom tapes & vertical mesh cords!
    for nv in (18.60, 26.40):
        mb_site.add_cyl_uv(-3.20, nv, 0.148, 2.68, 0.068, 0.062, "bark_brown", segs=12)
    mb_site.add_box_uv(-3.23, -3.17, 18.68, 26.32, 2.40, 2.48, "paint_white")
    mb_site.add_box_uv(-3.22, -3.18, 18.68, 26.32, 1.56, 1.62, "paint_white")
    for k in range(13):
        yv = 19.0 + k * 0.58
        mb_site.add_box_uv(-3.21, -3.19, yv - 0.008, yv + 0.008, 1.628, 2.392, "paint_white")
    for hz in (1.82, 2.04, 2.24):
        mb_site.add_box_uv(-3.21, -3.19, 18.70, 26.30, hz - 0.008, hz + 0.008, "paint_white")

    # ICONIC NW BRICK & LIMESTONE MONUMENT SIGN: "Σ Π / ETA CHAPTER / FOUNDED 1912" + SILVER FLAGPOLE (gsv_05!)
    mu, mv = -13.60, 18.40
    mb_site.add_box_uv(mu - 1.15, mu + 1.35, mv - 1.15, mv + 1.15, -0.022, 0.03, "concrete_walk")
    # Left & right dark clinker brick piers w/ pale limestone caps
    for su in (-0.98, 0.98):
        mb_site.add_box_uv(mu + su - 0.26, mu + su + 0.26, mv - 0.28, mv + 0.28, 0.038, 1.24, "brick_clinker")
        mb_site.add_box_uv(mu + su - 0.30, mu + su + 0.30, mv - 0.32, mv + 0.32, 1.248, 1.34, "limestone_cap")
    # Center brick base & carved Indiana limestone plaque
    mb_site.add_box_uv(mu - 0.71, mu + 0.71, mv - 0.22, mv + 0.22, 0.038, 0.44, "brick_clinker")
    mb_site.add_box_uv(mu - 0.71, mu + 0.71, mv - 0.18, mv + 0.18, 0.448, 1.16, "limestone_cap")
    mb_site.add_sign_quad_uv(mu, mv + 0.194, 0.804, 1.36, 0.68, "+v", "tex_monument")
    mb_site.add_sign_quad_uv(mu, mv - 0.194, 0.804, 1.36, 0.68, "-v", "tex_monument")
    # Tall Silver Flagpole right behind monument sign + 50-Star US Flag (blue star canton on flagpole hoist BOTH sides!)
    fu, fv = mu, mv - 0.62
    mb_site.add_cyl_uv(fu, fv, 0.038, 8.80, 0.062, 0.038, "stainless_brushed", segs=14)
    mb_site.add_cyl_uv(fu, fv, 8.808, 8.95, 0.08, 0.08, "sigma_gold", segs=14)
    mb_site.add_sign_quad_uv(fu + 0.90, fv - 0.015, 8.15, 1.72, 0.96, "-v", "tex_us_flag")
    mb_site.add_sign_quad_uv(fu + 0.90, fv + 0.015, 8.15, 1.72, 0.96, "+v", "tex_us_flag", flip_u=True)

    # SIGNATURE ROYAL PURPLE & GOLD "ΣΠ" WOODEN BENCH ON NW CORNER DECK (u ∈ [-11.55, -10.10], v ∈ [12.10, 14.35], gsv_02/05!)
    mb_site.add_box_uv(-11.35, -10.35, 12.35, 14.15, 0.848, 1.30, "sigma_purple")
    mb_site.add_box_uv(-10.50, -10.32, 12.35, 14.15, 1.308, 1.82, "sigma_purple")
    mb_site.add_box_uv(-11.42, -10.30, 12.22, 12.34, 0.848, 1.56, "sigma_purple")
    mb_site.add_box_uv(-11.42, -10.30, 14.16, 14.28, 0.848, 1.56, "sigma_purple")
    mb_site.add_sign_quad_uv(-10.85, 14.294, 1.20, 1.02, 0.64, "+v", "tex_bench_letters")
    mb_site.add_sign_quad_uv(-11.364, 13.25, 1.08, 1.48, 0.42, "-u", "tex_bench_letters")

    # EAST & SOUTH CHAPTER ASPHALT PARKING LOT (strictly inside lot bounds, > 8 m clear of neighbors!)
    mb_site.add_box_uv(10.20, 16.40, -25.8, 27.4, -0.022, 0.002, "asphalt_lot")
    mb_site.add_box_uv(-14.60, 10.18, -25.8, -17.2, -0.022, 0.002, "asphalt_lot")
    # Crisp painted parking stall stripes along East & South rows
    for pv in (-12.0, -9.2, -6.4, -3.6, -0.8, 2.0, 4.8, 7.6, 10.4, 13.2, 16.0, 18.8):
        mb_site.add_box_uv(10.6, 15.8, pv - 0.055, pv + 0.055, 0.008, 0.015, "paint_white")
    for pu in (-11.0, -8.2, -5.4, -2.6, 0.2, 3.0, 5.8, 8.6):
        mb_site.add_box_uv(pu - 0.055, pu + 0.055, -25.0, -19.8, 0.008, 0.015, "paint_white")

    # SW OUTDOOR BASKETBALL HOOP facing South lot (literally photographed in gsv_08 right edge!)
    bu, bv = -11.40, -18.20
    mb_site.add_box_uv(bu - 0.08, bu + 0.08, bv - 0.08, bv + 0.08, 0.008, 3.35, "iron_black")
    mb_site.add_box_uv(bu + 0.09, bu + 0.85, bv - 0.05, bv + 0.05, 3.12, 3.24, "iron_black")
    mb_site.add_box_uv(bu + 0.86, bu + 0.92, bv - 0.88, bv + 0.88, 2.95, 4.05, "paint_white")
    mb_site.add_box_uv(bu + 0.93, bu + 1.38, bv - 0.22, bv + 0.22, 3.04, 3.08, "door_crimson")

    # Foundation Boxwood Shrubs along West Terrace & NE Alley Planter + Balanced Branching Campus Oaks!
    for idx, sv in enumerate((-15.0, -13.4, -10.8, -8.6, -3.4, -1.8, 0.2, 2.2, 3.8, 8.4, 10.0)):
        add_organic_shrub_uv(mb_foliage, -12.05, sv, 0.004, r=0.52, h=0.62, seed=8620 + idx)
    for idx, su in enumerate((4.6, 6.2, 7.8)):
        add_organic_shrub_uv(mb_foliage, su, 17.6, 0.004, r=0.62, h=0.78, seed=8650 + idx)
    # 4 Mature Branching Purdue Oaks positioned cleanly outside ALL exterior camera cones!
    add_organic_tree_uv(mb_foliage, -15.6, 25.4, 0.0, height=8.8, crown_r=3.3, seed=8601)
    add_organic_tree_uv(mb_foliage, -15.6, -24.2, 0.0, height=8.4, crown_r=3.1, seed=8602)
    add_organic_tree_uv(mb_foliage, 14.8, 24.8, 0.0, height=8.0, crown_r=2.9, seed=8603)
    add_organic_tree_uv(mb_foliage, 14.8, -24.4, 0.0, height=7.8, crown_r=2.9, seed=8604)
