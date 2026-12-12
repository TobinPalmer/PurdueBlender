"""r03 site for Rank 104 Alpha Tau Omega (massing_house_301840870_c45a5f4) - CURRENT state (coordinator decision).

EXT-R2-1: the 1963 wing / kitchen wing / east parking are gone; the Revive 314/318 addition (ato_addition.py) now
wraps the house.  Site elements (dossier coverage matrix; ESTIMATED where unphotographed):
- north concrete permit lot off W. 4th St. (gsv_01/02) with stall striping, accessible stall + aisle, signs, wheel stops;
- east alley apron + pad-mount transformers on gravel behind bollards + brick trash enclosure (gsv_02 glimpse; layout ESTIMATED
  from ortho/LiDAR);
- south galvanised louvred screen fence with returns, pole lights and a campus blue-light phone (gsv_05/06);
- pavilion planter wall + mulch beds, west lawn, front walks to the tower stair and the side steps (gsv_03/04/05).
The r02 monument sign and flagpole were removed (not present in any dated source).
Ground = lawn top faces at z -0.01 only outside the footprint (no ground plane through the garden level); hardscape
solids sit at distinct top heights (lot 0.030, south walk 0.036, front walk 0.042, mulch 0.05) so no coplanar faces.
"""
from __future__ import annotations

import math

from ato_core import MeshBuilder, add_organic_shrub_uv, add_organic_tree_uv, uv_to_world
from mathutils import Vector

SITE_U = (-24.0, 16.8)
SITE_V = (-23.0, 26.5)
FOOT = [(-22.4, -11.0, -19.3, -5.53), (-11.0, 11.84, -18.8, -5.53), (4.545, 11.84, -5.53, 3.86), (5.645, 11.84, 3.86, 17.52),
        (-9.65, 5.645, 3.86, 18.79), (-8.18, 4.545, -5.53, 3.86), (-11.52, -8.18, -0.84, 3.86)]
LAWN_Z = -0.01


def _flat(mb: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z: float, mat: str) -> None:
    pts = [uv_to_world(u0, v0, z), uv_to_world(u1, v0, z), uv_to_world(u1, v1, z), uv_to_world(u0, v1, z)]
    n = Vector((0.0, 0.0, 1.0))
    mb._add_face_uv(pts, [mb._box_project_uv(p, n, 0.30) for p in pts], mat)


def _inside(u: float, v: float) -> bool:
    return any(a < u < b and c < v < d for a, b, c, d in FOOT)


def _lawn(mb: MeshBuilder) -> None:
    us = sorted({SITE_U[0], SITE_U[1]} | {x for r in FOOT for x in r[:2]})
    vs = sorted({SITE_V[0], SITE_V[1]} | {y for r in FOOT for y in r[2:]})
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            uc, vc = 0.5 * (us[i] + us[i + 1]), 0.5 * (vs[j] + vs[j + 1])
            if _inside(uc, vc):
                continue
            e = 0.012  # run 12 mm into the wall where the neighbour cell is building
            u0 = us[i] - (e if i > 0 and _inside(us[i] - 0.05, vc) else 0.0)
            u1 = us[i + 1] + (e if i < len(us) - 2 and _inside(us[i + 1] + 0.05, vc) else 0.0)
            v0 = vs[j] - (e if j > 0 and _inside(uc, vs[j] - 0.05) else 0.0)
            v1 = vs[j + 1] + (e if j < len(vs) - 2 and _inside(uc, vs[j + 1] + 0.05) else 0.0)
            _flat(mb, u0, u1, v0, v1, LAWN_Z, "lawn_grass")


def _poly_slab(mb: MeshBuilder, pts, z_bot: float, z_top: float, mat: str) -> None:
    mb.add_quad_3d_thick([(u, v, z_bot) for u, v in pts], z_top - z_bot, mat)


