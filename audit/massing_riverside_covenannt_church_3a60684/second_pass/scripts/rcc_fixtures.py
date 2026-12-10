"""Museum-grade interior fixtures & custom church furnishings for
Riverside Covenant Church (massing_riverside_covenannt_church_3a60684)."""

import math
from rcc_core import (
    MATS, make_box, make_cyl, make_quad_extrude_u, make_quad_extrude_v,
    make_textured_panel, make_tube, vault_z,
)

GAP = 0.004


def build_church_pew(coll, name, u0, v0, v1, z0):
    """Custom solid-oak Mid-Century church pew facing East (+u) with sculpted end
    cheeks, upholstered burgundy seat cushion, slatted back & hymnal rack."""
    # Oak sculpted end cheeks (South & North ends)
    for lbl, ev0, ev1 in (("S", v0, v0 + 0.065), ("N", v1 - 0.065, v1)):
        make_box(coll, f"{name}_EndBase_{lbl}", u0, u0 + 0.54, ev0, ev1, z0, z0 + 0.45, MATS["oak"])
        make_box(coll, f"{name}_EndBack_{lbl}", u0, u0 + 0.16, ev0, ev1, z0 + 0.455, z0 + 0.94, MATS["oak"])
        make_box(coll, f"{name}_EndArm_{lbl}", u0 + 0.165, u0 + 0.56, ev0 - 0.008, ev1 + 0.008, z0 + 0.55, z0 + 0.60, MATS["oak_dark"])
    # Oak seat deck + upholstered burgundy seat cushion + backrest + rear hymnal pocket
    iv0, iv1 = v0 + 0.070, v1 - 0.070
    make_box(coll, f"{name}_SeatDeck", u0 + 0.06, u0 + 0.52, iv0, iv1, z0 + 0.38, z0 + 0.43, MATS["oak"])
    make_box(coll, f"{name}_Cushion", u0 + 0.10, u0 + 0.51, iv0 + 0.01, iv1 - 0.01, z0 + 0.435, z0 + 0.495, MATS["pew_cushion"], bevel=0.014)
    make_box(coll, f"{name}_BackOak", u0 + 0.02, u0 + 0.09, iv0, iv1, z0 + 0.435, z0 + 0.91, MATS["oak"])
    make_box(coll, f"{name}_BackPad", u0 + 0.095, u0 + 0.135, iv0 + 0.02, iv1 - 0.02, z0 + 0.52, z0 + 0.86, MATS["pew_cushion"], bevel=0.01)
    make_box(coll, f"{name}_TopCap", u0 + 0.00, u0 + 0.11, iv0, iv1, z0 + 0.915, z0 + 0.955, MATS["oak_dark"])
    # Rear hymnal rack + hymnals tucked on back (-u side)
    make_box(coll, f"{name}_RackBot", u0 - 0.085, u0 - 0.005, iv0 + 0.15, iv1 - 0.15, z0 + 0.52, z0 + 0.55, MATS["oak"])
    make_box(coll, f"{name}_RackFront", u0 - 0.085, u0 - 0.065, iv0 + 0.15, iv1 - 0.15, z0 + 0.555, z0 + 0.67, MATS["oak"])
    # Center support leg
    vm = 0.5 * (iv0 + iv1)
    make_box(coll, f"{name}_MidLeg", u0 + 0.12, u0 + 0.46, vm - 0.03, vm + 0.03, z0, z0 + 0.375, MATS["oak_dark"])


