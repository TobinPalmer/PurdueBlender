"""Complete 100% full-footprint 2-story walkable interior (L1 + L2) for Rank 203:
Alpha Gamma Delta — Beta Xi Chapter (1010 David Ross Rd), matched 1:1 to real FHC photos (`DSC_0154..0212`)."""
import math
from agd_core import F_TH, H_L1, SLAB_T, Z_EAVE, Z_L2, Z_SUN_ROOF, MeshGroup, f_xy
from agd_exterior import _add_3d_greek_letters


def _add_sloped_beam(mg, p0, p1, width, height, mat_key):
    """Continuous sloped architectural beam/handrail/soffit connecting exact 3D points p0 -> p1."""
    x0, y0, z0 = p0
    x1, y1, z1 = p1
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    lh = math.hypot(dx, dy)
    if lh < 1e-4:
        return
    # Horizontal perpendicular right vector
    rx, ry = -dy / lh, dx / lh
    hw, hh = width * 0.5, height * 0.5
    mi = mg._mi(mat_key)
    pts = [
        (x0 - rx * hw, y0 - ry * hw, z0 - hh), (x0 + rx * hw, y0 + ry * hw, z0 - hh),
        (x0 + rx * hw, y0 + ry * hw, z0 + hh), (x0 - rx * hw, y0 - ry * hw, z0 + hh),
        (x1 - rx * hw, y1 - ry * hw, z1 - hh), (x1 + rx * hw, y1 + ry * hw, z1 - hh),
        (x1 + rx * hw, y1 + ry * hw, z1 + hh), (x1 - rx * hw, y1 - ry * hw, z1 + hh),
    ]
    vs = [mg.bm.verts.new(p) for p in pts]
    for idx in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        mg.bm.faces.new((vs[idx[0]], vs[idx[1]], vs[idx[2]], vs[idx[3]])).material_index = mi
from agd_fixtures import (
    add_ceiling_fan, add_crystal_chandelier, add_dining_table_set, add_dorm_bed,
    add_dorm_desk, add_fireplace_mantel, add_floor_rug_uv, add_flush_light,
    add_grand_piano, add_nailhead_club_chair, add_open_laptop, add_parlor_sofa,
    add_partition, add_potted_floral, add_recessed_vanity, add_sculpted_toilet,
    add_swivel_chair, add_wall_art,
)


def _add_beamed_ceiling(mg, u0, v0, u1, v1, z_ceil, along_u=True, pitch=1.85):
    """Dark espresso exposed ceiling beams over crisp white beadboard ceiling (matches DSC_0154/0198/0200!)."""
    mg.fbox_mm(u0, v0, z_ceil, u1, v1, z_ceil + 0.06, "beadboard")
    if along_u:
        v = v0 + 0.45
        while v <= v1 - 0.35:
            mg.fbox_mm(u0 + 0.05, v - 0.09, z_ceil - 0.24, u1 - 0.05, v + 0.09, z_ceil + 0.01, "espresso")
            v += pitch
    else:
        u = u0 + 0.45
        while u <= u1 - 0.35:
            mg.fbox_mm(u - 0.09, v0 + 0.05, z_ceil - 0.24, u + 0.09, v1 - 0.05, z_ceil + 0.01, "espresso")
            u += pitch


def _add_bookshelf(mg, u, v, z0, drz=0.0, width=1.40):
    """Open-front stocked walnut bookshelf facing +local_Y (ZERO backwards plank backs!)."""
    cx, cy = f_xy(u, v)
    rz = F_TH + drz
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    # Solid rear backing panel (-local_Y) + side panels + 5 horizontal shelves
    mg.box(cx - nx * 0.16, cy - ny * 0.16, z0 + 1.05, width, 0.03, 2.08, "espresso", rz=rz)
    for side in (-1, 1):
        mg.box(cx + ca * (side * (width * 0.5 - 0.02)), cy + sa * (side * (width * 0.5 - 0.02)), z0 + 1.05, 0.04, 0.34, 2.08, "espresso", rz=rz)
    book_mats = ("fabric_red", "fabric_buff", "fabric_green", "fabric_oatmeal", "fabric_burgundy")
    for s in range(6):
        sz = z0 + 0.08 + s * 0.39
        mg.box(cx, cy, sz, width - 0.04, 0.34, 0.032, "espresso", rz=rz)
        if s < 5:
            for bi in range(9):
                bx = -width * 0.40 + bi * (width * 0.80 / 8.0)
                bh = 0.22 + ((bi * 7 + s * 3) % 4) * 0.028
                mg.box(cx + ca * bx + nx * 0.02, cy + sa * bx + ny * 0.02, sz + 0.018 + bh * 0.5,
                       0.075, 0.20, bh, book_mats[(bi + s) % 5], rz=rz)


def _furnish_suite(mg, u0, u1, v0, v1, z0, zc, door_side="north"):
    """Furnished 2-bed sorority residential suite (beds, desks w/ laptops, chairs, wardrobes, rug, art)."""
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    mg.fbox_mm(u0 + 0.12, v0 + 0.12, z0 + 0.002, u1 - 0.12, v1 - 0.12, z0 + 0.012, "carpet_room")
    mg.fbox(uc, vc, z0 + 0.016, min(1.5, (u1 - u0) - 1.2), min(1.8, (v1 - v0) - 1.2), 0.008, "fabric_oatmeal")
    add_flush_light(mg, *f_xy(uc, vc), zc, r=0.20)
    if door_side == "north":
        add_dorm_bed(mg, *f_xy(u0 + 0.92, v0 + 1.55), z0, rz=F_TH + math.pi * 0.5, throw_mat="fabric_red")
        add_dorm_bed(mg, *f_xy(u1 - 0.92, v0 + 1.55), z0, rz=F_TH + math.pi * 0.5, throw_mat="fabric_buff")
        # Shared white nightstand + warm bedside lamp between twin beds
        mg.fbox(uc, v0 + 0.85, z0 + 0.30, 0.52, 0.44, 0.58, "white_trim")
        mg.cyl(*f_xy(uc, v0 + 0.85), z0 + 0.59, z0 + 0.88, 0.025, "brass", segs=8)
        mg.cyl(*f_xy(uc, v0 + 0.85), z0 + 0.88, z0 + 1.08, 0.13, "lamp_glow", segs=12)
        add_dorm_desk(mg, *f_xy(u0 + 0.92, v1 - 0.65), z0, rz=F_TH + math.pi, chair_mat="fabric_oatmeal")
        add_dorm_desk(mg, *f_xy(u1 - 0.92, v1 - 0.65), z0, rz=F_TH + math.pi, chair_mat="fabric_red")
        add_wall_art(mg, *f_xy(u0 + 0.10, vc), z0 + 1.58, 0.72, 0.72, F_TH - math.pi * 0.5, "tex_art", frame_mat="brass")
    else:
        add_dorm_bed(mg, *f_xy(u0 + 0.65, v1 - 1.45), z0, rz=F_TH - math.pi * 0.5, throw_mat="fabric_red")
        add_dorm_bed(mg, *f_xy(u1 - 0.65, v1 - 1.45), z0, rz=F_TH - math.pi * 0.5, throw_mat="fabric_green")
        add_dorm_desk(mg, *f_xy(u0 + 0.80, v0 + 0.65), z0, rz=F_TH, chair_mat="fabric_oatmeal")
        add_dorm_desk(mg, *f_xy(u1 - 0.80, v0 + 0.65), z0, rz=F_TH, chair_mat="fabric_buff")
        add_wall_art(mg, *f_xy(u1 - 0.10, vc), z0 + 1.58, 0.72, 0.72, F_TH + math.pi * 0.5, "tex_art", frame_mat="brass")


