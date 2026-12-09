"""Flagship Aviation Technology Labs, Flight Simulators, ATC Radar Lab, Historic 1934
Propulsion Hangar, 3F Control Tower Operations Deck & L2 Suites for Rank 197 NISW:
- Holleman-Niswonger Flight Simulator Bay (2 sculpted jet FTDs + curved runway domes + IOS)
- Air Traffic Control (ATC) Tower & TRACON Radar Simulation Lab (6 glowing radar consoles + 180-deg panorama)
- Avionics & Unmanned Aerial Systems (UAS) Lab (workbenches, PFD test rigs, UAS drones)
- Historic 1934 South Hangar Propulsion & Composites Lab (sculpted turbofan jet engine on dolly, crane, tool chests)
- 3rd-Level Historic 1934 Control Tower Observation Deck (panoramic runway dispatch console)
- East Spine L2 Offices/Classrooms cleanly isolated in `b_l2` (zero L1 cutaway shadows!)
"""

import math
from nisw_core import Z_L1_TOP, Z_L1_CEIL, Z_L2, Z_L2_TOP, Z_L2_CEIL
from nisw_mesh import add_area_light, add_curved_chair, add_troffer, build_seamless_partition


def _add_roof_truss_x(b_int, x0, x1, y, z_bot, z_top):
    b_int.box(x0, x1, y - 0.08, y + 0.08, z_bot, z_bot + 0.14, "steel_white")
    b_int.box(x0, x1, y - 0.08, y + 0.08, z_top - 0.14, z_top, "steel_white")
    n_bay = max(6, int((x1 - x0) / 3.0))
    dx = (x1 - x0) / float(n_bay)
    for k in range(n_bay):
        xa, xb = x0 + k * dx, x0 + (k + 1) * dx
        p0 = (xa, y, z_bot + 0.14) if k % 2 == 0 else (xa, y, z_top - 0.14)
        p1 = (xb, y, z_top - 0.14) if k % 2 == 0 else (xb, y, z_bot + 0.14)
        b_int.pipe(p0, p1, 0.038, "steel_white", segs=6)


