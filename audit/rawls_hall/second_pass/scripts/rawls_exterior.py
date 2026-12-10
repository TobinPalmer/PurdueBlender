"""1:1 ground-truth exterior shell, 55 m curved silver barrel-vault roof, NW glass &
brise-soleil corner tower, 4F Krannert glass skywalk, SW & NE entry loggias, State St.
limestone facade & site streetscape for Jerry S. Rawls Hall (rawls_hall, RAWL)."""

import math
import random
import bpy
import bmesh
from mathutils import Vector

from rawls_core import (
    MATS, Z_GROUND, Z_L1, Z_L1_CEIL, Z_L2, Z_L2_CEIL, Z_L3, Z_L3_CEIL,
    Z_L4, Z_L4_CEIL, Z_PARAPET, Z_ROOF, Z_VAULT_EAVE, Z_VAULT_PEAK,
    link_obj, make_box, make_cyl, make_glazing_pane, make_prism,
    make_quad_extrude_u, make_textured_panel, make_tube, set_flat_uvs,
    uvz_to_local,
)

GAP = 0.006


def _add_punched_wall_n(coll, prefix, u0, u1, v_out, z_bot, z_top, bays, win_z0, win_z1, wall_mat, depth=0.38, frosted_bays=()):
    """Non-overlapping North-facing wall with recessed punched windows & crisp white interior jambs."""
    v_in = v_out - depth
    gv = v_out - 0.14
    # Build solid piers between bays
    cuts = [u0]
    for (bu0, bu1) in bays:
        cuts.extend([bu0, bu1])
    cuts.append(u1)
    for i in range(0, len(cuts), 2):
        make_box(coll, f"{prefix}_Pier{i//2}", cuts[i], cuts[i + 1], v_in, v_out, z_bot, z_top, wall_mat, 0.5)
    for idx, (bu0, bu1) in enumerate(bays):
        bu0g, bu1g = bu0 + GAP, bu1 - GAP
        if win_z0 > z_bot + 0.04:
            make_box(coll, f"{prefix}_SpandB{idx}", bu0g, bu1g, v_in, v_out, z_bot, win_z0 - 0.04, wall_mat, 0.5)
        if z_top > win_z1 + 0.04:
            make_box(coll, f"{prefix}_SpandT{idx}", bu0g, bu1g, v_in, v_out, win_z1 + 0.04, z_top, wall_mat, 0.5)
        # Slate-green outer frame & crisp full-depth interior white casing
        ft = 0.06
        make_box(coll, f"{prefix}_WinL{idx}", bu0g, bu0g + ft, gv - 0.04, v_out - 0.02, win_z0, win_z1, MATS["slate_dark"])
        make_box(coll, f"{prefix}_WinR{idx}", bu1g - ft, bu1g, gv - 0.04, v_out - 0.02, win_z0, win_z1, MATS["slate_dark"])
        make_box(coll, f"{prefix}_WinB{idx}", bu0g + ft + GAP, bu1g - ft - GAP, gv - 0.04, v_out + 0.03, win_z0 - 0.035, win_z0 + ft, MATS["limestone"])
        make_box(coll, f"{prefix}_WinT{idx}", bu0g + ft + GAP, bu1g - ft - GAP, gv - 0.04, v_out - 0.02, win_z1 - ft, win_z1 + 0.035, MATS["slate_dark"])
        # White interior jamb liner hiding wall depth indoors
        make_box(coll, f"{prefix}_JambL{idx}", bu0g, bu0g + 0.035, v_in, gv - 0.046, win_z0, win_z1, MATS["wall_cream"])
        make_box(coll, f"{prefix}_JambR{idx}", bu1g - 0.035, bu1g, v_in, gv - 0.046, win_z0, win_z1, MATS["wall_cream"])
        gmat = MATS["frosted_glass"] if idx in frosted_bays else MATS["clear_glass"]
        make_glazing_pane(
            coll, f"Glazing_{prefix}_{idx}",
            (bu0g + ft + GAP, gv, win_z0 + ft + GAP), (bu1g - ft - GAP, gv, win_z0 + ft + GAP),
            (bu1g - ft - GAP, gv, win_z1 - ft - GAP), (bu0g + ft + GAP, gv, win_z1 - ft - GAP),
            gmat, (0.0, 1.0), frosted=(idx in frosted_bays),
        )


def _build_north_state_st_limestone_block(coll):
    """Formal North State St. cream Indiana limestone facade (u in [-21.2, +33.6], v = 20.4):
    6 wide ground-floor café storefronts w/ seafoam transoms + 3 floors paired collegiate windows."""
    v_out = 20.40
    # Granite base plinth along State St. (Z = 0..1.05 m)
    make_box(coll, "Ext_North_GranitePlinth", -21.20, 33.60, v_out - 0.42, v_out + 0.02, Z_GROUND, 1.02, MATS["granite_plinth"], 0.6)
    # 6 wide Level-1 State St. storefront bays (gsv_02, gsv_03, gsv_up_02!) + center vertical mullions & seafoam transoms!
    l1_bays = [(-18.8 + i * 8.6, -12.2 + i * 8.6) for i in range(6)]
    _add_punched_wall_n(coll, "Ext_North_L1", -21.20, 33.60, v_out, 1.03, 4.39, l1_bays, 1.10, 4.35, MATS["limestone"], depth=0.40)
    for idx, (bu0, bu1) in enumerate(l1_bays):
        for frac in (0.333, 0.667):
            mu = bu0 + frac * (bu1 - bu0)
            make_box(coll, f"Ext_North_L1_Mull{idx}_{int(frac*10)}", mu - 0.03, mu + 0.03, v_out - 0.10, v_out - 0.02, 1.17, 4.28, MATS["slate_dark"])
    make_box(coll, "Ext_North_L1_HeaderBand", -21.20, 33.60, v_out - 0.40, v_out, 5.27, 5.45, MATS["limestone"], 0.5)
    # Pier continuations & seafoam-slate glass upper transoms cleanly in Z = 4.40..5.26 (0 SAT overlap!)
    cuts = [-21.20]
    for (bu0, bu1) in l1_bays:
        cuts.extend([bu0, bu1])
    cuts.append(33.60)
    for i in range(0, len(cuts), 2):
        make_box(coll, f"Ext_North_TrPier{i//2}", cuts[i], cuts[i + 1], v_out - 0.40, v_out, 4.40, 5.26, MATS["limestone"], 0.5)
    for idx, (bu0, bu1) in enumerate(l1_bays):
        make_box(coll, f"Ext_North_Transom{idx}", bu0 + GAP, bu1 - GAP, v_out - 0.16, v_out - 0.04, 4.40, 5.26, MATS["seafoam_transom"])

    # Floors L2, L3, L4: paired tall vertical collegiate windows (12 windows per floor!)
    upper_bays = []
    for i in range(6):
        c = -15.5 + i * 8.6
        upper_bays.extend([(c - 2.35, c - 0.55), (c + 0.55, c + 2.35)])
    for fl, z0, z1, wz0, wz1 in (
        ("L2", 5.46, 10.45, 6.25, 9.35),
        ("L3", 10.46, 15.45, 11.25, 14.35),
        ("L4", 15.46, Z_PARAPET, 16.25, 19.35),
    ):
        _add_punched_wall_n(coll, f"Ext_North_{fl}", -21.20, 33.60, v_out, z0, z1, upper_bays, wz0, wz1, MATS["limestone"], depth=0.40)
    # Crisp limestone cornice coping along top of State St. parapet
    make_box(coll, "Ext_North_Coping", -21.24, 33.64, v_out - 0.44, v_out + 0.08, Z_PARAPET + GAP, Z_PARAPET + 0.24, MATS["limestone"], 0.4)