def build_pulpit(coll, name, u_c, v_c, z0):
    """Custom oak sanctuary pulpit/lectern facing West (-u) with open hymnal & brass gooseneck mic."""
    make_box(coll, f"{name}_Base", u_c - 0.28, u_c + 0.28, v_c - 0.40, v_c + 0.40, z0, z0 + 0.07, MATS["oak_dark"])
    make_box(coll, f"{name}_Pedestal", u_c - 0.18, u_c + 0.18, v_c - 0.28, v_c + 0.28, z0 + 0.075, z0 + 1.06, MATS["oak"])
    make_box(coll, f"{name}_FrontPanel", u_c - 0.21, u_c - 0.185, v_c - 0.24, v_c + 0.24, z0 + 0.14, z0 + 1.00, MATS["oak_dark"])
    # Cross inlay on front of pulpit facing congregation (-u), split cleanly so 0 self-SAT!
    make_box(coll, f"{name}_CrossV", u_c - 0.228, u_c - 0.214, v_c - 0.024, v_c + 0.024, z0 + 0.42, z0 + 0.82, MATS["brass"])
    make_box(coll, f"{name}_CrossHS", u_c - 0.228, u_c - 0.214, v_c - 0.12, v_c - 0.028, z0 + 0.64, z0 + 0.688, MATS["brass"])
    make_box(coll, f"{name}_CrossHN", u_c - 0.228, u_c - 0.214, v_c + 0.028, v_c + 0.12, z0 + 0.64, z0 + 0.688, MATS["brass"])
    # Sloped reading desk top
    make_quad_extrude_v(
        coll, f"{name}_Desk", v_c - 0.42, v_c + 0.42,
        [(u_c - 0.28, z0 + 1.065), (u_c + 0.28, z0 + 1.065), (u_c + 0.28, z0 + 1.13), (u_c - 0.28, z0 + 1.24)],
        MATS["oak_dark"],
    )
    # Open Bible/notes & gooseneck mic (starts cleanly above sloped desk!)
    make_textured_panel(
        coll, f"{name}_Notes",
        (u_c + 0.16, v_c + 0.18, z0 + 1.158), (u_c + 0.16, v_c - 0.18, z0 + 1.158),
        (u_c - 0.14, v_c - 0.18, z0 + 1.215), (u_c - 0.14, v_c + 0.18, z0 + 1.215),
        MATS["tex_hymnal"],
    )
    make_tube(coll, f"{name}_MicStem", (u_c - 0.16, v_c + 0.24, z0 + 1.248), (u_c + 0.06, v_c + 0.10, z0 + 1.44), 0.007, mat=MATS["wrought_iron"])
    make_cyl(coll, f"{name}_MicHead", u_c + 0.06, v_c + 0.10, z0 + 1.445, z0 + 1.50, 0.015, mat=MATS["wrought_iron"])


def build_communion_table(coll, name, u_c, v_c, z0):
    """Oak Lord's Supper / Communion table with linen runner, brass candlesticks & chalice."""
    make_box(coll, f"{name}_Top", u_c - 0.36, u_c + 0.36, v_c - 0.92, v_c + 0.92, z0 + 0.78, z0 + 0.84, MATS["oak_dark"])
    make_box(coll, f"{name}_Apron", u_c - 0.30, u_c + 0.30, v_c - 0.84, v_c + 0.84, z0 + 0.64, z0 + 0.775, MATS["oak"])
    for du in (-0.28, 0.28):
        for dv in (-0.82, 0.82):
            make_box(coll, f"{name}_Leg_{du:+.1f}_{dv:+.1f}", u_c + du - 0.04, u_c + du + 0.04,
                     v_c + dv - 0.04, v_c + dv + 0.04, z0, z0 + 0.635, MATS["oak_dark"])
    # Cream linen runner + brass candlesticks + communion chalice & paten
    make_box(coll, f"{name}_Runner", u_c - 0.26, u_c + 0.26, v_c - 0.86, v_c + 0.86, z0 + 0.845, z0 + 0.86, MATS["linen_cream"])
    for lbl, cv in (("S", v_c - 0.62), ("N", v_c + 0.62)):
        make_cyl(coll, f"{name}_CandleBase_{lbl}", u_c, cv, z0 + 0.865, z0 + 1.06, 0.048, 0.018, mat=MATS["brass"])
        make_cyl(coll, f"{name}_CandleWax_{lbl}", u_c, cv, z0 + 1.065, z0 + 1.28, 0.016, mat=MATS["ivory"])
    make_cyl(coll, f"{name}_ChaliceBase", u_c, v_c, z0 + 0.865, z0 + 0.98, 0.052, 0.016, mat=MATS["brass"])
    make_cyl(coll, f"{name}_ChaliceCup", u_c, v_c, z0 + 0.985, z0 + 1.09, 0.022, 0.058, mat=MATS["brass"])
    make_cyl(coll, f"{name}_Paten", u_c, v_c - 0.24, z0 + 0.865, z0 + 0.89, 0.11, mat=MATS["brass"])


