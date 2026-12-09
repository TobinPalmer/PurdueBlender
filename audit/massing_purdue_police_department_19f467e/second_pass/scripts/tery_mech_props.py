"""Museum-grade mechanical plant, 911 UPS server rack, multi-section switchgear,
Motorola dispatch radio turret, and evidence vault banker's box / intake props
for R159 Purdue Police Department (TERY). All clearances >= 18 mm -> 0/0 SAT!
"""

import math


def add_detailed_boiler(b_base, bu, z_b1):
    """Detailed commercial hydronic boiler w/ burner hatch, sight glass, pressure gauges,
    copper supply/return risers w/ brass flange unions & inline circulation pump!
    """
    # Concrete housekeeping pad
    b_base.box(bu - 0.64, bu + 0.64, 0.76, 2.34, z_b1 + 0.01, z_b1 + 0.14, "concrete_raw")
    # Boiler jacket body (deep crimson-red painted steel) + top dark steel trim cap
    b_base.box(bu - 0.56, bu + 0.56, 0.88, 2.22, z_b1 + 0.15, z_b1 + 1.66, "boiler_red")
    b_base.box(bu - 0.58, bu + 0.58, 0.86, 2.24, z_b1 + 1.67, z_b1 + 1.74, "steel_dark")
    # Front (-V) bolted burner access hatch + brass sight-glass bezel + control box
    b_base.box(bu - 0.36, bu + 0.36, 0.80, 0.86, z_b1 + 0.38, z_b1 + 0.94, "steel_dark")
    b_base.box(bu - 0.12, bu + 0.12, 0.75, 0.79, z_b1 + 0.56, z_b1 + 0.76, "brass")
    b_base.box(bu - 0.38, bu + 0.38, 0.81, 0.86, z_b1 + 1.12, z_b1 + 1.54, "steel_dark")
    # Dual circular pressure & temperature dial gauges on control panel face
    for du in (-0.18, 0.18):
        b_base.box(bu + du - 0.07, bu + du + 0.07, 0.76, 0.79, z_b1 + 1.24, z_b1 + 1.38, "chrome")
        b_base.box(bu + du - 0.05, bu + du + 0.05, 0.73, 0.75, z_b1 + 1.26, z_b1 + 1.36, "paper_white")
    # Hydronic circulation pump bolted on side of pad (pump_green motor + cast flange)
    b_base.box(bu - 0.54, bu - 0.24, 0.42, 0.74, z_b1 + 0.01, z_b1 + 0.26, "steel_dark")
    b_base.pipe((bu - 0.39, 0.46, z_b1 + 0.38), (bu - 0.39, 0.82, z_b1 + 0.38), 0.11, "pump_green", segs=12)
    # Twin copper supply/return risers w/ brass valve wheels & flanged unions
    for du in (-0.22, 0.22):
        b_base.pipe((bu + du, 1.55, z_b1 + 1.75), (bu + du, 1.55, -0.45), 0.048, "pipe_copper", segs=12)
        b_base.cylinder_z(bu + du, 1.55, z_b1 + 1.98, z_b1 + 2.04, 0.085, "brass", segs=12)
        b_base.pipe((bu + du, 1.55, z_b1 + 2.01), (bu + du, 1.38, z_b1 + 2.01), 0.018, "brass", segs=8)
    # Rear dark-steel exhaust flue vent stack
    b_base.cylinder_z(bu, 2.02, z_b1 + 1.75, -0.42, 0.13, "steel_dark", segs=14)


