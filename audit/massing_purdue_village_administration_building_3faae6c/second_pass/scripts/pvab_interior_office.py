"""Complete walkable NW Administrative Office Wing interior for R189 PVAB (zero raw brick indoors!)."""
from pvab_config import (
    BMBuilder, add_invisible_area_light,
    U_OF0, U_OF1, V_OF0, V_OF1, U_NOTCH, V_NOTCH_N, Z_OF_CEIL,
)
from pvab_furniture import (
    add_curved_chair, add_plush_sofa, add_open_laptop, add_articulated_desk,
    add_toilet, add_restroom_vanity, add_potted_ficus,
)


def _troffer(b, coll, name, u, v, z_ceil, energy=150.0, sx=1.15, sy=0.55):
    b.box(u - 0.5 * sx, u + 0.5 * sx, v - 0.5 * sy, v + 0.5 * sy, z_ceil - 0.03, z_ceil - 0.005, "TrofferEmit")
    add_invisible_area_light(coll, name, u, v, z_ceil - 0.08, energy=energy, sx=sx, sy=sy)


def _framed_partition_u(b, u, v0, v1, z0, z1, door_v=None, dw=1.05, dh=2.15, mat="Drywall"):
    """Seamless interior partition along constant u with strictly non-overlapping walnut baseboards & casing."""
    t = 0.065
    zb0 = z0 + 0.008
    zbb = z0 + 0.024
    if door_v is None:
        b.box(u - t, u + t, v0, v1, zb0, z1 - 0.008, mat)
        b.box(u - t - 0.022, u - t - 0.006, v0 + 0.02, v1 - 0.08, zbb, zbb + 0.10, "WoodWalnut")
        b.box(u + t + 0.006, u + t + 0.022, v0 + 0.02, v1 - 0.08, zbb, zbb + 0.10, "WoodWalnut")
    else:
        d0, d1 = door_v - 0.5 * dw, door_v + 0.5 * dw
        b.box(u - t, u + t, v0, d0 - 0.068, zb0, z1 - 0.008, mat)
        b.box(u - t, u + t, d1 + 0.068, v1, zb0, z1 - 0.008, mat)
        b.box(u - t, u + t, d0 - 0.06, d1 + 0.06, zb0 + dh + 0.068, z1 - 0.008, mat)
        for a, c in ((v0 + 0.02, d0 - 0.072), (d1 + 0.072, v1 - 0.08)):
            if c > a + 0.02:
                b.box(u - t - 0.022, u - t - 0.006, a, c, zbb, zbb + 0.10, "WoodWalnut")
                b.box(u + t + 0.006, u + t + 0.022, a, c, zbb, zbb + 0.10, "WoodWalnut")
        b.box(u - t - 0.014, u + t + 0.014, d0 - 0.06, d0, zbb, zb0 + dh, "WoodWalnut")
        b.box(u - t - 0.014, u + t + 0.014, d1, d1 + 0.06, zbb, zb0 + dh, "WoodWalnut")
        b.box(u - t - 0.014, u + t + 0.014, d0 - 0.06, d1 + 0.06, zb0 + dh + 0.006, zb0 + dh + 0.06, "WoodWalnut")


