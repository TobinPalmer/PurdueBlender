"""Museum-grade reusable business-school interior fixtures for Jerry S. Rawls Hall
(rawls_hall, RAWL): Tiered Room 1086 Case-Study Auditorium, Bloomberg Trading Lab Desks,
Dean's Walnut Boardroom Table, Boiler Café Counter & Booths, Grand Atrium Staircase,
Mezzanine Glass Balustrades, 4-Wall Tiled ADA Restrooms & Executive Offices."""

import math
import random
import bpy
import bmesh
from rawls_core import (
    MATS, link_obj, make_box, make_cyl, make_glazing_pane, make_quad_extrude_v,
    make_textured_panel, make_tube, uvz_to_local,
)


def build_potted_plant(coll, name, u0, v0, z0, height=1.25, seed=42):
    """Architectural indoor ceramic planter w/ branching woody stems & feathery leaves (0 SAT, ZERO spheres!)."""
    make_cyl(coll, f"{name}_Pot", u0, v0, z0, z0 + 0.36, 0.17, 0.22, 18, MATS["granite_cnt"])
    make_cyl(coll, f"{name}_Soil", u0, v0, z0 + 0.365, z0 + 0.395, 0.20, 0.20, 16, MATS["mulch"])
    rng = random.Random(seed)
    tips = []
    for i in range(4):
        a = i * math.pi * 0.5 + rng.uniform(-0.20, 0.20)
        ps = (u0 + math.cos(a) * 0.045, v0 + math.sin(a) * 0.045, z0 + 0.402)
        pe = (u0 + math.cos(a) * 0.18, v0 + math.sin(a) * 0.18, z0 + 0.42 + (height - 0.42) * rng.uniform(0.65, 0.95))
        make_tube(coll, f"{name}_Stem{i}", ps, pe, 0.011, mat=MATS["bark"])
        tips.append(pe)
    me = bpy.data.meshes.new(f"{name}_Leaves")
    bm = bmesh.new()
    for (tu, tv, tz) in tips:
        for _ in range(14):
            a = rng.uniform(0, 2.0 * math.pi)
            r = rng.uniform(0.03, 0.22)
            cu, cv, cz = tu + math.cos(a) * r, tv + math.sin(a) * r, tz + rng.uniform(-0.18, 0.16)
            ca, sa = math.cos(a), math.sin(a)
            pts = [
                (cu - ca * 0.08, cv - sa * 0.08, cz - 0.03),
                (cu - sa * 0.05, cv + ca * 0.05, cz + 0.02),
                (cu + ca * 0.11, cv + sa * 0.11, cz + 0.04),
                (cu + sa * 0.05, cv - ca * 0.05, cz - 0.01),
            ]
            bm.faces.new([bm.verts.new(uvz_to_local(*p)) for p in pts])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ol = bpy.data.objects.new(f"{name}_Leaves", me)
    ol.data.materials.append(MATS["leaf_2"])
    link_obj(ol, coll)


def build_lectern(coll, name, u_c, v_c, z0, face_u=-1):
    """Articulated Daniels School mahogany lectern w/ stepped plinth, Old Gold accent, sloped reading top, book lip & gooseneck mic."""
    make_box(coll, f"{name}_Plinth", u_c - 0.36, u_c + 0.36, v_c - 0.56, v_c + 0.56, z0, z0 + 0.08, MATS["walnut"])
    make_box(coll, f"{name}_Body", u_c - 0.28, u_c + 0.28, v_c - 0.46, v_c + 0.46, z0 + 0.085, z0 + 1.04, MATS["mahogany"])
    fu = u_c - 0.295 if face_u < 0 else u_c + 0.282
    make_box(coll, f"{name}_Inlay", fu, fu + 0.012, v_c - 0.34, v_c + 0.34, z0 + 0.82, z0 + 0.90, MATS["old_gold"])
    # Sloped reading deck (higher toward audience, tilted toward speaker!)
    z_aud, z_spk = z0 + 1.18, z0 + 1.06
    pts = [(u_c - 0.34, z_aud), (u_c + 0.34, z_spk), (u_c + 0.34, z_spk + 0.04), (u_c - 0.34, z_aud + 0.04)] if face_u < 0 else [
        (u_c - 0.34, z_spk), (u_c + 0.34, z_aud), (u_c + 0.34, z_aud + 0.04), (u_c - 0.34, z_spk + 0.04)]
    make_quad_extrude_v(coll, f"{name}_Top", v_c - 0.52, v_c + 0.52, pts, MATS["walnut"])
    lip_u = u_c + 0.30 if face_u < 0 else u_c - 0.34
    make_box(coll, f"{name}_Lip", lip_u, lip_u + 0.04, v_c - 0.48, v_c + 0.48, z_spk + 0.056, z_spk + 0.092, MATS["old_gold"])
    mic_u = u_c - 0.14 if face_u < 0 else u_c + 0.14
    mic_tip_u = mic_u + (0.14 if face_u < 0 else -0.14)
    make_tube(coll, f"{name}_MicStem", (mic_u, v_c - 0.26, z_aud + 0.048), (mic_tip_u, v_c - 0.14, z_aud + 0.22), 0.008, mat=MATS["black_metal"])
    make_cyl(coll, f"{name}_MicHead", mic_tip_u + (0.025 if face_u < 0 else -0.025), v_c - 0.11, z_aud + 0.21, z_aud + 0.255, 0.018, mat=MATS["steel"])

