# ======================================================================== r04 overrides: 1929 and 1942/1948 wings
# Appended by assemble_r03.py --rev r04 after ext.py. Explicit per-face openings replace the r5 uniform families
# (M16 2022 aerial, M17 2023 6-inch ortho, M19 2015 NW aerial, 2015 study photo); positions along each face are
# estimates read from the rectified aerials (change_log.md r04). Roofs follow r5 (LiDAR); the r5 brick link across
# the light court is replaced by the rooftop duct seen on M16/M17; rooftop boxes are walked counter-clockwise so
# their brick (not the interior finish) faces outward.


def lozenge(mb, mat, A, t, out, s, zc, hw, hh, d=0.02):
    """Brick diamond panel on a wall face (front + 4 sides, d proud)."""
    pts = [(hw, 0.0), (0.0, hh), (-hw, 0.0), (0.0, -hh)]
    F = [_wp(A, t, out, s + x, d, zc + z) for x, z in pts]
    Bk = [_wp(A, t, out, s + x, 0.0, zc + z) for x, z in pts]
    mb.poly(mat, F)
    for i in range(4):
        j = (i + 1) % 4
        mb.poly(mat, [F[i], Bk[i], Bk[j], F[j]])


def _fr4(a, b):
    A, B = Vector(a), Vector(b)
    t = (B - A).normalized()
    return A, B, t, Vector((t.y, -t.x))


