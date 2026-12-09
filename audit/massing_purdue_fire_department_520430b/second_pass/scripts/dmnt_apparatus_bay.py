"""Apparatus Bay interior (Engine 11, Truck 11, Medic 11, Turnout Lockers, Plymovent) & West Decon/Workshop."""
from dmnt_common import (
    GAP,
    U_W_EXT, U_W_REAR, U_BAY_W, U_BAY_E, U_EN_W,
    V_BAY_S, V_WEST_S, V_WEST_N, V_BAY_N,
    Z_HALL_CEIL, Z_WEST_CEIL,
    BAY_CENTERS,
    MeshBuilder, add_wall_u, add_wall_v, add_invisible_area_light, add_ceiling_troffer,
)


def _add_wheel_pair(mb, cu, cv, half_track, radius, width, mats):
    """Left & right rubber tires + gleaming chrome wheel hubs strictly separated from wheel wells."""
    cz = radius + 0.025
    for sign in (-1, 1):
        u_in = cu + sign * (half_track - width)
        u_out = cu + sign * half_track
        ua, ub = min(u_in, u_out), max(u_in, u_out)
        mb.add_cyl_u(ua, ub, cv, cz, radius, mats["tire_rubber"], segs=18)
        # Outer chrome rim cap offset by GAP
        if sign < 0:
            mb.add_cyl_u(ua - 0.025, ua - GAP, cv, cz, radius * 0.56, mats["chrome"], segs=14)
        else:
            mb.add_cyl_u(ub + GAP, ub + 0.025, cv, cz, radius * 0.56, mats["chrome"], segs=14)


