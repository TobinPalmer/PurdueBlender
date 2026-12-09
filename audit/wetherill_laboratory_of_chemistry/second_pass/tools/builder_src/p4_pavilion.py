

# ----------------------------------------------------------------------------------------------
# Pavilion (front face x -14.287..14.284 at y -31.035, returns at x -14.287 / 14.284) and portico
# ----------------------------------------------------------------------------------------------

PIL_U = [-8.25, -4.95, -1.65, 1.65, 4.95, 8.25]
BAY_U = [-6.6, -3.3, 0.0, 3.3, 6.6]
PIL_W = 0.9
PIL_PROUD = 0.30
Z_BASECORN = (2.85, 3.05)
Z_ENT = (10.15, 10.5, 11.0, 11.35)       # architrave bottom, frieze bottom, cornice bottom, cornice top
ATTIC_WIN = (11.62, 13.37)
END_WIN_U = 12.4


def overhead_door(B, face, u0, u1, z0, z1, sb=0.2):
    d = B('WTHR2_Doors')
    face.box(d, u0, u1, -sb - 0.05, -sb, z0, z1, 'panel_grey')
    n = 6
    for k in range(1, n):
        z = z0 + (z1 - z0) * k / n
        face.box(d, u0 + 0.02, u1 - 0.02, -sb + 0.0, -sb + 0.012, z - 0.012, z + 0.012, 'frame')
    zg0 = z0 + (z1 - z0) * 4 / n + 0.06
    zg1 = z0 + (z1 - z0) * 5 / n - 0.06
    for k in range(4):
        a = u0 + 0.1 + (u1 - u0 - 0.2) * k / 4
        b = u0 + 0.1 + (u1 - u0 - 0.2) * (k + 1) / 4 - 0.06
        face.box(d, a, b, -sb + 0.0, -sb + 0.006, zg0, zg1, 'glass')
    face.box(d, u0 - 0.06, u1 + 0.06, -sb - 0.05, -sb + 0.04, z1, z1 + 0.08, 'frame')


PORTICO_LABELS = ('ANALYTICAL', 'INORGANIC', 'GENERAL', 'ORGANIC', 'PHYSICAL')