GAP = 0.006


def build_glass_balustrade_u(coll, name, u0, u1, v_c, z0):
    """Architectural brushed-steel & glass atrium mezzanine balustrade running along u."""
    make_box(coll, f"{name}_Cap", u0, u1, v_c - 0.04, v_c + 0.04, z0 + 1.00, z0 + 1.05, MATS["oak"])
    make_box(coll, f"{name}_Base", u0, u1, v_c - 0.03, v_c + 0.03, z0 + 0.01, z0 + 0.08, MATS["steel"])
    n_p = max(2, int((u1 - u0) / 2.2) + 1)
    du = (u1 - u0) / (n_p - 1)
    for i in range(n_p):
        pu = u0 + i * du
        make_box(coll, f"{name}_Post{i}", pu - 0.025, pu + 0.025, v_c - 0.025, v_c + 0.025, z0 + 0.085, z0 + 0.995, MATS["steel"])
        if i < n_p - 1:
            make_box(coll, f"{name}_Glass{i}", pu + 0.035, pu + du - 0.035, v_c - 0.008, v_c + 0.008, z0 + 0.10, z0 + 0.96, MATS["seafoam_transom"])


def build_glass_balustrade_v(coll, name, u_c, v0, v1, z0):
    """Architectural brushed-steel & glass atrium mezzanine balustrade running along v."""
    make_box(coll, f"{name}_Cap", u_c - 0.04, u_c + 0.04, v0, v1, z0 + 1.00, z0 + 1.05, MATS["oak"])
    make_box(coll, f"{name}_Base", u_c - 0.03, u_c + 0.03, v0, v1, z0 + 0.01, z0 + 0.08, MATS["steel"])
    n_p = max(2, int((v1 - v0) / 2.2) + 1)
    dv = (v1 - v0) / (n_p - 1)
    for i in range(n_p):
        pv = v0 + i * dv
        make_box(coll, f"{name}_Post{i}", u_c - 0.025, u_c + 0.025, pv - 0.025, pv + 0.025, z0 + 0.085, z0 + 0.995, MATS["steel"])
        if i < n_p - 1:
            make_box(coll, f"{name}_Glass{i}", u_c - 0.008, u_c + 0.008, pv + 0.035, pv + dv - 0.035, z0 + 0.10, z0 + 0.96, MATS["seafoam_transom"])


def build_atrium_stair(coll, name, u0, u1, v0, v1, z0, z1, n_steps=18):
    """Monumental open oak-and-steel atrium staircase rising along +u with twin steel stringers & handrails."""
    step_u = (u1 - u0) / n_steps
    dz = (z1 - z0) / n_steps
    for i in range(n_steps):
        su0 = u0 + i * step_u
        su1 = su0 + step_u - GAP
        zt = z0 + (i + 1) * dz
        make_box(coll, f"{name}_Tread{i}", su0, su1, v0 + 0.09, v1 - 0.09, zt - 0.05, zt, MATS["oak"])
    for lbl, sv0, sv1 in (("S", v0, v0 + 0.08), ("N", v1 - 0.08, v1)):
        pts = [(u0, max(z0 + 0.01, z0 - 0.22)), (u1, z1 - 0.22), (u1, z1 + 0.04), (u0, z0 + 0.04)]
        make_quad_extrude_v(coll, f"{name}_Str_{lbl}", sv0, sv1, pts, MATS["steel"])
        vr = 0.5 * (sv0 + sv1)
        make_tube(coll, f"{name}_Rail_{lbl}", (u0, vr, z0 + 0.98), (u1, vr, z1 + 0.98), 0.024, mat=MATS["oak"])
        for k in range(5):
            t = k / 4.0
            pu = u0 + t * (u1 - u0)
            pz = z0 + t * (z1 - z0)
            make_cyl(coll, f"{name}_Post_{lbl}{k}", pu, vr, pz + 0.09, pz + 0.93, 0.016, mat=MATS["steel"])