def _build_engine_11(mb, cu, mats):
    """Bay 1 Hero: ENGINE 11 (Unit 256) red/black-top American LaFrance pumper matching 2013 PUFD photo."""
    # Parked facing South: front bumper at V=-9.95, rear tailboard at V=-1.15 (length 8.80 m, width 2.42 m)
    hw = 1.21
    # 1. Extended diamond-plate front bumper + brass bell + chrome siren + red tow hooks
    mb.add_box(cu - hw, cu + hw, -9.95, -9.45, 0.44, 0.72, mats["diamond_plate"])
    mb.add_cyl_z(cu - 0.52, -9.70, 0.725, 0.94, 0.095, mats["brass"], segs=12, r_top=0.055)
    mb.add_cyl_v(cu + 0.52, -9.94, -9.56, 0.84, 0.085, mats["chrome"], segs=12)
    mb.add_box(cu - 0.88, cu - 0.78, -10.04, -9.955, 0.50, 0.62, mats["fire_red"])
    mb.add_box(cu + 0.78, cu + 0.88, -10.04, -9.955, 0.50, 0.62, mats["fire_red"])

    # 2. Custom Forward Cab (V = -9.44..-6.82): wheel-arch skirt clear of front tires (Z >= 1.01) + upper cab!
    mb.add_box(cu - hw, cu + hw, -9.44, -8.88, 0.74, 1.00, mats["fire_red"])  # front fender ahead of front wheel
    mb.add_box(cu - hw, cu + hw, -7.82, -6.82, 0.74, 1.00, mats["fire_red"])  # rear cab skirt behind front wheel
    mb.add_box(cu - hw, cu + hw, -9.44, -6.82, 1.005, 1.56, mats["fire_red"])
    # Cab A/B/C pillars framing split windshield + wipers + dark glazing (zero flat black slab!)
    mb.add_box(cu - hw, cu + hw, -9.32, -6.82, 1.565, 2.38, mats["app_black"])
    # Painted red A-pillars + vertical center split-windshield mullion + chrome windshield wipers!
    mb.add_box(cu - hw, cu - hw + 0.14, -9.40, -9.325, 1.565, 2.38, mats["fire_red"])
    mb.add_box(cu + hw - 0.14, cu + hw, -9.40, -9.325, 1.565, 2.38, mats["fire_red"])
    mb.add_box(cu - 0.04, cu + 0.04, -9.40, -9.325, 1.565, 2.38, mats["app_black"])
    mb.add_box(cu - 0.65, cu - 0.25, -9.42, -9.39, 1.62, 1.65, mats["chrome"])
    mb.add_box(cu + 0.25, cu + 0.65, -9.42, -9.39, 1.62, 1.65, mats["chrome"])
    # Black roof cap (signature PUFD Engine 11 detail from pufd_engine11_ladder_bay_2013.jpg!)
    mb.add_box(cu - hw + 0.02, cu + hw - 0.02, -9.40, -6.82, 2.385, 2.66, mats["app_black"])
    # Chrome slatted front radiator grille + twin chrome bezel quad headlights!
    mb.add_box(cu - 0.54, cu + 0.54, -9.475, -9.445, 0.88, 1.44, mats["chrome"])
    for k in range(5):
        gz = 0.94 + k * 0.10
        mb.add_box(cu - 0.48, cu + 0.48, -9.49, -9.478, gz, gz + 0.04, mats["app_black"])
    for sx in (-1, 1):
        hx = cu + sx * 0.88
        mb.add_box(hx - 0.22, hx + 0.22, -9.465, -9.445, 0.94, 1.18, mats["chrome"])
        mb.add_box(hx - 0.18, hx - 0.03, -9.48, -9.468, 0.98, 1.13, mats["headlight"])
        mb.add_box(hx + 0.03, hx + 0.18, -9.48, -9.468, 0.98, 1.13, mats["headlight"])
        mb.add_box(hx - 0.18, hx + 0.18, -9.48, -9.468, 1.21, 1.30, mats["plymo_yel"])  # amber turn signal
        # Side mirrors
        mb.add_box(cu + sx * (hw + 0.06), cu + sx * (hw + 0.14), -9.28, -9.16, 1.66, 2.08, mats["chrome"])
    # Red & white LED roof emergency lightbar
    mb.add_box(cu - 0.96, cu - 0.34, -9.16, -8.88, 2.665, 2.84, mats["lightbar_red"])
    mb.add_box(cu - 0.33, cu + 0.33, -9.16, -8.88, 2.665, 2.84, mats["lightbar_wht"])
    mb.add_box(cu + 0.34, cu + 0.96, -9.16, -8.88, 2.665, 2.84, mats["lightbar_red"])
    # Crisp Engine 11 Unit 256 door graphics on BOTH sides of cab!
    mb.add_quad_uv((cu - hw - 0.006, -6.95, 1.02), (cu - hw - 0.006, -9.25, 1.02),
                   (cu - hw - 0.006, -9.25, 1.54), (cu - hw - 0.006, -6.95, 1.54), mats["tex_engine11"])
    mb.add_quad_uv((cu + hw + 0.006, -9.25, 1.02), (cu + hw + 0.006, -6.95, 1.02),
                   (cu + hw + 0.006, -6.95, 1.54), (cu + hw + 0.006, -9.25, 1.54), mats["tex_engine11"])

    # 3. Midship Pump House (V = -6.80..-5.42) w/ packed RGBA Pump Control Panel + top deluge deck gun!
    mb.add_box(cu - hw + 0.02, cu + hw - 0.02, -6.80, -5.42, 0.74, 2.52, mats["stainless"])
    mb.add_quad_uv((cu - hw + 0.012, -5.50, 1.10), (cu - hw + 0.012, -6.72, 1.10),
                   (cu - hw + 0.012, -6.72, 2.15), (cu - hw + 0.012, -5.50, 2.15), mats["tex_pump"])
    mb.add_quad_uv((cu + hw - 0.012, -6.72, 1.10), (cu + hw - 0.012, -5.50, 1.10),
                   (cu + hw - 0.012, -5.50, 2.15), (cu + hw - 0.012, -6.72, 2.15), mats["tex_pump"])
    # Deluge deck gun monitor atop pump house (vertical riser strictly below horizontal nozzle barrel!)
    mb.add_cyl_z(cu, -6.10, 2.525, 2.805, 0.075, mats["chrome"], segs=10)
    mb.add_cyl_v(cu, -6.52, -5.85, 2.88, 0.065, mats["brass"], segs=10)

    # 4. Rear Pumper Apparatus Body (V = -5.40..-1.40) w/ true open rear wheel well + silver roll-up doors!
    mb.add_box(cu - hw, cu + hw, -5.40, -3.64, 0.74, 1.00, mats["fire_red"])  # ahead of rear wheel
    mb.add_box(cu - hw, cu + hw, -2.56, -1.40, 0.74, 1.00, mats["fire_red"])  # behind rear wheel
    mb.add_box(cu - hw, cu + hw, -5.40, -1.40, 1.005, 2.54, mats["fire_red"])
    # Roll-up brushed-silver equipment compartment doors strictly clear of rear wheel arch (Z >= 1.04)
    for v_a, v_b in [(-5.25, -4.10), (-3.95, -2.85), (-2.70, -1.58)]:
        mb.add_box(cu - hw - 0.02, cu - hw - GAP, v_a, v_b, 1.04, 2.28, mats["stainless"])
        mb.add_box(cu + hw + GAP, cu + hw + 0.02, v_a, v_b, 1.04, 2.28, mats["stainless"])
    # Rear hose bed stacked with folded yellow & red 5" supply hoses on top
    for i in range(4):
        hu0 = cu - 0.85 + i * 0.44
        m_h = mats["plymo_yel"] if i % 2 == 0 else mats["fire_red"]
        mb.add_box(hu0, hu0 + 0.36, -5.20, -1.52, 2.545, 2.74, m_h)
    # Rear diamond-plate tailboard step, silver rear compartment door, NFPA yellow chevron & taillights!
    mb.add_box(cu - hw, cu + hw, -1.39, -1.05, 0.48, 0.62, mats["diamond_plate"])
    mb.add_box(cu - 0.72, cu + 0.72, -1.395, -1.36, 0.95, 2.15, mats["stainless"])
    for sx in (-1, 1):
        mb.add_box(cu + sx * 0.96 - 0.12, cu + sx * 0.96 + 0.12, -1.395, -1.36, 0.85, 1.25, mats["lightbar_red"])
        mb.add_box(cu + sx * 0.96 - 0.12, cu + sx * 0.96 + 0.12, -1.395, -1.36, 1.32, 1.50, mats["plymo_yel"])
    mb.add_cyl_z(cu - hw + 0.14, -1.34, 0.88, 2.38, 0.022, mats["chrome"], segs=8)
    mb.add_cyl_z(cu + hw - 0.14, -1.34, 0.88, 2.38, 0.022, mats["chrome"], segs=8)

    # 5. Chassis underbody & 2 heavy axles (4 large rubber tires w/ chrome hubs strictly clear of body!)
    mb.add_box(cu - 0.55, cu + 0.55, -9.20, -1.55, 0.42, 0.73, mats["steel_dark"])
    _add_wheel_pair(mb, cu, -8.35, hw - 0.02, 0.48, 0.30, mats)
    _add_wheel_pair(mb, cu, -3.10, hw - 0.02, 0.48, 0.38, mats)