def _framed_partition_v(b, v, u0, u1, z0, z1, door_u=None, dw=1.05, dh=2.15, mat="Drywall"):
    """Seamless interior partition along constant v with strictly non-overlapping walnut baseboards & casing."""
    t = 0.065
    zb0 = z0 + 0.008
    zbb = z0 + 0.024
    if door_u is None:
        b.box(u0, u1, v - t, v + t, zb0, z1 - 0.008, mat)
        b.box(u0 + 0.02, u1 - 0.02, v - t - 0.022, v - t - 0.006, zbb, zbb + 0.10, "WoodWalnut")
        b.box(u0 + 0.02, u1 - 0.02, v + t + 0.006, v + t + 0.022, zbb, zbb + 0.10, "WoodWalnut")
    else:
        d0, d1 = door_u - 0.5 * dw, door_u + 0.5 * dw
        b.box(u0, d0 - 0.068, v - t, v + t, zb0, z1 - 0.008, mat)
        b.box(d1 + 0.068, u1, v - t, v + t, zb0, z1 - 0.008, mat)
        b.box(d0 - 0.06, d1 + 0.06, v - t, v + t, zb0 + dh + 0.068, z1 - 0.008, mat)
        for a, c in ((u0 + 0.02, d0 - 0.072), (d1 + 0.072, u1 - 0.02)):
            if c > a + 0.02:
                b.box(a, c, v - t - 0.022, v - t - 0.006, zbb, zbb + 0.10, "WoodWalnut")
                b.box(a, c, v + t + 0.006, v + t + 0.022, zbb, zbb + 0.10, "WoodWalnut")
        b.box(d0 - 0.06, d0, v - t - 0.014, v + t + 0.014, zbb, zb0 + dh, "WoodWalnut")
        b.box(d1, d1 + 0.06, v - t - 0.014, v + t + 0.014, zbb, zb0 + dh, "WoodWalnut")
        b.box(d0 - 0.06, d1 + 0.06, v - t - 0.014, v + t + 0.014, zb0 + dh + 0.006, zb0 + dh + 0.06, "WoodWalnut")