def build_exec_chair(coll, name, u_c, v_c, z0, face_u=0, face_v=1, mat=None):
    """Ergonomic beveled leather/upholstered executive swivel chair w/ sturdy brushed-chrome
    backrest spine bracket (ZERO floating backrests!)."""
    cmat = mat or MATS["leather_black"]
    make_cyl(coll, f"{name}_Base", u_c, v_c, z0, z0 + 0.05, 0.26, mat=MATS["black_metal"])
    make_cyl(coll, f"{name}_Stem", u_c, v_c, z0 + 0.055, z0 + 0.42, 0.028, mat=MATS["chrome"])
    make_box(coll, f"{name}_Seat", u_c - 0.23, u_c + 0.23, v_c - 0.23, v_c + 0.23, z0 + 0.425, z0 + 0.49, cmat, bevel=0.015)
    if abs(face_v) >= abs(face_u):
        bv0 = v_c - 0.24 if face_v > 0 else v_c + 0.17
        make_box(coll, f"{name}_Back", u_c - 0.22, u_c + 0.22, bv0, bv0 + 0.07, z0 + 0.50, z0 + 0.96, cmat, bevel=0.015)
        # Sturdy brushed-chrome backrest spine bar connecting seat rear to backrest!
        sv_out = v_c - 0.275 if face_v > 0 else v_c + 0.245
        make_box(coll, f"{name}_SpineV", u_c - 0.032, u_c + 0.032, sv_out, sv_out + 0.030, z0 + 0.43, z0 + 0.72, MATS["chrome"])
        sh0, sh1 = (sv_out + 0.032, v_c - 0.232) if face_v > 0 else (v_c + 0.232, sv_out - 0.002)
        if sh1 > sh0 + 0.002:
            make_box(coll, f"{name}_SpineH", u_c - 0.032, u_c + 0.032, sh0, sh1, z0 + 0.43, z0 + 0.47, MATS["chrome"])
    else:
        bu0 = u_c - 0.24 if face_u > 0 else u_c + 0.17
        make_box(coll, f"{name}_Back", bu0, bu0 + 0.07, v_c - 0.22, v_c + 0.22, z0 + 0.50, z0 + 0.96, cmat, bevel=0.015)
        su_out = u_c - 0.275 if face_u > 0 else u_c + 0.245
        make_box(coll, f"{name}_SpineV", su_out, su_out + 0.030, v_c - 0.032, v_c + 0.032, z0 + 0.43, z0 + 0.72, MATS["chrome"])
        sh0, sh1 = (su_out + 0.032, u_c - 0.232) if face_u > 0 else (u_c + 0.232, su_out - 0.002)
        if sh1 > sh0 + 0.002:
            make_box(coll, f"{name}_SpineH", sh0, sh1, v_c - 0.032, v_c + 0.032, z0 + 0.43, z0 + 0.47, MATS["chrome"])