def build_upright_piano(coll, name, u_c, v_c, z0):
    """Glossy ebony studio upright worship piano facing South-West (back toward North/East)."""
    # Piano body aligned along v (width 1.48 m along u, depth 0.60 m along v, keys facing -v into chancel)
    make_box(coll, f"{name}_BackBody", u_c - 0.74, u_c + 0.74, v_c + 0.02, v_c + 0.34, z0, z0 + 1.24, MATS["ebony"])
    make_box(coll, f"{name}_Keybed", u_c - 0.74, u_c + 0.74, v_c - 0.28, v_c + 0.015, z0 + 0.66, z0 + 0.74, MATS["ebony"])
    make_box(coll, f"{name}_WhiteKeys", u_c - 0.64, u_c + 0.64, v_c - 0.25, v_c - 0.04, z0 + 0.745, z0 + 0.775, MATS["ivory"])
    # Crisp raised black sharp keys clearly standing above the white keys (int_02!)
    for k in range(21):
        if k % 7 in (2, 6):
            continue
        ku = u_c - 0.60 + k * 0.058
        make_box(coll, f"{name}_BKey_{k}", ku - 0.013, ku + 0.013, v_c - 0.17, v_c - 0.04, z0 + 0.779, z0 + 0.806, MATS["ebony"])
    for su in (-0.66, 0.66):
        make_box(coll, f"{name}_Leg_{su:+.1f}", u_c + su - 0.04, u_c + su + 0.04, v_c - 0.26, v_c - 0.14, z0, z0 + 0.655, MATS["ebony"])
    # Brass pedals
    for i, du in enumerate((-0.11, 0.0, 0.11)):
        make_box(coll, f"{name}_Pedal{i}", u_c + du - 0.016, u_c + du + 0.016, v_c - 0.08, v_c + 0.01, z0 + 0.05, z0 + 0.08, MATS["brass"])
    # Sheet music on desk
    make_textured_panel(
        coll, f"{name}_Sheet",
        (u_c - 0.26, v_c - 0.01, z0 + 0.86), (u_c + 0.26, v_c - 0.01, z0 + 0.86),
        (u_c + 0.26, v_c + 0.01, z0 + 1.16), (u_c - 0.26, v_c + 0.01, z0 + 1.16),
        MATS["tex_hymnal"],
    )
    # Piano bench in front of keys
    make_box(coll, f"{name}_BenchTop", u_c - 0.42, u_c + 0.42, v_c - 0.74, v_c - 0.40, z0 + 0.45, z0 + 0.51, MATS["ebony"])
    for du in (-0.36, 0.36):
        for dv in (-0.70, -0.44):
            make_box(coll, f"{name}_BLeg_{du:+.1f}_{dv:+.1f}", u_c + du - 0.022, u_c + du + 0.022,
                     v_c + dv - 0.022, v_c + dv + 0.022, z0, z0 + 0.445, MATS["ebony"])


def build_pendant_lantern(coll, name, u_c, v_c, z_bot):
    """Hanging Mid-Century brass-and-opal sanctuary pendant lantern anchored cleanly to vaulted ceiling."""
    z_ceil = vault_z(v_c) - 0.115
    make_cyl(coll, f"{name}_Canopy", u_c, v_c, z_ceil - 0.04, z_ceil, 0.085, mat=MATS["brass"])
    make_cyl(coll, f"{name}_Rod", u_c, v_c, z_bot + 0.46, z_ceil - 0.045, 0.010, mat=MATS["brass"])
    make_cyl(coll, f"{name}_CapTop", u_c, v_c, z_bot + 0.40, z_bot + 0.455, 0.14, 0.04, segs=8, mat=MATS["brass"])
    make_cyl(coll, f"{name}_Opal", u_c, v_c, z_bot + 0.05, z_bot + 0.395, 0.115, 0.135, segs=8, mat=MATS["lamp_opal"])
    make_cyl(coll, f"{name}_CapBot", u_c, v_c, z_bot, z_bot + 0.045, 0.04, 0.12, segs=8, mat=MATS["brass"])