def _build_truck_11(mb, cu, mats):
    """Bay 2 Hero: TRUCK 11 ('PURDUE FIRE' white-over-red 100-ft Aerial Ladder matching 2013 PUFD photo!)."""
    # Parked facing South: V = -9.95..+0.65 (10.60 m long, full 3D white lattice aerial boom!)
    hw = 1.22
    # 1. Extended front bumper & white-over-red cab w/ true open front wheel arch!
    mb.add_box(cu - hw, cu + hw, -9.95, -9.45, 0.44, 0.72, mats["diamond_plate"])
    mb.add_box(cu - hw, cu + hw, -9.44, -8.88, 0.74, 1.00, mats["fire_red"])
    mb.add_box(cu - hw, cu + hw, -7.82, -6.70, 0.74, 1.00, mats["fire_red"])
    mb.add_box(cu - hw, cu + hw, -9.44, -6.70, 1.005, 1.46, mats["fire_red"])
    mb.add_box(cu - hw, cu + hw, -9.44, -6.70, 1.465, 1.58, mats["gold_fabric"])
    mb.add_box(cu - hw, cu + hw, -9.32, -6.70, 1.585, 2.32, mats["app_black"])
    # White A-pillars + vertical split-windshield divider + chrome wipers (matches pufd_engine11_ladder_bay_2013.jpg!)
    mb.add_box(cu - hw, cu - hw + 0.14, -9.40, -9.325, 1.585, 2.32, mats["app_white"])
    mb.add_box(cu + hw - 0.14, cu + hw, -9.40, -9.325, 1.585, 2.32, mats["app_white"])
    mb.add_box(cu - 0.04, cu + 0.04, -9.40, -9.325, 1.585, 2.32, mats["app_white"])
    mb.add_box(cu - 0.65, cu - 0.22, -9.42, -9.39, 1.64, 1.67, mats["chrome"])
    mb.add_box(cu + 0.22, cu + 0.65, -9.42, -9.39, 1.64, 1.67, mats["chrome"])
    mb.add_box(cu - hw + 0.02, cu + hw - 0.02, -9.40, -6.70, 2.325, 2.60, mats["app_white"])
    # Slatted chrome grille + twin chrome bezel quad headlights + amber signals!
    mb.add_box(cu - 0.56, cu + 0.56, -9.475, -9.445, 0.88, 1.42, mats["chrome"])
    for k in range(5):
        gz = 0.94 + k * 0.095
        mb.add_box(cu - 0.50, cu + 0.50, -9.49, -9.478, gz, gz + 0.036, mats["app_black"])
    for sx in (-1, 1):
        hx = cu + sx * 0.88
        mb.add_box(hx - 0.22, hx + 0.22, -9.465, -9.445, 0.90, 1.14, mats["chrome"])
        mb.add_box(hx - 0.18, hx - 0.03, -9.48, -9.468, 0.94, 1.10, mats["headlight"])
        mb.add_box(hx + 0.03, hx + 0.18, -9.48, -9.468, 0.94, 1.10, mats["headlight"])
        mb.add_box(hx - 0.18, hx + 0.18, -9.48, -9.468, 1.18, 1.28, mats["plymo_yel"])
    # Roof emergency lightbar
    mb.add_box(cu - 0.94, cu - 0.32, -9.22, -8.94, 2.605, 2.76, mats["lightbar_red"])
    mb.add_box(cu - 0.31, cu + 0.31, -9.22, -8.94, 2.605, 2.76, mats["lightbar_wht"])
    mb.add_box(cu + 0.32, cu + 0.94, -9.22, -8.94, 2.605, 2.76, mats["lightbar_red"])
    # Crisp Truck 11 white-over-red door graphics on both sides
    mb.add_quad_uv((cu - hw - 0.006, -6.82, 1.02), (cu - hw - 0.006, -9.28, 1.02),
                   (cu - hw - 0.006, -9.28, 1.56), (cu - hw - 0.006, -6.82, 1.56), mats["tex_truck11"])
    mb.add_quad_uv((cu + hw + 0.006, -9.28, 1.02), (cu + hw + 0.006, -6.82, 1.02),
                   (cu + hw + 0.006, -6.82, 1.56), (cu + hw + 0.006, -9.28, 1.56), mats["tex_truck11"])

    # 2. Long Aerial Equipment Body (V = -6.68..+0.55) w/ true open tandem rear wheel well!
    mb.add_box(cu - hw, cu + hw, -6.68, -3.50, 0.74, 1.00, mats["fire_red"])  # ahead of tandem wheels
    mb.add_box(cu - hw, cu + hw, -1.10, 0.55, 0.74, 1.00, mats["fire_red"])   # behind tandem wheels
    mb.add_box(cu - hw, cu + hw, -6.68, 0.55, 1.005, 2.36, mats["fire_red"])
    for v_a, v_b in [(-6.50, -5.20), (-5.05, -3.75), (-3.60, -2.30), (-2.15, -0.85)]:
        mb.add_box(cu - hw - 0.02, cu - hw - GAP, v_a, v_b, 1.04, 2.18, mats["stainless"])
        mb.add_box(cu + hw + GAP, cu + hw + 0.02, v_a, v_b, 1.04, 2.18, mats["stainless"])
    # Yellow stabilizer outrigger beams & jacks + detailed rear roll-up ladder-bay door, taillights & chevron!
    mb.add_box(cu - hw - 0.06, cu - hw - GAP, -0.60, 0.25, 0.50, 1.15, mats["plymo_yel"])
    mb.add_box(cu + hw + GAP, cu + hw + 0.06, -0.60, 0.25, 0.50, 1.15, mats["plymo_yel"])
    mb.add_box(cu - 0.68, cu + 0.68, 0.555, 0.585, 0.92, 2.18, mats["stainless"])
    for sx in (-1, 1):
        mb.add_box(cu + sx * 0.96 - 0.12, cu + sx * 0.96 + 0.12, 0.555, 0.585, 0.82, 1.22, mats["lightbar_red"])
        mb.add_box(cu + sx * 0.96 - 0.12, cu + sx * 0.96 + 0.12, 0.555, 0.585, 1.28, 1.48, mats["plymo_yel"])
        mb.add_box(cu + sx * 0.96 - 0.12, cu + sx * 0.96 + 0.12, 0.555, 0.585, 1.98, 2.18, mats["lightbar_wht"])
    mb.add_box(cu - hw, cu + hw, 0.555, 0.85, 0.48, 0.62, mats["diamond_plate"])
    # Rear Aerial Turntable Pedestal (V = -0.75..+0.45)
    mb.add_cyl_z(cu, -0.15, 2.365, 2.74, 0.68, mats["app_white"], segs=16)

    # 3. Full 3D White-Painted Steel Lattice 100-ft Aerial Ladder Boom (Z = 2.76..3.32, V = -8.75..+0.40!)
    lw = 0.44
    z_bot, z_top = 2.78, 3.30
    # Lower & upper main ladder chords (left & right)
    for sx in (-1, 1):
        ru = cu + sx * lw
        mb.add_box(ru - 0.04, ru + 0.04, -8.75, 0.40, z_bot, z_bot + 0.08, mats["app_white"])
        mb.add_box(ru - 0.04, ru + 0.04, -8.75, 0.40, z_top - 0.07, z_top, mats["app_white"])
        # Vertical truss stanchions every 0.65 m along boom
        for k in range(14):
            tv = -8.60 + k * 0.68
            mb.add_box(ru - 0.025, ru + 0.025, tv - 0.025, tv + 0.025, z_bot + 0.085, z_top - 0.075, mats["app_white"])
    # 18 tubular aluminum ladder rungs across the lower deck
    for k in range(18):
        rv = -8.55 + k * 0.50
        mb.add_cyl_u(cu - lw + 0.045, cu + lw - 0.045, rv, z_bot + 0.04, 0.018, mats["chrome"], segs=8)
    # Tip aerial waterway monitor nozzle at South tip of ladder
    mb.add_cyl_v(cu, -9.02, -8.76, z_bot + 0.14, 0.055, mats["brass"], segs=10)

    # 4. Chassis & Tandem Rear Axles (3 axles = 6 wheel positions!)
    mb.add_box(cu - 0.56, cu + 0.56, -9.20, 0.35, 0.42, 0.73, mats["steel_dark"])
    _add_wheel_pair(mb, cu, -8.35, hw - 0.02, 0.48, 0.30, mats)
    _add_wheel_pair(mb, cu, -2.95, hw - 0.02, 0.48, 0.38, mats)
    _add_wheel_pair(mb, cu, -1.65, hw - 0.02, 0.48, 0.38, mats)