def build_1929(mb):
    """1929 laboratory wing (r04): NE face with paired windows between brick piers and a narrow end column, SE end
    with two floors of wide windows over the G044B window, G044 receiving door and GS03 stair door / window (REQ
    12e), SW face with the loading-dock overhead door and two window columns; r5 roof (flat membrane behind a
    parapet, central red gable)."""
    bands = [(1.25, 1.45, 0.1, "stone")]
    rows = {r[0]: r for r in FAM["1929"]["rows"]}
    # NE face (light court), walked SE -> NW: s = 67.38 - v
    A, B, t, out = _fr4(uv(48.1, 67.38), uv(48.1, 19.55))
    ops = []
    for v in (27.6, 32.8, 38.0, 43.1, 48.3, 53.5, 58.6, 63.8):
        sc = 67.38 - v
        for c in (sc - 1.0375, sc + 1.0375):   # r04 (REQ 12c): two 1.775 m sashes about a 0.30 m mullion
            for lab in ("b", "1", "2", "3"):
                if lab == "3" and abs(v - 32.8) < 0.1:
                    continue  # the rooftop duct enters the wall here
                za, zb = rows[lab][1], rows[lab][2]
                if lab == "b":
                    ops.append((c - 0.8875, c + 0.8875, za, zb, 1, None, "glass_dark"))
                else:
                    ops.append((c - 0.8875, c + 0.8875, za, zb, 1, 0.7))
    sn = 67.38 - 23.8  # narrow window column next to the 1932 bar
    for lab in ("1", "2", "3"):
        ops.append((sn - 0.35, sn + 0.35, rows[lab][1], rows[lab][2], 0, 0.7))
    facade(mb, A, B, 13.0, None, openings_extra=ops, wall_mat="brick_old", bands=bands)
    for v in (25.0, 30.2, 35.4, 40.55, 45.7, 50.9, 56.05, 61.2, 66.4):   # r04 (REQ 12c): ~1.15 m pilasters
        mb.box("brick_old", A + t * (67.38 - v - 0.575), t, out, 1.15, 0.12, 1.4, 12.4)
    # SE end: s = u - 26.8. r04 (research REQ 12e, I02 / M14 plans): G044B window (under the FID108 canopy), G044
    # receiving door (personnel leaf + coiling door, NE of the annex), GS03 stair exit door and stair window; the
    # F1 / F2 wide windows are unchanged (G heights under the canopy are estimates)
    A, B, t, out = _fr4(uv(26.8, 67.38), uv(48.1, 67.38))
    ops = [(sc - 1.3, sc + 1.3, rows[lab][1], rows[lab][2], 3, 0.7) for sc in (2.7, 8.0, 13.3, 18.6)
           for lab in ("2", "3")]
    ops.append((1.05, 2.90, 1.5, 3.4, 1, 0.6))                      # G044B window
    ops.append((15.9, 17.7, rows["1"][1], rows["1"][2], 1, 0.7))    # GS03 stair window
    ops.append((9.1, 10.0, 0.0, 2.3, 0, None, "metal_dark"))         # G044 personnel leaf
    ops.append((10.0, 12.65, 0.0, 3.1, 0, None, "void"))             # G044 coiling door (below)
    ops.append((13.0, 13.95, 0.0, 2.3, 0, None, "metal_dark"))       # GS03 stair exit door
    facade(mb, A, B, 13.0, None, openings_extra=ops, wall_mat="brick_old", bands=bands,
           gaps=[(9.0, 12.75), (12.9, 14.05)])
    mb.box("metal_panel", A + t * 10.0 - out * 0.15, t, -out, 2.65, 0.06, 0.0, 3.1)   # coiling door curtain
    for k in range(1, 11):
        mb.box("metal_dark", A + t * 10.0 - out * 0.12, t, out, 2.65, 0.02, k * 0.28, k * 0.28 + 0.02)
    mb.box("metal_dark", A + t * 9.95, t, out, 2.75, 0.30, 3.1, 3.45)   # coil housing under the canopy
    # SW face: s = v - 19.55; loading-dock overhead door under two window columns
    A, B, t, out = _fr4(uv(26.8, 19.55), uv(26.8, 67.38))
    d0, d1 = 37.85, 41.05
    ops = [(d0, d1, 1.2, 3.55, 0, None, "void")]
    ops += [(sc - 1.3, sc + 1.3, rows[lab][1], rows[lab][2], 3, 0.7) for sc in (39.05, 44.25) for lab in ("2", "3")]
    facade(mb, A, B, 13.0, None, openings_extra=ops, wall_mat="brick_old", bands=bands, gaps=[(d0, d1)])
    mb.box("metal_panel", A + t * d0 - out * 0.15, t, -out, d1 - d0, 0.06, 1.2, 3.55)  # overhead door
    for k in range(1, 8):
        mb.box("metal_dark", A + t * d0 - out * 0.12, t, out, d1 - d0, 0.02, 1.2 + k * 0.29, 1.22 + k * 0.29)
    # roof (r5, LiDAR): flat membrane behind the parapet, central red gable hipped at the SE end
    poly = ccw([tuple(p) for p in VOL["w1929"]])
    P = [Vector(p) for p in poly]
    ip = inset_poly(P, [0.3] * 4)
    flat(mb, "memb_gray", [(p.x, p.y) for p in ip], 11.7)
    coping(mb, P, 13.0)
    for i in range(4):
        a, b = ip[i], ip[(i + 1) % 4]
        mb.poly("brick_old", [Vector((b.x, b.y, 11.7)), Vector((a.x, a.y, 11.7)), Vector((a.x, a.y, 12.9)),
                              Vector((b.x, b.y, 12.9))])
    # r05 (review_r04 E7): the central red roof band is wider and darker than r04 in M13/M14 (still flanked by gray
    # membrane, research README M13) - widened symmetrically about the ridge from 11.7 m to 15.5 m (estimate)
    # r06 (review_r05 R2; M17 2023 6-inch ortho, the latest evidence): the gable is a muted-brown band about 58 %
    # of the 21.3 m width, set toward the SW wall (thin SW flank ~1.2 m, wide NE flank ~7.7 m of dark flat deck);
    # edges measured by eye on M17 against the wing outline - estimates (+/- 0.8 m). M13 (older) read wider.
    u0, u1, ur = 28.0, 40.4, 34.2
    v0, v1, vh = 19.55, 66.0, 61.0
    a, b, c, d = uv(u0, v0), uv(u1, v0), uv(u1, v1), uv(u0, v1)
    r0, r1 = uv(ur, v0), uv(ur, vh)

    def P3(p, z):
        return Vector((p.x, p.y, z))
    zr, ze = 14.9, 11.75
    mb.poly("roof_brown", [P3(a, ze), P3(d, ze), P3(r1, zr), P3(r0, zr)][::-1])
    mb.poly("roof_brown", [P3(b, ze), P3(r0, zr), P3(r1, zr), P3(c, ze)][::-1])
    mb.poly("roof_brown", [P3(d, ze), P3(c, ze), P3(r1, zr)][::-1])
    mb.poly("brick_old", [P3(a, ze), P3(r0, zr), P3(b, ze)][::-1])