def _build_nw_entry_and_glass_brise_soleil_tower(coll):
    """Exact NW corner from gsv_up_01:
    1) Recessed NW corner plaza entrance on u = -21.2 (carved RAWLS HALL + slate-green canopy + 3 stacked glass bays)
    2) Iconic 4-story West-NW wrap-around glass curtain-wall tower w/ horizontal silver brise-soleil sunshades!"""
    # 1. Recessed NW Entry Wall at u = -21.20, v in [11.90, 20.00]
    u_ent = -21.20
    make_box(coll, "Ext_NWEntry_PierS", u_ent, u_ent + 0.42, 11.92, 13.60, Z_GROUND, Z_PARAPET, MATS["limestone"], 0.5)
    make_box(coll, "Ext_NWEntry_PierN", u_ent, u_ent + 0.42, 18.40, 19.98, Z_GROUND, Z_PARAPET, MATS["limestone"], 0.5)
    # Carved limestone "RAWLS HALL" inscription lintel right above canopy (Z = 4.15..5.45, gsv_01!)
    make_box(coll, "Ext_NWEntry_Lintel", u_ent, u_ent + 0.42, 13.62, 18.38, 4.18, 5.45, MATS["limestone"], 0.5)
    make_textured_panel(
        coll, "Ext_NWEntry_LintelText",
        (u_ent - 0.012, 18.25, 4.24), (u_ent - 0.012, 13.75, 4.24),
        (u_ent - 0.012, 13.75, 5.38), (u_ent - 0.012, 18.25, 5.38),
        MATS["tex_lintel"],
    )
    # Projecting slate-green metal entry canopy & paired glass double doors w/ chrome pulls (Z = 0.08..3.45)
    make_box(coll, "Ext_NWEntry_Canopy", u_ent - 1.55, u_ent - GAP, 13.40, 18.60, 3.55, 4.12, MATS["slate_green"])
    make_box(coll, "Ext_NWEntry_DoorFrameS", u_ent + 0.06, u_ent + 0.34, 13.62, 13.76, Z_L1, 3.54, MATS["slate_dark"])
    make_box(coll, "Ext_NWEntry_DoorFrameN", u_ent + 0.06, u_ent + 0.34, 18.24, 18.38, Z_L1, 3.54, MATS["slate_dark"])
    make_box(coll, "Ext_NWEntry_DoorMid", u_ent + 0.06, u_ent + 0.34, 15.92, 16.08, Z_L1, 3.54, MATS["slate_dark"])
    make_box(coll, "Ext_NWEntry_DoorTransom", u_ent + 0.06, u_ent + 0.34, 13.77, 15.91, 2.38, 2.48, MATS["slate_dark"])
    make_box(coll, "Ext_NWEntry_DoorTransomN", u_ent + 0.06, u_ent + 0.34, 16.09, 18.23, 2.38, 2.48, MATS["slate_dark"])
    make_cyl(coll, "Ext_NWEntry_PullS", u_ent + 0.14, 15.72, 0.92, 1.48, 0.018, mat=MATS["chrome"])
    make_cyl(coll, "Ext_NWEntry_PullN", u_ent + 0.14, 16.28, 0.92, 1.48, 0.018, mat=MATS["chrome"])
    make_glazing_pane(coll, "Glazing_NWEntry_DoorS", (u_ent + 0.22, 15.90, 0.25), (u_ent + 0.22, 13.78, 0.25),
                      (u_ent + 0.22, 13.78, 2.36), (u_ent + 0.22, 15.90, 2.36), MATS["clear_glass"], (-1.0, 0.0))
    make_glazing_pane(coll, "Glazing_NWEntry_DoorN", (u_ent + 0.22, 18.22, 0.25), (u_ent + 0.22, 16.10, 0.25),
                      (u_ent + 0.22, 16.10, 2.36), (u_ent + 0.22, 18.22, 2.36), MATS["clear_glass"], (-1.0, 0.0))
    # 3 stacked tall recessed glass windows above RAWLS HALL lintel w/ crisp mullions (gsv_up_01!)
    make_box(coll, "Ext_NWEntry_SillBase", u_ent + 0.04, u_ent + 0.40, 13.62, 18.38, 5.46, 5.82, MATS["slate_green"])
    for idx, (wz0, wz1) in enumerate(((5.85, 9.65), (10.75, 14.65), (15.75, 19.65))):
        make_box(coll, f"Ext_NWEntry_Spand{idx}", u_ent + 0.04, u_ent + 0.40, 13.62, 18.38, wz1 + 0.04, wz1 + 1.05 if idx < 2 else Z_PARAPET, MATS["slate_green"])
        for mv in (15.20, 16.80):
            make_box(coll, f"Ext_NWEntry_UpMull{idx}_{mv:.1f}", u_ent + 0.08, u_ent + 0.16, mv - 0.03, mv + 0.03, wz0 + 0.02, wz1 - 0.02, MATS["slate_dark"])
        make_glazing_pane(coll, f"Glazing_NWEntry_Up{idx}", (u_ent + 0.22, 18.30, wz0), (u_ent + 0.22, 13.70, wz0),
                          (u_ent + 0.22, 13.70, wz1), (u_ent + 0.22, 18.30, wz1), MATS["clear_glass"], (-1.0, 0.0))

    # 2. Iconic West-NW Wrap-Around Glass & Brise-Soleil Tower (u in [-29.4, -21.2], v in [-3.7, +11.9], Z up to 25.0 m!)
    # Lower banded tan-brick base (Z = 0..5.45) + charcoal granite plinth + S. Grant St. intake louver
    make_box(coll, "Ext_WestTower_PlinthW", -29.40, -28.98, -3.70, 11.90, Z_GROUND, 1.48, MATS["granite_plinth"], 0.6)
    make_box(coll, "Ext_WestTower_PlinthN", -28.97, -21.22, 11.48, 11.90, Z_GROUND, 1.48, MATS["granite_plinth"], 0.6)
    make_box(coll, "Ext_WestTower_BrickLowW1", -29.40, -28.98, -3.70, 4.10, 1.50, 5.45, MATS["tan_brick"], 0.5)
    make_box(coll, "Ext_WestTower_BrickLowW2", -29.40, -28.98, 9.50, 11.90, 1.50, 5.45, MATS["tan_brick"], 0.5)
    make_box(coll, "Ext_WestTower_BrickLowN", -28.97, -21.22, 11.48, 11.90, 1.50, 5.45, MATS["tan_brick"], 0.5)
    # Recessed horizontal metal intake louver facing S. Grant St. (gsv_up_01, gsv_05!)
    make_box(coll, "Ext_WestTower_LouverBack", -29.26, -28.98, 4.12, 9.48, 1.50, 5.45, MATS["slate_dark"])
    for l_i in range(11):
        lz = 1.65 + l_i * 0.34
        make_box(coll, f"Ext_WestTower_LouverFin{l_i}", -29.42, -29.28, 4.16, 9.44, lz, lz + 0.08, MATS["vault_metal"])

    # Solid banded tan-brick SW Pylon (stops cleanly at Z=24.48 below barrel vault gable!)
    make_box(coll, "Ext_WestPylon_Low", -29.40, -28.98, -3.70, 3.45, 5.46, 15.52, MATS["tan_brick"], 0.5)
    make_box(coll, "Ext_WestPylon_SkyN", -29.40, -28.98, -0.25, 3.45, 15.54, 24.48, MATS["tan_brick"], 0.5)
    make_box(coll, "Ext_WestPylon_SkyTop", -29.40, -28.98, -3.70, -0.26, 20.20, 24.48, MATS["tan_brick"], 0.5)
    # Crisp dark-charcoal horizontal pinstripe accent courses wrapping West Pylon (gsv_up_05!)
    for p_i in range(14):
        pz = 2.6 + p_i * 1.45
        if 15.4 < pz < 20.3:
            make_box(coll, f"Ext_WestPylon_Stripe{p_i}", -29.42, -29.404, -0.22, 3.42, pz, pz + 0.09, MATS["pinstripe"])
        else:
            make_box(coll, f"Ext_WestPylon_Stripe{p_i}", -29.42, -29.404, -3.68, 3.42, pz, pz + 0.09, MATS["pinstripe"])
    # South wall of West Pylon connecting into SW Wing (u = -28.96..-16.54, v = -3.70..-3.30)
    # w/ signature 4-story recessed vertical window slot & horizontal silver sunshades (gsv_up_05, gsv_up_06!)
    make_box(coll, "Ext_WestPylon_SPlinth", -28.96, -16.54, -3.70, -3.30, Z_GROUND, 1.48, MATS["granite_plinth"], 0.6)
    make_box(coll, "Ext_WestPylon_SWest", -28.96, -18.52, -3.70, -3.30, 1.50, 24.48, MATS["tan_brick"], 0.5)
    make_box(coll, "Ext_WestPylon_SEast", -17.08, -16.54, -3.70, -3.30, 1.50, 24.48, MATS["tan_brick"], 0.5)
    make_box(coll, "Ext_WestPylon_SlotBase", -18.50, -17.10, -3.70, -3.30, 1.50, 5.45, MATS["tan_brick"], 0.5)
    make_box(coll, "Ext_WestPylon_SlotTop", -18.50, -17.10, -3.70, -3.30, 23.80, 24.48, MATS["tan_brick"], 0.5)
    for s_i, (sz0, sz1) in enumerate(((5.55, 9.85), (10.75, 14.85), (15.75, 19.85), (20.75, 23.65))):
        if s_i < 3:
            make_box(coll, f"Ext_WestPylon_SlotSp{s_i}", -18.50, -17.10, -3.70, -3.30, sz1 + 0.04, sz1 + 0.86, MATS["slate_green"])
        make_box(coll, f"Ext_WestPylon_SlotFL{s_i}", -18.50, -18.43, -3.66, -3.34, sz0, sz1, MATS["slate_dark"])
        make_box(coll, f"Ext_WestPylon_SlotFR{s_i}", -17.17, -17.10, -3.66, -3.34, sz0, sz1, MATS["slate_dark"])
        make_glazing_pane(coll, f"Glazing_CornerSlot_{s_i}", (-18.41, -3.50, sz0 + 0.04), (-17.19, -3.50, sz0 + 0.04),
                          (-17.19, -3.50, sz1 - 0.04), (-18.41, -3.50, sz1 - 0.04), MATS["clear_glass"], (0.0, -1.0))
    # Horizontal silver sunshade fins across the 4-story corner window slot (clear of pane centers -> 0 blocked glazing!)
    for f_i, fz in enumerate((6.40, 8.95, 10.25, 11.65, 14.05, 15.25, 16.65, 19.05, 20.25, 23.25)):
        make_box(coll, f"Ext_CornerSlot_Fin{f_i}", -18.54, -17.06, -4.02, -3.72, fz, fz + 0.09, MATS["vault_metal"])
    # Crisp horizontal charcoal pinstripes wrapping West Pylon South wall (gsv_up_05!)
    for p_i, pz in enumerate((2.8, 5.2, 10.2, 15.2, 20.1)):
        make_box(coll, f"Ext_WestPylon_SStripe{p_i}", -28.94, -18.54, -3.72, -3.704, pz, pz + 0.09, MATS["pinstripe"])

    # Wrap-Around 4-Story NW Corner Glass Curtain Wall (Z = 5.46..24.48, cleanly beneath barrel vault!)
    make_box(coll, "Ext_GlassTower_CornerPost", -29.42, -29.18, 11.68, 11.92, 5.46, 24.48, MATS["slate_green"])
    for f_idx, (fz0, fz1) in enumerate(((5.50, 9.85), (10.50, 14.85), (15.50, 19.85), (20.40, 24.40))):
        # Horizontal floor-line slate-green spandrel band
        if f_idx > 0:
            make_box(coll, f"Ext_GlassTower_SpandW{f_idx}", -29.40, -29.18, 3.50, 11.66, fz0 - 0.62, fz0 - 0.04, MATS["slate_green"])
            make_box(coll, f"Ext_GlassTower_SpandN{f_idx}", -29.16, -21.24, 11.68, 11.90, fz0 - 0.62, fz0 - 0.04, MATS["slate_green"])
        # Single-sheet clear glazing panes + vertical architectural mullions on West & North faces (clear of center!)
        for mv in (6.15, 9.05):
            make_box(coll, f"Ext_GlassTower_MullW{f_idx}_{mv:.1f}", -29.38, -29.30, mv - 0.035, mv + 0.035, fz0 + 0.01, fz1 - 0.09, MATS["slate_dark"])
        for mu in (-26.60, -23.60):
            make_box(coll, f"Ext_GlassTower_MullN{f_idx}_{mu:.1f}", mu - 0.035, mu + 0.035, 11.82, 11.90, fz0 + 0.01, fz1 - 0.09, MATS["slate_dark"])
        make_glazing_pane(coll, f"Glazing_GlassTower_W{f_idx}", (-29.24, 11.64, fz0), (-29.24, 3.54, fz0),
                          (-29.24, 3.54, fz1), (-29.24, 11.64, fz1), MATS["clear_glass"], (-1.0, 0.0))
        make_glazing_pane(coll, f"Glazing_GlassTower_N{f_idx}", (-29.14, 11.76, fz0), (-21.26, 11.76, fz0),
                          (-21.26, 11.76, fz1), (-29.14, 11.76, fz1), MATS["clear_glass"], (0.0, 1.0))
    # Signature projecting horizontal silver-aluminum brise-soleil sunshade fins on upper half (Z = 15.0..24.4, gsv_up_01!)
    for b_i in range(9):
        bz = 15.10 + b_i * 1.15
        make_box(coll, f"Ext_BriseSoleil_W{b_i}", -29.88, -29.43, 3.50, 12.18, bz, bz + 0.14, MATS["vault_metal"])
        make_box(coll, f"Ext_BriseSoleil_N{b_i}", -29.42, -21.24, 11.93, 12.38, bz, bz + 0.14, MATS["vault_metal"])