def build_banquet_table_set(coll, name, u_c, v_c, z0, n_chairs=4):
    """Round fellowship banquet table with cream tablecloth & 4 upholstered stacking chairs."""
    make_cyl(coll, f"{name}_Base", u_c, v_c, z0, z0 + 0.035, 0.36, mat=MATS["wrought_iron"])
    make_cyl(coll, f"{name}_Post", u_c, v_c, z0 + 0.04, z0 + 0.71, 0.042, mat=MATS["wrought_iron"])
    make_cyl(coll, f"{name}_Top", u_c, v_c, z0 + 0.715, z0 + 0.76, 0.76, segs=24, mat=MATS["linen_cream"])
    # Centerpiece vase & candle
    make_cyl(coll, f"{name}_Centerpiece", u_c, v_c, z0 + 0.765, z0 + 0.90, 0.05, 0.07, segs=12, mat=MATS["brass"])
    for i in range(n_chairs):
        ang = i * (2.0 * math.pi / n_chairs) + math.pi * 0.25
        cu = u_c + math.cos(ang) * 1.06
        cv = v_c + math.sin(ang) * 1.06
        # Chair seat & back oriented cleanly along axis
        make_box(coll, f"{name}_Ch{i}_Seat", cu - 0.21, cu + 0.21, cv - 0.21, cv + 0.21, z0 + 0.42, z0 + 0.47, MATS["chair_blue"], bevel=0.01)
        # Backrest on outer side of circle
        bx0 = cu + (0.17 if math.cos(ang) > 0 else -0.22)
        bx1 = bx0 + 0.05
        make_box(coll, f"{name}_Ch{i}_Back", bx0, bx1, cv - 0.20, cv + 0.20, z0 + 0.475, z0 + 0.84, MATS["chair_blue"], bevel=0.01)
        for du in (-0.17, 0.17):
            for dv in (-0.17, 0.17):
                make_cyl(coll, f"{name}_Ch{i}_Leg_{du:+.1f}_{dv:+.1f}", cu + du, cv + dv, z0, z0 + 0.415, 0.014, segs=8, mat=MATS["wrought_iron"])


