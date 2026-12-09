"""
Complete Walkable, Enclosed & Natively Lit Level 1 Commons Interior Builder
for Rank 169: Eleanor B. Shreve Residence Hall (SHRV).
Covers 100% of Level 1 commons footprint (zero empty voids in cutaways, zero raw brick indoors):
  - 1F North URSC Study Hall & Purdue IT Computer Lab (Z=0.08..2.98 m)
  - NW & NE Residential Entry Lobbies (Z=0.64..3.52 m)
  - Central 1F Main Lobby, 24-Hour Front Desk & Mailroom (Z=0.64..3.15 m)
  - SW 1-Story Wing: Student Recreation Room (Billiards + Ping-Pong + TV) & Community Kitchenette
  - SE 1-Story Wing: Central Laundry Room (16 stainless front-load units) & Study/Vending Lounge
  - Central-South Core: Grand Piano Formal Lounge + South Service/Freight Vestibule & Mechanical Core
"""
from shreve_config import (
    BMBuilder, add_invisible_area_light,
    U_W1, U_E0, U_COL_W_BRK, U_COL_E_LIM, WALL_T,
    V_COL_GLASS, V_PORT_IN, V_COM_N, V_COM_S,
    V_LOW_S_W, V_LOW_S_E, U_SPINE_W, U_SPINE_E, V_SPINE_S,
)
from shreve_furniture import (
    add_plush_sofa, add_armchair, add_ergo_chair, add_study_table,
    add_pc_workstation, add_grand_piano, add_billiards_table,
    add_ping_pong_table, add_washer_dryer, add_potted_plant,
    add_laundry_basket, add_detergent_jug,
)

Z_URSC = 0.08        # 1F URSC floor (grade entry at Bay 1 double doors)
Z_MAIN = 0.64        # 1F Main Residence Lobby / Commons / Wings floor (portico level)
Z_CEIL_F1 = 3.06     # 1F acoustic ceiling under 2F floor slab (3.06..3.25)
Z_CEIL_LOW = 3.74    # SW & SE 1-story wing ceiling under 3.86 roof deck


def _troffer(b_arch, coll, name, u, v, z_ceil, energy=180.0, sx=1.20, sy=0.60):
    """Recessed glowing troffer lens (>= 8 mm below ceiling/wall top) + strictly invisible Cycles AREA light."""
    b_arch.box(u - sx * 0.5, u + sx * 0.5, v - sy * 0.5, v + sy * 0.5, z_ceil - 0.036, z_ceil - 0.008, "LightDiff")
    add_invisible_area_light(coll, name, u, v, z_ceil - 0.08, energy, sx, sy)