def build_room1086_auditorium(coll, u0, u1, v0, v1, z0, z1):
    """Iconic Room 1086 Tiered Case-Study Business Auditorium (5 stepped mahogany desk tiers,
    25 ergonomic swivel chairs, instructor podium, dual glowing projection screens & acoustic slat wall!)."""
    # Charcoal acoustic carpet across floor & 5 ascending tiers (facing East +u toward dual projection screens!)
    make_box(coll, "Int_1086_Floor", u0 + 0.04, u1 - 0.04, v0 + 0.04, v1 - 0.04, z0, z0 + 0.018, MATS["carpet_charcoal"])
    zf = z0 + 0.022
    # 5 stepped case-study seating tiers descending toward instructor pit on East side (u = u1 - 3.6..u1)
    n_tiers = 5
    for t_i in range(n_tiers):
        # Tier 4 (highest) at West u0+0.6, Tier 0 (lowest) closest to podium
        tu0 = u0 + 0.50 + (n_tiers - 1 - t_i) * 1.95
        tu1 = tu0 + 1.88
        tz = zf + t_i * 0.26
        if t_i > 0:
            make_box(coll, f"Int_1086_Tier{t_i}", tu0, tu1, v0 + 0.85, v1 - 0.85, zf, tz, MATS["carpet_charcoal"])
        # Continuous mahogany tiered case-study writing desk with modesty panel
        du0, du1 = tu1 - 0.62, tu1 - 0.06
        make_box(coll, f"Int_1086_DeskTop{t_i}", du0, du1, v0 + 1.05, v1 - 1.05, tz + 0.72, tz + 0.77, MATS["mahogany"])
        make_box(coll, f"Int_1086_DeskFront{t_i}", du1 - 0.04, du1, v0 + 1.05, v1 - 1.05, tz + 0.02, tz + 0.715, MATS["walnut"])
        # 5 ergonomic executive swivel chairs + angled folded V-tent nameplates + open notebooks per tier!
        span_v = (v1 - v0) - 2.60
        for s_i in range(5):
            sv = v0 + 1.55 + s_i * (span_v / 4.0)
            build_exec_chair(coll, f"Int_1086_Ch{t_i}_{s_i}", du0 - 0.42, sv, tz, face_u=+1, face_v=0, mat=MATS["fabric_navy"])
            # Sleek angled folded V-tent student nameplate (replaces blocky rectangle!)
            tent_pts = [(du1 - 0.16, tz + 0.774), (du1 - 0.08, tz + 0.774), (du1 - 0.12, tz + 0.855)]
            make_quad_extrude_v(coll, f"Int_1086_Tent{t_i}_{s_i}", sv - 0.12, sv + 0.12, tent_pts, MATS["wall_cream"])
            if (t_i + s_i) % 2 == 0:
                make_box(coll, f"Int_1086_Pad{t_i}_{s_i}", du0 + 0.06, du0 + 0.28, sv - 0.14, sv + 0.14, tz + 0.774, tz + 0.788, MATS["fabric_navy"])

    # Instructor Presentation Pit on East side (u = u1 - 2.6..u1) w/ articulated sloped lectern + Dual Wide Projection Screens!
    vm = 0.5 * (v0 + v1)
    build_lectern(coll, "Int_1086_Lectern", u1 - 2.20, vm, zf, face_u=-1)
    # Dual Glowing Projection Screens mounted on East Auditorium Wall (facing West -> LEFT is +v, RIGHT is -v!)
    for lbl, sv0, sv1, tmat in (("Left", vm + 0.25, v1 - 0.75, MATS["tex_1086_l"]), ("Right", v0 + 0.75, vm - 0.25, MATS["tex_1086_r"])):
        make_box(coll, f"Int_1086_ScrFrm_{lbl}", u1 - 0.09, u1 - 0.02, sv0, sv1, zf + 1.55, zf + 4.15, MATS["black_metal"])
        make_textured_panel(
            coll, f"Int_1086_Scr_{lbl}",
            (u1 - 0.095, sv1 - 0.08, zf + 1.63), (u1 - 0.095, sv0 + 0.08, zf + 1.63),
            (u1 - 0.095, sv0 + 0.08, zf + 4.07), (u1 - 0.095, sv1 - 0.08, zf + 4.07),
            tmat,
        )
    # Warm mahogany acoustic slat paneling along North & South walls + flush LED ceiling panels
    for a_i in range(6):
        au = u0 + 1.2 + a_i * 2.0
        make_box(coll, f"Int_1086_AcoustN{a_i}", au, au + 1.6, v1 - 0.07, v1 - 0.02, zf + 1.10, z1 - 0.45, MATS["oak"])
        make_box(coll, f"Int_1086_AcoustS{a_i}", au, au + 1.6, v0 + 0.02, v0 + 0.07, zf + 1.10, z1 - 0.45, MATS["oak"])
    for lu in (u0 + 3.2, u0 + 7.2, u0 + 11.2):
        for lv in (v0 + 2.8, v1 - 2.8):
            make_box(coll, f"Int_1086_LedF_{lu:.1f}_{lv:.1f}", lu - 0.65, lu + 0.65, lv - 0.30, lv + 0.30, z1 - 0.036, z1 - GAP, MATS["steel"])
            make_box(coll, f"Int_1086_LedL_{lu:.1f}_{lv:.1f}", lu - 0.58, lu + 0.58, lv - 0.24, lv + 0.24, z1 - 0.048, z1 - 0.038, MATS["lamp_opal"])