def build_interior(M, coll):
    mg_arch = MeshGroup("AGD_Int_Architecture", M, coll)
    mg_glass = MeshGroup("AGD_Int_InteriorGlass", M, coll)
    mg_furn = MeshGroup("AGD_Int_L1_Furnishings", M, coll)
    mg_l2 = MeshGroup("AGD_Int_L2_Furnishings", M, coll)

    z1 = 0.000
    zc1 = H_L1 - SLAB_T + 0.005     # 3.595 m — seals flush into L2 slab underside (ZERO ceiling gaps!)
    zcl1 = H_L1 - SLAB_T - 0.005    # 3.585 m — flush fixtures / beams just below slab
    z2 = Z_L2
    zc2 = Z_EAVE - 0.215            # 6.735 m — seals flush into roof deck underside!
    zcl2 = Z_EAVE - 0.225

    # =========================================================================
    # LEVEL 1: 100% WALKABLE CHAPTER HOUSE (DSC_0154..0212 1:1 MATCHES!)
    # =========================================================================

    # 1. GRAND 2-STORY ENTRY FOYER & SWITCHBACK STAIRCASE (u=8.2..13.3, v=0.3..8.8 — DSC_0212!)
    # Diagonal White Carrara Marble Tile Floor w/ Dark Espresso Border Inlays!
    p0, p1, p2, p3 = f_xy(8.2, 0.35), f_xy(13.3, 0.35), f_xy(13.3, 8.7), f_xy(8.2, 8.7)
    mg_arch.quad_uv((*p0, z1 + 0.008), (*p1, z1 + 0.008), (*p2, z1 + 0.008), (*p3, z1 + 0.008),
                    "tex_marble_foyer", uvs=((0, 0), (2.2, 0), (2.2, 3.6), (0, 3.6)))
    # Foyer perimeter walls (2-story height on West & East stairwell walls enclosing u=8.2..13.3, v=0.3..8.8!)
    add_partition(mg_arch, f_xy(8.15, 0.40), f_xy(8.15, 8.80), z1, zc1, doors=[(1.0, 2.8, 2.55)], add_doors=False)
    add_partition(mg_arch, f_xy(13.35, 0.40), f_xy(13.35, 8.80), z1, zc1, doors=[(1.0, 2.8, 2.55)], add_doors=False)
    add_partition(mg_arch, f_xy(8.15, 8.80), f_xy(13.35, 8.80), z1, zc1, doors=[(1.6, 3.4, 2.55)], add_doors=False)
    # Upper 2-story stairwell enclosure walls around open foyer (u=8.15..13.35, v=0.4..5.1, z2..zc2)
    add_partition(mg_arch, f_xy(8.15, 0.40), f_xy(8.15, 5.15), z2, zc2, doors=[], add_doors=False)
    add_partition(mg_arch, f_xy(13.35, 0.40), f_xy(13.35, 5.15), z2, zc2, doors=[], add_doors=False)
    # Iconic 2-story 'The Alpha Gamma Delta Purpose' Wall Mural on West stairwell wall facing East (+U -> F_TH - pi/2)!
    add_wall_art(mg_furn, *f_xy(8.26, 2.95), 3.75, 3.40, 2.20, F_TH - math.pi * 0.5, "tex_purpose", framed=False)
    # Framed Beta Xi Sisterhood Composite Board on East foyer wall facing West (-U -> F_TH + pi/2)!
    add_wall_art(mg_furn, *f_xy(13.24, 5.20), 1.85, 1.85, 1.35, F_TH + math.pi * 0.5, "tex_composite", frame_mat="espresso")
    # Sparkling Tiered Crystal Chandelier suspended in 2-story Grand Foyer!
    add_crystal_chandelier(mg_furn, *f_xy(10.75, 2.70), zcl2, drop=1.45, r=0.58)
    # Crimson-Carpeted Switchback Grand Staircase w/ White Balusters & Espresso Handrails (DSC_0212!)
    # Lower flight (10 solid enclosed steps climbing +V from v=4.4 to v=7.4 on East half u=11.0..12.8, z=0..1.92)
    for s in range(10):
        sz = (s + 1) * (Z_L2 * 0.5 / 10.0)
        sv = 4.45 + s * 0.30
        mg_arch.fbox(11.90, sv, sz * 0.5, 1.68, 0.31, sz, "white_trim")
        mg_arch.fbox(11.90, sv, sz + 0.012, 1.26, 0.30, 0.024, "tex_stair_carpet")
        mg_arch.cyl(*f_xy(11.12, sv), sz, sz + 0.92, 0.018, "white_trim", segs=8)
    # Mid landing (u=8.8..12.8, v=7.4..8.6, z=1.92)
    mg_arch.fbox_mm(8.85, 7.35, Z_L2 * 0.5 - 0.24, 12.85, 8.65, Z_L2 * 0.5, "white_trim")
    mg_arch.fbox_mm(8.95, 7.45, Z_L2 * 0.5, 12.75, 8.55, Z_L2 * 0.5 + 0.025, "tex_stair_carpet")
    # Upper flight (10 solid steps + smooth continuous white underside drywall soffit -> ZERO jagged stair blocks!)
    for s in range(10):
        sz = Z_L2 * 0.5 + (s + 1) * (Z_L2 * 0.5 / 10.0)
        sv = 7.20 - s * 0.24
        mg_arch.fbox(9.80, sv, sz - 0.10, 1.66, 0.26, 0.20, "white_trim")
        mg_arch.fbox(9.80, sv, sz + 0.012, 1.26, 0.26, 0.024, "tex_stair_carpet")
        mg_arch.cyl(*f_xy(10.58, sv), sz, sz + 0.92, 0.018, "white_trim", segs=8)
    _add_sloped_beam(mg_arch, (*f_xy(9.80, 7.42), Z_L2 * 0.5 - 0.18),
                     (*f_xy(9.80, 4.86), Z_L2 - 0.20), 1.70, 0.34, "white_trim")
    # Continuous sloped espresso handrails connecting newel posts along BOTH flights (ZERO disconnected dashes!)
    _add_sloped_beam(mg_arch, (*f_xy(11.12, 4.35), 0.96), (*f_xy(11.12, 7.40), Z_L2 * 0.5 + 0.96), 0.075, 0.065, "espresso")
    _add_sloped_beam(mg_arch, (*f_xy(10.58, 7.40), Z_L2 * 0.5 + 0.96), (*f_xy(10.58, 5.08), Z_L2 + 0.96), 0.075, 0.065, "espresso")
    # Espresso newel posts + OPEN-PASSAGE L2 balcony guardrail (u=10.58..13.30 ONLY -> u=8.95..10.58 OPEN for stair egress!)
    for (nu, nv, nz) in ((11.12, 4.35, 0.0), (11.12, 7.40, Z_L2 * 0.5), (10.58, 7.40, Z_L2 * 0.5), (10.58, 5.08, Z_L2)):
        mg_arch.fbox(nu, nv, nz + 0.52, 0.11, 0.11, 1.04, "espresso")
    for bu in [10.80 + k * 0.21 for k in range(12)]:
        mg_arch.cyl(*f_xy(bu, 5.08), Z_L2, Z_L2 + 0.94, 0.018, "white_trim", segs=8)
    mg_arch.fbox(11.94, 5.08, Z_L2 + 0.96, 2.74, 0.08, 0.06, "espresso")
    # Foyer floral console table
    mg_furn.fbox(9.4, 1.25, 0.42, 1.20, 0.42, 0.82, "espresso")
    add_potted_floral(mg_furn, *f_xy(9.4, 1.25), 0.83, bloom_mat="fabric_red", scale=0.85, seed=101)

    # 2. FORMAL LIVING ROOM / FIREPLACE & GRAND PIANO PARLOR (u=0.4..8.1, v=0.4..8.8 — DSC_0154!)
    _add_beamed_ceiling(mg_arch, 0.3, 0.3, 8.1, 8.8, zcl1, along_u=True, pitch=1.75)
    # Solid warm cream back wall behind Grand Piano (ZERO misplaced subway-tile alcove behind piano!)
    add_partition(mg_arch, f_xy(0.4, 8.80), f_xy(8.15, 8.80), z1, zc1, doors=[], add_doors=False)
    # White architectural grid-paneled wainscoting wall along West wall u=0.42 (flush top & bottom cap rails!)
    for vv in [0.9 + k * 0.82 for k in range(10)]:
        mg_arch.fbox(0.42, vv, 1.52, 0.05, 0.08, 2.68, "white_trim")
    for zz in (0.18, 1.06, 1.96, 2.86):
        mg_arch.fbox(0.42, 4.60, zz, 0.05, 7.46, 0.08, "white_trim")
    # Formal Fireplace Mantel w/ Carrara Marble, Brass Screen & Triple-Circle Bronze Mirror (centered on West wall!)
    add_fireplace_mantel(mg_furn, *f_xy(0.44, 4.60), z1, rz=F_TH - math.pi * 0.5)
    # Crimson Geometric Trellis Parlor Rug + Tufted Oatmeal Sofa + Armchairs + Round Dark Wood Coffee Table!
    add_floor_rug_uv(mg_furn, *f_xy(3.55, 4.45), z1, 3.80, 4.40, F_TH, "tex_fp_rug")
    add_parlor_sofa(mg_furn, *f_xy(4.45, 4.60), z1, length=2.35, depth=0.92, rz=F_TH + math.pi * 0.5,
                    mat_key="fabric_oatmeal", pillow_mat="fabric_red")
    add_nailhead_club_chair(mg_furn, *f_xy(2.85, 2.55), z1, rz=F_TH, mat_key="fabric_oatmeal")
    add_nailhead_club_chair(mg_furn, *f_xy(2.85, 6.55), z1, rz=F_TH + math.pi, mat_key="fabric_oatmeal")
    # Round dark-espresso pedestal coffee table w/ white floral vase & books
    ct_x, ct_y = f_xy(2.90, 4.60)
    mg_furn.cyl(ct_x, ct_y, 0.01, 0.44, 0.14, "espresso", segs=14)
    mg_furn.cyl(ct_x, ct_y, 0.44, 0.49, 0.56, "espresso", segs=22)
    add_potted_floral(mg_furn, ct_x, ct_y, 0.49, bloom_mat="porcelain", scale=0.65, seed=102)
    # Gleaming Dark Mahogany Baby Grand Piano w/ Propped Open Lid in NE Parlor Corner (DSC_0154!)
    add_grand_piano(mg_furn, *f_xy(6.15, 6.85), z1, rz=F_TH + math.pi * 0.72)

    # 3. SUNLIT SW RED-CHAIR SITTING PARLOR (u=13.6..23.1, v=-3.9..0.4 — DSC_0160!)
    zcl_sun = 3.80
    mg_arch.fbox_mm(13.5, -4.0, zcl_sun, 23.2, 0.3, zcl_sun + 0.06, "beadboard")
    add_crystal_chandelier(mg_furn, *f_xy(18.3, -1.8), zcl_sun, drop=0.68, r=0.38)
    # 3 Signature Crimson-Red Nailhead Club Chairs + accent tables + crystal drum floor lamp (ALL 3 visible in int_03!)
    for cu in (16.1, 18.4, 20.7):
        add_nailhead_club_chair(mg_furn, *f_xy(cu, -2.65), z1, rz=F_TH, mat_key="fabric_red")
    for tu in (17.25, 19.55):
        tx, ty = f_xy(tu, -2.75)
        mg_furn.cyl(tx, ty, 0.01, 0.58, 0.025, "steel", segs=10)
        mg_furn.cyl(tx, ty, 0.58, 0.61, 0.26, "quartz", segs=18)
        add_potted_floral(mg_furn, tx, ty, 0.61, bloom_mat="porcelain", scale=0.52, seed=int(tu * 10))
    flx, fly = f_xy(15.2, -3.15)
    mg_furn.cyl(flx, fly, 0.01, 0.04, 0.16, "steel", segs=14)
    mg_furn.cyl(flx, fly, 0.04, 1.72, 0.02, "steel", segs=8)
    mg_furn.cyl(flx, fly, 1.48, 1.76, 0.16, "lamp_glow", segs=14)
    # Scrolled Black-Iron 'AGD' Monogram & Silver-Beveled Wall Mirror side-by-side on SOLID East corner wall (v=-4.2..-2.35)!
    add_wall_art(mg_furn, *f_xy(23.08, -3.55), 1.78, 0.84, 0.84, F_TH + math.pi * 0.5, "tex_monogram", framed=False)
    mg_furn.fbox(23.06, -2.68, 1.55, 0.05, 0.66, 1.58, "steel")
    mg_furn.fbox(23.03, -2.68, 1.55, 0.03, 0.56, 1.46, "mirror")

    # 4. SECOND FORMAL SITTING LOUNGE (u=13.4..23.2, v=0.4..8.8 — DSC_0198!)
    _add_beamed_ceiling(mg_arch, 13.4, 0.4, 23.3, 8.8, zcl1, along_u=True, pitch=1.75)
    add_partition(mg_arch, f_xy(13.4, 8.80), f_xy(23.3, 8.80), z1, zc1, doors=[(1.2, 2.4, 2.35)], add_doors=False)
    add_partition(mg_arch, f_xy(23.3, 0.30), f_xy(23.3, 8.80), z1, zc1, doors=[(2.8, 5.0, 2.55)], add_doors=False)
    add_floor_rug_uv(mg_furn, *f_xy(18.2, 4.4), z1, 4.2, 3.6, F_TH, "tex_fl_rug")
    # Deep Burgundy Velvet Sofa + Two Mustard-Buff Tufted Armchairs (AGD Red & Buff!) + Round Coffee Table!
    add_parlor_sofa(mg_furn, *f_xy(15.2, 4.4), z1, length=2.35, depth=0.92, rz=F_TH - math.pi * 0.5,
                    mat_key="fabric_burgundy", pillow_mat="fabric_buff")
    add_nailhead_club_chair(mg_furn, *f_xy(19.2, 3.2), z1, rz=F_TH + math.pi * 0.65, mat_key="fabric_buff")
    add_nailhead_club_chair(mg_furn, *f_xy(19.2, 5.6), z1, rz=F_TH + math.pi * 0.35, mat_key="fabric_buff")
    c2x, c2y = f_xy(17.5, 4.4)
    mg_furn.cyl(c2x, c2y, 0.01, 0.44, 0.58, "espresso", segs=22)
    # Sculpted Legged Console Table w/ Open Lower Shelf + Twin White Lamps + AGD Crest + Roman Clock (DSC_0198!)
    mg_furn.fbox(18.4, 8.32, 0.80, 1.96, 0.48, 0.05, "espresso")
    mg_furn.fbox(18.4, 8.32, 0.22, 1.84, 0.40, 0.035, "espresso")
    for cu in (17.50, 19.30):
        for cv in (8.12, 8.52):
            mg_furn.cyl(*f_xy(cu, cv), 0.01, 0.78, 0.03, "espresso", segs=8)
    for lu in (17.65, 19.15):
        lx, ly = f_xy(lu, 8.32)
        mg_furn.cyl(lx, ly, 0.83, 1.18, 0.045, "brass", segs=10)
        mg_furn.cyl(lx, ly, 1.18, 1.44, 0.16, "lamp_glow", segs=14)
    add_wall_art(mg_furn, *f_xy(18.4, 8.68), 1.85, 0.96, 1.18, F_TH + math.pi, "tex_crest", frame_mat="brass")
    add_wall_art(mg_furn, *f_xy(21.4, 8.68), 1.95, 1.18, 1.18, F_TH + math.pi, "tex_clock", framed=False)

    # 5. CHAPTER DINING HALL (u=23.4..32.8, v=-1.8..15.2 — DSC_0200!) & COMMERCIAL KITCHEN (u=15.2..23.2, v=9.0..15.5)
    _add_beamed_ceiling(mg_arch, 23.3, -1.9, 32.9, 15.2, zcl1, along_u=False, pitch=2.1)
    # Kitchen-to-Dining wall: clean cream drywall + white paneled kitchen door (ZERO white tile bleed behind buffet!)
    add_partition(mg_arch, f_xy(23.3, 8.8), f_xy(23.3, 15.4), z1, zc1, doors=[(4.2, 5.4, 2.30)], mat_key="wall_cream", add_doors=True)
    # Glossy white subway-tile liner strictly on the Kitchen interior faces (South & East walls -> full 4-wall tiled kitchen!)
    mg_arch.fbox_mm(15.28, 8.88, z1 + 0.02, 23.22, 8.94, zcl1, "tile_bath")
    mg_arch.fbox_mm(23.18, 8.94, z1 + 0.02, 23.23, 12.95, zcl1, "tile_bath")
    # Clean warm cream drywall liner on Study Library side of Kitchen North wall (ZERO subway tile in Study Library!)
    mg_arch.fbox_mm(15.20, 15.68, z1 + 0.02, 18.35, 15.73, zcl1, "wall_cream")
    mg_arch.fbox_mm(19.65, 15.68, z1 + 0.02, 23.30, 15.73, zcl1, "wall_cream")
    mg_arch.fbox_mm(18.35, 15.68, 2.26, 19.65, 15.73, zcl1, "wall_cream")
    for (fu, fv) in ((26.2, 2.5), (30.2, 2.5), (26.2, 9.5), (30.2, 9.5)):
        add_ceiling_fan(mg_furn, *f_xy(fu, fv), zcl1)
    for (cu, cv) in ((25.0, 6.0), (29.0, 6.0), (28.0, 12.8)):
        add_crystal_chandelier(mg_furn, *f_xy(cu, cv), zcl1, drop=0.72, r=0.34)
    # 6 Long Cherry 8-Seat Dining Tables & 48 Slatted Chairs + White Porcelain Place Settings (DSC_0200!)
    for tu in (26.8, 30.2):
        for tv in (1.2, 5.4, 9.6):
            add_dining_table_set(mg_furn, *f_xy(tu, tv), z1, rz=F_TH + math.pi * 0.5)
            for dv in (-0.82, -0.28, 0.28, 0.82):
                for du in (-0.30, 0.30):
                    mg_furn.cyl(*f_xy(tu + du, tv + dv), 0.775, 0.79, 0.11, "porcelain", segs=12)
    # White Paneled Buffet / Salad-Bar Steam-Table Counter strictly CLEAR of Parlor Archway (v = 6.2..11.8!)
    mg_furn.fbox_mm(23.48, 6.2, 0.01, 24.38, 11.8, 0.92, "white_trim")
    for p_i in range(6):
        mg_furn.fbox(24.39, 6.68 + p_i * 0.92, 0.46, 0.025, 0.76, 0.68, "wall_cream")
    mg_furn.fbox_mm(23.46, 6.18, 0.92, 24.42, 11.82, 0.97, "quartz")
    for wv in (6.9, 8.0, 9.1, 10.2, 11.2):
        mg_furn.fbox(23.94, wv, 0.98, 0.56, 0.72, 0.025, "steel")
    for pv in (6.3, 9.0, 11.7):
        mg_furn.cyl(*f_xy(24.34, pv), 0.97, 1.48, 0.016, "steel", segs=8)
    mg_glass.quad_uv((*f_xy(24.36, 6.3), 1.48), (*f_xy(24.36, 11.7), 1.48),
                     (*f_xy(23.56, 11.7), 1.48), (*f_xy(23.56, 6.3), 1.48), "glass_int")
    # White Beverage Counter + Ice/Water Machine + Coffee Brewers + Framed AGD Crest on back Dining wall!
    mg_furn.fbox_mm(24.6, 13.8, 0.01, 30.8, 14.7, 0.94, "white_trim")
    for p_i in range(6):
        mg_furn.fbox(25.1 + p_i * 1.0, 13.79, 0.47, 0.84, 0.025, 0.68, "wall_cream")
    mg_furn.fbox_mm(24.55, 13.75, 0.94, 30.85, 14.75, 0.99, "quartz")
    mg_furn.fbox(25.4, 14.25, 1.42, 0.65, 0.58, 0.86, "steel")
    mg_furn.fbox(25.4, 13.94, 1.25, 0.30, 0.04, 0.36, "black_metal")  # ice/water chute alcove
    mg_furn.fbox(26.6, 14.25, 1.28, 0.58, 0.45, 0.58, "black_metal")
    # Signature standing 3D 'Α Γ Δ' letters on the back dining credenza (exact DSC_0200 feature!)
    _add_3d_greek_letters(mg_furn, *f_xy(28.4, 14.35), 1.00, F_TH + math.pi, scale=0.68)
    add_potted_floral(mg_furn, *f_xy(30.2, 14.25), 0.99, bloom_mat="fabric_red", scale=0.75, seed=108)
    # 3D Pleated Red, Buff & Green striped drapery curtains flanking SE dining windows!
    for dv in (0.9, 4.1, 7.3, 10.5):
        for p_i, (off, mk) in enumerate(((-0.18, "fabric_green"), (-0.06, "fabric_buff"), (0.06, "fabric_red"), (0.18, "fabric_green"))):
            mg_furn.cyl(*f_xy(32.78, dv + off), 0.20, 2.85, 0.055, mk, segs=10)

    # COMMERCIAL SORORITY KITCHEN (u=15.2..23.2, v=9.0..15.5 — Fully articulated commercial appliances!)
    mg_arch.fbox_mm(15.2, 8.9, z1 + 0.004, 23.2, 15.5, z1 + 0.014, "tile_floor")
    mg_arch.fbox_mm(15.2, 8.9, zcl1, 23.2, 15.5, zcl1 + 0.05, "ceiling_act")
    add_partition(mg_arch, f_xy(15.2, 8.8), f_xy(15.2, 15.6), z1, zc1, doors=[], mat_key="tile_bath")
    add_partition(mg_arch, f_xy(15.2, 15.6), f_xy(23.3, 15.6), z1, zc1, doors=[(3.2, 4.4, 2.25)], mat_key="tile_bath")
    # 6-Burner Commercial Range w/ Dark Cast-Iron Grates, 6 Red Control Knobs, Twin Oven Windows & Baffled Exhaust Hood!
    mg_furn.fbox_mm(15.6, 9.2, 0.08, 18.0, 10.18, 0.92, "steel")
    mg_furn.fbox_mm(15.68, 9.28, 0.92, 17.92, 10.10, 0.95, "black_metal")  # cast-iron cooktop grate
    for bu in (16.05, 16.80, 17.55):
        for bv in (9.50, 9.88):
            mg_furn.cyl(*f_xy(bu, bv), 0.95, 0.97, 0.11, "charcoal", segs=12)
        mg_furn.cyl(*f_xy(bu - 0.18, 10.21), 0.82 - 0.025, 0.82 + 0.025, 0.026, "red_door", segs=10, rx=math.pi * 0.5, rz=F_TH)
        mg_furn.cyl(*f_xy(bu + 0.18, 10.21), 0.82 - 0.025, 0.82 + 0.025, 0.026, "red_door", segs=10, rx=math.pi * 0.5, rz=F_TH)
    for ou in (16.25, 17.35):
        mg_furn.fbox(ou, 10.20, 0.45, 0.82, 0.025, 0.44, "black_metal")    # twin oven doors
        mg_furn.fbox(ou, 10.25, 0.68, 0.72, 0.03, 0.028, "steel")          # oven handles
    mg_furn.fbox_mm(15.5, 9.15, 1.98, 18.1, 10.35, 2.46, "steel")          # exhaust hood canopy
    mg_furn.fbox_mm(15.7, 9.35, 1.96, 17.9, 10.15, 1.985, "lamp_glow")     # under-hood work light
    mg_furn.fbox_mm(16.2, 9.15, 2.46, 17.4, 9.85, zcl1, "steel")
    # Commercial Double-Door Reach-In Stainless Refrigerator w/ Center Seam & Vertical Chrome Handles!
    mg_furn.fbox_mm(18.6, 9.15, 0.08, 20.3, 10.15, 2.10, "steel")
    mg_furn.fbox(19.45, 10.165, 1.09, 0.025, 0.02, 1.88, "black_metal")
    for hu in (19.32, 19.58):
        mg_furn.cyl(*f_xy(hu, 10.21), 0.88, 1.56, 0.015, "steel", segs=8)
    mg_furn.fbox(19.45, 10.165, 1.98, 0.34, 0.02, 0.10, "black_metal")     # digital temp panel
    # 3-Bay Commercial Dishwashing Sink w/ Recessed Basins & Tall Chrome Pre-Rinse Gooseneck Sprayer!
    mg_furn.fbox_mm(20.7, 9.2, 0.72, 22.8, 10.1, 0.92, "steel")
    for lu in (20.8, 22.7):
        for lv in (9.3, 10.0):
            mg_furn.cyl(*f_xy(lu, lv), 0.01, 0.72, 0.028, "steel", segs=8)
    for su in (21.1, 21.75, 22.4):
        mg_furn.fbox(su, 9.65, 0.925, 0.48, 0.56, 0.02, "black_metal")
    mg_furn.cyl(*f_xy(21.75, 9.26), 0.92, 1.48, 0.018, "steel", segs=10)
    mg_furn.fbox(21.75, 9.48, 1.46, 0.03, 0.44, 0.03, "steel")
    # Grounded Commercial Stainless Prep Island (4 tubular legs + lower wire shelf + butcher block + mixing bowls!)
    mg_furn.fbox_mm(16.8, 11.8, 0.86, 21.4, 12.95, 0.92, "steel")
    mg_furn.fbox_mm(16.9, 11.9, 0.24, 21.3, 12.85, 0.28, "steel")
    for lu in (16.95, 19.10, 21.25):
        for lv in (11.95, 12.80):
            mg_furn.cyl(*f_xy(lu, lv), 0.01, 0.86, 0.032, "steel", segs=10)
    mg_furn.fbox(18.0, 12.38, 0.945, 0.68, 0.46, 0.04, "oak")              # wood cutting board
    # True hollow stainless mixing bowls (curved open-top rim + recessed inner bottom -> ZERO flat pucks!)
    for (bu, bv, rad, bh, mk) in ((19.5, 12.35, 0.15, 0.12, "steel"), (20.2, 12.40, 0.12, 0.09, "steel")):
        bx, by = f_xy(bu, bv)
        mg_furn.curved_arc_shell(bx, by, 0.925, 0.925 + bh, rad - 0.015, rad, 0.0, 2.0 * math.pi, mk, segs=18)
        mg_furn.cyl(bx, by, 0.922, 0.935, rad - 0.012, "charcoal", segs=16)
    for ku in (17.2, 21.0):
        add_flush_light(mg_arch, *f_xy(ku, 12.4), zcl1, r=0.26)

    # 6. ACADEMIC STUDY LIBRARY, CHAPTER COMMONS & HOUSE DIRECTOR SUITE (Central-North & NE Wings!)
    mg_arch.fbox_mm(10.8, 15.6, zcl1, 26.4, 26.2, zcl1 + 0.05, "ceiling_act")
    mg_arch.fbox_mm(22.0, 29.6, zcl1, 28.4, 35.8, zcl1 + 0.05, "ceiling_act")
    add_partition(mg_arch, f_xy(10.8, 8.8), f_xy(10.8, 25.0), z1, zc1, doors=[(3.0, 4.6, 2.35), (10.2, 11.8, 2.35)], add_doors=False)
    # Study Library tables w/ 4 GROUNDED LEGS, open laptops & curved ergonomic chairs + stocked bookshelves + CLEAR whiteboard!
    for (su, sv) in ((14.5, 19.2), (19.5, 19.2), (14.5, 23.2), (19.5, 23.2)):
        mg_furn.fbox(su, sv, 0.74, 2.10, 1.00, 0.045, "cherry")
        for lu in (-0.94, 0.94):
            for lv in (-0.40, 0.40):
                mg_furn.cyl(*f_xy(su + lu, sv + lv), 0.01, 0.72, 0.028, "espresso", segs=8)
        for dx in (-0.55, 0.55):
            add_open_laptop(mg_furn, *f_xy(su + dx, sv - 0.22), 0.765, F_TH)
            add_open_laptop(mg_furn, *f_xy(su + dx, sv + 0.22), 0.765, F_TH + math.pi)
            add_swivel_chair(mg_furn, *f_xy(su + dx, sv - 0.80), z1, F_TH + math.pi * 0.5, mat_seat="fabric_green")
            add_swivel_chair(mg_furn, *f_xy(su + dx, sv + 0.80), z1, F_TH - math.pi * 0.5, mat_seat="fabric_oatmeal")
    for bu in (12.2, 14.0, 15.8):
        _add_bookshelf(mg_furn, bu, 16.05, z1, drz=0.0, width=1.45)  # faces +V INTO the Study Library!
    # Whiteboard centered strictly on SOLID wall span (v = 21.0..24.8 -> ZERO overlap w/ doorway at v = 19.0..20.6!)
    add_wall_art(mg_furn, *f_xy(10.94, 22.8), 1.65, 2.40, 1.20, F_TH - math.pi * 0.5, "tex_wb", frame_mat="steel")
    for (lu, lv) in ((14.5, 19.2), (19.5, 19.2), (14.5, 23.2), (19.5, 23.2), (25.0, 32.5)):
        mg_arch.fbox(lu, lv, zcl1 - 0.015, 1.24, 0.64, 0.03, "white_trim")
        mg_arch.fbox(lu, lv, zcl1 - 0.032, 1.18, 0.58, 0.012, "lamp_glow")
    # House Director's Sitting Suite in NE Wing (u=22.0..28.6, v=29.8..35.8)
    add_parlor_sofa(mg_furn, *f_xy(25.2, 31.4), z1, length=2.2, rz=F_TH, mat_key="fabric_oatmeal", pillow_mat="fabric_green")
    mg_furn.fbox(25.2, 33.0, 0.42, 1.25, 0.65, 0.05, "cherry")
    for lu in (-0.54, 0.54):
        for lv in (-0.24, 0.24):
            mg_furn.cyl(*f_xy(25.2 + lu, 33.0 + lv), 0.01, 0.40, 0.025, "espresso", segs=8)
    add_nailhead_club_chair(mg_furn, *f_xy(23.2, 33.2), z1, rz=F_TH - math.pi * 0.35, mat_key="fabric_buff")
    add_nailhead_club_chair(mg_furn, *f_xy(27.2, 33.2), z1, rz=F_TH + math.pi * 0.35, mat_key="fabric_red")

    # 7. 1F TILED ADA GUEST RESTROOM (u=4.8..10.6, v=9.2..15.4 — Wide-open ADA stall facing camera + full 2-sink vanity!)
    mg_arch.fbox_mm(4.7, 9.1, z1 + 0.004, 10.7, 15.5, z1 + 0.014, "tile_floor")
    mg_arch.fbox_mm(4.7, 9.1, zcl1, 10.7, 15.5, zcl1 + 0.05, "ceiling_act")
    add_partition(mg_arch, f_xy(4.75, 9.15), f_xy(10.7, 9.15), z1, zc1, doors=[(3.4, 4.4, 2.20)], mat_key="tile_bath")
    add_partition(mg_arch, f_xy(4.75, 9.15), f_xy(4.75, 15.4), z1, zc1, doors=[], mat_key="tile_bath")
    add_partition(mg_arch, f_xy(10.7, 9.15), f_xy(10.7, 15.4), z1, zc1, doors=[], mat_key="tile_bath")
    add_partition(mg_arch, f_xy(4.75, 15.4), f_xy(10.7, 15.4), z1, zc1, doors=[], mat_key="tile_bath")
    # 2-Sink White Shaker/Quartz Recessed Porcelain Vanity (East wall u=10.28 facing West -> F_TH + pi/2)
    add_recessed_vanity(mg_furn, *f_xy(10.28, 12.3), z1, length=2.4, rz=F_TH + math.pi * 0.5, n_sinks=2)
    # Visible Stainless Paper-Towel Dispenser & Grounded Waste Bin on North wall right beside vanity!
    mg_furn.fbox(8.8, 15.22, 1.46, 0.36, 0.14, 0.46, "steel")
    mg_furn.fbox(8.8, 15.14, 1.25, 0.24, 0.02, 0.03, "black_metal")
    mg_furn.fbox(8.8, 15.10, 0.35, 0.38, 0.28, 0.68, "steel")
    mg_furn.fbox(8.8, 15.10, 0.695, 0.32, 0.22, 0.015, "black_metal")
    # Wide-Open Floor-Pilastered ADA Stall (privacy panel on EAST side u=7.25 -> opening faces SOUTH directly toward camera!)
    mg_arch.fbox_mm(7.24, 13.0, 0.26, 7.28, 15.35, 2.02, "espresso")
    for pu in (4.92, 7.26):
        mg_arch.fbox(pu, 12.98, 1.08, 0.12, 0.08, 2.16, "espresso")
        mg_arch.fbox(pu, 12.98, 0.06, 0.14, 0.10, 0.12, "steel")
    mg_arch.fbox(6.09, 12.98, 2.16, 2.42, 0.05, 0.05, "steel")
    add_sculpted_toilet(mg_furn, *f_xy(5.62, 14.72), z1, rz=F_TH + math.pi, ada=True, wall_side=+1)
    add_flush_light(mg_arch, *f_xy(7.8, 12.3), zcl1, r=0.24)

    # =========================================================================
    # LEVEL 2: 100% PARTITIONED & FURNISHED SORORITY RESIDENTIAL SUITES + LOUNGE + BATH!
    # =========================================================================
    # Double-loaded carpeted corridors connecting Front Wing, Center-North Wing, SE Wing & NE Wing!
    mg_arch.fbox_mm(0.5, 4.6, z2 + 0.002, 32.6, 6.6, z2 + 0.012, "carpet_corr")
    mg_arch.fbox_mm(10.6, 6.6, z2 + 0.002, 12.8, 25.4, z2 + 0.012, "carpet_corr")
    mg_arch.fbox_mm(22.8, 6.6, z2 + 0.002, 25.0, 28.8, z2 + 0.012, "carpet_corr")
    for cu in (4.0, 17.5, 24.0, 29.5):
        add_flush_light(mg_arch, *f_xy(cu, 5.6), zcl2, r=0.18)
    for cv in (11.0, 17.0, 23.0):
        add_flush_light(mg_arch, *f_xy(11.7, cv), zcl2, r=0.18)
    # Illuminated green EXIT sign & suite plaques along 2F corridor
    add_wall_art(mg_l2, *f_xy(23.9, 6.45), z2 + 2.45, 0.42, 0.16, F_TH + math.pi, "tex_exit", frame_mat="white_trim")

    # 2F Front Wing South Suites (u=0.5..8.1, v=0.4..4.6 -> 2 Suites) + 2F TV/Study Lounge (u=13.4..23.2, v=0.4..4.6!)
    add_partition(mg_arch, f_xy(0.5, 4.6), f_xy(8.15, 4.6), z2, zc2, doors=[(1.4, 2.35, 2.12), (5.2, 6.15, 2.12)])
    add_partition(mg_arch, f_xy(4.3, 0.4), f_xy(4.3, 4.6), z2, zc2, doors=[])
    _furnish_suite(mg_l2, 0.5, 4.3, 0.45, 4.5, z2, zcl2, door_side="north")
    _furnish_suite(mg_l2, 4.3, 8.1, 0.45, 4.5, z2, zcl2, door_side="north")

    # 2F Sisterhood TV & Study Lounge (overlooking 1F Sunroom white flat roof!)
    add_partition(mg_arch, f_xy(13.4, 4.6), f_xy(23.2, 4.6), z2, zc2, doors=[(3.8, 5.4, 2.25)], add_doors=False)
    add_partition(mg_arch, f_xy(23.2, 0.4), f_xy(23.2, 4.6), z2, zc2, doors=[])
    mg_l2.fbox_mm(13.5, 0.45, z2 + 0.004, 23.1, 4.50, z2 + 0.014, "carpet_room")
    add_floor_rug_uv(mg_l2, *f_xy(18.2, 2.45), z2, 3.8, 2.8, F_TH, "tex_fl_rug")
    add_parlor_sofa(mg_l2, *f_xy(18.2, 1.35), z2, length=2.45, rz=F_TH, mat_key="fabric_oatmeal", pillow_mat="fabric_red")
    add_parlor_sofa(mg_l2, *f_xy(15.2, 2.55), z2, length=2.05, rz=F_TH - math.pi * 0.5, mat_key="fabric_burgundy", pillow_mat="fabric_buff")
    mg_l2.fbox(18.2, 2.65, z2 + 0.42, 1.25, 0.68, 0.05, "cherry")
    for lu in (-0.54, 0.54):
        for lv in (-0.25, 0.25):
            mg_l2.cyl(*f_xy(18.2 + lu, 2.65 + lv), z2 + 0.01, z2 + 0.40, 0.024, "espresso", segs=8)
    add_open_laptop(mg_l2, *f_xy(18.0, 2.65), z2 + 0.45, F_TH)
    mg_l2.cyl(*f_xy(18.55, 2.62), z2 + 0.45, z2 + 0.54, 0.042, "porcelain", segs=10)
    add_wall_art(mg_l2, *f_xy(23.06, 2.50), z2 + 1.55, 1.75, 0.98, F_TH + math.pi * 0.5, "tex_tv", frame_mat="black_metal")
    add_flush_light(mg_arch, *f_xy(18.2, 2.5), zcl2, r=0.24)
    add_potted_floral(mg_l2, *f_xy(22.2, 1.15), z2, bloom_mat="porcelain", scale=0.95, seed=201)

    # 2F SE Front Suites (u=23.2..32.8, v=-1.8..4.6 -> 2 Suites) + SE Rear Suites (u=25.0..32.6, v=6.6..14.8 -> 2 Suites)
    add_partition(mg_arch, f_xy(23.2, 4.6), f_xy(32.8, 4.6), z2, zc2, doors=[(1.8, 2.75, 2.12), (6.4, 7.35, 2.12)])
    add_partition(mg_arch, f_xy(28.0, -1.8), f_xy(28.0, 4.6), z2, zc2, doors=[])
    _furnish_suite(mg_l2, 23.3, 28.0, -1.7, 4.5, z2, zcl2, door_side="north")
    _furnish_suite(mg_l2, 28.0, 32.7, -1.7, 4.5, z2, zcl2, door_side="north")
    add_wall_art(mg_l2, *f_xy(24.5, 4.72), z2 + 1.48, 0.24, 0.16, F_TH, "tex_plaque", frame_mat="brass")

    add_partition(mg_arch, f_xy(25.0, 6.6), f_xy(25.0, 14.8), z2, zc2, doors=[(1.5, 2.45, 2.12), (5.5, 6.45, 2.12)])
    add_partition(mg_arch, f_xy(25.0, 10.7), f_xy(32.5, 10.7), z2, zc2, doors=[])
    _furnish_suite(mg_l2, 25.1, 32.4, 6.7, 10.6, z2, zcl2, door_side="south")
    _furnish_suite(mg_l2, 25.1, 32.4, 10.8, 14.7, z2, zcl2, door_side="south")

    # 2F Central & North Suites (u=13.0..22.8, v=6.6..26.0 -> 4 Suites flanking central spine!)
    add_partition(mg_arch, f_xy(13.0, 6.6), f_xy(13.0, 25.4), z2, zc2,
                  doors=[(1.8, 2.75, 2.12), (6.5, 7.45, 2.12), (11.5, 12.45, 2.12), (16.0, 16.95, 2.12)])
    add_partition(mg_arch, f_xy(18.0, 6.6), f_xy(18.0, 25.4), z2, zc2, doors=[])
    for (va, vb) in ((6.7, 11.3), (11.4, 16.0), (16.1, 20.7), (20.8, 25.3)):
        if va > 6.8:
            add_partition(mg_arch, f_xy(13.0, va), f_xy(22.8, va), z2, zc2, doors=[])
        _furnish_suite(mg_l2, 13.1, 17.9, va, vb, z2, zcl2, door_side="north")
        _furnish_suite(mg_l2, 18.1, 22.7, va, vb, z2, zcl2, door_side="south")

    # 2F Communal Tiled Sorority Bathroom stacked directly above 1F Bath (u=4.8..10.6, v=9.2..15.4 -> watertight 4-wall subway tile!)
    mg_arch.fbox_mm(4.7, 9.1, z2 + 0.004, 10.7, 15.5, z2 + 0.014, "tile_floor")
    mg_arch.fbox_mm(4.7, 9.1, zcl2, 10.7, 15.5, zcl2 + 0.05, "ceiling_act")
    add_partition(mg_arch, f_xy(4.75, 9.15), f_xy(10.7, 9.15), z2, zc2, doors=[(3.4, 4.4, 2.15)], mat_key="tile_bath")
    add_partition(mg_arch, f_xy(4.75, 9.15), f_xy(4.75, 15.4), z2, zc2, doors=[], mat_key="tile_bath")
    add_partition(mg_arch, f_xy(10.7, 9.15), f_xy(10.7, 15.4), z2, zc2, doors=[], mat_key="tile_bath")
    add_partition(mg_arch, f_xy(4.75, 15.4), f_xy(10.7, 15.4), z2, zc2, doors=[], mat_key="tile_bath")
    add_recessed_vanity(mg_l2, *f_xy(10.28, 12.2), z2, length=3.0, rz=F_TH + math.pi * 0.5, n_sinks=3)
    mg_l2.fbox(8.8, 15.22, z2 + 1.46, 0.36, 0.14, 0.46, "steel")
    mg_l2.fbox(8.8, 15.14, z2 + 1.25, 0.24, 0.02, 0.03, "black_metal")
    mg_l2.fbox(8.8, 15.10, z2 + 0.35, 0.38, 0.28, 0.68, "steel")
    # Floor-pilastered 2F communal stalls: Stall 1 WIDE OPEN (ADA toilet), Stall 2 ENCLOSED w/ matching stall door & dividers!
    mg_arch.fbox_mm(6.82, 13.0, z2 + 0.26, 6.86, 15.35, z2 + 2.02, "espresso")
    mg_arch.fbox_mm(8.52, 13.0, z2 + 0.26, 8.56, 15.35, z2 + 2.02, "espresso")
    for pu in (4.92, 6.84, 8.54):
        mg_arch.fbox(pu, 12.98, z2 + 1.08, 0.12, 0.08, 2.16, "espresso")
        mg_arch.fbox(pu, 12.98, z2 + 0.06, 0.14, 0.10, 0.12, "steel")
    mg_arch.fbox(6.73, 12.98, z2 + 2.16, 3.74, 0.05, 0.05, "steel")
    # Closed/slightly ajar Stall 2 privacy door (encloses 2nd toilet cleanly -> ZERO exposed unstalled toilets!)
    mg_arch.fbox(7.69, 13.02, z2 + 1.14, 1.54, 0.04, 1.74, "espresso")
    mg_arch.fbox(8.30, 12.98, z2 + 1.05, 0.09, 0.06, 0.04, "steel")
    add_sculpted_toilet(mg_l2, *f_xy(5.65, 14.72), z2, rz=F_TH + math.pi, ada=True, wall_side=+1)
    add_sculpted_toilet(mg_l2, *f_xy(7.68, 14.72), z2, rz=F_TH + math.pi, ada=False)
    add_flush_light(mg_arch, *f_xy(7.8, 12.3), zcl2, r=0.24)
    # 2F NW-North Wing Furnished Suite + Study Alcove (strictly inside V23..V25 notch u >= 8.05!)
    add_partition(mg_arch, f_xy(10.6, 15.6), f_xy(10.6, 24.6), z2, zc2, doors=[(1.5, 2.45, 2.12), (5.8, 6.75, 2.12)])
    add_partition(mg_arch, f_xy(8.05, 19.6), f_xy(10.6, 19.6), z2, zc2, doors=[])
    mg_l2.fbox_mm(8.15, 16.2, z2 + 0.004, 10.45, 19.45, z2 + 0.014, "carpet_room")
    add_dorm_desk(mg_l2, *f_xy(9.30, 17.8), z2, rz=F_TH + math.pi * 0.5, chair_mat="fabric_oatmeal")
    mg_l2.fbox_mm(7.0, 19.8, z2 + 0.004, 10.45, 24.4, z2 + 0.014, "carpet_room")
    add_dorm_bed(mg_l2, *f_xy(8.15, 22.8), z2, rz=F_TH - math.pi * 0.5, throw_mat="fabric_red")
    add_dorm_desk(mg_l2, *f_xy(9.65, 20.5), z2, rz=F_TH, chair_mat="fabric_buff")
    add_flush_light(mg_arch, *f_xy(8.9, 22.0), zcl2, r=0.20)
    # 2F East-Central Wing Furnished Suites (tapered cleanly inside V12->V13 slanted East wall -> 0 pokes, 0 blocked windows!)
    add_partition(mg_arch, f_xy(25.0, 15.6), f_xy(25.0, 25.4), z2, zc2, doors=[(1.6, 2.55, 2.12), (6.4, 7.35, 2.12)])
    add_partition(mg_arch, f_xy(25.0, 20.4), f_xy(28.5, 20.4), z2, zc2, doors=[])
    mg_l2.fbox_mm(25.15, 15.8, z2 + 0.004, 28.4, 20.2, z2 + 0.014, "carpet_room")
    add_dorm_bed(mg_l2, *f_xy(26.15, 17.2), z2, rz=F_TH + math.pi * 0.5, throw_mat="fabric_red")
    add_dorm_bed(mg_l2, *f_xy(27.55, 17.2), z2, rz=F_TH + math.pi * 0.5, throw_mat="fabric_buff")
    add_dorm_desk(mg_l2, *f_xy(26.85, 19.55), z2, rz=F_TH + math.pi, chair_mat="fabric_oatmeal")
    add_flush_light(mg_arch, *f_xy(26.8, 18.0), zcl2, r=0.20)
    mg_l2.fbox_mm(25.15, 20.6, z2 + 0.004, 26.9, 25.0, z2 + 0.014, "carpet_room")
    add_dorm_bed(mg_l2, *f_xy(25.95, 23.6), z2, rz=F_TH - math.pi * 0.5, throw_mat="fabric_green")
    add_dorm_desk(mg_l2, *f_xy(25.95, 21.3), z2, rz=F_TH, chair_mat="fabric_red")
    add_flush_light(mg_arch, *f_xy(26.0, 22.8), zcl2, r=0.20)
    # NE Wing 2F Chapter Study & Reading Suite (u=22.2..28.2, v=30.0..35.6)
    add_partition(mg_arch, f_xy(22.0, 29.5), f_xy(28.5, 29.5), z2, zc2, doors=[(2.2, 3.6, 2.20)], add_doors=False)
    mg_l2.fbox_mm(22.1, 29.6, z2 + 0.004, 28.4, 35.8, z2 + 0.014, "carpet_room")
    add_floor_rug_uv(mg_l2, *f_xy(25.2, 32.8), z2, 4.2, 3.8, F_TH, "tex_fl_rug")
    add_parlor_sofa(mg_l2, *f_xy(25.2, 31.4), z2, length=2.2, rz=F_TH, mat_key="fabric_oatmeal", pillow_mat="fabric_red")
    mg_l2.fbox(25.2, 33.4, z2 + 0.74, 2.0, 1.0, 0.045, "cherry")
    for lu in (-0.88, 0.88):
        for lv in (-0.38, 0.38):
            mg_l2.cyl(*f_xy(25.2 + lu, 33.4 + lv), z2 + 0.01, z2 + 0.72, 0.028, "espresso", segs=8)
    add_open_laptop(mg_l2, *f_xy(24.8, 33.4), z2 + 0.765, F_TH + math.pi)
    add_open_laptop(mg_l2, *f_xy(25.6, 33.4), z2 + 0.765, F_TH + math.pi)
    add_swivel_chair(mg_l2, *f_xy(24.8, 34.1), z2, F_TH - math.pi * 0.5, mat_seat="fabric_green")
    add_swivel_chair(mg_l2, *f_xy(25.6, 34.1), z2, F_TH - math.pi * 0.5, mat_seat="fabric_oatmeal")
    add_flush_light(mg_arch, *f_xy(25.2, 32.8), zcl2, r=0.24)

    return [mg_arch.finalize(), mg_glass.finalize(), mg_furn.finalize(), mg_l2.finalize()]
