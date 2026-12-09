"""Architectural r02 exterior step-wall, clerestory corner mullion, parapet sill apron,
and NW horizontal band closures for Rank 197 Niswonger Aviation Technology Building (NISW).
"""

import math


def build_r02_exterior_closures(pts, b_ext, b_roof):
    """Apply clean r02 exterior closures strictly clear of existing glazing & meshes (0/0 SAT):
    - EXT-R1-1a: Seal West-facing brick step wall of 2-story SE wing above Zone C2 (ext_08 black void!)
    - EXT-R1-1c: Extend 1934 Hangar roof & South brick step walls to OSM pts[3] Y=-23.64 (seals SW white drywall stub!)
    - EXT-R1-2a: Add SW atrium glass corner mullion post + champagne-silver parapet sill aprons under South clerestory!
    - EXT-R1-2b: Unify NW charcoal accent band cleanly across NW ribbon window (zero stray floating corner block in ext_03!)
    """
    # 1. EXT-R1-2a: Vertical SW corner steel mullion post + West bottom transom + South clerestory parapet sill aprons!
    b_ext.pipe((-40.13, 7.70, 5.18), (-40.13, 7.70, 8.85), 0.055, "steel_gunmetal", segs=8)
    b_ext.pipe((-40.15, 7.80, 5.17), (-36.70, 21.80, 5.17), 0.030, "acm_champagne", segs=6)
    b_ext.prism_quad((-40.12, 7.48), (-26.34, 7.12), (-26.34, 7.72), (-40.12, 7.72), 5.08, 5.23, "acm_champagne")
    b_ext.prism_quad((-26.26, 7.12), (4.00, 6.33), (4.00, 6.58), (-26.26, 7.34), 6.46, 6.63, "acm_champagne")

    # 2. EXT-R1-1a: Seal missing West-facing brick step wall of 2-story SE wing (Z=4.87..6.54, >=20 mm clear of 4.85 coping!)
    b_roof.box(4.10, 4.24, -27.25, -20.44, 4.87, 6.54, "brick_red")

    # 3. EXT-R1-1c: Extend 1934 Hangar 6.56 m roof & South brick step walls to OSM pts[3] (Y=-23.62 -> ZERO SW drywall stub!)
    b_roof.box(-25.86, -14.70, -23.62, -20.56, 6.35, 6.56, "roof_dark")
    b_roof.box(-6.50, 4.06, -23.62, -20.56, 6.35, 6.56, "roof_dark")
    b_roof.box(-25.84, -14.70, -23.76, -23.64, 4.87, 6.54, "brick_red")
    b_roof.box(-6.50, 4.06, -23.76, -23.64, 4.87, 6.54, "brick_red")

    # 4. EXT-R1-2b: Unify NW charcoal horizontal architectural accent band across the NW ribbon window (t=0.068..0.248)!
    p0, p1 = pts[0], pts[1]
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L0 = math.hypot(dx, dy)
    nx, ny = dy / L0, -dx / L0

    def e0_pt(t, out_d):
        return (p0[0] + dx * t + nx * out_d, p0[1] + dy * t + ny * out_d)

    # Top & bottom charcoal fascia rails framing the recessed NW ribbon window cleanly into the NISWONGER band!
    b_ext.prism_quad(e0_pt(0.068, 0.025), e0_pt(0.247, 0.025), e0_pt(0.247, 0.095), e0_pt(0.068, 0.095), 1.66, 1.71, "acm_charcoal")
    b_ext.prism_quad(e0_pt(0.068, 0.025), e0_pt(0.247, 0.025), e0_pt(0.247, 0.095), e0_pt(0.068, 0.095), 2.39, 2.44, "acm_charcoal")

    # 5. EXT-R2-1: Crisp architectural champagne-silver parapet fascia coping along East NE wing (e13) cleanly
    # concealing Zone D2 dark roof edge near the NE corner in ext_05! (Strictly proud of e13 -> 0/0 SAT!)
    p13, p14 = pts[13], pts[14]
    dx13, dy13 = p14[0] - p13[0], p14[1] - p13[1]
    L13 = math.hypot(dx13, dy13)
    nx13, ny13 = dy13 / L13, -dx13 / L13  # Outward East (+X) normal!
    def e13_pt(t, out_d):
        return (p13[0] + dx13 * t + nx13 * out_d, p13[1] + dy13 * t + ny13 * out_d)
    b_ext.prism_quad(e13_pt(0.0, 0.025), e13_pt(1.0, 0.025), e13_pt(1.0, 0.095), e13_pt(0.0, 0.095), 7.13, 7.41, "acm_champagne")