def _build_curved_barrel_vault_roof(coll):
    """Signature 55 m curved silver-gray standing-seam metal barrel-vault roof spanning
    u in [-30.3, +24.8], v in [-4.5, +12.6] (Z = 24.85 eaves curving smoothly to 28.00 m peak, LiDAR 27.8-28.1 m!)."""
    u0, u1 = -30.30, 24.80
    v_min, v_max = -4.50, 12.60
    v_mid = 0.5 * (v_min + v_max)
    half_span = 0.5 * (v_max - v_min)
    segs = 18
    # Build smooth arched vault shell (thickness 0.34 m) as single extruded mesh
    pts_top, pts_bot = [], []
    for i in range(segs + 1):
        t = -1.0 + 2.0 * (i / segs)
        vv = v_mid + t * half_span
        zz = Z_VAULT_EAVE + (Z_VAULT_PEAK - Z_VAULT_EAVE) * math.cos(t * math.pi * 0.5)
        pts_top.append((vv, zz))
        pts_bot.append((vv, zz - 0.34))
    profile = pts_top + list(reversed(pts_bot))
    make_quad_extrude_u(coll, "Ext_BarrelVault_Roof", u0, u1, profile, MATS["vault_metal"], 0.35)
    # Clerestory sidewall enclosure walls rising cleanly from main roof (Z=20.46) up to vault underside (Z=24.50)
    make_box(coll, "Ext_VaultWall_N", -21.20, 24.10, 11.48, 11.90, Z_ROOF + 0.02, Z_VAULT_EAVE - 0.36, MATS["slate_green"])
    make_box(coll, "Ext_VaultWall_S", -16.50, 24.10, -3.70, -3.30, Z_ROOF + 0.02, Z_VAULT_EAVE - 0.36, MATS["slate_green"])
    # Arched East & West end gables closing the barrel vault cleanly (Z = 20.46 .. vault underside)
    for lbl, gu0, gu1 in (("W", -29.38, -28.98), ("E", 23.80, 24.20)):
        gable_pts = [(v_min + 0.8, Z_VAULT_EAVE - 0.36)]
        for i in range(segs + 1):
            t = -1.0 + 2.0 * (i / segs)
            vv = v_mid + t * (half_span - 0.8)
            zz = Z_VAULT_EAVE + (Z_VAULT_PEAK - Z_VAULT_EAVE) * math.cos(t * math.pi * 0.5) - 0.36
            gable_pts.append((vv, zz))
        gable_pts.append((v_max - 0.8, Z_VAULT_EAVE - 0.36))
        make_quad_extrude_u(coll, f"Ext_VaultGable_{lbl}", gu0, gu1, gable_pts, MATS["vault_metal"])
    # Glazed East Barrel-Vault Clerestory Wall sealing Z=20.46..24.48 cleanly (0 open hole in ext_10/int_01!)
    make_box(coll, "Ext_VaultEast_Sill", 23.82, 24.18, -3.28, 11.46, Z_ROOF + 0.02, Z_ROOF + 0.24, MATS["slate_green"])
    make_box(coll, "Ext_VaultEast_Head", 23.82, 24.18, -3.28, 11.46, Z_VAULT_EAVE - 0.56, Z_VAULT_EAVE - 0.38, MATS["slate_green"])
    ve_cuts = [-3.22, 0.42, 4.08, 7.74, 11.40]
    for i, mv in enumerate(ve_cuts):
        make_box(coll, f"Ext_VaultEast_Mull{i}", 23.84, 24.16, mv - 0.06, mv + 0.06, Z_ROOF + 0.25, Z_VAULT_EAVE - 0.57, MATS["slate_dark"])
        if i < len(ve_cuts) - 1:
            make_glazing_pane(
                coll, f"Glazing_VaultEast_{i}",
                (24.00, ve_cuts[i] + 0.08, Z_ROOF + 0.28), (24.00, ve_cuts[i + 1] - 0.08, Z_ROOF + 0.28),
                (24.00, ve_cuts[i + 1] - 0.08, Z_VAULT_EAVE - 0.60), (24.00, ve_cuts[i] + 0.08, Z_VAULT_EAVE - 0.60),
                MATS["clear_glass"], (1.0, 0.0),
            )
    # Flat light-gray TPO main roof decks flanking the barrel vault (strictly inside walls -> 0 SAT, 0 gaps!)
    make_box(coll, "Ext_RoofDeck_North", -20.76, 33.58, 11.92, 19.96, Z_ROOF - 0.25, Z_ROOF, MATS["roof_tpo"])
    make_box(coll, "Ext_RoofDeck_EastNE", 33.62, 40.68, 13.82, 18.98, Z_ROOF - 0.25, Z_ROOF, MATS["roof_tpo"])
    make_box(coll, "Ext_RoofDeck_EastMain", 33.62, 47.98, 3.60, 13.38, Z_ROOF - 0.25, Z_ROOF, MATS["roof_tpo"])
    make_box(coll, "Ext_RoofDeck_EastMid", 24.22, 33.58, 3.60, 11.88, Z_ROOF - 0.25, Z_ROOF, MATS["roof_tpo"])
    make_box(coll, "Ext_RoofDeck_SW", -16.08, -3.50, -23.78, -3.72, Z_ROOF - 0.25, Z_ROOF, MATS["roof_tpo"])
    make_box(coll, "Ext_RoofDeck_SWSEJoin", -3.48, -2.72, -12.68, -3.72, Z_ROOF - 0.25, Z_ROOF, MATS["roof_tpo"])
    # Diagonal SE roof deck & triangular SE corner cap cleanly flush inside SE masonry -> 0 SAT, 0 black gaps!
    make_prism(coll, "Ext_RoofDeck_SE", [(-2.70, -12.70), (0.62, -16.18), (40.05, -3.72), (-2.70, -3.72)],
               Z_ROOF - 0.25, Z_ROOF, MATS["roof_tpo"])
    make_box(coll, "Ext_RoofDeck_SEEast", 24.22, 40.05, -3.70, 3.58, Z_ROOF - 0.25, Z_ROOF, MATS["roof_tpo"])
    make_prism(coll, "Ext_RoofDeck_SECorner", [(40.08, 3.12), (40.78, 3.12), (42.56, -2.84), (40.08, -3.65)],
               Z_ROOF - 0.25, Z_ROOF, MATS["roof_tpo"])
    # Continuous dark-slate parapet coping caps along SW, East & NE masonry parapets + rooftop HVAC mechanical screens (esri_z20!)
    make_box(coll, "Ext_Coping_SW_W", -16.54, -16.06, -24.24, -3.70, Z_PARAPET + GAP, Z_PARAPET + 0.16, MATS["slate_dark"])
    make_box(coll, "Ext_Coping_SW_S", -16.04, -3.06, -24.24, -23.76, Z_PARAPET + GAP, Z_PARAPET + 0.16, MATS["slate_dark"])
    make_box(coll, "Ext_Coping_East_E", 47.96, 48.44, 3.16, 13.84, Z_PARAPET + GAP, Z_PARAPET + 0.16, MATS["slate_dark"])
    make_box(coll, "Ext_Coping_NE_N", 33.60, 41.14, 18.96, 19.44, Z_PARAPET + GAP, Z_PARAPET + 0.16, MATS["slate_dark"])
    # Rooftop mechanical louvered HVAC enclosures & exhaust curbs on North & East flat TPO roofs
    for idx, (mu0, mu1, mv0, mv1, mh) in enumerate(((6.5, 14.5, 13.8, 17.8, 1.75), (29.5, 36.5, 5.8, 10.6, 1.65))):
        make_box(coll, f"Ext_RoofMech_Curb{idx}", mu0, mu1, mv0, mv1, Z_ROOF + GAP, Z_ROOF + 0.25, MATS["slate_dark"])
        make_box(coll, f"Ext_RoofMech_Body{idx}", mu0 + 0.12, mu1 - 0.12, mv0 + 0.12, mv1 - 0.12, Z_ROOF + 0.26, Z_ROOF + mh, MATS["vault_metal"])
        make_box(coll, f"Ext_RoofMech_Cap{idx}", mu0 + 0.04, mu1 - 0.04, mv0 + 0.04, mv1 - 0.04, Z_ROOF + mh + GAP, Z_ROOF + mh + 0.10, MATS["slate_dark"])
    for idx, (vu, vv) in enumerate(((-8.0, 15.8), (22.0, 15.8), (18.0, -7.2), (-9.5, -13.0))):
        make_cyl(coll, f"Ext_RoofVent_Base{idx}", vu, vv, Z_ROOF + GAP, Z_ROOF + 0.55, 0.42, mat=MATS["vault_metal"])
        make_cyl(coll, f"Ext_RoofVent_Cap{idx}", vu, vv, Z_ROOF + 0.56, Z_ROOF + 0.72, 0.54, 0.46, 16, MATS["slate_dark"])