def build_trading_lab(coll, u0, u1, v0, v1, z0, z1):
    """Daniels School Level 2 Finance & Markets Trading Lab: glowing LED Stock Ticker,
    Live Market Wall Dashboard & 3 rows of dual-monitor Bloomberg workstations."""
    make_box(coll, "Int_Trading_Floor", u0 + 0.04, u1 - 0.04, v0 + 0.04, v1 - 0.04, z0, z0 + 0.018, MATS["carpet_charcoal"])
    zf = z0 + 0.022
    vm = 0.5 * (v0 + v1)
    # Glowing LED Stock Market Ticker Banner running along top of East wall (facing West -> LEFT=+v, RIGHT=-v!)
    make_box(coll, "Int_Trading_TickerBox", u1 - 0.14, u1 - 0.02, v0 + 0.30, v1 - 0.30, z1 - 0.92, z1 - 0.18, MATS["black_metal"])
    make_textured_panel(
        coll, "Int_Trading_TickerFace",
        (u1 - 0.145, v1 - 0.36, z1 - 0.86), (u1 - 0.145, v0 + 0.36, z1 - 0.86),
        (u1 - 0.145, v0 + 0.36, z1 - 0.24), (u1 - 0.145, v1 - 0.36, z1 - 0.24),
        MATS["tex_ticker"],
    )
    # Wide Live Market Analytics Wall Dashboard directly below Ticker on East wall
    make_box(coll, "Int_Trading_DashFrm", u1 - 0.09, u1 - 0.02, v0 + 0.90, v1 - 0.90, zf + 1.05, z1 - 1.15, MATS["black_metal"])
    make_textured_panel(
        coll, "Int_Trading_DashFace",
        (u1 - 0.095, v1 - 0.96, zf + 1.11), (u1 - 0.095, v0 + 0.96, zf + 1.11),
        (u1 - 0.095, v0 + 0.96, z1 - 1.21), (u1 - 0.095, v1 - 0.96, z1 - 1.21),
        MATS["tex_trading_dash"],
    )
    # 3 rows of Bloomberg-style dual-monitor trading desks facing East (+u)
    for r_i, du in enumerate((u0 + 2.4, u0 + 4.9, u0 + 7.4)):
        make_box(coll, f"Int_Trading_Desk{r_i}", du - 0.40, du + 0.40, v0 + 0.95, v1 - 0.95, zf + 0.72, zf + 0.76, MATS["walnut"])
        for lv in (v0 + 1.05, vm, v1 - 1.05):
            make_box(coll, f"Int_Trading_Leg{r_i}_{lv:.1f}", du - 0.35, du + 0.35, lv - 0.04, lv + 0.04, zf, zf + 0.715, MATS["black_metal"])
        for c_i, cv in enumerate((v0 + 1.85, vm, v1 - 1.85)):
            build_exec_chair(coll, f"Int_Trading_Ch{r_i}_{c_i}", du - 0.75, cv, zf, face_u=+1, face_v=0)
            # Slim Bloomberg keyboard & mouse in front of every analyst station!
            make_box(coll, f"Int_Trading_KB{r_i}_{c_i}", du - 0.30, du - 0.12, cv - 0.24, cv + 0.24, zf + 0.764, zf + 0.782, MATS["black_metal"])
            make_box(coll, f"Int_Trading_Ms{r_i}_{c_i}", du - 0.26, du - 0.16, cv + 0.30, cv + 0.38, zf + 0.764, zf + 0.784, MATS["black_metal"])
            # Paired Bloomberg monitors facing West (-u) with varied Candlestick vs Yield-Curve/Heatmap displays!
            for m_idx, m_off in enumerate((-0.34, 0.34)):
                make_box(coll, f"Int_Trading_MonB{r_i}_{c_i}_{m_off:+.1f}", du + 0.12, du + 0.16, cv + m_off - 0.26, cv + m_off + 0.26, zf + 0.88, zf + 1.24, MATS["black_metal"])
                make_cyl(coll, f"Int_Trading_MonS{r_i}_{c_i}_{m_off:+.1f}", du + 0.16, cv + m_off, zf + 0.765, zf + 0.875, 0.022, mat=MATS["steel"])
                bmat = MATS["tex_bloomberg"] if (r_i + c_i + m_idx) % 2 == 0 else MATS["tex_bloomberg2"]
                make_textured_panel(
                    coll, f"Int_Trading_MonF{r_i}_{c_i}_{m_off:+.1f}",
                    (du + 0.115, cv + m_off + 0.24, zf + 0.90), (du + 0.115, cv + m_off - 0.24, zf + 0.90),
                    (du + 0.115, cv + m_off - 0.24, zf + 1.22), (du + 0.115, cv + m_off + 0.24, zf + 1.22),
                    bmat,
                )
    for lu in (u0 + 3.2, u0 + 6.8):
        for lv in (v0 + 2.0, v1 - 2.0):
            make_box(coll, f"Int_Trading_LedF_{lu:.1f}_{lv:.1f}", lu - 0.55, lu + 0.55, lv - 0.26, lv + 0.26, z1 - 0.036, z1 - GAP, MATS["steel"])
            make_box(coll, f"Int_Trading_LedL_{lu:.1f}_{lv:.1f}", lu - 0.48, lu + 0.48, lv - 0.20, lv + 0.20, z1 - 0.048, z1 - 0.038, MATS["lamp_opal"])