def _add_flight_simulator(b_furn, cx, cy, z0):
    """Sculpted open-canopy Jet Flight Training Device (FTD) w/ curved Runway 28 projection dome,
    3-panel glowing glass-cockpit PFD/MFD/Radar glare-shield, yokes, throttle quadrant, safety railings & pilot seats!
    Faces +X toward its curved wrap-around visual projection dome; open rear/sides let camera inspect full cockpit!
    """
    # Raised steel platform base w/ yellow safety curb edge, handrails & boarding steps on -X rear
    b_furn.box(cx - 2.3, cx + 2.4, cy - 2.2, cy + 2.2, z0 + 0.018, z0 + 0.36, "steel_dark")
    b_furn.box(cx - 2.32, cx + 2.42, cy - 2.22, cy - 2.16, z0 + 0.32, z0 + 0.37, "curb_yellow")
    b_furn.box(cx - 2.32, cx + 2.42, cy + 2.16, cy + 2.22, z0 + 0.32, z0 + 0.37, "curb_yellow")
    b_furn.box(cx - 2.9, cx - 2.34, cy - 0.8, cy + 0.8, z0 + 0.018, z0 + 0.18, "steel_dark")
    z_deck = z0 + 0.38
    # Yellow tubular safety handrails along platform edges (strictly clear of boarding steps!)
    for sy_r in (-2.05, 2.05):
        b_furn.pipe((cx - 2.15, cy + sy_r, z_deck + 0.92), (cx + 1.80, cy + sy_r, z_deck + 0.92), 0.022, "curb_yellow", segs=8)
        b_furn.pipe((cx - 2.15, cy + sy_r, z_deck + 0.48), (cx + 1.80, cy + sy_r, z_deck + 0.48), 0.016, "curb_yellow", segs=8)
        for sx_p in (-2.15, -0.20, 1.80):
            b_furn.cylinder_z(cx + sx_p, cy + sy_r, z_deck + 0.02, z_deck + 0.90, 0.022, "curb_yellow", segs=8)
    # Sleek Low-Profile Sculpted Jet Cockpit Side Consoles + Canopy Overhead Frame (OPEN view into cockpit!)
    b_furn.box(cx - 1.45, cx + 0.55, cy - 1.24, cy - 0.98, z_deck, z_deck + 0.88, "steel_gunmetal")
    b_furn.box(cx - 1.45, cx + 0.55, cy + 0.98, cy + 1.24, z_deck, z_deck + 0.88, "steel_gunmetal")
    b_furn.box(cx - 1.48, cx + 0.58, cy - 1.305, cy - 1.265, z_deck + 0.02, z_deck + 0.86, "fuselage_white")
    b_furn.box(cx - 1.48, cx + 0.58, cy + 1.265, cy + 1.305, z_deck + 0.02, z_deck + 0.86, "fuselage_white")
    # Sloped canopy arch pillars & overhead avionics switch console (gives unmistakable jet cockpit silhouette!)
    for sy_p in (-1.10, 1.10):
        b_furn.pipe((cx - 1.35, cy + sy_p, z_deck + 0.90), (cx - 0.95, cy + sy_p * 0.88, z_deck + 1.98), 0.045, "steel_gunmetal", segs=8)
        b_furn.pipe((cx + 0.48, cy + sy_p, z_deck + 0.90), (cx + 0.15, cy + sy_p * 0.88, z_deck + 1.98), 0.045, "steel_gunmetal", segs=8)
        b_furn.pipe((cx - 0.95, cy + sy_p * 0.88, z_deck + 1.98), (cx + 0.15, cy + sy_p * 0.88, z_deck + 1.98), 0.045, "steel_gunmetal", segs=8)
    b_furn.box(cx - 0.90, cx + 0.12, cy - 0.92, cy + 0.92, z_deck + 1.92, z_deck + 2.08, "steel_dark")
    # Sloped Cockpit Instrument Glare Shield + Center Thrust Pedestal w/ Twin Chrome Throttles
    b_furn.box(cx + 0.10, cx + 0.72, cy - 0.96, cy + 0.96, z_deck, z_deck + 0.92, "steel_dark")
    b_furn.box(cx - 0.55, cx + 0.08, cy - 0.22, cy + 0.22, z_deck, z_deck + 0.72, "steel_dark")
    for dy_th in (-0.07, 0.07):
        b_furn.pipe((cx - 0.15, cy + dy_th, z_deck + 0.74), (cx - 0.05, cy + dy_th, z_deck + 0.96), 0.015, "chrome", segs=6)
        b_furn.cylinder_z(cx - 0.05, cy + dy_th, z_deck + 0.97, z_deck + 1.02, 0.036, "tool_red", segs=8)
    # 3-Panel Glowing Glass-Cockpit PFD/MFD/EICAS Avionics Displays facing pilots (-X, strictly >=20 mm clear!)
    for y0_d, y1_d, m_d in [(0.34, 0.92, "NISW_Sign_PFD"), (-0.28, 0.28, "NISW_Sign_Radar"), (-0.92, -0.34, "NISW_Sign_PFD")]:
        b_furn.quad_uv((cx + 0.052, cy + y0_d, z_deck + 0.62), (cx + 0.052, cy + y1_d, z_deck + 0.62),
                       (cx + 0.052, cy + y1_d, z_deck + 1.08), (cx + 0.052, cy + y0_d, z_deck + 1.08), m_d)
    # Dual Control Yokes + Captain & First-Officer Pilot Seats
    for dy_p in (-0.54, 0.54):
        b_furn.pipe((cx - 0.12, cy + dy_p, z_deck + 0.02), (cx - 0.12, cy + dy_p, z_deck + 0.74), 0.024, "steel_dark", segs=8)
        b_furn.pipe((cx - 0.12, cy + dy_p - 0.20, z_deck + 0.74), (cx - 0.12, cy + dy_p + 0.20, z_deck + 0.74), 0.020, "steel_dark", segs=8)
        add_curved_chair(b_furn, cx - 0.78, cy + dy_p, z_deck + 0.010, yaw=-math.pi * 0.5, mat_seat="fabric_navy", style="office")
    # Sweeping 5-Facet Curved Wrap-Around Runway 28 Projection Dome Screen directly in front (+X)!
    n_arc = 5
    r_dome = 2.08
    for k in range(n_arc):
        a0 = -1.10 + 2.20 * (k / float(n_arc))
        a1 = -1.10 + 2.20 * ((k + 1) / float(n_arc))
        x0, y0 = cx + 0.25 + r_dome * math.cos(a0), cy + r_dome * math.sin(a0)
        x1, y1 = cx + 0.25 + r_dome * math.cos(a1), cy + r_dome * math.sin(a1)
        xb0, yb0 = cx + 0.25 + (r_dome + 0.08) * math.cos(a0), cy + (r_dome + 0.08) * math.sin(a0)
        xb1, yb1 = cx + 0.25 + (r_dome + 0.08) * math.cos(a1), cy + (r_dome + 0.08) * math.sin(a1)
        u0, u1 = k / float(n_arc), (k + 1) / float(n_arc)
        b_furn._face([(x1, y1, z_deck + 0.52), (x0, y0, z_deck + 0.52),
                      (x0, y0, z_deck + 2.18), (x1, y1, z_deck + 2.18)],
                     "NISW_Sign_Runway", [(u0, 0.0), (u1, 0.0), (u1, 1.0), (u0, 1.0)])
        b_furn.quad_uv((xb0, yb0, z_deck + 0.48), (xb1, yb1, z_deck + 0.48),
                       (xb1, yb1, z_deck + 2.22), (xb0, yb0, z_deck + 2.22), "steel_dark")


def _add_turbofan_engine(b_furn, cx, cy, z0):
    """Sculpted cutaway high-bypass turbofan jet engine on wheeled steel maintenance stand (int_08!)."""
    # Heavy wheeled maintenance stand frame
    b_furn.box(cx - 1.9, cx + 1.9, cy - 0.85, cy + 0.85, z0 + 0.14, z0 + 0.26, "curb_yellow")
    for sx in (-1.65, 1.65):
        for sy in (-0.68, 0.68):
            b_furn.cylinder_z(cx + sx, cy + sy, z0 + 0.018, z0 + 0.122, 0.075, "steel_dark", segs=10)
        b_furn.pipe((cx + sx * 0.72, cy - 0.65, z0 + 0.28), (cx + sx * 0.55, cy - 0.35, z0 + 1.25), 0.055, "steel_gunmetal", segs=8)
        b_furn.pipe((cx + sx * 0.72, cy + 0.65, z0 + 0.28), (cx + sx * 0.55, cy + 0.35, z0 + 1.25), 0.055, "steel_gunmetal", segs=8)
    # Horizontal Turbofan Sections along X (Intake Cowling -> Fan Blades -> Compressor Core -> Exhaust Nozzle!)
    zc = z0 + 1.62
    b_furn.pipe((cx - 1.85, cy, zc), (cx - 0.45, cy, zc), 0.92, "fuselage_white", segs=22)   # Outer fan cowl
    b_furn.pipe((cx - 1.94, cy, zc), (cx - 1.87, cy, zc), 0.94, "chrome", segs=22)           # Polished aluminum intake lip
    b_furn.pipe((cx - 0.42, cy, zc), (cx + 1.10, cy, zc), 0.62, "turbine_blue", segs=20)     # Exposed titanium compressor core!
    b_furn.pipe((cx + 1.12, cy, zc), (cx + 1.95, cy, zc), 0.44, "bronze", segs=18)           # Exhaust nozzle cone
    b_furn.pipe((cx - 2.15, cy, zc), (cx - 1.75, cy, zc), 0.24, "steel_dark", segs=14)       # Fan spinner hub
    # 12 Radial Titanium Fan Blades inside front intake!
    for k in range(12):
        ang = 2.0 * math.pi * k / 12.0
        by = cy + 0.84 * math.cos(ang)
        bz = zc + 0.84 * math.sin(ang)
        b_furn.pipe((cx - 1.94, cy, zc), (cx - 1.90, by, bz), 0.042, "alu_silver", segs=6)