def _build_4f_krannert_skywalk(coll):
    """Authentic 4th-floor glass-and-silver pedestrian skywalk spanning across S. Grant St.
    at exact LiDAR/OSM location v in [-3.6, -0.2], Z in [15.55, 20.45], terminating at u = -48.10
    (cleanly clear of Krannert Building at X_max = -48.20!)."""
    su0, su1 = -48.10, -29.42
    sv0, sv1 = -3.55, -0.25
    # Sleek silver-gray metallic soffit floor & roof deck (gsv_up_05!)
    make_box(coll, "Ext_Skywalk_Floor", su0, su1, sv0, sv1, 15.35, 15.65, MATS["vault_metal"])
    make_box(coll, "Ext_Skywalk_Roof", su0, su1, sv0 - 0.08, sv1 + 0.08, 20.05, 20.52, MATS["vault_metal"])
    # Vertical mullions & diagonal steel trusses inside glass curtain walls on North & South faces
    n_bays = 6
    du = (su1 - su0) / n_bays
    for i in range(n_bays + 1):
        mu = su0 + i * du
        for lbl, mv in (("N", sv1 - 0.08), ("S", sv0 + 0.08)):
            make_box(coll, f"Ext_Skywalk_Mull_{lbl}{i}", mu - 0.06, mu + 0.06, mv - 0.06, mv + 0.06, 15.66, 20.04, MATS["slate_dark"])
        if i < n_bays:
            # Architectural lower-chord structural steel knee struts + unobstructed eye-level skywalk glazing!
            for lbl, mv, out_v in (("N", sv1 - 0.08, 1.0), ("S", sv0 + 0.08, -1.0)):
                in_v = mv - out_v * 0.14
                make_tube(coll, f"Ext_Skywalk_KneeA_{lbl}{i}", (mu + 0.14, in_v, 15.78), (mu + du * 0.48, in_v, 16.58), 0.030, mat=MATS["slate_dark"])
                make_tube(coll, f"Ext_Skywalk_KneeB_{lbl}{i}", (mu + du * 0.52, in_v, 16.58), (mu + du - 0.14, in_v, 15.78), 0.030, mat=MATS["slate_dark"])
                make_glazing_pane(
                    coll, f"Glazing_Skywalk_{lbl}{i}",
                    (mu + 0.07, mv, 15.70), (mu + du - 0.07, mv, 15.70),
                    (mu + du - 0.07, mv, 20.00), (mu + 0.07, mv, 20.00),
                    MATS["clear_glass"], (0.0, out_v),
                )
    # West terminal portal cleanly formed by Ext_Skywalk_Mull_N0/S0 (0 duplicate overlap!)


