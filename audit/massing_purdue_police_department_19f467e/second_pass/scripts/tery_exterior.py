"""Dual-wythe exterior shell (zero raw brick indoors!), photo-faithful centered
East Entrance Canopy w/ 3-bay X-cross-bracing, exact aerial rooftop HVAC network,
SW Sally-Port canopy, West patrol entry + generator, South monument & Blue Light,
and organic perennial/conifer landscaping for R159 Purdue Police Department (TERY).
"""

import math
from tery_core import (
    Z_F1, Z_FLOOR_TOP, Z_F1_CEIL, Z_WALL_TOP,
    Z_FASCIA_BOT, Z_FASCIA_TOP, Z_CANOPY_TOP,
)
from tery_mesh import MeshBucket, add_area_light


def _build_ribbon_wall_u(b_ext, b_int, b_glass, u_out, inward_sign, v0, v1,
                         openings, z_bot=0.00, z_top=Z_WALL_TOP):
    """Dual-wythe exterior wall along constant U (0.21 m brick outside + 0.08 m plaster inside).
    Zero raw exterior brick indoors, zero SAT mullion/transom overlaps, 0 blocked glazing!
    openings: list of (va, vb, kind) in {'ribbon', 'clerestory', 'door'}.
    """
    t_ext = 0.20
    t_int = 0.08
    gap = 0.025  # 25 mm cavity break between brick & plaster wythes
    if inward_sign < 0:  # East wall (+U out, -U in)
        ue0, ue1 = u_out - t_ext, u_out
        ui0, ui1 = u_out - t_ext - gap - t_int, u_out - t_ext - gap
    else:  # West wall (-U out, +U in)
        ue0, ue1 = u_out, u_out + t_ext
        ui0, ui1 = u_out + t_ext + gap, u_out + t_ext + gap + t_int

    u_glass = u_out + inward_sign * 0.13
    u_sp0, u_sp1 = sorted([u_out + inward_sign * 0.075, u_out + inward_sign * 0.185])
    # Horizontal frame bars strictly narrower than vertical mullions by >= 12 mm each side!
    u_hf0, u_hf1 = sorted([u_out + inward_sign * 0.08, u_out + inward_sign * 0.18])
    u_vm0, u_vm1 = sorted([u_out + inward_sign * 0.065, u_out + inward_sign * 0.195])

    def _solid_seg(va, vb):
        if vb <= va + 0.02:
            return
        b_ext.box(ue0, ue1, va, vb, z_bot, z_top, "brick")
        # Inset interior liner ends from wall corners by 0.32 m so U and V liners never cross!
        la = max(va + 0.01, v0 + 0.32)
        lb = min(vb - 0.01, v1 - 0.32)
        if lb > la + 0.02:
            b_int.box(ui0, ui1, la, lb, Z_FLOOR_TOP + 0.008, Z_F1_CEIL - 0.008, "plaster")
            if inward_sign < 0:
                b_int.box(ui0 - 0.022, ui0 - 0.004, la + 0.015, lb - 0.015,
                          Z_FLOOR_TOP + 0.018, Z_FLOOR_TOP + 0.12, "bronze")
            else:
                b_int.box(ui1 + 0.004, ui1 + 0.022, la + 0.015, lb - 0.015,
                          Z_FLOOR_TOP + 0.018, Z_FLOOR_TOP + 0.12, "bronze")

    cur = v0
    for va, vb, kind in sorted(openings, key=lambda x: x[0]):
        _solid_seg(cur, va)
        if kind == "ribbon":
            # Exterior brick plinth + limestone sill + header (spandrel placed per-bay between mullions -> 0 SAT!)
            b_ext.box(ue0, ue1, va + 0.008, vb - 0.008, z_bot, 0.26, "brick")
            b_ext.box(ue0 - 0.01, ue1 + 0.02, va + 0.008, vb - 0.008, 0.268, 0.32, "limestone")
            b_ext.box(ue0, ue1, va + 0.008, vb - 0.008, 3.168, z_top, "brick")
            # Interior plaster knee wall below window + interior walnut sill + baseboard!
            b_int.box(ui0, ui1, va + 0.01, vb - 0.01, Z_FLOOR_TOP + 0.008, 0.94, "plaster")
            b_int.box(ui0 - 0.015, ui1 + 0.015, va + 0.01, vb - 0.01, 0.948, 0.985, "walnut")
            b_int.box(ui0, ui1, va + 0.01, vb - 0.01, 3.168, Z_F1_CEIL - 0.008, "plaster")
            if inward_sign < 0:
                b_int.box(ui0 - 0.022, ui0 - 0.004, va + 0.015, vb - 0.015,
                          Z_FLOOR_TOP + 0.018, Z_FLOOR_TOP + 0.12, "bronze")
            else:
                b_int.box(ui1 + 0.004, ui1 + 0.022, va + 0.015, vb - 0.015,
                          Z_FLOOR_TOP + 0.018, Z_FLOOR_TOP + 0.12, "bronze")
            # Vertical mullions & per-bay spandrels/bars (strictly disjoint -> 0 SAT!)
            n_bays = max(1, int(round((vb - va) / 1.22)))
            dv = (vb - va) / n_bays
            for k in range(n_bays + 1):
                vm = va + k * dv
                b_ext.box(u_vm0, u_vm1, vm - 0.032, vm + 0.032, 0.328, 3.16, "bronze")
            for k in range(n_bays):
                b0 = va + k * dv + 0.040
                b1 = va + (k + 1) * dv - 0.040
                b_ext.box(u_sp0, u_sp1, b0, b1, 0.332, 0.972, "spandrel")
                b_ext.box(u_hf0, u_hf1, b0, b1, 0.980, 1.035, "bronze")
                b_ext.box(u_hf0, u_hf1, b0, b1, 1.480, 1.530, "bronze")
                b_ext.box(u_hf0, u_hf1, b0, b1, 3.105, 3.160, "bronze")
                g0, g1 = b0 + 0.006, b1 - 0.006
                for zb, zt in [(1.045, 1.47), (1.54, 3.095)]:
                    if inward_sign < 0:
                        b_glass.quad_uv((u_glass, g0, zb), (u_glass, g1, zb),
                                        (u_glass, g1, zt), (u_glass, g0, zt), "glass_ext")
                    else:
                        b_glass.quad_uv((u_glass, g1, zb), (u_glass, g0, zb),
                                        (u_glass, g0, zt), (u_glass, g1, zt), "glass_ext")
        elif kind == "clerestory":
            # High frosted privacy clerestory for ADA Restrooms (Z = 2.25..3.10, solid wall below!)
            b_ext.box(ue0, ue1, va + 0.008, vb - 0.008, z_bot, 2.22, "brick")
            b_ext.box(ue0 - 0.01, ue1 + 0.02, va + 0.008, vb - 0.008, 2.225, 2.28, "limestone")
            b_ext.box(ue0, ue1, va + 0.008, vb - 0.008, 3.165, z_top, "brick")
            b_int.box(ui0, ui1, va + 0.01, vb - 0.01, Z_FLOOR_TOP + 0.008, 2.24, "tile_restroom")
            b_int.box(ui0, ui1, va + 0.01, vb - 0.01, 3.165, Z_F1_CEIL - 0.008, "plaster")
            n_bays = max(1, int(round((vb - va) / 1.22)))
            dv = (vb - va) / n_bays
            for k in range(n_bays + 1):
                vm = va + k * dv
                b_ext.box(u_vm0, u_vm1, vm - 0.032, vm + 0.032, 2.285, 3.16, "bronze")
            for k in range(n_bays):
                b0 = va + k * dv + 0.038
                b1 = va + (k + 1) * dv - 0.038
                b_ext.box(u_hf0, u_hf1, b0, b1, 2.285, 2.335, "bronze")
                b_ext.box(u_hf0, u_hf1, b0, b1, 3.105, 3.16, "bronze")
                g0, g1 = b0 + 0.006, b1 - 0.006
                if inward_sign < 0:
                    b_glass.quad_uv((u_glass, g0, 2.345), (u_glass, g1, 2.345),
                                    (u_glass, g1, 3.095), (u_glass, g0, 3.095), "glass_frosted")
                else:
                    b_glass.quad_uv((u_glass, g1, 2.345), (u_glass, g0, 2.345),
                                    (u_glass, g0, 3.095), (u_glass, g1, 3.095), "glass_frosted")
        elif kind == "clerestory":
            # High frosted privacy clerestory along constant V (solid brick + tile wall below Z=2.25!)
            b_ext.box(ua + 0.008, ub - 0.008, ve0, ve1, z_bot, 2.22, "brick")
            b_ext.box(ua + 0.008, ub - 0.008, ve0 - 0.01, ve1 + 0.02, 2.228, 2.28, "limestone")
            b_ext.box(ua + 0.008, ub - 0.008, ve0, ve1, 3.168, z_top, "brick")
            b_int.box(ua + 0.01, ub - 0.01, vi0, vi1, Z_FLOOR_TOP + 0.008, 2.24, "tile_restroom")
            b_int.box(ua + 0.01, ub - 0.01, vi0, vi1, 3.168, Z_F1_CEIL - 0.008, "plaster")
            n_bays = max(1, int(round((ub - ua) / 1.22)))
            du = (ub - ua) / n_bays
            for k in range(n_bays + 1):
                um = ua + k * du
                b_ext.box(um - 0.032, um + 0.032, v_vm0, v_vm1, 2.288, 3.16, "bronze")
            for k in range(n_bays):
                b0 = ua + k * du + 0.040
                b1 = ua + (k + 1) * du - 0.040
                b_ext.box(b0, b1, v_hf0, v_hf1, 2.288, 2.338, "bronze")
                b_ext.box(b0, b1, v_hf0, v_hf1, 3.105, 3.160, "bronze")
                g0, g1 = b0 + 0.006, b1 - 0.006
                if inward_sign < 0:
                    b_glass.quad_uv((g1, v_glass, 2.348), (g0, v_glass, 2.348),
                                    (g0, v_glass, 3.095), (g1, v_glass, 3.095), "glass_frosted")
                else:
                    b_glass.quad_uv((g0, v_glass, 2.348), (g1, v_glass, 2.348),
                                    (g1, v_glass, 3.095), (g0, v_glass, 3.095), "glass_frosted")
        elif kind == "door":
            b_ext.box(ue0, ue1, va + 0.008, vb - 0.008, 3.165, z_top, "brick")
            b_int.box(ui0, ui1, va + 0.01, vb - 0.01, 3.165, Z_F1_CEIL - 0.008, "plaster")
            vmid = 0.5 * (va + vb)
            splits = [va, vmid - 0.88, vmid, vmid + 0.88, vb] if (vb - va) >= 2.6 else [va, vmid, vb]
            for sv in splits:
                b_ext.box(u_vm0, u_vm1, sv - 0.036, sv + 0.036, 0.04, 3.16, "bronze")
            for k in range(len(splits) - 1):
                b0 = splits[k] + 0.042
                b1 = splits[k + 1] - 0.042
                is_leaf = (len(splits) == 3) or (k in (1, 2))
                b_ext.box(u_hf0, u_hf1, b0, b1, 0.04, 0.08, "chrome")
                b_ext.box(u_hf0, u_hf1, b0, b1, 2.28, 2.335, "bronze")
                b_ext.box(u_hf0, u_hf1, b0, b1, 3.105, 3.16, "bronze")
                if is_leaf:
                    b_ext.box(u_hf0, u_hf1, b0, b1, 0.085, 0.28, "bronze")
                    p0, p1 = sorted([u_out + inward_sign * 0.015, u_out + inward_sign * 0.05])
                    b_ext.box(p0, p1, b0 + 0.08, b1 - 0.08, 1.04, 1.08, "chrome")
                g0, g1 = b0 + 0.008, b1 - 0.008
                zb_low = 0.29 if is_leaf else 0.095
                for zb, zt in [(zb_low, 2.27), (2.345, 3.095)]:
                    if inward_sign < 0:
                        b_glass.quad_uv((u_glass, g0, zb), (u_glass, g1, zb),
                                        (u_glass, g1, zt), (u_glass, g0, zt), "glass_ext")
                    else:
                        b_glass.quad_uv((u_glass, g1, zb), (u_glass, g0, zb),
                                        (u_glass, g0, zt), (u_glass, g1, zt), "glass_ext")
        cur = vb
    _solid_seg(cur, v1)