def build_1942(mb):
    """1942/1948 east wing (r04): NE face with the aerial bay rhythm, a steel exit door, a narrow stair window and
    the glass-block entrance (stone surround, half-round medallion, lamp, steps), brick diamonds under the
    parapet; SE end with paired doors; SW light-court face on a 3.77 m rhythm; r5 roofs and penthouse; rooftop
    duct from the 1929 wing to the penthouse (M16, M17) instead of the r5 brick link; M16/M17 roof hatches."""
    bands = [(1.15, 1.35, 0.1, "stone")]
    fam = FAM["1942"]
    rows = {r[0]: r for r in fam["rows"]}

    def bay_ops(sc, labs=("b", "1", "2"), tr=None):
        return [(sc - rows[l][3] / 2, sc + rows[l][3] / 2) + tuple(rows[l][1:3]) +
                ((rows[l][4], tr if (tr is not None and l != "b") else rows[l][5])) +
                tuple(rows[l][6:7]) for l in labs]

    # NE face, walked SE -> NW: s = 67.33 - v
    A, B, t, out = _fr4(uv(69.42, 67.33), uv(69.42, 19.55))

    def bx(mat, s0, s1, d0, d1, z0, z1):
        mb.box(mat, A + t * s0 + out * d0, t, out, s1 - s0, d1 - d0, z0, z1)

    reg = sorted(67.33 - v for v in (21.8, 25.3, 28.8, 32.3, 45.3, 49.0, 52.6, 56.3, 60.6, 64.9))
    # r06 (review_r05 W2; schedule 1.B): the 1942 office bays 8-10 (v 45.3, 49.0, 52.6) carry 2x3 sash
    offices = [67.33 - v for v in (45.3, 49.0, 52.6)]
    ops = [o for sc in reg for o in bay_ops(sc, tr=([1 / 3, 2 / 3] if min(abs(sc - x) for x in offices) < 0.1
                                                    else None))]
    sx = 67.33 - 34.8  # steel exit door with a floor-2 window above
    ops.append((sx - 0.5, sx + 0.5, 0.3, 2.6, 0, None, "metal_dark"))
    ops += bay_ops(sx, ("2",))
    sn = 67.33 - 37.5  # narrow stair window
    ops += [(sn - 0.35, sn + 0.35, rows[l][1], rows[l][2], 0, 0.7) for l in ("1", "2")]
    se = 67.33 - 41.3  # glass-block entrance
    ops.append((se - 0.95, se + 0.95, 0.6, 2.8, 1, 0.82, "door_glass"))
    # r06 (review_r05 W2; schedule 1.B, M07 east-elevation photo): 8-column x 12-row glass-block stair window,
    # z 3.8-7.2, built block by block (0.20 x 0.26 m units, 0.025 m light mortar) in a void opening
    gb0, gb1, gz0, gz1 = se - 0.95, se + 0.95, 3.8, 7.2
    ops.append((gb0, gb1, gz0, gz1, 0, None, "void"))
    facade(mb, A, B, 8.4, None, openings_extra=ops, wall_mat="brick_old", bands=bands,
           gaps=[(24.4, 27.7), (sx - 0.6, sx + 0.6)])
    bx("concrete_ext", gb0, gb1, -0.24, -0.20, gz0, gz1)               # mortar bed behind the blocks
    cw, ch = (gb1 - gb0) / 8, (gz1 - gz0) / 12
    for i in range(8):
        for j in range(12):
            bx("glassblock_unit", gb0 + i * cw + 0.0125, gb0 + (i + 1) * cw - 0.0125, -0.20, -0.12,
               gz0 + j * ch + 0.0125, gz0 + (j + 1) * ch - 0.0125)
    bx("stone", gb0 - 0.08, gb1 + 0.08, -0.12, 0.06, gz0 - 0.12, gz0)  # stone sill
    for s0 in (se - 1.3, se + 0.95):  # stone jambs, head, half-round medallion, lamp, four steps
        bx("stone", s0, s0 + 0.35, 0.0, 0.18, 0.0, 2.8)
    bx("stone", se - 1.3, se + 1.3, 0.0, 0.18, 2.8, 2.95)
    disc_seg(mb, "stone", A + t * se, t, out, 2.95, 0.5, 0, 180, 0.0, 0.18, n=12)
    bx("bronze", se - 0.08, se + 0.08, 0.18, 0.30, 3.05, 3.3)
    for (h, dpt) in ((0.15, 1.2), (0.3, 0.9), (0.45, 0.6), (0.6, 0.3)):
        bx("stone", se - 1.5, se + 1.5, 0.0, dpt, 0.0, h)
    for a_, b_ in zip(reg, reg[1:]):  # piers between neighbouring regular bays
        if b_ - a_ < 4.5:
            bx("brick_old", (a_ + b_) / 2 - 0.25, (a_ + b_) / 2 + 0.25, 0.0, 0.08, 1.3, 7.6)
    for sc in reg:   # r06 (review_r05 W2): recessed diamond panels read through a raised header rim
        lozenge(mb, "brick_soldier", A, t, out, sc, 7.8, 0.60, 0.38, d=0.045)
        lozenge(mb, "brick_pat", A, t, out, sc, 7.8, 0.47, 0.28, d=0.05)
    # SE end: s = u - 54.2
    A, B, t, out = _fr4(uv(54.2, 67.33), uv(69.42, 67.33))
    ops = [o for sc in (2.8, 12.0) for o in bay_ops(sc)] + bay_ops(7.6, ("2",))
    ops.append((6.4, 8.6, 0.3, 2.9, 1, 0.8, "door_glass"))
    facade(mb, A, B, 8.4, None, openings_extra=ops, wall_mat="brick_old", bands=bands, gaps=[(6.3, 8.7)])
    mb.box("stone", A + t * 6.2, t, out, 2.6, 0.45, 0.0, 0.3)  # step
    # SW light-court face: 12 bays
    facade(mb, uv(54.2, 19.55), uv(54.2, 67.33), 8.4, dict(fam, pitch=3.77, end=1.27), bands=bands)
    # roofs (r5, LiDAR): 1948 part 7.6, 1942 part 7.9, parapet 8.3, cross parapet
    poly = ccw([tuple(p) for p in VOL["w1942"]])
    P = [Vector(p) for p in poly]
    ip = inset_poly(P, [0.3] * 4)
    for (va, vb, zr) in ((19.85, 38.65, 7.6), (38.95, 67.03, 7.9)):
        flat(mb, "memb_gray", [uv(54.5, va), uv(69.12, va), uv(69.12, vb), uv(54.5, vb)], zr)
    coping(mb, P, 8.4)
    for i in range(4):
        a_, b_ = ip[i], ip[(i + 1) % 4]
        mb.poly("brick_old", [Vector((b_.x, b_.y, 7.6)), Vector((a_.x, a_.y, 7.6)), Vector((a_.x, a_.y, 8.3)),
                              Vector((b_.x, b_.y, 8.3))])
    mb.box("brick_old", uv(54.5, 38.65), U2, V2, 14.62, 0.3, 7.6, 8.3)
    mb.box("stone", uv(54.5, 38.6), U2, V2, 14.62, 0.4, 8.3, 8.4)
    # 1948 lift/stair penthouse (11.3), walls from the roof (not from the parapet line)
    q = ccw([uv(58.0, 33.8), uv(63.5, 33.8), uv(63.5, 37.8), uv(58.0, 37.8)])
    for i in range(4):
        facade(mb, q[i], q[(i + 1) % 4], 11.3, None, wall_mat="brick_old", z_bottom=7.6, ignore=("w1942",))
    flat(mb, "memb_gray", q, 11.3)
    coping(mb, q, 11.4)
    # rooftop duct (research ANSWER 9; M16, M17): 1929 NE wall -> across the light court -> elbow into the
    # penthouse NW wall (v 33.8); stiffener ribs every 2.4 m; steel legs only where it crosses the 1948 roof
    mb.box("duct", uv(48.1, 31.5), U2, V2, 15.1, 1.7, 8.42, 9.85)
    mb.box("duct", uv(61.5, 33.2), U2, V2, 1.7, 0.6, 8.42, 9.85)
    for u in (50.5, 52.9, 55.3, 57.7, 60.1):
        mb.box("duct", uv(u - 0.04, 31.46), U2, V2, 0.08, 1.78, 8.38, 9.89)
    for u in (55.6, 57.9, 60.3):
        for v in (31.65, 33.05):
            mb.box("metal_dark", uv(u - 0.05, v - 0.05), U2, V2, 0.1, 0.1, 7.6, 8.42)
    for (u, v, zr, zt) in ((59.8, 25.8, 7.6, 8.25), (63.6, 25.8, 7.6, 8.25), (59.9, 46.3, 7.9, 8.35),
                           (63.7, 46.6, 7.9, 8.35), (59.9, 53.3, 7.9, 8.35), (60.0, 59.3, 7.9, 8.35)):
        hatch(mb, u, v, zr, zt)  # roof hatches with low domes (M16, M17, ANSWER 9)
    mb.box("metal_panel", uv(62.35, 64.75), U2, V2, 0.7, 0.7, 7.92, 8.6)  # hooded exhaust fan (M17, ANSWER 9)
    mb.box("metal_panel", uv(62.2, 64.6), U2, V2, 1.0, 1.0, 8.6, 8.68)
    mb.box("metal_dark", uv(62.3, 64.7), U2, V2, 0.8, 0.8, 8.68, 8.92)
    cyl(mb, "metal_panel", tuple(uv(63.25, 65.6)), 0.06, 7.92, 9.6)  # thin vent stack beside it