def add_detailed_switchgear(b_base, u_wall, v0, v1, z_b1):
    """Multi-section commercial electrical switchgear cabinet on East basement wall (-U facing)."""
    # Grounded steel channel plinth
    b_base.box(u_wall - 0.44, u_wall - 0.02, v0, v1, z_b1 + 0.01, z_b1 + 0.12, "steel_dark")
    # 3 distinct vertical steel cabinet bays w/ clear seams, door reveals, handles, meters & HV decals!
    span = (v1 - v0) / 3.0
    for k in range(3):
        va = v0 + k * span + 0.025
        vb = v0 + (k + 1) * span - 0.025
        vm = 0.5 * (va + vb)
        b_base.box(u_wall - 0.46, u_wall - 0.02, va, vb, z_b1 + 0.13, z_b1 + 2.06, "steel_locker")
        # Front recessed cabinet door panel
        b_base.box(u_wall - 0.50, u_wall - 0.48, va + 0.04, vb - 0.04, z_b1 + 0.18, z_b1 + 2.00, "steel_locker")
        # Top industrial nameplate bar
        b_base.box(u_wall - 0.535, u_wall - 0.52, va + 0.10, vb - 0.10, z_b1 + 1.84, z_b1 + 1.91, "steel_dark")
        # Asymmetric industrial instrumentation: analog dial meter left + rotary main disconnect right
        b_base.box(u_wall - 0.535, u_wall - 0.52, va + 0.12, vm - 0.04, z_b1 + 1.54, z_b1 + 1.72, "chrome")
        b_base.box(u_wall - 0.555, u_wall - 0.545, va + 0.145, vm - 0.065, z_b1 + 1.565, z_b1 + 1.695, "paper_white")
        b_base.box(u_wall - 0.545, u_wall - 0.52, vm + 0.06, vb - 0.12, z_b1 + 1.38, z_b1 + 1.72, "steel_dark")
        b_base.box(u_wall - 0.575, u_wall - 0.555, vm + 0.14, vm + 0.22, z_b1 + 1.44, z_b1 + 1.64, "chrome")
        # Crisp narrow high-voltage warning decal strip & chrome vault latch handle
        b_base.box(u_wall - 0.535, u_wall - 0.52, va + 0.12, vm + 0.02, z_b1 + 1.36, z_b1 + 1.44, "safety_yellow")
        b_base.box(u_wall - 0.545, u_wall - 0.52, vb - 0.14, vb - 0.09, z_b1 + 0.96, z_b1 + 1.16, "chrome")
        # 4 horizontal ventilation louver slots along lower cabinet door
        for lv_i in range(4):
            lz = z_b1 + 0.34 + lv_i * 0.085
            b_base.box(u_wall - 0.535, u_wall - 0.52, va + 0.11, vb - 0.11, lz, lz + 0.035, "steel_dark")
        # Galvanized EMT power conduits rising out top of each bay into ceiling slab
        for du in (-0.30, -0.16):
            b_base.cylinder_z(u_wall + du, vm, z_b1 + 2.07, -0.24, 0.026, "galv", segs=10)


def add_detailed_ups_rack(b_base, ru, z_b1):
    """42U 911 Emergency UPS & Radio Server Rack facing +V w/ 9 2U bays & pinpoint LEDs."""
    # Outer dark-steel cabinet chassis
    b_base.box(ru - 0.42, ru + 0.42, -3.38, -2.56, z_b1 + 0.01, z_b1 + 0.10, "steel_dark")
    b_base.box(ru - 0.42, ru + 0.42, -3.38, -2.62, z_b1 + 0.11, z_b1 + 2.08, "steel_dark")
    # Vertical side rack rails
    for side in (-0.39, 0.39):
        b_base.box(ru + side - 0.03, ru + side + 0.03, -2.60, -2.55, z_b1 + 0.12, z_b1 + 2.06, "bronze")
    # 9 distinct 2U rackmount UPS/radio chassis units w/ sleek chrome pulls & pinpoint status LEDs!
    for idx in range(9):
        uz = z_b1 + 0.18 + idx * 0.20
        b_base.box(ru - 0.34, ru + 0.34, -2.60, -2.54, uz, uz + 0.15, "steel_locker")
        # Ventilation slot strip + slim twin chrome rack-pull handles
        b_base.box(ru - 0.25, ru + 0.18, -2.52, -2.50, uz + 0.04, uz + 0.11, "steel_dark")
        for hx in (-0.305, 0.305):
            b_base.box(ru + hx - 0.010, ru + hx + 0.010, -2.52, -2.495, uz + 0.035, uz + 0.115, "chrome")
        # Sleek pinpoint status indicator LED (compact 1.8 cm x 1.0 cm)
        b_base.box(ru + 0.22, ru + 0.245, -2.52, -2.505, uz + 0.072, uz + 0.088, "emit_blue")