def _build_f1_slabs_and_partitions(b_arch):
    """Clean continuous floors, ceilings & interior drywall/walnut partitions (0 SAT, 0 brick indoors)."""
    # 1. FLOOR SLABS
    # 1F URSC North Pavilion (u: U_COL_W_BRK+WALL_T .. U_COL_E_LIM-WALL_T, v: 13.4..V_COL_GLASS-0.20)
    b_arch.box(U_COL_W_BRK + WALL_T, U_COL_E_LIM - WALL_T, 13.40, V_COL_GLASS - 0.21, 0.0, Z_URSC, "CarpetSlate")
    # NW & NE Portico Lobbies (v: 13.40..V_PORT_IN-0.08, Z = 0.64)
    b_arch.box(U_W1, U_COL_W_BRK, 13.40, V_PORT_IN - 0.09, 0.0, Z_MAIN, "Terrazzo")
    b_arch.box(U_COL_E_LIM, U_E0, 13.40, V_PORT_IN - 0.09, 0.0, Z_MAIN, "Terrazzo")
    # Main Central Commons Floor (U_W1..U_E0, V_COM_S..13.40)
    b_arch.box(U_W1, U_E0, V_COM_S, 13.40, 0.0, Z_MAIN, "Terrazzo")
    # SW 1-Story Wing Floor (Rec Room + Kitchenette)
    b_arch.box(U_W1, U_SPINE_W, V_LOW_S_W + WALL_T, V_COM_S, 0.0, Z_MAIN, "CarpetNavy")
    # SE 1-Story Wing Floor (Laundry + Lounge)
    b_arch.box(U_SPINE_E, U_E0, V_LOW_S_E + WALL_T, V_COM_S, 0.0, Z_MAIN, "TileFloor")
    # Central-South Core Floor (Grand Piano Lounge + Service/Freight Core — inset inside spine brick walls!)
    b_arch.box(U_SPINE_W + WALL_T + 0.01, U_SPINE_E - WALL_T - 0.01, V_SPINE_S + WALL_T + 0.01, V_COM_S, 0.0, Z_MAIN, "Maple")

    # 2. 1F ACOUSTIC CEILINGS (clean underside of 2F slab; avoids overlapping roof deck!)
    b_arch.box(U_COL_W_BRK + WALL_T, U_COL_E_LIM - WALL_T, 13.40, V_COL_GLASS - 0.21, Z_CEIL_F1, 3.25, "Ceiling", {"+z": "CarpetSlate"})
    b_arch.box(U_W1, U_E0, V_COM_S, 13.40, Z_CEIL_F1, 3.25, "Ceiling", {"+z": "CarpetCream"})
    b_arch.box(U_SPINE_W + WALL_T, U_SPINE_E - WALL_T, V_SPINE_S + WALL_T, V_COM_S, Z_CEIL_F1, 3.25, "Ceiling", {"+z": "CarpetSlate"})
    # NW & NE Portico Lobby ceilings (Z = 3.55..3.64)
    b_arch.box(U_W1, U_COL_W_BRK, 13.40, V_PORT_IN - 0.09, 3.52, 3.64, "Ceiling")
    b_arch.box(U_COL_E_LIM, U_E0, 13.40, V_PORT_IN - 0.09, 3.52, 3.64, "Ceiling")

    # 3. INTERIOR PARTITION WALLS (clean doorways between every major zone, zero raw brick!)
    # Wall separating URSC (v > 13.40) from Main Lobby (v < 13.40) resting cleanly on Z_MAIN!
    for u0, u1 in ((U_COL_W_BRK + WALL_T, -10.5), (-6.5, 6.5), (10.5, U_COL_E_LIM - WALL_T)):
        b_arch.box(u0, u1, 13.24, 13.40, Z_MAIN, Z_CEIL_F1, "Drywall", {"-v": "Walnut"})
    for su in (-8.5, 8.5):  # 4 terrazzo steps connecting Main Lobby (0.64) down to URSC (0.08)
        for st in range(4):
            zt = Z_MAIN - (st + 1) * 0.14
            b_arch.box(su - 1.90, su + 1.90, 13.40 + st * 0.32, 13.40 + (st + 1) * 0.32, Z_URSC, max(Z_URSC + 0.04, zt), "Terrazzo")
    # Solid walnut feature wall behind 24-Hr Front Desk (-6.5..+6.5) with wide flanking portals to Grand Lounge!
    b_arch.box(U_W1, -18.5, 3.44, 3.60, Z_MAIN, Z_CEIL_F1, "Walnut")
    b_arch.box(-14.5, -10.0, 3.44, 3.60, Z_MAIN, Z_CEIL_F1, "Walnut")
    b_arch.box(-6.5, 6.5, 3.44, 3.60, Z_MAIN, Z_CEIL_F1, "Walnut")
    b_arch.box(10.0, 14.5, 3.44, 3.60, Z_MAIN, Z_CEIL_F1, "Walnut")
    b_arch.box(18.5, U_E0, 3.44, 3.60, Z_MAIN, Z_CEIL_F1, "Walnut")
    # Partitions separating Central Grand Lounge (U_SPINE_W..U_SPINE_E) from SW Rec/Kitchen & SE Laundry (full height to 3.86!)
    for v0, v1 in ((V_LOW_S_W + WALL_T, -12.5), (-9.5, V_COM_S)):
        b_arch.box(U_SPINE_W - 0.16, U_SPINE_W, v0, v1, Z_MAIN, 3.86, "Drywall")
    b_arch.box(U_SPINE_W - 0.16, U_SPINE_W, -12.5, -9.5, Z_MAIN + 2.18, 3.86, "Drywall")
    for v0, v1 in ((V_LOW_S_E + WALL_T, -11.5), (-8.5, V_COM_S)):
        b_arch.box(U_SPINE_E, U_SPINE_E + 0.16, v0, v1, Z_MAIN, 3.86, "Drywall")
    b_arch.box(U_SPINE_E, U_SPINE_E + 0.16, -11.5, -8.5, Z_MAIN + 2.18, 3.86, "Drywall")
    # North enclosing walls of SW & SE 1-Story Wings (v = V_COM_S - 0.16 .. V_COM_S, full height Z_MAIN..3.86 -> seals Rec/Kitchen/Laundry airtight!)
    # SW Wing: clean 2.0 m doorway into Rec Room (-25.5..-23.5); solid backsplash wall behind Kitchenette (-19.8..-9.6)!
    b_arch.box(U_W1, -25.5, V_COM_S - 0.16, V_COM_S, Z_MAIN, 3.86, "Drywall")
    b_arch.box(-25.5, -23.5, V_COM_S - 0.16, V_COM_S, Z_MAIN + 2.18, 3.86, "Drywall")
    b_arch.box(-23.5, U_SPINE_W - 0.16, V_COM_S - 0.16, V_COM_S, Z_MAIN, 3.86, "Drywall")
    # SE Wing: solid wall behind Laundry north washers (9.6..21.4); clean 2.0 m doorway into SE Lounge (24.5..26.5)!
    b_arch.box(U_SPINE_E + 0.16, 24.5, V_COM_S - 0.16, V_COM_S, Z_MAIN, 3.86, "Drywall")
    b_arch.box(24.5, 26.5, V_COM_S - 0.16, V_COM_S, Z_MAIN + 2.18, 3.86, "Drywall")
    b_arch.box(26.5, U_E0, V_COM_S - 0.16, V_COM_S, Z_MAIN, 3.86, "Drywall")
    # Partition inside SW Wing splitting Student Rec Room (u: -30.8..-19.8) & Community Kitchenette (u: -19.8..-9.6)
    for v0, v1 in ((V_LOW_S_W + WALL_T, -11.8), (-9.2, V_COM_S - 0.16)):
        b_arch.box(-19.96, -19.80, v0, v1, Z_MAIN, 3.86, "Drywall")
    b_arch.box(-19.96, -19.80, -11.8, -9.2, Z_MAIN + 2.18, 3.86, "Drywall")
    # Partition inside SE Wing splitting Central Laundry (u: 9.6..21.5) & Study/Vending Lounge (u: 21.5..30.8)
    for v0, v1 in ((V_LOW_S_E + WALL_T, -11.0), (-8.4, V_COM_S - 0.16)):
        b_arch.box(21.40, 21.56, v0, v1, Z_MAIN, 3.86, "Drywall")
    b_arch.box(21.40, 21.56, -11.0, -8.4, Z_MAIN + 2.18, 3.86, "Drywall")
    # Partition inside Central-South Spine splitting Grand Piano Lounge (v > -13.0) & South Freight/Mechanical Core (v < -13.0)
    b_arch.box(U_SPINE_W + WALL_T, -1.6, -13.16, -13.00, Z_MAIN, Z_CEIL_F1, "Drywall", {"+v": "Walnut"})
    b_arch.box(1.6, U_SPINE_E - WALL_T, -13.16, -13.00, Z_MAIN, Z_CEIL_F1, "Drywall", {"+v": "Walnut"})
    # Double steel service doors to Freight Vestibule
    b_arch.box(-1.55, -0.02, -13.12, -13.04, Z_MAIN, Z_MAIN + 2.15, "AlumSilver")
    b_arch.box(0.02, 1.55, -13.12, -13.04, Z_MAIN, Z_MAIN + 2.15, "AlumSilver")
    # Crisp framed doorway casings (non-overlapping jambs + outside trim header -> 0 SAT!) & baseboards
    b_arch.box(-25.58, -25.50, V_COM_S - 0.19, V_COM_S - 0.162, Z_MAIN + 0.008, Z_MAIN + 2.18, "Walnut")
    b_arch.box(-23.50, -23.42, V_COM_S - 0.19, V_COM_S - 0.162, Z_MAIN + 0.008, Z_MAIN + 2.18, "Walnut")
    b_arch.box(-25.58, -23.42, V_COM_S - 0.19, V_COM_S - 0.162, Z_MAIN + 2.18, Z_MAIN + 2.28, "Walnut")
    b_arch.box(U_SPINE_E + 0.162, U_SPINE_E + 0.19, -11.58, -11.50, Z_MAIN + 0.008, Z_MAIN + 2.18, "Walnut")
    b_arch.box(U_SPINE_E + 0.162, U_SPINE_E + 0.19, -8.50, -8.42, Z_MAIN + 0.008, Z_MAIN + 2.18, "Walnut")
    b_arch.box(U_SPINE_E + 0.162, U_SPINE_E + 0.19, -11.58, -8.42, Z_MAIN + 2.18, Z_MAIN + 2.28, "Walnut")
    # Crisp baseboards (Z_MAIN + 0.008..0.11 -> strictly > 6.2 mm clear of wall bottom!)
    b_arch.box(U_W1 + 0.01, -25.59, V_COM_S - 0.19, V_COM_S - 0.162, Z_MAIN + 0.008, Z_MAIN + 0.11, "Walnut")
    b_arch.box(-23.41, -19.96, V_COM_S - 0.19, V_COM_S - 0.162, Z_MAIN + 0.008, Z_MAIN + 0.11, "Walnut")
    b_arch.box(U_SPINE_E + 0.162, 21.40, V_COM_S - 0.19, V_COM_S - 0.162, Z_MAIN + 0.008, Z_MAIN + 0.11, "Walnut")
    # East/West interior dividing walls of NW & NE Lobbies (keeping open colonnade circulation)
    b_arch.box(-19.48, -19.30, 6.0, 13.24, Z_MAIN, Z_CEIL_F1, "Walnut")
    b_arch.box(19.30, 19.48, 6.0, 13.24, Z_MAIN, Z_CEIL_F1, "Walnut")