def _build_ribbon_wall_v(b_ext, b_int, b_glass, v_out, inward_sign, u0, u1,
                         openings, z_bot=0.00, z_top=Z_WALL_TOP):
    """Dual-wythe exterior wall along constant V (0.21 m brick outside + 0.08 m plaster inside)."""
    t_ext = 0.20
    t_int = 0.08
    gap = 0.025
    if inward_sign < 0:  # North wall (+V out, -V in)
        ve0, ve1 = v_out - t_ext, v_out
        vi0, vi1 = v_out - t_ext - gap - t_int, v_out - t_ext - gap
    else:  # South wall (-V out, +V in)
        ve0, ve1 = v_out, v_out + t_ext
        vi0, vi1 = v_out + t_ext + gap, v_out + t_ext + gap + t_int

    v_glass = v_out + inward_sign * 0.13
    v_sp0, v_sp1 = sorted([v_out + inward_sign * 0.075, v_out + inward_sign * 0.185])
    v_hf0, v_hf1 = sorted([v_out + inward_sign * 0.08, v_out + inward_sign * 0.18])
    v_vm0, v_vm1 = sorted([v_out + inward_sign * 0.065, v_out + inward_sign * 0.195])

    def _solid_seg(ua, ub):
        if ub <= ua + 0.02:
            return
        b_ext.box(ua, ub, ve0, ve1, z_bot, z_top, "brick")
        la = max(ua + 0.01, u0 + 0.24)
        lb = min(ub - 0.01, u1 - 0.24)
        if lb > la + 0.02:
            b_int.box(la, lb, vi0, vi1, Z_FLOOR_TOP + 0.008, Z_F1_CEIL - 0.008, "plaster")
            if inward_sign < 0:
                b_int.box(la + 0.015, lb - 0.015, vi0 - 0.022, vi0 - 0.004,
                          Z_FLOOR_TOP + 0.018, Z_FLOOR_TOP + 0.12, "bronze")
            else:
                b_int.box(la + 0.015, lb - 0.015, vi1 + 0.004, vi1 + 0.022,
                          Z_FLOOR_TOP + 0.018, Z_FLOOR_TOP + 0.12, "bronze")

    cur = u0
    for ua, ub, kind in sorted(openings, key=lambda x: x[0]):
        _solid_seg(cur, ua)
        if kind == "ribbon":
            b_ext.box(ua + 0.008, ub - 0.008, ve0, ve1, z_bot, 0.26, "brick")
            b_ext.box(ua + 0.008, ub - 0.008, ve0 - 0.01, ve1 + 0.02, 0.268, 0.32, "limestone")
            b_ext.box(ua + 0.008, ub - 0.008, ve0, ve1, 3.168, z_top, "brick")
            b_int.box(ua + 0.01, ub - 0.01, vi0, vi1, Z_FLOOR_TOP + 0.008, 0.94, "plaster")
            b_int.box(ua + 0.01, ub - 0.01, vi0 - 0.015, vi1 + 0.015, 0.948, 0.985, "walnut")
            b_int.box(ua + 0.01, ub - 0.01, vi0, vi1, 3.168, Z_F1_CEIL - 0.008, "plaster")
            if inward_sign < 0:
                b_int.box(ua + 0.015, ub - 0.015, vi0 - 0.022, vi0 - 0.004,
                          Z_FLOOR_TOP + 0.018, Z_FLOOR_TOP + 0.12, "bronze")
            else:
                b_int.box(ua + 0.015, ub - 0.015, vi1 + 0.004, vi1 + 0.022,
                          Z_FLOOR_TOP + 0.018, Z_FLOOR_TOP + 0.12, "bronze")
            n_bays = max(1, int(round((ub - ua) / 1.22)))
            du = (ub - ua) / n_bays
            for k in range(n_bays + 1):
                um = ua + k * du
                b_ext.box(um - 0.032, um + 0.032, v_vm0, v_vm1, 0.328, 3.16, "bronze")
            for k in range(n_bays):
                b0 = ua + k * du + 0.040
                b1 = ua + (k + 1) * du - 0.040
                b_ext.box(b0, b1, v_sp0, v_sp1, 0.332, 0.972, "spandrel")
                b_ext.box(b0, b1, v_hf0, v_hf1, 0.980, 1.035, "bronze")
                b_ext.box(b0, b1, v_hf0, v_hf1, 1.480, 1.530, "bronze")
                b_ext.box(b0, b1, v_hf0, v_hf1, 3.105, 3.160, "bronze")
                g0, g1 = b0 + 0.006, b1 - 0.006
                for zb, zt in [(1.045, 1.47), (1.54, 3.095)]:
                    if inward_sign < 0:
                        b_glass.quad_uv((g1, v_glass, zb), (g0, v_glass, zb),
                                        (g0, v_glass, zt), (g1, v_glass, zt), "glass_ext")
                    else:
                        b_glass.quad_uv((g0, v_glass, zb), (g1, v_glass, zb),
                                        (g1, v_glass, zt), (g0, v_glass, zt), "glass_ext")
        elif kind == "clerestory":
            # High frosted privacy clerestory along constant V (solid brick + tile wall below Z=2.25!)
            b_ext.box(ua + 0.008, ub - 0.008, ve0, ve1, z_bot, 2.22, "brick")
            b_ext.box(ua + 0.008, ub - 0.008, ve0 - 0.01, ve1 + 0.02, 2.228, 2.28, "limestone")
            b_ext.box(ua + 0.008, ub - 0.008, ve0, ve1, 3.168, z_top, "brick")
            b_int.box(ua + 0.01, ub - 0.01, vi0, vi1, Z_FLOOR_TOP + 0.008, 2.24, "tile_restroom")
            b_int.box(ua + 0.01, ub - 0.01, vi0, vi1, 3.168, Z_F1_CEIL - 0.008, "plaster")
            n_bays = max(1, int(round((ub - ua) / 1.22)))
            du = (ub - ua) / n_bays
            for k in range(n_bays + 1):
                um = ua + k * du
                b_ext.box(um - 0.032, um + 0.032, v_vm0, v_vm1, 2.288, 3.16, "bronze")
            for k in range(n_bays):
                b0 = ua + k * du + 0.040
                b1 = ua + (k + 1) * du - 0.040
                b_ext.box(b0, b1, v_hf0, v_hf1, 2.288, 2.338, "bronze")
                b_ext.box(b0, b1, v_hf0, v_hf1, 3.105, 3.160, "bronze")
                g0, g1 = b0 + 0.006, b1 - 0.006
                if inward_sign < 0:
                    b_glass.quad_uv((g1, v_glass, 2.348), (g0, v_glass, 2.348),
                                    (g0, v_glass, 3.095), (g1, v_glass, 3.095), "glass_frosted")
                else:
                    b_glass.quad_uv((g0, v_glass, 2.348), (g1, v_glass, 2.348),
                                    (g1, v_glass, 3.095), (g0, v_glass, 3.095), "glass_frosted")
        elif kind == "door":
            b_ext.box(ua + 0.008, ub - 0.008, ve0, ve1, 3.165, z_top, "brick")
            b_int.box(ua + 0.01, ub - 0.01, vi0, vi1, 3.165, Z_F1_CEIL - 0.008, "plaster")
            umid = 0.5 * (ua + ub)
            splits = [ua, umid - 0.88, umid, umid + 0.88, ub]
            for su in splits:
                b_ext.box(su - 0.036, su + 0.036, v_vm0, v_vm1, 0.04, 3.16, "bronze")
            for k in range(len(splits) - 1):
                b0 = splits[k] + 0.042
                b1 = splits[k + 1] - 0.042
                is_leaf = k in (1, 2)
                b_ext.box(b0, b1, v_hf0, v_hf1, 0.04, 0.08, "chrome")
                b_ext.box(b0, b1, v_hf0, v_hf1, 2.28, 2.335, "bronze")
                b_ext.box(b0, b1, v_hf0, v_hf1, 3.105, 3.16, "bronze")
                if is_leaf:
                    b_ext.box(b0, b1, v_hf0, v_hf1, 0.085, 0.28, "bronze")
                    p0, p1 = sorted([v_out + inward_sign * 0.015, v_out + inward_sign * 0.05])
                    b_ext.box(b0 + 0.08, b1 - 0.08, p0, p1, 1.04, 1.08, "chrome")
                g0, g1 = b0 + 0.008, b1 - 0.008
                zb_low = 0.29 if is_leaf else 0.095
                for zb, zt in [(zb_low, 2.27), (2.345, 3.095)]:
                    if inward_sign < 0:
                        b_glass.quad_uv((g1, v_glass, zb), (g0, v_glass, zb),
                                        (g0, v_glass, zt), (g1, v_glass, zt), "glass_ext")
                    else:
                        b_glass.quad_uv((g0, v_glass, zb), (g1, v_glass, zb),
                                        (g1, v_glass, zt), (g0, v_glass, zt), "glass_ext")
        elif kind == "garage":
            b_ext.box(ua + 0.008, ub - 0.008, ve0, ve1, 2.86, z_top, "brick")
            b_int.box(ua + 0.01, ub - 0.01, vi0, vi1, 2.86, Z_F1_CEIL - 0.008, "plaster")
            b_ext.box(ua, ub, v_vm0, v_vm1, 2.76, 2.85, "bronze")
            b_ext.box(ua, ua + 0.08, v_vm0, v_vm1, 0.04, 2.75, "bronze")
            b_ext.box(ub - 0.08, ub, v_vm0, v_vm1, 0.04, 2.75, "bronze")
            for p in range(5):
                pz0 = 0.06 + p * 0.535
                pz1 = pz0 + 0.515
                b_ext.box(ua + 0.09, ub - 0.09, v_sp0, v_sp1, pz0, pz1, "paper_white")
                if p == 3:
                    for wl in range(4):
                        wu0 = ua + 0.26 + wl * ((ub - ua - 0.52) / 4.0)
                        wu1 = wu0 + ((ub - ua - 0.52) / 4.0) - 0.12
                        b_ext.box(wu0, wu1, v_sp0 - 0.024, v_sp1 + 0.024,
                                  pz0 + 0.12, pz1 - 0.12, "bronze")
        cur = ub
    _solid_seg(cur, u1)


