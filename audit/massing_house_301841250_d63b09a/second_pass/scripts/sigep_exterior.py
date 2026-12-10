"""1:1 ground-truth 1920s English Arts & Crafts / Tudor-Mission Revival exterior & site for
Rank 112: Sigma Phi Epsilon (massing_house_301841250_d63b09a, 690 Waldron St., WORLD coords)."""

import math
import random
import bpy
import bmesh
from mathutils import Vector

from sigep_core import (
    MATS, Z_EAVE_MAIN, Z_EAVE_SOUTH, Z_GROUND, Z_L1, Z_L2, Z_L3,
    Z_RIDGE_MAIN, Z_SKYLIGHT_PEAK, link_obj, make_box, make_cyl,
    make_extrude_x, make_extrude_y, make_glazing_pane, make_hip_roof,
    make_prism, make_sphere, make_textured_panel, make_tube,
)

GAP = 0.006


def _punched_wall_x(coll, pfx, x_out, dir_x, y0, y1, z0, z1, bays, wz0, wz1, mat, depth=0.34, frosted_set=()):
    """Non-overlapping E/W-facing masonry wall (dir_x=-1 faces West, +1 faces East) w/ recessed windows & mullions."""
    xa, xb = (x_out, x_out + depth) if dir_x < 0 else (x_out - depth, x_out)
    gx = x_out + 0.14 if dir_x < 0 else x_out - 0.14
    cuts = [y0]
    for (by0, by1) in bays:
        cuts.extend([by0, by1])
    cuts.append(y1)
    for i in range(0, len(cuts), 2):
        make_box(coll, f"{pfx}_P{i//2}", xa, xb, cuts[i], cuts[i + 1], z0, z1, mat, 0.5)
    for idx, (by0, by1) in enumerate(bays):
        by0g, by1g = by0 + GAP, by1 - GAP
        if wz0 > z0 + 0.04:
            make_box(coll, f"{pfx}_SB{idx}", xa, xb, by0g, by1g, z0, wz0 - 0.04, mat, 0.5)
        if z1 > wz1 + 0.04:
            make_box(coll, f"{pfx}_ST{idx}", xa, xb, by0g, by1g, wz1 + 0.04, z1, mat, 0.5)
        # Limestone sill + dark-bronze outer frame
        sx0, sx1 = (x_out - 0.03, xb) if dir_x < 0 else (xa, x_out + 0.03)
        make_box(coll, f"{pfx}_Sill{idx}", sx0, sx1, by0g, by1g, wz0 - 0.035, wz0 + 0.05, MATS["limestone"])
        make_box(coll, f"{pfx}_Head{idx}", xa + 0.02, xb - 0.02, by0g, by1g, wz1 - 0.05, wz1 + 0.035, MATS["bronze_dark"])
        make_box(coll, f"{pfx}_FL{idx}", xa + 0.02, xb - 0.02, by0g, by0g + 0.055, wz0 + 0.055, wz1 - 0.055, MATS["bronze_dark"])
        make_box(coll, f"{pfx}_FR{idx}", xa + 0.02, xb - 0.02, by1g - 0.055, by1g, wz0 + 0.055, wz1 - 0.055, MATS["bronze_dark"])
        gmat = MATS["frosted_glass"] if idx in frosted_set else MATS["clear_glass"]
        p_bl, p_br = ((gx, by1g - 0.06, wz0 + 0.06), (gx, by0g + 0.06, wz0 + 0.06)) if dir_x < 0 else (
            (gx, by0g + 0.06, wz0 + 0.06), (gx, by1g - 0.06, wz0 + 0.06))
        p_tr = (p_br[0], p_br[1], wz1 - 0.06)
        p_tl = (p_bl[0], p_bl[1], wz1 - 0.06)
        make_glazing_pane(coll, f"Glazing_{pfx}_{idx}", p_bl, p_br, p_tr, p_tl, gmat, (float(dir_x), 0.0), frosted=(idx in frosted_set))


def _punched_wall_y(coll, pfx, y_out, dir_y, x0, x1, z0, z1, bays, wz0, wz1, mat, depth=0.34, frosted_set=()):
    """Non-overlapping N/S-facing masonry wall (dir_y=+1 faces North, -1 faces South) w/ recessed windows."""
    ya, yb = (y_out - depth, y_out) if dir_y > 0 else (y_out, y_out + depth)
    gy = y_out - 0.14 if dir_y > 0 else y_out + 0.14
    cuts = [x0]
    for (bx0, bx1) in bays:
        cuts.extend([bx0, bx1])
    cuts.append(x1)
    for i in range(0, len(cuts), 2):
        make_box(coll, f"{pfx}_P{i//2}", cuts[i], cuts[i + 1], ya, yb, z0, z1, mat, 0.5)
    for idx, (bx0, bx1) in enumerate(bays):
        bx0g, bx1g = bx0 + GAP, bx1 - GAP
        if wz0 > z0 + 0.04:
            make_box(coll, f"{pfx}_SB{idx}", bx0g, bx1g, ya, yb, z0, wz0 - 0.04, mat, 0.5)
        if z1 > wz1 + 0.04:
            make_box(coll, f"{pfx}_ST{idx}", bx0g, bx1g, ya, yb, wz1 + 0.04, z1, mat, 0.5)
        sy0, sy1 = (ya, y_out + 0.03) if dir_y > 0 else (y_out - 0.03, yb)
        make_box(coll, f"{pfx}_Sill{idx}", bx0g, bx1g, sy0, sy1, wz0 - 0.035, wz0 + 0.05, MATS["limestone"])
        make_box(coll, f"{pfx}_Head{idx}", bx0g, bx1g, ya + 0.02, yb - 0.02, wz1 - 0.05, wz1 + 0.035, MATS["bronze_dark"])
        make_box(coll, f"{pfx}_FL{idx}", bx0g, bx0g + 0.055, ya + 0.02, yb - 0.02, wz0 + 0.055, wz1 - 0.055, MATS["bronze_dark"])
        make_box(coll, f"{pfx}_FR{idx}", bx1g - 0.055, bx1g, ya + 0.02, yb - 0.02, wz0 + 0.055, wz1 - 0.055, MATS["bronze_dark"])
        gmat = MATS["frosted_glass"] if idx in frosted_set else MATS["clear_glass"]
        p_bl, p_br = ((bx0g + 0.06, gy, wz0 + 0.06), (bx1g - 0.06, gy, wz0 + 0.06)) if dir_y > 0 else (
            (bx1g - 0.06, gy, wz0 + 0.06), (bx0g + 0.06, gy, wz0 + 0.06))
        p_tr = (p_br[0], p_br[1], wz1 - 0.06)
        p_tl = (p_bl[0], p_bl[1], wz1 - 0.06)
        make_glazing_pane(coll, f"Glazing_{pfx}_{idx}", p_bl, p_br, p_tr, p_tl, gmat, (0.0, float(dir_y)), frosted=(idx in frosted_set))