def build_tiled_ada_restroom(coll, name, u0, u1, v0, v1, z0, z1, variant=1):
    """Tightly proportioned 4-wall subway-tiled ADA restroom w/ twin hollow recessed porcelain basins,
    LED vanity bar, soap dispensers, towel dispenser & waste bin, framed artwork on back wall, and
    fully visible open ADA toilet + chrome flushometer + bilateral grab bars + TP dispenser."""
    make_box(coll, f"{name}_Floor", u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0, z0 + 0.016, MATS["floor_tile"], 1.2)
    zf = z0 + 0.020
    t = 0.018
    th = z1 - 0.005
    # 4-wall floor-to-ceiling subway tile (leaves South doorway clear!)
    make_box(coll, f"{name}_TileW", u0 + GAP, u0 + GAP + t, v0 + 0.03, v1 - 0.03, zf, th, MATS["subway_tile"], 1.0)
    make_box(coll, f"{name}_TileE", u1 - GAP - t, u1 - GAP, v0 + 0.03, v1 - 0.03, zf, th, MATS["subway_tile"], 1.0)
    make_box(coll, f"{name}_TileN", u0 + 0.03, u1 - 0.03, v1 - GAP - t, v1 - GAP, zf, th, MATS["subway_tile"], 1.0)
    make_box(coll, f"{name}_TileS_R", u0 + 1.45, u1 - 0.03, v0 + GAP, v0 + GAP + t, zf, th, MATS["subway_tile"], 1.0)

    # Twin-basin Oak Shaker Vanity on West Wall (u0+0.03..u0+0.60)
    vy0, vy1 = v0 + 0.65, v1 - 0.55
    vc1, vc2 = vy0 + 0.72, vy1 - 0.72
    # Lower cabinet sections around both recessed basins
    make_box(coll, f"{name}_VanBot", u0 + 0.03, u0 + 0.56, vy0, vy1, zf, zf + 0.67, MATS["oak"])
    for seg_i, (sv0, sv1) in enumerate(((vy0, vc1 - 0.25), (vc1 + 0.25, vc2 - 0.25), (vc2 + 0.25, vy1))):
        make_box(coll, f"{name}_VanTop{seg_i}", u0 + 0.03, u0 + 0.56, sv0, sv1, zf + 0.675, zf + 0.78, MATS["oak"])
        make_box(coll, f"{name}_Cnt{seg_i}", u0 + 0.03, u0 + 0.60, sv0, sv1, zf + 0.785, zf + 0.835, MATS["granite_cnt"])
    for b_i, bc in enumerate((vc1, vc2)):
        make_box(coll, f"{name}_VanF{b_i}", u0 + 0.50, u0 + 0.56, bc - 0.245, bc + 0.245, zf + 0.675, zf + 0.78, MATS["oak"])
        make_box(coll, f"{name}_CntB{b_i}", u0 + 0.03, u0 + 0.14, bc - 0.245, bc + 0.245, zf + 0.785, zf + 0.835, MATS["granite_cnt"])
        make_box(coll, f"{name}_CntF{b_i}", u0 + 0.48, u0 + 0.60, bc - 0.245, bc + 0.245, zf + 0.785, zf + 0.835, MATS["granite_cnt"])
        make_box(coll, f"{name}_BasBot{b_i}", u0 + 0.145, u0 + 0.475, bc - 0.245, bc + 0.245, zf + 0.68, zf + 0.71, MATS["porcelain"])
        make_box(coll, f"{name}_BasWS{b_i}", u0 + 0.145, u0 + 0.475, bc - 0.245, bc - 0.225, zf + 0.714, zf + 0.830, MATS["porcelain"])
        make_box(coll, f"{name}_BasWN{b_i}", u0 + 0.145, u0 + 0.475, bc + 0.225, bc + 0.245, zf + 0.714, zf + 0.830, MATS["porcelain"])
        make_box(coll, f"{name}_BasWB{b_i}", u0 + 0.145, u0 + 0.165, bc - 0.220, bc + 0.220, zf + 0.714, zf + 0.830, MATS["porcelain"])
        make_box(coll, f"{name}_BasWF{b_i}", u0 + 0.455, u0 + 0.475, bc - 0.220, bc + 0.220, zf + 0.714, zf + 0.830, MATS["porcelain"])
        make_box(coll, f"{name}_FaucB{b_i}", u0 + 0.08, u0 + 0.13, bc - 0.03, bc + 0.03, zf + 0.84, zf + 0.96, MATS["chrome"])
        make_box(coll, f"{name}_FaucS{b_i}", u0 + 0.135, u0 + 0.26, bc - 0.015, bc + 0.015, zf + 0.93, zf + 0.955, MATS["chrome"])
        make_cyl(coll, f"{name}_SoapB{b_i}", u0 + 0.14, bc + 0.30, zf + 0.84, zf + 0.95, 0.038, mat=MATS["steel"])
        make_cyl(coll, f"{name}_SoapT{b_i}", u0 + 0.14, bc + 0.30, zf + 0.955, zf + 0.99, 0.012, mat=MATS["chrome"])
    for pv in (vy0 + 0.28, vc1, vc2, vy1 - 0.28):
        make_box(coll, f"{name}_Pull_{pv:.2f}", u0 + 0.565, u0 + 0.588, pv - 0.008, pv + 0.008, zf + 0.48, zf + 0.62, MATS["chrome"])
    make_box(coll, f"{name}_MirFrm", u0 + 0.025, u0 + 0.055, vy0 + 0.06, vy1 - 0.06, zf + 1.05, zf + 1.92, MATS["walnut"])
    make_box(coll, f"{name}_MirGls", u0 + 0.058, u0 + 0.068, vy0 + 0.10, vy1 - 0.10, zf + 1.09, zf + 1.88, MATS["mirror"])
    make_box(coll, f"{name}_LedBarB", u0 + 0.025, u0 + 0.085, vy0 + 0.20, vy1 - 0.20, zf + 1.98, zf + 2.06, MATS["chrome"])
    make_box(coll, f"{name}_LedBarL", u0 + 0.088, u0 + 0.112, vy0 + 0.24, vy1 - 0.24, zf + 1.995, zf + 2.045, MATS["lamp_opal"])
    # Back North wall: towel dispenser, waste bin & framed campus art accent (eliminates blank tile wall!)
    make_box(coll, f"{name}_TowelD", u0 + 0.82, u0 + 1.18, v1 - 0.17, v1 - 0.03, zf + 1.18, zf + 1.60, MATS["steel"])
    make_box(coll, f"{name}_TowelS", u0 + 0.88, u0 + 1.12, v1 - 0.15, v1 - 0.06, zf + 1.16, zf + 1.176, MATS["black_metal"])
    make_box(coll, f"{name}_Bin", u0 + 0.80, u0 + 1.20, v1 - 0.42, v1 - 0.08, zf, zf + 0.60, MATS["steel"])
    make_box(coll, f"{name}_BinRim", u0 + 0.85, u0 + 1.15, v1 - 0.37, v1 - 0.13, zf + 0.604, zf + 0.618, MATS["black_metal"])
    # Framed campus graphic on North wall right of towel dispenser (facing South -> LEFT=-u, RIGHT=+u!)
    art_mat = MATS["tex_art_bell"] if variant == 1 else MATS["tex_art_dawn"]
    make_box(coll, f"{name}_ArtFrm", u0 + 1.50, u0 + 2.70, v1 - 0.08, v1 - 0.03, zf + 1.25, zf + 2.15, MATS["walnut"])
    make_textured_panel(
        coll, f"{name}_ArtFace",
        (u0 + 1.56, v1 - 0.084, zf + 1.31), (u0 + 2.64, v1 - 0.084, zf + 1.31),
        (u0 + 2.64, v1 - 0.084, zf + 2.09), (u0 + 1.56, v1 - 0.084, zf + 2.09),
        art_mat,
    )

    # Open ADA Stall on East Wall (tightly framed so full toilet, flushometer, grab bars & TP sit 100% inside shot!)
    su0 = u1 - 1.55
    sv_div = v1 - 1.75
    make_box(coll, f"{name}_StallN", su0, u1 - 0.04, sv_div, sv_div + 0.04, zf + 0.28, zf + 1.92, MATS["partition_gray"])
    make_box(coll, f"{name}_Pilaster", su0, su0 + 0.12, sv_div - 0.16, sv_div - 0.005, zf, zf + 1.98, MATS["partition_gray"])
    tv = sv_div - 0.82
    make_box(coll, f"{name}_ToiletT", u1 - 0.26, u1 - 0.05, tv - 0.22, tv + 0.22, zf + 0.42, zf + 0.84, MATS["porcelain"])
    make_cyl(coll, f"{name}_ToiletP", u1 - 0.44, tv, zf, zf + 0.36, 0.14, 0.18, 16, MATS["porcelain"])
    make_cyl(coll, f"{name}_ToiletB", u1 - 0.48, tv, zf + 0.365, zf + 0.45, 0.20, 0.21, 16, MATS["porcelain"])
    make_cyl(coll, f"{name}_FlushV", u1 - 0.18, tv + 0.26, zf + 0.845, zf + 0.92, 0.018, mat=MATS["chrome"])
    make_tube(coll, f"{name}_GrabE", (u1 - 0.09, tv - 0.48, zf + 0.88), (u1 - 0.09, tv + 0.48, zf + 0.88), 0.018, mat=MATS["chrome"])
    make_tube(coll, f"{name}_GrabN", (u1 - 1.15, sv_div - 0.08, zf + 0.88), (u1 - 0.16, sv_div - 0.08, zf + 0.88), 0.018, mat=MATS["chrome"])
    make_box(coll, f"{name}_TP", u1 - 0.82, u1 - 0.56, sv_div - 0.14, sv_div - 0.04, zf + 0.56, zf + 0.72, MATS["steel"])
    # Flush ceiling drum light
    cm_u, cm_v = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    make_cyl(coll, f"{name}_CeilR", cm_u, cm_v, z1 - 0.05, z1 - GAP, 0.24, mat=MATS["chrome"])
    make_cyl(coll, f"{name}_CeilL", cm_u, cm_v, z1 - 0.08, z1 - 0.052, 0.21, mat=MATS["lamp_opal"])