def relief_motif(acc, face, k, uc, zc, d):
    """Five sculpted limestone chemistry bas-relief plaques (front_pavilion_crop.jpg): fuller volumetric
    stone relief forms inside a recessed moulded frame above the inscribed discipline band."""
    m = 'lime_carved'
    # Moulded outer frame around the relief field
    fw = 0.62
    fh = 0.36
    face.box(acc, uc - fw, uc + fw, d, d + 0.025, zc - fh, zc - fh + 0.035, m)
    face.box(acc, uc - fw, uc + fw, d, d + 0.025, zc + fh - 0.035, zc + fh, m)
    face.box(acc, uc - fw, uc - fw + 0.035, d, d + 0.025, zc - fh, zc + fh, m)
    face.box(acc, uc + fw - 0.035, uc + fw, d, d + 0.025, zc - fh, zc + fh, m)
    # Recessed sculpted medallion/backing bed
    face.box(acc, uc - fw + 0.05, uc + fw - 0.05, d, d + 0.012, zc - fh + 0.05, zc + fh - 0.05, 'lime')

    def bm(u0, z0, u1, z1, w=0.045, dp=0.05):
        acc.beam(face.p(u0, d + dp * 0.5, z0), face.p(u1, d + dp * 0.5, z1), w, dp, m, up=face.n())

    if k == 0:      # ANALYTICAL: classical sculpted analytical balance on moulded plinth with hanging pans
        face.prism(acc, [(uc - 0.24, zc - 0.28), (uc + 0.24, zc - 0.28), (uc + 0.16, zc - 0.20),
                         (uc - 0.16, zc - 0.20)], d, d + 0.055, m)
        face.prism(acc, [(uc - 0.055, zc - 0.20), (uc + 0.055, zc - 0.20), (uc + 0.035, zc + 0.22),
                         (uc - 0.035, zc + 0.22)], d, d + 0.052, m)
        disc(acc, face, uc, zc + 0.21, 0.075, d, d + 0.06, m, 12)
        face.prism(acc, [(uc - 0.44, zc + 0.15), (uc + 0.44, zc + 0.15), (uc + 0.40, zc + 0.21),
                         (uc - 0.40, zc + 0.21)], d, d + 0.05, m)
        for s in (-1, 1):
            px = uc + s * 0.36
            bm(px, zc + 0.16, px - 0.13, zc - 0.08, 0.024, 0.038)
            bm(px, zc + 0.16, px + 0.13, zc - 0.08, 0.024, 0.038)
            bm(px, zc + 0.16, px, zc - 0.08, 0.022, 0.035)
            face.prism(acc, [(px - 0.16, zc - 0.07), (px + 0.16, zc - 0.07), (px + 0.11, zc - 0.15),
                             (px - 0.11, zc - 0.15)], d, d + 0.055, m)
    elif k == 1:    # INORGANIC: sculpted retort, Erlenmeyer flask, and curling stone vapour scrolls
        face.prism(acc, [(uc - 0.32, zc - 0.26), (uc + 0.14, zc - 0.26), (uc - 0.03, zc + 0.06),
                         (uc - 0.03, zc + 0.24), (uc - 0.15, zc + 0.24), (uc - 0.15, zc + 0.06)], d, d + 0.058, m)
        face.box(acc, uc - 0.18, uc, d, d + 0.062, zc + 0.22, zc + 0.26, m)
        disc(acc, face, uc + 0.26, zc - 0.10, 0.14, d, d + 0.055, m, 14)
        bm(uc + 0.26, zc + 0.02, uc + 0.02, zc + 0.18, 0.04, 0.045)
        for s in (-1, 1):
            disc(acc, face, uc - 0.09 + s * 0.14, zc + 0.28, 0.055, d, d + 0.042, m, 10)
    elif k == 2:    # GENERAL: sculpted classical urn/alembic flanked by laurel scrolls & periodic frieze
        disc(acc, face, uc, zc - 0.02, 0.22, d, d + 0.055, m, 16)
        face.prism(acc, [(uc - 0.26, zc - 0.28), (uc + 0.26, zc - 0.28), (uc + 0.16, zc - 0.18),
                         (uc - 0.16, zc - 0.18)], d, d + 0.055, m)
        for i in range(6):
            for j in range(2):
                u = uc - 0.46 + i * 0.185
                z = zc + 0.18 - j * 0.18
                if abs(u + 0.07 - uc) < 0.14:
                    continue
                face.box(acc, u, u + 0.13, d, d + 0.044, z - 0.13, z, m)
    elif k == 3:    # ORGANIC: sculpted hexagonal benzene ring & tetrahedral carbon relief with foliate scrolls
        hex_pts = [(uc + 0.24 * math.cos(math.pi / 6 + i * math.pi / 3),
                    zc + 0.02 + 0.24 * math.sin(math.pi / 6 + i * math.pi / 3)) for i in range(6)]
        for i in range(6):
            p0, p1 = hex_pts[i], hex_pts[(i + 1) % 6]
            bm(p0[0], p0[1], p1[0], p1[1], 0.05, 0.055)
            disc(acc, face, p0[0], p0[1], 0.052, d, d + 0.062, m, 10)
        disc(acc, face, uc, zc + 0.02, 0.11, d, d + 0.045, m, 12)
        for s in (-1, 1):
            disc(acc, face, uc + s * 0.42, zc - 0.08, 0.09, d, d + 0.048, m, 12)
            bm(uc + s * 0.22, zc - 0.04, uc + s * 0.38, zc - 0.08, 0.038, 0.045)
    else:           # PHYSICAL: sculpted classical scroll waves, phase curves & optical prism relief
        face.prism(acc, [(uc - 0.42, zc - 0.24), (uc - 0.10, zc - 0.24), (uc - 0.26, zc + 0.18)], d, d + 0.058, m)
        bm(uc - 0.44, zc - 0.26, uc + 0.44, zc - 0.26, 0.045, 0.05)
        pts = [(uc - 0.12 + 0.062 * i, zc - 0.16 + 0.34 * (1 - math.exp(-0.42 * i))) for i in range(10)]
        for i in range(9):
            bm(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 0.042, 0.052)
        for sx in (-0.34, 0.06, 0.34):
            disc(acc, face, uc + sx, zc + 0.14, 0.075, d, d + 0.048, m, 12)


