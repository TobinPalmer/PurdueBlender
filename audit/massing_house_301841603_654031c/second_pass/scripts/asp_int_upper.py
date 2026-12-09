"""Levels 2 & 3 walkable interiors for Alpha Sigma Phi: Corridors, 25 Furnished Suites, L2/L3 Communal Bathrooms & L3 Chapter Room."""
import math
from asp_core import (
    GAP, Z_L1_CEIL, Z_L2_FLR, Z_L2_CEIL, Z_L3_FLR, Z_L3_CEIL,
    uvz, MeshBuilder, add_wall_u, add_wall_v, add_curved_chair, add_swivel_chair, add_invisible_area_light,
)
from asp_int_l1 import _add_chandelier, _add_door_casing_u, _add_door_casing_v, _add_recessed_vanity, _add_sofa


def _add_flush_light(mb: MeshBuilder, cu, cv, z_ceil, mats):
    mb.add_cyl_z(cu, cv, z_ceil - 0.032, z_ceil - GAP, 0.16, mats["brass"], segs=14)
    mb.add_cyl_z(cu, cv, z_ceil - 0.068, z_ceil - 0.036, 0.14, mats["led_warm"], segs=14)


def _add_bed_u(mb: MeshBuilder, u0, u1, v0, v1, z0, head_at_u0: bool, mat_duvet, mats):
    """Grounded walnut Twin XL platform bed oriented along U w/ mattress, duvet, headboard & plump pillow (0/0 SAT!)."""
    for lu in (u0 + 0.06, u1 - 0.06):
        for lv in (v0 + 0.06, v1 - 0.06):
            mb.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z0 + GAP, z0 + 0.24, mats["walnut"])
    mb.add_box(u0, u1, v0, v1, z0 + 0.245, z0 + 0.34, mats["walnut"])
    if head_at_u0:
        mb.add_box(u0, u0 + 0.06, v0, v1, z0 + 0.345, z0 + 1.06, mats["walnut"])
        mb.add_bevel_box(u0 + 0.068, u1 - 0.03, v0 + 0.03, v1 - 0.03, z0 + 0.345, z0 + 0.56, mats["fabric_cream"], 0.03)
        mb.add_bevel_box(u0 + 0.48, u1 - 0.02, v0 + 0.02, v1 - 0.02, z0 + 0.564, z0 + 0.635, mat_duvet, 0.025)
        mb.add_bevel_box(u0 + 0.08, u0 + 0.44, v0 + 0.12, v1 - 0.12, z0 + 0.564, z0 + 0.72, mats["fabric_cream"], 0.04)
    else:
        mb.add_box(u1 - 0.06, u1, v0, v1, z0 + 0.345, z0 + 1.06, mats["walnut"])
        mb.add_bevel_box(u0 + 0.03, u1 - 0.068, v0 + 0.03, v1 - 0.03, z0 + 0.345, z0 + 0.56, mats["fabric_cream"], 0.03)
        mb.add_bevel_box(u0 + 0.02, u1 - 0.48, v0 + 0.02, v1 - 0.02, z0 + 0.564, z0 + 0.635, mat_duvet, 0.025)
        mb.add_bevel_box(u1 - 0.44, u1 - 0.08, v0 + 0.12, v1 - 0.12, z0 + 0.564, z0 + 0.72, mats["fabric_cream"], 0.04)


def _add_bed_v(mb: MeshBuilder, u0, u1, v0, v1, z0, head_at_v0: bool, mat_duvet, mats):
    """Grounded walnut Twin XL platform bed oriented along V w/ duvet, headboard & pillow."""
    for lu in (u0 + 0.06, u1 - 0.06):
        for lv in (v0 + 0.06, v1 - 0.06):
            mb.add_box(lu - 0.03, lu + 0.03, lv - 0.03, lv + 0.03, z0 + GAP, z0 + 0.24, mats["walnut"])
    mb.add_box(u0, u1, v0, v1, z0 + 0.245, z0 + 0.34, mats["walnut"])
    if head_at_v0:
        mb.add_box(u0, u1, v0, v0 + 0.06, z0 + 0.345, z0 + 1.06, mats["walnut"])
        mb.add_bevel_box(u0 + 0.03, u1 - 0.03, v0 + 0.068, v1 - 0.03, z0 + 0.345, z0 + 0.56, mats["fabric_cream"], 0.03)
        mb.add_bevel_box(u0 + 0.02, u1 - 0.02, v0 + 0.48, v1 - 0.02, z0 + 0.564, z0 + 0.635, mat_duvet, 0.025)
        mb.add_bevel_box(u0 + 0.12, u1 - 0.12, v0 + 0.08, v0 + 0.44, z0 + 0.564, z0 + 0.72, mats["fabric_cream"], 0.04)
    else:
        mb.add_box(u0, u1, v1 - 0.06, v1, z0 + 0.345, z0 + 1.06, mats["walnut"])
        mb.add_bevel_box(u0 + 0.03, u1 - 0.03, v0 + 0.03, v1 - 0.068, z0 + 0.345, z0 + 0.56, mats["fabric_cream"], 0.03)
        mb.add_bevel_box(u0 + 0.02, u1 - 0.02, v0 + 0.02, v1 - 0.48, z0 + 0.564, z0 + 0.635, mat_duvet, 0.025)
        mb.add_bevel_box(u0 + 0.12, u1 - 0.12, v1 - 0.44, v1 - 0.08, z0 + 0.564, z0 + 0.72, mats["fabric_cream"], 0.04)