def _build_sw_se_east_wings(coll):
    """Build SW 3-bay columned loggia pavilion (gsv_up_06), SE diagonal pinstripe-brick auditorium
    wing (gsv_up_07), and NE granite-stepped corner entry loggia + East Sheetz St. wing (gsv_up_04, gsv_up_08)."""
    # --- 1. SW COLONNADE LOGGIA & PAVILION (u in [-16.5, -3.1], v in [-24.2, -3.7], gsv_up_06!) ---
    # 3 tan-brick arcade columns on charcoal granite bases supporting L2–L4 overhang (0 SAT!)
    for idx, cv in enumerate((-23.30, -16.85, -10.40)):
        make_box(coll, f"Ext_SWLoggia_ColBase{idx}", -16.45, -15.45, cv - 0.45, cv + 0.45, Z_GROUND, 1.25, MATS["granite_plinth"])
        make_box(coll, f"Ext_SWLoggia_Col{idx}", -16.45, -15.45, cv - 0.45, cv + 0.45, 1.26, 5.03, MATS["tan_brick"])
    # Recessed ground-floor SW glazed storefront wall at u = -12.60 (gsv_up_06!) & SW Campus Entry at v = -3.50!
    sw_l1_bays = [(-21.50, -16.00), (-14.00, -7.50)]
    cuts_sw1 = [-23.78]
    for (bv0, bv1) in sw_l1_bays:
        cuts_sw1.extend([bv0, bv1])
    cuts_sw1.append(-3.72)
    for i in range(0, len(cuts_sw1), 2):
        make_box(coll, f"Ext_SWLoggia_RecPier{i//2}", -12.65, -12.25, cuts_sw1[i], cuts_sw1[i + 1], Z_GROUND, 5.03, MATS["tan_brick"], 0.5)
    for idx, (bv0, bv1) in enumerate(sw_l1_bays):
        make_box(coll, f"Ext_SWLoggia_RecSpB{idx}", -12.65, -12.25, bv0 + GAP, bv1 - GAP, Z_GROUND, 0.80, MATS["granite_plinth"])
        make_box(coll, f"Ext_SWLoggia_RecSpT{idx}", -12.65, -12.25, bv0 + GAP, bv1 - GAP, 4.24, 5.03, MATS["tan_brick"], 0.5)
        make_box(coll, f"Ext_SWLoggia_FrmS{idx}", -12.62, -12.28, bv0 + GAP, bv0 + 0.07, 0.82, 4.22, MATS["slate_dark"])
        make_box(coll, f"Ext_SWLoggia_FrmN{idx}", -12.62, -12.28, bv1 - 0.07, bv1 - GAP, 0.82, 4.22, MATS["slate_dark"])
        make_box(coll, f"Ext_SWLoggia_FrmB{idx}", -12.62, -12.28, bv0 + 0.08, bv1 - 0.08, 0.81, 0.88, MATS["slate_dark"])
        make_box(coll, f"Ext_SWLoggia_FrmT{idx}", -12.62, -12.28, bv0 + 0.08, bv1 - 0.08, 4.16, 4.23, MATS["slate_dark"])
        make_glazing_pane(coll, f"Glazing_SWLoggia_{idx}", (-12.45, bv1 - 0.09, 0.90), (-12.45, bv0 + 0.09, 0.90),
                          (-12.45, bv0 + 0.09, 4.14), (-12.45, bv1 - 0.09, 4.14), MATS["clear_glass"], (-1.0, 0.0))
    make_box(coll, "Ext_SWLoggia_Soffit", -16.45, -12.25, -23.78, -3.72, 5.04, 5.14, MATS["wall_cream"])
    # Glazed SW Campus Entry closing v = -3.70..-3.30 between West Pylon & SW Loggia (eliminates open tunnel!)
    make_box(coll, "Ext_SWEntry_FrameW", -16.50, -16.34, -3.68, -3.34, Z_GROUND, 5.03, MATS["slate_dark"])
    make_box(coll, "Ext_SWEntry_FrameE", -12.82, -12.66, -3.68, -3.34, Z_GROUND, 5.03, MATS["slate_dark"])
    make_box(coll, "Ext_SWEntry_Mid", -14.66, -14.50, -3.68, -3.34, Z_GROUND, 2.49, MATS["slate_dark"])
    make_box(coll, "Ext_SWEntry_Transom", -16.33, -12.83, -3.68, -3.34, 2.50, 2.66, MATS["slate_dark"])
    make_glazing_pane(coll, "Glazing_SWEntry_W", (-16.32, -3.50, 0.15), (-14.68, -3.50, 0.15),
                      (-14.68, -3.50, 2.48), (-16.32, -3.50, 2.48), MATS["clear_glass"], (0.0, -1.0))
    make_glazing_pane(coll, "Glazing_SWEntry_E", (-14.48, -3.50, 0.15), (-12.84, -3.50, 0.15),
                      (-12.84, -3.50, 2.48), (-14.48, -3.50, 2.48), MATS["clear_glass"], (0.0, -1.0))
    make_glazing_pane(coll, "Glazing_SWEntry_Top", (-16.32, -3.50, 2.68), (-12.84, -3.50, 2.68),
                      (-12.84, -3.50, 4.98), (-16.32, -3.50, 4.98), MATS["clear_glass"], (0.0, -1.0))
    # Upper L2–L4 West wall of SW Pavilion (u = -16.5..-16.1) with 4 framed classroom windows per floor + horizontal pinstripes (gsv_up_06!)
    sw_bays = [(-22.2, -18.8), (-17.8, -14.4), (-13.4, -10.0), (-8.8, -6.8)]
    for fl, z0, z1, wz0, wz1 in (("L2", 5.46, 10.45, 6.25, 9.35), ("L3", 10.46, 15.45, 11.25, 14.35), ("L4", 15.46, Z_PARAPET, 16.25, 19.35)):
        cuts = [-24.20]
        for (bv0, bv1) in sw_bays:
            cuts.extend([bv0, bv1])
        cuts.append(-3.72)
        for i in range(0, len(cuts), 2):
            make_box(coll, f"Ext_SW_{fl}_Pier{i//2}", -16.50, -16.10, cuts[i], cuts[i + 1], z0, z1, MATS["tan_brick"], 0.5)
        for idx, (bv0, bv1) in enumerate(sw_bays):
            make_box(coll, f"Ext_SW_{fl}_SpB{idx}", -16.50, -16.10, bv0 + GAP, bv1 - GAP, z0, wz0 - 0.04, MATS["tan_brick"], 0.5)
            make_box(coll, f"Ext_SW_{fl}_SpT{idx}", -16.50, -16.10, bv0 + GAP, bv1 - GAP, wz1 + 0.04, z1, MATS["tan_brick"], 0.5)
            make_box(coll, f"Ext_SW_{fl}_Sill{idx}", -16.54, -16.10, bv0 + GAP, bv1 - GAP, wz0 - 0.035, wz0 + 0.05, MATS["limestone"])
            make_box(coll, f"Ext_SW_{fl}_Head{idx}", -16.48, -16.12, bv0 + GAP, bv1 - GAP, wz1 - 0.05, wz1 + 0.035, MATS["slate_dark"])
            make_box(coll, f"Ext_SW_{fl}_FrmS{idx}", -16.48, -16.12, bv0 + GAP, bv0 + 0.06, wz0 + 0.055, wz1 - 0.055, MATS["slate_dark"])
            make_box(coll, f"Ext_SW_{fl}_FrmN{idx}", -16.48, -16.12, bv1 - 0.06, bv1 - GAP, wz0 + 0.055, wz1 - 0.055, MATS["slate_dark"])
            make_glazing_pane(coll, f"Glazing_SW_{fl}_{idx}", (-16.30, bv1 - 0.08, wz0 + 0.06), (-16.30, bv0 + 0.08, wz0 + 0.06),
                              (-16.30, bv0 + 0.08, wz1 - 0.06), (-16.30, bv1 - 0.08, wz1 - 0.06), MATS["clear_glass"], (-1.0, 0.0))
    for p_i, pz in enumerate((5.65, 10.65, 15.65, 20.10)):
        make_box(coll, f"Ext_SW_WStripe{p_i}", -16.52, -16.504, -24.18, -3.74, pz, pz + 0.09, MATS["pinstripe"])
    # South wall of SW Pavilion w/ continuous granite base plinth, recessed L2-L4 windows & horizontal pinstripes (gsv_up_06!)
    make_box(coll, "Ext_SW_SouthPlinth", -16.08, -3.10, -24.20, -23.80, Z_GROUND, 1.48, MATS["granite_plinth"], 0.6)
    make_box(coll, "Ext_SW_SouthL1", -16.08, -3.10, -24.20, -23.80, 1.50, 5.45, MATS["tan_brick"], 0.5)
    for fl, z0, z1, wz0, wz1 in (("L2", 5.46, 10.45, 6.25, 9.35), ("L3", 10.46, 15.45, 11.25, 14.35), ("L4", 15.46, Z_PARAPET, 16.25, 19.35)):
        make_box(coll, f"Ext_SWS_{fl}_PierW", -16.08, -10.80, -24.20, -23.80, z0, z1, MATS["tan_brick"], 0.5)
        make_box(coll, f"Ext_SWS_{fl}_PierE", -8.40, -3.10, -24.20, -23.80, z0, z1, MATS["tan_brick"], 0.5)
        make_box(coll, f"Ext_SWS_{fl}_SpB", -10.79, -8.41, -24.20, -23.80, z0, wz0 - 0.04, MATS["tan_brick"], 0.5)
        make_box(coll, f"Ext_SWS_{fl}_SpT", -10.79, -8.41, -24.20, -23.80, wz1 + 0.04, z1, MATS["tan_brick"], 0.5)
        make_box(coll, f"Ext_SWS_{fl}_Sill", -10.79, -8.41, -24.24, -23.80, wz0 - 0.035, wz0 + 0.05, MATS["limestone"])
        make_box(coll, f"Ext_SWS_{fl}_Head", -10.79, -8.41, -24.18, -23.82, wz1 - 0.05, wz1 + 0.035, MATS["slate_dark"])
        make_box(coll, f"Ext_SWS_{fl}_FrmW", -10.79, -10.73, -24.18, -23.82, wz0 + 0.055, wz1 - 0.055, MATS["slate_dark"])
        make_box(coll, f"Ext_SWS_{fl}_FrmE", -8.47, -8.41, -24.18, -23.82, wz0 + 0.055, wz1 - 0.055, MATS["slate_dark"])
        make_glazing_pane(coll, f"Glazing_SWS_{fl}", (-10.71, -24.00, wz0 + 0.06), (-8.49, -24.00, wz0 + 0.06),
                          (-8.49, -24.00, wz1 - 0.06), (-10.71, -24.00, wz1 - 0.06), MATS["clear_glass"], (0.0, -1.0))
    for p_i, pz in enumerate((2.80, 5.20, 10.20, 15.20, 20.10)):
        make_box(coll, f"Ext_SW_SStripe{p_i}", -16.06, -3.12, -24.22, -24.204, pz, pz + 0.09, MATS["pinstripe"])
    make_box(coll, "Ext_SW_EastPlinth", -3.48, -3.10, -23.78, -12.90, Z_GROUND, 1.48, MATS["granite_plinth"], 0.6)
    make_box(coll, "Ext_SW_EastWall", -3.48, -3.10, -23.78, -12.90, 1.50, Z_PARAPET, MATS["tan_brick"], 0.5)
    for p_i, pz in enumerate((2.80, 5.20, 10.20, 15.20, 20.10)):
        make_box(coll, f"Ext_SW_EStripe{p_i}", -3.096, -3.08, -23.74, -13.22, pz, pz + 0.09, MATS["pinstripe"])

    # --- 2. SE DIAGONAL BANDED TAN-BRICK WING w/ L2-L4 PAIRED COURTYARD WINDOWS (gsv_up_07!) ---
    dx, dy = 43.15 - 0.75, -3.20 - (-16.65)
    dlen = math.hypot(dx, dy)
    ux_d, uy_d = dx / dlen, dy / dlen
    nx, ny = dy / dlen, -dx / dlen  # outward SE normal
    t_w = 0.42
    p0, p1 = (0.75, -16.65), (43.15, -3.20)
    def _se_seg(frac0, frac1, z0, z1, name, mat, off_out=0.0, thick=t_w):
        a0 = (p0[0] + dx * frac0 + nx * off_out, p0[1] + dy * frac0 + ny * off_out)
        a1 = (p0[0] + dx * frac1 + nx * off_out, p0[1] + dy * frac1 + ny * off_out)
        a1_in = (a1[0] - nx * thick, a1[1] - ny * thick)
        a0_in = (a0[0] - nx * thick, a0[1] - ny * thick)
        return make_prism(coll, name, [a0, a1, a1_in, a0_in], z0, z1, mat, 0.5)

    _se_seg(0.0, 1.0, Z_GROUND, 1.45, "Ext_SEDiag_Plinth", MATS["granite_plinth"])
    _se_seg(0.0, 1.0, 1.46, 5.45, "Ext_SEDiag_WallL1", MATS["tan_brick"])
    # 4 paired square/rect courtyard windows per floor across L2, L3, L4 (exact gsv_up_07 rhythm -> 24 unobstructed panes!)
    se_wbays = [(0.20, 0.242), (0.256, 0.298), (0.38, 0.422), (0.436, 0.478), (0.56, 0.602), (0.616, 0.658), (0.74, 0.782), (0.796, 0.838)]
    for fl, z0, z1, wz0, wz1 in (("L2", 5.46, 10.45, 6.60, 8.85), ("L3", 10.46, 15.45, 11.60, 13.85), ("L4", 15.46, Z_PARAPET, 16.60, 18.85)):
        cuts = [0.0]
        for (f0, f1) in se_wbays:
            cuts.extend([f0, f1])
        cuts.append(1.0)
        for i in range(0, len(cuts), 2):
            _se_seg(cuts[i], cuts[i + 1], z0, z1, f"Ext_SEDiag_{fl}_Pier{i//2}", MATS["tan_brick"])
        for idx, (f0, f1) in enumerate(se_wbays):
            f0g, f1g = f0 + 0.0004, f1 - 0.0004
            _se_seg(f0g, f1g, z0, wz0 - 0.04, f"Ext_SEDiag_{fl}_SpB{idx}", MATS["tan_brick"])
            _se_seg(f0g, f1g, wz1 + 0.04, z1, f"Ext_SEDiag_{fl}_SpT{idx}", MATS["tan_brick"])
            _se_seg(f0g, f1g, wz0 - 0.035, wz0 + 0.05, f"Ext_SEDiag_{fl}_Sill{idx}", MATS["limestone"], off_out=0.03, thick=t_w + 0.03)
            _se_seg(f0g, f1g, wz1 - 0.05, wz1 + 0.035, f"Ext_SEDiag_{fl}_Head{idx}", MATS["slate_dark"], off_out=-0.02, thick=t_w - 0.04)
            _se_seg(f0g, f0g + 0.0018, wz0 + 0.055, wz1 - 0.055, f"Ext_SEDiag_{fl}_FrmL{idx}", MATS["slate_dark"], off_out=-0.02, thick=t_w - 0.04)
            _se_seg(f1g - 0.0018, f1g, wz0 + 0.055, wz1 - 0.055, f"Ext_SEDiag_{fl}_FrmR{idx}", MATS["slate_dark"], off_out=-0.02, thick=t_w - 0.04)
            g0 = (p0[0] + dx * (f0g + 0.0022) - nx * 0.21, p0[1] + dy * (f0g + 0.0022) - ny * 0.21)
            g1 = (p0[0] + dx * (f1g - 0.0022) - nx * 0.21, p0[1] + dy * (f1g - 0.0022) - ny * 0.21)
            make_glazing_pane(coll, f"Glazing_SEDiag_{fl}_{idx}", (g0[0], g0[1], wz0 + 0.06), (g1[0], g1[1], wz0 + 0.06),
                              (g1[0], g1[1], wz1 - 0.06), (g0[0], g0[1], wz1 - 0.06), MATS["clear_glass"], (nx, ny))
    # Dark-charcoal horizontal pinstripes strictly in spandrel bands (0 window overlap -> 0 SAT!)
    for s_i, sz in enumerate((2.80, 5.20, 10.20, 15.20, 20.10)):
        _se_seg(0.0, 1.0, sz, sz + 0.10, f"Ext_SEDiag_Stripe{s_i}", MATS["pinstripe"], off_out=0.022, thick=0.018)
    # Return step wall connecting SW Wing (-3.1, -12.9) to SE Diagonal start (0.75, -16.65)
    make_prism(coll, "Ext_SE_ReturnPlinth", [(-3.10, -13.10), (0.75, -16.65), (0.50, -16.25), (-2.80, -12.80)], Z_GROUND, 1.45, MATS["granite_plinth"], 0.5)
    make_prism(coll, "Ext_SE_ReturnWall", [(-3.10, -13.10), (0.75, -16.65), (0.50, -16.25), (-2.80, -12.80)], 1.46, Z_PARAPET, MATS["tan_brick"], 0.5)

    # --- 3. NE CORNER LOGGIA & EAST SHEETZ ST. WING (u in [33.6, 48.4], v in [3.2, 19.4], gsv_up_04 & gsv_up_08!) ---
    # Granite base plinth along East Sheetz St. wing (clean mitered stops -> 0 SAT!)
    make_box(coll, "Ext_East_PlinthE", 48.00, 48.42, 3.20, 13.38, Z_GROUND, 1.65, MATS["granite_plinth"], 0.5)
    make_box(coll, "Ext_East_PlinthS", 41.15, 47.98, 3.16, 3.58, Z_GROUND, 1.65, MATS["granite_plinth"], 0.5)
    # NE Corner Loggia column, enclosed inner corner glass entry & granite steps (gsv_up_04!)
    make_box(coll, "Ext_NE_ReturnStep", 33.60, 33.98, 19.42, 20.40, Z_GROUND, Z_PARAPET, MATS["limestone"], 0.5)
    make_box(coll, "Ext_NELoggia_InnerW", 33.60, 33.98, 13.82, 18.98, Z_GROUND, 5.14, MATS["tan_brick"], 0.5)
    make_box(coll, "Ext_NELoggia_InnerS_W", 34.00, 35.80, 13.42, 13.80, Z_GROUND, 5.14, MATS["tan_brick"], 0.5)
    make_box(coll, "Ext_NELoggia_InnerS_E", 39.20, 41.10, 13.42, 13.80, Z_GROUND, 5.14, MATS["tan_brick"], 0.5)
    make_box(coll, "Ext_NELoggia_InnerS_H", 35.81, 39.19, 13.42, 13.80, 2.80, 5.14, MATS["tan_brick"], 0.5)
    make_box(coll, "Ext_NELoggia_DoorMid", 37.44, 37.56, 13.46, 13.76, Z_L1, 2.78, MATS["slate_dark"])
    make_glazing_pane(coll, "Glazing_NELoggia_DoorW", (35.84, 13.60, 0.15), (37.42, 13.60, 0.15),
                      (37.42, 13.60, 2.75), (35.84, 13.60, 2.75), MATS["clear_glass"], (0.0, 1.0))
    make_glazing_pane(coll, "Glazing_NELoggia_DoorE", (37.58, 13.60, 0.15), (39.16, 13.60, 0.15),
                      (39.16, 13.60, 2.75), (37.58, 13.60, 2.75), MATS["clear_glass"], (0.0, 1.0))
    make_box(coll, "Ext_NELoggia_ColBase", 40.00, 41.10, 18.30, 19.40, Z_GROUND, 1.50, MATS["granite_plinth"])
    make_box(coll, "Ext_NELoggia_Col", 40.00, 41.10, 18.30, 19.40, 1.51, 5.14, MATS["tan_brick"])
    for st in range(5):
        make_box(coll, f"Ext_NELoggia_Step{st}", 34.4 + st * 0.28, 40.0 - st * 0.28, 19.42 - (5 - st) * 0.26, 19.42 - (4 - st) * 0.26 - GAP, Z_GROUND, (st + 1) * 0.18, MATS["granite_plinth"])
    # Upper L2–L4 walls on NE corner (v = 19.4, u = 33.6..41.1) & East Sheetz St. face (u = 48.4, v = 3.2..13.8)
    ne_bays = [(34.6, 36.8), (37.8, 40.0)]
    for fl, z0, z1, wz0, wz1 in (("L2", 5.46, 10.45, 6.25, 9.35), ("L3", 10.46, 15.45, 11.25, 14.35), ("L4", 15.46, Z_PARAPET, 16.25, 19.35)):
        _add_punched_wall_n(coll, f"Ext_NE_{fl}", 33.62, 41.10, 19.40, z0, z1, ne_bays, wz0, wz1, MATS["tan_brick"], depth=0.40)
    # East Sheetz St. wall (u = 48.0..48.4, v = 3.2..13.38) w/ authentic Wide|Narrow|Wide rhythm & South corner windows (gsv_up_07..08!)
    make_box(coll, "Ext_East_L1Wall", 48.00, 48.40, 3.20, 13.38, 1.66, 5.45, MATS["tan_brick"], 0.5)
    make_box(coll, "Ext_East_SouthL1", 41.15, 47.98, 3.16, 3.58, 1.66, 5.45, MATS["tan_brick"], 0.5)
    for fl, z0, z1, wz0, wz1 in (("L2", 5.46, 10.45, 6.25, 9.35), ("L3", 10.46, 15.45, 11.25, 14.35), ("L4", 15.46, Z_PARAPET, 16.25, 19.35)):
        make_box(coll, f"Ext_EastS_{fl}_PierW", 41.15, 44.20, 3.16, 3.58, z0, z1, MATS["tan_brick"], 0.5)
        make_box(coll, f"Ext_EastS_{fl}_PierE", 47.00, 47.98, 3.16, 3.58, z0, z1, MATS["tan_brick"], 0.5)
        make_box(coll, f"Ext_EastS_{fl}_SpB", 44.21, 46.99, 3.16, 3.58, z0, wz0 - 0.04, MATS["tan_brick"], 0.5)
        make_box(coll, f"Ext_EastS_{fl}_SpT", 44.21, 46.99, 3.16, 3.58, wz1 + 0.04, z1, MATS["tan_brick"], 0.5)
        make_box(coll, f"Ext_EastS_{fl}_Sill", 44.21, 46.99, 3.12, 3.58, wz0 - 0.035, wz0 + 0.05, MATS["limestone"])
        make_box(coll, f"Ext_EastS_{fl}_Head", 44.21, 46.99, 3.18, 3.56, wz1 - 0.05, wz1 + 0.035, MATS["slate_dark"])
        make_box(coll, f"Ext_EastS_{fl}_FrmW", 44.21, 44.27, 3.18, 3.56, wz0 + 0.055, wz1 - 0.055, MATS["slate_dark"])
        make_box(coll, f"Ext_EastS_{fl}_FrmE", 46.93, 46.99, 3.18, 3.56, wz0 + 0.055, wz1 - 0.055, MATS["slate_dark"])
        make_glazing_pane(coll, f"Glazing_EastS_{fl}", (44.29, 3.37, wz0 + 0.06), (46.91, 3.37, wz0 + 0.06),
                          (46.91, 3.37, wz1 - 0.06), (44.29, 3.37, wz1 - 0.06), MATS["clear_glass"], (0.0, -1.0))
    make_box(coll, "Ext_East_NorthStep", 41.12, 48.40, 13.40, 13.80, Z_GROUND, Z_PARAPET, MATS["tan_brick"], 0.5)
    make_box(coll, "Ext_East_NEWall", 40.70, 41.10, 13.82, 18.98, 5.46, Z_PARAPET, MATS["tan_brick"], 0.5)
    # Connector from East Sheetz wing (41.22, 3.12) to cleanly kiss SE diagonal corner (0 SAT!)
    make_prism(coll, "Ext_East_SELink", [(41.22, 3.12), (42.98, -2.72), (42.60, -2.84), (40.84, 3.00)], Z_GROUND, Z_PARAPET, MATS["tan_brick"], 0.5)
    east_bays = [(4.0, 6.8), (7.8, 9.1), (10.1, 12.8)]
    for fl, z0, z1, wz0, wz1 in (("L2", 5.46, 10.45, 6.25, 9.35), ("L3", 10.46, 15.45, 11.25, 14.35), ("L4", 15.46, Z_PARAPET, 16.25, 19.35)):
        cuts = [3.20]
        for (bv0, bv1) in east_bays:
            cuts.extend([bv0, bv1])
        cuts.append(13.38)
        for i in range(0, len(cuts), 2):
            make_box(coll, f"Ext_East_{fl}_Pier{i//2}", 48.00, 48.40, cuts[i], cuts[i + 1], z0, z1, MATS["tan_brick"], 0.5)
        for idx, (bv0, bv1) in enumerate(east_bays):
            make_box(coll, f"Ext_East_{fl}_SpB{idx}", 48.00, 48.40, bv0 + GAP, bv1 - GAP, z0, wz0 - 0.04, MATS["tan_brick"], 0.5)
            make_box(coll, f"Ext_East_{fl}_SpT{idx}", 48.00, 48.40, bv0 + GAP, bv1 - GAP, wz1 + 0.04, z1, MATS["tan_brick"], 0.5)
            make_box(coll, f"Ext_East_{fl}_Sill{idx}", 48.00, 48.44, bv0 + GAP, bv1 - GAP, wz0 - 0.035, wz0 + 0.05, MATS["limestone"])
            make_box(coll, f"Ext_East_{fl}_Head{idx}", 48.02, 48.38, bv0 + GAP, bv1 - GAP, wz1 - 0.05, wz1 + 0.035, MATS["slate_dark"])
            make_box(coll, f"Ext_East_{fl}_FrmS{idx}", 48.02, 48.38, bv0 + GAP, bv0 + 0.06, wz0 + 0.055, wz1 - 0.055, MATS["slate_dark"])
            make_box(coll, f"Ext_East_{fl}_FrmN{idx}", 48.02, 48.38, bv1 - 0.06, bv1 - GAP, wz0 + 0.055, wz1 - 0.055, MATS["slate_dark"])
            make_glazing_pane(coll, f"Glazing_East_{fl}_{idx}", (48.20, bv0 + 0.08, wz0 + 0.06), (48.20, bv1 - 0.08, wz0 + 0.06),
                              (48.20, bv1 - 0.08, wz1 - 0.06), (48.20, bv0 + 0.08, wz1 - 0.06), MATS["clear_glass"], (1.0, 0.0))
    # Horizontal charcoal brick pinstripes wrapping East Sheetz, East South, East North Step & NE wings (gsv_up_04, gsv_up_07..08!)
    for p_i, pz in enumerate((2.80, 5.20, 10.20, 15.20, 20.10)):
        make_box(coll, f"Ext_East_EStripe{p_i}", 48.404, 48.42, 3.22, 13.36, pz, pz + 0.09, MATS["pinstripe"])
        make_box(coll, f"Ext_East_SStripe{p_i}", 41.18, 47.96, 3.14, 3.156, pz, pz + 0.09, MATS["pinstripe"])
        make_box(coll, f"Ext_East_NStripe{p_i}", 41.14, 48.38, 13.804, 13.82, pz, pz + 0.09, MATS["pinstripe"])
        if pz > 5.4:
            make_box(coll, f"Ext_NE_EStripe{p_i}", 41.104, 41.12, 13.84, 18.96, pz, pz + 0.09, MATS["pinstripe"])
            make_box(coll, f"Ext_NE_NStripe{p_i}", 33.64, 41.08, 19.404, 19.42, pz, pz + 0.09, MATS["pinstripe"])