def _lot_and_alley(mb: MeshBuilder) -> None:
    # one L-shaped concrete solid: north permit lot (v 19.9..26.5) + east alley apron (u 11.83..16.8)
    _poly_slab(mb, [(-5.0, 19.9), (5.62, 19.9), (5.62, 17.53), (11.83, 17.53), (11.83, -23.0), (16.8, -23.0),
                    (16.8, 26.5), (-5.0, 26.5)], -0.07, 0.030, "concrete_pad")
    # stall striping (nose-in from W. 4th St.), accessible stall + hatched aisle at the east end
    for u in (-4.80, -2.10, 0.60, 3.30, 6.00, 8.50, 11.50):
        mb.add_box_uv(u - 0.05, u + 0.05, 20.30, 25.70, 0.024, 0.036, "paint_line_white")
    mb.add_box_uv(9.40, 10.60, 22.40, 23.60, 0.024, 0.034, "paint_blue")  # ISA symbol field (stall 8.5..11.5)
    for k in range(7):  # access-aisle hatch u 6.0..8.5
        v0 = 20.6 + k * 0.72
        mb.add_box_uv(6.12, 8.38, v0, v0 + 0.10, 0.024, 0.034, "paint_line_white")
    for uc in (-3.45, -0.75, 1.95, 4.65, 10.0):  # wheel stops at the stall heads
        mb.add_box_uv(uc - 0.85, uc + 0.85, 20.55, 20.75, 0.02, 0.14, "concrete_walk")
    # signs on posts at the lot head (plain panels - no text fabricated)
    for su, mat, h in ((-3.45, "sign_red", 0.45), (1.95, "sign_red", 0.45), (10.0, "paint_blue", 0.45)):
        mb.add_cyl_uv(su, 20.05, 0.0, 2.25, 0.03, 0.03, "galvanized", segs=10)
        mb.add_box_uv(su - 0.15, su + 0.15, 20.09, 20.11, 2.25 - h, 2.25, mat)
    # pole light at the NW corner of the lot
    mb.add_cyl_uv(-4.55, 25.95, 0.0, 0.60, 0.22, 0.22, "concrete_walk", segs=16)
    mb.add_cyl_uv(-4.55, 25.95, 0.58, 6.20, 0.07, 0.05, "alum_dark", segs=12)
    mb.add_box_uv(-4.55, -3.55, 25.90, 26.00, 6.10, 6.18, "alum_dark")
    mb.add_box_uv(-3.85, -3.25, 25.80, 26.10, 5.98, 6.10, "alum_dark")
    mb.add_box_uv(-3.80, -3.30, 25.84, 26.06, 5.96, 5.975, "lamp_shade")


def _alley_services(mb: MeshBuilder) -> None:
    # pad-mount transformers on a gravel pad behind galvanised bollards (ESTIMATED layout)
    mb.add_box_uv(12.40, 15.00, 7.40, 13.00, -0.03, 0.08, "gravel")
    for v0 in (7.80, 10.60):
        mb.add_box_uv(12.80, 14.60, v0, v0 + 2.0, 0.02, 0.18, "concrete_walk")
        mb.add_box_uv(12.95, 14.45, v0 + 0.2, v0 + 1.8, 0.186, 1.45, "transformer_green")
        mb.add_box_uv(12.90, 14.50, v0 + 0.15, v0 + 1.85, 1.458, 1.50, "transformer_green")
        mb.add_box_uv(14.458, 14.476, v0 + 0.45, v0 + 1.55, 0.40, 1.25, "transformer_green")  # cabinet doors
        mb.add_box_uv(14.47, 14.49, v0 + 0.95, v0 + 1.05, 0.80, 0.92, "galvanized")
    for bu, bv in ((15.30, 7.60), (15.30, 9.20), (15.30, 10.80), (15.30, 12.40), (13.70, 7.05), (13.70, 13.35)):
        mb.add_cyl_uv(bu, bv, 0.0, 1.12, 0.085, 0.085, "galvanized", segs=14)
        mb.add_cyl_uv(bu, bv, 1.10, 1.16, 0.085, 0.04, "galvanized", segs=14)
    # brick trash enclosure (3 walls + steel gates) with two dumpsters
    mb.add_box_uv(12.50, 16.50, 18.40, 22.10, -0.05, 0.10, "concrete_walk")
    mb.add_box_uv(12.60, 16.40, 21.80, 22.00, 0.05, 2.00, "brick_revive")
    mb.add_box_uv(12.60, 16.40, 18.50, 18.70, 0.05, 2.00, "brick_revive")
    mb.add_box_uv(16.20, 16.40, 18.706, 21.794, 0.05, 2.00, "brick_revive")
    for a, b in ((18.45, 18.75), (21.75, 22.05)):
        mb.add_box_uv(12.55, 16.45, a, b, 2.006, 2.08, "limestone_trim")
    mb.add_box_uv(16.15, 16.45, 18.756, 21.744, 2.012, 2.075, "limestone_trim")
    for v0, v1 in ((18.72, 20.22), (20.28, 21.78)):  # steel-framed gates (closed)
        mb.add_box_uv(12.62, 12.68, v0, v1, 0.18, 1.90, "charcoal_metal")
        for zb in (0.30, 1.70):
            mb.add_box_uv(12.56, 12.63, v0 + 0.05, v1 - 0.05, zb, zb + 0.06, "iron_black")
    for v0 in (18.95, 20.45):
        mb.add_box_uv(13.20, 15.90, v0, v0 + 1.25, 0.20, 1.30, "transformer_green")
        mb.add_prism_uz([(13.15, 1.31), (15.95, 1.31), (15.95, 1.36), (13.15, 1.50)], v0 - 0.02, v0 + 1.27, "charcoal_metal")
        for cu in (13.40, 15.70):
            mb.add_cyl_uv(cu, v0 + 0.62, 0.09, 0.21, 0.06, 0.06, "rubber_black", segs=10)