def hatch(mb, u, v, zr, zt):
    """Roof hatch with a low four-sided dome (M16, M17; ANSWER 9): 1.1 m metal curb, translucent dome to zt."""
    zc = zt - 0.15
    mb.box("metal_panel", uv(u - 0.55, v - 0.55), U2, V2, 1.1, 1.1, zr + 0.02, zc)
    lo = [Vector(uv(u + a, v + b)) for a, b in ((0.52, 0.52), (-0.52, 0.52), (-0.52, -0.52), (0.52, -0.52))]
    hi = [Vector(uv(u + a, v + b)) for a, b in ((0.25, 0.25), (-0.25, 0.25), (-0.25, -0.25), (0.25, -0.25))]
    for i in range(4):  # uv-CCW runs clockwise in world xy, so each side is listed j -> i to face out
        j = (i + 1) % 4
        mb.poly("glassblock", [(lo[j].x, lo[j].y, zc), (lo[i].x, lo[i].y, zc), (hi[i].x, hi[i].y, zt),
                               (hi[j].x, hi[j].y, zt)])
    mb.poly("glassblock", [(p.x, p.y, zt) for p in hi[::-1]])


def build_annex_108(mb):
    """FID108 single-storey annex on the 1929 SE end, r04 (research REQ 12e, I02 / M14 plans + 2018 LiDAR roof
    3.70-3.74): plan u 30.00-35.82, v 67.38-70.95, brick on a stone base, SE face with a pair of steel doors
    (u 31.3-32.7) and a single door (u 34.3-35.2); the flat roof continues as a canopy over u 28.0-39.5,
    v 67.38-75.1 on steel posts, white fascia (facade schedule). The G044 receiving door lies NE of the annex under
    the canopy (build_1929)."""
    bands = [(0.0, 0.45, 0.06, "stone")]
    zt = 3.72
    facade(mb, uv(30.0, 70.95), uv(35.82, 70.95), zt, None, wall_mat="brick_old", bands=bands,
           openings_extra=[(1.3, 2.7, 0.0, 2.3, 0, None, "metal_dark"), (4.3, 5.2, 0.0, 2.3, 0, None, "metal_dark")],
           gaps=[(1.2, 2.8), (4.2, 5.3)])
    facade(mb, uv(30.0, 67.38), uv(30.0, 70.95), zt, None, wall_mat="brick_old", bands=bands)
    facade(mb, uv(35.82, 70.95), uv(35.82, 67.38), zt, None, wall_mat="brick_old", bands=bands)
    mb.box("metal_dark", uv(31.99, 70.95), U2, V2, 0.02, 0.03, 0.0, 2.3)   # meeting stile of the pair
    mb.box("memb_gray", uv(28.0, 67.38), U2, V2, 11.5, 7.72, zt, zt + 0.28)  # roof / canopy deck
    for (p, ax, ay, la) in ((uv(28.0, 75.1), U2, V2, 11.5), (uv(28.0, 67.38), V2, U2, 7.72),
                            (uv(39.5, 67.38), V2, U2, 7.72)):  # white fascia on the free edges
        mb.box("memb_white", Vector(p) - Vector(ay) * 0.03, ax, ay, la, 0.06, zt - 0.06, zt + 0.34)
    for (u, v) in ((28.15, 74.95), (28.15, 71.2), (34.0, 74.95), (39.35, 74.95), (39.35, 71.2)):  # canopy posts
        mb.box("metal_dark", uv(u - 0.1, v - 0.1), U2, V2, 0.2, 0.2, 0.0, zt)