def meander(acc, face, u0, u1, z0, z1, d, mat='lime_carved'):
    """Greek-key band between z0 and z1 (raised fret on a flush ground)."""
    h = z1 - z0
    p = h * 1.2
    n = max(1, int((u1 - u0) / p))
    p = (u1 - u0) / n
    w = h * 0.16
    face.box(acc, u0, u1, d, d + 0.02, z0, z0 + w, mat)
    face.box(acc, u0, u1, d, d + 0.02, z1 - w, z1, mat)
    for i in range(n):
        a = u0 + i * p
        face.box(acc, a, a + w, d, d + 0.02, z0, z1 - w * 2, mat)
        face.box(acc, a, a + p * 0.7, d, d + 0.02, z1 - w * 3, z1 - w * 2, mat)
        face.box(acc, a + p * 0.7 - w, a + p * 0.7, d, d + 0.02, z0 + w * 2, z1 - w * 2, mat)
        face.box(acc, a + p * 0.35, a + p * 0.7, d, d + 0.02, z0 + w * 2, z0 + w * 3, mat)


def face_pavilion(B):
    f = Face('y', -31.035, -1, 'S_P')
    fs = FaceSpec(f, -14.287, 14.284, wall_obj='WTHR2_Pavilion_Walls', trim_obj='WTHR2_Portico')
    tr = B('WTHR2_Portico')
    # flush materials: ashlar ground storey, limestone portico and end-bay frames, brick panels and fields
    fs.rect(-14.4, 14.4, ZB, Z_BASECORN[0], 'ashlar')
    for u in (-1.65, -4.95, 1.65, 4.95):           # recessed brick strips in the attic piers
        fs.rect(u - 0.13, u + 0.13, ATTIC_WIN[0], 13.95, 'brick')
    fs.rect(-8.7, 8.7, Z_BASECORN[0], CORN0, 'lime')
    for s in (-1, 1):
        a, b = sorted((s * 8.7, s * 10.3))
        fs.rect(a, b, Z_BASECORN[0], CORN0, 'brick')
        # end bay: rusticated inner pier, brick field, quoined corner, limestone attic
        p0, p1 = sorted((s * 10.3, s * 11.05))
        rustic(fs, p0, p1, Z_BASECORN[1], BB[0])
        fs.rect(min(s * 10.3, s * 14.287), max(s * 10.3, s * 14.287), BB[1], CORN0, 'lime')
        corner_quoins(fs, s * 14.287, -s, Z_BASECORN[1], BB[0], 0.9, 0.5)
        uc = s * END_WIN_U
        a, b = uc - 0.75, uc + 0.75
        fs.op(a, b, ROW_C[0], ROW_C[1], 'w66', 'lime')
        fs.op(a, b, ROW_B[0], ROW_B[1], 'w66', 'lime')
        fs.op(a, b, ROW_A[0], ROW_A[1], 'w66', 'lime', ac=(s > 0))
        for (z0, z1) in (ROW_C, ROW_B):
            fs.box(a - 0.08, b + 0.08, 0.0, 0.08, z0 - 0.10, z0, 'lime')
            fs.box(a - 0.03, b + 0.03, 0.0, 0.012, z1, z1 + 0.23, 'brick')
        pz0, pz1 = ROW_C[1] + 0.32, ROW_B[0] - 0.30
        fs.rect(a - 0.08, b + 0.08, pz0, pz1, 'lime')
        fs.box(a - 0.08, b + 0.08, 0.0, 0.035, pz0, pz1, 'lime')
        fs.text('BOYLE' if s < 0 else 'BERZELIUS', uc, (pz0 + pz1) / 2, 0.035, 0.17, 'serif', 'incised', 1.05)
        fs.box(a - 0.10, b + 0.10, 0.0, 0.08, ROW_A[0] - 0.10, ROW_A[0], 'lime')
        # raised panels either side of the row-A window
        for (q0, q1) in (sorted((s * 10.45, a if s > 0 else b)), sorted((b if s > 0 else a, s * 14.13))):
            if q1 - q0 > 0.5:
                fs.box(q0 + 0.12, q1 - 0.12, 0.0, 0.03, ROW_A[0] + 0.05, ROW_A[1] - 0.05, 'lime')
        # ground storey of the end bays
        if s < 0:
            fs.op(uc - 0.55, uc + 0.55, 0.9, 2.3, 'multi', 'ashlar', nc=2, nr=2)
        else:
            fs.op(uc - 1.0, uc + 1.0, -0.60, 2.40, 'open', 'ashlar')
            overhead_door(B, f, uc - 1.0, uc + 1.0, -0.60, 2.40)
    # portico: doors, grilles, windows, relief panels, attic windows
    for k, u in enumerate(BAY_U):
        a, b = u - 0.75, u + 0.75
        fs.op(a, b, ROW_C[0], ROW_C[1], 'w66', 'lime')
        fs.op(a, b, ROW_B[0], ROW_B[1], 'w66', 'lime', ac=(k == 3))
        fs.op(u - 0.62, u + 0.62, ATTIC_WIN[0], ATTIC_WIN[1], 'w66', 'lime', ac=(k in (1, 2, 4)))
        fs.box(a - 0.06, b + 0.06, 0.0, 0.07, ROW_C[0] - 0.08, ROW_C[0], 'lime')
        fs.box(u - 0.68, u + 0.68, 0.0, 0.06, ATTIC_WIN[0] - 0.08, ATTIC_WIN[0], 'lime')
        # relief panel between C and B: meander band, sculpted motif plaque, inscribed label band
        pz0, pz1 = ROW_C[1] + 0.12, ROW_B[0] - 0.12
        fs.box(a, b, 0.0, 0.02, pz0, pz1, 'lime')
        meander(tr, f, a + 0.06, b - 0.06, pz1 - 0.24, pz1 - 0.04, 0.02)
        relief_motif(tr, f, k, u, (pz0 + pz1) / 2 + 0.02, 0.02)
        f.box(tr, a + 0.10, b - 0.10, 0.02, 0.042, pz0 + 0.04, pz0 + 0.22, 'lime_carved')
        fs.text(PORTICO_LABELS[k], u, pz0 + 0.13, 0.042, 0.115, 'serif', 'incised', 1.08)
        if u in (-3.3, 0.0, 3.3):
            fs.op(u - 0.85, u + 0.85, 0.80, 2.65, 'door', 'lime', leaves=2, transom=0.45, sb=0.42, glass_frac=0.0)
            # splayed surround, cap and shell crest
            fs.box(u - 1.05, u - 0.85, 0.0, 0.07, 0.80, 2.65, 'lime')
            fs.box(u + 0.85, u + 1.05, 0.0, 0.07, 0.80, 2.65, 'lime')
            fs.box(u - 1.12, u + 1.12, 0.0, 0.12, 2.65, 2.80, 'lime')
            shell(tr, f, u, 2.80, 0.32, 0.0, 0.10)
        else:
            fs.op(u - 0.65, u + 0.65, 1.0, 2.4, 'grille', 'lime')
    # bronze plaque between the west and the centre door
    f.box(tr, -1.95, -1.35, 0.0, 0.03, 1.35, 2.15, 'bronze')
    # pilasters: pedestal, base, shaft, Ionic capital
    for u in PIL_U:
        f.box(tr, u - PIL_W / 2 - 0.10, u + PIL_W / 2 + 0.10, 0.0, PIL_PROUD + 0.10, Z_BASECORN[1], 3.30, 'lime')
        f.box(tr, u - PIL_W / 2 - 0.05, u + PIL_W / 2 + 0.05, 0.0, PIL_PROUD + 0.05, 3.30, 3.55, 'lime')
        f.box(tr, u - PIL_W / 2, u + PIL_W / 2, 0.0, PIL_PROUD, 3.55, 9.70, 'lime')
        ionic_capital(tr, f, u, PIL_W, 9.70, 0.45, 0.0, PIL_PROUD)
        if abs(u) < 8:
            shell(tr, f, u, Z_ENT[3], 0.26, 0.0, 0.08)
    # entablature over the portico (architrave, inscribed frieze, cornice)
    f.box(tr, -8.85, 8.85, 0.0, 0.36, Z_ENT[0], Z_ENT[1], 'lime')
    f.box(tr, -8.85, 8.85, 0.0, 0.33, Z_ENT[1], Z_ENT[2], 'lime')
    f.box(tr, -8.95, 8.95, 0.0, 0.45, Z_ENT[2], Z_ENT[2] + 0.12, 'lime')
    f.box(tr, -9.05, 9.05, 0.0, 0.58, Z_ENT[2] + 0.12, Z_ENT[3], 'lime')
    fs.text('WETHERILL  CHEMISTRY  LABORATORY', 0.0, (Z_ENT[1] + Z_ENT[2]) / 2, 0.33, 0.40, 'serif', 'incised', 1.2)
    build_face(B, fs)
    # returns (2.775 m deep): quoins wrap the front corner, brick field, limestone pier at the wing junction
    for s in (-1, 1):
        f = Face('x', s * 14.287 if s < 0 else 14.284, s, 'S_PR%d' % s)
        fs = FaceSpec(f, -31.035, -28.26, wall_obj='WTHR2_Pavilion_Walls', trim_obj='WTHR2_Portico')
        fs.rect(-31.2, -28.0, ZB, Z_BASECORN[0], 'ashlar')
        corner_quoins(fs, -31.035, 1, Z_BASECORN[1], BB[0], 0.5, 0.9)
        fs.rect(-29.2, -28.26, Z_BASECORN[1], BB[0], 'lime')
        fs.rect(-31.035, -28.26, BB[1], CORN0, 'lime')
        fs.box(-28.95, -28.45, 0.0, 0.03, BB[1] + 0.2, CORN0 - 0.2, 'lime')
        build_face(B, fs)