def _build_main_historic_shell(coll):
    """Exact 21-vertex dark-brick historic manor shell (Y in [391.80, 416.70]) + recessed West entry portico + North sunroom."""
    # 1. NORTH-WEST PROJECTING BAY (X in [-330.62, -327.60], Y in [408.22, 416.68], gsv_01..02!)
    for fl, z0, z1, wz0, wz1 in (("F1", 0.00, 4.04, 1.10, 3.15), ("F2", 4.05, Z_EAVE_MAIN, 4.95, 6.85)):
        _punched_wall_x(coll, f"Ext_NWBay_W_{fl}", -330.62, -1, 408.22, 416.68, z0, z1, [(409.5, 411.7), (413.1, 415.3)], wz0, wz1, MATS["brick_dark"])
    make_box(coll, "Ext_NWBay_SideS", -330.26, -327.62, 408.22, 408.56, 0.00, Z_EAVE_MAIN, MATS["brick_dark"], 0.5)
    # 3rd-floor cream stucco + Tudor half-timber clipped gable & 4-pane attic ribbon on NW Bay (gsv_02!)
    _punched_wall_x(coll, "Ext_NWBay_AtticW", -330.62, -1, 408.80, 416.10, Z_EAVE_MAIN + GAP, 10.65,
                    [(410.0, 411.15), (411.25, 412.40), (412.50, 413.65), (413.75, 414.90)], 9.10, 10.35, MATS["stucco"], depth=0.30)
    for ty in (409.35, 415.50):
        make_box(coll, f"Ext_NWBay_Timber{ty:.1f}", -330.66, -330.624, ty - 0.08, ty + 0.08, Z_EAVE_MAIN + 0.17, 10.62, MATS["timber"])
    make_box(coll, "Ext_NWBay_TimberBot", -330.66, -330.624, 408.78, 416.12, Z_EAVE_MAIN + 0.05, Z_EAVE_MAIN + 0.16, MATS["timber"])

    # 2. CENTER-WEST PROJECTING BAY (X in [-330.54, -327.58], Y in [391.80, 400.44], exact twin in gsv_02..03!)
    for fl, z0, z1, wz0, wz1 in (("F1", 0.00, 4.04, 1.10, 3.15), ("F2", 4.05, Z_EAVE_MAIN, 4.95, 6.85)):
        _punched_wall_x(coll, f"Ext_CWBay_W_{fl}", -330.54, -1, 391.80, 400.44, z0, z1, [(393.1, 395.3), (396.8, 399.0)], wz0, wz1, MATS["brick_dark"])
    make_box(coll, "Ext_CWBay_SideN", -330.18, -327.60, 400.10, 400.44, 0.00, Z_EAVE_MAIN, MATS["brick_dark"], 0.5)
    make_box(coll, "Ext_CWBay_SideS", -330.18, -326.54, 391.80, 392.14, 0.00, Z_EAVE_MAIN, MATS["brick_dark"], 0.5)
    _punched_wall_x(coll, "Ext_CWBay_AtticW", -330.54, -1, 392.40, 399.84, Z_EAVE_MAIN + GAP, 10.65,
                    [(393.6, 394.75), (394.85, 396.00), (396.10, 397.25), (397.35, 398.50)], 9.10, 10.35, MATS["stucco"], depth=0.30)
    for ty in (392.95, 399.25):
        make_box(coll, f"Ext_CWBay_Timber{ty:.1f}", -330.58, -330.544, ty - 0.08, ty + 0.08, Z_EAVE_MAIN + 0.17, 10.62, MATS["timber"])
    make_box(coll, "Ext_CWBay_TimberBot", -330.58, -330.544, 392.38, 399.86, Z_EAVE_MAIN + 0.05, Z_EAVE_MAIN + 0.16, MATS["timber"])

    # 3. CENTRAL RECESSED ENTRY WALL & ICONIC BRICK ENTRY PORTICO (X = -330.5..-327.6, Y in [400.45, 408.21], gsv_02..03!)
    # Recessed F1 front wall w/ signature red double entrance doors + sidelights
    make_box(coll, "Ext_Entry_WallS", -327.60, -327.26, 400.46, 403.05, 0.00, 4.04, MATS["brick_dark"], 0.5)
    make_box(coll, "Ext_Entry_WallN", -327.60, -327.26, 405.55, 408.20, 0.00, 4.04, MATS["brick_dark"], 0.5)
    make_box(coll, "Ext_Entry_WallH", -327.60, -327.26, 403.06, 405.54, 2.95, 4.04, MATS["brick_dark"], 0.5)
    make_box(coll, "Ext_Entry_DoorS", -327.52, -327.42, 403.12, 404.26, Z_L1, 2.88, MATS["door_red"])
    make_box(coll, "Ext_Entry_DoorN", -327.52, -327.42, 404.34, 405.48, Z_L1, 2.88, MATS["door_red"])
    make_cyl(coll, "Ext_Entry_HandleS", -327.56, 404.14, 1.25, 1.55, 0.018, mat=MATS["brass"])
    make_cyl(coll, "Ext_Entry_HandleN", -327.56, 404.46, 1.25, 1.55, 0.018, mat=MATS["brass"])
    # Recessed F2 balcony wall (3 tall dark-bronze windows/doors overlooking entry terrace!)
    _punched_wall_x(coll, "Ext_Entry_F2", -327.60, -1, 400.46, 408.20, 4.05, Z_EAVE_MAIN,
                    [(401.1, 402.7), (403.4, 405.2), (405.9, 407.5)], 4.45, 6.75, MATS["brick_dark"])
    # Covered Brick Entry Portico: 4 brick piers, overhead terrace deck, limestone-coped parapet, diamond plaques, finials & SigEp crest!
    make_box(coll, "Ext_Portico_Floor", -330.60, -327.62, 400.48, 408.18, 0.00, Z_L1, MATS["walk_brick"], 0.8)
    for st in range(3):
        make_box(coll, f"Ext_Portico_Step{st}", -331.40 + st * 0.26, -331.15 + st * 0.26, 403.05, 405.55, 0.00, (st + 1) * 0.115, MATS["walk_brick"])
    for idx, py in enumerate((400.85, 402.95, 405.65, 407.75)):
        make_box(coll, f"Ext_Portico_Pier{idx}", -330.56, -329.88, py - 0.34, py + 0.34, Z_L1 + GAP, 3.74, MATS["brick_dark"], 0.6)
    make_box(coll, "Ext_Portico_Deck", -330.60, -327.62, 400.48, 408.18, 3.75, 4.04, MATS["brick_dark"], 0.6)
    make_box(coll, "Ext_Portico_Parapet", -330.60, -330.18, 400.48, 408.18, 4.05, 4.88, MATS["brick_dark"], 0.6)
    make_box(coll, "Ext_Portico_Coping", -330.66, -330.12, 400.44, 408.22, 4.89, 5.02, MATS["limestone"])
    # Carved limestone SIGMA PHI EPSILON lintel + glowing SigEp Heart Crest + twin limestone ball finials (gsv_02..03!)
    make_textured_panel(coll, "Ext_Portico_Lintel", (-330.615, 405.75, 4.18), (-330.615, 402.85, 4.18),
                        (-330.615, 402.85, 4.78), (-330.615, 405.75, 4.78), MATS["tex_lintel"])
    make_box(coll, "Ext_Portico_CrestBack", -330.62, -330.56, 403.98, 404.62, 3.12, 3.72, MATS["bronze_dark"])
    make_textured_panel(coll, "Ext_Portico_CrestFace", (-330.626, 404.58, 3.16), (-330.626, 404.02, 3.16),
                        (-330.626, 404.02, 3.68), (-330.626, 404.58, 3.68), MATS["tex_crest"])
    for fy in (402.95, 405.65):
        make_cyl(coll, f"Ext_Portico_FinBase_{fy:.1f}", -330.39, fy, 5.025, 5.14, 0.14, 0.10, 14, MATS["limestone"])
        make_sphere(coll, f"Ext_Portico_FinBall_{fy:.1f}", -330.39, fy, 5.325, 0.18, MATS["limestone"])
    # Front low brick courtyard wing-walls w/ pale limestone diamond medallions flanking the entry steps (gsv_03!)
    for wy0, wy1 in ((400.20, 402.95), (405.65, 408.40)):
        make_box(coll, f"Ext_EntryWing_{wy0:.1f}", -332.10, -331.65, wy0, wy1, 0.00, 1.38, MATS["brick_dark"], 0.6)
        make_box(coll, f"Ext_EntryWingCap_{wy0:.1f}", -332.16, -331.59, wy0 - 0.04, wy1 + 0.04, 1.39, 1.48, MATS["limestone"])
        ym = 0.5 * (wy0 + wy1)
        make_extrude_x(coll, f"Ext_EntryDia_{wy0:.1f}", -332.13, -332.104,
                       [(ym, 0.56), (ym + 0.22, 0.78), (ym, 1.00), (ym - 0.22, 0.78)], MATS["limestone"])

    # 4. NORTH STADIUM AVE. FACADE + 1F SUNROOM + 2F IRON BALCONY + MASSIVE NORTH CHIMNEY + BRICK COURTYARD WALL (gsv_01, gsv_05, gsv_06!)
    # Main North wall F1 (Y = 416.68, X in [-330.26, -315.44]): punched w/ 2 outer windows + 2 wide interior French openings into Sunroom flanking the fireplace chimney pier!
    _punched_wall_y(coll, "Ext_North_F1_W", 416.68, +1, -330.26, -326.82, 0.00, 4.04, [(-329.4, -327.6)], 1.05, 3.15, MATS["brick_dark"])
    _punched_wall_y(coll, "Ext_North_F1_E", 416.68, +1, -317.58, -315.44, 0.00, 4.04, [(-317.3, -316.0)], 1.05, 3.15, MATS["brick_dark"])
    # Central fireplace chimney breast pier (-323.0..-320.2) + two wide cased openings (-326.0..-323.4 & -319.8..-318.0) into North Sunroom!
    make_box(coll, "Ext_North_F1_PierW", -326.80, -326.02, 416.34, 416.68, 0.00, 4.04, MATS["brick_dark"], 0.5)
    make_box(coll, "Ext_North_F1_ChPier", -323.38, -319.82, 416.34, 416.68, 0.00, 4.04, MATS["brick_dark"], 0.5)
    make_box(coll, "Ext_North_F1_PierE", -317.98, -317.60, 416.34, 416.68, 0.00, 4.04, MATS["brick_dark"], 0.5)
    make_box(coll, "Ext_North_F1_HeadW", -326.00, -323.40, 416.34, 416.68, 2.95, 4.04, MATS["brick_dark"], 0.5)
    make_box(coll, "Ext_North_F1_HeadE", -319.80, -318.00, 416.34, 416.68, 2.95, 4.04, MATS["brick_dark"], 0.5)
    _punched_wall_y(coll, "Ext_North_F2", 416.68, +1, -330.26, -315.44, 4.05, Z_EAVE_MAIN,
                    [(-329.4, -327.8), (-326.6, -325.0), (-324.2, -322.8), (-320.2, -318.8), (-317.8, -316.2)], 4.85, 6.75, MATS["brick_dark"])
    # 1-Story Brick Sunroom Addition projecting North (X in [-326.8, -317.6], Y in [416.70, 419.65], Z = 0..4.05, gsv_05..06!)
    _punched_wall_y(coll, "Ext_Sunroom_N", 419.65, +1, -326.80, -317.60, 0.00, 4.04,
                    [(-326.0, -324.4), (-323.8, -322.2), (-321.6, -320.0), (-319.4, -318.2)], 0.90, 3.15, MATS["brick_dark"])
    make_box(coll, "Ext_Sunroom_W", -326.80, -326.46, 416.70, 419.30, 0.00, 4.04, MATS["brick_dark"], 0.5)
    make_box(coll, "Ext_Sunroom_E", -317.94, -317.60, 416.70, 419.30, 0.00, 4.04, MATS["brick_dark"], 0.5)
    make_box(coll, "Ext_Sunroom_Roof", -326.84, -317.56, 416.70, 419.70, 4.05, 4.24, MATS["limestone"])
    # 2F Black Wrought-Iron Rooftop Balcony Railing atop Sunroom (gsv_05, gsv_06!)
    make_box(coll, "Ext_SunBalc_TopN", -326.70, -317.70, 419.50, 419.58, 5.18, 5.24, MATS["iron_black"])
    make_box(coll, "Ext_SunBalc_BotN", -326.70, -317.70, 419.50, 419.58, 4.30, 4.36, MATS["iron_black"])
    for k in range(17):
        px = -326.60 + k * 0.55
        make_box(coll, f"Ext_SunBalc_P{k}", px - 0.015, px + 0.015, 419.52, 419.56, 4.365, 5.175, MATS["iron_black"])
        if k % 4 == 0:
            make_box(coll, f"Ext_SunBalc_Ft{k}", px - 0.02, px + 0.02, 419.515, 419.565, 4.245, 4.296, MATS["iron_black"])
    # Massive Full-Height Central North Brick Chimney (X in [-322.35, -320.85], Y in [416.72, 417.72], Z = 4.25..14.65, gsv_05..06!)
    make_box(coll, "Ext_NorthChimney_Shaft", -322.35, -320.85, 416.72, 417.72, 4.25, 14.35, MATS["brick_dark"], 0.6)
    make_box(coll, "Ext_NorthChimney_Cap", -322.45, -320.75, 416.65, 417.82, 14.36, 14.54, MATS["limestone"])
    make_cyl(coll, "Ext_NorthChimney_Flue1", -321.95, 417.22, 14.55, 14.88, 0.16, 0.14, 14, MATS["steel"])
    make_cyl(coll, "Ext_NorthChimney_Flue2", -321.25, 417.22, 14.55, 14.88, 0.16, 0.14, 14, MATS["steel"])
    # North Brick Courtyard Terrace Wall w/ Pale Limestone Diamond Medallions + Bold White-on-Black ΣΦΕ Sign (gsv_01, gsv_05, gsv_06!)
    make_box(coll, "Ext_NorthTerrace_Floor", -329.50, -315.40, 419.72, 421.42, 0.00, 0.45, MATS["concrete"])
    make_box(coll, "Ext_NorthTerrace_Wall", -329.60, -315.30, 421.44, 421.86, 0.00, 1.82, MATS["brick_dark"], 0.6)
    make_box(coll, "Ext_NorthTerrace_Cap", -329.66, -315.24, 421.38, 421.92, 1.83, 1.94, MATS["limestone"])
    for dx in (-326.8, -322.4, -318.0):
        make_extrude_y(coll, f"Ext_NorthDia_{dx:.1f}", 421.864, 421.89,
                       [(dx, 0.80), (dx + 0.24, 1.04), (dx, 1.28), (dx - 0.24, 1.04)], MATS["limestone"])
    make_box(coll, "Ext_NorthSPE_Back", -324.05, -320.75, 421.48, 421.78, 1.95, 3.05, MATS["iron_black"])
    make_textured_panel(coll, "Ext_NorthSPE_Face", (-320.82, 421.79, 2.02), (-323.98, 421.79, 2.02),
                        (-323.98, 421.79, 2.98), (-320.82, 421.79, 2.98), MATS["tex_north_spe"])

    # 5. EAST ALLEY WALL & EAST PROJECTING WING (X in [-315.44, -312.11], Y in [391.64, 416.70], gsv_06!)
    for fl, z0, z1, wz0, wz1 in (("F1", 0.00, 4.04, 1.10, 3.10), ("F2", 4.05, Z_EAVE_MAIN, 4.95, 6.80)):
        _punched_wall_x(coll, f"Ext_EastN_{fl}", -315.40, +1, 400.64, 416.34, z0, z1,
                        [(402.2, 404.0), (406.0, 407.8), (410.0, 411.8), (413.4, 415.0)], wz0, wz1, MATS["brick_dark"])
        _punched_wall_x(coll, f"Ext_EastWing_{fl}", -312.12, +1, 391.64, 400.62, z0, z1,
                        [(393.0, 394.8), (396.8, 398.6)], wz0, wz1, MATS["brick_dark"])
    make_box(coll, "Ext_EastWing_N", -315.38, -312.46, 400.28, 400.62, 0.00, Z_EAVE_MAIN, MATS["brick_dark"], 0.5)
    make_box(coll, "Ext_EastWing_S", -314.48, -312.46, 391.64, 391.98, 0.00, Z_EAVE_MAIN, MATS["brick_dark"], 0.5)

    # 6. SOUTH 3-STORY RESIDENTIAL & SKYLIGHT ADDITION WING (Y in [380.96, 391.80], lighter brick, gsv_03..04!)
    for fl, z0, z1, wz0, wz1 in (("F1", 0.00, 3.74, 1.05, 2.95), ("F2", 3.75, 7.14, 4.75, 6.55), ("F3", 7.15, Z_EAVE_SOUTH, 7.95, 9.30)):
        _punched_wall_x(coll, f"Ext_SouthW_{fl}", -326.52, -1, 380.96, 391.78, z0, z1,
                        [(382.0, 384.6), (385.6, 388.2), (389.0, 391.1)], wz0, wz1, MATS["brick_south"])
        _punched_wall_x(coll, f"Ext_SouthE_{fl}", -314.48, +1, 380.96, 391.62, z0, z1,
                        [(382.2, 384.6), (386.0, 388.4)], wz0, wz1, MATS["brick_south"], frosted_set=(1,) if fl in ("F1", "F2") else ())
    # South Wall returns & South Rear Tail Pavilion (X in [-322.48, -316.21], Y in [376.47, 380.96]; high frosted privacy windows on F1/F2 restrooms!)
    make_box(coll, "Ext_SouthStepW", -326.18, -322.50, 380.96, 381.30, 0.00, Z_EAVE_SOUTH, MATS["brick_south"], 0.5)
    make_box(coll, "Ext_SouthStepE", -316.19, -314.82, 380.96, 381.30, 0.00, Z_EAVE_SOUTH, MATS["brick_south"], 0.5)
    for fl, z0, z1, wz0, wz1, fr in (("F1", 0.00, 3.74, 2.05, 3.15, (0, 1)), ("F2", 3.75, 7.14, 5.75, 6.70, (0, 1)), ("F3", 7.15, Z_EAVE_SOUTH, 7.95, 9.30, ())):
        _punched_wall_y(coll, f"Ext_TailS_{fl}", 376.47, -1, -322.48, -316.21, z0, z1, [(-321.2, -319.6), (-319.0, -317.4)], wz0, wz1, MATS["brick_south"], frosted_set=fr)
    make_box(coll, "Ext_TailW", -322.48, -322.14, 376.82, 380.94, 0.00, Z_EAVE_SOUTH, MATS["brick_south"], 0.5)
    make_box(coll, "Ext_TailE", -316.55, -316.21, 376.82, 380.94, 0.00, Z_EAVE_SOUTH, MATS["brick_south"], 0.5)


