"""Complete 100% full-footprint 2-story walkable cooperative house interior (L1 + L2) for Rank 211:
Circle Pines Cooperative (massing_house_301841609_c6c9ac4, 1000 David Ross Rd, Est. 1939)."""
import math
from cp_core import F_TH, H_L1, SLAB_T, Z_L2, Z_ROOF, MeshGroup, f_xy
from cp_fixtures import (
    add_brick_fireplace, add_club_chair, add_coop_dining_table, add_dorm_bed,
    add_floor_rug_uv, add_flush_light, add_leather_sofa, add_open_laptop,
    add_partition, add_pool_table, add_recessed_vanity, add_sculpted_toilet,
    add_sloped_beam, add_study_desk, add_swivel_chair, add_upright_piano, add_wall_art,
)


def _add_bookshelf(mg, u, v, z0, drz=0.0, width=1.40):
    """Open-front stocked walnut bookshelf facing +local_Y."""
    cx, cy = f_xy(u, v)
    rz = F_TH + drz
    ca, sa = math.cos(rz), math.sin(rz)
    nx, ny = -sa, ca
    mg.box(cx - nx * 0.16, cy - ny * 0.16, z0 + 1.00, width, 0.03, 1.98, "walnut", rz=rz)
    for side in (-1, 1):
        mg.box(cx + ca * (side * (width * 0.5 - 0.02)), cy + sa * (side * (width * 0.5 - 0.02)),
               z0 + 1.00, 0.04, 0.34, 1.98, "walnut", rz=rz)
    bmats = ("fabric_blue", "fabric_pine", "fabric_gold", "fabric_cream", "leather_brown")
    for s in range(6):
        sz = z0 + 0.08 + s * 0.36
        mg.box(cx, cy, sz, width - 0.04, 0.34, 0.03, "walnut", rz=rz)
        if s < 5:
            for bi in range(8):
                bx = -width * 0.38 + bi * (width * 0.76 / 7.0)
                bh = 0.21 + ((bi * 5 + s * 3) % 4) * 0.025
                mg.box(cx + ca * bx + nx * 0.02, cy + sa * bx + ny * 0.02, sz + 0.016 + bh * 0.5,
                       0.075, 0.20, bh, bmats[(bi + s) % 5], rz=rz)


def _furnish_suite(mg, u0, u1, v0, v1, z0, zc, orient="sw"):
    """Furnished 2-bed Circle Pines cooperative member suite (oak beds, desks w/ laptops, art, flush light)."""
    uc, vc = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    du, dv = u1 - u0, v1 - v0
    mg.fbox_mm(u0 + 0.12, v0 + 0.12, z0 + 0.002, u1 - 0.12, v1 - 0.12, z0 + 0.012, "carpet_room")
    add_floor_rug_uv(mg, *f_xy(uc, vc), z0, min(2.2, du - 1.0), min(2.4, dv - 1.2), F_TH, "tex_rug")
    add_flush_light(mg, *f_xy(uc, vc), zc, r=0.22)
    if orient == "sw":
        # Beds perpendicular to SW window wall (v0), articulated 2-drawer nightstand + desks near corridor wall (v1)!
        add_dorm_bed(mg, *f_xy(u0 + 0.85, v0 + 1.48), z0, rz=F_TH + math.pi * 0.5, throw_mat="fabric_blue")
        add_dorm_bed(mg, *f_xy(u1 - 0.85, v0 + 1.48), z0, rz=F_TH + math.pi * 0.5, throw_mat="fabric_pine")
        # Articulated 2-drawer oak nightstand w/ brass knobs & warm bedside lamp!
        mg.fbox(uc, v0 + 0.82, z0 + 0.30, 0.52, 0.44, 0.56, "oak")
        for dz in (0.19, 0.41):
            mg.fbox(uc, v0 + 1.045, z0 + dz, 0.44, 0.025, 0.17, "walnut")
            mg.sphere(*f_xy(uc, v0 + 1.068), z0 + dz, 0.018, 0.018, 0.018, "brass", segs=8, rings=6)
        mg.cyl(*f_xy(uc, v0 + 0.82), z0 + 0.58, z0 + 0.84, 0.024, "brass", segs=8)
        mg.cyl(*f_xy(uc, v0 + 0.82), z0 + 0.84, z0 + 1.04, 0.13, "lamp_glow", segs=12)
        if dv > 4.2:
            add_study_desk(mg, *f_xy(u0 + 1.15, v1 - 0.58), z0, rz=F_TH + math.pi, chair_mat="fabric_blue")
            add_study_desk(mg, *f_xy(u1 - 1.15, v1 - 0.58), z0, rz=F_TH + math.pi, chair_mat="fabric_pine")
        else:
            add_study_desk(mg, *f_xy(uc, v1 - 0.58), z0, rz=F_TH + math.pi, chair_mat="fabric_blue")
        add_wall_art(mg, *f_xy(u0 + 0.12, vc), z0 + 1.56, 0.68, 0.68, F_TH - math.pi * 0.5, "tex_pennant", frame_mat="walnut")
    elif orient == "west":
        # Beds along West outer window bay (u0), desks toward East corridor (u1)!
        add_dorm_bed(mg, *f_xy(u0 + 1.45, v0 + 0.92), z0, rz=F_TH, throw_mat="fabric_blue")
        add_dorm_bed(mg, *f_xy(u0 + 1.45, v1 - 0.92), z0, rz=F_TH, throw_mat="fabric_pine")
        add_study_desk(mg, *f_xy(u1 - 1.15, v0 + 1.15), z0, rz=F_TH + math.pi * 0.5, chair_mat="fabric_blue")
        add_study_desk(mg, *f_xy(u1 - 1.15, v1 - 1.15), z0, rz=F_TH + math.pi * 0.5, chair_mat="fabric_pine")
        add_wall_art(mg, *f_xy(uc, v0 + 0.12), z0 + 1.56, 0.68, 0.68, F_TH, "tex_pennant", frame_mat="walnut")
    else:
        # East wing suites (windows along u1, corridor along u0)
        add_dorm_bed(mg, *f_xy(u1 - 1.45, v0 + 0.92), z0, rz=F_TH + math.pi, throw_mat="fabric_pine")
        add_dorm_bed(mg, *f_xy(u1 - 1.45, v1 - 0.92), z0, rz=F_TH + math.pi, throw_mat="fabric_gold")
        add_study_desk(mg, *f_xy(u0 + 1.15, v0 + 1.15), z0, rz=F_TH - math.pi * 0.5, chair_mat="fabric_pine")
        add_study_desk(mg, *f_xy(u0 + 1.15, v1 - 1.15), z0, rz=F_TH - math.pi * 0.5, chair_mat="fabric_blue")
        add_wall_art(mg, *f_xy(uc, v1 - 0.12), z0 + 1.56, 0.68, 0.68, F_TH + math.pi, "tex_pennant", frame_mat="walnut")