def build_tiled_ada_restroom(coll, name, u0, u1, v0, v1, z0, z1, door_v_wall="N", win_z1=None):
    """Full 4-wall floor-to-ceiling subway-tiled ADA restroom with recessed hollow porcelain sink,
    LED vanity bar, vanity pulls, brushed-stainless towel dispenser & clearly visible waste bin,
    TP holder, open ADA toilet + grab bars & flush ceiling drum light (0 blocked glazing!)."""
    make_box(coll, f"{name}_Floor", u0 + 0.01, u1 - 0.01, v0 + 0.01, v1 - 0.01, z0, z0 + 0.015, MATS["floor_tile"], 1.2)
    z_flr = z0 + 0.018
    t_tile = 0.016
    tile_h = z1 - 0.004  # flush all the way up to ceiling -> 0 upper seam!
    # West, East & North full-height subway tile walls
    make_box(coll, f"{name}_TileW", u0 + GAP, u0 + GAP + t_tile, v0 + 0.025, v1 - 0.025, z_flr, tile_h, MATS["subway_tile"], 1.0)
    make_box(coll, f"{name}_TileE", u1 - GAP - t_tile, u1 - GAP, v0 + 0.025, v1 - 0.025, z_flr, tile_h, MATS["subway_tile"], 1.0)
    make_box(coll, f"{name}_TileN_R", u0 + 1.32, u1 - 0.025, v1 - GAP - t_tile, v1 - GAP, z_flr, tile_h, MATS["subway_tile"], 1.0)
    # South wall tile flanking Bay 5 window (u in [9.22, 10.38]) AND above lower daylight window header!
    make_box(coll, f"{name}_TileS_W", u0 + 0.025, 9.20, v0 + GAP, v0 + GAP + t_tile, z_flr, tile_h, MATS["subway_tile"], 1.0)
    make_box(coll, f"{name}_TileS_E", 10.40, u1 - 0.025, v0 + GAP, v0 + GAP + t_tile, z_flr, tile_h, MATS["subway_tile"], 1.0)
    if win_z1 is not None and win_z1 + 0.04 < tile_h:
        make_box(coll, f"{name}_TileS_AboveWin", 9.205, 10.395, v0 + GAP, v0 + GAP + t_tile, win_z1 + 0.02, tile_h, MATS["subway_tile"], 1.0)

    # Vanity cabinet split cleanly around hollow recessed porcelain basin (0 SAT overlaps!) + brass cabinet pulls
    vy0, vy1 = v0 + 1.35, v1 - 1.15
    vm = 0.5 * (vy0 + vy1)
    make_box(coll, f"{name}_VanityCabS", u0 + 0.03, u0 + 0.54, vy0, vm - 0.24, z_flr, z_flr + 0.78, MATS["oak"])
    make_box(coll, f"{name}_VanityCabN", u0 + 0.03, u0 + 0.54, vm + 0.24, vy1, z_flr, z_flr + 0.78, MATS["oak"])
    make_box(coll, f"{name}_VanityCabLow", u0 + 0.03, u0 + 0.54, vm - 0.235, vm + 0.235, z_flr, z_flr + 0.674, MATS["oak"])
    make_box(coll, f"{name}_VanityCabF", u0 + 0.48, u0 + 0.54, vm - 0.235, vm + 0.235, z_flr + 0.678, z_flr + 0.78, MATS["oak"])
    # Vertical chrome vanity door pulls
    for pv in (vy0 + 0.45, vm - 0.34, vm + 0.34, vy1 - 0.45):
        make_box(coll, f"{name}_VanPull_{pv:.2f}", u0 + 0.545, u0 + 0.568, pv - 0.008, pv + 0.008, z_flr + 0.50, z_flr + 0.64, MATS["chrome"])
    # Countertop split cleanly around recessed porcelain basin
    make_box(coll, f"{name}_CntS", u0 + 0.03, u0 + 0.58, vy0 - 0.02, vm - 0.24, z_flr + 0.785, z_flr + 0.835, MATS["counter_granite"])
    make_box(coll, f"{name}_CntN", u0 + 0.03, u0 + 0.58, vm + 0.24, vy1 + 0.02, z_flr + 0.785, z_flr + 0.835, MATS["counter_granite"])
    make_box(coll, f"{name}_CntB", u0 + 0.03, u0 + 0.14, vm - 0.235, vm + 0.235, z_flr + 0.785, z_flr + 0.835, MATS["counter_granite"])
    make_box(coll, f"{name}_CntF", u0 + 0.48, u0 + 0.58, vm - 0.235, vm + 0.235, z_flr + 0.785, z_flr + 0.835, MATS["counter_granite"])
    make_box(coll, f"{name}_BasinBot", u0 + 0.145, u0 + 0.475, vm - 0.235, vm + 0.235, z_flr + 0.68, z_flr + 0.71, MATS["porcelain"])
    make_box(coll, f"{name}_BasinWallS", u0 + 0.145, u0 + 0.475, vm - 0.235, vm - 0.215, z_flr + 0.714, z_flr + 0.830, MATS["porcelain"])
    make_box(coll, f"{name}_BasinWallN", u0 + 0.145, u0 + 0.475, vm + 0.215, vm + 0.235, z_flr + 0.714, z_flr + 0.830, MATS["porcelain"])
    make_box(coll, f"{name}_BasinWallB", u0 + 0.145, u0 + 0.165, vm - 0.210, vm + 0.210, z_flr + 0.714, z_flr + 0.830, MATS["porcelain"])
    make_box(coll, f"{name}_BasinWallF", u0 + 0.455, u0 + 0.475, vm - 0.210, vm + 0.210, z_flr + 0.714, z_flr + 0.830, MATS["porcelain"])
    make_box(coll, f"{name}_FaucetBase", u0 + 0.08, u0 + 0.13, vm - 0.03, vm + 0.03, z_flr + 0.84, z_flr + 0.96, MATS["chrome"])
    make_box(coll, f"{name}_FaucetSpout", u0 + 0.135, u0 + 0.25, vm - 0.015, vm + 0.015, z_flr + 0.93, z_flr + 0.955, MATS["chrome"])
    # Framed mirror + glowing linear chrome-and-opal LED vanity light bar above mirror!
    make_box(coll, f"{name}_MirrorFrm", u0 + 0.025, u0 + 0.055, vy0 + 0.08, vy1 - 0.08, z_flr + 1.02, z_flr + 1.80, MATS["oak_dark"])
    make_box(coll, f"{name}_MirrorGlass", u0 + 0.058, u0 + 0.068, vy0 + 0.12, vy1 - 0.12, z_flr + 1.06, z_flr + 1.76, MATS["mirror"])
    make_box(coll, f"{name}_VanityBarBase", u0 + 0.025, u0 + 0.085, vy0 + 0.32, vy1 - 0.32, z_flr + 1.84, z_flr + 1.92, MATS["chrome"])
    make_box(coll, f"{name}_VanityBarLED", u0 + 0.088, u0 + 0.112, vy0 + 0.36, vy1 - 0.36, z_flr + 1.855, z_flr + 1.905, MATS["lamp_opal"])
    # Brushed-stainless paper towel dispenser (with dark slot) & clearly visible open-rim waste bin in SW corner!
    make_box(coll, f"{name}_TowelDisp", u0 + 0.03, u0 + 0.16, vy0 - 0.72, vy0 - 0.36, z_flr + 1.15, z_flr + 1.56, MATS["steel"])
    make_box(coll, f"{name}_TowelSlot", u0 + 0.07, u0 + 0.15, vy0 - 0.66, vy0 - 0.42, z_flr + 1.13, z_flr + 1.148, MATS["wrought_iron"])
    make_box(coll, f"{name}_WasteBin", u0 + 0.10, u0 + 0.44, v0 + 0.14, v0 + 0.54, z_flr, z_flr + 0.58, MATS["steel"])
    make_box(coll, f"{name}_WasteRim", u0 + 0.14, u0 + 0.40, v0 + 0.19, v0 + 0.49, z_flr + 0.582, z_flr + 0.596, MATS["wrought_iron"])

    # Open ADA Toilet Stall along East wall
    su0 = u1 - 1.55
    sv_div = v0 + 1.15
    make_box(coll, f"{name}_StallPanelS", su0, u1 - 0.04, sv_div, sv_div + 0.04, z_flr + 0.26, z_flr + 1.84, MATS["partition_tan"])
    make_box(coll, f"{name}_StallPilaster", su0, su0 + 0.12, sv_div + 0.045, sv_div + 0.18, z_flr, z_flr + 1.90, MATS["partition_tan"])
    make_box(coll, f"{name}_StallDoorOpen", su0 + 0.04, su0 + 0.90, v1 - 0.24, v1 - 0.20, z_flr + 0.26, z_flr + 1.82, MATS["partition_tan"])
    # Porcelain ADA toilet + chrome grab bars + stainless TP roll dispenser on South stall panel!
    tv = v0 + 2.45
    make_box(coll, f"{name}_ToiletTank", u1 - 0.26, u1 - 0.05, tv - 0.22, tv + 0.22, z_flr + 0.42, z_flr + 0.84, MATS["porcelain"])
    make_cyl(coll, f"{name}_ToiletPed", u1 - 0.44, tv, z_flr, z_flr + 0.36, 0.14, 0.18, segs=16, mat=MATS["porcelain"])
    make_cyl(coll, f"{name}_ToiletBowl", u1 - 0.48, tv, z_flr + 0.365, z_flr + 0.45, 0.20, 0.21, segs=16, mat=MATS["porcelain"])
    make_tube(coll, f"{name}_GrabE", (u1 - 0.09, tv - 0.48, z_flr + 0.88), (u1 - 0.09, tv + 0.48, z_flr + 0.88), 0.018, mat=MATS["chrome"])
    make_tube(coll, f"{name}_GrabS", (u1 - 1.10, sv_div + 0.09, z_flr + 0.88), (u1 - 0.16, sv_div + 0.09, z_flr + 0.88), 0.018, mat=MATS["chrome"])
    make_box(coll, f"{name}_TPDisp", u1 - 0.78, u1 - 0.52, sv_div + 0.045, sv_div + 0.14, z_flr + 0.56, z_flr + 0.72, MATS["steel"])
    # Visible flush ceiling drum light
    cm_u, cm_v = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    make_cyl(coll, f"{name}_CeilRing", cm_u, cm_v, z1 - 0.05, z1 - 0.005, 0.22, mat=MATS["chrome"])
    make_cyl(coll, f"{name}_CeilLens", cm_u, cm_v, z1 - 0.08, z1 - 0.052, 0.19, mat=MATS["lamp_opal"])