def _build_clay_tile_roofs_and_dormers(coll):
    """Signature terracotta-red Spanish clay barrel-tile jerkinhead roofs (hollow skirt + upper cap so Level 3
    is 100% clear & sunlit with ZERO clay-tile pokes!), central 6-pane shed dormer, twin North dormers, and South skylight ridge!"""
    # 1A. Upper Main Historic N-S Terracotta Clay-Tile Jerkinhead Roof (Z = 10.68..13.70, cleanly ABOVE L3 ceiling 10.35!)
    make_hip_roof(coll, "Ext_Roof_MainUpper", -327.20, -317.30, 393.15, 415.40, 10.68, Z_RIDGE_MAIN, inset_x=4.85, inset_y=3.10, mat=MATS["clay_tile"], uv_scale=0.65)
    # 1B. Hollow Lower Roof Skirts (Z = 8.86..10.68, 0.22 m sloped shells completely OUTSIDE Level 3 interior!)
    # East continuous sloped skirt (cleanly clear of SkirtN, SkirtS, NorthDormer1 & South wing ceiling!)
    make_extrude_y(coll, "Ext_Roof_SkirtE", 393.36, 415.16, [
        (-314.95, 8.86), (-314.95, 9.08), (-317.30, 10.68), (-317.52, 10.68), (-315.17, 8.86)
    ], MATS["clay_tile"], 0.65)
    # North sloped skirt cleanly split around NWBay, twin North dormers & central North chimney!
    for idx, (nx0, nx1) in enumerate(((-327.18, -326.32), (-323.28, -322.38), (-320.82, -319.92), (-316.88, -315.40))):
        make_extrude_x(coll, f"Ext_Roof_SkirtN{idx}", nx0, nx1, [
            (417.15, 8.86), (417.15, 9.08), (415.40, 10.68), (415.18, 10.68), (416.93, 8.86)
        ], MATS["clay_tile"], 0.65)
    # South sloped skirt transitioning from main manor down to South addition roof (Y: 391.45 -> 393.15)
    make_extrude_x(coll, "Ext_Roof_SkirtS", -327.18, -317.56, [
        (391.45, 9.68), (391.45, 9.88), (393.15, 10.68), (393.35, 10.68), (391.65, 9.68)
    ], MATS["clay_tile"], 0.65)
    # 2. Twin Projecting West Jerkinhead Gables (NW Bay & Center-West Bay, Z = 10.66..12.68, cleanly ABOVE L3 ceiling 10.35!)
    make_hip_roof(coll, "Ext_Roof_NWBay", -331.05, -327.22, 407.90, 417.05, 10.66, 12.68, inset_x=1.60, inset_y=4.45, mat=MATS["clay_tile"], uv_scale=0.65)
    make_hip_roof(coll, "Ext_Roof_CWBay", -330.98, -327.22, 391.48, 400.78, 10.66, 12.68, inset_x=1.60, inset_y=4.55, mat=MATS["clay_tile"], uv_scale=0.65)
    # Side stucco walls closing NW & CW attic bays (Z = 8.86..10.65) so zero exterior gaps show
    make_box(coll, "Ext_NWBay_AtticN", -330.60, -327.58, 416.10, 416.40, Z_EAVE_MAIN + GAP, 10.65, MATS["stucco"])
    make_box(coll, "Ext_NWBay_AtticS", -330.60, -327.58, 408.50, 408.80, Z_EAVE_MAIN + GAP, 10.65, MATS["stucco"])
    make_box(coll, "Ext_CWBay_AtticN", -330.52, -327.58, 399.84, 400.14, Z_EAVE_MAIN + GAP, 10.65, MATS["stucco"])
    make_box(coll, "Ext_CWBay_AtticS", -330.52, -327.58, 392.10, 392.40, Z_EAVE_MAIN + GAP, 10.65, MATS["stucco"])
    # Eave skirts wrapping NW & CW bays below stucco gable level
    make_box(coll, "Ext_Eave_NWBay", -331.02, -330.64, 407.92, 417.02, Z_EAVE_MAIN - 0.14, Z_EAVE_MAIN + 0.04, MATS["timber"])
    make_box(coll, "Ext_Eave_CWBay", -330.95, -330.56, 391.50, 400.74, Z_EAVE_MAIN - 0.14, Z_EAVE_MAIN + 0.04, MATS["timber"])
    # 3. East Projecting Wing Terracotta Clay-Tile Jerkinhead Roof (cleanly East of SouthE wall!)
    make_hip_roof(coll, "Ext_Roof_EastWing", -314.44, -311.72, 391.64, 400.96, Z_EAVE_MAIN + GAP, 11.25, inset_x=1.25, inset_y=4.55, mat=MATS["clay_tile"], uv_scale=0.65)

    # 4. Signature Wide 6-Pane Central West Shed Dormer (Y in [401.0, 407.6], Z = 9.05..10.45, gsv_02..03!)
    dm_bays = [(401.3 + i * 1.02, 402.2 + i * 1.02) for i in range(6)]
    _punched_wall_x(coll, "Ext_WestDormer", -328.95, -1, 401.00, 407.60, 9.05, 10.45, dm_bays, 9.20, 10.25, MATS["timber"], depth=0.22)
    make_box(coll, "Ext_WestDormer_Roof", -329.22, -327.22, 400.85, 407.75, 10.50, 10.68, MATS["clay_tile"], 0.65)
    make_box(coll, "Ext_WestDormer_S", -328.72, -327.26, 401.00, 401.18, 9.05, 10.34, MATS["timber"])
    make_box(coll, "Ext_WestDormer_N", -328.72, -327.26, 407.42, 407.60, 9.05, 10.34, MATS["timber"])
    # Lower apron under West dormer (cleanly outside dormer liner!)
    make_box(coll, "Ext_WestDormer_Apron", -328.95, -328.73, 400.95, 407.65, Z_EAVE_MAIN + GAP, 9.04, MATS["clay_tile"], 0.65)

    # 5. Twin Symmetrical North Roof Dormers flanking North Chimney (gsv_05..06!)
    for idx, (dx0, dx1) in enumerate(((-326.1, -323.5), (-319.7, -317.1))):
        _punched_wall_y(coll, f"Ext_NorthDormer{idx}", 417.05, +1, dx0, dx1, 9.10, 10.55, [(dx0 + 0.35, dx1 - 0.35)], 9.28, 10.32, MATS["timber"], depth=0.22)
        make_box(coll, f"Ext_NorthDormerRoof{idx}", dx0 - 0.18, dx1 + 0.18, 415.42, 417.28, 10.56, 10.74, MATS["clay_tile"], 0.65)
        make_box(coll, f"Ext_NorthDormerW{idx}", dx0, dx0 + 0.18, 415.42, 416.82, 9.10, 10.55, MATS["timber"])
        make_box(coll, f"Ext_NorthDormerE{idx}", dx1 - 0.18, dx1, 415.42, 416.82, 9.10, 10.55, MATS["timber"])
        make_box(coll, f"Ext_NorthDormerApron{idx}", dx0, dx1, 416.36, 417.05, Z_EAVE_MAIN + GAP, 9.09, MATS["clay_tile"], 0.65)

    # 6. South 3-Story Wing Patina/Red Standing-Seam Roof + Peaked Central Glass Skylight Ridge (esri_z20 + LiDAR 11.09 m!)
    make_box(coll, "Ext_SouthRoof_W", -326.80, -321.55, 380.80, 391.42, Z_EAVE_SOUTH + GAP, 10.35, MATS["copper_patina"], 0.5)
    make_box(coll, "Ext_SouthRoof_E", -318.45, -314.20, 380.80, 391.42, Z_EAVE_SOUTH + GAP, 10.35, MATS["copper_patina"], 0.5)
    # Peaked central N-S glass skylight ridge (X in [-321.5, -318.5], Y in [381.4, 391.2], Z = 10.36..11.12!)
    make_extrude_y(coll, "Ext_Skylight_RidgeBeam", 381.30, 391.30, [(-320.08, 11.06), (-319.92, 11.06), (-319.92, 11.16), (-320.08, 11.16)], MATS["bronze_dark"])
    make_extrude_y(coll, "Ext_Skylight_SlopeW", 381.35, 391.25, [(-321.52, 10.36), (-320.08, 11.08), (-320.08, 11.13), (-321.52, 10.41)], MATS["clear_glass"])
    make_extrude_y(coll, "Ext_Skylight_SlopeE", 381.35, 391.25, [(-319.92, 11.08), (-318.48, 10.36), (-318.48, 10.41), (-319.92, 11.13)], MATS["clear_glass"])
    # 3 small stainless attic exhaust vents along South wing roof (gsv_03..04!)
    for v_i, vy in enumerate((383.2, 386.6, 389.8)):
        make_cyl(coll, f"Ext_SouthVent_{v_i}", -324.2, vy, 10.36, 10.78, 0.24, 0.20, 12, MATS["steel"])
    # South Rear Tail Hipped Clay-Tile Roof (LiDAR 11.16 m!)
    make_hip_roof(coll, "Ext_Roof_SouthTail", -322.85, -315.85, 376.12, 380.78, Z_EAVE_SOUTH + GAP, 11.20, inset_x=3.30, inset_y=2.20, mat=MATS["clay_tile"], uv_scale=0.65)