def _south_fence(mb: MeshBuilder) -> None:
    """2.4 m galvanised louvred screen along v -21.6 with returns to the south wall (gsv_05/06 frame edge; ESTIMATED)."""
    vf, ua, ub = -21.60, -10.50, 11.70
    mb.add_box_uv(-10.50, 11.90, -20.30, -18.812, -0.05, 0.036, "concrete_walk")  # walk along the south wall
    mb.add_box_uv(-10.44, 11.64, -21.54, -20.306, -0.05, 0.05, "mulch")
    for k in range(14):
        z = 0.16 + k * 0.158
        mb.add_prism_vz([(vf - 0.05, z), (vf + 0.05, z + 0.06), (vf + 0.05, z + 0.085), (vf - 0.05, z + 0.025)], ua, ub + 0.05, "galvanized")
        for uu in (ua, ub):
            mb.add_prism_uz([(uu - 0.05, z + 0.003), (uu + 0.05, z + 0.063), (uu + 0.05, z + 0.088), (uu - 0.05, z + 0.028)], vf + 0.055, -18.81, "galvanized")
    mb.add_box_uv(ua - 0.04, ub + 0.09, vf - 0.03, vf + 0.03, 2.40, 2.46, "galvanized")
    mb.add_box_uv(ua - 0.04, ua + 0.04, vf + 0.04, -18.81, 2.394, 2.454, "galvanized")
    mb.add_box_uv(ub - 0.04, ub + 0.04, vf + 0.04, -18.81, 2.394, 2.454, "galvanized")
    nb = 9
    for k in range(nb + 1):
        u = ua + (ub + 0.05 - ua) * k / nb
        mb.add_box_uv(u - 0.05, u + 0.05, vf - 0.065, vf + 0.065, -0.05, 2.50, "galvanized")
    for uu in (ua, ub):
        for vv in (-20.20, -18.95):
            mb.add_box_uv(uu - 0.065, uu + 0.065, vv - 0.05, vv + 0.05, -0.05, 2.50, "galvanized")
    for lu in (-4.0, 5.0):  # pole lights inside the fence
        mb.add_cyl_uv(lu, -21.05, 0.04, 4.25, 0.06, 0.045, "alum_dark", segs=12)
        mb.add_box_uv(lu - 0.20, lu + 0.20, -21.20, -20.90, 4.20, 4.32, "alum_dark")
        mb.add_box_uv(lu - 0.17, lu + 0.17, -21.17, -20.93, 4.18, 4.195, "lamp_shade")
    # campus blue-light emergency phone outside the SW fence corner
    mb.add_box_uv(-11.20, -10.40, -22.40, -21.75, -0.05, 0.10, "concrete_walk")
    mb.add_cyl_uv(-10.80, -22.08, 0.05, 2.65, 0.15, 0.15, "paint_blue", segs=16)
    mb.add_cyl_uv(-10.80, -22.08, 2.62, 2.95, 0.10, 0.10, "lamp_shade", segs=16)
    mb.add_cyl_uv(-10.80, -22.08, 2.93, 3.02, 0.16, 0.12, "paint_blue", segs=16)
    mb.add_box_uv(-10.86, -10.74, -22.245, -22.225, 1.20, 1.55, "stainless_satin")