def _build_medic_11(mb, cu, mats):
    """Bay 3 Hero: MEDIC 11 Purdue Fire EMS Type I ALS Ambulance."""
    # Parked facing South: V = -9.45..-2.35 (7.10 m long, crisp white w/ Purdue crimson & gold EMS livery!)
    hw_cab = 1.04
    hw_box = 1.18
    # 1. Type I Forward Cab (V = -9.45..-7.02) w/ open front wheel well (Z >= 0.88)!
    mb.add_box(cu - hw_cab, cu + hw_cab, -9.45, -9.15, 0.40, 0.62, mats["chrome"])
    mb.add_box(cu - hw_cab, cu + hw_cab, -9.14, -8.90, 0.64, 0.87, mats["app_white"])
    mb.add_box(cu - hw_cab, cu + hw_cab, -8.00, -7.02, 0.64, 0.87, mats["app_white"])
    mb.add_box(cu - hw_cab, cu + hw_cab, -9.14, -7.02, 0.875, 1.38, mats["app_white"])
    mb.add_box(cu - hw_cab, cu + hw_cab, -9.14, -7.02, 1.385, 1.48, mats["fire_red"])
    mb.add_box(cu - hw_cab + 0.04, cu + hw_cab - 0.04, -8.30, -7.02, 1.485, 2.08, mats["app_black"])
    # White A-pillars + chrome windshield wipers on Medic 11 cab!
    mb.add_box(cu - hw_cab + 0.04, cu - hw_cab + 0.16, -8.36, -8.305, 1.485, 2.08, mats["app_white"])
    mb.add_box(cu + hw_cab - 0.16, cu + hw_cab - 0.04, -8.36, -8.305, 1.485, 2.08, mats["app_white"])
    mb.add_box(cu - 0.56, cu - 0.12, -8.38, -8.35, 1.54, 1.57, mats["chrome"])
    mb.add_box(cu + 0.12, cu + 0.56, -8.38, -8.35, 1.54, 1.57, mats["chrome"])
    mb.add_box(cu - hw_cab + 0.06, cu + hw_cab - 0.06, -8.32, -7.02, 2.085, 2.26, mats["app_white"])
    # Slatted chrome Ford-style grille + quad headlights + amber turn signals!
    mb.add_box(cu - 0.50, cu + 0.50, -9.17, -9.145, 0.78, 1.26, mats["chrome"])
    for k in range(4):
        gz = 0.84 + k * 0.105
        mb.add_box(cu - 0.44, cu + 0.44, -9.185, -9.173, gz, gz + 0.036, mats["app_black"])
    for sx in (-1, 1):
        hx = cu + sx * 0.78
        mb.add_box(hx - 0.18, hx + 0.18, -9.165, -9.145, 0.84, 1.06, mats["chrome"])
        mb.add_box(hx - 0.15, hx + 0.15, -9.18, -9.168, 0.87, 1.03, mats["headlight"])
        mb.add_box(hx - 0.15, hx + 0.15, -9.18, -9.168, 1.10, 1.20, mats["plymo_yel"])
        mb.add_box(cu + sx * (hw_cab + 0.05), cu + sx * (hw_cab + 0.13), -8.25, -8.14, 1.58, 1.92, mats["chrome"])
    # Cab roof emergency lightbar
    mb.add_box(cu - 0.76, cu - 0.25, -8.10, -7.85, 2.265, 2.40, mats["lightbar_red"])
    mb.add_box(cu - 0.24, cu + 0.24, -8.10, -7.85, 2.265, 2.40, mats["lightbar_wht"])
    mb.add_box(cu + 0.25, cu + 0.76, -8.10, -7.85, 2.265, 2.40, mats["lightbar_red"])

    # 2. Modular ALS Patient Box (V = -6.98..-2.45) w/ true open rear wheel well (Z >= 0.88)!
    mb.add_box(cu - hw_box, cu + hw_box, -6.98, -4.65, 0.64, 0.87, mats["app_white"])
    mb.add_box(cu - hw_box, cu + hw_box, -3.75, -2.45, 0.64, 0.87, mats["app_white"])
    mb.add_box(cu - hw_box, cu + hw_box, -6.98, -2.45, 0.875, 2.74, mats["app_white"])
    mb.add_quad_uv((cu - hw_box - 0.006, -2.65, 0.92), (cu - hw_box - 0.006, -6.80, 0.92),
                   (cu - hw_box - 0.006, -6.80, 2.52), (cu - hw_box - 0.006, -2.65, 2.52), mats["tex_medic11"])
    mb.add_quad_uv((cu + hw_box + 0.006, -6.80, 0.92), (cu + hw_box + 0.006, -2.65, 0.92),
                   (cu + hw_box + 0.006, -2.65, 2.52), (cu + hw_box + 0.006, -6.80, 2.52), mats["tex_medic11"])
    # Front brow LED flashers atop patient box (visible above cab roof!)
    for sx in (-0.82, -0.28, 0.28, 0.82):
        m_l = mats["lightbar_red"] if abs(sx) > 0.5 else mats["lightbar_wht"]
        mb.add_box(cu + sx - 0.16, cu + sx + 0.16, -7.01, -6.985, 2.44, 2.64, m_l)
    # Rear ambulance double doors w/ vertical seam, twin dark rear windows, chrome latches, NFPA chevron & brake lights!
    mb.add_box(cu - 0.015, cu + 0.015, -2.445, -2.42, 0.72, 2.48, mats["gasket_dark"])  # double-door center seam
    for sx in (-1, 1):
        # Rear ambulance door vision windows
        mb.add_box(cu + sx * 0.44 - 0.26, cu + sx * 0.44 + 0.26, -2.445, -2.42, 1.62, 2.18, mats["app_black"])
        # Chrome door latch handle
        mb.add_box(cu + sx * 0.12 - 0.03, cu + sx * 0.12 + 0.03, -2.445, -2.41, 1.32, 1.46, mats["chrome"])
        # Rear emergency red/amber LED brake & scene lights
        mb.add_box(cu + sx * 0.94 - 0.14, cu + sx * 0.94 + 0.14, -2.445, -2.42, 2.38, 2.58, mats["lightbar_red"])
        mb.add_box(cu + sx * 0.94 - 0.14, cu + sx * 0.94 + 0.14, -2.445, -2.42, 0.84, 1.04, mats["lightbar_red"])
        mb.add_box(cu + sx * 0.94 - 0.14, cu + sx * 0.94 + 0.14, -2.445, -2.42, 1.08, 1.24, mats["plymo_yel"])
    # High-vis lower chevron stripe strips cleanly on left & right doors (clear of center seam!)
    for idx_c, (su0, su1) in enumerate([(-0.72, -0.40), (-0.36, -0.05), (0.05, 0.36), (0.40, 0.72)]):
        mb.add_box(cu + su0, cu + su1, -2.445, -2.425, 0.84, 1.24, mats["fire_red"] if idx_c % 2 == 0 else mats["plymo_yel"])
    mb.add_box(cu - hw_box, cu + hw_box, -2.44, -2.18, 0.44, 0.58, mats["diamond_plate"])

    # 3. Chassis & 4 Wheels
    mb.add_box(cu - 0.48, cu + 0.48, -8.90, -2.60, 0.36, 0.63, mats["steel_dark"])
    _add_wheel_pair(mb, cu, -8.45, hw_cab - 0.02, 0.41, 0.26, mats)
    _add_wheel_pair(mb, cu, -4.20, hw_box - 0.02, 0.41, 0.30, mats)


