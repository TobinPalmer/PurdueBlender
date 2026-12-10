"""Level 1 adaptive-reuse PCRD interior for Schowe House (Rank 219): Foyer, Grand Boardroom, Director's Suite, Kitchenette, Research Lab & ADA Restroom."""
from __future__ import annotations

from scho_core import (
    MeshBuilder,
    add_ceiling_drum_light_uv,
    add_desk_workstation_uv,
    add_office_chair_uv,
    add_open_bookcase_uv,
    add_partition_with_doors_uv,
    add_restroom_fixtures_uv,
)


def _add_baseboard_box(mb: MeshBuilder, u0: float, u1: float, v0: float, v1: float, z0: float) -> None:
    mb.add_box_uv(u0, u1, v0, v1, z0 + 0.002, z0 + 0.14, "walnut_trim")


def _add_tudor_fireplace(mb: MeshBuilder, u0: float, u1: float, v_wall: float, z0: float) -> None:
    """Coursed Indiana limestone Tudor hearth fireplace on South Boardroom wall (aligned under South chimney!)."""
    # Hearth slab
    mb.add_box_uv(u0 - 0.18, u1 + 0.18, v_wall + 0.004, v_wall + 0.86, z0 + 0.004, z0 + 0.09, "limestone_trim")
    # Left & right limestone jamb piers (end cleanly below lintel z=1.184 -> 0 SAT!)
    mb.add_box_uv(u0, u0 + 0.44, v_wall + 0.004, v_wall + 0.56, z0 + 0.094, z0 + 1.180, "limestone_coursed")
    mb.add_box_uv(u1 - 0.44, u1, v_wall + 0.004, v_wall + 0.56, z0 + 0.094, z0 + 1.180, "limestone_coursed")
    # Recessed dark firebox back wall
    mb.add_box_uv(u0 + 0.444, u1 - 0.444, v_wall + 0.004, v_wall + 0.10, z0 + 0.094, z0 + 1.180, "bronze_frame")
    # Stone lintel & upper chimney breast to ceiling
    mb.add_box_uv(u0 - 0.04, u1 + 0.04, v_wall + 0.004, v_wall + 0.58, z0 + 1.184, z0 + 1.48, "limestone_coursed")
    mb.add_box_uv(u0 - 0.10, u1 + 0.10, v_wall + 0.004, v_wall + 0.68, z0 + 1.484, z0 + 1.60, "walnut_trim")  # Carved mantelpiece
    mb.add_box_uv(u0 + 0.08, u1 - 0.08, v_wall + 0.004, v_wall + 0.42, z0 + 1.604, z0 + 2.98, "limestone_coursed")
    # Glowing ember bed, charred logs & slim wrought-iron grate
    uc = 0.5 * (u0 + u1)
    mb.add_box_uv(uc - 0.34, uc + 0.34, v_wall + 0.16, v_wall + 0.44, z0 + 0.098, z0 + 0.16, "fire_ember")
    mb.add_box_rot_uv(uc - 0.08, v_wall + 0.30, z0 + 0.165, z0 + 0.28, 0.54, 0.11, 14.0, "char_log")
    mb.add_box_rot_uv(uc + 0.08, v_wall + 0.31, z0 + 0.24, z0 + 0.35, 0.48, 0.10, -18.0, "char_log")
    for gi in range(5):
        gu = uc - 0.36 + gi * 0.18
        mb.add_box_uv(gu - 0.012, gu + 0.012, v_wall + 0.45, v_wall + 0.48, z0 + 0.098, z0 + 0.32, "bronze_frame")
    mb.add_box_uv(uc - 0.40, uc + 0.40, v_wall + 0.45, v_wall + 0.48, z0 + 0.324, z0 + 0.35, "bronze_frame")
    # Framed Purdue Bell Tower watercolor above mantelpiece (strictly proud of frame -> 0 SAT!)
    mb.add_box_uv(uc - 0.46, uc + 0.46, v_wall + 0.424, v_wall + 0.455, z0 + 1.72, z0 + 2.66, "walnut_trim")
    mb.add_sign_quad_uv(uc, v_wall + 0.462, z0 + 2.19, 0.82, 0.86, "+v", "tex_bell_tower")


