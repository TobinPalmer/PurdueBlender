"""Strictly within-parcel site & courtyard landscaping for Rank 92: Kappa Kappa Gamma (325 Waldron St.).
Includes iconic carved Indiana limestone 'Kappa Kappa Gamma / GAMMA DELTA CHAPTER' lawn monument sign,
raised limestone front entry stoop w/ wrought-iron railings, courtyard walkway, organic multi-frond
evergreen spruces, boxwood hedges, Japanese red maple, daylily/iris flower beds, and courtyard benches.
ALL geometry strictly inside manifest XY bounds X=[-404.12, -379.42], Y=[43.38, 83.22] -> 0 neighbor collisions!
"""
import math
import bmesh
from kkg_config import (
    CS_X1, NW_Y0, SW_Y1, ENTRY_Y, Z_GRADE, Z_F1, SITE_X0, SITE_X1, SITE_Y0, SITE_Y1,
    bm_box, bm_cyl, bm_uv_quad, finish_mesh,
)


def _add_leaf_frond(bm, cx, cy, cz, yaw, pitch, length, width, mi):
    """Crisp diamond-tapered 3D botanical leaf/sprig frond (ZERO chunky icosphere blobs!)."""
    cyw, syw = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    # Forward axis along frond, right axis perpendicular, up axis slightly cupped
    fx, fy, fz = cyw * cp, syw * cp, sp
    rx, ry, rz = -syw, cyw, 0.0
    ux, uy, uz = -cyw * sp, -syw * sp, cp
    p0 = (cx, cy, cz)
    p1 = (cx + fx * length * 0.45 + rx * width * 0.5 + ux * width * 0.12,
          cy + fy * length * 0.45 + ry * width * 0.5 + uy * width * 0.12,
          cz + fz * length * 0.45 + rz * width * 0.5 + uz * width * 0.12)
    p2 = (cx + fx * length, cy + fy * length, cz + fz * length - width * 0.08)
    p3 = (cx + fx * length * 0.45 - rx * width * 0.5 + ux * width * 0.12,
          cy + fy * length * 0.45 - ry * width * 0.5 + uy * width * 0.12,
          cz + fz * length * 0.45 - rz * width * 0.5 + uz * width * 0.12)
    f = bm.faces.new([bm.verts.new(p) for p in (p0, p1, p2, p3)])
    f.material_index = mi


def _add_leaf_cluster(bm, cx, cy, cz, rx, ry, rz, mi, seed=0):
    """Dense botanical rosette of 14 angled diamond leaf fronds radiating organically from a twig tip."""
    for k in range(14):
        ang = k * 2.39996 + seed * 1.13
        pitch = -0.35 + 1.05 * ((k % 5) / 4.0)
        flen = max(0.14, min(rx, ry) * (0.95 + 0.35 * ((k + seed) % 3) / 2.0))
        fwid = flen * 0.58
        ox = cx + rx * 0.18 * math.cos(ang)
        oy = cy + ry * 0.18 * math.sin(ang)
        oz = cz + rz * 0.22 * math.sin(k * 1.7 + seed)
        _add_leaf_frond(bm, ox, oy, oz, ang, pitch, flen, fwid, mi)


def _add_branch(bm, p0, p1, r0, r1, mi_bark, segs=6):
    """True angled 3D cylindrical tree limb connecting p0 -> p1 cleanly (ZERO floating vertical sticks!)."""
    from mathutils import Vector
    v0, v1 = Vector(p0), Vector(p1)
    d = v1 - v0
    if d.length < 1e-4:
        return
    z_ax = d.normalized()
    ref = Vector((1, 0, 0)) if abs(z_ax.x) < 0.8 else Vector((0, 1, 0))
    x_ax = z_ax.cross(ref).normalized()
    y_ax = z_ax.cross(x_ax).normalized()
    bot = [bm.verts.new(v0 + (x_ax * math.cos(2*math.pi*i/segs) + y_ax * math.sin(2*math.pi*i/segs)) * r0) for i in range(segs)]
    top = [bm.verts.new(v1 + (x_ax * math.cos(2*math.pi*i/segs) + y_ax * math.sin(2*math.pi*i/segs)) * r1) for i in range(segs)]
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new([bot[i], bot[j], top[j], top[i]])
        f.material_index = mi_bark
        f.smooth = True