def build_exterior(fr, mats, col, root):
    b_ext = MeshBucket("TERY_Exterior_Masonry", fr, mats)
    b_int_liner = MeshBucket("TERY_Interior_Wall_Liners", fr, mats)
    b_glass = MeshBucket("TERY_Exterior_Glazing", fr, mats)
    b_roof = MeshBucket("TERY_Roof_HVAC", fr, mats)
    b_site = MeshBucket("TERY_Site_Canopy_Landscaping", fr, mats)

    u_w, u_sw, u_ne, u_se, u_e = fr.u_w, fr.u_sw, fr.u_ne, fr.u_se, fr.u_e
    v_s, v_se, v_sw, v_ne, v_n = fr.v_s, fr.v_se, fr.v_sw, fr.v_ne, fr.v_n

    # 1. Exact GIS FID 275 Foundation Plinth (strictly clear of central basement pit u=-6.8..5.1, v=-3.8..3.2!)
    def _add_footprint_rects(bucket, pad, z0, z1, mat_key):
        eps = 0.008
        bucket.box(u_w - pad, u_ne + pad, v_ne + pad + eps, v_n + pad, z0, z1, mat_key)
        bucket.box(u_w - pad, u_e + pad, v_sw - pad, v_ne + pad, z0, z1, mat_key)
        bucket.box(u_sw - pad, u_e + pad, v_se - pad, v_sw - pad - eps, z0, z1, mat_key)
        bucket.box(u_sw - pad, u_se + pad, v_s - pad, v_se - pad - eps, z0, z1, mat_key)

    # Plinth split cleanly around basement footprint (u = -6.85..5.15, v = -3.85..3.25) -> stairwell & basement lights 100% open!
    b_ext.box(u_w - 0.03, u_ne + 0.03, v_ne + 0.04, v_n + 0.03, -0.35, -0.015, "limestone")
    b_ext.box(u_w - 0.03, u_e + 0.03, 3.26, v_ne + 0.03, -0.35, -0.015, "limestone")
    b_ext.box(u_w - 0.03, -6.86, -3.86, 3.25, -0.35, -0.015, "limestone")
    b_ext.box(5.16, u_e + 0.03, -3.86, 3.25, -0.35, -0.015, "limestone")
    b_ext.box(u_w - 0.03, u_e + 0.03, v_sw - 0.03, -3.87, -0.35, -0.015, "limestone")
    b_ext.box(u_sw - 0.03, u_e + 0.03, v_se - 0.03, v_sw - 0.04, -0.35, -0.015, "limestone")
    b_ext.box(u_sw - 0.03, u_se + 0.03, v_s - 0.03, v_se - 0.04, -0.35, -0.015, "limestone")

    # 2. Structural 1F Concrete Slab (strictly split around basement stairwell u=-6.6..-2.8, v=-1.0..+3.0)
    b_ext.box(u_w + 0.32, u_e - 0.32, 3.06, v_ne - 0.32, -0.18, Z_F1, "concrete_raw")
    b_ext.box(u_w + 0.32, u_ne - 0.32, v_ne - 0.30, v_n - 0.32, -0.18, Z_F1, "concrete_raw")
    b_ext.box(u_w + 0.32, -6.66, -1.04, 3.04, -0.18, Z_F1, "concrete_raw")
    b_ext.box(-2.74, u_e - 0.32, -1.04, 3.04, -0.18, Z_F1, "concrete_raw")
    b_ext.box(u_w + 0.32, u_e - 0.32, v_sw + 0.32, -1.06, -0.18, Z_F1, "concrete_raw")
    b_ext.box(u_sw + 0.32, u_e - 0.32, v_se + 0.32, v_sw + 0.30, -0.18, Z_F1, "concrete_raw")
    b_ext.box(u_sw + 0.32, u_se - 0.32, v_s + 0.32, v_se + 0.30, -0.18, Z_F1, "concrete_raw")

    # 3. All 10 Dual-Wythe Exterior Walls (1:1 to GIS FID 275, real East photo & aerial!)
    # East Main Curtain Wall (u = u_e, v_se..v_ne):
    # Centered East canopy at v = -3.4..+2.8; solid brick pier at +1.8..+3.3; long ribbons N & S!
    _build_ribbon_wall_u(
        b_ext, b_int_liner, b_glass, u_e, -1, v_se + 0.22, v_ne - 0.22,
        openings=[
            (v_se + 1.4, -18.8, "clerestory"),  # ADA Restroom frosted privacy clerestory
            (-17.8, -10.4, "ribbon"),           # Community Training Room ribbon
            (-9.4, -3.6, "ribbon"),             # Public Lobby South sunlit ribbon
            (-0.15, 1.75, "door"),              # Centered East Canopy Main Entrance Doors!
            (3.35, 14.4, "ribbon"),             # EOC / OEP long Mid-Century ribbon (photo!)
            (15.4, 24.4, "ribbon"),             # Admin & Chief's Office ribbon
        ],
    )
    _build_ribbon_wall_v(b_ext, b_int_liner, b_glass, v_ne, -1, u_ne + 0.22, u_e,
                         openings=[(u_ne + 1.2, u_e - 1.2, "ribbon")])
    _build_ribbon_wall_u(b_ext, b_int_liner, b_glass, u_ne, -1, v_ne - 0.20, v_n - 0.22, openings=[])
    _build_ribbon_wall_v(
        b_ext, b_int_liner, b_glass, v_n, -1, u_w, u_ne,
        openings=[(u_w + 1.6, -7.6, "ribbon"), (-5.8, u_ne - 1.4, "ribbon")],
    )
    _build_ribbon_wall_u(
        b_ext, b_int_liner, b_glass, u_w, +1, v_sw + 0.22, v_n - 0.22,
        openings=[
            (v_sw + 1.6, -4.4, "ribbon"),
            (-2.0, 1.0, "door"),                # West Patrol Entry Doors (aligned w/ cross corridor!)
            (3.4, 13.8, "ribbon"),              # Patrol Squad Bullpen ribbon
            (16.2, 28.4, "ribbon"),             # Break Room West ribbon
        ],
    )
    _build_ribbon_wall_v(b_ext, b_int_liner, b_glass, v_sw, +1, u_w, u_sw - 0.22,
                         openings=[(u_w + 2.2, u_sw - 1.6, "garage")])
    _build_ribbon_wall_u(b_ext, b_int_liner, b_glass, u_sw, +1, v_s + 0.22, v_sw + 0.20,
                         openings=[(v_s + 1.6, -25.0, "ribbon")])
    _build_ribbon_wall_v(
        b_ext, b_int_liner, b_glass, v_s, +1, u_sw, u_se,
        openings=[(u_sw + 1.2, -3.2, "ribbon"), (-2.2, 1.8, "door"), (2.8, u_se - 1.0, "ribbon")],
    )
    _build_ribbon_wall_u(b_ext, b_int_liner, b_glass, u_se, -1, v_s + 0.22, v_se + 0.20, openings=[])
    _build_ribbon_wall_v(b_ext, b_int_liner, b_glass, v_se, +1, u_se, u_e,
                         openings=[(u_se + 1.2, u_e - 1.2, "clerestory")])

    # Interior corner plaster/tile pilasters sealing all interior & reflex wall corners (ZERO raw brick indoors!)
    corners_in = [
        (u_e - 0.30, v_se + 0.30, "tile_restroom"),
        (u_e - 0.30, v_ne - 0.30, "plaster"),
        (u_ne - 0.30, v_ne - 0.30, "plaster"),
        (u_ne + 0.24, v_ne - 0.30, "plaster"),   # Seals reflex NE corner in Chief's Office (int_04)!
        (u_ne - 0.30, v_n - 0.30, "plaster"),
        (u_w + 0.30, v_n - 0.30, "plaster"),
        (u_w + 0.30, v_sw + 0.30, "plaster"),
        (u_sw + 0.30, v_sw + 0.30, "plaster"),
        (u_sw + 0.30, v_s + 0.30, "plaster"),
        (u_se - 0.30, v_s + 0.30, "plaster"),
        (u_se - 0.30, v_se + 0.30, "tile_restroom"),
        (u_se + 0.24, v_se + 0.30, "tile_restroom"),  # Seals reflex SE restroom corner past rightmost clerestory (int_09)!
    ]
    for cu_c, cv_c, cmat in corners_in:
        b_int_liner.box(cu_c - 0.16, cu_c + 0.16, cv_c - 0.16, cv_c + 0.16,
                        Z_FLOOR_TOP + 0.032, Z_F1_CEIL - 0.022, cmat)
    # Seal SW return of ADA Restroom South wall cleanly between corridor (5.09) and pilaster (u_se - 0.48)!
    b_int_liner.box(5.09, u_se - 0.48, v_se + 0.22, v_se + 0.34,
                    Z_FLOOR_TOP + 0.044, 2.24, "tile_restroom")
    b_int_liner.box(5.09, u_se - 0.48, v_se + 0.22, v_se + 0.34,
                    2.25, Z_F1_CEIL - 0.034, "plaster")

    # 4. Bold Two-Tier Mid-Century Terracotta-Red Roof Fascia + Dark-Bronze Cap + EPDM Deck
    # Built as 100% CONVEX rectangular bands -> ZERO black concave triangulation triangles!
    _add_footprint_rects(b_roof, 0.16, Z_FASCIA_BOT, Z_FASCIA_BOT + 0.24, "fascia_red")
    _add_footprint_rects(b_roof, 0.22, Z_FASCIA_BOT + 0.248, Z_FASCIA_TOP, "fascia_red")
    _add_footprint_rects(b_roof, 0.245, Z_FASCIA_TOP + 0.008, Z_FASCIA_TOP + 0.06, "bronze")
    _add_footprint_rects(b_roof, -0.12, Z_FASCIA_TOP + 0.068, Z_FASCIA_TOP + 0.095, "roof_epdm")
    z_r = Z_FASCIA_TOP + 0.095

    # 5. Exact Aerial Rooftop Mechanical Network (1:1 to world_imagery_tery_area.jpg & East photo!)
    # Central rectangular AHU right behind East canopy (u = 6.4..11.4, v = -0.6..3.2)
    b_roof.box(6.4, 11.4, -0.6, 3.2, z_r + 0.01, z_r + 0.22, "steel_dark")
    b_roof.box(6.55, 11.25, -0.45, 3.05, z_r + 0.23, z_r + 1.48, "galv")
    for lz in (0.42, 0.64, 0.86, 1.08, 1.28):
        b_roof.box(11.26, 11.34, -0.1, 2.7, z_r + lz, z_r + lz + 0.09, "bronze")
    # Gleaming long East N-S cylindrical trunk duct (visible above terracotta fascia in real photo!)
    du_e1, du_e2 = u_e - 2.1, u_e - 4.0
    dz = z_r + 0.56
    b_roof.pipe((du_e1, -22.5, dz), (du_e1, 23.0, dz), 0.34, "galv", segs=18)
    b_roof.pipe((du_e2, 3.2, dz - 0.06), (du_e2, 22.0, dz - 0.06), 0.24, "galv", segs=14)
    for dv in range(-20, 23, 4):
        b_roof.box(du_e1 - 0.42, du_e1 + 0.42, dv - 0.06, dv + 0.06, z_r + 0.01, z_r + 0.22, "steel_dark")
    # Twin parallel E-W galvanized trunk ducts (v = +4.4 and v = -1.4) + 4 North + 1 South branches!
    b_roof.pipe((-12.8, 4.4, dz), (10.2, 4.4, dz), 0.30, "galv", segs=16)
    b_roof.pipe((-12.8, -1.4, dz), (10.2, -1.4, dz), 0.30, "galv", segs=16)
    b_roof.pipe((11.2, 1.3, dz), (du_e1, 1.3, dz), 0.32, "galv", segs=16)
    for nu in (-12.8, -8.1, -4.6, 2.1):
        b_roof.pipe((nu, 4.4, dz - 0.04), (nu, 25.0, dz - 0.04), 0.22, "galv", segs=14)
        for dv in (8, 15, 22):
            b_roof.box(nu - 0.30, nu + 0.30, dv - 0.05, dv + 0.05, z_r + 0.01, z_r + 0.26, "steel_dark")
    b_roof.pipe((2.3, -24.5, dz - 0.06), (2.3, -1.4, dz - 0.06), 0.24, "galv", segs=14)
    # Iconic 2x3 cluster of 6 NE rooftop exhaust vents (matches Esri aerial!)
    for eu in (8.6, 10.1, 11.6):
        for ev in (20.4, 22.4):
            b_roof.box(eu - 0.32, eu + 0.32, ev - 0.32, ev + 0.32, z_r + 0.01, z_r + 0.28, "steel_dark")
            b_roof.cylinder_z(eu, ev, z_r + 0.29, z_r + 0.52, 0.36, "galv", segs=14)
            b_roof.cylinder_z(eu, ev, z_r + 0.53, z_r + 0.64, 0.44, "galv", segs=14)
    # Roof access hatch & SW diagonal cricket curb
    b_roof.box(-2.0, -0.4, 6.0, 7.4, z_r + 0.01, z_r + 0.38, "galv")
    b_roof.box(-2.1, -0.3, 5.9, 7.5, z_r + 0.39, z_r + 0.46, "bronze")
    b_roof.pipe((u_sw + 1.2, v_sw - 0.4, z_r + 0.08), (u_se - 0.6, v_se + 0.6, z_r + 0.08), 0.12, "roof_epdm", segs=8)

    # 6. Iconic Centered East Entrance Canopy (1:1 to purdue_terry_house_photo.jpg & aerial!)
    cu0, cu1 = u_e + 0.24, u_e + 3.85
    cv0, cv1 = -3.45, 2.95
    # Two-tier stepped terracotta-red canopy fascia (Z = 3.44..4.18 m!)
    b_site.box(cu0, cu1, cv0, cv1, 3.44, 3.84, "fascia_red")
    b_site.box(cu0 - 0.02, cu1 + 0.08, cv0 - 0.08, cv1 + 0.08, 3.848, Z_CANOPY_TOP, "fascia_red")
    b_site.box(cu0 - 0.03, cu1 + 0.10, cv0 - 0.10, cv1 + 0.10, Z_CANOPY_TOP + 0.008, Z_CANOPY_TOP + 0.055, "bronze")
    b_site.box(cu0 + 0.14, cu1 - 0.14, cv0 + 0.14, cv1 - 0.14, 3.37, 3.43, "act_ceil")
    for idx, (du, dv) in enumerate([
        (u_e + 1.25, -2.0), (u_e + 1.25, 0.75), (u_e + 2.85, -2.0), (u_e + 2.85, 0.75)
    ]):
        b_site.cylinder_z(du, dv, 3.34, 3.368, 0.10, "chrome", segs=12)
        b_site.cylinder_z(du, dv, 3.33, 3.339, 0.08, "emit_warm", segs=12)
        if idx in (1, 3):
            add_area_light(col, root, fr, f"Light_EastCanopy_{idx}", du, dv, 3.26, 0.6, 1.8, 65.0)
    # Crisp bronze PUPD plaque on the solid brick entrance pier directly North of East doors!
    b_site.sign_on_wall("+U", u_e, 2.52, 1.72, 1.18, 0.54, "TERY_Sign_East_Canopy",
                        frame_mat="bronze", depth=0.028, border=0.025)
    # Low Purdue red-brick planter knee wall w/ Indiana limestone coping (South half of canopy!)
    b_site.box(u_e + 2.96, u_e + 3.74, -3.38, -0.22, -0.04, 0.74, "brick")
    b_site.box(u_e + 2.90, u_e + 3.80, -3.44, -0.16, 0.748, 0.825, "limestone")
    # 4 Slender Dark-Bronze Posts + EXACT 3 Bays of Diagonal X-Cross-Bracing (matches photo!)
    col_u = u_e + 3.35
    post_vs = [-3.22, -2.26, -1.30, -0.34]
    for pv in post_vs:
        b_site.box(col_u - 0.055, col_u + 0.055, pv - 0.055, pv + 0.055, 0.83, 3.365, "bronze")
    # Top & bottom horizontal bronze rails along X-braced bays
    for k in range(3):
        va_b, vb_b = post_vs[k] + 0.06, post_vs[k + 1] - 0.06
        b_site.box(col_u - 0.035, col_u + 0.035, va_b, vb_b, 0.84, 0.90, "bronze")
        b_site.box(col_u - 0.035, col_u + 0.035, va_b, vb_b, 3.28, 3.34, "bronze")
        b_site.pipe((col_u - 0.022, va_b, 0.91), (col_u - 0.022, vb_b, 3.27), 0.019, "bronze", segs=10)
        b_site.pipe((col_u + 0.022, vb_b, 0.91), (col_u + 0.022, va_b, 3.27), 0.019, "bronze", segs=10)
    # South return post & X-brace + North canopy corner post beside brick pier
    b_site.box(u_e + 1.48, u_e + 1.60, -3.28, -3.16, -0.02, 3.365, "bronze")
    b_site.pipe((u_e + 1.62, -3.242, 0.90), (col_u - 0.06, -3.242, 3.28), 0.018, "bronze", segs=10)
    b_site.pipe((col_u - 0.06, -3.198, 0.90), (u_e + 1.62, -3.198, 3.28), 0.018, "bronze", segs=10)
    b_site.box(col_u - 0.06, col_u + 0.06, 2.58, 2.70, -0.02, 3.365, "bronze")

    # 7. South Entrance Brow, Plaza, Brick/Limestone Monument Sign & Purdue Blue Light!
    b_site.box(-3.6, 3.2, v_s - 2.35, v_s - 0.06, 3.16, 3.56, "fascia_red")
    b_site.box(-3.64, 3.24, v_s - 2.39, v_s - 0.04, 3.568, 3.62, "bronze")
    for su in (-3.25, 2.85):
        b_site.box(su - 0.07, su + 0.07, v_s - 2.15, v_s - 2.01, 0.015, 3.155, "bronze")
    add_area_light(col, root, fr, "Light_SouthCanopy", -0.2, v_s - 1.2, 3.08, 2.2, 0.6, 55.0)
    b_site.box(u_sw - 1.2, u_se + 1.2, v_s - 6.8, v_s - 0.06, -0.05, 0.01, "concrete_walk")
    b_site.box(2.2, 5.2, v_s - 4.4, v_s - 3.7, 0.015, 1.38, "brick")
    b_site.box(2.12, 5.28, v_s - 4.48, v_s - 3.62, 1.388, 1.49, "limestone")
    b_site.sign_on_wall("-V", 3.7, v_s - 4.4, 0.82, 2.10, 0.88, "TERY_Sign_South_Monument",
                        frame_mat="bronze", depth=0.03, border=0.04)
    # Purdue Blue Light Emergency Phone Column
    bu_p, bv_p = -4.6, v_s - 3.8
    b_site.box(bu_p - 0.24, bu_p + 0.24, bv_p - 0.24, bv_p + 0.24, 0.015, 0.14, "concrete_walk")
    b_site.box(bu_p - 0.16, bu_p + 0.16, bv_p - 0.16, bv_p + 0.16, 0.145, 2.52, "purdue_blue")
    b_site.cylinder_z(bu_p, bv_p, 2.525, 2.74, 0.13, "emit_blue", segs=16)
    b_site.sign_on_wall("-V", bu_p, bv_p - 0.16, 1.42, 0.26, 0.88, "TERY_Sign_BlueLight",
                        frame_mat="chrome", depth=0.015, border=0.012)

    # 8. SW Covered Patrol Sally-Port Canopy (tan metal roof deck on top matching Esri aerial!)
    b_site.box(u_w - 0.10, u_sw - 0.08, v_s + 2.4, v_sw - 0.08, 3.24, 3.46, "roof_tan")
    b_site.box(u_w - 0.14, u_sw - 0.06, v_s + 2.36, v_sw - 0.06, 3.468, 3.53, "bronze")
    b_site.box(u_w - 0.02, u_sw - 0.18, v_s + 2.48, v_sw - 0.18, 3.538, 3.575, "roof_tan")
    for sv in (v_s + 2.8, v_s + 7.2, v_sw - 1.2):
        b_site.box(u_w + 0.12, u_w + 0.28, sv - 0.08, sv + 0.08, 0.002, 3.235, "bronze")
    b_site.box(u_w - 1.6, u_sw - 0.06, v_s + 1.2, v_sw - 0.06, -0.055, -0.005, "asphalt")
    for bu_b in (u_w + 1.75, u_sw - 1.25):
        b_site.cylinder_z(bu_b, v_sw - 0.72, 0.002, 0.96, 0.085, "safety_yellow", segs=14)
        b_site.cylinder_z(bu_b, v_sw - 0.72, 0.965, 1.01, 0.072, "safety_yellow", segs=14)
    # 3 SW corner evergreens matching Esri aerial!
    for eu, ev, er, eh, sd in [
        (u_sw - 2.6, v_s - 2.4, 1.55, 4.5, 11),
        (u_sw - 5.2, v_s - 0.8, 1.40, 4.1, 17),
        (u_sw - 2.2, v_s - 5.2, 1.35, 3.8, 23),
    ]:
        b_site.evergreen_tree(eu, ev, -0.04, radius=er, height=eh, seed=sd)

    # 9. West Patrol Entry Canopy + Fenced Caterpillar Standby Generator Pad (matches aerial!)
    b_site.box(u_w - 2.35, u_w - 0.06, -3.2, 2.2, 3.18, 3.56, "fascia_red")
    b_site.box(u_w - 2.38, u_w - 0.05, -3.23, 2.23, 3.568, 3.62, "bronze")
    for wv in (-2.85, 1.85):
        b_site.box(u_w - 2.15, u_w - 2.01, wv - 0.07, wv + 0.07, 0.015, 3.175, "bronze")
    b_site.box(u_w - 3.6, u_w - 0.06, -3.8, 2.8, -0.05, 0.01, "concrete_walk")
    b_site.box(u_w - 4.4, u_w - 0.8, 7.2, 13.8, -0.04, 0.08, "concrete_raw")
    b_site.box(u_w - 3.7, u_w - 1.5, 8.4, 12.4, 0.088, 1.72, "safety_yellow")
    b_site.box(u_w - 3.5, u_w - 1.7, 8.7, 12.1, 1.728, 1.89, "steel_dark")
    b_site.cylinder_z(u_w - 2.6, 11.8, 1.895, 2.68, 0.10, "galv", segs=12)
    for fz in (0.45, 0.95, 1.45, 1.95):
        b_site.box(u_w - 4.35, u_w - 4.25, 7.38, 13.62, fz, fz + 0.18, "bronze")
        b_site.box(u_w - 4.24, u_w - 0.96, 7.25, 7.35, fz, fz + 0.18, "bronze")
        b_site.box(u_w - 4.24, u_w - 0.96, 13.65, 13.75, fz, fz + 0.18, "bronze")
    for fu, fv in [(u_w - 4.30, 7.30), (u_w - 4.30, 10.50), (u_w - 4.30, 13.70),
                   (u_w - 0.90, 7.30), (u_w - 0.90, 13.70)]:
        b_site.box(fu - 0.055, fu + 0.055, fv - 0.055, fv + 0.055, 0.088, 2.24, "bronze")

    # 10. East Sidewalk, Approach Walk & Lush Organic Flowering Perennial Beds (photo + aerial!)
    # Concrete entrance walk under canopy & straight path to Jischke Dr. sidewalk
    b_site.box(u_e + 0.08, u_e + 6.4, -0.22, 2.45, -0.05, 0.012, "concrete_walk")
    # Angled SE concrete walkway connecting South plaza & East entrance to Jischke sidewalk
    b_site.box(u_e + 6.42, u_e + 8.6, v_se - 2.0, v_ne + 2.0, -0.05, 0.010, "concrete_walk")
    # Flush-recessed dark mulch perennial foundation beds cleanly into grade w/ sleek bronze lawn edging!
    b_site.box(u_e + 0.08, u_e + 2.74, 3.05, v_ne - 0.35, -0.065, -0.008, "mulch")
    b_site.box(u_e + 2.76, u_e + 2.84, 3.05, v_ne - 0.35, -0.052, 0.012, "bronze")
    b_site.box(u_e + 0.08, u_e + 2.44, v_se + 0.40, -3.55, -0.065, -0.008, "mulch")
    b_site.box(u_e + 2.46, u_e + 2.54, v_se + 0.40, -3.55, -0.052, 0.012, "bronze")
    # Continuous lush fine-leaved flowering perennial mounds (exact match to photo!)
    for idx in range(19):
        sv = 3.55 + idx * 1.18
        if sv > v_ne - 0.7:
            break
        bloom = "flower_rose" if idx % 3 != 0 else "flower_lav"
        du_jit = ((idx * 17) % 7 - 3) * 0.075
        b_site.shrub_perennial(u_e + 1.38 + du_jit, sv, -0.01 + (idx % 5) * 0.011, 0.88, 0.84, "foliage", bloom, seed=idx * 7 + 11)
    for idx in range(19):
        sv = -4.1 - idx * 1.14
        if sv < v_se + 0.7:
            break
        bloom = "flower_lav" if idx < 6 else "flower_rose"
        du_jit = ((idx * 13) % 7 - 3) * 0.06
        b_site.shrub_perennial(u_e + 1.26 + du_jit, sv, -0.01 + (idx % 3) * 0.013, 0.86, 0.80, "foliage", bloom, seed=idx * 3 + 29)
    # Lush lavender salvia bed in low flush mulch strip in front of South canopy brick planter wall!
    b_site.box(u_e + 3.76, u_e + 4.95, -3.45, -0.15, -0.065, -0.008, "mulch")
    for idx, sv in enumerate([-3.05, -2.15, -1.25, -0.45]):
        b_site.shrub_perennial(u_e + 4.30, sv, -0.01, 0.72, 0.72, "foliage", "flower_lav", seed=41 + idx)
    # South monument raised limestone-curbed mulch planter beds flanking monument (zero flowers on bare concrete!)
    for mu0, mu1, mseed, mblm in [
        (5.26, 6.56, 51, "flower_rose"),
        (0.84, 2.14, 53, "flower_lav"),
    ]:
        mv0, mv1 = v_s - 4.44, v_s - 3.66
        b_site.box(mu0, mu1, mv0, mv1, 0.015, 0.14, "limestone")
        b_site.box(mu0 + 0.08, mu1 - 0.08, mv0 + 0.08, mv1 - 0.08, 0.145, 0.175, "mulch")
        b_site.shrub_perennial(0.5 * (mu0 + mu1), 0.5 * (mv0 + mv1), 0.17, 0.62, 0.66, "foliage", mblm, seed=mseed)

    for b in (b_ext, b_int_liner, b_glass, b_roof, b_site):
        b.build_object(col, root)