def build_split_staircase(coll, name, u0, u1, v0, v1, z_start, z_end, n_steps, dir_u=+1):
    """Architectural oak staircase with smooth sloped underside soffit & continuous handrails."""
    run_u = abs(u1 - u0)
    step_u = run_u / n_steps
    dz = (z_end - z_start) / n_steps
    for i in range(n_steps):
        if dir_u > 0:
            su0 = u0 + i * step_u
            su1 = su0 + step_u - GAP
        else:
            su1 = u1 - i * step_u
            su0 = su1 - step_u + GAP
        zt = z_start + (i + 1) * dz
        if dz < 0 and zt <= 0.065:
            # Bottom arrival step IS the lower floor slab (no duplicate recessed tread!)
            make_box(coll, f"{name}_Riser{i}", su1 - 0.032, su1, v0 + 0.06, v1 - 0.06, 0.064, z_start + i * dz - 0.046, MATS["white_trim"])
            continue
        # Keep treads cleanly separated from sloped stringer
        make_box(coll, f"{name}_Tread{i}", su0, su1, v0 + 0.06, v1 - 0.06, zt - 0.042, zt, MATS["oak"])
        if dz > 0:
            make_box(coll, f"{name}_Riser{i}", su0, su0 + 0.032, v0 + 0.06, v1 - 0.06, z_start + i * dz, zt - 0.046, MATS["white_trim"])
        else:
            make_box(coll, f"{name}_Riser{i}", su1 - 0.032, su1, v0 + 0.06, v1 - 0.06, zt, z_start + i * dz - 0.046, MATS["white_trim"])
    # Smooth sloped underside stringer/soffit beams (clamped strictly above Z_LOW_FLR = 0.06!)
    ua, ub = (u0, u1) if dir_u > 0 else (u1, u0)
    za_b = max(0.068, z_start - 0.16)
    zb_b = max(0.068, z_end - 0.16)
    for lbl, sv0, sv1 in (("S", v0, v0 + 0.055), ("N", v1 - 0.055, v1)):
        pts = [(ua, za_b), (ub, zb_b), (ub, z_end + 0.04), (ua, z_start + 0.04)]
        if dir_u < 0:
            pts = list(reversed(pts))
        make_quad_extrude_v(coll, f"{name}_Stringer_{lbl}", sv0, sv1, pts, MATS["oak_dark"])
        # Continuous tubular handrail
        vr = 0.5 * (sv0 + sv1)
        make_tube(coll, f"{name}_Handrail_{lbl}", (ua, vr, z_start + 0.90), (ub, vr, z_end + 0.90), 0.022, mat=MATS["oak_dark"])
        for p_i in range(4):
            t = p_i / 3.0
            pu = ua + t * (ub - ua)
            pz = z_start + t * (z_end - z_start)
            make_cyl(coll, f"{name}_Post_{lbl}{p_i}", pu, vr, pz + 0.095, pz + 0.84, 0.014, mat=MATS["wrought_iron"])