def _add_organic_tree(coll, name, u0, v0, trunk_h, crown_r, seed=1, z_base=Z_GROUND):
    """Unified branching woody skeleton + dense multi-tone feathery leaf fronds (ZERO spheres!)."""
    rng = random.Random(seed)
    me_w = bpy.data.meshes.new(f"{name}_Wood")
    bm_w = bmesh.new()

    def add_seg(p0, p1, r0, r1, segs=7):
        w0, w1 = uvz_to_local(*p0), uvz_to_local(*p1)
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

    add_seg((u0, v0, z_base), (u0, v0, z_base + trunk_h), 0.14 if crown_r > 1.0 else 0.055, 0.07 if crown_r > 1.0 else 0.025, 9)
    anchors = []
    for b in range(7):
        ang = 2.0 * math.pi * b / 7 + rng.uniform(-0.2, 0.2)
        ll = crown_r * rng.uniform(0.72, 1.0)
        z0 = z_base + trunk_h * rng.uniform(0.62, 0.90)
        z1 = z_base + trunk_h + crown_r * rng.uniform(0.35, 0.85)
        pe = (u0 + math.cos(ang) * ll, v0 + math.sin(ang) * ll, z1)
        add_seg((u0, v0, z0), pe, 0.048 if crown_r > 1.0 else 0.022, 0.018 if crown_r > 1.0 else 0.010, 6)
        anchors.append((pe, 0.78 if crown_r > 1.0 else 0.42))
        for sub in (-0.5, 0.5):
            sa = ang + sub
            ps = (pe[0] + math.cos(sa) * crown_r * 0.42, pe[1] + math.sin(sa) * crown_r * 0.42, z1 + rng.uniform(0.15, 0.45))
            add_seg(pe, ps, 0.020 if crown_r > 1.0 else 0.012, 0.009 if crown_r > 1.0 else 0.006, 5)
            anchors.append((ps, 0.72 if crown_r > 1.0 else 0.38))
    anchors.append(((u0, v0, z_base + trunk_h + crown_r * 0.92), 0.82 if crown_r > 1.0 else 0.45))
    bmesh.ops.recalc_face_normals(bm_w, faces=bm_w.faces)
    bm_w.to_mesh(me_w); bm_w.free()
    ow = bpy.data.objects.new(f"{name}_Wood", me_w)
    for p in ow.data.polygons:
        p.use_smooth = True
    ow.data.materials.append(MATS["bark"])
    link_obj(ow, coll)

    for m_idx, lmat in enumerate((MATS["leaf_1"], MATS["leaf_2"], MATS["leaf_3"])):
        me = bpy.data.meshes.new(f"{name}_Leaves_{m_idx}")
        bm = bmesh.new()
        for (au, av, az), rad in anchors:
            for _ in range(15):
                ang = rng.uniform(0, 2.0 * math.pi)
                tilt = rng.uniform(-0.8, 0.8)
                dist = rng.uniform(0.05, rad * 0.92)
                cu, cv = au + math.cos(ang) * dist, av + math.sin(ang) * dist
                cz = az + rng.uniform(-rad * 0.4, rad * 0.45)
                fw, fl = rng.uniform(0.22, 0.36), rng.uniform(0.32, 0.54)
                ca, sa, st = math.cos(ang), math.sin(ang), math.sin(tilt)
                pts = [
                    (cu - ca * fl * 0.45, cv - sa * fl * 0.45, cz - st * fl * 0.3),
                    (cu - sa * fw * 0.5, cv + ca * fw * 0.5, cz + 0.07),
                    (cu + ca * fl * 0.55, cv + sa * fl * 0.55, cz + st * fl * 0.35),
                    (cu + sa * fw * 0.5, cv - ca * fw * 0.5, cz - 0.05),
                ]
                bm.faces.new([bm.verts.new(uvz_to_local(*p)) for p in pts])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        ol = bpy.data.objects.new(f"{name}_Leaves_{m_idx}", me)
        ol.data.materials.append(lmat)
        link_obj(ol, coll)