def _add_desk_laptop(mb: MeshBuilder, cu, cv, z0, face_south: bool, mats):
    """Oak study desk + glowing Brightspace laptop + brass desk lamp + 5-star spined swivel chair!"""
    mb.add_box(cu - 0.62, cu + 0.62, cv - 0.32, cv + 0.32, z0 + 0.72, z0 + 0.765, mats["oak"])
    for lu in (cu - 0.56, cu + 0.56):
        for lv in (cv - 0.26, cv + 0.26):
            mb.add_cyl_z(lu, lv, z0 + GAP, z0 + 0.715, 0.024, mats["walnut"], segs=8)
    mb.add_box(cu - 0.16, cu + 0.16, cv - 0.12, cv + 0.12, z0 + 0.77, z0 + 0.788, mats["stainless"])
    if face_south:
        mb.add_box(cu - 0.16, cu + 0.16, cv + 0.122, cv + 0.142, z0 + 0.79, z0 + 1.01, mats["iron_black"])
        mb.add_quad_uv((cu - 0.14, cv + 0.118, z0 + 0.805), (cu + 0.14, cv + 0.118, z0 + 0.805),
                       (cu + 0.14, cv + 0.118, z0 + 0.995), (cu - 0.14, cv + 0.118, z0 + 0.995), mats["tex_laptop"])
        add_swivel_chair(mb, cu, cv - 0.62, z0, 0.0, mats["cardinal_fab"], mats["chrome"])
    else:
        mb.add_box(cu - 0.16, cu + 0.16, cv - 0.142, cv - 0.122, z0 + 0.79, z0 + 1.01, mats["iron_black"])
        mb.add_quad_uv((cu + 0.14, cv - 0.118, z0 + 0.805), (cu - 0.14, cv - 0.118, z0 + 0.805),
                       (cu - 0.14, cv - 0.118, z0 + 0.995), (cu + 0.14, cv - 0.118, z0 + 0.995), mats["tex_laptop"])
        add_swivel_chair(mb, cu, cv + 0.62, z0, 180.0, mats["stone_fab"], mats["chrome"])
    # Brass bedside/study lamp
    mb.add_cyl_z(cu + 0.44, cv, z0 + 0.77, z0 + 0.98, 0.014, mats["brass"], segs=8)
    mb.add_cyl_z(cu + 0.44, cv, z0 + 0.985, z0 + 1.16, 0.095, mats["led_warm"], segs=12, r_top=0.065)


def _add_nightstand(mb: MeshBuilder, cu, cv, z0, mats, face_axis="+v"):
    """Articulated oak nightstand w/ recessed toe-kick, 2 walnut drawer fronts, brass pulls, top molding & warm lamp!"""
    mb.add_box(cu - 0.22, cu + 0.22, cv - 0.20, cv + 0.20, z0 + GAP, z0 + 0.055, mats["iron_black"])
    mb.add_box(cu - 0.24, cu + 0.24, cv - 0.22, cv + 0.22, z0 + 0.058, z0 + 0.54, mats["oak"])
    mb.add_box(cu - 0.26, cu + 0.26, cv - 0.24, cv + 0.24, z0 + 0.544, z0 + 0.575, mats["walnut"])
    for dz0, dz1 in [(0.09, 0.29), (0.32, 0.51)]:
        if face_axis == "+v":
            mb.add_box(cu - 0.20, cu + 0.20, cv + 0.224, cv + 0.242, z0 + dz0, z0 + dz1, mats["walnut"])
            mb.add_box(cu - 0.06, cu + 0.06, cv + 0.246, cv + 0.264, z0 + 0.5 * (dz0 + dz1) - 0.012, z0 + 0.5 * (dz0 + dz1) + 0.012, mats["brass"])
        elif face_axis == "+u":
            mb.add_box(cu + 0.244, cu + 0.262, cv - 0.18, cv + 0.18, z0 + dz0, z0 + dz1, mats["walnut"])
            mb.add_box(cu + 0.266, cu + 0.284, cv - 0.06, cv + 0.06, z0 + 0.5 * (dz0 + dz1) - 0.012, z0 + 0.5 * (dz0 + dz1) + 0.012, mats["brass"])
        elif face_axis == "-u":
            mb.add_box(cu - 0.262, cu - 0.244, cv - 0.18, cv + 0.18, z0 + dz0, z0 + dz1, mats["walnut"])
            mb.add_box(cu - 0.284, cu - 0.266, cv - 0.06, cv + 0.06, z0 + 0.5 * (dz0 + dz1) - 0.012, z0 + 0.5 * (dz0 + dz1) + 0.012, mats["brass"])
    mb.add_cyl_z(cu, cv, z0 + 0.579, z0 + 0.77, 0.04, mats["brass"], segs=10)
    mb.add_cyl_z(cu, cv, z0 + 0.775, z0 + 0.97, 0.11, mats["led_warm"], segs=12, r_top=0.075)


def _add_wardrobe(mb: MeshBuilder, u0, u1, v0, v1, z0, face_axis: str, mats):
    """Articulated fraternity oak armoire w/ dark toe-kick, twin raised panel doors, center reveal, bronze handles & walnut crown!"""
    mb.add_box(u0 + 0.03, u1 - 0.03, v0 + 0.03, v1 - 0.03, z0 + GAP, z0 + 0.085, mats["iron_black"])
    mb.add_box(u0, u1, v0, v1, z0 + 0.09, z0 + 1.98, mats["oak"])
    mb.add_box(u0 - 0.025, u1 + 0.025, v0 - 0.025, v1 + 0.025, z0 + 1.985, z0 + 2.06, mats["walnut"])
    um, vm = 0.5 * (u0 + u1), 0.5 * (v0 + v1)
    if face_axis == "+u":
        for dv0, dv1, hv in [(v0 + 0.03, vm - 0.012, vm - 0.07), (vm + 0.012, v1 - 0.03, vm + 0.07)]:
            mb.add_box(u1 + 0.004, u1 + 0.026, dv0, dv1, z0 + 0.13, z0 + 1.93, mats["walnut"])
            mb.add_box(u1 + 0.028, u1 + 0.038, dv0 + 0.05, dv1 - 0.05, z0 + 0.22, z0 + 1.84, mats["oak"])
            mb.add_box(u1 + 0.040, u1 + 0.062, hv - 0.014, hv + 0.014, z0 + 0.92, z0 + 1.18, mats["brass"])
    elif face_axis == "-u":
        for dv0, dv1, hv in [(v0 + 0.03, vm - 0.012, vm - 0.07), (vm + 0.012, v1 - 0.03, vm + 0.07)]:
            mb.add_box(u0 - 0.026, u0 - 0.004, dv0, dv1, z0 + 0.13, z0 + 1.93, mats["walnut"])
            mb.add_box(u0 - 0.038, u0 - 0.028, dv0 + 0.05, dv1 - 0.05, z0 + 0.22, z0 + 1.84, mats["oak"])
            mb.add_box(u0 - 0.062, u0 - 0.040, hv - 0.014, hv + 0.014, z0 + 0.92, z0 + 1.18, mats["brass"])
    elif face_axis == "-v":
        for du0, du1, hu in [(u0 + 0.03, um - 0.012, um - 0.07), (um + 0.012, u1 - 0.03, um + 0.07)]:
            mb.add_box(du0, du1, v0 - 0.026, v0 - 0.004, z0 + 0.13, z0 + 1.93, mats["walnut"])
            mb.add_box(du0 + 0.05, du1 - 0.05, v0 - 0.038, v0 - 0.028, z0 + 0.22, z0 + 1.84, mats["oak"])
            mb.add_box(hu - 0.014, hu + 0.014, v0 - 0.062, v0 - 0.040, z0 + 0.92, z0 + 1.18, mats["brass"])