def build_bookshelf(coll, name, u0, u1, v0, v1, z0, z1, face_dir=-1):
    """Stocked walnut executive bookcase (face_dir=-1 faces West, +1 faces East)."""
    bk0, bk1 = (u1 - 0.03, u1) if face_dir < 0 else (u0, u0 + 0.03)
    sh0, sh1 = (u0, u1 - 0.034) if face_dir < 0 else (u0 + 0.034, u1)
    make_box(coll, f"{name}_Back", bk0, bk1, v0, v1, z0, z1, MATS["walnut"])
    make_box(coll, f"{name}_SideS", sh0, sh1, v0, v0 + 0.035, z0, z1, MATS["oak"])
    make_box(coll, f"{name}_SideN", sh0, sh1, v1 - 0.035, v1, z0, z1, MATS["oak"])
    bmats = [MATS["book_red"], MATS["book_blue"], MATS["book_gold"], MATS["walnut"]]
    for s in range(5):
        sz = z0 + s * ((z1 - z0 - 0.035) / 4.0)
        make_box(coll, f"{name}_Sh{s}", sh0, sh1, v0 + 0.038, v1 - 0.038, sz, sz + 0.03, MATS["oak"])
        if s < 4:
            span = (v1 - v0) - 0.14
            nb = max(5, int(span / 0.08))
            for b in range(nb):
                bv = v0 + 0.075 + b * (span / nb)
                bh = 0.24 + ((b * 5 + s * 3) % 4) * 0.025
                make_box(coll, f"{name}_Bk{s}_{b}", sh0 + 0.04, sh1 - 0.04, bv, bv + 0.055, sz + 0.034, sz + 0.034 + bh, bmats[(b + s) % 4])