def build_interior_office(coll, mats):
    b_arch = BMBuilder("PVAB_Int_Office_Arch", mats)
    b_furn = BMBuilder("PVAB_Int_Office_Furn", mats)

    # Exact interior envelope cleanly 0.04m inside exterior walls (ZERO SAT overlap & ZERO raw brick indoors!)
    ui0, ui1 = U_OF0 + 0.32, U_OF1 - 0.32
    vi0, vi1 = V_OF0 + 0.06, V_OF1 - 0.32
    un_in = U_NOTCH - 0.32
    zf, zc = 0.06, Z_OF_CEIL - 0.04

    # 1. Continuous Subfloor + Zone Flooring + Acoustic Grid Ceiling (seals 100% of office wing, 0 coplanar overlaps!)
    b_arch.box(ui0, un_in + 0.18, vi0, 24.38, 0.058, zf + 0.006, "LobbyTile")
    b_arch.box(ui0, 14.28, 24.42, vi1, 0.058, zf + 0.006, "Carpet")
    b_arch.box(14.32, ui1, 24.42, vi1, 0.058, zf + 0.006, "TileFloor")
    zf = zf + 0.006
    # Conference & Breakroom zone overlays (strictly +0.008m above zf!)
    b_arch.box(2.20, 9.64, vi0 + 0.16, 22.24, zf + 0.008, zf + 0.016, "Carpet")
    b_arch.box(ui0 + 0.08, 2.00, vi0 + 0.16, 22.24, zf + 0.008, zf + 0.016, "TileFloor")
    # Sealed Acoustic Grid Ceiling across the entire office wing (2 clean non-overlapping rectangles!)
    b_arch.box(ui0, un_in + 0.18, vi0, vi1, zc, zc + 0.044, "CeilingGrid")
    b_arch.box(un_in + 0.19, ui1, V_NOTCH_N + 0.30, vi1, zc, zc + 0.044, "CeilingGrid")

    # 2. Drywall Interior Liners along Exterior Walls (seals 100% of brick/metal indoors, zero hairline slits!)
    _framed_partition_v(b_arch, vi0 + 0.08, ui0 + 0.08, un_in + 0.12, zf, zc, door_u=11.40, dw=1.80, dh=2.20)
    b_arch.box(ui1 - 0.05, ui1, V_NOTCH_N + 0.38, vi1 - 0.06, zf + 0.008, zc - 0.008, "Drywall")
    b_arch.box(un_in + 0.20, ui1 - 0.06, V_NOTCH_N + 0.30, V_NOTCH_N + 0.36, zf + 0.008, zc - 0.008, "Drywall")
    # Clean drywall vestibule return enclosing V3 alcove between storefront & restroom (zero open gap in 02_int!)
    b_arch.box(un_in + 0.12, un_in + 0.19, V_NOTCH_N + 0.02, 24.34, zf + 0.008, zc - 0.008, "Drywall")
    b_arch.box(un_in + 0.09, un_in + 0.112, V_NOTCH_N + 0.04, 24.33, zf + 0.024, zf + 0.12, "WoodWalnut")
    nw_cutouts = [(-2.35, -1.25), (0.85, 1.95), (4.05, 5.15), (7.25, 8.35), (10.10, 14.30)]
    cur = ui0 + 0.08
    for c0, c1 in nw_cutouts:
        if c0 > cur + 0.02:
            b_arch.box(cur, c0 - 0.008, vi1 - 0.05, vi1, zf + 0.008, zc - 0.008, "Drywall")
            for pu_t in (3.20, 9.60):
                if cur < pu_t < c0:
                    b_arch.box(cur + 0.01, pu_t - 0.10, vi1 - 0.072, vi1 - 0.056, zf + 0.024, zf + 0.12, "WoodWalnut")
                    b_arch.box(pu_t + 0.10, c0 - 0.016, vi1 - 0.072, vi1 - 0.056, zf + 0.024, zf + 0.12, "WoodWalnut")
                    break
            else:
                b_arch.box(cur + 0.01, c0 - 0.016, vi1 - 0.072, vi1 - 0.056, zf + 0.024, zf + 0.12, "WoodWalnut")
        # Wide overlapping drywall window jambs strictly behind vi1 (seals 100% of hairline daylight slits!)
        b_arch.box(c0 - 0.016, c0 + 0.032, vi1 + 0.008, V_OF1 - 0.15, zf + 0.22, zc - 0.016, "Drywall")
        b_arch.box(c1 - 0.032, c1 + 0.016, vi1 + 0.008, V_OF1 - 0.15, zf + 0.22, zc - 0.016, "Drywall")
        cur = c1 + 0.008
    if ui1 > cur + 0.02:
        b_arch.box(cur, ui1 - 0.06, vi1 - 0.05, vi1, zf + 0.008, zc - 0.008, "Drywall")
    sw_cutouts = [(17.80, 18.90), (22.40, 23.50), (27.40, 28.50)]
    cur = vi0 + 0.16
    for c0, c1 in sw_cutouts:
        if c0 > cur + 0.02:
            b_arch.box(ui0, ui0 + 0.05, cur, c0 - 0.008, zf + 0.008, zc - 0.008, "Drywall")
            b_arch.box(ui0 + 0.056, ui0 + 0.072, cur + 0.01, c0 - 0.016, zf + 0.024, zf + 0.12, "WoodWalnut")
        b_arch.box(U_OF0 + 0.15, ui0 - 0.008, c0 - 0.016, c0 + 0.032, zf + 0.22, zc - 0.016, "Drywall")
        b_arch.box(U_OF0 + 0.15, ui0 - 0.008, c1 - 0.032, c1 + 0.016, zf + 0.22, zc - 0.016, "Drywall")
        cur = c1 + 0.008
    if vi1 > cur + 0.02:
        b_arch.box(ui0, ui0 + 0.05, cur, vi1 - 0.06, zf + 0.008, zc - 0.008, "Drywall")

    # 3. Interior Room Partitions (Restroom South wall extends cleanly all the way to ui1 + privacy oak door!)
    _framed_partition_v(b_arch, 24.45, ui0 + 0.08, 3.10, zf, zc, door_u=0.0, dw=1.00)
    _framed_partition_v(b_arch, 24.45, 3.30, 9.50, zf, zc, door_u=6.40, dw=1.00)
    _framed_partition_v(b_arch, 24.45, 9.70, 14.20, zf, zc, door_u=11.95, dw=1.05)
    _framed_partition_v(b_arch, 24.45, 14.40, ui1 - 0.06, zf, zc, door_u=15.10, dw=1.00)
    # Closed Paneled Oak Restroom Privacy Door w/ Chrome Lever Handle (zero restroom sightline from lobby!)
    b_arch.box(14.62, 15.58, 24.42, 24.48, zf + 0.024, zf + 2.13, "WoodOak")
    b_arch.box(15.42, 15.52, 24.38, 24.412, zf + 0.98, zf + 1.02, "Chrome")
    b_arch.box(15.42, 15.52, 24.488, 24.52, zf + 0.98, zf + 1.02, "Chrome")
    _framed_partition_u(b_arch, 3.20, 24.40, vi1 - 0.06, zf, zc)
    _framed_partition_u(b_arch, 9.60, 24.40, vi1 - 0.06, zf, zc)
    _framed_partition_u(b_arch, 14.30, 24.40, vi1 - 0.06, zf, zc)
    _framed_partition_v(b_arch, 22.35, ui0 + 0.08, 2.00, zf, zc, door_u=-0.60, dw=1.10)
    _framed_partition_v(b_arch, 22.35, 2.20, 9.65, zf, zc, door_u=7.40, dw=1.35)
    _framed_partition_u(b_arch, 2.10, vi0 + 0.18, 22.40, zf, zc)
    _framed_partition_u(b_arch, 9.75, vi0 + 0.18, 22.40, zf, zc)

    # 4. ZONE A: RECEPTION & RESIDENT SERVICES LOBBY (u = 9.85..un_in, v = 15.80..22.35)
    b_furn.box(10.80, 11.45, 17.60, 21.10, zf + 0.008, zf + 0.096, "SteelDark")
    b_furn.box(10.75, 11.50, 17.55, 21.15, zf + 0.104, zf + 1.036, "WoodOak")
    b_furn.box(10.70, 11.58, 17.50, 21.20, zf + 1.044, zf + 1.10, "Quartz")
    b_furn.box(11.508, 12.60, 17.55, 18.25, zf + 0.104, zf + 1.036, "WoodOak")
    b_furn.box(11.588, 12.65, 17.50, 18.30, zf + 1.044, zf + 1.10, "Quartz")
    # Desk PCs behind reception counter + 2 curved swivel chairs
    add_open_laptop(b_furn, 11.12, 18.90, zf + 1.10, yaw_deg=-90.0)
    add_open_laptop(b_furn, 11.12, 20.30, zf + 1.10, yaw_deg=-90.0)
    add_curved_chair(b_furn, 10.22, 19.00, zf, yaw_deg=-90.0, fab="FabNavy")
    add_curved_chair(b_furn, 10.22, 20.30, zf, yaw_deg=-90.0, fab="FabNavy")
    # Iconic "PURDUE VILLAGE ADMINISTRATION" Walnut & Gold Crest on back lobby wall (u = 9.86)
    b_furn.box(9.84, 9.90, 18.05, 20.65, 1.38, 2.68, "WoodWalnut")
    b_furn.sign_quad((9.91, 18.12, 1.44), (9.91, 20.58, 1.44), (9.91, 20.58, 2.62), (9.91, 18.12, 2.62), "TexLobbyCrest")
    # Facility Directory Board near warehouse/corridor doorway (v = 15.74)
    b_furn.box(12.90, 14.00, vi0 + 0.16, vi0 + 0.22, 1.12, 2.48, "BronzeFrame")
    b_furn.sign_quad((12.96, vi0 + 0.23, 1.18), (13.94, vi0 + 0.23, 1.18),
                     (13.94, vi0 + 0.23, 2.42), (12.96, vi0 + 0.23, 2.42), "TexDirectory")
    # Waiting Lounge Seating (Plush Navy Sofa, Gold Accent Chairs, Walnut Coffee Table & Potted Ficus)
    add_plush_sofa(b_furn, 13.70, 17.65, zf, yaw_deg=0.0, length=2.10, fab="FabNavy")
    b_furn.box(13.10, 14.30, 18.60, 19.25, zf + 0.38, zf + 0.43, "WoodWalnut")
    for cu_t in (13.18, 14.22):
        for cv_t in (18.68, 19.17):
            b_furn.cyl_z(cu_t, cv_t, zf, zf + 0.38, 0.022, "SteelDark", segs=8)
    add_potted_ficus(b_furn, 15.20, 16.55, zf, h=1.65)
    add_potted_ficus(b_furn, 10.35, 22.00, zf, h=1.45)
    # Green EXIT sign above warehouse dispatch double doorway (correct non-mirrored left-to-right UV order!)
    b_arch.box(11.12, 11.68, vi0 + 0.20, vi0 + 0.26, 2.34, 2.60, "SteelDark")
    b_arch.sign_quad((11.66, vi0 + 0.27, 2.36), (11.14, vi0 + 0.27, 2.36),
                     (11.14, vi0 + 0.27, 2.58), (11.66, vi0 + 0.27, 2.58), "TexExit")
    _troffer(b_arch, coll, "L_Of_Lobby_1", 13.60, 20.60, zc, energy=190.0)
    _troffer(b_arch, coll, "L_Of_Lobby_2", 11.80, 19.40, zc, energy=175.0)
    _troffer(b_arch, coll, "L_Of_Corr_1", 6.20, 23.40, zc, energy=135.0)
    _troffer(b_arch, coll, "L_Of_Corr_2", 0.40, 23.40, zc, energy=135.0)

    # 5. ZONE B: DIRECTOR'S SUITE (u = 9.7..14.2, v = 24.6..vi1 — right behind the 3-bay NW storefront!)
    add_articulated_desk(b_furn, 11.95, 28.40, zf, yaw_deg=180.0, lu=1.85, lv=0.86, with_pc=True)
    add_curved_chair(b_furn, 11.95, 29.22, zf, yaw_deg=180.0, fab="FabNavy")
    add_curved_chair(b_furn, 11.35, 27.45, zf, yaw_deg=10.0, fab="FabGold")
    add_curved_chair(b_furn, 12.55, 27.45, zf, yaw_deg=-10.0, fab="FabGold")
    b_furn.box(9.69, 9.74, 27.20, 29.20, 1.15, 2.45, "WoodWalnut")
    b_furn.sign_quad((9.75, 27.28, 1.22), (9.75, 29.12, 1.22), (9.75, 29.12, 2.38), (9.75, 27.28, 2.38), "TexCampusMap")
    # Open-shelf Walnut Bookcase stocked with colorful Purdue housing binders on East wall (u = 13.78..14.18)
    b_furn.box(14.14, 14.18, 26.80, 29.40, zf + 0.008, zf + 2.05, "WoodWalnut")
    b_furn.box(13.78, 14.13, 26.80, 26.85, zf + 0.008, zf + 2.05, "WoodWalnut")
    b_furn.box(13.78, 14.13, 29.35, 29.40, zf + 0.008, zf + 2.05, "WoodWalnut")
    b_furn.box(13.78, 14.13, 26.858, 29.342, zf + 2.00, zf + 2.05, "WoodWalnut")
    b_furn.box(13.78, 14.13, 26.858, 29.342, zf + 0.008, zf + 0.06, "WoodWalnut")
    b_cols = ("FabNavy", "FabGold", "ToolRed", "FabCharcoal", "RackTeal")
    for s_idx, shz in enumerate((0.46, 0.92, 1.38)):
        b_furn.box(13.78, 14.13, 26.858, 29.342, zf + shz, zf + shz + 0.036, "WoodOak")
        # Stock varied binder rows on each shelf
        bv = 26.94
        bk = 0
        while bv < 29.18:
            bh = 0.24 + 0.08 * ((s_idx + bk) % 3)
            bw = 0.065 + 0.02 * (bk % 2)
            b_furn.box(13.84, 14.11, bv, bv + bw, zf + shz + 0.044, zf + shz + 0.044 + bh, b_cols[(s_idx + bk) % len(b_cols)])
            bv += bw + 0.045
            bk += 1
    add_potted_ficus(b_furn, 10.35, 31.10, zf + 0.008, h=1.55)
    _troffer(b_arch, coll, "L_Of_Dir_1", 11.95, 28.20, zc, energy=175.0)

    # 6. ZONE C: HOUSING LEASING & OPERATIONS OFFICES (articulated 4-drawer lateral file cabinets + wall map!)
    for ox, oy, tag in ((6.40, 28.20, "Leas1"), (-0.10, 28.20, "Leas2")):
        add_articulated_desk(b_furn, ox, oy, zf, yaw_deg=180.0, lu=1.65, lv=0.78, with_pc=True)
        add_curved_chair(b_furn, ox, oy + 0.78, zf, yaw_deg=180.0, fab="FabNavy")
        add_curved_chair(b_furn, ox - 0.55, oy - 0.85, zf, yaw_deg=12.0, fab="FabGold")
        add_curved_chair(b_furn, ox + 0.55, oy - 0.85, zf, yaw_deg=-12.0, fab="FabGold")
        # Two articulated 4-drawer lateral steel file cabinets w/ drawer reveals & chrome pulls
        for fy0 in (26.05, 27.30):
            b_furn.box(ox + 2.45, ox + 3.00, fy0, fy0 + 1.15, zf + 0.008, zf + 1.32, "SteelGalv")
            for dk in range(4):
                dz = zf + 0.06 + dk * 0.31
                b_furn.box(ox + 2.426, ox + 2.442, fy0 + 0.04, fy0 + 1.11, dz, dz + 0.28, "TrimWhite")
                b_furn.box(ox + 2.408, ox + 2.420, fy0 + 0.44, fy0 + 0.71, dz + 0.19, dz + 0.22, "Chrome")
        _troffer(b_arch, coll, f"L_Of_{tag}", ox, oy, zc, energy=160.0)
    # Framed Purdue Village Site Map on Leasing Office 1 East wall (u = 9.48)
    b_furn.box(9.46, 9.51, 26.80, 28.60, 1.48, 2.52, "WoodWalnut")
    b_furn.sign_quad((9.45, 28.54, 1.54), (9.45, 26.86, 1.54), (9.45, 26.86, 2.46), (9.45, 28.54, 2.46), "TexCampusMap")

    # 7. ZONE D: STAFF CONFERENCE ROOM (u = 2.2..9.65, v = vi0+0.16..22.25)
    zf_c = zf + 0.016
    b_furn.box(3.80, 8.00, 18.25, 19.75, zf_c + 0.72, zf_c + 0.78, "WoodWalnut")
    for cu_l in (4.50, 7.30):
        b_furn.box(cu_l - 0.12, cu_l + 0.12, 18.60, 19.40, zf_c + 0.008, zf_c + 0.712, "SteelDark")
    for idx, cu_c in enumerate((4.35, 5.40, 6.45, 7.50)):
        add_curved_chair(b_furn, cu_c, 17.70, zf_c, yaw_deg=0.0, fab="FabNavy")
        add_curved_chair(b_furn, cu_c, 20.30, zf_c, yaw_deg=180.0, fab="FabNavy")
        if idx in (0, 2):
            add_open_laptop(b_furn, cu_c, 18.55, zf_c + 0.78, yaw_deg=0.0)
        if idx in (1, 3):
            add_open_laptop(b_furn, cu_c, 19.45, zf_c + 0.78, yaw_deg=180.0)
    add_curved_chair(b_furn, 8.55, 19.00, zf_c, yaw_deg=90.0, fab="FabGold")
    b_furn.box(2.18, 2.24, 17.85, 20.15, 1.15, 2.42, "SteelDark")
    b_furn.sign_quad((2.25, 17.92, 1.22), (2.25, 20.08, 1.22), (2.25, 20.08, 2.35), (2.25, 17.92, 2.35), "TexConfScreen")
    b_furn.box(4.80, 6.80, vi0 + 0.16, vi0 + 0.21, 1.18, 2.42, "WoodWalnut")
    b_furn.sign_quad((6.74, vi0 + 0.22, 1.24), (4.86, vi0 + 0.22, 1.24),
                     (4.86, vi0 + 0.22, 2.36), (6.74, vi0 + 0.22, 2.36), "TexCampusMap")
    _troffer(b_arch, coll, "L_Of_Conf_1", 4.60, 19.00, zc, energy=175.0)
    _troffer(b_arch, coll, "L_Of_Conf_2", 7.20, 19.00, zc, energy=175.0)

    # 8. ZONE E: STAFF BREAKROOM & KITCHENETTE (u = ui0+0.08..2.02, v = vi0+0.16..22.25)
    zf_b = zf + 0.016
    b_furn.box(1.42, 1.98, 16.40, 20.40, zf_b + 0.008, zf_b + 0.096, "SteelDark")
    b_furn.box(1.38, 1.98, 16.40, 20.40, zf_b + 0.104, zf_b + 0.874, "WoodMaple")
    b_furn.box(1.34, 2.00, 16.38, 20.42, zf_b + 0.882, zf_b + 0.93, "Quartz")
    b_furn.box(1.94, 1.99, 16.40, 20.40, zf_b + 0.938, zf_b + 1.554, "TileWall")
    b_furn.box(1.62, 1.98, 16.40, 20.40, zf_b + 1.562, zf_b + 2.32, "WoodMaple")
    for k in range(6):
        vy0 = 16.46 + k * 0.65
        b_furn.box(1.356, 1.372, vy0, vy0 + 0.61, zf_b + 0.14, zf_b + 0.84, "WoodOak")
        b_furn.box(1.332, 1.348, vy0 + 0.28, vy0 + 0.30, zf_b + 0.66, zf_b + 0.78, "Chrome")
        b_furn.box(1.596, 1.612, vy0, vy0 + 0.61, zf_b + 1.60, zf_b + 2.28, "WoodOak")
        b_furn.box(1.572, 1.588, vy0 + 0.28, vy0 + 0.30, zf_b + 1.68, zf_b + 1.80, "Chrome")
    b_furn.box(1.46, 1.86, 18.10, 18.75, zf_b + 0.938, zf_b + 0.952, "Stainless")
    b_furn.cyl_z(1.90, 18.42, zf_b + 0.938, zf_b + 1.18, 0.015, "Chrome", segs=8)
    b_furn.box(1.45, 1.92, 16.75, 17.35, zf_b + 0.938, zf_b + 1.28, "Stainless")
    b_furn.box(1.425, 1.442, 16.82, 17.20, zf_b + 0.98, zf_b + 1.23, "SteelDark")
    # Sculpted commercial stainless/black drip coffee brewer w/ glass carafe!
    b_furn.box(1.56, 1.92, 19.38, 19.72, zf_b + 0.938, zf_b + 0.98, "SteelDark")
    b_furn.box(1.76, 1.92, 19.40, 19.70, zf_b + 0.988, zf_b + 1.34, "Stainless")
    b_furn.box(1.52, 1.752, 19.40, 19.70, zf_b + 1.24, zf_b + 1.34, "SteelDark")
    b_furn.cyl_z(1.64, 19.55, zf_b + 0.988, zf_b + 1.18, 0.085, "BronzeFrame", segs=12)
    b_furn.cyl_z(1.64, 19.55, zf_b + 1.188, zf_b + 1.21, 0.075, "SteelDark", segs=10)
    b_furn.box(1.22, 1.98, 20.52, 21.48, zf_b + 0.008, zf_b + 1.84, "Stainless")
    b_furn.box(1.196, 1.212, 20.99, 21.01, zf_b + 0.62, zf_b + 1.82, "SteelDark")
    b_furn.box(1.196, 1.212, 20.54, 21.46, zf_b + 0.58, zf_b + 0.61, "SteelDark")
    b_furn.box(1.186, 1.212, 20.62, 20.84, zf_b + 1.05, zf_b + 1.44, "SteelDark")
    b_furn.box(-1.60, -0.20, 18.10, 19.20, zf_b + 0.72, zf_b + 0.76, "WoodMaple")
    for tu in (-1.52, -0.28):
        for tv in (18.18, 19.12):
            b_furn.cyl_z(tu, tv, zf_b + 0.008, zf_b + 0.712, 0.024, "SteelDark", segs=8)
    add_curved_chair(b_furn, -1.20, 17.55, zf_b, yaw_deg=0.0, fab="FabGold")
    add_curved_chair(b_furn, -0.60, 17.55, zf_b, yaw_deg=0.0, fab="FabGold")
    add_curved_chair(b_furn, -1.20, 19.75, zf_b, yaw_deg=180.0, fab="FabGold")
    add_curved_chair(b_furn, -0.60, 19.75, zf_b, yaw_deg=180.0, fab="FabGold")
    _troffer(b_arch, coll, "L_Of_Break_1", -0.50, 18.80, zc, energy=175.0)

    # 9. ZONE F: SEALED TILED ADA RESTROOM SUITE (strictly non-overlapping corners!)
    ru0, ru1 = 14.40, ui1 - 0.07
    rv0, rv1 = 24.56, vi1 - 0.07
    zw = zf + 1.48
    b_arch.box(ru0, ru1, rv0, rv0 + 0.028, zf + 0.008, zw - 0.006, "TileWall")
    b_arch.box(ru0, ru1, rv0, rv0 + 0.038, zw + 0.004, zw + 0.048, "SlateCap")
    b_arch.box(ru0, ru1, rv1 - 0.028, rv1, zf + 0.008, zw - 0.006, "TileWall")
    b_arch.box(ru0, ru1, rv1 - 0.038, rv1, zw + 0.004, zw + 0.048, "SlateCap")
    b_arch.box(ru0, ru0 + 0.028, rv0 + 0.036, rv1 - 0.036, zf + 0.008, zw - 0.006, "TileWall")
    b_arch.box(ru0, ru0 + 0.038, rv0 + 0.046, rv1 - 0.046, zw + 0.004, zw + 0.048, "SlateCap")
    b_arch.box(ru1 - 0.028, ru1, rv0 + 0.036, rv1 - 0.036, zf + 0.008, zw - 0.006, "TileWall")
    b_arch.box(ru1 - 0.038, ru1, rv0 + 0.046, rv1 - 0.046, zw + 0.004, zw + 0.048, "SlateCap")
    add_restroom_vanity(b_furn, ru0 + 0.35, ru1 - 0.85, rv1 - 0.64, rv1 - 0.05, zf, n_sinks=2, face_dir="-v")
    b_furn.box(ru1 - 0.68, ru1 - 0.32, rv1 - 0.16, rv1 - 0.05, zf + 1.15, zf + 1.62, "Stainless")
    b_furn.box(ru1 - 0.62, ru1 - 0.38, rv1 - 0.18, rv1 - 0.166, zf + 1.17, zf + 1.21, "SteelDark")
    b_furn.box(ru1 - 0.68, ru1 - 0.32, rv1 - 0.38, rv1 - 0.06, zf + 0.008, zf + 0.64, "Stainless")
    sv_m = rv0 + 1.85
    for pv in (rv0 + 0.25, sv_m, rv0 + 3.55):
        b_furn.box(ru1 - 1.58, ru1 - 0.05, pv, pv + 0.035, zf + 0.228, zf + 1.92, "StallPart")
        b_furn.box(ru1 - 1.58, ru1 - 1.48, pv, pv + 0.035, zf + 0.008, zf + 0.22, "Chrome")
    b_furn.box(ru1 - 1.58, ru1 - 1.54, rv0 + 0.295, sv_m - 0.01, zf + 0.228, zf + 1.92, "StallPart")
    # North ADA stall door swung cleanly 85 deg INWARD along North partition -> 100% unobstructed view of toilet, flushometer & grab bars!
    b_furn.rot_box(ru1 - 1.14, rv0 + 3.44, zf + 0.228, zf + 1.92, 0.86, 0.032, 6.0, "StallPart")
    add_toilet(b_furn, ru1 - 0.44, rv0 + 1.05, zf, yaw_deg=90.0)
    add_toilet(b_furn, ru1 - 0.44, sv_m + 0.85, zf, yaw_deg=90.0)
    b_furn.box(ru1 - 1.15, ru1 - 0.18, rv0 + 3.47, rv0 + 3.51, zf + 0.84, zf + 0.88, "Chrome")
    b_furn.box(ru1 - 0.11, ru1 - 0.07, sv_m + 0.22, rv0 + 3.35, zf + 0.90, zf + 0.94, "Chrome")
    b_furn.box(ru1 - 1.02, ru1 - 0.74, rv0 + 3.44, rv0 + 3.53, zf + 0.64, zf + 0.78, "Stainless")
    _troffer(b_arch, coll, "L_Of_RR_1", 0.5 * (ru0 + ru1), rv0 + 1.80, zc, energy=185.0)
    _troffer(b_arch, coll, "L_Of_RR_2", 0.5 * (ru0 + ru1), rv1 - 1.80, zc, energy=185.0)

    return [b_arch.finalize(coll), b_furn.finalize(coll)]