def _furnish_ursc_f1(b_furn, b_arch, coll):
    """1F North URSC Collaborative Study Hall & Purdue IT Computer Lab (purdue_shreve_ursc_interior_2021.jpg)."""
    # Crisp white architectural square columns w/ dark baseboards (matching 2021 URSC photo!)
    for cu in (-11.5, -3.8, 3.8, 11.5):
        b_arch.box(cu - 0.30, cu + 0.30, 19.40, 20.00, Z_URSC, Z_CEIL_F1, "Ceramic")
        b_arch.box(cu - 0.32, cu + 0.32, 19.38, 19.40, Z_URSC, Z_URSC + 0.11, "SteelDark")
        b_arch.box(cu - 0.32, cu + 0.32, 20.00, 20.02, Z_URSC, Z_URSC + 0.11, "SteelDark")
        b_arch.box(cu - 0.32, cu - 0.30, 19.40, 20.00, Z_URSC, Z_URSC + 0.11, "SteelDark")
        b_arch.box(cu + 0.30, cu + 0.32, 19.40, 20.00, Z_URSC, Z_URSC + 0.11, "SteelDark")
    # URSC Reception & Checkout Desk (East side near Bay 1 double entrance doors)
    b_furn.box(9.8, 14.2, 16.0, 16.75, Z_URSC, Z_URSC + 0.96, "Maple")
    b_furn.box(9.75, 14.25, 15.95, 16.82, Z_URSC + 0.96, Z_URSC + 1.02, "Quartz")
    add_pc_workstation(b_furn, 11.2, 16.38, Z_URSC + 1.02, yaw_deg=180.0)
    add_pc_workstation(b_furn, 13.0, 16.38, Z_URSC + 1.02, yaw_deg=180.0)
    # Exact 2.28:1 aspect-ratio URSC Sign (3.20 m x 1.40 m -> ZERO stretching!)
    b_furn.box(10.5, 13.7, 13.41, 13.45, Z_URSC + 1.05, Z_URSC + 2.48, "SteelDark")
    b_furn.sign_quad((13.66, 13.465, Z_URSC + 1.09), (10.54, 13.465, Z_URSC + 1.09),
                     (10.54, 13.465, Z_URSC + 2.44), (13.66, 13.465, Z_URSC + 2.44), "TexURSCSign")
    # Collaborative Maple Study Tables (West & Center sunlit North bays w/ open laptops & books!)
    for idx_t, (tu, tv) in enumerate(((-13.2, 22.8), (-7.6, 22.8), (-1.8, 22.8), (4.0, 22.8), (-13.2, 16.8), (-7.6, 16.8))):
        add_study_table(b_furn, tu, tv, Z_URSC, lu=2.20, lv=1.05, yaw_deg=0.0, chairs=4, chair_mat="FabCharcoal", props=(idx_t % 2 == 0))
    # Purdue IT PC & Mac Computer Lab Bank (Center-East, 2 back-to-back rows = 10 workstations!)
    for row_v in (16.4, 18.0):
        b_furn.box(-4.2, 6.2, row_v - 0.42, row_v + 0.42, Z_URSC + 0.71, Z_URSC + 0.75, "Maple")
        for lx in (-4.0, 1.0, 6.0):
            b_furn.cyl(lx, row_v - 0.34, Z_URSC, Z_URSC + 0.71, 0.025, "SteelDark", segs=8)
            b_furn.cyl(lx, row_v + 0.34, Z_URSC, Z_URSC + 0.71, 0.025, "SteelDark", segs=8)
        yaw = 180.0 if row_v > 17.0 else 0.0
        cy_off = 0.54 if row_v > 17.0 else -0.54
        for wu in (-3.2, -1.1, 1.0, 3.1, 5.2):
            add_pc_workstation(b_furn, wu, row_v, Z_URSC + 0.75, yaw_deg=yaw)
            add_ergo_chair(b_furn, wu, row_v + cy_off, Z_URSC, yaw_deg=yaw + 180.0, fab_mat="FabNavy")
    # Exact 16:9 aspect-ratio Whiteboard (2.66 m x 1.50 m -> ZERO stretching!) + adjacent URSC info board
    b_furn.box(-4.20, -1.46, 13.41, 13.45, Z_URSC + 0.96, Z_URSC + 2.52, "AlumSilver")
    b_furn.sign_quad((-1.50, 13.465, Z_URSC + 1.00), (-4.16, 13.465, Z_URSC + 1.00),
                     (-4.16, 13.465, Z_URSC + 2.48), (-1.50, 13.465, Z_URSC + 2.48), "TexWhiteboard")
    b_furn.box(1.10, 3.84, 13.41, 13.45, Z_URSC + 0.96, Z_URSC + 2.52, "AlumSilver")
    b_furn.sign_quad((3.80, 13.465, Z_URSC + 1.00), (1.14, 13.465, Z_URSC + 1.00),
                     (1.14, 13.465, Z_URSC + 2.48), (3.80, 13.465, Z_URSC + 2.48), "TexWhiteboard")
    # Potted indoor plants near colonnade corners
    for pu, pv in ((-15.2, 24.4), (9.0, 24.4), (14.8, 22.8)):
        add_potted_plant(b_furn, pu, pv, Z_URSC, scale=1.1, seed=int(abs(pu)))
    # Native ceiling troffers + invisible Cycles lights
    for i, lu in enumerate((-12.5, -5.0, 2.5, 10.5)):
        for j, lv in enumerate((16.5, 22.8)):
            _troffer(b_arch, coll, f"L_F1_URSC_{i}_{j}", lu, lv, Z_CEIL_F1, energy=240.0, sx=1.5, sy=0.75)