def _add_communal_bath(mb: MeshBuilder, zf: float, zc: float, mats):
    """Magazine-grade L2/L3 Communal Fraternity Bathroom & Walk-In Shower (U=7.32..12.00, V=2.28..6.12, frosted V=4.20 window!)."""
    # 4-Wall Running-Bond Subway Tile Wainscot + Carrara Bullnose Cap (below East frosted window sill!)
    mb.add_box(7.38, 11.98, 2.28, 2.32, zf + GAP, zf + 1.72, mats["subway_tile"])
    mb.add_box(7.38, 11.98, 6.08, 6.12, zf + GAP, zf + 1.72, mats["subway_tile"])
    mb.add_box(11.96, 12.00, 2.33, 6.07, zf + GAP, zf + 0.78, mats["subway_tile"])   # clear of frosted window Z=3.95/7.05!
    mb.add_box(7.35, 7.38, 2.33, 3.31, zf + GAP, zf + 1.72, mats["subway_tile"])
    mb.add_box(7.35, 7.38, 4.49, 6.07, zf + GAP, zf + 1.72, mats["subway_tile"])
    mb.add_box(7.38, 11.98, 2.28, 2.325, zf + 1.724, zf + 1.76, mats["marble_wht"])
    mb.add_box(7.38, 11.98, 6.075, 6.12, zf + 1.724, zf + 1.76, mats["marble_wht"])
    # 3-Sink Walnut/Marble Recessed Porcelain Vanity along South Wall (U=7.75..11.35, V=2.34..2.98)
    mb.add_box(7.80, 11.30, 2.36, 2.88, zf + GAP, zf + 0.095, mats["iron_black"])
    mb.add_box(7.80, 11.30, 2.36, 2.94, zf + 0.10, zf + 0.71, mats["walnut"])
    for k in range(5):
        du0 = 7.86 + k * 0.68
        mb.add_box(du0, du0 + 0.63, 2.944, 2.964, zf + 0.14, zf + 0.68, mats["oak"])
        mb.add_box(du0 + 0.50, du0 + 0.53, 2.968, 2.988, zf + 0.52, zf + 0.64, mats["brass"])
    _add_recessed_vanity(mb, 7.75, 11.35, 2.34, 2.98, zf + 0.88, [8.40, 9.55, 10.70], mats)
    mb.add_box(7.80, 11.30, 2.33, 2.36, zf + 1.14, zf + 2.08, mats["brass"])
    mb.add_box(7.85, 11.25, 2.364, zf + 0.0 + 2.382 - zf, zf + 1.19, zf + 2.03, mats["mirror"])
    mb.add_box(8.00, 11.10, 2.36, 2.44, zf + 2.12, zf + 2.22, mats["led_warm"])
    # Prominently Visible Brushed-Stainless Paper Towel Dispenser & Waste Bin on solid East pier (V=2.65..3.10!)
    mb.add_box(11.80, 11.94, 2.65, 3.10, zf + 1.15, zf + 1.58, mats["stainless"])
    mb.add_box(11.64, 11.94, 2.65, 3.10, zf + GAP, zf + 0.64, mats["stainless"])
    # WIDE-OPEN ADA Toilet Stall flush against tiled West wall (U=7.38..9.60 -> ZERO foreground panel!) + Wide NE Walk-In Shower!
    mb.add_box(9.54, 9.66, 4.96, 5.02, zf + GAP, zf + 2.10, mats["charcoal_fab"])
    mb.add_box(9.57, 9.63, 5.03, 6.06, zf + 0.02, zf + 2.18, mats["subway_tile"])     # full-height tiled shower divider!
    mb.add_box(7.38, 9.66, 4.96, 5.02, zf + 2.105, zf + 2.16, mats["chrome"])
    mb.add_rot_box(9.44, 5.44, zf + 1.15, 0.74, 0.036, 1.76, 84.0, mats["charcoal_fab"])  # door swung cleanly open!
    tu = 8.48
    mb.add_cyl_z(tu, 5.58, zf + GAP, zf + 0.34, 0.14, mats["porcelain"], segs=18, r_top=0.11)
    mb.add_cyl_z(tu, 5.54, zf + 0.344, zf + 0.44, 0.195, mats["porcelain"], segs=22, r_top=0.20)
    mb.add_cyl_z(tu, 5.54, zf + 0.444, zf + 0.465, 0.19, mats["porcelain"], segs=22)
    mb.add_box(tu - 0.22, tu + 0.22, 5.80, 6.04, zf + 0.445, zf + 0.86, mats["porcelain"])
    mb.add_cyl_z(tu, 5.74, zf + 0.47, zf + 0.70, 0.022, mats["chrome"], segs=10)
    mb.add_cyl_u(tu - 0.52, tu + 0.52, 6.04, zf + 0.90, 0.020, mats["chrome"], segs=10)
    mb.add_cyl_v(7.42, 5.10, 5.95, zf + 0.90, 0.020, mats["chrome"], segs=10)
    mb.add_box(7.39, 7.49, 5.28, 5.46, zf + 0.64, zf + 0.76, mats["stainless"])
    # Wide NE Tiled Walk-In Shower Stall (U=9.68..11.95, V=4.98..6.06) w/ half-drawn pleated curtain revealing chrome showerhead/valve!
    mb.add_box(9.68, 11.95, 4.98, 6.06, zf + GAP, zf + 0.09, mats["porcelain"])       # shower pan curb
    mb.add_box(9.68, 11.95, 6.02, 6.06, zf + 0.095, zf + 2.25, mats["subway_tile"])   # shower back tile
    mb.add_cyl_u(9.66, 11.94, 5.02, zf + 2.08, 0.016, mats["chrome"], segs=10)        # chrome curtain rod
    for pk in range(5):                                                               # half-drawn pleated curtain on left!
        pu = 9.72 + pk * 0.115
        pv = 5.02 + (0.042 if pk % 2 == 0 else -0.042)
        mb.add_box(pu, pu + 0.095, pv - 0.022, pv + 0.022, zf + 0.14, zf + 2.04, mats["fabric_cream"])
    mb.add_cyl_z(11.35, 5.95, zf + 1.05, zf + 1.15, 0.042, mats["chrome"], segs=12)   # visible chrome mixing valve!
    mb.add_cyl_v(11.35, 5.72, 6.01, zf + 2.02, 0.015, mats["chrome"], segs=8)         # visible chrome shower arm!
    mb.add_cyl_z(11.35, 5.72, zf + 1.93, zf + 2.002, 0.068, mats["chrome"], segs=12, r_top=0.022)
    # Visible Brushed-Brass & Warm LED Flush Ceiling Fixture clearly in upper camera frame!
    mb.add_box(8.85, 10.55, 3.65, 4.35, zc - 0.035, zc - GAP, mats["brass"])
    mb.add_box(8.92, 10.48, 3.72, 4.28, zc - 0.052, zc - 0.038, mats["led_warm"])