def build_interior(M, coll):
    mg_arch = MeshGroup("CP_Int_Architecture", M, coll)
    mg_l1 = MeshGroup("CP_Int_L1_Furnishings", M, coll)
    mg_l2 = MeshGroup("CP_Int_L2_Furnishings", M, coll)

    z1 = 0.000
    zc1 = Z_L2 - SLAB_T + 0.006   # 3.016 m — seals flush into L2 floor slab underside!
    zcl1 = Z_L2 - SLAB_T - 0.005  # 3.005 m
    z2 = Z_L2
    zc2 = Z_ROOF - 0.235          # 6.315 m — seals flush into TPO roof underside!
    zcl2 = Z_ROOF - 0.245         # 6.305 m

    # =========================================================================
    # LEVEL 1: COMPLETE COOPERATIVE HOUSE COMMONS + COMMERCIAL KITCHEN + SUITES
    # =========================================================================

    # 1. MAIN ENTRY FOYER, TROPHY VESTIBULE & SWITCHBACK STAIRCASE (u=-15.2..-4.0, v=-8.4..+2.0)
    mg_arch.fbox_mm(-15.22, -8.42, z1 + 0.003, -3.98, 1.96, z1 + 0.014, "slate_foyer")
    # Partition separating Foyer from North Living Room (v=+2.00 -> wide open archway into Living Room!)
    add_partition(mg_arch, f_xy(-18.70, 2.00), f_xy(-8.20, 2.00), z1, zc1, doors=[(4.2, 6.6, 2.35)], add_doors=False)
    # Partition separating Foyer from SW Rec/Study Wings (v=-8.45 -> wide open archways!)
    add_partition(mg_arch, f_xy(-15.25, -8.45), f_xy(-3.95, -8.45), z1, zc1, doors=[(1.4, 3.2, 2.30), (7.6, 9.4, 2.30)], add_doors=False)
    # Heritage Walnut & Brass Plaque mounted flush on SOLID North Foyer wall w/ grounded Walnut Console, Plant & Brass Lamp!
    add_wall_art(mg_l1, *f_xy(-10.25, 1.88), 1.76, 1.72, 1.08, F_TH + math.pi, "tex_heritage", frame_mat="brass")
    mg_l1.fbox(-10.25, 1.62, 0.78, 1.56, 0.40, 0.05, "walnut")
    mg_l1.fbox(-10.25, 1.62, 0.22, 1.46, 0.34, 0.035, "walnut")
    for du in (-0.70, 0.70):
        for dv in (-0.15, 0.15):
            mg_l1.cyl(*f_xy(-10.25 + du, 1.62 + dv), 0.01, 0.76, 0.024, "walnut", segs=8)
    mg_l1.cyl(*f_xy(-10.75, 1.62), 0.805, 1.04, 0.10, "porcelain", segs=12, r_top=0.13)
    mg_l1.add_shrub(*f_xy(-10.75, 1.62), 1.02, rx=0.18, ry=0.18, rz=0.26, mat_key="pine_mid", seed=77)
    mg_l1.cyl(*f_xy(-9.75, 1.62), 0.805, 1.08, 0.032, "brass", segs=10)
    mg_l1.cyl(*f_xy(-9.75, 1.62), 1.08, 1.28, 0.12, "lamp_glow", segs=12)
    # Active Members House Composite Board on South Foyer wall facing North (+V)!
    add_wall_art(mg_l1, *f_xy(-10.2, -8.32), 1.62, 1.65, 1.24, F_TH, "tex_composite", frame_mat="walnut")
    # Foyer Oak Trophy Display Console directly beneath composite board
    mg_l1.fbox(-10.2, -7.95, 0.42, 1.85, 0.42, 0.84, "walnut")
    for tu in (-10.8, -10.2, -9.6):
        mg_l1.cyl(*f_xy(tu, -7.95), 0.84, 0.90, 0.07, "walnut", segs=10)
        mg_l1.cyl(*f_xy(tu, -7.95), 0.90, 1.18, 0.025, "brass", segs=10, r_top=0.075)
    for (lu, lv) in ((-13.2, -3.15), (-11.2, -5.8), (-11.2, -0.5)):
        add_flush_light(mg_arch, *f_xy(lu, lv), zcl1, r=0.22)
    add_wall_art(mg_l1, *f_xy(-12.6, 1.86), 2.48, 0.40, 0.16, F_TH + math.pi, "tex_exit", frame_mat="white_trim")

    # Smooth-Soffit Oak & Steel Switchback Staircase (inside cutout u=-9.8..-4.2, v=-4.2..+0.6 -> climbs +U then -U!)
    # Lower flight (9 solid steps climbing +U from u=-8.4 to u=-5.7 on South half v=-3.8..-2.2, z=0..1.625)
    for s in range(9):
        sz = (s + 1) * (Z_L2 * 0.5 / 9.0)
        su = -8.35 + s * 0.30
        mg_arch.fbox(su, -3.00, sz * 0.5, 0.31, 1.56, sz, "white_trim")
        mg_arch.fbox(su, -3.00, sz + 0.012, 0.30, 1.38, 0.024, "oak")
        mg_arch.cyl(*f_xy(su, -2.24), sz, sz + 0.92, 0.018, "black_metal", segs=8)
    # Mid landing flush w/ right side of lower steps (v=-3.80..+0.45 -> ZERO floating slab overhang!) + right stair return wall!
    mg_arch.fbox_mm(-5.65, -3.78, Z_L2 * 0.5 - 0.22, -4.25, 0.48, Z_L2 * 0.5, "white_trim")
    mg_arch.fbox_mm(-5.60, -3.74, Z_L2 * 0.5, -4.30, 0.44, Z_L2 * 0.5 + 0.024, "oak")
    mg_arch.fbox_mm(-5.65, -3.79, 0.00, -4.25, -3.71, Z_L2 * 0.5 + 0.94, "white_trim")
    mg_arch.fbox_mm(-5.67, -3.81, Z_L2 * 0.5 + 0.94, -4.23, -3.69, Z_L2 * 0.5 + 1.00, "oak")
    # Upper flight (9 solid steps climbing -U from u=-5.8 to u=-8.5 on North half v=-1.6..+0.4, z=1.625..3.25)
    for s in range(9):
        sz = Z_L2 * 0.5 + (s + 1) * (Z_L2 * 0.5 / 9.0)
        su = -5.85 - s * 0.30
        mg_arch.fbox(su, -0.60, sz - 0.10, 0.30, 1.76, 0.20, "white_trim")
        mg_arch.fbox(su, -0.60, sz + 0.012, 0.29, 1.56, 0.024, "oak")
        mg_arch.cyl(*f_xy(su, -1.44), sz, sz + 0.92, 0.018, "black_metal", segs=8)
    # Completely smooth sloped white drywall underside stair soffit (ZERO stepped underside!)
    add_sloped_beam(mg_arch, (*f_xy(-5.60, -0.60), Z_L2 * 0.5 - 0.16),
                    (*f_xy(-8.75, -0.60), Z_L2 - 0.18), 1.80, 0.34, "white_trim")
    # Continuous sloped oak handrails joining grounded walnut newel posts!
    add_sloped_beam(mg_arch, (*f_xy(-8.55, -2.24), 0.94), (*f_xy(-5.65, -2.24), Z_L2 * 0.5 + 0.94), 0.075, 0.065, "oak")
    add_sloped_beam(mg_arch, (*f_xy(-5.65, -1.44), Z_L2 * 0.5 + 0.94), (*f_xy(-8.75, -1.44), Z_L2 + 0.94), 0.075, 0.065, "oak")
    for (nu, nv, nz) in ((-8.55, -2.24, 0.0), (-5.65, -2.24, Z_L2 * 0.5), (-5.65, -1.44, Z_L2 * 0.5), (-8.75, -1.44, Z_L2)):
        mg_arch.fbox(nu, nv, nz + 0.50, 0.10, 0.10, 1.00, "walnut")
    # L2 Open-Egress Balcony Guardrail along West edge of stairwell cutout (v=-4.2..-1.44 ONLY -> v=-1.44..+0.60 OPEN!)
    for bv in [-4.05 + k * 0.24 for k in range(11)]:
        mg_arch.cyl(*f_xy(-9.78, bv), Z_L2, Z_L2 + 0.94, 0.018, "black_metal", segs=8)
    mg_arch.fbox(-9.78, -2.82, Z_L2 + 0.96, 0.08, 2.76, 0.06, "oak")
    mg_arch.fbox(-9.78, -4.16, Z_L2 + 0.50, 0.10, 0.10, 1.00, "walnut")
    # South stairwell cutout guardrail (u=-9.78..-4.22, v=-4.18)
    for bu in [-9.55 + k * 0.28 for k in range(19)]:
        mg_arch.cyl(*f_xy(bu, -4.18), Z_L2, Z_L2 + 0.94, 0.018, "black_metal", segs=8)
    mg_arch.fbox(-7.00, -4.18, Z_L2 + 0.96, 5.56, 0.08, 0.06, "oak")

    # 2. FORMAL PINE-PANELED LIVING ROOM & MID-CENTURY BRICK FIREPLACE LOUNGE (u=-18.6..-8.4, v=+2.1..+14.0)
    mg_arch.fbox_mm(-18.68, 2.04, z1 + 0.003, -8.35, 14.00, z1 + 0.014, "wood_floor")
    mg_arch.fbox_mm(-18.68, 2.04, zcl1, -8.35, 14.00, zcl1 + 0.04, "ceiling_act")
    # Solid North divider wall (v=14.05 — aligns cleanly with solid brick pier between Bay 2 & Bay 3!)
    add_partition(mg_arch, f_xy(-18.68, 14.05), f_xy(-8.30, 14.05), z1, zc1, doors=[(7.6, 9.6, 2.35)], add_doors=False)
    # Warm mid-century vertical pine wainscot strips on East Living Room wall (u=-8.40)
    mg_arch.fbox_mm(-8.44, 2.2, z1 + 0.11, -8.36, 13.8, z1 + 1.32, "wall_pine")
    mg_arch.fbox_mm(-8.46, 2.2, z1 + 1.32, -8.34, 13.8, z1 + 1.38, "walnut")
    # Full-Height Mid-Century Red-Brick Fireplace Hearth centered on North wall (u=-13.8, v=13.95 facing -V)!
    add_brick_fireplace(mg_l1, *f_xy(-13.8, 13.92), z1, rz=F_TH + math.pi)
    # Woven Circle Pines Geometric Rug + Leather Sofas + Tan Club Chairs + Oak Coffee Table + Upright Piano!
    add_floor_rug_uv(mg_l1, *f_xy(-13.6, 9.2), z1, 4.4, 3.8, F_TH, "tex_rug")
    add_leather_sofa(mg_l1, *f_xy(-13.6, 7.2), z1, length=2.45, rz=F_TH, mat_key="leather_brown", pillow_mat="fabric_blue")
    add_leather_sofa(mg_l1, *f_xy(-16.2, 9.6), z1, length=2.25, rz=F_TH - math.pi * 0.5, mat_key="leather_brown", pillow_mat="fabric_pine")
    add_club_chair(mg_l1, *f_xy(-11.2, 9.6), z1, rz=F_TH + math.pi * 0.5, mat_key="leather_tan")
    add_club_chair(mg_l1, *f_xy(-11.2, 11.4), z1, rz=F_TH + math.pi * 0.65, mat_key="leather_tan")
    # Grounded Oak Coffee Table w/ stacked hardcover books & ceramic mug
    mg_l1.fbox(-13.6, 9.6, 0.44, 1.35, 0.72, 0.05, "oak")
    for du in (-0.56, 0.56):
        for dv in (-0.28, 0.28):
            mg_l1.box(*f_xy(-13.6 + du, 9.6 + dv), 0.21, 0.05, 0.05, 0.42, "oak", rz=F_TH)
    mg_l1.fbox(-13.9, 9.6, 0.485, 0.28, 0.20, 0.04, "fabric_blue")
    mg_l1.fbox(-13.88, 9.6, 0.52, 0.24, 0.18, 0.03, "fabric_gold")
    mg_l1.cyl(*f_xy(-13.25, 9.55), 0.465, 0.56, 0.045, "porcelain", segs=10)
    # Walnut Upright Piano & Bench along East pine-paneled wall (u=-9.0, v=5.2 facing West!)
    add_upright_piano(mg_l1, *f_xy(-8.95, 5.2), z1, rz=F_TH + math.pi * 0.5)
    for (lu, lv) in ((-15.5, 5.5), (-11.5, 5.5), (-15.5, 10.8), (-11.5, 10.8)):
        add_flush_light(mg_arch, *f_xy(lu, lv), zcl1, r=0.24)

    # 3. COOPERATIVE FAMILY-STYLE DINING HALL (u=-18.6..-0.6, v=+14.1..+25.7 — 48 Seats + Banner!)
    mg_arch.fbox_mm(-18.68, 14.10, z1 + 0.003, -0.44, 25.72, z1 + 0.014, "wood_floor")
    mg_arch.fbox_mm(-18.68, 14.10, zcl1, -0.44, 25.72, zcl1 + 0.04, "ceiling_act")
    # Clean continuous East Dining interior drywall furring liner sealing off stepped brick pilaster pockets (0 raw brick / 0 green sliver!)
    add_partition(mg_arch, f_xy(-0.54, 14.08), f_xy(-0.54, 25.74), z1, zc1, thick=0.14, doors=[], mat_key="wall_cream")
    # 6 Long 8-Seat Oak Cooperative Dining Tables (48 Slatted Chairs + Porcelain Settings!)
    for du in (-15.2, -10.0, -4.8):
        for dv in (17.8, 22.4):
            add_coop_dining_table(mg_l1, *f_xy(du, dv), z1, rz=F_TH)
    # Oak Buffet & Dish Pass-Through Counter along Kitchen North Wall (u=-7.6..-1.8, v=14.45 — clean cream wall behind!)
    mg_l1.fbox_mm(-7.6, 14.22, 0.01, -1.8, 15.02, 0.90, "oak")
    mg_l1.fbox_mm(-7.65, 14.18, 0.90, -1.75, 15.06, 0.95, "quartz")
    for su in (-6.6, -5.2, -3.8, -2.6):
        mg_l1.fbox(su, 14.62, 0.965, 0.54, 0.42, 0.025, "steel")
    # Large Royal-Blue & Pine-Green 'CIRCLE PINES • PURDUE COOPERATIVE COUNCIL' Banner on North Wall (v=25.60)!
    add_wall_art(mg_l1, *f_xy(-9.8, 25.62), 1.92, 3.10, 1.55, F_TH + math.pi, "tex_banner", frame_mat="walnut")
    for du in (-15.2, -10.0, -4.8):
        for dv in (17.8, 22.4):
            add_flush_light(mg_arch, *f_xy(du, dv), zcl1, r=0.26)

    # 4. MEMBER-RUN COMMERCIAL COOPERATIVE KITCHEN (u=-8.3..-0.5, v=+2.1..+14.0 — 4-Wall True-Scale Subway Tile!)
    mg_arch.fbox_mm(-8.30, 2.04, z1 + 0.004, -0.50, 14.00, z1 + 0.015, "tile_floor")
    mg_arch.fbox_mm(-8.30, 2.04, zcl1, -0.50, 14.00, zcl1 + 0.04, "ceiling_act")
    # Watertight 4-wall kitchen enclosure with clean cream drywall on outside faces + subway tile strictly inside!
    add_partition(mg_arch, f_xy(-8.30, 2.00), f_xy(-8.30, 14.05), z1, zc1, doors=[], mat_key="wall_cream")
    add_partition(mg_arch, f_xy(-8.30, 14.05), f_xy(-0.50, 14.05), z1, zc1, doors=[(0.4, 1.5, 2.25)], mat_key="wall_cream", add_doors=True)
    add_partition(mg_arch, f_xy(-8.30, 2.00), f_xy(-0.50, 2.00), z1, zc1, doors=[(0.8, 1.9, 2.25)], mat_key="wall_cream", add_doors=True)
    # Glossy white square subway tile liner strictly inside all interior kitchen walls (incl. door header -> ZERO cream patches!)
    mg_arch.fbox_mm(-8.22, 2.10, z1 + 0.02, -8.17, 13.94, zcl1, "tile_bath")
    mg_arch.fbox_mm(-6.75, 13.92, z1 + 0.02, -0.55, 13.97, zcl1, "tile_bath")
    mg_arch.fbox_mm(-8.20, 13.92, 2.28, -6.75, 13.97, zcl1, "tile_bath")
    mg_arch.fbox_mm(-6.35, 2.08, z1 + 0.02, -0.55, 2.13, zcl1, "tile_bath")
    # 6-Burner Commercial Range w/ Red Knobs, Oven Doors & Baffled Exhaust Hood along West Kitchen Wall (u=-7.65, v=8.2..10.6)!
    mg_l1.fbox_mm(-8.10, 8.2, 0.08, -7.12, 10.6, 0.92, "steel")
    mg_l1.fbox_mm(-8.02, 8.28, 0.92, -7.20, 10.52, 0.95, "black_metal")
    for bv in (8.65, 9.40, 10.15):
        for bu in (-7.80, -7.42):
            mg_l1.cyl(*f_xy(bu, bv), 0.95, 0.97, 0.11, "charcoal", segs=12)
        for dv in (-0.18, 0.18):
            mg_l1.cyl(*f_xy(-7.10, bv + dv), 0.795, 0.845, 0.026, "red_knob", segs=10, ry=math.pi * 0.5, rz=F_TH)
    for ov in (8.85, 9.95):
        mg_l1.fbox(-7.11, ov, 0.45, 0.025, 0.82, 0.44, "black_metal")
        mg_l1.fbox(-7.07, ov, 0.68, 0.03, 0.72, 0.028, "steel")
    mg_l1.fbox_mm(-8.12, 8.05, 1.96, -6.92, 10.75, 2.42, "steel")
    mg_l1.fbox_mm(-7.95, 8.20, 1.94, -7.10, 10.60, 1.965, "lamp_glow")
    mg_l1.fbox_mm(-8.12, 8.85, 2.42, -7.42, 9.95, zcl1, "steel")
    # Double-Door Stainless Reach-In Commercial Cooler (u=-8.10..-7.12, v=5.8..7.5)
    mg_l1.fbox_mm(-8.10, 5.8, 0.08, -7.12, 7.5, 2.08, "steel")
    mg_l1.fbox(-7.105, 6.65, 1.08, 0.02, 0.025, 1.84, "black_metal")
    for hv in (6.52, 6.78):
        mg_l1.cyl(*f_xy(-7.06, hv), 0.88, 1.54, 0.015, "steel", segs=8)
    mg_l1.fbox(-7.105, 6.65, 1.96, 0.02, 0.34, 0.10, "black_metal")
    # 3-Bay Commercial Dish Sink w/ Gooseneck Sprayer (u=-8.10..-7.20, v=2.8..5.1)
    mg_l1.fbox_mm(-8.10, 2.8, 0.72, -7.20, 5.1, 0.92, "steel")
    for lu in (-8.00, -7.30):
        for lv in (2.90, 5.00):
            mg_l1.cyl(*f_xy(lu, lv), 0.01, 0.72, 0.028, "steel", segs=8)
    for sv in (3.25, 3.95, 4.65):
        mg_l1.fbox(-7.65, sv, 0.925, 0.56, 0.48, 0.02, "black_metal")
    mg_l1.cyl(*f_xy(-8.02, 3.95), 0.92, 1.48, 0.018, "steel", segs=10)
    mg_l1.fbox(-7.80, 3.95, 1.46, 0.44, 0.03, 0.03, "steel")
    # Grounded Stainless Prep Island w/ Butcher Block & Hollow Mixing Bowls (u=-5.0..-3.8, v=5.2..9.8)
    mg_l1.fbox_mm(-5.0, 5.2, 0.86, -3.85, 9.8, 0.92, "steel")
    mg_l1.fbox_mm(-4.9, 5.3, 0.24, -3.95, 9.7, 0.28, "steel")
    for lu in (-4.85, -4.00):
        for lv in (5.35, 7.50, 9.65):
            mg_l1.cyl(*f_xy(lu, lv), 0.01, 0.86, 0.03, "steel", segs=10)
    mg_l1.fbox(-4.42, 6.4, 0.945, 0.46, 0.68, 0.04, "oak")
    for (bu, bv, rad, bh) in ((-4.42, 7.8, 0.15, 0.11), (-4.42, 8.5, 0.12, 0.09)):
        bx, by = f_xy(bu, bv)
        mg_l1.curved_arc_shell(bx, by, 0.925, 0.925 + bh, rad - 0.015, rad, 0.0, 2.0 * math.pi, "steel", segs=18)
        mg_l1.cyl(bx, by, 0.922, 0.935, rad - 0.012, "charcoal", segs=16)
    # Chore & Meal Duty Whiteboard mounted cleanly on Kitchen North wall (u=-4.2, v=13.85 facing -V)!
    add_wall_art(mg_l1, *f_xy(-4.2, 13.86), 1.65, 2.20, 1.32, F_TH + math.pi, "tex_chore", frame_mat="steel")
    for kv in (5.2, 9.8):
        add_flush_light(mg_arch, *f_xy(-4.6, kv), zcl1, r=0.26)

    # 5. REC & BILLIARDS LOUNGE (u=-18.6..-8.9, v=-16.2..-8.5 — Behind Iconic 'CP' Solid Brick Bay!)
    mg_arch.fbox_mm(-18.68, -16.30, z1 + 0.003, -8.90, -8.50, z1 + 0.014, "wood_floor")
    mg_arch.fbox_mm(-18.68, -16.30, zcl1, -8.90, -8.50, zcl1 + 0.04, "ceiling_act")
    # Seal North Rec wall & V40->V41 step cleanly in cream drywall (ZERO raw brick strips anywhere in int_06!)
    add_partition(mg_arch, f_xy(-18.68, -8.78), f_xy(-14.95, -8.78), z1, zc1, thick=0.14, doors=[], mat_key="wall_cream")
    mg_arch.fbox_mm(-18.68, -10.24, z1 + 0.02, -18.32, -8.76, zcl1, "wall_cream")
    # Partition dividing Rec Lounge from Study Commons cleanly aligned to SW brick pilaster u = -8.87!
    add_partition(mg_arch, f_xy(-8.87, -16.30), f_xy(-8.87, -8.45), z1, zc1, doors=[(3.2, 4.6, 2.25)], add_doors=False)
    # Regulation 8-ft Green-Felt Pool Table + Hanging 3-Shade Billiards Pendant + Wall-Mounted 6-Cue Rack!
    add_pool_table(mg_l1, *f_xy(-12.2, -12.4), z1, zcl1, rz=F_TH)
    # Wall-mounted walnut 6-cue billiards rack clearly visible on solid West wall right of TV (u=-18.58, v=-15.1)!
    mg_l1.fbox(-18.58, -15.1, 1.55, 0.06, 0.92, 0.07, "walnut")
    mg_l1.fbox(-18.58, -15.1, 0.52, 0.08, 0.92, 0.06, "walnut")
    for ci in range(6):
        cv = -15.46 + ci * 0.144
        mg_l1.cyl(*f_xy(-18.55, cv), 0.55, 1.98, 0.015, "oak", segs=8, r_top=0.009)
        mg_l1.cyl(*f_xy(-18.55, cv), 0.55, 0.96, 0.017, "walnut", segs=8)
    # Leather TV Viewing Sofa + Visible Oak Side/Coffee Table w/ Lamp & Books + Smart TV on Solid West 'CP' Wall!
    add_leather_sofa(mg_l1, *f_xy(-15.4, -12.6), z1, length=2.35, rz=F_TH + math.pi * 0.5, mat_key="leather_brown", pillow_mat="fabric_blue")
    mg_l1.fbox(-16.8, -12.6, 0.44, 0.68, 1.28, 0.05, "oak")
    for du in (-0.26, 0.26):
        for dv in (-0.54, 0.54):
            mg_l1.cyl(*f_xy(-16.8 + du, -12.6 + dv), 0.01, 0.42, 0.025, "walnut", segs=8)
    mg_l1.fbox(-16.8, -12.35, 0.485, 0.24, 0.30, 0.04, "fabric_blue")
    mg_l1.cyl(*f_xy(-16.8, -12.90), 0.465, 0.56, 0.045, "porcelain", segs=10)
    # Visible oak end table w/ brass lamp & books clearly in view beside sofa!
    mg_l1.fbox(-15.4, -14.25, 0.56, 0.56, 0.56, 0.045, "oak")
    for du in (-0.22, 0.22):
        for dv in (-0.22, 0.22):
            mg_l1.cyl(*f_xy(-15.4 + du, -14.25 + dv), 0.01, 0.54, 0.022, "walnut", segs=8)
    mg_l1.cyl(*f_xy(-15.4, -14.25), 0.58, 0.86, 0.028, "brass", segs=10)
    mg_l1.cyl(*f_xy(-15.4, -14.25), 0.86, 1.08, 0.14, "lamp_glow", segs=12)
    add_wall_art(mg_l1, *f_xy(-18.60, -12.8), 1.62, 1.95, 1.10, F_TH - math.pi * 0.5, "tex_tv", frame_mat="black_metal")
    add_flush_light(mg_arch, *f_xy(-16.2, -12.4), zcl1, r=0.22)

    # 6. ACADEMIC STUDY COMMONS (u=-8.8..+5.3, v=-16.2..-8.5 — Pier-Aligned at u=-8.87 & u=+5.32!)
    mg_arch.fbox_mm(-8.80, -16.30, z1 + 0.003, 5.28, -8.50, z1 + 0.014, "wood_floor")
    mg_arch.fbox_mm(-8.80, -16.30, zcl1, 5.28, -8.50, zcl1 + 0.04, "ceiling_act")
    add_partition(mg_arch, f_xy(5.32, -16.30), f_xy(5.32, -8.45), z1, zc1, doors=[(5.4, 6.8, 2.25)], add_doors=False)
    for (su, sv) in ((-5.4, -12.8), (-0.8, -12.8), (2.8, -12.8)):
        mg_l1.fbox(su, sv, 0.74, 2.00, 1.00, 0.045, "oak")
        for lu in (-0.88, 0.88):
            for lv in (-0.40, 0.40):
                mg_l1.cyl(*f_xy(su + lu, sv + lv), 0.01, 0.72, 0.026, "walnut", segs=8)
        for dx in (-0.52, 0.52):
            add_open_laptop(mg_l1, *f_xy(su + dx, sv - 0.22), 0.765, F_TH)
            add_open_laptop(mg_l1, *f_xy(su + dx, sv + 0.22), 0.765, F_TH + math.pi)
            add_swivel_chair(mg_l1, *f_xy(su + dx, sv - 0.78), z1, F_TH + math.pi * 0.5, mat_seat="fabric_pine")
            add_swivel_chair(mg_l1, *f_xy(su + dx, sv + 0.78), z1, F_TH - math.pi * 0.5, mat_seat="fabric_blue")
    for bu in (-6.8, -5.0, -3.2):
        _add_bookshelf(mg_l1, bu, -8.78, z1, drz=math.pi, width=1.45)  # faces -V into Study Commons!
    # Stocked walnut bookshelves also visible on East Study wall flanking Study Whiteboard (prominent in int_07!)
    _add_bookshelf(mg_l1, 5.02, -15.35, z1, drz=math.pi * 0.5, width=1.20)
    add_wall_art(mg_l1, *f_xy(5.20, -13.4), 1.62, 2.35, 1.38, F_TH + math.pi * 0.5, "tex_study_wb", frame_mat="steel")
    for lu in (-5.4, -0.8, 2.8):
        mg_arch.fbox(lu, -12.6, zcl1 - 0.015, 1.24, 0.64, 0.03, "white_trim")
        mg_arch.fbox(lu, -12.6, zcl1 - 0.032, 1.18, 0.58, 0.012, "lamp_glow")

    # 7. 1F TILED COMMUNAL RESTROOM (u=+7.3..+13.5, v=-8.4..-4.0 — 4-Wall Square Subway Tile + Frosted Privacy Windows!)
    mg_arch.fbox_mm(7.30, -8.50, z1 + 0.004, 13.55, -4.00, z1 + 0.015, "tile_floor")
    mg_arch.fbox_mm(7.30, -8.50, zcl1, 13.55, -4.00, zcl1 + 0.04, "ceiling_act")
    add_partition(mg_arch, f_xy(7.30, -8.50), f_xy(13.55, -8.50), z1, zc1, doors=[(0.8, 1.8, 2.18)], mat_key="tile_bath")
    add_partition(mg_arch, f_xy(13.55, -8.50), f_xy(13.55, -4.00), z1, zc1, doors=[], mat_key="tile_bath")
    # Seamless square subway-tile wall liner across North exterior bath wall (punched strictly around frosted window!)
    mg_arch.wall_seg_with_openings(f_xy(13.50, -4.02), f_xy(7.32, -4.02), z1 + 0.02, zcl1, 0.04,
                                   [(0.95, 2.55, 0.82, 2.60), (4.65, 6.05, 0.82, 2.60)], "tile_bath")
    # 2-Sink Recessed Quartz Vanity on East Wall (u=13.15 facing West -> F_TH + pi/2)
    add_recessed_vanity(mg_l1, *f_xy(13.15, -6.25), z1, length=2.5, rz=F_TH + math.pi * 0.5, n_sinks=2)
    # Brushed-Stainless Paper-Towel Dispenser w/ Dark Slot & Grounded Stainless Waste Bin w/ Open Chute on North tiled pier!
    mg_l1.fbox(10.85, -4.16, 1.44, 0.36, 0.14, 0.46, "steel")
    mg_l1.fbox(10.85, -4.24, 1.24, 0.26, 0.02, 0.04, "black_metal")
    mg_l1.fbox(10.85, -4.28, 0.34, 0.38, 0.28, 0.66, "steel")
    mg_l1.fbox(10.85, -4.28, 0.675, 0.32, 0.22, 0.02, "black_metal")
    # Wide-Open Floor-Pilastered ADA Stall (u=7.45..9.55, v=-6.0..-4.05 -> unobscured toilet, grab bars & TP from doorway!)
    mg_arch.fbox_mm(9.52, -5.95, 0.26, 9.56, -4.05, 2.02, "partition_taupe")
    for pu in (7.48, 9.54):
        mg_arch.fbox(pu, -5.97, 1.08, 0.12, 0.08, 2.16, "partition_taupe")
        mg_arch.fbox(pu, -5.97, 0.06, 0.14, 0.10, 0.12, "steel")
    mg_arch.fbox(8.51, -5.97, 2.16, 2.18, 0.05, 0.05, "steel")
    add_sculpted_toilet(mg_l1, *f_xy(8.22, -4.72), z1, rz=F_TH + math.pi, ada=True, wall_side=+1)
    add_flush_light(mg_arch, *f_xy(10.6, -6.4), zcl1, r=0.24)

    # 8. 1F SE DORMITORY WING RESIDENTIAL SUITES (u=+5.32..+33.9, v=-16.3..-8.6 -> Pier-Aligned!)
    mg_arch.fbox_mm(5.32, -10.50, z1 + 0.002, 33.95, -8.65, z1 + 0.012, "carpet_corr")
    add_partition(mg_arch, f_xy(5.32, -10.55), f_xy(33.95, -10.55), z1, zc1,
                  doors=[(2.0, 2.95, 2.12), (6.7, 7.65, 2.12), (11.4, 12.35, 2.12),
                         (16.1, 17.05, 2.12), (20.8, 21.75, 2.12), (25.5, 26.45, 2.12)])
    se_piers = [5.32, 10.05, 14.78, 19.51, 24.24, 28.97, 33.95]
    for k in range(len(se_piers) - 1):
        ua, ub = se_piers[k], se_piers[k + 1]
        if k > 0:
            add_partition(mg_arch, f_xy(ua, -16.30), f_xy(ua, -10.55), z1, zc1, doors=[])
        _furnish_suite(mg_l1, ua, ub, -16.25, -10.62, z1, zcl1, orient="sw")
        add_flush_light(mg_arch, *f_xy(0.5 * (ua + ub), -9.60), zcl1, r=0.18)
    # 2 North-side 1F SE Suites (u=13.55..22.35, v=-8.50..-4.00)
    add_partition(mg_arch, f_xy(13.55, -8.50), f_xy(22.35, -8.50), z1, zc1, doors=[(1.8, 2.75, 2.12), (6.2, 7.15, 2.12)])
    add_partition(mg_arch, f_xy(17.95, -8.50), f_xy(17.95, -4.00), z1, zc1, doors=[])
    _furnish_suite(mg_l1, 13.60, 17.90, -8.45, -4.05, z1, zcl1, orient="sw")
    _furnish_suite(mg_l1, 17.98, 22.32, -8.45, -4.05, z1, zcl1, orient="sw")

    # =========================================================================
    # LEVEL 2: UPPER CLERESTORY LOUNGE, TILED BATH & SHOWER + FULL 2F SUITES!
    # =========================================================================
    # Double-loaded 2F carpeted corridors linking North Wing, Entry Lounge & SE Wing!
    mg_arch.fbox_mm(-10.5, 2.00, z2 + 0.002, -8.3, 25.5, z2 + 0.012, "carpet_corr")
    mg_arch.fbox_mm(-9.8, -10.50, z2 + 0.002, 33.95, -8.65, z2 + 0.012, "carpet_corr")
    mg_arch.fbox_mm(-9.8, -8.65, z2 + 0.002, -4.2, -4.25, z2 + 0.012, "carpet_corr")
    for cv in (5.5, 11.2, 17.0, 22.8):
        add_flush_light(mg_arch, *f_xy(-9.4, cv), zcl2, r=0.18)
    for cu in (-4.0, 4.0, 12.0, 20.0, 28.0):
        add_flush_light(mg_arch, *f_xy(cu, -9.60), zcl2, r=0.18)

    # 9. 2F UPPER CLERESTORY BROTHERHOOD & STUDY LOUNGE (u=-15.2..-9.9, v=-8.4..+1.9 — Directly above Entry Canopy!)
    mg_l2.fbox_mm(-15.20, -8.40, z2 + 0.003, -9.85, 1.90, z2 + 0.013, "carpet_room")
    add_floor_rug_uv(mg_l2, *f_xy(-12.5, -3.15), z2, 3.6, 4.2, F_TH, "tex_rug")
    add_leather_sofa(mg_l2, *f_xy(-13.8, -3.15), z2, length=2.45, rz=F_TH - math.pi * 0.5, mat_key="leather_brown", pillow_mat="fabric_blue")
    add_club_chair(mg_l2, *f_xy(-12.2, -5.65), z2, rz=F_TH, mat_key="leather_tan")
    add_club_chair(mg_l2, *f_xy(-12.2, -0.65), z2, rz=F_TH + math.pi, mat_key="leather_tan")
    # Grounded oak study coffee table w/ laptop & mug
    mg_l2.fbox(-12.2, -3.15, z2 + 0.44, 0.86, 1.38, 0.05, "oak")
    for du in (-0.34, 0.34):
        for dv in (-0.56, 0.56):
            mg_l2.cyl(*f_xy(-12.2 + du, -3.15 + dv), z2 + 0.01, z2 + 0.42, 0.026, "walnut", segs=8)
    add_open_laptop(mg_l2, *f_xy(-12.2, -3.45), z2 + 0.465, F_TH - math.pi * 0.5)
    mg_l2.cyl(*f_xy(-12.2, -2.75), z2 + 0.465, z2 + 0.56, 0.045, "porcelain", segs=10)
    # Seal 2F Clerestory front pier pockets between windows in crisp cream drywall (ZERO raw brick sliver in int_09!)
    mg_arch.fbox_mm(-15.26, -6.15, z2 + 0.02, -15.18, -5.05, zcl2, "wall_cream")
    mg_arch.fbox_mm(-15.26, -1.25, z2 + 0.02, -15.18, -0.18, zcl2, "wall_cream")
    # Unique 'HOUSE MEETINGS & EVENTS' Board strictly on SOLID cream wall span right of door (0 duplication, 0 overlap!)
    add_wall_art(mg_l2, *f_xy(-14.15, -8.56), z2 + 1.62, 1.85, 1.12, F_TH, "tex_meetings", frame_mat="walnut")
    add_wall_art(mg_l2, *f_xy(-12.5, 1.84), z2 + 1.62, 1.05, 1.28, F_TH + math.pi, "tex_purdue_art", frame_mat="walnut")
    for lv in (-5.2, -1.2):
        add_flush_light(mg_arch, *f_xy(-12.5, lv), zcl2, r=0.24)

    # 10. 2F NORTH WING MEMBER SUITES (4 West-facing + 4 East-facing = 8 Furnished 2-Bed Suites, Pier-Aligned!)
    add_partition(mg_arch, f_xy(-10.55, 2.00), f_xy(-10.55, 25.60), z2, zc2,
                  doors=[(2.2, 3.15, 2.12), (8.0, 8.95, 2.12), (13.8, 14.75, 2.12), (19.6, 20.55, 2.12)])
    add_partition(mg_arch, f_xy(-8.25, 2.00), f_xy(-8.25, 25.60), z2, zc2,
                  doors=[(2.2, 3.15, 2.12), (8.0, 8.95, 2.12), (13.8, 14.75, 2.12), (19.6, 20.55, 2.12)])
    n_piers = [2.00, 8.20, 14.05, 19.90, 25.72]
    for k in range(len(n_piers) - 1):
        va, vb = n_piers[k], n_piers[k + 1]
        if k > 0:
            add_partition(mg_arch, f_xy(-18.68, va), f_xy(-10.55, va), z2, zc2, doors=[])
            add_partition(mg_arch, f_xy(-8.25, va), f_xy(-0.50, va), z2, zc2, doors=[])
        else:
            add_partition(mg_arch, f_xy(-18.68, 2.00), f_xy(-10.55, 2.00), z2, zc2, doors=[])
            add_partition(mg_arch, f_xy(-8.25, 2.00), f_xy(-0.50, 2.00), z2, zc2, doors=[])
        _furnish_suite(mg_l2, -18.65, -10.60, va, vb, z2, zcl2, orient="west")
        _furnish_suite(mg_l2, -8.20, -0.55, va, vb, z2, zcl2, orient="east")
    # Suite 204 brass plaque beside showcase doorway!
    add_wall_art(mg_l2, *f_xy(-10.45, 5.8), z2 + 1.48, 0.24, 0.16, F_TH - math.pi * 0.5, "tex_plaque", frame_mat="brass")

    # 11. 2F TILED COMMUNAL BATH & SHOWER ROOM (u=+7.3..+13.5, v=-8.5..-4.0 — 4-Wall Subway Tile + Open ADA + Shower + 3-Sink Vanity!)
    mg_arch.fbox_mm(7.30, -8.50, z2 + 0.004, 13.55, -4.00, z2 + 0.015, "tile_floor")
    mg_arch.fbox_mm(7.30, -8.50, zcl2, 13.55, -4.00, zcl2 + 0.04, "ceiling_act")
    add_partition(mg_arch, f_xy(7.30, -8.50), f_xy(13.55, -8.50), z2, zc2, doors=[(0.8, 1.8, 2.18)], mat_key="tile_bath")
    add_partition(mg_arch, f_xy(13.55, -8.50), f_xy(13.55, -4.00), z2, zc2, doors=[], mat_key="tile_bath")
    # Seamless square subway-tile wall liner across North exterior bath wall (punched strictly around frosted window!)
    mg_arch.wall_seg_with_openings(f_xy(13.50, -4.02), f_xy(7.32, -4.02), z2 + 0.02, zcl2, 0.04,
                                   [(0.95, 2.55, 0.82, 2.60), (4.65, 6.05, 0.82, 2.60)], "tile_bath")
    add_recessed_vanity(mg_l2, *f_xy(13.15, -6.25), z2, length=2.9, rz=F_TH + math.pi * 0.5, n_sinks=3)
    mg_l2.fbox(11.35, -4.16, z2 + 1.44, 0.36, 0.14, 0.46, "steel")
    mg_l2.fbox(11.35, -4.24, z2 + 1.24, 0.26, 0.02, 0.04, "black_metal")
    mg_l2.fbox(11.35, -4.28, z2 + 0.34, 0.38, 0.28, 0.66, "steel")
    mg_l2.fbox(11.35, -4.28, z2 + 0.675, 0.32, 0.22, 0.02, "black_metal")
    # Wide-Open Floor-Pilastered ADA Stall (u=7.45..9.35, v=-5.8..-4.05) + Walk-In Tiled Shower Bay (u=9.40..10.95) w/ Drawn Pleated Curtain & Chrome Showerhead!
    mg_arch.fbox_mm(9.34, -5.85, z2 + 0.26, 9.38, -4.05, z2 + 2.02, "partition_taupe")
    for pu in (7.48, 9.36):
        mg_arch.fbox(pu, -5.87, z2 + 1.08, 0.12, 0.08, 2.16, "partition_taupe")
        mg_arch.fbox(pu, -5.87, z2 + 0.06, 0.14, 0.10, 0.12, "steel")
    mg_arch.fbox(8.42, -5.87, z2 + 2.16, 2.00, 0.05, 0.05, "steel")
    add_sculpted_toilet(mg_l2, *f_xy(8.22, -4.72), z2, rz=F_TH + math.pi, ada=True, wall_side=+1)
    # Tiled Walk-In Shower Alcove (u=9.45..10.90, v=-5.80..-4.05) w/ curb, chrome rod, half-drawn pleated curtain, mixing valve & showerhead!
    mg_arch.fbox_mm(10.88, -5.80, z2 + 0.02, 10.94, -4.05, z2 + 2.18, "tile_bath")
    mg_arch.fbox_mm(9.40, -5.82, z2 + 0.02, 10.90, -5.72, z2 + 0.14, "quartz")
    mg_l2.cyl(*f_xy(10.15, -5.76), z2 + 2.04 - 0.72, z2 + 2.04 + 0.72, 0.018, "steel", segs=8, ry=math.pi * 0.5, rz=F_TH)
    for k in range(5):
        mg_l2.cyl(*f_xy(9.54 + k * 0.14, -5.76), z2 + 0.16, z2 + 2.02, 0.055, "shower_curtain", segs=10)
    # Brushed-chrome shower riser, angled showerhead & mixing valve mounted cleanly on tiled East shower divider!
    mg_l2.cyl(*f_xy(10.84, -4.85), z2 + 1.15, z2 + 1.98, 0.016, "steel", segs=8)
    mg_l2.cyl(*f_xy(10.74, -4.85), z2 + 1.94, z2 + 2.02, 0.065, "steel", segs=12, ry=0.45, rz=F_TH)
    mg_l2.cyl(*f_xy(10.84, -4.85), z2 + 1.12, z2 + 1.18, 0.06, "steel", segs=10, ry=math.pi * 0.5, rz=F_TH)
    add_flush_light(mg_arch, *f_xy(10.6, -6.4), zcl2, r=0.24)

    # 12. 2F SW & SE DORMITORY WING SUITES (10 Pier-Aligned Furnished 2-Bed Suites across ENTIRE South Wing!)
    add_partition(mg_arch, f_xy(-18.68, -8.68), f_xy(-8.87, -8.68), z2, zc2, doors=[(2.0, 2.95, 2.12), (6.7, 7.65, 2.12)])
    add_partition(mg_arch, f_xy(-8.87, -10.55), f_xy(33.95, -10.55), z2, zc2,
                  doors=[(1.8, 2.75, 2.12), (6.5, 7.45, 2.12), (11.2, 12.15, 2.12), (15.9, 16.85, 2.12),
                         (20.6, 21.55, 2.12), (25.3, 26.25, 2.12), (30.0, 30.95, 2.12), (34.7, 35.65, 2.12), (39.4, 40.35, 2.12)])
    all_sw_piers = [-18.68, -13.60, -8.87, -4.14, 0.59, 5.32, 10.05, 14.78, 19.51, 24.24, 28.97, 33.95]
    for k in range(len(all_sw_piers) - 1):
        ua, ub = all_sw_piers[k], all_sw_piers[k + 1]
        v_top = -8.75 if k < 2 else -10.62
        if k > 0:
            add_partition(mg_arch, f_xy(ua, -16.30), f_xy(ua, v_top + 0.08), z2, zc2, doors=[])
        _furnish_suite(mg_l2, ua, ub, -16.25, v_top, z2, zcl2, orient="sw")
    # 2 North-side 2F SE Suites (u=13.55..22.35, v=-8.50..-4.00)
    add_partition(mg_arch, f_xy(13.55, -8.50), f_xy(22.35, -8.50), z2, zc2, doors=[(1.8, 2.75, 2.12), (6.2, 7.15, 2.12)])
    add_partition(mg_arch, f_xy(17.95, -8.50), f_xy(17.95, -4.00), z2, zc2, doors=[])
    _furnish_suite(mg_l2, 13.60, 17.90, -8.45, -4.05, z2, zcl2, orient="sw")
    _furnish_suite(mg_l2, 17.98, 22.32, -8.45, -4.05, z2, zcl2, orient="sw")

    return [mg_arch.finalize(), mg_l1.finalize(), mg_l2.finalize()]