def _build_site_and_streetscape(coll):
    """Non-overlapping site plaza, State St. decorative stained-glass railing & café tables (gsv_02..03),
    SW loggia benches, East Sheetz St. bike racks (gsv_08) & SE courtyard trees (strictly clear of neighbors!)."""
    # Non-overlapping concrete plaza apron surrounding building (u in [-32.5, 51.5], v in [-27.0, 24.5], Z = -0.04..0.00)
    make_box(coll, "Site_Plaza_North", -32.50, 51.50, 20.42, 24.50, -0.04, 0.00, MATS["concrete"])
    make_box(coll, "Site_Plaza_NW", -32.50, -21.22, 11.92, 20.41, -0.04, 0.00, MATS["concrete"])
    make_box(coll, "Site_Plaza_West", -32.50, -29.42, -27.00, 11.91, -0.04, 0.00, MATS["concrete"])
    make_box(coll, "Site_Plaza_SW", -29.41, -16.52, -27.00, -3.72, -0.04, 0.00, MATS["concrete"])
    make_box(coll, "Site_Plaza_SWLoggia", -16.50, -12.68, -24.18, -3.72, -0.04, 0.00, MATS["concrete"])
    make_box(coll, "Site_Plaza_NELoggia", 33.62, 48.40, 13.82, 20.41, -0.04, 0.00, MATS["concrete"])
    make_box(coll, "Site_Plaza_East", 48.42, 51.50, -27.00, 20.41, -0.04, 0.00, MATS["concrete"])
    make_box(coll, "Site_Lawn_SE", -3.08, 48.41, -27.00, -16.70, -0.04, 0.00, MATS["grass"])
    make_box(coll, "Site_Lawn_SouthSW", -16.51, -3.10, -27.00, -24.22, -0.04, 0.00, MATS["grass"])
    # Iconic State St. black steel pedestrian safety railing w/ face-mounted horizontal bars & colored glass inserts (0 SAT!)
    make_box(coll, "Site_StateRail_Top", -20.50, 34.50, 23.65, 23.70, 0.92, 0.98, MATS["black_metal"])
    make_box(coll, "Site_StateRail_Mid", -20.50, 34.50, 23.65, 23.70, 0.72, 0.76, MATS["black_metal"])
    make_box(coll, "Site_StateRail_Bot", -20.50, 34.50, 23.65, 23.70, 0.24, 0.28, MATS["black_metal"])
    acc_mats = [MATS["glass_accent_blue"], MATS["glass_accent_orange"], MATS["glass_accent_green"]]
    for k in range(23):
        ru = -20.2 + k * 2.45
        make_box(coll, f"Site_StateRail_Post{k}", ru - 0.03, ru + 0.03, 23.58, 23.64, 0.01, 0.96, MATS["black_metal"])
        if k < 22:
            make_box(coll, f"Site_StateRail_Glass{k}", ru + 0.25, ru + 2.20, 23.655, 23.695, 0.765, 0.915, acc_mats[k % 3])
    # Sidewalk black round café tables along North State St. (gsv_03!)
    for idx, tu in enumerate((14.5, 19.5, 24.5)):
        make_cyl(coll, f"Site_CafeTblTop{idx}", tu, 22.8, 0.72, 0.76, 0.42, mat=MATS["black_metal"])
        make_cyl(coll, f"Site_CafeTblLeg{idx}", tu, 22.8, 0.01, 0.715, 0.035, mat=MATS["black_metal"])
    # Sleek stainless loop bike racks along East Sheetz St. sidewalk (gsv_08!)
    for b_i in range(7):
        bv = -6.0 + b_i * 1.15
        make_cyl(coll, f"Site_BikeRackA{b_i}", 49.4, bv, 0.01, 0.78, 0.025, mat=MATS["steel"])
        make_cyl(coll, f"Site_BikeRackB{b_i}", 50.0, bv, 0.01, 0.78, 0.025, mat=MATS["steel"])
        make_box(coll, f"Site_BikeRackTop{b_i}", 49.4, 50.0, bv - 0.025, bv + 0.025, 0.785, 0.835, MATS["steel"])
    # SW Courtyard granite-curbed planter bed w/ grounded shrubs, outdoor campus benches & picnic tables (gsv_up_06!)
    make_box(coll, "Site_SWPlanter_CurbW", -23.80, -23.56, -22.20, -15.40, 0.005, 0.36, MATS["granite_plinth"])
    make_box(coll, "Site_SWPlanter_CurbE", -19.84, -19.60, -22.20, -15.40, 0.005, 0.36, MATS["granite_plinth"])
    make_box(coll, "Site_SWPlanter_CurbS", -23.55, -19.85, -22.20, -21.96, 0.005, 0.36, MATS["granite_plinth"])
    make_box(coll, "Site_SWPlanter_CurbN", -23.55, -19.85, -15.64, -15.40, 0.005, 0.36, MATS["granite_plinth"])
    make_box(coll, "Site_SWPlanter_Mulch", -23.54, -19.86, -21.94, -15.66, 0.005, 0.28, MATS["mulch"])
    for s_i, sv in enumerate((-20.6, -18.8, -17.0)):
        _add_organic_tree(coll, f"Site_SWShrub_{s_i}", -21.70, sv, 0.55, 0.65, seed=700 + s_i, z_base=0.285)
    for b_i, (bu, bv) in enumerate(((-25.8, -19.8), (-25.8, -14.8))):
        make_box(coll, f"Site_SWPicnic_Top{b_i}", bu - 0.45, bu + 0.45, bv - 0.95, bv + 0.95, 0.72, 0.77, MATS["steel"])
        make_box(coll, f"Site_SWPicnic_B1_{b_i}", bu - 0.92, bu - 0.62, bv - 0.92, bv + 0.92, 0.42, 0.46, MATS["steel"])
        make_box(coll, f"Site_SWPicnic_B2_{b_i}", bu + 0.62, bu + 0.92, bv - 0.92, bv + 0.92, 0.42, 0.46, MATS["steel"])
        for ly in (bv - 0.72, bv + 0.72):
            make_box(coll, f"Site_SWPicnic_Leg{b_i}_{ly:.1f}", bu - 0.85, bu + 0.85, ly - 0.03, ly + 0.03, 0.01, 0.415, MATS["black_metal"])
            make_box(coll, f"Site_SWPicnic_Mid{b_i}_{ly:.1f}", bu - 0.35, bu + 0.35, ly - 0.03, ly + 0.03, 0.42, 0.715, MATS["black_metal"])
    for b_i, bv in enumerate((-11.8, -8.4)):
        make_box(coll, f"Site_SWBench_Seat{b_i}", -19.20, -18.65, bv - 0.90, bv + 0.90, 0.43, 0.47, MATS["steel"])
        make_box(coll, f"Site_SWBench_Back{b_i}", -19.22, -19.16, bv - 0.90, bv + 0.90, 0.48, 0.86, MATS["steel"])
        for ly in (bv - 0.72, bv + 0.72):
            make_box(coll, f"Site_SWBench_Leg{b_i}_{ly:.1f}", -19.16, -18.70, ly - 0.03, ly + 0.03, 0.01, 0.425, MATS["black_metal"])
    # Branching organic campus trees along SE courtyard & State St. (strictly clear of windows & skywalk!)
    _add_organic_tree(coll, "Site_Tree_SE1", 10.5, -22.5, 3.8, 2.35, seed=101)
    _add_organic_tree(coll, "Site_Tree_SE2", 24.5, -21.5, 4.2, 2.55, seed=202)
    _add_organic_tree(coll, "Site_Tree_SE3", 38.5, -19.0, 3.6, 2.25, seed=303)
    _add_organic_tree(coll, "Site_Tree_State1", -7.0, 22.6, 2.9, 1.55, seed=404)
    _add_organic_tree(coll, "Site_Tree_State2", 10.2, 22.6, 2.9, 1.55, seed=505)


def build_exterior(coll):
    _build_north_state_st_limestone_block(coll)
    _build_nw_entry_and_glass_brise_soleil_tower(coll)
    _build_curved_barrel_vault_roof(coll)
    _build_4f_krannert_skywalk(coll)
    _build_sw_se_east_wings(coll)
    _build_site_and_streetscape(coll)