def _add_ceremonial_flag(mb: MeshBuilder, cu, cv, z0, dir_u: float, mat_flag, mats):
    """Grounded brass-base freestanding ceremonial flagpole w/ spear finial, crossbar & pleated banner!"""
    mb.add_cyl_z(cu, cv, z0 + GAP, z0 + 0.06, 0.16, mats["brass"], segs=16, r_top=0.12)
    mb.add_cyl_z(cu, cv, z0 + 0.064, z0 + 2.48, 0.018, mats["brass"], segs=10)
    mb.add_cyl_z(cu, cv, z0 + 2.485, z0 + 2.66, 0.036, mats["brass"], segs=10, r_top=0.004)
    # Angled brass crossbar & 5 pleated vertical drape strips falling naturally!
    mb.add_cyl_u(cu - 0.28, cu + 0.28, cv + 0.05, z0 + 2.38, 0.010, mats["brass"], segs=8)
    for k in range(5):
        fu = cu - 0.24 + k * 0.11 + dir_u * 0.015
        fv = cv + 0.08 + (0.045 if k % 2 == 0 else -0.025)
        mb.add_box(fu, fu + 0.095, fv - 0.022, fv + 0.022, z0 + 0.92, z0 + 2.36, mat_flag)


def build_interior_upper(coll, root_obj, mats):
    mb_l2_sh = MeshBuilder("ASP_Int_L2_FloorsWallsCeil")
    mb_l2_fu = MeshBuilder("ASP_Int_L2_SuitesBathHall")
    mb_l3_sh = MeshBuilder("ASP_Int_L3_FloorsWallsCeil")
    mb_l3_fu = MeshBuilder("ASP_Int_L3_SuitesChapterBath")

    zf2, zc2 = Z_L2_FLR + 0.020, Z_L2_CEIL
    zf3, zc3 = Z_L3_FLR + 0.020, Z_L3_CEIL

    # =========================================================================
    # 1. LEVEL 2 & LEVEL 3 FLOORS, CEILINGS & SEALED STAIRWELL FASCIA RIMS!
    # =========================================================================
    for mb_sh, z_slab, z_flr, z_ceil, z_next, is_l3 in [
        (mb_l2_sh, Z_L2_FLR, zf2, zc2, Z_L3_FLR, False),
        (mb_l3_sh, Z_L3_FLR, zf3, zc3, 9.32,     True),
    ]:
        # SW Wing Floor (cutout over Foyer stairwell U=-20.42..-16.82, V=-1.80..+1.33 on L2; solid top landing on L3!)
        if not is_l3:
            mb_sh.add_box(-20.42, -16.82, -9.70, -1.80, z_slab, z_flr, mats["wood_floor"])
            # Sealed white drywall fascia rims wrapping F1->F2 stairwell opening (0 uncapped joist cavities, 0 SAT!)
            mb_sh.add_box(-20.40, -16.865, -1.795, -1.755, Z_L1_CEIL, z_flr, mats["trim_white"])
            mb_sh.add_box(-16.86, -16.815, -1.750,  1.310, Z_L1_CEIL, z_flr, mats["trim_white"])
        else:
            mb_sh.add_box(-20.42, -16.82, -9.70, -1.80, z_slab, z_flr, mats["wood_floor"])
            mb_sh.add_box(-20.40, -16.865, -1.795, -1.755, Z_L2_CEIL, z_flr, mats["trim_white"])
            mb_sh.add_box(-16.86, -16.815, -1.750,  1.310, Z_L2_CEIL, z_flr, mats["trim_white"])
        mb_sh.add_box(-16.81,  0.86, -9.70,  1.33, z_slab, z_flr, mats["wood_floor"])
        mb_sh.add_box(  1.02, 12.02, -10.94, -9.71, z_slab, z_flr, mats["wood_floor"])
        mb_sh.add_box(  0.87, 12.02,  -9.70,  1.33, z_slab, z_flr, mats["wood_floor"])
        mb_sh.add_box(  1.15, 12.02,   1.34,  2.18, z_slab, z_flr, mats["wood_floor"])
        mb_sh.add_box(  1.15,  7.28,   2.19,  6.18, z_slab, z_flr, mats["wood_floor"])
        mb_sh.add_box(  7.29, 12.02,   2.19,  6.18, z_slab, z_flr, mats["tile_floor"])   # Stacked Communal Bathroom!
        mb_sh.add_box(  1.15, 12.02,   6.19, 18.61, z_slab, z_flr, mats["wood_floor"])

        # Ceilings (L2 has stairwell cutout over L2->L3 stairs; L3 is 100% solid attic ceiling!)
        if not is_l3:
            mb_sh.add_box(-20.42, -16.82, -9.70, -1.80, z_ceil, z_next - 0.01, mats["ceil_white"])
        else:
            mb_sh.add_box(-20.42, -16.82, -9.70,  1.33, z_ceil, z_next - 0.01, mats["ceil_white"])
        mb_sh.add_box(-16.81,  0.86, -9.70,  1.33, z_ceil, z_next - 0.01, mats["ceil_white"])
        mb_sh.add_box(  1.02, 12.02, -10.94, -9.71, z_ceil, z_next - 0.01, mats["ceil_white"])
        mb_sh.add_box(  0.87, 12.02,  -9.70,  1.33, z_ceil, z_next - 0.01, mats["ceil_white"])
        mb_sh.add_box(  1.15, 12.02,   1.34,  2.18, z_ceil, z_next - 0.01, mats["ceil_white"])
        mb_sh.add_box(  1.15, 12.02,   2.19, 18.61, z_ceil, z_next - 0.01, mats["ceil_white"])

        # L2 & L3 SW Corridor Walls (V = -5.10 & V = -3.30; stops at U=5.46 on L2, U=0.78 on L3 so Chapter Room stays 100% open!)
        u_sw_end = 5.46 if not is_l3 else 0.78
        add_wall_u(mb_sh, -5.16, -5.04, -16.74, u_sw_end, z_flr + GAP, z_ceil - GAP, mats["drywall"],
                   openings=[(-15.5, -14.5, z_flr + GAP, z_flr + 2.15), (-11.0, -10.0, z_flr + GAP, z_flr + 2.15),
                             (-4.6, -3.6, z_flr + GAP, z_flr + 2.15), (-1.4, -0.4, z_flr + GAP, z_flr + 2.15),
                             (2.4, 3.4, z_flr + GAP, z_flr + 2.15)] if not is_l3 else
                            [(-15.5, -14.5, z_flr + GAP, z_flr + 2.15), (-11.0, -10.0, z_flr + GAP, z_flr + 2.15),
                             (-4.6, -3.6, z_flr + GAP, z_flr + 2.15), (-1.4, -0.4, z_flr + GAP, z_flr + 2.15)])
        add_wall_u(mb_sh, -3.36, -3.24, -16.74, u_sw_end, z_flr + GAP, z_ceil - GAP, mats["drywall"],
                   openings=[(-15.5, -14.5, z_flr + GAP, z_flr + 2.15), (-11.0, -10.0, z_flr + GAP, z_flr + 2.15),
                             (-4.6, -3.6, z_flr + GAP, z_flr + 2.15)])
        if is_l3:
            add_wall_v(mb_sh, 0.80, 0.92, -9.68, 1.31, z_flr + GAP, z_ceil - GAP, mats["drywall"],
                       openings=[(-5.0, -3.4, z_flr + GAP, z_flr + 2.35)])
            _add_door_casing_v(mb_sh, 0.78, 0.94, -5.0, -3.4, z_flr + GAP, z_flr + 2.35, mats)
        # SW Wing Pier-Aligned Suite Cross-Walls (U = -16.80, -13.40, -6.60, -3.20, +0.86 — 0 sliced windows!)
        add_wall_v(mb_sh, -16.86, -16.74, -9.68, -5.18, z_flr + GAP, z_ceil - GAP, mats["drywall"])
        add_wall_v(mb_sh, -16.86, -16.74, -3.22,  1.31, z_flr + GAP, z_ceil - GAP, mats["drywall"],
                   openings=[(-1.6, 0.2, z_flr + GAP, z_flr + 2.35)])  # wide open stairwell entry!
        for cu in (-13.40, -6.60, -3.20):
            add_wall_v(mb_sh, cu - 0.06, cu + 0.06, -9.68, -5.18, z_flr + GAP, z_ceil - GAP, mats["drywall"])
            add_wall_v(mb_sh, cu - 0.06, cu + 0.06, -3.22,  1.31, z_flr + GAP, z_ceil - GAP, mats["drywall"])
        # NE/NW Wing Corridor Walls (U = +5.54 & U = +7.26) — on L3 stops at V=-1.72 so Chapter Room spans full South end!
        v_corr_s = -5.72 if not is_l3 else -1.72
        add_wall_v(mb_sh, 5.48, 5.60, v_corr_s, 18.60, z_flr + GAP, z_ceil - GAP, mats["drywall"],
                   openings=([(-5.04, -3.36, z_flr + GAP, z_flr + 2.55)] if not is_l3 else [])
                            + [(3.4, 4.4, z_flr + GAP, z_flr + 2.15), (7.6, 8.6, z_flr + GAP, z_flr + 2.15),
                               (11.6, 12.6, z_flr + GAP, z_flr + 2.15), (15.4, 16.4, z_flr + GAP, z_flr + 2.15)])
        add_wall_v(mb_sh, 7.20, 7.32, v_corr_s, 18.60, z_flr + GAP, z_ceil - GAP, mats["drywall"],
                   openings=([(-5.2, -4.2, z_flr + GAP, z_flr + 2.15), (0.0, 1.0, z_flr + GAP, z_flr + 2.15)] if not is_l3 else [])
                            + [(3.4, 4.4, z_flr + GAP, z_flr + 2.15), (7.6, 8.6, z_flr + GAP, z_flr + 2.15),
                               (11.6, 12.6, z_flr + GAP, z_flr + 2.15), (15.4, 16.4, z_flr + GAP, z_flr + 2.15)])
        # Closed oak privacy door on L2/L3 Communal Bathroom (U=7.26, V=3.4..4.4)!
        _add_door_casing_v(mb_sh, 7.18, 7.34, 3.4, 4.4, z_flr + GAP, z_flr + 2.15, mats)
        mb_sh.add_box(7.24, 7.28, 3.46, 4.34, z_flr + GAP, z_flr + 2.10, mats["oak"])
        mb_sh.add_box(7.285, 7.34, 4.20, 4.28, z_flr + 0.96, z_flr + 1.00, mats["chrome"])
        # NE/NW Pier-Aligned Suite Cross-Walls (V = -5.80, -1.80, +2.20, +6.20, +10.20, +14.10 — 0 sliced windows!)
        if not is_l3:
            add_wall_u(mb_sh, -5.86, -5.74, 0.92, 12.00, z_flr + GAP, z_ceil - GAP, mats["drywall"],
                       openings=[(8.2, 9.2, z_flr + GAP, z_flr + 2.15)])
            add_wall_v(mb_sh, 5.48, 5.60, -10.92, -5.88, z_flr + GAP, z_ceil - GAP, mats["drywall"])
            add_wall_u(mb_sh, -1.86, -1.74, 7.34, 12.00, z_flr + GAP, z_ceil - GAP, mats["drywall"])
        else:
            # L3 Chapter Room North wall (V=-1.80) w/ grand double oak doors from L3 corridor!
            add_wall_u(mb_sh, -1.86, -1.74, 0.92, 12.00, z_flr + GAP, z_ceil - GAP, mats["drywall"],
                       openings=[(5.68, 7.12, z_flr + GAP, z_flr + 2.35)])
            _add_door_casing_u(mb_sh, 5.68, 7.12, -1.88, -1.72, z_flr + GAP, z_flr + 2.35, mats)
        for cv in (2.20, 6.20, 10.20, 14.10):
            add_wall_u(mb_sh, cv - 0.06, cv + 0.06, 1.17, 5.46, z_flr + GAP, z_ceil - GAP, mats["drywall"])
            add_wall_u(mb_sh, cv - 0.06, cv + 0.06, 7.34, 12.00, z_flr + GAP, z_ceil - GAP, mats["drywall"])

        # Crisp White Corridor Doorway Casings & Cardinal-Red Corridor Runner Carpets!
        for du0 in (-15.5, -11.0, -4.6, -1.4):
            _add_door_casing_u(mb_sh, du0, du0 + 1.0, -5.18, -5.02, z_flr + GAP, z_flr + 2.15, mats)
        for du0 in (-15.5, -11.0, -4.6):
            _add_door_casing_u(mb_sh, du0, du0 + 1.0, -3.38, -3.22, z_flr + GAP, z_flr + 2.15, mats)
        for dv0 in (7.6, 11.6, 15.4):
            _add_door_casing_v(mb_sh, 5.46, 5.62, dv0, dv0 + 1.0, z_flr + GAP, z_flr + 2.15, mats)
            _add_door_casing_v(mb_sh, 7.18, 7.34, dv0, dv0 + 1.0, z_flr + GAP, z_flr + 2.15, mats)
        mb_sh.add_box(-16.4, u_sw_end - 0.08, -4.72, -3.68, z_flr + 0.002, z_flr + 0.014, mats["rug_cardinal"])
        mb_sh.add_box(5.90, 6.90, v_corr_s + 0.40, 18.20, z_flr + 0.002, z_flr + 0.014, mats["rug_cardinal"])

    # L2 -> L3 Grounded Oak Staircase + Grounded L2 Stairwell Balustrade (unobstructed corridor exit!)
    for st_i in range(15):
        sv0 = -1.75 + st_i * 0.195
        sz_t = zf2 + (st_i + 1) * 0.205
        mb_l2_fu.add_box(-19.50, -17.30, sv0, sv0 + 0.190, sz_t - 0.19, sz_t, mats["trim_white"])
        mb_l2_fu.add_box(-19.50, -17.30, sv0 - 0.01, sv0 + 0.195, sz_t + 0.002, sz_t + 0.032, mats["oak"])
        mb_l2_fu.add_cyl_z(-19.42, sv0 + 0.09, sz_t + 0.036, sz_t + 0.86, 0.016, mats["trim_white"], segs=8)
    for z_bal in (zf2, zf3):
        mb_b = mb_l2_fu if z_bal == zf2 else mb_l3_fu
        mb_b.add_box(-20.20, -16.90, -1.94, -1.84, z_bal + 0.90, z_bal + 0.96, mats["walnut"])
        for bu in (-20.14, -19.50, -18.85, -18.20, -17.55, -16.96):
            mb_b.add_box(bu - 0.035, bu + 0.035, -1.93, -1.85, z_bal + GAP, z_bal + 0.896, mats["walnut"])

    # =========================================================================
    # 2. LEVEL 2 SHOWCASE CORRIDOR (int_08), SUITES (int_09, int_10) & BATH (int_11)
    # =========================================================================
    # Framed Alpha Pi Hallway Announcements Bulletin Board on 100% SOLID West Corridor Wall (U=5.61..5.67, V=-0.6..+1.6, facing East +U!)
    mb_l2_fu.add_box(5.61, 5.67, -0.60, 1.60, zf2 + 1.12, zf2 + 2.28, mats["walnut"])
    mb_l2_fu.add_quad_uv((5.676, -0.54, zf2 + 1.18), (5.676, 1.54, zf2 + 1.18),
                          (5.676, 1.54, zf2 + 2.22), (5.676, -0.54, zf2 + 2.22), mats["tex_bulletin"])
    # Crisp white baseboards along L2 NE corridor walls (clear of doorways!)
    for bv0, bv1 in [(-3.20, 3.30), (4.50, 7.50), (8.70, 11.50)]:
        mb_l2_fu.add_box(5.61, 5.64, bv0, bv1, zf2 + GAP, zf2 + 0.13, mats["trim_white"])
    for bv0, bv1 in [(-4.10, -0.10), (1.10, 3.30), (4.50, 7.50), (8.70, 11.50)]:
        mb_l2_fu.add_box(7.16, 7.19, bv0, bv1, zf2 + GAP, zf2 + 0.13, mats["trim_white"])
    for cu in (-14.0, -8.5, -3.0, 2.5):
        _add_flush_light(mb_l2_fu, cu, -4.20, zc2, mats)
    for cv in (-3.2, 1.0, 5.5, 10.0, 14.5):
        _add_flush_light(mb_l2_fu, 6.40, cv, zc2, mats)

    # Populate L2 SW Foyer Landing Study Alcove (U=-20.4..-16.9, V=-9.6..-2.2) & L2 Inner-L Study Lounge (U=-3.1..+5.4, V=-3.1..+6.1)!
    mb_l2_fu.add_box(-19.80, -17.30, -8.80, -5.20, zf2 + 0.002, zf2 + 0.014, mats["rug_stone"])
    _add_desk_laptop(mb_l2_fu, -18.55, -8.60, zf2 + 0.016, False, mats)
    mb_l2_fu.add_box(-20.30, -19.80, -6.80, -4.60, zf2 + GAP, zf2 + 1.95, mats["walnut"])  # landing bookcase
    _add_flush_light(mb_l2_fu, -18.6, -6.2, zc2, mats)
    # L2 Inner-L Brotherhood Study & TV Lounge (U=-3.0..+5.3, V=-3.0..+1.1 + North alcove U=1.4..5.3, V=2.4..6.0!)
    mb_l2_fu.add_box(-2.40, 4.60, -2.60, 0.70, zf2 + 0.002, zf2 + 0.014, mats["rug_stone"])
    _add_sofa(mb_l2_fu, 1.00, -2.10, zf2 + 0.016,   0.0, mats["charcoal_fab"], mats["cardinal_fab"], mats["walnut"])
    _add_sofa(mb_l2_fu, -1.60, -0.70, zf2 + 0.016, -90.0, mats["leather_brn"], mats["fabric_cream"], mats["walnut"])
    mb_l2_fu.add_box(0.20, 1.80, -1.00, -0.10, zf2 + 0.44, zf2 + 0.49, mats["walnut"])
    for lu in (0.30, 1.70):
        for lv in (-0.90, -0.20):
            mb_l2_fu.add_cyl_z(lu, lv, zf2 + 0.018, zf2 + 0.435, 0.022, mats["brass"], segs=8)
    _add_desk_laptop(mb_l2_fu, 3.30, 3.80, zf2 + GAP, True, mats)
    _add_bed_u(mb_l2_fu, 1.40, 3.45, 4.75, 5.85, zf2 + GAP, True, mats["cardinal_fab"], mats)  # L2 West suite V=2.2..6.2!
    _add_flush_light(mb_l2_fu, 1.2, -0.9, zc2, mats)
    _add_flush_light(mb_l2_fu, 3.3,  4.2, zc2, mats)

    # SHOWCASE L2 SE CORNER SUITE (U=7.34..12.00, V=-10.92..-5.88, int_09!)
    mb_l2_fu.add_box(8.05, 11.40, -10.30, -6.50, zf2 + 0.002, zf2 + 0.014, mats["rug_stone"])
    _add_bed_v(mb_l2_fu, 9.65, 10.85, -10.86, -8.76, zf2 + 0.016, True, mats["cardinal_fab"], mats)
    _add_nightstand(mb_l2_fu, 11.30, -10.60, zf2 + 0.016, mats, face_axis="+v")
    _add_desk_laptop(mb_l2_fu, 8.40, -10.50, zf2 + 0.016, False, mats)
    _add_wardrobe(mb_l2_fu, 9.45, 10.95, -6.48, -5.92, zf2 + GAP, "-v", mats)         # articulated armoire clear of camera!
    # Unmirrored "BOILER UP • Α Σ Φ" wall art on South blind wall (facing North +V -> u_max to u_min!)
    mb_l2_fu.add_box(9.40, 11.10, -10.92, -10.86, zf2 + 1.32, zf2 + 2.38, mats["walnut"])
    mb_l2_fu.add_quad_uv((11.04, -10.854, zf2 + 1.38), (9.46, -10.854, zf2 + 1.38),
                          (9.46, -10.854, zf2 + 2.32), (11.04, -10.854, zf2 + 2.32), mats["tex_suiteart"])
    # Continuous white baseboards along ALL 4 REAL walls of L2 SE Suite (West wall is at U=5.61, NOT 7.34!)
    mb_l2_fu.add_box(5.65, 11.98, -10.92, -10.89, zf2 + GAP, zf2 + 0.14, mats["trim_white"])
    mb_l2_fu.add_box(11.96, 11.99, -10.88, -5.90, zf2 + GAP, zf2 + 0.14, mats["trim_white"])
    mb_l2_fu.add_box(5.61, 5.64, -10.88, -5.90, zf2 + GAP, zf2 + 0.14, mats["trim_white"])
    mb_l2_fu.add_box(5.65, 8.15, -5.90, -5.87, zf2 + GAP, zf2 + 0.14, mats["trim_white"])
    _add_flush_light(mb_l2_fu, 9.65, -8.85, zc2, mats)

    # SHOWCASE L2 SW DOUBLE SUITE (U=-13.34..-6.66, V=-9.68..-5.18, int_10!)
    mb_l2_fu.add_box(-12.60, -7.40, -9.10, -5.80, zf2 + 0.002, zf2 + 0.014, mats["rug_stone"])
    _add_bed_u(mb_l2_fu, -13.28, -11.18, -8.90, -7.70, zf2 + 0.016, True, mats["cardinal_fab"], mats)
    _add_bed_u(mb_l2_fu,  -8.82,  -6.72, -8.90, -7.70, zf2 + 0.016, False, mats["stone_fab"], mats)
    _add_nightstand(mb_l2_fu, -13.00, -7.25, zf2 + 0.016, mats, face_axis="+u")
    _add_nightstand(mb_l2_fu,  -7.00, -7.25, zf2 + 0.016, mats, face_axis="-u")
    _add_desk_laptop(mb_l2_fu, -11.90, -5.58, zf2 + 0.016, True, mats)
    _add_desk_laptop(mb_l2_fu,  -8.10, -5.58, zf2 + 0.016, True, mats)
    _add_wardrobe(mb_l2_fu, -13.28, -12.68, -6.70, -5.42, zf2 + GAP, "+u", mats)
    _add_wardrobe(mb_l2_fu,  -7.32,  -6.72, -6.70, -5.42, zf2 + GAP, "-u", mats)
    # UNIQUE Vintage Purdue Boilermakers Wall Art ("EVER GRATEFUL • EVER TRUE") on West Wall of int_10!
    mb_l2_fu.add_box(-13.32, -13.26, -8.95, -7.65, zf2 + 1.32, zf2 + 2.28, mats["walnut"])
    mb_l2_fu.add_quad_uv((-13.254, -8.89, zf2 + 1.38), (-13.254, -7.71, zf2 + 1.38),
                          (-13.254, -7.71, zf2 + 2.22), (-13.254, -8.89, zf2 + 2.22), mats["tex_suite_purdue"])
    # Continuous white baseboards along ALL 4 walls of L2 SW Suite (clear of wardrobes & North doorway -11.0..-10.0)!
    mb_l2_fu.add_box(-13.32, -13.29, -9.66, -6.75, zf2 + GAP, zf2 + 0.14, mats["trim_white"])
    mb_l2_fu.add_box(-13.28,  -6.70, -9.67, -9.64, zf2 + GAP, zf2 + 0.14, mats["trim_white"])
    mb_l2_fu.add_box( -6.70,  -6.67, -9.66, -6.75, zf2 + GAP, zf2 + 0.14, mats["trim_white"])
    mb_l2_fu.add_box(-12.60, -11.08, -5.20, -5.17, zf2 + GAP, zf2 + 0.14, mats["trim_white"])
    mb_l2_fu.add_box( -9.92,  -7.40, -5.20, -5.17, zf2 + GAP, zf2 + 0.14, mats["trim_white"])
    _add_flush_light(mb_l2_fu, -10.85, -7.45, zc2, mats)

    # Furnishing ALL remaining L2 & L3 Member Suites end-to-end (ZERO empty rooms anywhere in the house!)
    for mb_f, zf, zc, is_l3 in [(mb_l2_fu, zf2, zc2, False), (mb_l3_fu, zf3, zc3, True)]:
        # SW Front Suites (U=-16.7..-13.5, -6.5..-3.3, -3.1..+0.8) + SW Rear Courtyard Suites!
        for su0, su1 in [(-16.65, -13.50), (-6.50, -3.30), (-3.10, 0.70)] + ([(-13.30, -6.70)] if is_l3 else []):
            um = 0.5 * (su0 + su1)
            _add_bed_v(mb_f, su0 + 0.25, su0 + 1.35, -9.55, -7.50, zf, True, mats["cardinal_fab"], mats)
            _add_desk_laptop(mb_f, min(su1 - 0.85, su0 + 2.20), -5.56, zf, True, mats)
            _add_flush_light(mb_f, um, -7.4, zc, mats)
        for su0, su1 in [(-16.65, -13.50), (-13.30, -6.70), (-6.50, -3.30)]:
            um = 0.5 * (su0 + su1)
            _add_bed_v(mb_f, su0 + 0.25, su0 + 1.35, -1.25, 0.80, zf, False, mats["stone_fab"], mats)
            _add_desk_laptop(mb_f, min(su1 - 0.85, su0 + 2.20), -2.84, zf, False, mats)
            _add_flush_light(mb_f, um, -1.0, zc, mats)
        # NE & NW Wing Member Suites (V=6.26..10.14, 10.26..14.04, 14.16..18.54 on BOTH sides + L2 South rooms!)
        for sv0, sv1 in [(6.30, 10.10), (10.30, 14.00), (14.20, 18.40)]:
            vm = 0.5 * (sv0 + sv1)
            _add_bed_u(mb_f, 1.35, 3.40, sv0 + 0.30, sv0 + 1.40, zf, True, mats["cardinal_fab"], mats)
            _add_desk_laptop(mb_f, 4.20, sv1 - 0.75, zf, True, mats)
            _add_flush_light(mb_f, 3.3, vm, zc, mats)
            _add_bed_u(mb_f, 9.75, 11.80, sv0 + 0.30, sv0 + 1.40, zf, False, mats["stone_fab"], mats)
            _add_desk_laptop(mb_f, 8.60, sv1 - 0.75, zf, True, mats)
            _add_flush_light(mb_f, 9.6, vm, zc, mats)
        if not is_l3:
            _add_bed_v(mb_f, 1.50, 2.65, -10.80, -8.75, zf, True, mats["stone_fab"], mats)
            _add_desk_laptop(mb_f, 4.10, -6.30, zf, True, mats)
            _add_bed_u(mb_f, 9.75, 11.80, -5.50, -4.35, zf, False, mats["cardinal_fab"], mats)
            _add_bed_u(mb_f, 9.75, 11.80, -1.45, -0.30, zf, False, mats["stone_fab"], mats)
        # Stacked L2 & L3 Communal Bathrooms w/ Walk-In Showers!
        _add_communal_bath(mb_f, zf, zc, mats)

    # =========================================================================
    # 3. LEVEL 3 SHOWCASE EXECUTIVE CHAPTER & RITUAL ROOM (U=0.92..12.00, V=-10.94..-1.86, int_12!)
    # =========================================================================
    # Exposed Mid-Century Dark-Walnut Ceiling Beams + Cardinal-Red Central Aisle Runner + White Baseboards!
    for bv in (-9.6, -7.2, -4.8, -2.6):
        mb_l3_fu.add_box(0.95, 11.98, bv - 0.11, bv + 0.11, zc3 - 0.20, zc3 - GAP, mats["walnut"])
    mb_l3_fu.add_box(5.30, 7.50, -8.98, -2.10, zf3 + 0.002, zf3 + 0.014, mats["rug_cardinal"])
    mb_l3_fu.add_box(1.02, 11.98, -10.92, -10.89, zf3 + GAP, zf3 + 0.14, mats["trim_white"])
    # Unmirrored "Α Σ Φ • ALPHA SIGMA PHI • TO BETTER THE MAN" Ceremonial Banner on SOLID BLIND SOUTH WALL!
    mb_l3_fu.add_box(4.25, 8.55, -10.92, -10.86, zf3 + 1.15, zf3 + 2.55, mats["brass"])
    mb_l3_fu.add_quad_uv((8.48, -10.854, zf3 + 1.22), (4.32, -10.854, zf3 + 1.22),
                          (4.32, -10.854, zf3 + 2.48), (8.48, -10.854, zf3 + 2.48), mats["tex_banner"])
    # Flanking Pleated Ceremonial Flags on Brass Crossbar Spear-Finial Poles!
    _add_ceremonial_flag(mb_l3_fu, 3.30, -10.35, zf3, -1.0, mats["flag_blue"], mats)
    _add_ceremonial_flag(mb_l3_fu, 9.50, -10.35, zf3,  1.0, mats["cardinal_fab"], mats)
    # Articulated Walnut & Oak-Paneled Chapter Lectern w/ Gold Emblem & Chrome Gooseneck Mic!
    mb_l3_fu.add_box(5.95, 6.85, -9.60, -9.05, zf3 + GAP, zf3 + 1.10, mats["walnut"])
    mb_l3_fu.add_box(6.05, 6.75, -9.046, -9.02, zf3 + 0.16, zf3 + 0.96, mats["oak"])
    mb_l3_fu.add_box(6.29, 6.51, -9.015, -8.995, zf3 + 0.62, zf3 + 0.84, mats["brass"])
    mb_l3_fu.add_box(5.88, 6.92, -9.65, -8.98, zf3 + 1.104, zf3 + 1.18, mats["walnut"])
    mb_l3_fu.add_cyl_z(6.58, -9.16, zf3 + 1.184, zf3 + 1.44, 0.008, mats["chrome"], segs=8)
    mb_l3_fu.add_cyl_z(6.58, -9.16, zf3 + 1.444, zf3 + 1.49, 0.022, mats["iron_black"], segs=10)
    # Symmetrical Rows of 24 Curved Charcoal Chapter Chairs facing South Lectern!
    for rv in (-7.4, -5.8, -4.2):
        for ru in (2.3, 3.2, 4.1, 5.0, 7.8, 8.7, 9.6, 10.5):
            add_curved_chair(mb_l3_fu, ru, rv, zf3, 180.0, mats["charcoal_fab"], mats["walnut"])
    for cu in (3.8, 9.0):
        for cv in (-8.4, -3.7):
            _add_chandelier(mb_l3_fu, cu, cv, zc3, mats, drop=0.52)

    # =========================================================================
    # 4. INVISIBLE NATIVE CYCLES AREA LIGHTS (L2 & L3!)
    # =========================================================================
    for lname, lu, lv, lz, su, sv, en in [
        ("ASP_L2_HallSW",    -8.0, -4.2, zc2 - 0.12, 6.0, 1.4, 300.0),
        ("ASP_L2_HallNE",     6.4,  4.0, zc2 - 0.12, 1.4, 6.0, 300.0),
        ("ASP_L2_SuiteSE",    9.6, -8.4, zc2 - 0.12, 2.8, 2.8, 320.0),
        ("ASP_L2_SuiteSW",  -10.0, -7.4, zc2 - 0.12, 3.4, 2.4, 320.0),
        ("ASP_L2_Bath",       9.5,  4.2, zc2 - 0.12, 2.6, 2.0, 340.0),
        ("ASP_L3_Chapter",    6.4, -6.4, zc3 - 0.12, 4.8, 4.4, 480.0),
        ("ASP_L3_HallNE",     6.4,  8.0, zc3 - 0.12, 1.4, 5.0, 260.0),
        ("ASP_L3_Bath",       9.5,  4.2, zc3 - 0.12, 2.6, 2.0, 300.0),
    ]:
        add_invisible_area_light(lname, coll, root_obj, lu, lv, lz, su, sv, en, (1.0, 0.96, 0.90))

    return [
        mb_l2_sh.finish(coll, root_obj),
        mb_l2_fu.finish(coll, root_obj),
        mb_l3_sh.finish(coll, root_obj),
        mb_l3_fu.finish(coll, root_obj),
    ]