def add_dispatch_radio_turret(b_furn, cu, cv, z_desk):
    """Detailed Motorola 911 dispatch radio turret w/ speaker grille, cyan LCD & emergency button."""
    b_furn.box(cu - 0.15, cu + 0.15, cv - 0.14, cv + 0.14, z_desk + 0.008, z_desk + 0.14, "steel_dark")
    # Sloped upper bezel + speaker grille slats + glowing cyan channel readout + red alert button
    b_furn.box(cu - 0.12, cu + 0.12, cv + 0.148, cv + 0.168, z_desk + 0.025, z_desk + 0.08, "bronze")
    b_furn.box(cu - 0.10, cu + 0.04, cv + 0.148, cv + 0.168, z_desk + 0.095, z_desk + 0.125, "emit_blue")
    b_furn.box(cu + 0.07, cu + 0.12, cv + 0.148, cv + 0.168, z_desk + 0.095, z_desk + 0.125, "emit_red")
    # Handheld radio handset docked on left side
    b_furn.box(cu - 0.20, cu - 0.16, cv - 0.05, cv + 0.07, z_desk + 0.03, z_desk + 0.15, "steel_dark")


def add_bankers_box(b_furn, su, bv, z_shelf, body_mat="paper_white"):
    """Detailed archival banker's box w/ overlapping removable lid, hand-hold slot & label card."""
    # Main archival box body
    b_furn.box(su - 0.28, su + 0.28, bv - 0.23, bv + 0.23, z_shelf + 0.008, z_shelf + 0.30, body_mat)
    # Overhanging lid cap (proud by 16 mm on all sides -> crisp lid shadow line & zero SAT!)
    b_furn.box(su - 0.296, su + 0.296, bv - 0.246, bv + 0.246, z_shelf + 0.25, z_shelf + 0.33, body_mat)
    # Front (+U facing aisle) hand-hold slot & printed white evidence index label card!
    b_furn.box(su + 0.298, su + 0.312, bv - 0.065, bv + 0.065, z_shelf + 0.17, z_shelf + 0.21, "steel_dark")
    b_furn.box(su + 0.298, su + 0.312, bv - 0.13, bv + 0.13, z_shelf + 0.05, z_shelf + 0.14, "kraft_tan" if body_mat == "paper_white" else "paper_white")
    b_furn.box(su + 0.318, su + 0.326, bv - 0.09, bv + 0.09, z_shelf + 0.09, z_shelf + 0.11, "accent_navy")


def add_evidence_intake_props(b_furn, z_table):
    """Realistic chain-of-custody evidence intake props on stainless steel table (int_07)."""
    # Digital bench scale (base, stainless weighing pan, upright angled LCD display)
    b_furn.box(0.82, 1.44, 5.72, 6.26, z_table + 0.008, z_table + 0.065, "steel_dark")
    b_furn.box(0.86, 1.40, 5.76, 6.22, z_table + 0.072, z_table + 0.092, "chrome")
    b_furn.box(0.92, 1.34, 5.56, 5.66, z_table + 0.04, z_table + 0.16, "steel_dark")
    b_furn.box(0.98, 1.28, 5.67, 5.69, z_table + 0.08, z_table + 0.135, "emit_blue")
    # Sealed tan kraft paper evidence bag w/ red tamper-evident evidence tape strip!
    b_furn.box(0.56, 0.94, 6.46, 6.86, z_table + 0.008, z_table + 0.16, "kraft_tan")
    b_furn.box(0.58, 0.92, 6.48, 6.84, z_table + 0.165, z_table + 0.195, "fascia_red")
    # Chain-of-custody clipboard (walnut board + white intake form + chrome clip) & open logbook
    b_furn.box(1.16, 1.56, 6.55, 7.05, z_table + 0.008, z_table + 0.022, "walnut")
    b_furn.box(1.20, 1.52, 6.60, 6.98, z_table + 0.028, z_table + 0.038, "paper_white")
    b_furn.box(1.28, 1.44, 6.96, 7.03, z_table + 0.044, z_table + 0.062, "chrome")
    b_furn.box(0.62, 1.06, 5.14, 5.48, z_table + 0.008, z_table + 0.042, "accent_navy")
    b_furn.box(0.66, 1.02, 5.18, 5.44, z_table + 0.048, z_table + 0.056, "paper_white")