def _front(mb: MeshBuilder) -> None:
    # front walks: Russell St. -> tower stair, and the branch to the side steps of the sixth-bay entry
    _poly_slab(mb, [(-24.0, 2.45), (-24.0, 0.55), (-15.4, 0.55), (-15.4, -2.15), (-13.0, -2.15), (-13.0, -0.95),
                    (-14.2, -0.95), (-14.2, 0.55), (-13.30, 0.55), (-13.30, 2.45)], -0.06, 0.042, "concrete_walk")
    # pavilion planter wall (brick + limestone cap) and mulch bed in front of the garden-level windows
    mb.add_box_uv(-23.60, -23.30, -20.90, -3.90, -0.05, 0.58, "brick_revive")
    mb.add_box_uv(-23.66, -23.24, -20.96, -3.84, 0.586, 0.66, "limestone_trim")
    mb.add_box_uv(-23.294, -22.39, -20.90, -3.90, -0.05, 0.05, "mulch")
    mb.add_box_uv(-22.40, -11.012, -20.90, -19.288, -0.05, 0.04, "mulch")  # south of the pavilion
    # north foundation bed between the house and the lot, terrace beds
    mb.add_box_uv(-5.0, 5.612, 18.78, 19.885, -0.05, 0.05, "mulch")
    mb.add_box_uv(-12.80, -11.64, 3.90, 18.90, -0.05, 0.05, "mulch")
    mb.add_box_uv(-22.40, -11.53, -5.545, -4.30, -0.05, 0.04, "mulch")
    # concrete splash blocks under the downspouts
    for u0, u1, v0, v1 in ((-14.85, -14.55, -5.537, -4.92), (-11.85, -11.55, -5.537, -4.92), (-16.15, -15.85, -19.90, -19.31)):
        mb.add_box_uv(u0, u1, v0, v1, -0.02, 0.075, "concrete_walk")
    for u0, u1, v0, v1 in ((-4.65, -4.35, -19.40, -18.806), (4.95, 5.25, -19.40, -18.806)):
        mb.add_box_uv(u0, u1, v0, v1, 0.0, 0.065, "concrete_walk")


def _foliage(fol: MeshBuilder) -> None:
    for (u, v, h, r, s) in ((-18.6, 11.6, 9.5, 3.6, 1041), (-19.2, 22.6, 8.2, 3.1, 1042), (-16.8, -3.2, 6.0, 1.8, 1043)):
        add_organic_tree_uv(fol, u, v, LAWN_Z, height=h, crown_r=r, seed=s)
    k = 0
    for v in [-20.2 + 1.35 * i for i in range(13)]:
        add_organic_shrub_uv(fol, -22.85, v, 0.05, r=0.42, h=0.55, seed=200 + k)
        k += 1
    for u in (-4.2, -2.6, 3.0, 4.6):
        add_organic_shrub_uv(fol, u, 19.35, 0.05, r=0.45, h=0.70, seed=300 + k)
        k += 1
    for v in (5.0, 7.0, 9.6, 12.2, 14.4, 16.8):
        add_organic_shrub_uv(fol, -12.23, v, 0.05, r=0.48, h=0.78, seed=400 + k)
        k += 1
    for u in (-21.4, -19.6, -17.8, -13.0):
        add_organic_shrub_uv(fol, u, -4.92, 0.05, r=0.45, h=0.62, seed=500 + k)
        k += 1
    for u in (-8.0, -4.0, 0.0, 4.0, 8.0):
        add_organic_shrub_uv(fol, u, -20.92, 0.05, r=0.40, h=0.55, seed=600 + k)
        k += 1


def build_site(mb_site: MeshBuilder, mb_foliage: MeshBuilder) -> None:
    _lawn(mb_site)
    _lot_and_alley(mb_site)
    _alley_services(mb_site)
    _south_fence(mb_site)
    _front(mb_site)
    _foliage(mb_foliage)
    _ = math