def _add_tudor_staircase(mb: MeshBuilder, u0: float, u1: float, v_bot: float, v_top: float, z0: float, z1: float) -> None:
    """Solid oak Tudor staircase ascending from v_bot (z0) to v_top (z1) with sloped walnut stringer, enclosed spandrel & balusters."""
    n_steps = 15
    dz = (z1 - z0) / n_steps
    dv = (v_top - v_bot) / n_steps
    for i in range(n_steps):
        va = v_bot + i * dv
        vb = va + dv
        za = z0 + i * dz
        zb = za + dz
        mb.add_box_uv(u0 + 0.05, u1 - 0.05, min(va, vb) + 0.002, max(va, vb) - 0.002, max(z0, za - 0.06), zb - 0.002, "oak_floor")
    # Sloped walnut closed stringer carriage running smoothly beneath treads on both sides (zero flat floor bar!)
    mb.add_prism_vz([(v_bot - 0.08, z0), (v_top, z1 - 0.30), (v_top, z1), (v_bot - 0.08, z0 + 0.24)], u1 - 0.046, u1 - 0.002, "walnut_trim")
    mb.add_prism_vz([(v_bot - 0.08, z0), (v_top, z1 - 0.30), (v_top, z1), (v_bot - 0.08, z0 + 0.24)], u0 + 0.002, u0 + 0.046, "walnut_trim")
    # Enclosed warm plaster triangular spandrel beneath lower half of stair carriage (inset 8 mm from treads -> 0 SAT!)
    mb.add_prism_vz([(v_bot - 0.14, z0 + 0.006), (v_top + 0.15, z0 + 0.006), (v_top + 0.15, z1 - 0.34)], u0 + 0.058, u1 - 0.058, "plaster_warm")
    # Bottom newel post & vertical walnut balusters along exposed +u side
    mb.add_box_uv(u1 - 0.10, u1, v_bot - 0.075, v_bot + 0.08, z0, z0 + 1.06, "walnut_trim")
    for i in range(1, n_steps):
        vs = v_bot + (i + 0.5) * dv
        zs = z0 + (i + 1) * dz
        mb.add_box_uv(u1 - 0.055, u1 - 0.015, vs - 0.018, vs + 0.018, zs, zs + 0.88, "walnut_trim")
    mb.add_prism_vz([(v_bot, z0 + 0.96), (v_top, z1 + 0.86), (v_top, z1 + 0.93), (v_bot, z0 + 1.03)], u1 - 0.075, u1 + 0.005, "walnut_trim")