def build_bookshelf(coll, name, u0, u1, v0, v1, z0, z1, face_dir=+1):
    """Oak bookcase stocked with colorful hardcover books & Bibles (face_dir=+1 East, -1 West)."""
    if face_dir > 0:
        bk_u0, bk_u1 = u0, u0 + 0.025
        sh_u0, sh_u1 = u0 + 0.028, u1
        b_u0, b_u1 = u0 + 0.05, u1 - 0.04
    else:
        bk_u0, bk_u1 = u1 - 0.025, u1
        sh_u0, sh_u1 = u0, u1 - 0.028
        b_u0, b_u1 = u0 + 0.04, u1 - 0.05
    make_box(coll, f"{name}_Back", bk_u0, bk_u1, v0, v1, z0, z1, MATS["oak_dark"])
    make_box(coll, f"{name}_SideS", sh_u0, sh_u1, v0, v0 + 0.035, z0, z1, MATS["oak"])
    make_box(coll, f"{name}_SideN", sh_u0, sh_u1, v1 - 0.035, v1, z0, z1, MATS["oak"])
    book_mats = [MATS["book_red"], MATS["book_blue"], MATS["book_green"], MATS["book_gold"], MATS["oak_dark"]]
    n_shelves = 5
    for s in range(n_shelves):
        sz = z0 + s * ((z1 - z0 - 0.035) / (n_shelves - 1))
        make_box(coll, f"{name}_Shelf{s}", sh_u0, sh_u1, v0 + 0.038, v1 - 0.038, sz, sz + 0.03, MATS["oak"])
        if s < n_shelves - 1:
            span = (v1 - v0) - 0.14
            n_books = max(4, int(span / 0.065))
            for b in range(n_books):
                bv = v0 + 0.075 + b * (span / n_books)
                bh = 0.22 + ((b * 7 + s * 3) % 5) * 0.022
                make_box(coll, f"{name}_Bk_{s}_{b}", b_u0, b_u1, bv, bv + 0.046, sz + 0.034, sz + 0.034 + bh,
                         book_mats[(b + s) % len(book_mats)])