def _furnish_main_lobby_and_porticos(b_furn, b_arch, coll):
    """Main 1F Residence Lobby, 24-Hour Front Desk, Eleanor Shreve Heritage Wall, Mailroom & NW/NE Lobbies."""
    # 24-Hour Front Reception Desk (L-shaped walnut-slatted mid-century counter w/ quartz top!)
    b_furn.box(-5.6, 5.6, 6.20, 7.05, Z_MAIN, Z_MAIN + 0.96, "Walnut")
    b_furn.box(-5.6, -4.75, 7.05, 9.80, Z_MAIN, Z_MAIN + 0.96, "Walnut")
    b_furn.box(-5.66, 5.66, 6.14, 7.12, Z_MAIN + 0.96, Z_MAIN + 1.02, "Quartz")
    b_furn.box(-5.66, -4.68, 7.12, 9.86, Z_MAIN + 0.96, Z_MAIN + 1.02, "Quartz")
    # Vertical maple accent slats along reception desk front
    for k in range(26):
        sx = -5.4 + k * 0.43
        b_furn.box(sx, sx + 0.14, 7.06, 7.09, Z_MAIN + 0.08, Z_MAIN + 0.94, "Maple")
    # Dual staff monitors shifted wide (-3.6, +3.6) completely clear of the centered Heritage Plaque!
    add_pc_workstation(b_furn, -3.6, 6.62, Z_MAIN + 1.02, yaw_deg=0.0)
    add_pc_workstation(b_furn, 3.6, 6.62, Z_MAIN + 1.02, yaw_deg=0.0)
    # Exact 2:1 aspect-ratio SHREVE HALL HERITAGE PLAQUE (3.00 m x 1.50 m -> ZERO stretching, 100% unobstructed!)
    b_furn.box(-1.55, 1.55, 3.61, 3.65, Z_MAIN + 0.85, Z_MAIN + 2.40, "SteelDark")
    b_furn.sign_quad((1.50, 3.665, Z_MAIN + 0.88), (-1.50, 3.665, Z_MAIN + 0.88),
                     (-1.50, 3.665, Z_MAIN + 2.38), (1.50, 3.665, Z_MAIN + 2.38), "TexLobbyWall")
    # Exact 3:1 aspect-ratio Front Desk banner sign (2.70 m x 0.90 m)
    b_furn.box(-1.40, 1.40, 13.19, 13.23, Z_MAIN + 1.40, Z_MAIN + 2.35, "SteelDark")
    b_furn.sign_quad((-1.35, 13.175, Z_MAIN + 1.43), (1.35, 13.175, Z_MAIN + 1.43),
                     (1.35, 13.175, Z_MAIN + 2.33), (-1.35, 13.175, Z_MAIN + 2.33), "TexFrontDesk")
    # Student Mailbox Bank (brass-front boxes along east lobby wall u = 19.25)
    b_furn.box(18.65, 19.28, 6.4, 12.6, Z_MAIN + 0.45, Z_MAIN + 2.10, "Walnut")
    for r in range(5):
        for c in range(14):
            bv = 6.65 + c * 0.42
            bz = Z_MAIN + 0.56 + r * 0.30
            b_furn.box(18.62, 18.65, bv, bv + 0.36, bz, bz + 0.24, "Brass")
    # Waiting Lounge Seating Group in Main Lobby (area rug Z+0.008..0.022 -> > 6.2 mm clear of floor!)
    b_furn.box(-3.8, 3.8, 8.8, 12.4, Z_MAIN + 0.008, Z_MAIN + 0.022, "CarpetCream")
    add_plush_sofa(b_furn, 0.0, 11.6, Z_MAIN + 0.022, yaw_deg=180.0, length=2.40, fab_mat="FabNavy", pillow_mat="FabGold")
    add_armchair(b_furn, -2.8, 10.2, Z_MAIN + 0.022, yaw_deg=-90.0, fab_mat="FabBurgundy")
    add_armchair(b_furn, 2.8, 10.2, Z_MAIN + 0.022, yaw_deg=90.0, fab_mat="FabBurgundy")
    # Walnut coffee table
    b_furn.box(-1.05, 1.05, 9.65, 10.45, Z_MAIN + 0.40, Z_MAIN + 0.45, "Walnut")
    for lx in (-0.92, 0.92):
        for ly in (9.76, 10.34):
            b_furn.cyl(lx, ly, Z_MAIN + 0.022, Z_MAIN + 0.40, 0.025, "Walnut", segs=8)
    # NW & NE Portico Entry Lobbies: lounge seating, directory & plants
    for sgn, lu in ((-1, -25.0), (1, 25.0)):
        add_plush_sofa(b_furn, lu, 11.2, Z_MAIN, yaw_deg=0.0, length=2.10, fab_mat="FabNavy")
        add_potted_plant(b_furn, lu - sgn * 3.8, 17.5, Z_MAIN, scale=1.15, seed=7 + sgn)
        add_potted_plant(b_furn, lu + sgn * 3.8, 17.5, Z_MAIN, scale=1.05, seed=9 + sgn)
        # Building Directory sign mounted solidly on NW/NE walnut dividing wall (v = 10.6..11.6 -> zero floating sign!)
        u_dir = -19.52 if sgn < 0 else 19.52
        b_furn.box(u_dir - 0.03, u_dir + 0.03, 10.5, 11.5, Z_MAIN + 0.85, Z_MAIN + 2.25, "SteelDark")
        if sgn < 0:
            b_furn.sign_quad((u_dir - 0.045, 11.46, Z_MAIN + 0.90), (u_dir - 0.045, 10.54, Z_MAIN + 0.90),
                             (u_dir - 0.045, 10.54, Z_MAIN + 2.20), (u_dir - 0.045, 11.46, Z_MAIN + 2.20), "TexFloorDir")
        else:
            b_furn.sign_quad((u_dir + 0.045, 10.54, Z_MAIN + 0.90), (u_dir + 0.045, 11.46, Z_MAIN + 0.90),
                             (u_dir + 0.045, 11.46, Z_MAIN + 2.20), (u_dir + 0.045, 10.54, Z_MAIN + 2.20), "TexFloorDir")
        _troffer(b_arch, coll, f"L_F1_Portico_{sgn}", lu, 15.8, 3.52, energy=220.0, sx=1.5, sy=0.75)
        _troffer(b_arch, coll, f"L_F1_WingLob_{sgn}", lu, 8.2, Z_CEIL_F1, energy=200.0, sx=1.4, sy=0.70)
    # Main Lobby troffers + bright rear-passage & cross-corridor troffers (eliminates ALL dark doorway voids!)
    for i, lu in enumerate((-12.0, -3.5, 3.5, 12.0)):
        for j, lv in enumerate((6.5, 10.8)):
            _troffer(b_arch, coll, f"L_F1_Lobby_{i}_{j}", lu, lv, Z_CEIL_F1, energy=220.0, sx=1.4, sy=0.70)
    for k, (lu, lv) in enumerate(((-8.2, 4.2), (8.2, 4.2), (-24.5, 0.2), (-15.5, 0.2), (15.5, 0.2), (24.5, 0.2))):
        _troffer(b_arch, coll, f"L_F1_CorPass_{k}", lu, lv, Z_CEIL_F1, energy=260.0, sx=1.4, sy=0.70)