def build_interior_f1(mb_int: MeshBuilder) -> None:
    """Build complete Level 1 PCRD interior (Z = 0.25..3.25 m)."""
    z0 = 0.25
    zc = 3.25

    # =========================================================================
    # 1. LEVEL 1 FLOOR SLABS (non-overlapping clean zones: oak hardwood + ceramic tile)
    # =========================================================================
    mb_int.add_box_uv(-9.20, -6.46, 0.12, 2.84, z0 - 0.015, z0, "ceramic_floor")    # 1F ADA Restroom
    mb_int.add_box_uv(-9.20, 0.30, 2.86, 8.38, z0 - 0.015, z0, "oak_floor")         # West Office North half
    mb_int.add_box_uv(-6.44, 0.30, 0.12, 2.84, z0 - 0.015, z0, "oak_floor")         # West Office South half
    mb_int.add_box_uv(-8.48, -4.45, -2.44, 0.10, z0 - 0.015, z0, "oak_floor")       # West South Bay Alcove
    mb_int.add_box_uv(0.36, 5.40, -2.48, 2.65, z0 - 0.015, z0, "ceramic_floor")     # Central Kitchenette & Lounge (clear of West wall!)
    mb_int.add_box_uv(5.67, 9.83, 0.08, 7.17, z0 - 0.015, z0, "oak_floor")          # NE Entry Foyer (seals threshold seam!)
    mb_int.add_box_uv(-0.88, 5.64, -10.25, -2.50, z0 - 0.015, z0, "oak_floor")      # South Boardroom main
    mb_int.add_box_uv(5.66, 7.64, -7.36, -2.50, z0 - 0.015, z0, "oak_floor")        # South Boardroom East strip
    mb_int.add_box_uv(-1.40, -0.90, -5.12, -2.80, z0 - 0.015, z0, "oak_floor")      # SW Bay Window seat floor
    mb_int.add_box_uv(7.66, 10.94, -7.34, 0.075, z0 - 0.015, z0, "oak_floor")       # East Director's Suite (flush w/ Foyer!)
    mb_int.add_box_uv(5.42, 7.64, -2.48, 0.075, z0 - 0.015, z0, "oak_floor")        # Central Transition Hall (flush w/ Foyer!)

    # =========================================================================
    # 2. LEVEL 1 CEILING SLABS (z = 3.25..3.33 m, strictly inset inside inner wall faces!)
    # =========================================================================
    mb_int.add_box_uv(-9.20, 0.30, 0.12, 8.38, zc, zc + 0.08, "ceiling_white")
    mb_int.add_box_uv(-8.48, -4.45, -2.44, 0.10, zc - 0.12, zc - 0.04, "ceiling_white")
    mb_int.add_box_uv(0.32, 5.40, -2.48, 2.65, zc, zc + 0.08, "ceiling_white")
    mb_int.add_box_uv(5.67, 9.83, 4.08, 7.17, zc, zc + 0.08, "ceiling_white")        # Foyer North ceiling
    mb_int.add_box_uv(6.96, 9.83, 0.18, 4.06, zc, zc + 0.08, "ceiling_white")        # Foyer East ceiling (clear of stair!)
    mb_int.add_box_uv(-0.88, 5.658, -10.25, -2.50, zc, zc + 0.08, "ceiling_white")
    mb_int.add_box_uv(5.66, 7.64, -7.36, -2.50, zc, zc + 0.08, "ceiling_white")
    mb_int.add_box_uv(7.66, 10.94, -7.34, 0.12, zc, zc + 0.08, "ceiling_white")
    mb_int.add_box_uv(5.42, 7.64, -2.48, 0.14, zc, zc + 0.08, "ceiling_white")

    # =========================================================================
    # 3. INTERIOR PARTITIONS WITH WIDE UNOBSTRUCTED DOORWAYS & WALNUT CASINGS
    # =========================================================================
    # West Wing <-> Central Kitchenette partition (u = +0.31)
    add_partition_with_doors_uv(mb_int, "u", 0.31, 0.12, 2.64, z0, zc, [(0.65, 2.15, 2.45)], "plaster_warm")
    # Solid warm plaster wall behind Foyer oak staircase (u = +5.42, v ∈ [0.16, 2.66] — ZERO stair-through-doorway!)
    add_partition_with_doors_uv(mb_int, "u", 5.42, 0.16, 2.66, z0, zc, [], "plaster_warm")
    # Wide unobstructed doorway connecting Central Transition Hall <-> Kitchenette (u = +5.42, v ∈ [-2.46, 0.14])
    add_partition_with_doors_uv(mb_int, "u", 5.42, -2.46, 0.14, z0, zc, [(-1.85, -0.45, 2.45)], "plaster_warm")
    # NE Foyer <-> South/East Transition partition (v = +0.15, u ∈ [7.00, 9.83]) + sealed corner return at u=9.84 (15_int!)
    add_partition_with_doors_uv(mb_int, "v", 0.15, 7.00, 9.83, z0, zc, [(7.35, 8.85, 2.45)], "plaster_warm")
    mb_int.add_box_uv(9.832, 9.858, -0.098, 0.078, z0, zc, "plaster_warm")
    # South Boardroom North partition (v = -2.52, u ∈ [-0.88, +7.58], cleanly clear of u=7.65 partition!)
    add_partition_with_doors_uv(mb_int, "v", -2.52, -0.88, 7.58, z0, zc, [(4.25, 5.95, 2.50)], "plaster_warm")
    # South Boardroom <-> East Director's Suite partition (u = +7.65, v ∈ [-7.36, -0.10])
    add_partition_with_doors_uv(mb_int, "u", 7.65, -7.36, -0.10, z0, zc, [(-2.05, -0.65, 2.45)], "plaster_warm")
    # 1F 4-Wall Subway-Tiled ADA Restroom partitions: warm plaster on exterior (office side), subway tile ONLY inside restroom!
    add_partition_with_doors_uv(mb_int, "u", -6.45, 0.12, 2.85, z0, zc, [(1.75, 2.65, 2.35)], "plaster_warm", thick=0.12)
    add_partition_with_doors_uv(mb_int, "v", 2.85, -9.20, -6.52, z0, zc, [], "plaster_warm", thick=0.12)
    # Interior subway-tile wall liners strictly inside restroom (u ∈ [-9.18, -6.51], v ∈ [0.12, 2.785])
    mb_int.add_box_uv(-9.18, -6.52, 0.12, 0.155, z0, zc, "subway_tile")
    mb_int.add_box_uv(-9.18, -6.52, 2.755, 2.785, z0, zc, "subway_tile")
    mb_int.add_box_uv(-6.545, -6.515, 0.16, 1.74, z0, zc, "subway_tile")
    mb_int.add_box_uv(-6.545, -6.515, 2.66, 2.75, z0, zc, "subway_tile")
    mb_int.add_box_uv(-6.545, -6.515, 1.74, 2.66, 2.355, zc, "subway_tile")

    # Continuous walnut baseboards & ceiling crown molding along major Level 1 rooms (ZERO ceiling/wall slits!)
    _add_baseboard_box(mb_int, -0.86, 5.60, -10.22, -10.18, z0)
    _add_baseboard_box(mb_int, -0.86, 4.18, -2.62, -2.58, z0)
    _add_baseboard_box(mb_int, 5.70, 9.80, 7.14, 7.18, z0)
    _add_baseboard_box(mb_int, 9.80, 9.84, 0.22, 7.13, z0)
    _add_baseboard_box(mb_int, 7.72, 10.92, -7.32, -7.28, z0)
    _add_baseboard_box(mb_int, 10.91, 10.95, -7.27, 0.10, z0)
    _add_baseboard_box(mb_int, 0.38, 5.34, 2.60, 2.64, z0)
    _add_baseboard_box(mb_int, 0.36, 0.40, -2.44, 0.10, z0)        # Kitchenette West baseboard (INT-R1-1!)
    _add_baseboard_box(mb_int, 5.32, 5.355, 0.20, 2.58, z0)        # Kitchenette East baseboard
    _add_baseboard_box(mb_int, -9.18, 0.26, 8.34, 8.38, z0)
    _add_baseboard_box(mb_int, -9.18, -6.52, 2.915, 2.945, z0)
    # Walnut ceiling crown moldings sealing Boardroom & Director's Suite ceiling seams (14_int, 15_int!)
    mb_int.add_box_uv(-0.86, 7.56, -2.62, -2.58, zc - 0.075, zc - 0.002, "walnut_trim")
    mb_int.add_box_uv(7.72, 10.92, -0.11, -0.07, zc - 0.075, zc - 0.002, "walnut_trim")
    mb_int.add_box_uv(10.90, 10.94, -7.32, -0.12, zc - 0.075, zc - 0.002, "walnut_trim")

    # =========================================================================
    # 4. ROOM 1 — NE HISTORIC ENTRY FOYER, RECEPTION & TUDOR STAIRCASE
    # =========================================================================
    _add_tudor_staircase(mb_int, 5.70, 6.88, 3.85, 0.55, z0, 3.35)
    # Reception Desk welcoming visitors entering from u = 5.42, v = 5.50
    add_desk_workstation_uv(mb_int, 8.35, 5.50, z0, width=1.65, depth=0.72, face_dir="-u", wood_mat="walnut_trim", dual_monitor=False)
    add_office_chair_uv(mb_int, 9.05, 5.50, z0, yaw_deg=180.0, mat="leather_dark")
    # Runner rug inside front entrance
    mb_int.add_box_uv(5.85, 7.65, 4.75, 6.25, z0 + 0.002, z0 + 0.015, "rug_navy")
    # Heritage walnut/brass Schowe House Foyer Plaque narrowed ~12% clear of flanking East window trims (INT-R1-3!)
    mb_int.add_box_uv(9.78, 9.83, 3.31, 4.19, z0 + 1.07, z0 + 1.73, "walnut_trim")
    mb_int.add_sign_quad_uv(9.776, 3.75, z0 + 1.40, 0.82, 0.56, "-u", "tex_foyer_plaque")
    # J. C. Allen 1929 Historic Photograph on South Foyer partition (v = +0.23, u = 9.32, facing +v, clear of North windows!)
    mb_int.add_box_uv(8.92, 9.72, 0.22, 0.255, z0 + 1.05, z0 + 1.78, "walnut_trim")
    mb_int.add_sign_quad_uv(9.32, 0.26, z0 + 1.415, 0.72, 0.60, "+v", "tex_allen_photo")
    add_ceiling_drum_light_uv(mb_int, 7.85, 5.55, zc)
    add_ceiling_drum_light_uv(mb_int, 8.35, 2.25, zc)

    # =========================================================================
    # 5. ROOM 2 — GRAND SOUTH CROSS-WING PCRD BOARDROOM (with Limestone Hearth!)
    # =========================================================================
    _add_tudor_fireplace(mb_int, 0.15, 2.05, -10.24, z0)
    # Large woven Persian-style navy/gold boardroom rug
    mb_int.add_box_uv(0.55, 6.25, -8.35, -3.55, z0 + 0.002, z0 + 0.016, "rug_navy")
    # Grand 10-to-12-seat walnut conference table (centered at u = 3.35, v = -5.95)
    mb_int.add_box_uv(1.35, 5.35, -6.68, -5.22, z0 + 0.72, z0 + 0.77, "walnut_trim")
    mb_int.add_box_uv(1.85, 2.25, -6.32, -5.58, z0 + 0.018, z0 + 0.716, "walnut_trim")
    mb_int.add_box_uv(4.45, 4.85, -6.32, -5.58, z0 + 0.018, z0 + 0.716, "walnut_trim")
    # 10 curved executive swivel chairs cleanly around table
    for cu in (1.90, 2.85, 3.85, 4.80):
        add_office_chair_uv(mb_int, cu, -4.78, z0, yaw_deg=-90.0, mat="leather_dark")
        add_office_chair_uv(mb_int, cu, -7.12, z0, yaw_deg=90.0, mat="leather_dark")
    add_office_chair_uv(mb_int, 0.88, -5.95, z0, yaw_deg=0.0, mat="leather_dark")
    add_office_chair_uv(mb_int, 5.82, -5.95, z0, yaw_deg=180.0, mat="leather_dark")
    # Dressed Boardroom conference tabletop: brushed-brass speakerphone pod, dark leather portfolios & ceramic coffee mugs!
    mb_int.add_cyl_uv(3.35, -5.95, z0 + 0.774, z0 + 0.805, 0.16, 0.14, "bronze_frame", segs=16)
    mb_int.add_cyl_uv(3.35, -5.95, z0 + 0.806, z0 + 0.816, 0.08, 0.08, "brass_metal", segs=16)
    for pu in (1.90, 2.85, 3.85, 4.80):
        mb_int.add_box_uv(pu - 0.14, pu + 0.14, -5.52, -5.30, z0 + 0.774, z0 + 0.790, "leather_dark")
        mb_int.add_box_uv(pu - 0.14, pu + 0.14, -6.60, -6.38, z0 + 0.774, z0 + 0.790, "leather_dark")
        mb_int.add_cyl_uv(pu + 0.21, -5.45, z0 + 0.774, z0 + 0.86, 0.036, 0.036, "porcelain_white", segs=12)
        mb_int.add_cyl_uv(pu - 0.21, -6.45, z0 + 0.774, z0 + 0.86, 0.036, 0.036, "porcelain_white", segs=12)
    # Large Widescreen PCRD Regional Economic & Broadband Data Dashboard on North Boardroom wall (v = -2.59)
    mb_int.add_box_uv(0.85, 3.35, -2.63, -2.59, z0 + 0.92, z0 + 2.34, "bronze_frame")
    mb_int.add_sign_quad_uv(2.10, -2.635, z0 + 1.63, 2.36, 1.32, "-v", "tex_pcrd_screen")
    # Articulated Walnut Boardroom Credenza w/ recessed toe-kick, 4 oak Shaker doors/brass pulls, granite top & water carafe!
    mb_int.add_box_uv(1.05, 3.15, -3.10, -2.62, z0 + 0.004, z0 + 0.09, "walnut_trim")
    mb_int.add_box_uv(1.05, 3.15, -3.12, -2.62, z0 + 0.094, z0 + 0.74, "walnut_trim")
    mb_int.add_box_uv(1.03, 3.17, -3.14, -2.61, z0 + 0.744, z0 + 0.785, "granite_counter")
    for ci in range(4):
        cu0 = 1.09 + ci * 0.51
        mb_int.add_box_uv(cu0, cu0 + 0.47, -3.142, -3.122, z0 + 0.13, z0 + 0.70, "oak_cabinet")
        mb_int.add_box_uv(cu0 + 0.22, cu0 + 0.25, -3.162, -3.144, z0 + 0.52, z0 + 0.62, "brass_metal")
    mb_int.add_cyl_uv(1.42, -2.86, z0 + 0.788, z0 + 1.02, 0.065, 0.048, "stainless_brushed", segs=14)
    for mu in (1.58, 1.68):
        mb_int.add_cyl_uv(mu, -2.86, z0 + 0.788, z0 + 0.875, 0.034, 0.034, "porcelain_white", segs=12)
    # Stocked open-front oak bookcase along East Boardroom partition (u = 7.36, v = -5.45, facing -u)
    add_open_bookcase_uv(mb_int, 7.34, -5.45, z0, width=1.65, depth=0.38, height=2.15, face_dir="-u", wood_mat="walnut_trim", seed=2191)
    # Sunlit SW Bay Window reading chairs + side table
    add_office_chair_uv(mb_int, -0.45, -3.95, z0, yaw_deg=0.0, mat="leather_cognac")
    add_ceiling_drum_light_uv(mb_int, 2.25, -5.95, zc, r=0.28)
    add_ceiling_drum_light_uv(mb_int, 4.45, -5.95, zc, r=0.28)

    # =========================================================================
    # 6. ROOM 3 — EAST NORTHWESTERN AVE DIRECTOR'S SUITE
    # =========================================================================
    mb_int.add_box_uv(8.05, 10.65, -6.55, -1.55, z0 + 0.002, z0 + 0.015, "rug_burgundy")
    add_desk_workstation_uv(mb_int, 9.45, -2.75, z0, width=1.75, depth=0.82, face_dir="-v", wood_mat="walnut_trim", dual_monitor=True)
    add_office_chair_uv(mb_int, 9.45, -1.95, z0, yaw_deg=-90.0, mat="leather_dark")
    # Guest seating group in sunlit SE bay
    add_office_chair_uv(mb_int, 8.65, -5.35, z0, yaw_deg=45.0, mat="leather_cognac")
    add_office_chair_uv(mb_int, 10.15, -5.35, z0, yaw_deg=135.0, mat="leather_cognac")
    mb_int.add_cyl_uv(9.40, -5.35, z0 + 0.016, z0 + 0.48, 0.05, 0.04, "walnut_trim", segs=12)
    mb_int.add_cyl_uv(9.40, -5.35, z0 + 0.484, z0 + 0.52, 0.42, 0.42, "walnut_trim", segs=16)
    add_open_bookcase_uv(mb_int, 7.96, -4.35, z0, width=1.65, depth=0.38, height=2.15, face_dir="+u", wood_mat="walnut_trim", seed=2192)
    # Unique framed Wabash Valley art on North wall of Director's Suite (zero triplication of Bell Tower!)
    mb_int.add_box_uv(8.92, 9.88, -0.12, -0.08, z0 + 1.05, z0 + 1.92, "walnut_trim")
    mb_int.add_sign_quad_uv(9.40, -0.126, z0 + 1.485, 0.86, 0.74, "-v", "tex_wabash_art")
    add_ceiling_drum_light_uv(mb_int, 9.35, -3.75, zc)

    # =========================================================================
    # 7. ROOM 4 — CENTRAL KITCHENETTE & HOSPITALITY BREAK LOUNGE (Articulated Shaker Cabinetry!)
    # =========================================================================
    # Toe-kick, carcass, 4 articulated oak Shaker doors + brass pulls, granite counter w/ recessed sink, subway backsplash!
    mb_int.add_box_uv(0.60, 2.85, -2.42, -1.92, z0 + 0.004, z0 + 0.10, "walnut_trim")
    mb_int.add_box_uv(0.60, 2.85, -2.42, -1.86, z0 + 0.104, z0 + 0.86, "walnut_trim")
    for i in range(4):
        du0 = 0.63 + i * 0.55
        du1 = du0 + 0.51
        mb_int.add_box_uv(du0, du1, -1.856, -1.832, z0 + 0.14, z0 + 0.66, "oak_cabinet")
        mb_int.add_box_uv(du0, du1, -1.856, -1.832, z0 + 0.68, z0 + 0.83, "oak_cabinet")
        mb_int.add_box_uv(0.5 * (du0 + du1) - 0.05, 0.5 * (du0 + du1) + 0.05, -1.828, -1.812, z0 + 0.745, z0 + 0.765, "brass_metal")
        mb_int.add_box_uv(du1 - 0.06, du1 - 0.04, -1.828, -1.812, z0 + 0.52, z0 + 0.62, "brass_metal")
    # Granite countertop with hollow recessed stainless sink cutout
    mb_int.add_box_uv(0.58, 1.38, -2.44, -1.80, z0 + 0.864, z0 + 0.91, "granite_counter")
    mb_int.add_box_uv(1.98, 2.87, -2.44, -1.80, z0 + 0.864, z0 + 0.91, "granite_counter")
    mb_int.add_box_uv(1.384, 1.976, -2.44, -2.30, z0 + 0.864, z0 + 0.91, "granite_counter")
    mb_int.add_box_uv(1.384, 1.976, -1.94, -1.80, z0 + 0.864, z0 + 0.91, "granite_counter")
    mb_int.add_box_uv(1.386, 1.974, -2.296, -1.944, z0 + 0.76, z0 + 0.78, "chrome_metal")
    mb_int.add_box_uv(1.386, 1.406, -2.296, -1.944, z0 + 0.784, z0 + 0.908, "chrome_metal")
    mb_int.add_box_uv(1.954, 1.974, -2.296, -1.944, z0 + 0.784, z0 + 0.908, "chrome_metal")
    mb_int.add_box_uv(1.41, 1.95, -2.296, -2.276, z0 + 0.784, z0 + 0.908, "chrome_metal")
    mb_int.add_box_uv(1.41, 1.95, -1.964, -1.944, z0 + 0.784, z0 + 0.908, "chrome_metal")
    mb_int.add_cyl_uv(1.68, -2.35, z0 + 0.914, z0 + 1.15, 0.018, 0.015, "chrome_metal", segs=10)
    mb_int.add_box_uv(1.665, 1.695, -2.35, -2.18, z0 + 1.135, z0 + 1.16, "chrome_metal")
    # Crisp white subway-tile backsplash + articulated 4-door upper wall cabinets
    mb_int.add_box_uv(0.60, 2.85, -2.44, -2.42, z0 + 0.914, z0 + 1.54, "subway_tile")
    mb_int.add_box_uv(0.60, 2.85, -2.42, -2.08, z0 + 1.55, z0 + 2.35, "walnut_trim")
    for i in range(4):
        du0 = 0.63 + i * 0.55
        du1 = du0 + 0.51
        mb_int.add_box_uv(du0, du1, -2.076, -2.052, z0 + 1.58, z0 + 2.32, "oak_cabinet")
        mb_int.add_box_uv(du1 - 0.06, du1 - 0.04, -2.048, -2.032, z0 + 1.64, z0 + 1.74, "brass_metal")
    # Articulated commercial espresso/coffee station (chrome base, dark housing, glass carafe & porcelain mugs!)
    mb_int.add_box_uv(2.22, 2.66, -2.34, -2.06, z0 + 0.914, z0 + 0.96, "chrome_metal")
    mb_int.add_box_uv(2.24, 2.64, -2.34, -2.16, z0 + 0.964, z0 + 1.32, "bronze_frame")
    mb_int.add_box_uv(2.24, 2.64, -2.156, -2.04, z0 + 1.22, z0 + 1.32, "chrome_metal")
    mb_int.add_cyl_uv(2.44, -2.11, z0 + 0.964, z0 + 1.16, 0.065, 0.052, "bronze_frame", segs=12)
    for mu in (2.06, 2.15):
        mb_int.add_cyl_uv(mu, -2.04, z0 + 0.914, z0 + 1.01, 0.036, 0.036, "porcelain_white", segs=10)
    # Articulated French-door brushed-stainless refrigerator with vertical chrome handles & freezer drawer
    mb_int.add_box_uv(2.96, 3.80, -2.42, -1.78, z0 + 0.004, z0 + 1.96, "bronze_frame")
    mb_int.add_box_uv(2.97, 3.37, -1.776, -1.73, z0 + 0.64, z0 + 1.94, "chrome_metal")
    mb_int.add_box_uv(3.39, 3.79, -1.776, -1.73, z0 + 0.64, z0 + 1.94, "chrome_metal")
    mb_int.add_box_uv(2.97, 3.79, -1.776, -1.73, z0 + 0.04, z0 + 0.61, "chrome_metal")
    mb_int.add_box_uv(3.31, 3.34, -1.725, -1.69, z0 + 0.85, z0 + 1.55, "bronze_frame")
    mb_int.add_box_uv(3.42, 3.45, -1.725, -1.69, z0 + 0.85, z0 + 1.55, "bronze_frame")
    mb_int.add_box_uv(3.15, 3.60, -1.725, -1.69, z0 + 0.50, z0 + 0.53, "bronze_frame")
    # Two smooth 32-segment sunlit hospitality bistro tables + chairs near North window + visible ceiling drum lights!
    for bu in (1.75, 3.45):
        mb_int.add_cyl_uv(bu, 1.15, z0 + 0.004, z0 + 0.04, 0.24, 0.22, "bronze_frame", segs=24)
        mb_int.add_cyl_uv(bu, 1.15, z0 + 0.044, z0 + 0.72, 0.040, 0.038, "bronze_frame", segs=16)
        mb_int.add_cyl_uv(bu, 1.15, z0 + 0.724, z0 + 0.76, 0.46, 0.46, "oak_cabinet", segs=32)
        add_office_chair_uv(mb_int, bu - 0.58, 1.15, z0, yaw_deg=0.0, mat="leather_cognac")
        add_office_chair_uv(mb_int, bu + 0.58, 1.15, z0, yaw_deg=180.0, mat="leather_cognac")
    add_ceiling_drum_light_uv(mb_int, 2.45, -0.75, zc, r=0.25)
    add_ceiling_drum_light_uv(mb_int, 2.65, 1.25, zc, r=0.22)

    # =========================================================================
    # 8. ROOM 5 — WEST 1990 WING RESEARCH ANALYSTS OPEN OFFICE & 1F ADA RESTROOM
    # =========================================================================
    # Full ADA Restroom fixtures (u ∈ [-9.18, -6.52], v ∈ [0.16, 2.78])
    add_restroom_fixtures_uv(mb_int, -9.18, -6.52, 0.16, 2.78, z0)
    add_ceiling_drum_light_uv(mb_int, -7.85, 1.48, zc, r=0.18)

    # 4 Modern Research Analyst Workstations in sunlit open office (clear of ALL windows!)
    ws_coords = [(-6.85, 4.55, 0.0), (-6.85, 6.75, 0.0), (-2.65, 4.55, 180.0), (-2.65, 6.75, 180.0)]
    for wu, wv, wyaw in ws_coords:
        fdir = "+u" if wyaw == 0.0 else "-u"
        add_desk_workstation_uv(mb_int, wu, wv, z0, width=1.55, depth=0.75, face_dir=fdir, wood_mat="oak_cabinet", dual_monitor=True)
        chair_u = wu - 0.72 if wyaw == 0.0 else wu + 0.72
        add_office_chair_uv(mb_int, chair_u, wv, z0, yaw_deg=wyaw, mat="leather_dark")

    # PCRD Research Agenda Whiteboard cleanly on North exterior wall of 1F Restroom (100% clear of restroom doorway!)
    mb_int.add_box_uv(-8.82, -6.82, 2.915, 2.95, z0 + 0.92, z0 + 2.18, "bronze_frame")
    mb_int.add_sign_quad_uv(-7.82, 2.956, z0 + 1.55, 1.92, 1.20, "+v", "tex_whiteboard")
    # Stocked open-front oak bookcase along solid NW wall (clear of windows!)
    add_open_bookcase_uv(mb_int, -7.25, 8.14, z0, width=1.85, depth=0.38, height=2.15, face_dir="-v", wood_mat="oak_cabinet", seed=2193)
    # Sunlit round research table in 1-story West South Bay Alcove (u = -6.45, v = -1.25)
    mb_int.add_cyl_uv(-6.45, -1.25, z0 + 0.004, z0 + 0.72, 0.05, 0.05, "walnut_trim", segs=12)
    mb_int.add_cyl_uv(-6.45, -1.25, z0 + 0.724, z0 + 0.76, 0.62, 0.62, "oak_cabinet", segs=18)
    add_office_chair_uv(mb_int, -7.28, -1.25, z0, yaw_deg=0.0, mat="leather_cognac")
    add_office_chair_uv(mb_int, -5.62, -1.25, z0, yaw_deg=180.0, mat="leather_cognac")
    add_ceiling_drum_light_uv(mb_int, -4.75, 5.65, zc, r=0.26)
    add_ceiling_drum_light_uv(mb_int, -4.75, 2.25, zc, r=0.26)
    add_ceiling_drum_light_uv(mb_int, -6.45, -1.25, zc - 0.14, r=0.20)
