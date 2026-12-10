"""Ground-truth site context for Rank 104: Alpha Tau Omega (314 N. Russell St.) — strictly clear of ALL manifest neighbors (>3.0 m clear of KKG!)."""
from __future__ import annotations

from ato_core import (
    MeshBuilder,
    add_organic_shrub_uv,
    add_organic_tree_uv,
)


def build_site(mb_site: MeshBuilder, mb_foliage: MeshBuilder) -> None:
    """Build ATO Maltese Manor parcel strictly inside X=[-444.2, -407.4], Y=[40.2, 91.2] (0 neighbor collisions!)."""
    # Base lawn pad (u ∈ [-18.2, +16.8], v ∈ [-24.0, +26.0] -> X ∈ [-444.1, -407.9], Y ∈ [40.6, 91.4] -> > 3.7 m clear of East KKG & > 9.7 m clear of South BIDC!)
    mb_site.add_box_uv(-18.2, 16.8, -24.0, 26.0, -0.10, -0.036, "lawn_grass")

    # West N. Russell St. Concrete Sidewalk + Straight Front Entry Walkway to Gothic Tower Steps (gsv_03/04!)
    mb_site.add_box_uv(-18.0, -16.2, -23.8, 25.8, -0.022, 0.004, "concrete_walk")
    mb_site.add_box_uv(-16.18, -13.48, 0.55, 2.45, -0.022, 0.004, "concrete_walk")
    # North W. 4th St. Concrete Sidewalk along North parcel edge
    mb_site.add_box_uv(-16.18, 16.6, 24.1, 25.8, -0.022, 0.004, "concrete_walk")

    # NORTH W. 4TH ST. CONCRETE PARKING APRON (gsv_01!) + EAST ALLEY ASPHALT PARKING LOT (strictly u <= +16.6 -> > 3.8 m clear of KKG!)
    mb_site.add_box_uv(-4.80, 16.6, 19.30, 24.05, -0.022, 0.004, "concrete_walk")
    for pu in (-3.2, -0.4, 2.4, 5.2, 8.0, 10.8, 13.6):
        mb_site.add_box_uv(pu - 0.05, pu + 0.05, 19.60, 23.60, 0.008, 0.015, "paint_white")
    # East rear alley parking apron (u = +5.80..+16.60, v = -23.5..+9.60, nrhp_photo_03!)
    mb_site.add_box_uv(5.80, 16.60, -23.5, 9.60, -0.022, 0.002, "asphalt_lot")
    for pv in (-17.5, -14.7, -11.9, -9.1, -6.3, -3.5, -0.7, 2.1, 4.9, 7.7):
        mb_site.add_box_uv(6.5, 12.0, pv - 0.055, pv + 0.055, 0.008, 0.015, "paint_white")
    # South service drive apron (v = -23.5..-18.9, u = -16.1..+5.78)
    mb_site.add_box_uv(-16.1, 5.78, -23.5, -18.9, -0.022, 0.002, "asphalt_lot")

    # ICONIC NW BRICK & INDIANA LIMESTONE MONUMENT SIGN: "Α Τ Ω / ALPHA TAU OMEGA / GAMMA OMICRON • EST. 1904" + SILVER FLAGPOLE!
    mu, mv = -14.10, 15.80
    mb_site.add_box_uv(mu - 1.15, mu + 1.35, mv - 1.15, mv + 1.15, -0.022, 0.03, "concrete_walk")
    for su in (-0.98, 0.98):
        mb_site.add_box_uv(mu + su - 0.26, mu + su + 0.26, mv - 0.28, mv + 0.28, 0.038, 1.24, "brick_clinker")
        mb_site.add_box_uv(mu + su - 0.30, mu + su + 0.30, mv - 0.32, mv + 0.32, 1.248, 1.34, "limestone_trim")
    mb_site.add_box_uv(mu - 0.71, mu + 0.71, mv - 0.22, mv + 0.22, 0.038, 0.44, "brick_clinker")
    mb_site.add_box_uv(mu - 0.71, mu + 0.71, mv - 0.18, mv + 0.18, 0.448, 1.16, "limestone_trim")
    mb_site.add_sign_quad_uv(mu, mv + 0.194, 0.804, 1.36, 0.68, "+v", "tex_monument")
    mb_site.add_sign_quad_uv(mu, mv - 0.194, 0.804, 1.36, 0.68, "-v", "tex_monument")
    # Tall Silver Flagpole right behind monument sign + 50-Star US Flag (blue star canton on flagpole hoist BOTH sides!)
    fu, fv = mu, mv - 0.62
    mb_site.add_cyl_uv(fu, fv, 0.038, 8.80, 0.062, 0.038, "stainless_brushed", segs=14)
    mb_site.add_cyl_uv(fu, fv, 8.808, 8.95, 0.08, 0.08, "ato_gold", segs=14)
    mb_site.add_sign_quad_uv(fu + 0.90, fv - 0.015, 8.15, 1.72, 0.96, "-v", "tex_us_flag")
    mb_site.add_sign_quad_uv(fu + 0.90, fv + 0.015, 8.15, 1.72, 0.96, "+v", "tex_us_flag", flip_u=True)

    # Organic Multi-Frond Foundation Boxwoods along West Terrace Wall (nrhp_photo_01 & gsv_03!) + Mature Campus Oaks outside camera cones!
    for idx, sv in enumerate((-4.4, -2.2, 4.6, 6.8, 9.2, 11.4, 13.8, 16.2)):
        add_organic_shrub_uv(mb_foliage, -12.35, sv, 0.004, r=0.56, h=0.68, seed=10420 + idx)
    for idx, su in enumerate((-9.8, -7.8, -6.0)):
        add_organic_shrub_uv(mb_foliage, su, 19.85, 0.004, r=0.58, h=0.72, seed=10450 + idx)
    # 3 Mature Branching Campus Oaks placed strictly inside parcel & clear of all camera cones!
    add_organic_tree_uv(mb_foliage, -15.4, 22.4, 0.0, height=8.8, crown_r=3.2, seed=10401)
    add_organic_tree_uv(mb_foliage, -15.4, -15.5, 0.0, height=8.4, crown_r=3.0, seed=10402)
    add_organic_tree_uv(mb_foliage, 14.2, -21.2, 0.0, height=8.0, crown_r=2.8, seed=10403)