def _furnish_grand_lounge_rec_kitchen_laundry(b_furn, b_arch, coll):
    """Grand Piano Lounge, SW Rec Room & Community Kitchenette, SE Laundry & South Service Core."""
    # 1. GRAND PIANO FORMAL LOUNGE (Central Core u: -9.1..9.1, v: -12.8..3.4)
    b_furn.box(-6.2, 6.2, -9.8, 0.8, Z_MAIN + 0.008, Z_MAIN + 0.022, "CarpetCream")
    add_grand_piano(b_furn, -2.6, -4.6, Z_MAIN + 0.022, yaw_deg=-25.0)
    add_plush_sofa(b_furn, 3.6, -2.0, Z_MAIN + 0.022, yaw_deg=180.0, length=2.40, fab_mat="FabNavy", pillow_mat="FabGold")
    add_plush_sofa(b_furn, 3.6, -7.2, Z_MAIN + 0.022, yaw_deg=0.0, length=2.40, fab_mat="FabBurgundy", pillow_mat="FabCream")
    add_armchair(b_furn, 6.6, -4.6, Z_MAIN + 0.022, yaw_deg=90.0, fab_mat="FabNavy")
    # Grounded walnut coffee table w/ 4 tapered legs + hardcover books!
    b_furn.box(2.5, 4.7, -5.1, -4.1, Z_MAIN + 0.40, Z_MAIN + 0.45, "Walnut")
    for lx in (2.66, 4.54):
        for ly in (-4.96, -4.24):
            b_furn.cyl(lx, ly, Z_MAIN + 0.022, Z_MAIN + 0.40, 0.026, "Walnut", segs=8)
    b_furn.box(3.15, 3.65, -4.78, -4.42, Z_MAIN + 0.458, Z_MAIN + 0.495, "FabNavy")
    b_furn.box(3.75, 4.20, -4.74, -4.40, Z_MAIN + 0.458, Z_MAIN + 0.490, "FabGold")
    # Walnut credenza & exact 16:9 framed Shreve Heritage Art (2.40 m x 1.35 m -> ZERO stretching!)
    b_furn.box(-3.2, 3.2, -12.95, -12.35, Z_MAIN, Z_MAIN + 0.78, "Walnut")
    b_furn.box(-3.25, 3.25, -12.96, -12.32, Z_MAIN + 0.78, Z_MAIN + 0.83, "Quartz")
    b_furn.box(-1.26, 1.26, -12.99, -12.95, Z_MAIN + 0.98, Z_MAIN + 2.41, "Maple")
    b_furn.sign_quad((1.20, -12.935, Z_MAIN + 1.02), (-1.20, -12.935, Z_MAIN + 1.02),
                     (-1.20, -12.935, Z_MAIN + 2.37), (1.20, -12.935, Z_MAIN + 2.37), "TexHeritageArt")
    add_potted_plant(b_furn, -7.4, -11.5, Z_MAIN, scale=1.2, seed=11)
    add_potted_plant(b_furn, 7.4, -11.5, Z_MAIN, scale=1.2, seed=13)
    for i, lu in enumerate((-4.5, 4.5)):
        for j, lv in enumerate((-9.2, -1.8)):
            _troffer(b_arch, coll, f"L_F1_Piano_{i}_{j}", lu, lv, Z_CEIL_F1, energy=240.0, sx=1.5, sy=0.75)

    # 2. SW WING — STUDENT RECREATION ROOM (u: -30.6..-20.0, v: -17.3..-2.86)
    add_billiards_table(b_furn, -25.4, -7.0, Z_MAIN, yaw_deg=0.0)
    # Suspended 3-shade walnut & brass billiards pendant lamp directly above pool table!
    b_furn.box(-26.4, -24.4, -7.04, -6.96, Z_MAIN + 2.25, Z_MAIN + 2.31, "Brass")
    for px in (-26.1, -25.4, -24.7):
        b_furn.cyl(px, -7.0, Z_MAIN + 2.31, Z_CEIL_LOW - 0.02, 0.012, "Brass", segs=6)
        b_furn.cyl(px, -7.0, Z_MAIN + 2.02, Z_MAIN + 2.24, 0.19, "FabBurgundy", segs=12, r_top=0.07)
        b_furn.cyl(px, -7.0, Z_MAIN + 2.00, Z_MAIN + 2.02, 0.14, "LightDiff", segs=10)
    # Wall-mounted walnut billiard cue rack w/ 4 cues on North wall (-27.8..-26.6)
    b_furn.box(-28.2, -27.2, -2.92, -2.87, Z_MAIN + 0.90, Z_MAIN + 2.15, "Walnut")
    for k in range(4):
        b_furn.cyl(-28.05 + k * 0.22, -2.96, Z_MAIN + 0.92, Z_MAIN + 2.12, 0.012, "Maple", segs=6, r_top=0.008)
    add_ping_pong_table(b_furn, -25.4, -13.2, Z_MAIN, yaw_deg=0.0)
    # Cohesive lounge seating corner (2 sofas + walnut coffee table)
    add_plush_sofa(b_furn, -21.2, -5.8, Z_MAIN, yaw_deg=90.0, length=2.20, fab_mat="FabCharcoal", pillow_mat="FabGold")
    add_armchair(b_furn, -21.4, -8.2, Z_MAIN, yaw_deg=45.0, fab_mat="FabNavy", pillow_mat="FabGold")
    b_furn.box(-22.55, -21.95, -6.5, -5.1, Z_MAIN + 0.40, Z_MAIN + 0.45, "Walnut")
    for lx in (-22.45, -22.05):
        for ly in (-6.4, -5.2):
            b_furn.cyl(lx, ly, Z_MAIN, Z_MAIN + 0.40, 0.022, "Walnut", segs=8)
    # Wall TV in Rec Room: Exact 16:9 Purdue Athletics Live Broadcast (2.40 m x 1.35 m -> ZERO stretching!)
    b_furn.box(-30.50, -30.44, -8.26, -5.74, Z_MAIN + 1.10, Z_MAIN + 2.53, "SteelDark")
    b_furn.sign_quad((-30.42, -8.20, Z_MAIN + 1.14), (-30.42, -5.80, Z_MAIN + 1.14),
                     (-30.42, -5.80, Z_MAIN + 2.49), (-30.42, -8.20, Z_MAIN + 2.49), "TexRecTV")
    for j, lv in enumerate((-13.4, -9.8, -5.8)):
        _troffer(b_arch, coll, f"L_F1_Rec_{j}", -25.4, lv, Z_CEIL_LOW, energy=360.0, sx=1.6, sy=0.80)

    # 3. SW WING — STUDENT COMMUNITY KITCHENETTE (u: -19.7..-9.7, v: -17.3..-2.86)
    b_furn.box(-18.58, -12.84, -3.48, -2.90, Z_MAIN, Z_MAIN + 0.10, "SteelDark")
    b_furn.box(-11.86, -10.42, -3.48, -2.90, Z_MAIN, Z_MAIN + 0.10, "SteelDark")
    b_furn.box(-18.6, -12.82, -3.55, -2.88, Z_MAIN + 0.10, Z_MAIN + 0.84, "OakLight")
    b_furn.box(-11.88, -10.4, -3.55, -2.88, Z_MAIN + 0.10, Z_MAIN + 0.84, "OakLight")
    for ci in range(7):
        cu = -18.2 + ci * 0.78
        b_furn.box(cu - 0.34, cu + 0.34, -3.565, -3.552, Z_MAIN + 0.13, Z_MAIN + 0.81, "Maple")
        b_furn.box(cu - 0.015, cu + 0.015, -3.595, -3.568, Z_MAIN + 0.56, Z_MAIN + 0.74, "Chrome")
    b_furn.box(-18.6, -10.4, -2.92, -2.87, Z_MAIN + 0.90, Z_MAIN + 1.48, "TileWall")      # Subway tile backsplash!
    b_furn.box(-18.6, -15.4, -3.60, -2.88, Z_MAIN + 0.84, Z_MAIN + 0.90, "Quartz")
    b_furn.box(-14.2, -12.82, -3.60, -2.88, Z_MAIN + 0.84, Z_MAIN + 0.90, "Quartz")
    b_furn.box(-11.88, -10.4, -3.60, -2.88, Z_MAIN + 0.84, Z_MAIN + 0.90, "Quartz")
    b_furn.box(-15.4, -14.2, -3.60, -3.44, Z_MAIN + 0.84, Z_MAIN + 0.90, "Quartz")
    b_furn.box(-15.4, -14.2, -2.98, -2.88, Z_MAIN + 0.84, Z_MAIN + 0.90, "Quartz")
    # 3D recessed stainless sink + curved chrome gooseneck faucet
    b_furn.box(-15.4, -14.2, -3.44, -2.98, Z_MAIN + 0.68, Z_MAIN + 0.71, "Stainless")
    b_furn.cyl(-14.8, -2.93, Z_MAIN + 0.90, Z_MAIN + 1.22, 0.016, "Chrome", segs=8)
    b_furn.box(-14.82, -14.78, -3.12, -2.93, Z_MAIN + 1.21, Z_MAIN + 1.24, "Chrome")
    # Articulated upper cabinets w/ framed doors & chrome pulls + stainless range hood
    b_furn.box(-18.6, -15.6, -3.26, -2.88, Z_MAIN + 1.48, Z_MAIN + 2.25, "OakLight")
    for ui_c in range(4):
        uc = -18.22 + ui_c * 0.74
        b_furn.box(uc - 0.33, uc + 0.33, -3.278, -3.262, Z_MAIN + 1.51, Z_MAIN + 2.22, "Maple")
        b_furn.box(uc + 0.24, uc + 0.27, -3.305, -3.280, Z_MAIN + 1.56, Z_MAIN + 1.72, "Chrome")
    b_furn.box(-13.8, -12.85, -3.26, -2.88, Z_MAIN + 1.48, Z_MAIN + 2.25, "OakLight")
    b_furn.box(-11.85, -10.4, -3.26, -2.88, Z_MAIN + 1.48, Z_MAIN + 2.25, "OakLight")
    b_furn.box(-12.82, -11.88, -3.45, -2.88, Z_MAIN + 1.62, Z_MAIN + 1.88, "Stainless")
    # Detailed French-door stainless fridge (split doors, freezer drawer, handles, ice/water dispenser!)
    b_furn.box(-19.52, -18.64, -3.64, -2.88, Z_MAIN, Z_MAIN + 1.98, "Stainless")
    b_furn.box(-19.52, -18.64, -3.66, -3.642, Z_MAIN + 0.66, Z_MAIN + 0.68, "SteelDark")   # Freezer seam
    b_furn.box(-19.09, -19.07, -3.66, -3.642, Z_MAIN + 0.68, Z_MAIN + 1.96, "SteelDark")   # French door split
    b_furn.box(-19.40, -19.22, -3.665, -3.642, Z_MAIN + 1.18, Z_MAIN + 1.52, "GlassDark")  # Water/ice dispenser
    for hx in (-19.14, -19.02):
        b_furn.box(hx - 0.012, hx + 0.012, -3.70, -3.665, Z_MAIN + 1.05, Z_MAIN + 1.66, "Chrome")
    b_furn.box(-19.34, -18.82, -3.70, -3.665, Z_MAIN + 0.56, Z_MAIN + 0.59, "Chrome")      # Freezer pull
    # Commercial Range/Oven w/ 4 dark burners, backguard knobs, smoked oven window & chrome bar handle!
    b_furn.box(-12.80, -11.90, -3.62, -2.88, Z_MAIN, Z_MAIN + 0.90, "Stainless")
    b_furn.box(-12.80, -11.90, -2.99, -2.93, Z_MAIN + 0.90, Z_MAIN + 1.14, "SteelDark")    # Backguard clear of backsplash!
    for bx in (-12.60, -12.10):
        for by in (-3.44, -3.12):
            b_furn.cyl(bx, by, Z_MAIN + 0.902, Z_MAIN + 0.922, 0.11, "SteelDark", segs=10) # 4 burners
    b_furn.box(-12.68, -12.02, -3.64, -3.622, Z_MAIN + 0.28, Z_MAIN + 0.68, "GlassDark")   # Oven window
    b_furn.box(-12.70, -12.00, -3.68, -3.645, Z_MAIN + 0.75, Z_MAIN + 0.78, "Chrome")      # Oven handle
    # Detailed Countertop Microwave (smoked glass door, keypad panel & chrome handle!)
    b_furn.box(-17.85, -17.10, -3.35, -2.94, Z_MAIN + 0.91, Z_MAIN + 1.25, "Stainless")
    b_furn.box(-17.80, -17.32, -3.37, -3.352, Z_MAIN + 0.96, Z_MAIN + 1.20, "GlassDark")
    b_furn.box(-17.28, -17.14, -3.37, -3.352, Z_MAIN + 0.96, Z_MAIN + 1.20, "SteelDark")
    b_furn.box(-17.34, -17.31, -3.39, -3.372, Z_MAIN + 0.98, Z_MAIN + 1.18, "Chrome")
    # Community kitchen dining tables (2 tables w/ chairs)
    add_study_table(b_furn, -14.6, -9.2, Z_MAIN, lu=2.00, lv=1.00, yaw_deg=0.0, chairs=4, chair_mat="FabGold")
    add_study_table(b_furn, -14.6, -13.8, Z_MAIN, lu=2.00, lv=1.00, yaw_deg=0.0, chairs=4, chair_mat="FabNavy")
    for j, lv in enumerate((-13.4, -9.6, -5.6)):
        _troffer(b_arch, coll, f"L_F1_Kitch_{j}", -14.8, lv, Z_CEIL_LOW, energy=360.0, sx=1.6, sy=0.80)

    # 4. SE WING — CENTRAL LAUNDRY ROOM (16 circular-porthole washers/dryers + BoilerExpress kiosk + hollow baskets!)
    for i in range(8):
        vu = 10.6 + i * 1.28
        add_washer_dryer(b_furn, vu, -3.45, Z_MAIN, yaw_deg=0.0)
        add_washer_dryer(b_furn, vu, -15.85, Z_MAIN, yaw_deg=180.0)
    # 2 central folding counters
    for fu in (13.0, 17.8):
        b_furn.box(fu - 1.4, fu + 1.4, -10.2, -9.1, Z_MAIN + 0.80, Z_MAIN + 0.85, "Quartz")
        for lx in (fu - 1.25, fu + 1.25):
            for ly in (-10.05, -9.25):
                b_furn.cyl(lx, ly, Z_MAIN, Z_MAIN + 0.80, 0.025, "SteelDark", segs=8)
    # Exact 2:1 aspect-ratio Laundry Sign (2.40 m x 1.20 m -> ZERO clipping/stretching!) + BoilerExpress Kiosk!
    b_furn.box(9.62, 9.66, -7.64, -5.16, Z_MAIN + 1.15, Z_MAIN + 2.43, "SteelDark")
    b_furn.sign_quad((9.675, -7.60, Z_MAIN + 1.19), (9.675, -5.20, Z_MAIN + 1.19),
                     (9.675, -5.20, Z_MAIN + 2.39), (9.675, -7.60, Z_MAIN + 2.39), "TexLaundrySign")
    # Wall-mounted Purdue BoilerExpress Card Reader Kiosk beside sign
    b_furn.box(9.62, 9.84, -4.60, -4.05, Z_MAIN + 1.18, Z_MAIN + 1.82, "SteelDark")
    b_furn.box(9.842, 9.865, -4.52, -4.13, Z_MAIN + 1.44, Z_MAIN + 1.72, "TexITScreen")
    b_furn.box(9.842, 9.875, -4.44, -4.22, Z_MAIN + 1.26, Z_MAIN + 1.38, "AlumSilver")
    # Hollow 4-wall vented laundry baskets w/ folded clothes + realistic HE detergent jugs on folding counters!
    add_laundry_basket(b_furn, 12.3, -9.65, Z_MAIN + 0.858, mat="FabNavy", clothes_mat="FabCream")
    add_detergent_jug(b_furn, 13.5, -9.65, Z_MAIN + 0.858, mat="FabGold")
    add_laundry_basket(b_furn, 17.6, -9.65, Z_MAIN + 0.858, mat="FabBurgundy", clothes_mat="FabBlueLight")
    add_detergent_jug(b_furn, 18.6, -9.65, Z_MAIN + 0.858, mat="FabNavy")
    # SE Study / Vending Alcove (u: 21.7..30.6, v: -16.4..-2.8)
    add_plush_sofa(b_furn, 26.2, -6.2, Z_MAIN, yaw_deg=0.0, length=2.20, fab_mat="FabNavy")
    add_study_table(b_furn, 26.2, -12.0, Z_MAIN, lu=2.0, lv=1.0, yaw_deg=0.0, chairs=4, chair_mat="FabCharcoal")
    # Vending bank along west partition
    for vv in (-5.0, -6.2, -7.4):
        b_furn.box(21.62, 22.38, vv - 0.48, vv + 0.48, Z_MAIN, Z_MAIN + 1.88, "SteelDark")
        b_furn.box(22.38, 22.41, vv - 0.36, vv + 0.36, Z_MAIN + 0.72, Z_MAIN + 1.68, "LightDiff")
    for lu in (15.4, 26.2):
        for j, lv in enumerate((-13.0, -6.4)):
            _troffer(b_arch, coll, f"L_F1_SE_{int(lu)}_{j}", lu, lv, Z_CEIL_LOW, energy=230.0, sx=1.5, sy=0.75)

    # 5. SOUTH SERVICE / FREIGHT VESTIBULE & MECHANICAL CORE (u: -9.1..9.1, v: -23.6..-13.2)
    # Fully populated so 1F cutaway shows zero empty voids!
    for su in (-7.2, -4.4, 4.4, 7.2):
        b_furn.box(su - 0.45, su + 0.45, -22.2, -15.2, Z_MAIN, Z_MAIN + 2.05, "SteelDark")
        for sz in (0.45, 1.05, 1.65):
            b_furn.box(su - 0.48, su + 0.48, -22.25, -15.15, Z_MAIN + sz, Z_MAIN + sz + 0.04, "AlumSilver")
    b_furn.box(-2.4, 2.4, -18.8, -17.6, Z_MAIN + 0.80, Z_MAIN + 0.86, "Maple")  # Freight packing bench
    _troffer(b_arch, coll, "L_F1_Freight_W", -3.0, -18.5, Z_CEIL_F1, energy=180.0, sx=1.4, sy=0.7)
    _troffer(b_arch, coll, "L_F1_Freight_E", 3.0, -18.5, Z_CEIL_F1, energy=180.0, sx=1.4, sy=0.7)


def build_interior_f1(coll, mats):
    b_arch = BMBuilder("SHRV_Int_F1_Architecture", mats)
    b_furn = BMBuilder("SHRV_Int_F1_Furniture", mats)
    _build_f1_slabs_and_partitions(b_arch)
    _furnish_ursc_f1(b_furn, b_arch, coll)
    _furnish_main_lobby_and_porticos(b_furn, b_arch, coll)
    _furnish_grand_lounge_rec_kitchen_laundry(b_furn, b_arch, coll)
    return [b_arch.finalize(coll), b_furn.finalize(coll)]