def pavilion_mouldings(B):
    acc = B('WTHR2_Belts')
    P = RING
    pp = ext_path([P[1], P[2], P[3], P[4]], 0.02, 0.02)
    sweep(acc, pp, [(0.0, Z_BASECORN[0]), (0.08, Z_BASECORN[0]), (0.08, Z_BASECORN[0] + 0.06), (0.18, 2.97),
                    (0.26, 3.0), (0.26, Z_BASECORN[1]), (0.0, Z_BASECORN[1])], 'lime', False, True)
    sweep(acc, pp, [(0.0, BB[0]), (0.05, BB[0]), (0.05, 11.0), (0.12, 11.06), (0.22, 11.2), (0.22, 11.35),
                    (0.0, 11.35)], 'lime', False, True)
    sweep(acc, pp, [(0.0, ZB), (0.10, ZB), (0.10, -0.25), (0.0, -0.18)], 'ashlar', False, True)


def entrance(B):
    """Entrance stairs (x +-5.9, 9 risers to the +0.80 landing), landing, retaining wall, cheeks, lamps, rails."""
    st = B('WTHR2_Entrance_Stairs')
    st.box(-7.2, -38.0, -0.62, 7.2, -37.0, -0.60, 'concrete')
    rise = 1.40 / 9
    for k in range(9):
        y0 = -37.0 + 0.4 * k
        st.box(-5.9, y0, -0.62, 5.9, -33.4, -0.60 + rise * (k + 1), 'lime')
    st.box(-8.7, -33.4, -0.62, 8.7, -31.035, 0.80, 'lime')
    for s in (-1, 1):
        a, b = sorted((s * 5.9, s * 8.7))
        st.box(a, -33.55, -0.62, b, -33.4, 1.05, 'lime')          # retaining wall + low parapet
        st.box(a, -33.6, 1.05, b, -33.35, 1.13, 'lime')
        c0, c1 = sorted((s * 5.9, s * 6.45))
        st.poly([(c0, -37.35, -0.62), (c1, -37.35, -0.62), (c1, -33.4, -0.62), (c0, -33.4, -0.62)], 'lime', (0, 0, -1))
        Acc_cheek = [(-37.35, -0.62), (-37.35, 0.05), (-36.7, 0.05), (-33.4, 1.20), (-33.4, -0.62)]
        side = Face('x', c0, -1)
        side.prism(st, Acc_cheek, 0.0, -(c1 - c0), 'lime')
        # monumental fluted lamp post with octagonal bronze lantern cage at stair foot (front_pavilion_crop)
        lx, ly = s * 6.18, -37.05
        st.box(lx - 0.36, ly - 0.36, 0.05, lx + 0.36, ly + 0.36, 0.42, 'lime')
        st.box(lx - 0.32, ly - 0.32, 0.42, lx + 0.32, ly + 0.32, 0.48, 'lime')
        lp = B('WTHR2_Lamp_Posts')
        lp.cyl(lx, ly, 0.48, 0.68, 0.19, 'lamp_green', 16, True, 0.15)
        lp.cyl(lx, ly, 0.68, 0.92, 0.15, 'lamp_green', 16, True, 0.105)
        lp.cyl(lx, ly, 0.92, 3.22, 0.09, 'lamp_green', 16, True, 0.072)
        lp.cyl(lx, ly, 3.22, 3.34, 0.15, 'lamp_green', 12, True, 0.18)
        lp.cyl(lx, ly, 3.34, 3.96, 0.17, 'lamp_glass', 8, True, 0.21)
        # 8-ribbed octagonal bronze lantern cage around the glass diffuser
        for rk in range(8):
            ang = 2.0 * math.pi * rk / 8.0
            ca, sa = math.cos(ang), math.sin(ang)
            lp.beam((lx + 0.185 * ca, ly + 0.185 * sa, 3.34),
                    (lx + 0.225 * ca, ly + 0.225 * sa, 3.96), 0.02, 0.02, 'lamp_green')
        lp.cyl(lx, ly, 3.94, 4.00, 0.24, 'lamp_green', 8, True, 0.26)
        lp.cyl(lx, ly, 4.00, 4.18, 0.25, 'lamp_green', 8, True, 0.07)
        lp.sphere(lx, ly, 4.22, 0.06, 'lamp_green', 8, 4)
    # double-bar white tubular handrails (top rail + intermediate lower rail) in front of every pier & cheek wall
    # matching front_full_1600 / front_pavilion_crop / oep_wthr_southwest_view
    hr = B('WTHR2_Handrails')
    for x in (-5.75, -4.95, -1.65, 1.65, 4.95, 5.75):
        ya, yb = -37.3, -33.2
        for dz, rad in ((0.92, 0.044), (0.50, 0.032)):
            za = -0.60 + dz
            zb = 0.80 + dz
            hr.beam((x, ya - 0.30, za), (x, ya, za), rad, rad, 'rail_white')
            hr.beam((x, ya, za), (x, yb, zb), rad, rad, 'rail_white')
            hr.beam((x, yb, zb), (x, yb + 0.65, zb), rad, rad, 'rail_white')
        # return loop at bottom & top of each handrail
        hr.cyl(x, ya - 0.30, -0.60 + 0.50, -0.60 + 0.92, 0.02, 'rail_white', 8)
        hr.cyl(x, yb + 0.65, 0.80, 0.80 + 0.92, 0.022, 'rail_white', 8)
        for t in (0.0, 0.25, 0.50, 0.75, 1.0):
            y = ya + (yb - ya) * t
            ztop = (-0.60 + 0.92) + (1.40) * t
            k = min(8, max(0, int((y + 37.0) / 0.4)))
            zbase = -0.60 if y < -37.0 else min(0.80, -0.60 + rise * (k + 1))
            hr.cyl(x, y, zbase, ztop, 0.022, 'rail_white', 8)


def build_pavilion(B):
    face_pavilion(B)
    pavilion_mouldings(B)
    entrance(B)