def _add_uas_drone(b_furn, cx, cy, z_top):
    """Fixed-wing / Quadcopter Unmanned Aerial System (UAS) test airframe on lab workbench."""
    b_furn.box(cx - 0.22, cx + 0.22, cy - 0.14, cy + 0.14, z_top + 0.08, z_top + 0.15, "steel_dark")
    for sx in (-0.34, 0.34):
        for sy in (-0.30, 0.30):
            b_furn.pipe((cx, cy, z_top + 0.115), (cx + sx, cy + sy, z_top + 0.125), 0.012, "steel_gunmetal", segs=6)
            b_furn.cylinder_z(cx + sx, cy + sy, z_top + 0.135, z_top + 0.165, 0.14, "purdue_gold", segs=14)
            b_furn.cylinder_z(cx + sx * 0.6, cy + sy * 0.6, z_top + 0.018, z_top + 0.075, 0.010, "steel_dark", segs=6)


def build_labs_hangar_and_tower(col, root, b_int, b_ceil, b_furn, b_iglass, b_l2):
    """Build Flight Simulator Bay, ATC Radar Lab, Avionics/UAS Lab, Historic 1934 Hangar
    Propulsion Lab, 3F Historic Control Tower Deck, South Corridor & L2 East Offices!
    """
    z0 = Z_L1_TOP

    # -----------------------------------------------------------------------
    # ROOM 7: HOLLEMAN-NISWONGER FLIGHT SIMULATOR BAY (SE Wing, X=4.4..16.2, Y=-30.2..-12.0!)
    # Strictly convex 5-gon ceiling inset 0.15 m inside angled e09 & e11 brick -> ZERO exterior ledges (EXT-R2-1!)
    # -----------------------------------------------------------------------
    b_int.box(4.3, 16.6, -30.3, -11.9, 0.09, z0, "carpet")
    sim_c_pts = [(4.66, -30.38), (16.95, -30.38), (16.60, -11.82), (4.14, -11.82), (4.26, -27.20)]
    b_ceil._face([(x, y, Z_L1_CEIL + 0.10) for x, y in sim_c_pts], "acoustic_dark")
    b_ceil._face([(x, y, Z_L1_CEIL) for x, y in reversed(sim_c_pts)], "acoustic_dark")
    # Stop X=4.2 partition cleanly at Y=-27.0 (strictly inside e09 -> ZERO exterior poke!); extend top to Z_L1_CEIL+0.05!
    build_seamless_partition(b_int, "X", 4.2, -27.0, 6.2, doors=[(-24.5, -22.5, "door"), (-16.0, -14.0, "door"), (-4.0, -2.0, "door")], z0=z0 + 0.018, z1=Z_L1_CEIL + 0.05)
    build_seamless_partition(b_int, "Y", -11.8, 4.3, 16.56, doors=[(6.0, 7.8, "door")], z0=z0 + 0.018, z1=Z_L1_CEIL + 0.05)
    # Closed walnut-framed fire doors recessed cleanly inside X=4.13..4.27 partition (ZERO sky sliver & 0/0 SAT!)
    for dy_d0, dy_d1 in [(-15.90, -14.10), (-3.90, -2.10)]:
        b_furn.box(4.16, 4.24, dy_d0, dy_d1, z0 + 0.02, z0 + 2.18, "walnut")
        b_furn.box(4.12, 4.14, dy_d0 + 0.06, dy_d1 - 0.06, z0 + 0.04, z0 + 0.34, "chrome")
        b_furn.box(4.12, 4.14, dy_d1 - 0.28, dy_d1 - 0.16, z0 + 0.94, z0 + 1.24, "chrome")
    # 2 Full-Cockpit Jet Flight Training Devices + Instructor Operator Stations (IOS)!
    _add_flight_simulator(b_furn, 9.8, -25.6, z0)
    _add_flight_simulator(b_furn, 9.8, -16.8, z0)
    for iy in (-25.6, -16.8):
        b_furn.box(5.2, 6.1, iy - 1.1, iy + 1.1, z0 + 0.72, z0 + 0.77, "walnut")
        b_furn.cylinder_z(5.65, iy - 0.85, z0 + 0.018, z0 + 0.702, 0.03, "steel_dark", segs=8)
        b_furn.cylinder_z(5.65, iy + 0.85, z0 + 0.018, z0 + 0.702, 0.03, "steel_dark", segs=8)
        b_furn.quad_uv((5.82, iy - 0.60, z0 + 0.86), (5.82, iy + 0.00, z0 + 0.86),
                       (5.82, iy + 0.00, z0 + 1.24), (5.82, iy - 0.60, z0 + 1.24), "NISW_Sign_Radar")
        b_furn.quad_uv((5.82, iy + 0.08, z0 + 0.86), (5.82, iy + 0.68, z0 + 0.86),
                       (5.82, iy + 0.68, z0 + 1.24), (5.82, iy + 0.08, z0 + 1.24), "NISW_Sign_PFD")
        add_curved_chair(b_furn, 6.45, iy, z0 + 0.010, yaw=math.pi * 0.5, mat_seat="fabric_charcoal", style="office")
    for ly in (-25.5, -17.0):
        add_troffer(b_ceil, col, root, f"L_Sim_{int(abs(ly))}", 9.5, ly, Z_L1_CEIL, 0.60, 1.20, 190.0, (0.90, 0.94, 1.0))
        add_area_light(col, root, f"L_SimDeck_{int(abs(ly))}", 6.5, ly, Z_L1_CEIL - 0.25, 2.2, 3.2, 160.0)

    # -----------------------------------------------------------------------
    # ROOM 8: AIR TRAFFIC CONTROL (ATC) TOWER & TRACON RADAR LAB (X=4.4..16.2, Y=-11.6..+5.0!)
    # Angled ceiling tracking e11 strictly 0.15 m inside East brick -> ZERO white bar in ext_06/ext_07!
    # -----------------------------------------------------------------------
    b_int.box(4.3, 16.3, -11.7, 5.3, 0.09, z0, "carpet")
    b_ceil.prism_quad((4.10, -11.78), (16.60, -11.78), (16.29, 5.38), (4.10, 5.38), Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    build_seamless_partition(b_int, "Y", 5.4, 4.30, 16.28, doors=[(6.0, 8.2, "door")], z0=z0 + 0.018, z1=Z_L1_CEIL + 0.05)
    # 180-deg Panoramic Tower Cab Projection Screen along East wall (X=15.6)!
    b_furn.sign_on_wall("-X", 15.85, -3.2, 2.05, 11.5, 2.15, "NISW_Sign_Runway", frame_mat="steel_dark")
    # 6 Dual-Screen ATC TRACON Radar Scope Workstations w/ grounded monitor pedestals & keyboards!
    for rx in (7.8, 11.4):
        for ry in (-8.2, -3.2, 1.8):
            b_furn.box(rx - 0.55, rx + 0.55, ry - 1.35, ry + 1.35, z0 + 0.72, z0 + 0.78, "steel_dark")
            b_furn.box(rx - 0.45, rx + 0.45, ry - 1.25, ry + 1.25, z0 + 0.018, z0 + 0.70, "steel_gunmetal")
            for dy_sc in (-0.52, 0.52):
                b_furn.box(rx + 0.06, rx + 0.32, ry + dy_sc - 0.16, ry + dy_sc + 0.16, z0 + 0.798, z0 + 0.822, "steel_gunmetal")
                b_furn.box(rx + 0.16, rx + 0.23, ry + dy_sc - 0.04, ry + dy_sc + 0.04, z0 + 0.810, z0 + 0.96, "steel_gunmetal")
                b_furn.box(rx - 0.38, rx - 0.14, ry + dy_sc - 0.24, ry + dy_sc + 0.24, z0 + 0.798, z0 + 0.820, "steel_gunmetal")
                b_furn.box(rx + 0.15, rx + 0.24, ry + dy_sc - 0.34, ry + dy_sc + 0.34, z0 + 0.86, z0 + 1.44, "steel_dark")
                b_furn.quad_uv((rx + 0.125, ry + dy_sc + 0.30, z0 + 0.90), (rx + 0.125, ry + dy_sc - 0.30, z0 + 0.90),
                               (rx + 0.125, ry + dy_sc - 0.30, z0 + 1.40), (rx + 0.125, ry + dy_sc + 0.30, z0 + 1.40), "NISW_Sign_Radar")
            add_curved_chair(b_furn, rx - 0.92, ry - 0.45, z0 + 0.010, yaw=-math.pi * 0.5, mat_seat="fabric_charcoal", style="office")
            add_curved_chair(b_furn, rx - 0.92, ry + 0.45, z0 + 0.010, yaw=-math.pi * 0.5, mat_seat="fabric_charcoal", style="office")
    for lx in (8.0, 12.5):
        for ly in (-7.5, -3.0, 1.5):
            add_troffer(b_ceil, col, root, f"L_ATC_{int(lx)}_{int(ly)}", lx, ly, Z_L1_CEIL, 0.60, 1.20, 185.0, (0.92, 0.96, 1.0))

    # -----------------------------------------------------------------------
    # ROOM 9: AVIONICS & UNMANNED AERIAL SYSTEMS (UAS) LAB (NE Wing, X=4.3..19.4, Y=12.9..33.5!)
    # Unified East Spine angled ceiling strictly 0.15 m inside e13 outer brick -> ZERO East white bar in ext_05/06!
    # -----------------------------------------------------------------------
    b_int.box(4.3, 19.4, 12.9, 33.5, 0.09, z0, "terrazzo")
    b_ceil.prism_quad((4.10, 5.42), (19.90, 5.42), (19.45, 42.75), (4.10, 42.75), Z_L1_CEIL, Z_L1_CEIL + 0.10, "act_ceil")
    build_seamless_partition(b_int, "Y", 12.8, 4.30, 19.80, doors=[(6.5, 9.0, "door")], z0=z0 + 0.018, z1=Z_L1_CEIL + 0.05)
    # East Connector Hall — PURDUE AVIATION HERITAGE & MODEL AIRCRAFT GALLERY (X=4.3..19.5, Y=5.5..12.7!)
    b_int.box(4.3, 19.5, 5.5, 12.7, 0.09, z0, "terrazzo")
    b_int.box(15.1, 19.3, 33.7, 42.5, 0.09, z0, "terrazzo")
    # Continuous cherry-wood wainscot + stainless bumper rails on North & South Gallery walls (strictly clear of doors & e12!)
    b_furn.box(9.4, 18.8, 12.56, 12.68, z0 + 0.02, z0 + 1.15, "cherry_wood")
    b_furn.box(9.4, 18.8, 12.50, 12.54, z0 + 0.92, z0 + 1.00, "chrome")
    b_furn.box(8.6, 15.9, 5.52, 5.64, z0 + 0.02, z0 + 1.15, "cherry_wood")
    b_furn.box(8.6, 15.9, 5.66, 5.70, z0 + 0.92, z0 + 1.00, "chrome")
    # Glass-Front Purdue Aviation Trophy & Model Aircraft Display Case along South Gallery Wall (X=9.8..15.2, Y=5.74..6.38!)
    b_furn.box(9.8, 15.2, 5.74, 6.38, z0 + 0.02, z0 + 0.68, "walnut")
    b_furn.box(9.8, 15.2, 5.74, 6.38, z0 + 2.38, z0 + 2.50, "walnut")
    b_furn.box(9.8, 9.94, 5.74, 6.38, z0 + 0.70, z0 + 2.36, "walnut")
    b_furn.box(15.06, 15.2, 5.74, 6.38, z0 + 0.70, z0 + 2.36, "walnut")
    b_furn.box(10.0, 15.0, 5.78, 6.30, z0 + 1.48, z0 + 1.52, "alu_silver")
    b_furn.box(10.1, 14.9, 5.95, 6.25, z0 + 2.32, z0 + 2.36, "emit_warm")
    # 3 Sculpted Purdue Gold/Silver Model Airplanes on pedestals inside the Trophy Case (>=20 mm clear!)
    for mx_a in (11.0, 12.5, 14.0):
        b_furn.cylinder_z(mx_a, 6.04, z0 + 0.70, z0 + 0.93, 0.04, "steel_dark", segs=8)
        b_furn.pipe((mx_a - 0.36, 6.04, z0 + 1.04), (mx_a + 0.36, 6.04, z0 + 1.04), 0.065, "purdue_gold", segs=10)
        b_furn.box(mx_a - 0.08, mx_a + 0.10, 5.82, 6.26, z0 + 1.02, z0 + 1.06, "alu_silver")
        b_furn.cylinder_z(mx_a, 6.04, z0 + 1.54, z0 + 1.73, 0.04, "steel_dark", segs=8)
        b_furn.pipe((mx_a - 0.32, 6.04, z0 + 1.84), (mx_a + 0.32, 6.04, z0 + 1.84), 0.055, "alu_silver", segs=10)
        b_furn.box(mx_a - 0.07, mx_a + 0.09, 5.84, 6.24, z0 + 1.82, z0 + 1.86, "purdue_gold")
    # Framed Purdue Aviation Heritage Wall Exhibits along North Gallery Wall (Y=12.66) + Waiting Bench!
    b_furn.sign_on_wall("-Y", 11.4, 12.54, 1.98, 2.25, 1.05, "NISW_Sign_SATT", frame_mat="purdue_gold")
    b_furn.sign_on_wall("-Y", 14.6, 12.54, 1.98, 1.65, 1.05, "NISW_Sign_Heritage", frame_mat="walnut")
    b_furn.sign_on_wall("-Y", 17.4, 12.54, 1.98, 2.10, 1.05, "NISW_Sign_Board", frame_mat="steel_dark")
    # Built-in Cherry Wood Waiting Bench + Cushions along North Gallery Wall
    b_furn.box(10.6, 14.2, 11.70, 12.42, z0 + 0.02, z0 + 0.44, "cherry_wood")
    b_furn.box(10.68, 14.12, 11.76, 12.36, z0 + 0.46, z0 + 0.54, "fabric_navy")
    # Cherry Wood Acoustic Ceiling Baffles flanking the Corridor Troffers!
    for bx_s in (7.0, 11.0, 13.0, 17.0):
        b_ceil.box(bx_s - 0.14, bx_s + 0.14, 6.4, 11.8, Z_L1_CEIL - 0.18, Z_L1_CEIL - 0.02, "cherry_wood")
    add_troffer(b_ceil, col, root, "L_EastConn_1", 9.0, 9.1, Z_L1_CEIL, 0.65, 1.30, 220.0)
    add_troffer(b_ceil, col, root, "L_EastConn_2", 15.0, 9.1, Z_L1_CEIL, 0.65, 1.30, 220.0)
    add_troffer(b_ceil, col, root, "L_RestVest", 17.2, 38.0, Z_L1_CEIL, 0.65, 1.25, 190.0)
    # Avionics Lab Wall Boards + Articulated Back Wall Equipment Cabinets (strictly clear of 15.8..17.6 door!)
    b_furn.sign_on_wall("+X", 4.35, 23.0, 2.05, 3.60, 1.40, "NISW_Sign_SATT", frame_mat="purdue_gold")
    b_furn.sign_on_wall("-Y", 10.6, 33.42, 2.02, 4.40, 1.55, "NISW_Sign_Lecture", frame_mat="steel_dark")
    # Closed walnut door in Avionics->Restroom Vestibule doorway (15.8..17.6)
    b_furn.box(15.88, 17.52, 33.54, 33.66, z0 + 0.02, z0 + 2.08, "walnut")
    b_furn.box(16.02, 16.14, 33.50, 33.52, z0 + 0.92, z0 + 1.22, "chrome")
    for cx_cab in (6.5, 10.2, 13.8):
        b_furn.box(cx_cab - 1.05, cx_cab + 1.05, 32.78, 33.40, z0 + 0.02, z0 + 0.94, "steel_dark")
        b_furn.box(cx_cab - 1.08, cx_cab + 1.08, 32.72, 33.42, z0 + 0.96, z0 + 1.02, "laminate_white")
        # Paired articulated steel cabinet doors & brushed-chrome pulls (INT-R1-3!)
        for dx_dr in (-0.98, 0.04):
            b_furn.box(cx_cab + dx_dr, cx_cab + dx_dr + 0.94, 32.72, 32.76, z0 + 0.08, z0 + 0.90, "steel_gunmetal")
            b_furn.box(cx_cab + dx_dr + 0.40, cx_cab + dx_dr + 0.54, 32.68, 32.70, z0 + 0.76, z0 + 0.80, "chrome")
    # 6 Anti-Static Avionics & UAS Workbenches w/ grounded PFD oscilloscopes + keyboards + sculpted UAS drones!
    for bx in (8.6, 14.4):
        for by in (17.5, 23.2, 29.0):
            b_furn.box(bx - 1.45, bx + 1.45, by - 0.65, by + 0.65, z0 + 0.78, z0 + 0.84, "laminate_white")
            for dx in (-1.28, 1.28):
                for dy in (-0.52, 0.52):
                    b_furn.cylinder_z(bx + dx, by + dy, z0 + 0.018, z0 + 0.762, 0.025, "steel_dark", segs=8)
            # Grounded avionics PFD test monitor (solid fused base plate + stand + keyboard!) + UAS drone on each bench!
            b_furn.box(bx - 0.78, bx - 0.42, by + 0.06, by + 0.30, z0 + 0.858, z0 + 0.882, "steel_gunmetal")
            b_furn.box(bx - 0.64, bx - 0.56, by + 0.16, by + 0.23, z0 + 0.870, z0 + 0.98, "steel_gunmetal")
            b_furn.box(bx - 0.85, bx - 0.35, by - 0.32, by - 0.10, z0 + 0.858, z0 + 0.878, "steel_dark")
            b_furn.box(bx - 0.95, bx - 0.25, by + 0.15, by + 0.24, z0 + 0.902, z0 + 1.34, "steel_dark")
            b_furn.quad_uv((bx - 0.91, by + 0.125, z0 + 0.94), (bx - 0.29, by + 0.125, z0 + 0.94),
                           (bx - 0.29, by + 0.125, z0 + 1.30), (bx - 0.91, by + 0.125, z0 + 1.30), "NISW_Sign_PFD")
            _add_uas_drone(b_furn, bx + 0.65, by, z0 + 0.84)
            add_curved_chair(b_furn, bx - 0.55, by - 0.96, z0 + 0.010, yaw=0.0, mat_seat="fabric_charcoal", style="office")
            add_curved_chair(b_furn, bx + 0.55, by - 0.96, z0 + 0.010, yaw=0.0, mat_seat="fabric_charcoal", style="office")
    for lx in (8.5, 14.5):
        for ly in (18.0, 24.0, 30.0):
            add_troffer(b_ceil, col, root, f"L_Avion_{int(lx)}_{int(ly)}", lx, ly, Z_L1_CEIL, 0.60, 1.25, 220.0)

    # -----------------------------------------------------------------------
    # ROOM 10: HISTORIC 1934 SOUTH HANGAR PROPULSION & COMPOSITES LAB (X=-25.5..+4.1, Y=-20.0..+6.2!)
    # Full-height South partition (to Z=6.39) & East upper wall (Z=3.52..6.39) -> crosses roof slab cleanly (0/0 SAT & ZERO sky hole!)
    # -----------------------------------------------------------------------
    b_int.box(-25.6, 4.1, -20.2, 6.3, 0.09, z0, "concrete_floor")
    build_seamless_partition(b_int, "Y", -20.2, -25.8, 4.1, doors=[(-12.5, -9.0, "door")], z0=z0 + 0.018, z1=6.39)
    # Upper East Hangar plaster closure wall (Z=3.52..6.39) + North Hangar upper spandrel above 1934 brick wall (Z=4.36..6.39)
    # Closes BOTH sky hole above crane beam AND dark triangular plenum void above far-right red brick wall (INT-R2-1b!)
    b_int.box(4.12, 4.24, -20.10, 6.22, Z_L1_CEIL + 0.08, 6.39, "plaster")
    b_int.box(-25.80, 4.10, 6.27, 6.33, 4.36, 6.39, "plaster")
    # Closed twin steel hangar service doors at Y=-20.2 (-12.5..-9.0) so zero unframed void shows
    b_furn.box(-12.42, -9.08, -20.26, -20.14, z0 + 0.02, z0 + 2.08, "steel_gunmetal")
    b_furn.box(-10.82, -10.68, -20.12, -20.10, z0 + 0.92, z0 + 1.24, "chrome")
    # South Tarmac Corridor / Flight Line Briefing Vestibule (Y=-26.6..-20.4, X=-25.4..+3.9)
    b_int.box(-25.4, 3.9, -26.6, -20.4, 0.09, z0, "terrazzo")
    b_ceil.box(-25.6, 4.15, -26.8, -20.2, 3.85, 3.95, "act_ceil")
    for lx in (-20.0, -10.5, -1.0):
        add_troffer(b_ceil, col, root, f"L_SouthCorr_{int(lx)}", lx, -23.5, 3.85, 0.65, 1.30, 190.0)
    # Hero Cutaway High-Bypass Turbofan Jet Engine on Steel Maintenance Stand + Yellow Safety Perimeter Stripes!
    _add_turbofan_engine(b_furn, -11.0, -7.2, z0)
    b_furn.box(-14.2, -7.8, -10.2, -10.02, z0 + 0.018, z0 + 0.032, "curb_yellow")
    b_furn.box(-14.2, -7.8, -4.38, -4.20, z0 + 0.018, z0 + 0.032, "curb_yellow")
    # Second Sculpted Turboprop / 3-Blade Aluminum Propeller Test Stand in East Hangar Bay (-4.8, -7.2)!
    b_furn.box(-6.0, -3.6, -8.0, -6.4, z0 + 0.02, z0 + 0.22, "steel_dark")
    b_furn.pipe((-4.8, -7.2, z0 + 0.24), (-4.8, -7.2, z0 + 1.55), 0.11, "steel_gunmetal", segs=12)
    b_furn.pipe((-5.5, -7.2, z0 + 1.55), (-4.0, -7.2, z0 + 1.55), 0.28, "turbine_blue", segs=16)
    b_furn.pipe((-5.8, -7.2, z0 + 1.55), (-5.52, -7.2, z0 + 1.55), 0.18, "chrome", segs=14)
    for k in range(3):
        ang = 2.0 * math.pi * k / 3.0 + 0.35
        b_furn.pipe((-5.66, -7.2, z0 + 1.55), (-5.66, -7.2 + 1.05 * math.cos(ang), z0 + 1.55 + 1.05 * math.sin(ang)), 0.055, "alu_silver", segs=8)
    # Hangar Heritage Branding & Safety EXIT Signage on East Wall!
    b_furn.sign_on_wall("-X", 4.02, -6.5, 2.75, 3.80, 1.45, "NISW_Sign_SATT", frame_mat="purdue_gold")
    b_furn.sign_on_wall("-X", 4.02, -3.0, 2.55, 0.65, 0.28, "NISW_Sign_Exit", frame_mat="steel_dark")
    # Composite Aircraft Wing-Rib Layup Tables w/ Articulated Airfoil Ribs & Spars + Rolling Red Mechanic Tool Chests!
    for wx, wy in [(-19.5, -12.5), (-19.5, -2.0), (-2.5, -12.5), (-2.5, -2.0)]:
        b_furn.box(wx - 1.8, wx + 1.8, wy - 0.85, wy + 0.85, z0 + 0.84, z0 + 0.91, "oak_light")
        for dx in (-1.6, 1.6):
            for dy in (-0.70, 0.70):
                b_furn.cylinder_z(wx + dx, wy + dy, z0 + 0.018, z0 + 0.822, 0.032, "steel_dark", segs=8)
        # Articulated composite wing spar + 5 aluminum airfoil ribs on each layup table (strictly non-coplanar!)
        b_furn.box(wx - 1.35, wx + 1.35, wy - 0.08, wy + 0.08, z0 + 0.96, z0 + 1.08, "purdue_gold")
        for rx_r in (-1.10, -0.55, 0.0, 0.55, 1.10):
            b_furn.box(wx + rx_r - 0.04, wx + rx_r + 0.04, wy - 0.42, wy + 0.42, z0 + 0.93, z0 + 1.12, "alu_silver")
    # Red mechanic tool chests strictly on solid East wall spans CLEAR of (-16..-14) and (-4..-2) doorways (INT-R1-2!)
    for ty in (-18.2, -11.4, -6.6, 1.8):
        b_furn.box(2.85, 3.75, ty - 0.65, ty + 0.65, z0 + 0.10, z0 + 1.12, "tool_red")
        b_furn.box(2.82, 3.78, ty - 0.68, ty + 0.68, z0 + 1.14, z0 + 1.19, "steel_dark")
        for dz in (0.30, 0.55, 0.80, 1.00):
            b_furn.box(2.79, 2.83, ty - 0.45, ty + 0.45, z0 + dz, z0 + dz + 0.035, "chrome")
    # Exposed White Long-Span Steel Trusses + Safety-Yellow Overhead Bridge Crane + High-Bay LEDs!
    for ty in (-16.0, -10.0, -4.0, 2.0):
        _add_roof_truss_x(b_int, -25.2, 3.8, ty, 5.45, 6.20)
    b_int.box(-25.0, 3.6, -7.6, -6.8, 4.72, 5.12, "curb_yellow")  # Overhead yellow bridge crane girder!
    for lx in (-18.0, -10.5, -3.0):
        for ly in (-13.5, -6.5, 0.5):
            b_ceil.box(lx - 0.55, lx + 0.55, ly - 0.30, ly + 0.30, 5.30, 5.38, "steel_white")
            b_ceil.box(lx - 0.48, lx + 0.48, ly - 0.24, ly + 0.24, 5.24, 5.28, "emit_cool")
            add_area_light(col, root, f"L_Hangar_{int(lx)}_{int(ly)}", lx, ly, 5.10, 3.2, 4.2, 560.0)

    # -----------------------------------------------------------------------
    # ROOM 11: 3RD-FLOOR HISTORIC 1934 CONTROL TOWER OBSERVATION DECK (X=-14.4..-6.7, Y=-28.6..-20.0, Z=6.75..9.50!)
    # ONE seamless 6-gon carpet floor covering SW chamfer corner + ONE inset 6-gon ceiling -> ZERO seams or pokes!
    # -----------------------------------------------------------------------
    t3_flr = [(-14.52, -27.12), (-13.24, -28.44), (-8.02, -28.58), (-6.74, -27.12), (-6.81, -20.05), (-14.39, -20.05)]
    b_l2._face([(x, y, 6.77) for x, y in t3_flr], "carpet")
    b_l2._face([(x, y, 6.62) for x, y in reversed(t3_flr)], "carpet")
    t3_ceil = [(-14.38, -27.14), (-13.18, -28.36), (-8.04, -28.48), (-6.82, -27.14), (-6.82, -20.08), (-14.38, -20.08)]
    b_l2._face([(x, y, 9.52) for x, y in t3_ceil], "act_ceil")
    b_l2._face([(x, y, 9.42) for x, y in reversed(t3_ceil)], "act_ceil")
    # Interior warm plaster & oak wainscot lining extending cleanly into ceiling (Z=9.47 -> ZERO 3-wall ceiling gap!)
    b_l2.box(-14.36, -14.26, -27.14, -20.16, 6.78, 9.47, "plaster")
    b_l2.box(-14.24, -14.18, -27.10, -20.26, 6.80, 7.82, "oak_light")
    b_l2.box(-6.86, -6.76, -27.14, -20.16, 6.78, 9.47, "plaster")
    b_l2.box(-6.94, -6.88, -27.10, -20.26, 6.80, 7.82, "oak_light")
    b_l2.box(-14.22, -6.90, -20.14, -20.04, 6.78, 9.47, "plaster")
    b_l2.box(-14.14, -6.98, -20.22, -20.16, 6.80, 7.82, "oak_light")
    b_l2.sign_on_wall("+X", -14.16, -23.8, 8.45, 2.20, 0.95, "NISW_Sign_SATT", frame_mat="purdue_gold")
    # Curved Dark-Walnut Flight Dispatch Console w/ 4 GROUNDED monitor stands, keyboards & radio mics!
    b_l2.box(-12.9, -8.3, -26.8, -25.8, 6.78, 7.58, "walnut")
    b_l2.box(-13.0, -8.2, -26.9, -25.7, 7.60, 7.66, "granite")
    for dx_s, m_s in [(-12.2, "NISW_Sign_Radar"), (-11.1, "NISW_Sign_Board"), (-10.0, "NISW_Sign_PFD"), (-8.9, "NISW_Sign_Radar")]:
        b_l2.box(dx_s - 0.18, dx_s + 0.18, -26.52, -26.26, 7.678, 7.702, "steel_gunmetal")
        b_l2.box(dx_s - 0.04, dx_s + 0.04, -26.41, -26.35, 7.690, 7.82, "steel_gunmetal")
        b_l2.box(dx_s - 0.24, dx_s + 0.24, -26.10, -25.86, 7.678, 7.698, "steel_dark")
        b_l2.box(dx_s - 0.44, dx_s + 0.44, -26.42, -26.34, 7.722, 8.24, "steel_dark")
        b_l2.quad_uv((dx_s + 0.40, -26.315, 7.76), (dx_s - 0.40, -26.315, 7.76),
                     (dx_s - 0.40, -26.315, 8.20), (dx_s + 0.40, -26.315, 8.20), m_s)
        b_l2.pipe((dx_s + 0.34, -25.92, 7.68), (dx_s + 0.34, -25.78, 7.92), 0.010, "chrome", segs=6)
    # Aeronautical Sectional Chart Briefing Table & Stairwell Safety Rail on East side of Tower Cab!
    b_l2.box(-8.6, -7.2, -23.6, -21.8, 7.52, 7.58, "oak_light")
    for cx_t in (-8.45, -7.35):
        for cy_t in (-23.45, -21.95):
            b_l2.cylinder_z(cx_t, cy_t, 6.78, 7.50, 0.025, "steel_dark", segs=8)
    b_l2.quad_uv((-8.45, -23.40, 7.605), (-7.35, -23.40, 7.605), (-7.35, -22.00, 7.605), (-8.45, -22.00, 7.605), "NISW_Sign_Lecture")
    add_curved_chair(b_l2, -11.6, -24.9, 6.77, yaw=math.pi, mat_seat="fabric_navy", style="office")
    add_curved_chair(b_l2, -9.6, -24.9, 6.77, yaw=math.pi, mat_seat="fabric_navy", style="office")
    # Two visible recessed LED ceiling troffers mounted flush on 3F Control Tower ceiling grid (INT-R1-3!)
    add_troffer(b_l2, col, root, "L_Tower3F_W", -11.8, -24.4, 9.42, 0.60, 1.25, 220.0)
    add_troffer(b_l2, col, root, "L_Tower3F_E",  -9.4, -24.4, 9.42, 0.60, 1.25, 220.0)

    # -----------------------------------------------------------------------
    # LEVEL 2 EAST SPINE ACADEMIC OFFICES & CLASSROOMS (STRICTLY IN `b_l2` -> ZERO L1 PLAN SHADOWS!)
    # -----------------------------------------------------------------------
    b_l2.box(4.4, 16.2, -30.2, 5.2, Z_L2, Z_L2_TOP, "carpet")
    b_l2.box(4.4, 19.2, 5.6, 42.4, Z_L2, Z_L2_TOP, "carpet")
    build_seamless_partition(b_l2, "X", 9.8, -30.0, 42.2, doors=[(-22.0, -20.2, "door"), (-6.0, -4.2, "door"), (14.0, 15.8, "door"), (28.0, 29.8, "door")], z0=Z_L2_TOP + 0.02, z1=Z_L2_CEIL)
    for oy in (-18.0, -2.0, 10.0, 22.0, 34.0):
        build_seamless_partition(b_l2, "Y", oy, 10.0, 16.0 if oy < 5.0 else 19.0, z0=Z_L2_TOP + 0.02, z1=Z_L2_CEIL)
    for oy in (-24.0, -10.0, 2.0, 16.0, 28.0, 38.0):
        b_l2.box(11.8, 13.4, oy - 0.75, oy + 0.75, Z_L2_TOP + 0.72, Z_L2_TOP + 0.77, "oak_light")
        add_curved_chair(b_l2, 12.6, oy - 1.10, Z_L2_TOP + 0.01, yaw=0.0, mat_seat="fabric_charcoal", style="office")