def _add_branching_tree(coll, name, xc, yc, trunk_h, crown_r, leaf_mat, seed=1, z_base=0.0):
    """Organic branching woody skeleton + dense multi-frond foliage (ZERO spheres!)."""
    rng = random.Random(seed)
    me_w = bpy.data.meshes.new(f"{name}_Wood")
    bm_w = bmesh.new()

    def add_seg(p0, p1, r0, r1, segs=7):
        w0, w1 = Vector(p0), Vector(p1)
        dv = w1 - w0
        if dv.length < 1e-4:
            return
        za = dv.normalized()
        ref = Vector((0, 0, 1)) if abs(za.z) < 0.95 else Vector((1, 0, 0))
        xa = ref.cross(za).normalized(); ya = za.cross(xa).normalized()
        v0s, v1s = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            v0s.append(bm_w.verts.new(w0 + (xa * ca + ya * sa) * r0))
            v1s.append(bm_w.verts.new(w1 + (xa * ca + ya * sa) * r1))
        bm_w.faces.new(list(reversed(v0s))); bm_w.faces.new(v1s)
        for i in range(segs):
            j = (i + 1) % segs
            bm_w.faces.new([v0s[i], v0s[j], v1s[j], v1s[i]])

    add_seg((xc, yc, z_base), (xc, yc, z_base + trunk_h), 0.14 if crown_r > 1.2 else 0.06, 0.06 if crown_r > 1.2 else 0.025, 8)
    anchors = []
    for b in range(7):
        ang = 2.0 * math.pi * b / 7 + rng.uniform(-0.2, 0.2)
        ll = crown_r * rng.uniform(0.7, 1.0)
        z0 = z_base + trunk_h * rng.uniform(0.55, 0.88)
        z1 = z_base + trunk_h + crown_r * rng.uniform(0.3, 0.85)
        pe = (xc + math.cos(ang) * ll, yc + math.sin(ang) * ll, z1)
        add_seg((xc, yc, z0), pe, 0.045, 0.016, 6)
        anchors.append((pe, crown_r * 0.45))
        for sub in (-0.5, 0.5):
            sa = ang + sub
            ps = (pe[0] + math.cos(sa) * crown_r * 0.4, pe[1] + math.sin(sa) * crown_r * 0.4, z1 + rng.uniform(0.15, 0.4))
            add_seg(pe, ps, 0.018, 0.008, 5)
            anchors.append((ps, crown_r * 0.40))
    anchors.append(((xc, yc, z_base + trunk_h + crown_r * 0.88), crown_r * 0.45))
    bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
    bm_w.to_mesh(me_w); bm_w.free()
    ow = bpy.data.objects.new(f"{name}_Wood", me_w)
    ow.data.materials.append(MATS["bark"])
    link_obj(ow, coll)

    me = bpy.data.meshes.new(f"{name}_Leaves")
    bm = bmesh.new()
    for (au, av, az), rad in anchors:
        for _ in range(18):
            ang = rng.uniform(0, 2.0 * math.pi)
            tilt = rng.uniform(-0.7, 0.7)
            dist = rng.uniform(0.05, max(0.25, rad * 0.9))
            cu, cv, cz = au + math.cos(ang) * dist, av + math.sin(ang) * dist, az + rng.uniform(-rad * 0.4, rad * 0.45)
            fw, fl = rng.uniform(0.20, 0.34), rng.uniform(0.30, 0.50)
            ca, sa, st = math.cos(ang), math.sin(ang), math.sin(tilt)
            pts = [
                (cu - ca * fl * 0.45, cv - sa * fl * 0.45, cz - st * fl * 0.3),
                (cu - sa * fw * 0.5, cv + ca * fw * 0.5, cz + 0.06),
                (cu + ca * fl * 0.55, cv + sa * fl * 0.55, cz + st * fl * 0.32),
                (cu + sa * fw * 0.5, cv - ca * fw * 0.5, cz - 0.05),
            ]
            bm.faces.new([bm.verts.new(Vector(p)) for p in pts])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ol = bpy.data.objects.new(f"{name}_Leaves", me)
    ol.data.materials.append(leaf_mat)
    link_obj(ol, coll)