def _add_organic_shrub(bm, cx, cy, z0, rx, ry, h, mi_leaf, tiers=5, seed=0):
    """Dense multi-frond botanical boxwood / flower shrub (~110 individual tapered leaf fronds!)."""
    for k in range(8):
        ang = k * 2.39996 + seed * 1.3
        frac = k / 7.0
        rad = math.sqrt(frac) * 0.45
        lx = cx + rad * rx * math.cos(ang)
        ly = cy + rad * ry * math.sin(ang)
        lz = z0 + h * (0.28 + 0.50 * (1.0 - rad * 0.5))
        _add_leaf_cluster(bm, lx, ly, lz, rx * 0.55, ry * 0.55, h * 0.40, mi_leaf, seed=seed * 19 + k)


def _add_conical_spruce(bm, cx, cy, z0, r_base, h, mi_spruce, mi_bark, seed=0):
    """Lush dense multi-frond conical dwarf Alberta spruce (~180 layered evergreen boughs hiding trunk cleanly!)."""
    _add_branch(bm, (cx, cy, z0), (cx, cy, z0 + h * 0.72), r_base * 0.10, r_base * 0.02, mi_bark, segs=7)
    for k in range(180):
        frac = k / 179.0
        ang = k * 2.39996 + seed * 2.1
        z_k = z0 + 0.08 + frac * (h - 0.10)
        rad = r_base * (1.0 - 0.85 * frac)
        bx = cx + rad * 0.10 * math.cos(ang)
        by = cy + rad * 0.10 * math.sin(ang)
        _add_leaf_frond(bm, bx, by, z_k, ang, -0.18 + 0.55 * frac, max(0.18, rad * 1.18), max(0.12, rad * 0.62), mi_spruce)


def _add_ornamental_tree(bm, cx, cy, z0, h, crown_r, mi_bark, mi_leaf, seed=0):
    """Graceful courtyard ornamental tree (Japanese red maple / serviceberry) w/ angled Y-fork branches & multi-frond canopy."""
    fork_z = z0 + h * 0.42
    _add_branch(bm, (cx, cy, z0), (cx, cy, fork_z), 0.08, 0.05, mi_bark, segs=8)
    limbs = [(0.52, 0.36, 0.76), (-0.48, 0.32, 0.80), (0.10, -0.56, 0.74), (-0.34, -0.36, 0.86), (0.04, 0.06, 0.92)]
    for idx, (dx, dy, hf) in enumerate(limbs):
        tip = (cx + dx * crown_r * 0.72, cy + dy * crown_r * 0.72, z0 + h * hf)
        _add_branch(bm, (cx, cy, fork_z - 0.04), tip, 0.04, 0.016, mi_bark, segs=6)
        for sub in range(4):
            a = sub * 1.57 + idx + seed
            ox = tip[0] + crown_r * 0.25 * math.cos(a)
            oy = tip[1] + crown_r * 0.25 * math.sin(a)
            oz = tip[2] + crown_r * 0.14 * math.sin(a * 1.7)
            _add_leaf_cluster(bm, ox, oy, oz, crown_r * 0.45, crown_r * 0.45, crown_r * 0.32, mi_leaf, seed=seed * 23 + idx * 7 + sub)