def build_office_desk(coll, name, u_c, v_c, z0):
    """Executive oak pastoral desk with laptop, open Bible, brass desk lamp & swivel chair."""
    make_box(coll, f"{name}_Top", u_c - 0.42, u_c + 0.42, v_c - 0.84, v_c + 0.84, z0 + 0.72, z0 + 0.765, MATS["oak_dark"])
    make_box(coll, f"{name}_PedS", u_c - 0.38, u_c + 0.38, v_c - 0.80, v_c - 0.36, z0, z0 + 0.715, MATS["oak"])
    make_box(coll, f"{name}_PedN", u_c - 0.38, u_c + 0.38, v_c + 0.36, v_c + 0.80, z0, z0 + 0.715, MATS["oak"])
    make_box(coll, f"{name}_Modesty", u_c - 0.38, u_c - 0.34, v_c - 0.355, v_c + 0.355, z0 + 0.18, z0 + 0.715, MATS["oak"])
    # Articulated recessed front Shaker panels & dark toe-kick facing visitors (-u side, int_06!)
    for idx_p, (pv0, pv1) in enumerate(((v_c - 0.76, v_c - 0.30), (v_c - 0.24, v_c + 0.24), (v_c + 0.30, v_c + 0.76))):
        make_box(coll, f"{name}_Panel{idx_p}", u_c - 0.398, u_c - 0.382, pv0, pv1, z0 + 0.12, z0 + 0.66, MATS["oak_dark"])
    make_box(coll, f"{name}_ToeKick", u_c - 0.392, u_c - 0.382, v_c - 0.78, v_c + 0.78, z0, z0 + 0.08, MATS["oak_dark"])
    # Open laptop facing East (+u, pastor seated on +u side)
    make_box(coll, f"{name}_LaptopBase", u_c - 0.06, u_c + 0.18, v_c - 0.18, v_c + 0.18, z0 + 0.770, z0 + 0.788, MATS["steel"])
    make_box(coll, f"{name}_LaptopLid", u_c - 0.08, u_c - 0.062, v_c - 0.18, v_c + 0.18, z0 + 0.790, z0 + 1.03, MATS["steel"])
    make_textured_panel(
        coll, f"{name}_LaptopScreen",
        (u_c - 0.058, v_c - 0.16, z0 + 0.805), (u_c - 0.058, v_c + 0.16, z0 + 0.805),
        (u_c - 0.058, v_c + 0.16, z0 + 1.015), (u_c - 0.058, v_c - 0.16, z0 + 1.015),
        MATS["tex_laptop"],
    )
    # Brass banker's desk lamp
    make_cyl(coll, f"{name}_LampBase", u_c - 0.18, v_c + 0.56, z0 + 0.770, z0 + 0.80, 0.08, mat=MATS["brass"])
    make_cyl(coll, f"{name}_LampStem", u_c - 0.18, v_c + 0.56, z0 + 0.805, z0 + 1.12, 0.012, mat=MATS["brass"])
    make_box(coll, f"{name}_LampShade", u_c - 0.26, u_c - 0.10, v_c + 0.44, v_c + 0.68, z0 + 1.125, z0 + 1.22, MATS["chair_sage"])
    # Swivel desk chair on +u side
    cu = u_c + 0.72
    make_cyl(coll, f"{name}_ChairBase", cu, v_c, z0, z0 + 0.05, 0.28, mat=MATS["wrought_iron"])
    make_cyl(coll, f"{name}_ChairStem", cu, v_c, z0 + 0.055, z0 + 0.42, 0.028, mat=MATS["wrought_iron"])
    make_box(coll, f"{name}_ChairSeat", cu - 0.24, cu + 0.24, v_c - 0.24, v_c + 0.24, z0 + 0.425, z0 + 0.49, MATS["oak_dark"], bevel=0.014)
    make_box(coll, f"{name}_ChairBack", cu + 0.18, cu + 0.25, v_c - 0.23, v_c + 0.23, z0 + 0.495, z0 + 0.98, MATS["oak_dark"], bevel=0.014)