def _add_double_sided_flag(coll, name, px, py, z_top, w, h, mat, dx=1.0, dy=0.0):
    """Double-sided forward-reading flag cleanly attached to left hoist at (px, py)."""
    # Front face (hoist at p0, fly at p1) & back face offset 1.2cm so BOTH sides read forward!
    nx, ny = -dy * 0.008, dx * 0.008
    p0_f = (px + nx, py + ny, z_top - h)
    p1_f = (px + dx * w + nx, py + dy * w + ny, z_top - h)
    make_textured_panel(coll, f"{name}_F", p0_f, p1_f, (p1_f[0], p1_f[1], z_top), (p0_f[0], p0_f[1], z_top), mat)
    p0_b = (px - nx, py - ny, z_top - h)
    p1_b = (px + dx * w - nx, py + dy * w - ny, z_top - h)
    make_textured_panel(coll, f"{name}_B", p1_b, p0_b, (p0_b[0], p0_b[1], z_top), (p1_b[0], p1_b[1], z_top), mat)


def _build_site_and_grounds(coll):
    """690 Waldron St. terraced lawn (strictly Y >= 375.60 -> 3.8 m clear of Acacia!), 3-tier stone
    retaining wall, curving brick walkway, NW limestone monument sign + 3 flagpoles, SW sand volleyball court & trees!"""
    # Parcel ground lawn strictly inside X in [-342.4, -311.2], Y in [375.6, 422.4]
    make_box(coll, "Site_Lawn_West", -342.02, -330.65, 375.60, 422.36, -0.05, 0.00, MATS["grass"])
    make_box(coll, "Site_Lawn_North", -330.64, -311.20, 421.95, 422.36, -0.05, 0.00, MATS["grass"])
    make_box(coll, "Site_Alley_East", -312.10, -311.20, 375.60, 421.94, -0.05, 0.00, MATS["asphalt"])
    make_box(coll, "Site_Drive_South", -330.64, -312.11, 375.60, 376.45, -0.05, 0.00, MATS["asphalt"])
    # 3-Tier Stepped Brown Stone Retaining Wall along Waldron St. & Stadium Ave. (non-overlapping 0.13m tiers!)
    for t_i in range(3):
        make_box(coll, f"Site_RetWall_W{t_i}", -342.45 + t_i * 0.14, -342.32 + t_i * 0.14, 375.60, 422.40, -0.05, 0.16 + t_i * 0.14, MATS["retaining_stone"], 0.8)
        make_box(coll, f"Site_RetWall_N{t_i}", -342.00, -311.20, 422.38 + t_i * 0.14, 422.51 + t_i * 0.14, -0.05, 0.16 + t_i * 0.14, MATS["retaining_stone"], 0.8)

    # Winding S-Curved Red-Brick Front Walkway from Entry Steps out to Waldron St. (gsv_03, esri_z20!)
    n_seg = 10
    for i in range(n_seg):
        t0, t1 = i / n_seg, (i + 1) / n_seg
        x0, x1 = -341.98 + t0 * 10.50, -341.98 + t1 * 10.50
        y0 = 402.0 + 2.30 * (0.5 - 0.5 * math.cos(t0 * math.pi))
        y1 = 402.0 + 2.30 * (0.5 - 0.5 * math.cos(t1 * math.pi))
        make_prism(coll, f"Site_WalkSeg{i}", [(x0, y0 - 0.90), (x1, y1 - 0.90), (x1, y1 + 0.90), (x0, y0 + 0.90)], 0.004, 0.045, MATS["walk_brick"], 1.0)

    # NW Corner Carved Indiana Limestone Monument Sign (gsv_01!)
    make_box(coll, "Site_MonBase", -340.60, -338.10, 417.50, 418.25, 0.004, 0.36, MATS["brick_dark"], 0.8)
    make_box(coll, "Site_MonStone", -340.45, -338.25, 417.62, 418.13, 0.365, 1.82, MATS["limestone"])
    make_box(coll, "Site_MonCap", -340.55, -338.15, 417.56, 418.19, 1.825, 1.94, MATS["limestone"])
    make_textured_panel(coll, "Site_MonFaceN", (-338.32, 418.138, 0.44), (-340.38, 418.138, 0.44),
                        (-340.38, 418.138, 1.76), (-338.32, 418.138, 1.76), MATS["tex_monument"])
    make_textured_panel(coll, "Site_MonFaceW", (-340.38, 417.612, 0.44), (-338.32, 417.612, 0.44),
                        (-338.32, 417.612, 1.76), (-340.38, 417.612, 1.76), MATS["tex_monument"])

    # 3 Tall Brushed-Aluminum Flagpoles: US Flag, Indiana State Flag & SigEp Purple-Red-Gold Flag (gsv_01!)
    poles = [(-339.4, 415.6, 8.8, MATS["tex_flag_us"], "US"),
             (-339.4, 413.8, 7.6, MATS["tex_flag_in"], "IN"),
             (-339.4, 412.0, 7.6, MATS["tex_flag_spe"], "SPE")]
    for px, py, ph, fmat, flbl in poles:
        make_cyl(coll, f"Site_FlagBase_{flbl}", px, py, 0.004, 0.25, 0.16, 0.14, 12, MATS["concrete"])
        make_cyl(coll, f"Site_FlagPole_{flbl}", px, py, 0.255, ph, 0.048, 0.028, 12, MATS["steel"])
        make_sphere(coll, f"Site_FlagFin_{flbl}", px, py, ph + 0.08, 0.075, MATS["brass"])
        _add_double_sided_flag(coll, f"Site_Flag_{flbl}", px + 0.05, py, ph - 0.18, 1.65, 1.00, fmat, dx=1.0, dy=0.0)

    # Iconic SW Sand Volleyball Court w/ Twin Crimson Steel Poles & Crisp White Net (gsv_03..04, esri_z20!)
    make_box(coll, "Site_VolleySand", -339.40, -332.40, 381.40, 392.40, 0.004, 0.05, MATS["sand"], 0.6)
    for vx in (-339.15, -332.65):
        make_cyl(coll, f"Site_VolleyPole_{vx:.1f}", vx, 386.90, 0.055, 2.75, 0.055, mat=MATS["door_red"])
    make_box(coll, "Site_VolleyNetTop", -339.08, -332.72, 386.88, 386.92, 2.38, 2.44, MATS["porcelain"])
    make_box(coll, "Site_VolleyNetBot", -339.08, -332.72, 386.88, 386.92, 1.56, 1.60, MATS["porcelain"])
    for k in range(11):
        nx = -338.80 + k * 0.58
        make_box(coll, f"Site_VolleyMesh_{k}", nx - 0.008, nx + 0.008, 386.89, 386.91, 1.605, 2.375, MATS["porcelain"])

    # Signature 690 Waldron Trees: NW Blue Spruce (gsv_01, gsv_05), SW Flowering Redbud (gsv_02..03) & Campus Oaks!
    _add_branching_tree(coll, "Site_BlueSpruce_NW", -333.6, 417.5, 4.4, 2.35, MATS["spruce"], seed=11)
    _add_branching_tree(coll, "Site_Redbud_SW", -331.2, 388.4, 2.2, 1.45, MATS["redbud"], seed=22)
    _add_branching_tree(coll, "Site_Oak_WaldronS", -340.2, 379.5, 4.2, 1.95, MATS["leaf_1"], seed=33)
    # Grounded foundation boxwood shrubs along NW & SW bays
    for idx, (sx, sy) in enumerate(((-332.2, 411.5), (-332.2, 414.5), (-332.2, 394.5), (-332.2, 397.8), (-337.2, 417.8))):
        _add_branching_tree(coll, f"Site_Shrub_{idx}", sx, sy, 0.38, 0.55, MATS["leaf_2"], seed=50 + idx)


def build_exterior(coll):
    _build_main_historic_shell(coll)
    _build_clay_tile_roofs_and_dormers(coll)
    _build_site_and_grounds(coll)