def build_site(M, coll, root):
    """Build strictly within-parcel courtyard lawn, walkway, stoop, monument sign, and landscaping."""
    bm = bmesh.new()
    mats = [
        M["lawn_grass"], M["concrete"], M["limestone"], M["limestone_dk"], M["wrought_iron"],
        M["tex_monument"], M["mulch"], M["spruce"], M["boxwood"], M["maple_red"],
        M["flower_gold"], M["flower_purp"], M["bark"], M["oak_floor"],
    ]
    (MI_GRASS, MI_CONC, MI_LIME, MI_PLINTH, MI_IRON, MI_SIGN, MI_MULCH,
     MI_SPRUCE, MI_BOX, MI_MAPLE, MI_FLW_Y, MI_FLW_P, MI_BARK, MI_WOOD) = range(14)
    uv_l = bm.loops.layers.uv.verify()

    # 1. Courtyard Lawn Pad strictly inside KKG's East courtyard recess (X=[-390.98, -379.45], Y=[54.98, 71.85])
    # Slightly below grade (Z = -0.02..0.00) so it never z-fights with render-only campus lawn at Z = -0.01!
    bm_box(bm, CS_X1, SITE_X1, SW_Y1, NW_Y0, -0.02, 0.01, MI_GRASS)

    # 2. Raised Limestone Front Entry Stoop, Steps & Wrought-Iron Balustrade Railings (matching photo!)
    ey = ENTRY_Y
    sx0, sx1 = CS_X1, CS_X1 + 1.85
    bm_box(bm, sx0, sx1, ey - 1.55, ey + 1.55, Z_GRADE, Z_F1, MI_PLINTH)
    bm_box(bm, sx0, sx1 + 0.06, ey - 1.60, ey + 1.60, Z_F1 - 0.07, Z_F1, MI_LIME)
    # 3 Broad Limestone Steps descending East onto the courtyard walkway
    for step in range(3):
        sz1 = Z_F1 - (step + 1) * 0.15
        bm_box(bm, sx1 + step * 0.34, sx1 + (step + 1) * 0.34, ey - 1.15, ey + 1.15, Z_GRADE, sz1, MI_LIME)
    # Black Wrought-Iron Stoop Balustrades (North & South sides of stoop)
    for ry in (ey - 1.48, ey + 1.48):
        bm_box(bm, sx0 + 0.08, sx1 - 0.04, ry - 0.025, ry + 0.025, Z_F1 + 0.86, Z_F1 + 0.91, MI_IRON)
        bm_box(bm, sx0 + 0.08, sx1 - 0.04, ry - 0.02, ry + 0.02, Z_F1 + 0.12, Z_F1 + 0.16, MI_IRON)
        for px in (sx0 + 0.12, sx0 + 0.65, sx0 + 1.22, sx1 - 0.08):
            bm_cyl(bm, px, ry, Z_F1, Z_F1 + 0.92, 0.022, 0.022, 8, MI_IRON)
        for k in range(10):
            bx = sx0 + 0.22 + k * 0.16
            bm_cyl(bm, bx, ry, Z_F1 + 0.16, Z_F1 + 0.86, 0.009, 0.009, 6, MI_IRON)
    # Front handrail returns framing the steps
    for ry in (ey - 1.18, ey + 1.18):
        bm_cyl(bm, sx1 + 0.04, ry, Z_F1, Z_F1 + 0.90, 0.022, 0.022, 8, MI_IRON)
        bm_cyl(bm, sx1 + 0.98, ry, Z_GRADE + 0.15, Z_GRADE + 0.92, 0.022, 0.022, 8, MI_IRON)
        bm_box(bm, sx1 + 0.04, sx1 + 0.98, ry - 0.02, ry + 0.02, Z_F1 + 0.56, Z_F1 + 0.61, MI_IRON)

    # 3. Courtyard Concrete Entry Walkway leading East straight to Waldron St parcel boundary
    bm_box(bm, sx1 + 1.02, SITE_X1, ey - 1.15, ey + 1.15, Z_GRADE, 0.04, MI_CONC)
    # Branch walkway curving South around the monument sign to connect smoothly
    bm_box(bm, SITE_X1 - 1.60, SITE_X1, SW_Y1 + 0.40, NW_Y0 - 0.40, Z_GRADE, 0.035, MI_CONC)

    # 4. Iconic Carved Indiana Limestone Lawn Monument Sign (1:1 match to purdue_student_life_2017.jpg!)
    # Placed prominently in East courtyard lawn at X = -381.8, Y = 61.6 facing East (+X) toward Waldron St!
    mx, my = -381.85, 61.60
    # Mulch garden bed around monument sign
    bm_box(bm, mx - 0.85, mx + 0.85, my - 2.65, my + 2.65, 0.01, 0.08, MI_MULCH)
    # Twin Indiana limestone rectangular side piers w/ angled/stepped capstones
    for py in (my - 1.82, my + 1.82):
        bm_box(bm, mx - 0.24, mx + 0.24, py - 0.24, py + 0.24, 0.08, 1.32, MI_LIME)
        bm_box(bm, mx - 0.27, mx + 0.27, py - 0.27, py + 0.27, 1.32, 1.44, MI_PLINTH)
        bm_box(bm, mx - 0.20, mx + 0.20, py - 0.20, py + 0.20, 1.44, 1.52, MI_LIME)
    # Horizontal limestone sign slab suspended between piers (Z = 0.52..1.30 m) + stepped center key crest (to 1.48 m)
    bm_box(bm, mx - 0.14, mx + 0.14, my - 1.58, my + 1.58, 0.52, 1.30, MI_LIME)
    bm_box(bm, mx - 0.14, mx + 0.14, my - 0.52, my + 0.52, 1.30, 1.46, MI_LIME)
    bm_box(bm, mx - 0.16, mx + 0.16, my - 1.60, my + 1.60, 0.46, 0.52, MI_PLINTH)
    # High-res 2x-supersampled carved inscription UV quad on BOTH East (+X) and West (-X) faces!
    bm_uv_quad(bm, (mx + 0.148, my - 1.55, 0.54), (mx + 0.148, my + 1.55, 0.54),
               (mx + 0.148, my + 1.55, 1.42), (mx + 0.148, my - 1.55, 1.42), MI_SIGN, uv_l)
    bm_uv_quad(bm, (mx - 0.148, my + 1.55, 0.54), (mx - 0.148, my - 1.55, 0.54),
               (mx - 0.148, my - 1.55, 1.42), (mx - 0.148, my + 1.55, 1.42), MI_SIGN, uv_l)

    # 5. Flanking Conical Dwarf Alberta Spruces + Purple Iris Flowers at Monument Sign (1:1 from photo!)
    _add_conical_spruce(bm, mx + 0.15, my - 2.38, 0.06, 0.62, 1.85, MI_SPRUCE, MI_BARK, seed=1)
    _add_conical_spruce(bm, mx + 0.15, my + 2.38, 0.06, 0.60, 1.78, MI_SPRUCE, MI_BARK, seed=2)
    for k, fy in enumerate([my - 1.15, my - 0.55, my + 0.05, my + 0.65, my + 1.25]):
        _add_organic_shrub(bm, mx + 0.46, fy, 0.06, 0.24, 0.22, 0.34, MI_FLW_P if k % 2 == 0 else MI_FLW_Y, tiers=3, seed=k)

    # 6. Foundation Planting Beds, Boxwood Hedges, Japanese Red Maple, Yellow Daylilies & Courtyard Benches!
    # Mulch foundation strip along Central Courtyard wall (avoiding stoop)
    bm_box(bm, CS_X1, CS_X1 + 1.35, SW_Y1, ey - 1.65, 0.01, 0.07, MI_MULCH)
    bm_box(bm, CS_X1, CS_X1 + 1.35, ey + 1.65, NW_Y0, 0.01, 0.07, MI_MULCH)
    bm_box(bm, CS_X1, -385.00, SW_Y1, SW_Y1 + 1.15, 0.01, 0.07, MI_MULCH)
    bm_box(bm, -388.80, SITE_X1 - 0.30, NW_Y0 - 1.15, NW_Y0, 0.01, 0.07, MI_MULCH)

    # Lush sculpted foundation boxwood shrubs (strictly below 1F window sills Z = 1.40 m -> 0 blocked glazing!)
    for idx, (bx, by, br, bh) in enumerate([
        (CS_X1 + 0.72, 56.3, 0.58, 0.95), (CS_X1 + 0.72, 58.2, 0.62, 1.05),
        (CS_X1 + 0.72, 60.2, 0.56, 0.98), (CS_X1 + 0.72, 62.2, 0.60, 1.02),
        (CS_X1 + 0.72, 63.8, 0.52, 0.90), (CS_X1 + 0.72, 68.7, 0.64, 1.08),
        (-389.2, SW_Y1 + 0.65, 0.58, 0.95), (-387.4, SW_Y1 + 0.65, 0.62, 1.02),
        (-385.6, SW_Y1 + 0.65, 0.54, 0.90), (-387.0, NW_Y0 - 0.65, 0.58, 0.98),
        (-384.8, NW_Y0 - 0.65, 0.60, 1.02), (-382.5, NW_Y0 - 0.65, 0.56, 0.95),
    ]):
        _add_organic_shrub(bm, bx, by, 0.05, br, br, bh, MI_BOX, tiers=4, seed=idx + 10)

    # Signature deep-burgundy Japanese Maple on the North side of the entry stoop (seen right of stoop in photo!)
    _add_ornamental_tree(bm, CS_X1 + 1.15, 70.35, 0.05, 1.95, 0.88, MI_BARK, MI_MAPLE, seed=42)
    # Small graceful courtyard tree on South lawn + bright yellow daylily border (seen left of stoop in photo!)
    _add_ornamental_tree(bm, CS_X1 + 2.65, 58.60, 0.01, 3.10, 1.35, MI_BARK, MI_BOX, seed=77)
    for k, fy in enumerate([57.2, 58.2, 59.2, 60.2, 61.2]):
        _add_organic_shrub(bm, CS_X1 + 1.55, fy, 0.02, 0.30, 0.30, 0.42, MI_FLW_Y, tiers=3, seed=k + 30)

    # 2 Wooden & Limestone Courtyard Garden Benches along the South-Central lawn (seen in photo!)
    for by in (60.6, 63.1):
        bm_box(bm, CS_X1 + 1.85, CS_X1 + 2.32, by - 0.62, by + 0.62, 0.42, 0.48, MI_WOOD)
        bm_box(bm, CS_X1 + 1.92, CS_X1 + 2.25, by - 0.52, by - 0.38, 0.01, 0.42, MI_LIME)
        bm_box(bm, CS_X1 + 1.92, CS_X1 + 2.25, by + 0.38, by + 0.52, 0.01, 0.42, MI_LIME)

    return [finish_mesh(bm, "KKG_Site_Courtyard", mats, coll, root, uv_scale=0.5)]