def build_apparatus_bay_and_west_wing(coll, root_obj, mats):
    """Build Apparatus Hall interior, 3 emergency vehicles, turnout lockers, Plymovent & West Decon/Workshop."""
    mb_struct = MeshBuilder("DMNT_Int_ApparatusHallStruct")
    mb_veh    = MeshBuilder("DMNT_Int_EmergencyApparatus")
    mb_gear   = MeshBuilder("DMNT_Int_TurnoutGearAndWorkshop")

    # =========================================================================
    # 1. APPARATUS HALL FLOOR, TRENCH DRAINS, PARTITION WALLS, TRUSSES & PLYMOVENT
    # =========================================================================
    # Epoxy floor slabs strictly Z = 0.00..0.020
    mb_struct.add_box(U_BAY_W + 0.26, U_EN_W - 0.26, V_BAY_S + 0.26, V_BAY_N - 0.26, 0.00, 0.020, mats["epoxy_floor"])
    mb_struct.add_box(U_W_REAR + 0.26, U_BAY_W + 0.25, V_WEST_N + 0.26, V_BAY_N - 0.26, 0.00, 0.020, mats["epoxy_floor"])
    # Yellow interior safety lane stripes & recessed cast-iron floor trench drains down each bay centerline!
    for bc in BAY_CENTERS:
        mb_struct.add_box(bc - 0.16, bc + 0.16, -11.40, 8.20, 0.022, 0.028, mats["steel_dark"])
    for su in (-9.30, -5.48, -1.48, 2.42):
        mb_struct.add_box(su - 0.045, su + 0.045, -11.80, 8.40, 0.022, 0.026, mats["stripe_yel"])

    # Interior separating CMU walls with wide doorways to West Wing & East Wing!
    # Interior separating CMU walls w/ framed bronze doorway trim casings (ZERO bare unframed openings!)
    add_wall_v(mb_struct, U_BAY_W + 0.155, U_BAY_W + 0.255, V_WEST_S + 0.26, V_WEST_N - 0.02, 0.024, Z_HALL_CEIL,
               mats["cmu_wall"], openings=[(-8.6, -7.2, 0.024, 2.20), (-2.0, -0.6, 0.024, 2.20)])
    for dv0, dv1 in [(-8.6, -7.2), (-2.0, -0.6)]:
        mb_struct.add_box(U_BAY_W + 0.15, U_BAY_W + 0.26, dv0 + GAP, dv0 + 0.045, 0.024, 2.15, mats["bronze_frame"])
        mb_struct.add_box(U_BAY_W + 0.15, U_BAY_W + 0.26, dv1 - 0.045, dv1 - GAP, 0.024, 2.15, mats["bronze_frame"])
        mb_struct.add_box(U_BAY_W + 0.15, U_BAY_W + 0.26, dv0 + GAP, dv1 - GAP, 2.155, 2.195, mats["bronze_frame"])
    add_wall_v(mb_struct, U_EN_W - 0.255, U_EN_W - 0.155, V_BAY_S + 0.26, V_BAY_N - 0.26, 0.024, Z_HALL_CEIL,
               mats["cmu_wall"], openings=[(-11.2, -9.8, 0.024, 2.20), (-2.2, -0.8, 0.024, 2.20)])
    for dv0, dv1 in [(-11.2, -9.8), (-2.2, -0.8)]:
        mb_struct.add_box(U_EN_W - 0.26, U_EN_W - 0.15, dv0 + GAP, dv0 + 0.045, 0.024, 2.15, mats["bronze_frame"])
        mb_struct.add_box(U_EN_W - 0.26, U_EN_W - 0.15, dv1 - 0.045, dv1 - GAP, 0.024, 2.15, mats["bronze_frame"])
        mb_struct.add_box(U_EN_W - 0.26, U_EN_W - 0.15, dv0 + GAP, dv1 - GAP, 2.155, 2.195, mats["bronze_frame"])

    # Apparatus Hall Ceiling Deck (Z = 4.30..4.38, strictly below 4.40 fascia!) + 7 Exposed Steel Roof Trusses!
    mb_struct.add_box(U_BAY_W + 0.26, U_EN_W - 0.26, V_BAY_S + 0.26, V_BAY_N - 0.26, Z_HALL_CEIL + 0.02, 4.39, mats["ceiling_tile"])
    mb_struct.add_box(U_W_REAR + 0.26, U_BAY_W + 0.25, V_WEST_N + 0.26, V_BAY_N - 0.26, Z_HALL_CEIL + 0.02, 4.39, mats["ceiling_tile"])
    for tv in (-10.0, -7.2, -4.4, -1.6, 1.2, 4.0, 6.8):
        # Top & bottom steel truss chords + vertical web struts (strict GAP separation!)
        mb_struct.add_box(U_BAY_W + 0.28, U_EN_W - 0.28, tv - 0.05, tv + 0.05, 4.18, 4.28, mats["steel_joist"])
        mb_struct.add_box(U_BAY_W + 0.28, U_EN_W - 0.28, tv - 0.05, tv + 0.05, 3.84, 3.93, mats["steel_joist"])
        for k in range(11):
            wu = U_BAY_W + 0.65 + k * 1.28
            if wu < U_EN_W - 0.45:
                mb_struct.add_box(wu - 0.025, wu + 0.025, tv - 0.03, tv + 0.03, 3.935, 4.175, mats["steel_joist"])

    # Overhead Plymovent Diesel Exhaust Extraction Tracks & Yellow Drop Hoses (cleanly at V=-4.2 beside apparatus tailpipes!)
    for bc in BAY_CENTERS:
        # Overhead extruded aluminum rail suspended cleanly below trusses (Z = 3.68..3.76)
        mb_struct.add_box(bc + 1.48, bc + 1.60, -10.50, 7.60, 3.68, 3.76, mats["stainless"])
        # Yellow flexible diesel exhaust hose + black magnetic tailpipe nozzle cleanly in aisle between bays!
        mb_struct.add_cyl_z(bc + 1.54, -4.20, 1.45, 3.675, 0.068, mats["plymo_yel"], segs=10)
        mb_struct.add_cyl_z(bc + 1.54, -4.20, 1.22, 1.445, 0.088, mats["gasket_dark"], segs=10)
        # Overhead industrial high-bay LED luminaire fixtures (2 rows per bay!)
        for lv in (-8.6, -3.0, 2.6, 5.8):
            mb_struct.add_box(bc - 0.55, bc + 0.55, lv - 0.16, lv + 0.16, 3.75, 3.82, mats["steel_dark"])
            mb_struct.add_box(bc - 0.50, bc + 0.50, lv - 0.12, lv + 0.12, 3.735, 3.746, mats["led_fixture"])

    # =========================================================================
    # 2. THREE SCULPTED PURDUE FIRE APPARATUS (ENGINE 11, TRUCK 11, MEDIC 11)
    # =========================================================================
    _build_engine_11(mb_veh, BAY_CENTERS[0], mats)
    _build_truck_11(mb_veh, BAY_CENTERS[1], mats)
    _build_medic_11(mb_veh, BAY_CENTERS[2], mats)

    # =========================================================================
    # 3. WEST BAY TURNOUT GEAR LOCKERS & SCBA RACK (Rear-West Alcove U=-10.70..-9.90, V=+1.9..+8.4)
    # =========================================================================
    for idx in range(6):
        lv0 = 2.00 + idx * 0.98
        lv1 = lv0 + 0.88
        # Red open-wire steel firefighter turnout locker frame (back, top, bottom bench, side dividers)
        mb_gear.add_box(-10.70, -10.64, lv0, lv1, 0.025, 2.02, mats["fire_red"])
        mb_gear.add_box(-10.635, -10.02, lv0, lv0 + 0.035, 0.025, 2.02, mats["fire_red"])
        mb_gear.add_box(-10.635, -10.02, lv1 - 0.035, lv1, 0.025, 2.02, mats["fire_red"])
        mb_gear.add_box(-10.635, -10.02, lv0 + 0.04, lv1 - 0.04, 1.98, 2.02, mats["fire_red"])
        mb_gear.add_box(-10.635, -10.02, lv0 + 0.04, lv1 - 0.04, 1.62, 1.66, mats["fire_red"])
        mb_gear.add_box(-10.635, -10.02, lv0 + 0.04, lv1 - 0.04, 0.42, 0.46, mats["fire_red"])
        # Chrome coat-hanger bar + SCULPTED tapered turnout coat (torso + twin sleeves + storm flap + reflective stripes!)
        vc = (lv0 + lv1) * 0.5
        mb_gear.add_cyl_v(-10.36, lv0 + 0.045, lv1 - 0.045, 1.58, 0.012, mats["chrome"], segs=10)
        mb_gear.add_bevel_box(-10.50, -10.26, vc - 0.15, vc + 0.15, 0.68, 1.48, mats["turnout_tan"], 0.025)
        mb_gear.add_box(-10.255, -10.238, vc - 0.03, vc + 0.03, 0.72, 1.46, mats["app_black"])
        mb_gear.add_bevel_box(-10.48, -10.28, vc - 0.27, vc - 0.16, 0.78, 1.46, mats["turnout_tan"], 0.02)
        mb_gear.add_bevel_box(-10.48, -10.28, vc + 0.16, vc + 0.27, 0.78, 1.46, mats["turnout_tan"], 0.02)
        mb_gear.add_box(-10.255, -10.232, vc - 0.145, vc - 0.035, 0.80, 0.87, mats["reflect_neon"])
        mb_gear.add_box(-10.255, -10.232, vc + 0.035, vc + 0.145, 0.80, 0.87, mats["reflect_neon"])
        mb_gear.add_box(-10.255, -10.232, vc - 0.145, vc - 0.035, 1.24, 1.31, mats["reflect_neon"])
        mb_gear.add_box(-10.255, -10.232, vc + 0.035, vc + 0.145, 1.24, 1.31, mats["reflect_neon"])
        mb_gear.add_box(-10.42, -10.30, vc - 0.08, vc + 0.08, 1.485, 1.54, mats["app_black"])
        # Sculpted rounded firefighter helmet (24-seg brim, smooth tiered dome & brass front shield!)
        hm = mats["plymo_yel"] if idx % 2 == 0 else mats["fire_red"]
        mb_gear.add_cyl_z(-10.34, vc, 1.665, 1.70, 0.178, hm, segs=24)
        mb_gear.add_cyl_z(-10.34, vc, 1.705, 1.79, 0.128, hm, segs=24, r_top=0.112)
        mb_gear.add_cyl_z(-10.34, vc, 1.795, 1.87, 0.108, hm, segs=24, r_top=0.055)
        mb_gear.add_box(-10.205, -10.185, vc - 0.045, vc + 0.045, 1.72, 1.82, mats["brass"])
        # True L-shaped black rubber bunker boots w/ forward toe box & yellow tread sole (0/0 SAT!)
        for sv_b in (vc - 0.12, vc + 0.12):
            mb_gear.add_cyl_z(-10.40, sv_b, 0.12, 0.37, 0.062, mats["app_black"], segs=16)
            mb_gear.add_bevel_box(-10.46, -10.18, sv_b - 0.065, sv_b + 0.065, 0.05, 0.115, mats["app_black"], 0.015)
            mb_gear.add_box(-10.46, -10.18, sv_b - 0.065, sv_b + 0.065, 0.025, 0.046, mats["plymo_yel"])

    # Open-frame Steel SCBA Cylinder Bottle Rack & Wall Fire-Hose Reel at East Apparatus Wall (0/0 SAT!)
    mb_gear.add_box(4.32, 4.38, 3.00, 5.20, 0.025, 1.56, mats["steel_dark"])  # back panel
    mb_gear.add_box(3.92, 4.315, 3.00, 5.20, 0.025, 0.07, mats["steel_dark"])  # lower shelf
    mb_gear.add_box(3.92, 4.315, 3.00, 5.20, 0.78, 0.82, mats["steel_dark"])   # mid shelf
    mb_gear.add_box(3.92, 4.315, 3.00, 5.20, 1.50, 1.56, mats["steel_dark"])   # top cap
    for k in range(5):
        bv = 3.24 + k * 0.42
        mb_gear.add_cyl_z(4.12, bv, 0.075, 0.74, 0.10, mats["plymo_yel"], segs=12)
        mb_gear.add_cyl_z(4.12, bv, 0.825, 1.46, 0.10, mats["plymo_yel"], segs=12)
    # Red fire-hose washdown reel on East bay wall at V = +6.5
    mb_gear.add_cyl_u(4.06, 4.34, 6.50, 1.35, 0.32, mats["fire_red"], segs=16)

    # =========================================================================
    # 4. WEST WING INTERIOR: TURNOUT DECON, SCBA COMPRESSOR & WORKSHOP
    # =========================================================================
    # Floor & Ceiling (U = -15.52..-10.05, V = -11.28..+1.28)
    mb_struct.add_box(U_W_EXT + 0.26, U_BAY_W - 0.01, V_WEST_S + 0.26, V_WEST_N - 0.26, 0.00, 0.020, mats["epoxy_floor"])
    mb_struct.add_box(U_W_EXT + 0.26, U_BAY_W - 0.01, V_WEST_S + 0.26, V_WEST_N - 0.26, Z_WEST_CEIL, 3.30, mats["ceiling_tile"])
    # Partition dividing South Turnout Decon Room & North Workshop w/ framed bronze doorway + recessed LED troffers!
    add_wall_u(mb_struct, -5.28, -5.12, U_W_EXT + 0.26, U_BAY_W - 0.02, 0.024, Z_WEST_CEIL - GAP,
               mats["cmu_wall"], openings=[(-13.2, -11.9, 0.024, 2.20)])
    mb_struct.add_box(-13.195, -13.15, -5.29, -5.11, 0.024, 2.15, mats["bronze_frame"])
    mb_struct.add_box(-11.95, -11.905, -5.29, -5.11, 0.024, 2.15, mats["bronze_frame"])
    mb_struct.add_box(-13.195, -11.905, -5.29, -5.11, 2.155, 2.195, mats["bronze_frame"])
    for tv in (-8.6, -6.4, -3.2, -0.8):
        add_ceiling_troffer(mb_struct, -12.8, tv, Z_WEST_CEIL, 1.20, 0.58, mats)

    # (a) South Turnout Decon & SCBA Breathing-Air Room (strictly clear of West window V=-6.80..-5.20!):
    mb_gear.add_box(-15.42, -14.42, -10.35, -9.10, 0.025, 1.38, mats["stainless"])
    mb_gear.add_cyl_u(-14.415, -14.36, -9.72, 0.72, 0.30, mats["chrome"], segs=32)
    mb_gear.add_cyl_u(-14.355, -14.34, -9.72, 0.72, 0.22, mats["app_black"], segs=32)
    mb_gear.add_box(-14.355, -14.32, -9.45, -9.41, 0.68, 0.78, mats["chrome"])
    mb_gear.add_box(-14.415, -14.39, -10.25, -9.20, 1.14, 1.30, mats["steel_dark"])
    mb_gear.add_box(-14.385, -14.375, -9.98, -9.62, 1.18, 1.26, mats["led_fixture"])
    # Tall Stainless Turnout Drying Cabinet (V=-8.90..-7.70 — strictly South of West window V=-6.80!)
    mb_gear.add_box(-15.42, -14.52, -8.90, -7.70, 0.025, 2.12, mats["stainless"])
    mb_gear.add_box(-14.515, -14.50, -8.31, -8.29, 0.08, 2.06, mats["gasket_dark"])
    mb_gear.add_box(-14.495, -14.47, -8.42, -8.36, 0.95, 1.30, mats["chrome"])
    mb_gear.add_box(-14.495, -14.47, -8.24, -8.18, 0.95, 1.30, mats["chrome"])
    # Cascade SCBA Breathing-Air Compressor & 4 Yellow Cylinders + Brass Fill Manifold & Gauges (strictly below Z=1.65 sill!)
    mb_gear.add_box(-15.42, -14.48, -6.80, -5.50, 0.025, 0.56, mats["steel_dark"])
    mb_gear.add_box(-14.475, -14.455, -6.68, -5.62, 0.14, 0.48, mats["stainless"])
    for k in range(4):
        cv = -6.60 + k * 0.30
        mb_gear.add_cyl_z(-15.05, cv, 0.565, 1.40, 0.105, mats["plymo_yel"], segs=24)
        mb_gear.add_cyl_z(-15.05, cv, 1.405, 1.50, 0.038, mats["brass"], segs=12)
        mb_gear.add_cyl_z(-15.05, cv, 1.505, 1.535, 0.055, mats["fire_red"], segs=12)
    mb_gear.add_cyl_v(-14.88, -6.62, -5.68, 1.46, 0.018, mats["brass"], segs=10)
    for gv in (-6.35, -5.95):
        mb_gear.add_cyl_u(-14.86, -14.81, gv, 1.52, 0.048, mats["porcelain"], segs=16)
    # Commercial stainless utility scrub sink along South wall (U = -14.4..-12.8)
    mb_gear.add_box(-14.40, -12.80, -11.20, -10.45, 0.84, 0.92, mats["stainless"])
    for su in (-14.32, -12.88):
        for sv in (-11.12, -10.53):
            mb_gear.add_cyl_z(su, sv, 0.025, 0.835, 0.025, mats["stainless"], segs=8)

    # (b) North Apparatus Maintenance Workshop & Hose Storage:
    # Heavy Steel & Oak Mechanics Workbench + Red Rolling Tool Chest (West wall, V = -4.6..-1.0)
    mb_gear.add_box(-15.42, -14.58, -4.60, -2.00, 0.86, 0.92, mats["oak"])
    for sv in (-4.52, -2.08):
        mb_gear.add_box(-15.38, -14.62, sv - 0.04, sv + 0.04, 0.025, 0.855, mats["steel_dark"])
    # Red 5-drawer rolling mechanics tool cabinet next to workbench
    mb_gear.add_box(-15.42, -14.62, -1.85, -0.75, 0.08, 1.08, mats["fire_red"])
    for k in range(5):
        dz = 0.16 + k * 0.17
        mb_gear.add_box(-14.615, -14.59, -1.78, -0.82, dz, dz + 0.03, mats["chrome"])
    # Upright Red Fire-Hose Drying & Storage Rack along North wall (end uprights only -> 0/0 SAT!)
    mb_gear.add_box(-14.80, -11.60, 0.52, 1.18, 0.025, 0.10, mats["steel_dark"])
    for su in (-14.76, -11.64):
        mb_gear.add_box(su - 0.03, su + 0.03, 0.54, 1.16, 0.105, 1.92, mats["fire_red"])
    for rz in (0.65, 1.25, 1.82):
        mb_gear.add_box(-14.72, -11.68, 0.56, 1.14, rz, rz + 0.04, mats["steel_dark"])
        for k in range(5):
            hu = -14.40 + k * 0.60
            mh = mats["plymo_yel"] if (k + int(rz)) % 2 == 0 else mats["fire_red"]
            mb_gear.add_cyl_v(hu, 0.62, 1.08, rz + 0.24, 0.19, mh, segs=14)

    # =========================================================================
    # 5. INVISIBLE NATIVE CYCLES AREA LIGHTS (APPARATUS HALL & WEST WING)
    # =========================================================================
    # Placed strictly below trusses (Z = 3.55 m in Hall, Z = 2.95 m in West Wing), balanced warm-white illumination!
    for i, bc in enumerate(BAY_CENTERS):
        for j, lv in enumerate([-8.2, -2.5, 3.5]):
            add_invisible_area_light(f"DMNT_L_Bay{i+1}_{j+1}", coll, root_obj, bc, lv, 3.52, 1.6, 2.2, 240.0, (1.0, 0.98, 0.95))
    add_invisible_area_light("DMNT_L_Decon", coll, root_obj, -12.8, -8.2, 2.96, 1.6, 2.2, 220.0, (1.0, 0.98, 0.94))
    add_invisible_area_light("DMNT_L_Workshop", coll, root_obj, -12.8, -2.0, 2.96, 1.6, 2.2, 220.0, (1.0, 0.98, 0.94))

    return [
        mb_struct.finish(coll, root_obj),
        mb_veh.finish(coll, root_obj),
        mb_gear.finish(coll, root_obj),
    ]
