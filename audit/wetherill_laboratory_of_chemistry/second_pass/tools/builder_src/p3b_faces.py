

# ----------------------------------------------------------------------------------------------
# Small carved pieces shared by the west face and the portico
# ----------------------------------------------------------------------------------------------

def disc(acc, face, cu, cz, r, d0, d1, mat, n=14):
    pts = [(cu + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    face.prism(acc, pts, d0, d1, mat)


def ionic_capital(acc, face, uc, w, z0, h, d0, proud):
    """Simplified Ionic capital: echinus with egg-and-dart, volute cushion, two spiral volutes, abacus."""
    d1 = d0 + proud
    face.box(acc, uc - w / 2 - 0.10, uc + w / 2 + 0.10, d0, d1 + 0.07, z0 + h - 0.08, z0 + h, 'lime_carved')
    face.box(acc, uc - w / 2 - 0.06, uc + w / 2 + 0.06, d0, d1 + 0.035, z0 + h * 0.42, z0 + h - 0.08,
             'lime_carved')
    face.box(acc, uc - w / 2 + 0.03, uc + w / 2 - 0.03, d0, d1 + 0.05, z0, z0 + h * 0.42, 'lime_carved')
    ne = max(3, int(w / 0.14))
    for k in range(ne):
        u = uc - w / 2 + 0.06 + (w - 0.12) * (k + 0.5) / ne
        disc(acc, face, u, z0 + h * 0.21, 0.045, d1 + 0.05, d1 + 0.075, 'lime_carved', 8)
    r = h * 0.36
    for s in (-1, 1):
        cu = uc + s * (w / 2 - r * 0.15)
        cz = z0 + h * 0.46
        disc(acc, face, cu, cz, r, d1, d1 + 0.07, 'lime_carved', 16)
        disc(acc, face, cu, cz, r * 0.62, d1 + 0.07, d1 + 0.095, 'lime_carved', 14)
        disc(acc, face, cu, cz, r * 0.24, d1 + 0.095, d1 + 0.12, 'lime_carved', 10)
    face.box(acc, uc - w / 2 - 0.02, uc + w / 2 + 0.02, d0, d1 + 0.04, z0 - 0.07, z0, 'lime_carved')


def shell(acc, face, uc, zb, r, d0, d1, mat='lime_carved', n=9):
    """Scallop shell / fan (half disc with ribs) standing on z = zb."""
    pts = [(uc, zb)]
    for k in range(n * 2 + 1):
        a = math.pi * k / (n * 2)
        pts.append((uc + r * math.cos(a), zb + r * math.sin(a)))
    face.prism(acc, pts, d0, d1, mat)
    for k in range(1, n):
        a = math.pi * k / n
        u1, z1 = uc + r * 0.95 * math.cos(a), zb + r * 0.95 * math.sin(a)
        acc.beam(face.p(uc, d1 + 0.01, zb + 0.02), face.p(u1, d1 + 0.01, z1), 0.025, 0.03, mat, up=face.n())


def rustic(fs, u0, u1, z0, z1, course=0.46, proud=0.025):
    """Rusticated limestone pier: flush limestone plus proud blocks with sunk joints."""
    fs.rect(u0, u1, z0, z1, 'lime')
    quoins(fs, u0, 1, z0, z1, long=u1 - u0, short=u1 - u0, course=course, proud=proud)


def corner_quoins(fs, u_corner, direction, z0, z1, long=0.9, short=0.5):
    w = min(long, short)
    if direction > 0:
        fs.rect(u_corner, u_corner + w, z0, z1, 'lime')
    else:
        fs.rect(u_corner - w, u_corner, z0, z1, 'lime')
    quoins(fs, u_corner, direction, z0, z1, long, short, 0.46, 0.025)


# ----------------------------------------------------------------------------------------------
# Face schedules: wings, west, north, east, connector stub
# ----------------------------------------------------------------------------------------------

S_W_COLS = [-34.99, -31.82, -28.65, -25.48, -22.31, -19.14, -15.97]
S_E_COLS = [16.81, 19.98, 23.15, 26.32, 29.49, 32.66, 35.83]
# Spandrel names (research RR3, south_west_wing_5_names_proof.jpg + purdue_front.jpg; Ludomir 2022 GIBBS/FARADAY).
# The SW wing keeps 7 columns: oep_wthr_southwest_view.jpg shows 7 columns between the SW corner and the pavilion;
# purdue_front.jpg (camera SE of the pavilion) sees only the 5 western ones because the projecting pavilion hides
# the two nearest it. Their names are not legible in any source, so those two panels stay blank.
S_W_NAMES = {-34.99: 'WILLSTATTER', -31.82: "VAN'T HOFF", -28.65: 'LEWIS', -25.48: 'LAVOISIER', -22.31: 'GOMBERG'}
S_E_NAMES = {16.81: 'BUNSEN', 19.98: 'CURIE', 23.15: 'DALTON', 26.32: 'FARADAY', 29.49: 'GIBBS', 32.66: 'PASTEUR',
             35.83: 'RAMSAY'}
AC_SOUTH = {(-28.65, 'A'), (-19.14, 'B'), (26.32, 'A'), (32.66, 'C')}


def face_south_wings(B):
    f = Face('y', -28.26, -1, 'S_W')
    fs = FaceSpec(f, -38.457, -13.837)
    # SW corner: brick corner pier, rusticated limestone pier, brick, then the window columns
    rustic(fs, -37.457, -36.607, DB[2], BB[0])
    fs.rect(-37.457, -36.607, BB[1], CORN0, 'lime')
    for c in S_W_COLS:
        ac = tuple(r for (cc, r) in AC_SOUTH if cc == c)
        wing_column(fs, c, 1.6, S_W_NAMES.get(c), ac, 'panel_dark', ROW_D_SW)
    build_face(B, fs)
    f = Face('y', -28.26, -1, 'S_E')
    fs = FaceSpec(f, 13.834, 38.473)
    corner_quoins(fs, 38.473, -1, DB[2], BB[0])
    fs.rect(38.473 - 0.5, 38.473, BB[1], CORN0, 'lime')
    for c in S_E_COLS:
        ac = tuple(r for (cc, r) in AC_SOUTH if cc == c)
        wing_column(fs, c, 1.6, S_E_NAMES.get(c), ac, 'panel_dark', ROW_D_SW)
    build_face(B, fs)


# West face (r02). Openings from the wthr_floorplan_1.jpg west-wall profile (my wall_runs.py read, 14.35 px/m;
# deviations.md A11); treatment from pbuildings:1170 (earchives_pbuildings_1170_west_14cols.jpg),
# oep_wthr_southwest_view.jpg and sergeev_1999_june_nw_west.jpg. North to south: plain brick NW corner pier
# (no quoins in the 1999 photo), 14 punched 6/6 window columns in brick at 2.771 m (the 7th from the south,
# y 7.64, has the 1S05 double door at grade), a plain rusticated limestone pier, 4 bays between Ionic
# pilasters at 3.1 m (1S06 door under the 3rd), the SW corner bay, the rusticated pier and the brick corner.
W_BRICK = [round(-8.99 + 2.771 * k, 3) for k in range(14)]
W_DOOR_K = 6
W_PIL_BAYS = [-12.65, -15.75, -18.85, -21.95, -25.3]      # the last one is the SW corner bay
W_PIL_U = [-14.2, -17.3, -20.4, -23.625]                  # Ionic pilaster centres
W_PIER_N = (-11.5, -10.4)                                 # plain rusticated pier, north end of the pilasters
W_PIER_SW = (-27.5, -26.3)                                # rusticated pier beside the brick SW corner
W_1S06 = -18.85
W_WIN = 1.35
W_DOOR_HW = 0.76                                          # half opening: two ~0.77 m leaf arcs on the plan


def surface_vent(fs, c, zc, d, w=0.76, h=0.28):
    """Small dark louvered vent laid on a wall or band face (no hole through the wall)."""
    fs.box(c - w / 2, c + w / 2, d + 0.002, d + 0.012, zc - h / 2, zc + h / 2, 'dock_dark')
    for k in range(3):
        zz = zc - h / 2 + h * (k + 1) / 4.0
        fs.box(c - w / 2 + 0.03, c + w / 2 - 0.03, d + 0.012, d + 0.022, zz - 0.012, zz + 0.012, 'louver')


def brick_vents(fs, c):
    """pbuildings:1170 and sergeev_1999_june_nw_west.jpg (research README.md:206): a dark vent in the C-B
    spandrel under every row B window and one in the B belt under every row A window."""
    surface_vent(fs, c, 6.62, 0.0, 0.80, 0.30)
    surface_vent(fs, c, 10.50, 0.04, 0.72, 0.28)


def west_door(B, fs, c):
    """Stair grade exits 1S05 / 1S06: double-leaf outswing doors on wthr_floorplan_1.jpg; limestone surround and
    one central overdoor lantern in pbuildings:1170; grey leaves (1S06 reads grey behind the trees in
    oep_wthr_southwest_view.jpg). Head and cornice stay under the D belt; the plinth is broken here."""
    hw = W_DOOR_HW
    z0, z1 = FFL[1], FFL[1] + 2.30
    fs.op(c - hw, c + hw, z0, z1, 'door', 'lime', leaves=2, transom=0.0, mat='panel_grey')
    fs.rect(c - hw - 0.26, c + hw + 0.26, ZB, DB[0], 'lime')
    fs.box(c - hw - 0.26, c - hw, 0.0, 0.11, z0, z1 + 0.24, 'lime')            # jambs
    fs.box(c + hw, c + hw + 0.26, 0.0, 0.11, z0, z1 + 0.24, 'lime')
    fs.box(c - hw - 0.26, c - hw - 0.19, 0.11, 0.145, z0, z1 + 0.24, 'lime_carved')   # moulded outer architrave
    fs.box(c + hw + 0.19, c + hw + 0.26, 0.11, 0.145, z0, z1 + 0.24, 'lime_carved')
    fs.box(c - hw, c + hw, 0.0, 0.11, z1, z1 + 0.24, 'lime')                    # head
    fs.box(c - hw - 0.26, c + hw + 0.26, 0.11, 0.145, z1 + 0.18, z1 + 0.24, 'lime_carved')
    # console brackets supporting the flat cornice hood
    for sg in (-1, 1):
        bu = c + sg * (hw + 0.15)
        fs.box(bu - 0.07, bu + 0.07, 0.11, 0.25, z1 + 0.02, z1 + 0.24, 'lime_carved')
    fs.box(c - hw - 0.36, c + hw + 0.36, 0.0, 0.26, z1 + 0.24, z1 + 0.36, 'lime')   # cornice
    fs.box(c - hw - 0.40, c + hw + 0.40, 0.0, 0.30, z1 + 0.36, z1 + 0.42, 'lime')   # cornice cap
    fs.box(c - hw - 0.30, c + hw + 0.30, 0.0, 0.60, ZB, z0 + 0.02, 'lime')         # sill / landing
    f = fs.face
    lp = B('WTHR2_Lamp_Posts')
    za = 2.60                                       # bracket arm from the D-belt fascia
    lp.beam(f.p(c, 0.0, za), f.p(c, 0.42, za), 0.05, 0.05, 'lamp_green')
    lp.beam(f.p(c, 0.0, za - 0.22), f.p(c, 0.30, za), 0.03, 0.03, 'lamp_green')
    q = f.p(c, 0.40, 0.0)
    zb = za - 0.10
    lp.cyl(q[0], q[1], zb, za, 0.015, 'lamp_green', 6, True)
    lp.cyl(q[0], q[1], zb - 0.10, zb, 0.14, 'lamp_green', 8, True, 0.05)
    lp.cyl(q[0], q[1], zb - 0.50, zb - 0.10, 0.095, 'lamp_glass', 8, True, 0.115)
    for k in range(4):
        ang = math.pi * k / 2.0 + math.pi / 4.0
        dx, dy = math.cos(ang), math.sin(ang)
        lp.beam((q[0] + 0.105 * dx, q[1] + 0.105 * dy, zb - 0.50),
                (q[0] + 0.125 * dx, q[1] + 0.125 * dy, zb - 0.10), 0.014, 0.014, 'lamp_green')
    lp.cyl(q[0], q[1], zb - 0.58, zb - 0.50, 0.05, 'lamp_green', 8, True, 0.105)
    lp.sphere(q[0], q[1], zb - 0.61, 0.03, 'lamp_green', 6, 3)


def west_brick_column(fs, c, door=False, rowd='w66'):
    """pbuildings:1170: 6/6 windows punched in brick with limestone sills (rows C, B), row A in a limestone
    surround above the B belt, vents. Row D (RESEARCH ANSWER 13b: sv_northwest_2017, WTHR.png, plan 1): dark-framed
    6/6 windows, except flat grey panels in the two northernmost columns (room 152, solid wall on plan 1)."""
    a, b = c - W_WIN / 2, c + W_WIN / 2
    brick_column(fs, c, W_WIN, rows=('C', 'B'))
    fs.rect(a - 0.10, b + 0.10, ROW_A[0] - 0.10, ROW_A[1] + 0.10, 'lime')
    fs.op(a, b, ROW_A[0], ROW_A[1], 'w66', 'lime')
    fs.box(a - 0.14, b + 0.14, 0.0, 0.07, ROW_A[0] - 0.10, ROW_A[0], 'lime')
    brick_vents(fs, c)
    if door:
        return
    if rowd == 'w66':
        fs.op(a, b, ROW_D_SW[0], ROW_D_SW[1], 'w66', 'brick')
        fs.box(a - 0.08, b + 0.08, 0.0, 0.08, ROW_D_SW[0] - 0.10, ROW_D_SW[0], 'lime')
    else:
        fs.op(a + 0.05, b - 0.05, ROW_D_SW[0], ROW_D_SW[1], 'panel', 'brick', mat=rowd)


def west_pil_bay(fs, u, door=False, rowd='panel_dark', d_rows=ROW_D_SW, ac_rows=()):
    """Pilastered bay: limestone surround from the D belt to the B belt, recessed spandrel panel, row A unit.
    rowd: 'multi' = multipane row D window, otherwise a recessed panel of that material (west and east faces)."""
    a, b = u - W_WIN / 2, u + W_WIN / 2
    fs.rect(a - 0.12, b + 0.12, DB[2], BB[0], 'lime')
    fs.op(a, b, ROW_C[0], ROW_C[1], 'w66', 'lime', ac=('C' in ac_rows))
    fs.op(a, b, ROW_B[0], ROW_B[1], 'w66', 'lime', ac=('B' in ac_rows))
    pz0, pz1 = ROW_C[1] + 0.14, ROW_B[0] - 0.16
    fs.box(a - 0.12, b + 0.12, 0.0, 0.03, ROW_C[1], pz0, 'lime')
    fs.box(a - 0.12, b + 0.12, 0.0, 0.03, pz1, ROW_B[0], 'lime')
    fs.box(a - 0.12, a + 0.02, 0.0, 0.03, pz0, pz1, 'lime')
    fs.box(b - 0.02, b + 0.12, 0.0, 0.03, pz0, pz1, 'lime')
    fs.box(a - 0.17, b + 0.17, 0.0, 0.07, DB[2], ROW_C[0], 'lime')
    fs.rect(a - 0.12, b + 0.12, ROW_A[0] - 0.12, ROW_A[1] + 0.12, 'lime')
    fs.op(a, b, ROW_A[0], ROW_A[1], 'w66', 'lime')
    fs.box(a - 0.16, b + 0.16, 0.0, 0.07, ROW_A[0] - 0.12, ROW_A[0], 'lime')
    if door:
        return
    if rowd == 'multi':
        fs.op(a + 0.1, b - 0.1, d_rows[0], d_rows[1], 'multi', 'brick', nc=3, nr=2)
    else:
        fs.op(a + 0.05, b - 0.05, d_rows[0], d_rows[1], 'panel', 'brick', mat=rowd)


def ionic_pilasters(B, fs, us, pedestal=False):
    """Giant Ionic pilasters from the D belt to the cornice (pbuildings:1170 west, :1411 east). On the east
    face they stand on plain limestone pedestals below the D belt (pbuildings:1411, e1411 crop)."""
    f = fs.face
    tr = B('WTHR2_Limestone_Trim')
    pw = 0.95
    for u in us:
        fs.rect(u - pw / 2, u + pw / 2, DB[2], CORN0, 'lime')
        fs.box(u - pw / 2, u + pw / 2, 0.0, 0.10, DB[2] + 0.30, 9.45, 'lime')
        fs.box(u - pw / 2 - 0.06, u + pw / 2 + 0.06, 0.0, 0.16, DB[2], DB[2] + 0.30, 'lime')
        ionic_capital(tr, f, u, pw, 9.45, 0.55, 0.0, 0.10)
        fs.box(u - pw / 2, u + pw / 2, 0.0, 0.04, BB[1], CORN0 - 0.02, 'lime')
        if pedestal:
            fs.rect(u - 0.50, u + 0.50, ZB, DB[0], 'lime')
            fs.box(u - 0.50, u + 0.50, 0.0, 0.05, -0.30, DB[0], 'lime')


def face_west(B):
    f = Face('x', -38.457, -1, 'W')
    fs = FaceSpec(f, -28.26, 30.865)
    for (u0, u1) in (W_PIER_SW, W_PIER_N):
        rustic(fs, u0, u1, DB[2], BB[0])
        fs.rect(u0, u1, BB[1], CORN0, 'lime')
    ionic_pilasters(B, fs, W_PIL_U)
    for u in W_PIL_BAYS:
        west_pil_bay(fs, u, door=abs(u - W_1S06) < 0.01)
    for k, c in enumerate(W_BRICK):
        west_brick_column(fs, c, door=(k == W_DOOR_K), rowd=('panel_grey' if k >= 12 else 'w66'))
    for c in (W_BRICK[W_DOOR_K], W_1S06):
        west_door(B, fs, c)
    build_face(B, fs)


# North recess columns are numbered as in the street view looking south (README schedule): col 0 is the
# EAST end (image left, beside the drive-under opening), col 10 the west end (tall door).
REC_COLS = [14.85 - 3.0 * k for k in range(11)]
DOCK_X = (10.45, 16.25)                    # drive-under opening (cols 0-1), east end of the recess
N_NW_COLS = [-27.98 + 3.2 * (k - 2.5) for k in range(6)]
N_NE_COLS = [28.10 + 3.2 * (k - 2.5) for k in range(6)]


def brick_column(fs, c, W, rows=('C', 'B', 'A'), louvers=(), ac=(), sill=True, head=True):
    """North-type window column: 6/6 windows in brick, limestone sills, plain soldier heads."""
    a, b = c - W / 2, c + W / 2
    for r, (z0, z1) in (('C', ROW_C), ('B', ROW_B), ('A', ROW_A)):
        if r not in rows:
            continue
        if r in louvers:
            fs.op(a, b, z0, z1, 'louver', 'brick')
        else:
            fs.op(a, b, z0, z1, 'w66', 'brick', ac=(r in ac))
        if sill:
            fs.box(a - 0.08, b + 0.08, 0.0, 0.08, z0 - 0.10, z0, 'lime')
        if head:
            fs.box(a - 0.04, b + 0.04, 0.0, 0.012, z1, z1 + 0.23, 'brick')


def face_north(B):
    # NW block
    f = Face('y', 30.865, 1, 'N_NW')
    fs = FaceSpec(f, -38.457, -17.464)
    for c in N_NW_COLS:
        brick_column(fs, c, 1.6, ac=(('B',) if abs(c + 26.38) < 0.1 else ()))
        fs.op(c - 0.7, c + 0.7, ROW_D_NE[0], ROW_D_NE[1], 'panel', 'brick')
        brick_vents(fs, c)
    build_face(B, fs)
    # NE block (assumed mirror)
    f = Face('y', 30.865, 1, 'N_NE')
    fs = FaceSpec(f, 17.547, 38.65)
    for c in N_NE_COLS:
        brick_column(fs, c, 1.6, ac=(('C',) if abs(c - 29.7) < 0.1 else ()))
        fs.op(c - 0.7, c + 0.7, ROW_D_NE[0], ROW_D_NE[1], 'panel', 'brick')
    build_face(B, fs)
    # recess north wall (between two reflex corners: extended by TW at both ends)
    f = Face('y', 28.47, 1, 'N_R')
    fs = FaceSpec(f, -17.914, 17.997)
    for k, c in enumerate(REC_COLS):
        lv = ()
        if k == 10:
            lv = ('B',)
        if k == 9:
            lv = ('C',)
        brick_column(fs, c, 1.45, louvers=lv, ac=(('A',) if k in (3, 7) else ()))
    # ground row: drive-under dock (cols 0-1), windows with AC (cols 2, 4), panels (3, 5-9), tall door (10)
    fs.op(DOCK_X[0], DOCK_X[1], -0.60, 2.90, 'open', 'brick')
    fs.box(DOCK_X[0] - 0.2, DOCK_X[1] + 0.2, 0.0, 0.06, 2.90, 3.12, 'lime')
    for k in (2, 4):
        c = REC_COLS[k]
        fs.op(c - 0.7, c + 0.7, ROW_D_NE[0], ROW_D_NE[1], 'w66', 'brick', ac=True, lites=(2, 2))
        fs.box(c - 0.78, c + 0.78, 0.0, 0.08, ROW_D_NE[0] - 0.10, ROW_D_NE[0], 'lime')
    for k in (3, 5, 6, 7, 8, 9):
        c = REC_COLS[k]
        fs.op(c - 0.7, c + 0.7, ROW_D_NE[0], ROW_D_NE[1], 'panel', 'brick')
    # small louvered brick vents in the spandrels (north service street view): under row C at cols 2-3,
    # under row B at cols 0-3, under row A at col 3 (cols 0-2 of the top band are hidden in the photo)
    for (zc, ks) in ((2.55, (2, 3)), (6.6, (0, 1, 2, 3)), (10.9, (3,))):
        for k in ks:
            c = REC_COLS[k]
            fs.op(c - 0.4, c + 0.4, zc - 0.15, zc + 0.15, 'louver', 'brick')
    c = REC_COLS[10]
    fs.op(c - 0.6, c + 0.6, -0.50, 2.35, 'door', 'brick', leaves=1, transom=0.5, mat='panel_grey')
    build_face(B, fs)
    # recess side walls (plain brick)
    f = Face('x', 17.547, -1, 'N_RE')
    build_face(B, FaceSpec(f, 28.47, 30.865))
    f = Face('x', -17.464, 1, 'N_RW')
    build_face(B, FaceSpec(f, 28.47, 30.865))
    # loading dock: dark bay behind the drive-under opening (ceiling = underside of the 2nd-floor slab,
    # 2.25; a dark closure fills the band between the slab and the 2.90 lintel), bollards in front
    xa, xb = DOCK_X
    d = B('WTHR2_Loading_Dock')
    slab_cells(d, [(xa, 24.4), (xb, 24.4), (xb, 28.02), (xa, 28.02)], [], -0.62, -0.60,
               'concrete', None, None)
    d.box(xa, 24.3, -0.6, 17.92, 24.4, 2.25, 'dock_dark')                  # back wall
    d.box(xa, 24.25, -0.6, 17.92, 24.3, 2.25, 'plaster')                   # room side of the back wall
    d.box(xa - 0.1, 24.4, -0.6, xa, 28.02, 2.25, 'dock_dark')
    d.box(xb, 24.4, -0.6, xb + 0.1, 28.02, 2.25, 'dock_dark')
    d.box(xa, 24.4, 2.15, xb, 28.02, 2.25, 'dock_dark')                     # soffit under the slab
    d.box(xa, 27.99, 2.25, xb, 28.02, 2.90, 'dock_dark')                    # closure up to the lintel
    d.box(xa, 27.95, FFL[2], xb, 27.99, 2.90, 'plaster')                   # upstand seen from the room above
    d.box(xa + 1.2, 24.45, -0.6, xa + 3.8, 25.1, 0.75, 'concrete')          # dock platform
    d.box(xa + 0.15, 24.41, 0.2, xa + 0.27, 24.46, 0.6, 'bollard')         # wall bumpers
    d.box(xb - 0.27, 24.41, 0.2, xb - 0.15, 24.46, 0.6, 'bollard')
    for x in (xa + 0.35, (xa + xb) / 2.0, xb - 0.35):
        d.cyl(x, 29.2, -0.60, 0.45, 0.10, 'bollard', 10)
        d.sphere(x, 29.2, 0.45, 0.10, 'bollard', 8, 4)


# East face (r02). Openings from the wthr_floorplan_1.jpg east-wall profile (my wall_runs.py read at px 1345,
# 14.35 px/m, model y = plan y - 0.36; deviations.md A13); treatment from research README.md:169 and :200-201
# and pbuildings:1411 (east_door_1s02_and_east_facade_1411.jpg). South to north: quoined SE corner and the corner
# bay, 4 bays between 5 giant Ionic pilasters at 3.1 m (1S02 under the 2nd), then 5 wing-type columns at the
# plan's 2.77 m brick pitch, the Brown link abutment, and 3 columns north of the link (E_U face).
E_CORNER_BAY = -25.3
E_PIL_BAYS = [-21.95, -18.85, -15.75, -12.65]
E_PIL_U = [-23.5, -20.4, -17.3, -14.2, -11.1]
E_1S02 = -18.85
E_DOOR_HW = 0.78                      # double outswing leaves (two ~0.78 m arcs on the plan)
E_BRICK = [round(-9.04 + 2.773 * k, 3) for k in range(5)]
E_NORTH = [21.845, 25.012, 28.179]
# r02 C6 Brown-link breezeway (README.md:202; wthr_floorplan_1.jpg east wall, 14.35 px/m from the NE corner py 137.5:
# window marks at py 511 / 429 / 383 / 338 / 298 and the double door swing arcs at py 463-483). Row D windows under
# the bridge; the 19.68 window is held at 19.40 to stay south of the E_L | E_U jog at 20.054. The README's door
# figure y ~4.8 is the 4.84 window; the 1H02 door is at the east end of corridor 1H02 (y 5.75..8.7).
E_1H02 = 7.49
E_1H02_HW = 0.85
E_BREEZE_WIN = [4.84, 10.52, 13.72, 16.86, 19.40]
STUB_Z0 = 2.30                         # underside of the bridge edge beam (2nd-floor slab FFL 2.6)


def east_door(B, fs, c):
    """1S02 grade exit of stair S7 (research README.md:200-201; pbuildings:1411 and the 2019 photo): glazed
    double outswing leaves in a moulded limestone surround, a frieze lettered CHEMISTRY under a flat projecting
    cornice hood (kept under the D belt), a carriage lantern on each jamb. The plinth is broken here."""
    hw = E_DOOR_HW
    s = hw + 0.24
    z0, z1 = FFL[1], FFL[1] + 2.15
    fs.op(c - hw, c + hw, z0, z1, 'door', 'lime', leaves=2, transom=0.0, mat='door_dark', glass_frac=0.55)
    fs.rect(c - s, c + s, ZB, DB[0], 'lime')
    fs.box(c - s, c - hw, 0.0, 0.12, z0, z1 + 0.12, 'lime')                  # jambs
    fs.box(c + hw, c + s, 0.0, 0.12, z0, z1 + 0.12, 'lime')
    fs.box(c - s, c - s + 0.07, 0.12, 0.16, z0, z1 + 0.12, 'lime_carved')    # stepped jamb mouldings
    fs.box(c + s - 0.07, c + s, 0.12, 0.16, z0, z1 + 0.12, 'lime_carved')
    fs.box(c - hw, c + hw, 0.0, 0.12, z1, z1 + 0.12, 'lime')                 # architrave
    fs.box(c - s, c + s, 0.12, 0.155, z1 + 0.07, z1 + 0.12, 'lime_carved')   # architrave cap
    fs.box(c - s, c + s, 0.0, 0.10, z1 + 0.12, z1 + 0.38, 'lime')            # frieze
    fs.text('CHEMISTRY', c, z1 + 0.25, 0.10, 0.15, 'serif', 'incised', 1.1)
    # carved stone console brackets flanking the CHEMISTRY frieze under the projecting hood
    for sg in (-1, 1):
        bu = c + sg * (s - 0.08)
        fs.box(bu - 0.07, bu + 0.07, 0.10, 0.28, z1 + 0.06, z1 + 0.38, 'lime_carved')
        fs.box(bu - 0.055, bu + 0.055, 0.28, 0.33, z1 + 0.18, z1 + 0.38, 'lime_carved')
    fs.box(c - s - 0.05, c + s + 0.05, 0.0, 0.34, z1 + 0.38, z1 + 0.49, 'lime')       # cornice hood
    fs.box(c - s - 0.10, c + s + 0.10, 0.0, 0.40, z1 + 0.49, z1 + 0.56, 'lime')       # hood cap
    fs.box(c - hw - 0.30, c + hw + 0.30, 0.0, 0.60, ZB, z0 + 0.02, 'lime')   # landing slab
    f = fs.face
    lp = B('WTHR2_Lamp_Posts')
    for sg in (-1, 1):
        u = c + sg * (hw + 0.13)
        zb = z1 - 0.25
        lp.beam(f.p(u, 0.12, zb + 0.12), f.p(u, 0.34, zb + 0.12), 0.04, 0.04, 'lamp_green')
        lp.beam(f.p(u, 0.12, zb - 0.10), f.p(u, 0.28, zb + 0.12), 0.025, 0.025, 'lamp_green')
        q = f.p(u, 0.34, 0.0)
        lp.cyl(q[0], q[1], zb - 0.48, zb - 0.40, 0.05, 'lamp_green', 8, True, 0.085)
        lp.cyl(q[0], q[1], zb - 0.40, zb - 0.02, 0.075, 'lamp_glass', 8, True, 0.095)
        for k in range(4):
            ang = math.pi * k / 2.0 + math.pi / 4.0
            dx, dy = math.cos(ang), math.sin(ang)
            lp.beam((q[0] + 0.085 * dx, q[1] + 0.085 * dy, zb - 0.40),
                    (q[0] + 0.105 * dx, q[1] + 0.105 * dy, zb - 0.02), 0.012, 0.012, 'lamp_green')
        lp.cyl(q[0], q[1], zb - 0.02, zb + 0.09, 0.115, 'lamp_green', 8, True, 0.045)
        lp.sphere(q[0], q[1], zb + 0.12, 0.03, 'lamp_green', 6, 3)


def breezeway_door(B, fs, c):
    """1H02 accessible double entrance at the east end of corridor 1H02, under the Brown link: modern glazed
    aluminium leaves at grade (no steps), limestone lintel, a push-plate post and a soffit downlight."""
    hw = E_1H02_HW
    z0, z1 = FFL[1], ROW_D_NE[1]
    fs.op(c - hw, c + hw, z0, z1, 'door', 'brick', leaves=2, transom=0.0, mat='frame', glass_frac=0.78)
    fs.box(c - hw - 0.12, c + hw + 0.12, 0.0, 0.05, z1, z1 + 0.20, 'lime')            # lintel
    fs.box(c - hw - 0.05, c + hw + 0.05, 0.0, 0.02, ZB, z0 + 0.01, 'lime')            # flush stone sill
    f = fs.face
    q = f.p(c + hw + 0.5, 0.6, 0.0)
    acc = B('WTHR2_Lamp_Posts')
    acc.box(q[0] - 0.06, q[1] - 0.06, ZB, q[0] + 0.06, q[1] + 0.06, 0.45, 'galv')     # push-plate post
    p0, p1 = f.p(c - 0.25, 0.4, 0.0), f.p(c + 0.25, 0.7, 0.0)
    acc.box(min(p0[0], p1[0]), min(p0[1], p1[1]), STUB_Z0 - 0.02, max(p0[0], p1[0]), max(p0[1], p1[1]),
            STUB_Z0, 'lamp_glass')


def face_east(B):
    f = Face('x', 38.473, 1, 'E_L')
    fs = FaceSpec(f, -28.26, 20.054)
    corner_quoins(fs, -28.26, 1, DB[2], BB[0], long=0.5, short=0.9)
    fs.rect(-28.26, -27.76, BB[1], CORN0, 'lime')
    ionic_pilasters(B, fs, E_PIL_U, pedestal=True)
    west_pil_bay(fs, E_CORNER_BAY, rowd='panel_dark', d_rows=ROW_D_NE)      # README.md:169 dark Row D panel
    for u in E_PIL_BAYS:
        dr = abs(u - E_1S02) < 0.01
        west_pil_bay(fs, u, door=dr, rowd='multi', d_rows=ROW_D_NE, ac_rows=(('B',) if dr else ()))
    for k, c in enumerate(E_BRICK):
        wing_column(fs, c, 1.4, None, (('B',) if k == 1 else ()), 'multi', ROW_D_NE)
    east_door(B, fs, E_1S02)
    for c in E_BREEZE_WIN:
        fs.op(c - 0.6, c + 0.6, ROW_D_NE[0], ROW_D_NE[1], 'multi', 'brick', nc=3, nr=2)
    breezeway_door(B, fs, E_1H02)
    build_face(B, fs)
    f = Face('x', 38.65, 1, 'E_U')
    fs = FaceSpec(f, 20.054, 30.865)
    for c in E_NORTH:
        # RR1: north of the connector the three Row D openings are grey panels, no doors
        wing_column(fs, c, 1.6, None, (), 'panel', ROW_D_NE)
    # T = 0.63 here (inner face aligned with the lower wall); the cap at the jog faces south
    face = fs.face
    acc = B(fs.wall_obj)
    ops = [(o[0], o[1], o[2], o[3], o[5] or 'lime') for o in fs.ops]
    wall(acc, face, fs.u0, fs.u1, fs.z0, fs.z1, 0.63, ops, fs.matfn, 'plaster', sorted(fs.ucuts),
         sorted(fs.zcuts), top=True, caps=(True, False))
    tr = B(fs.trim_obj)
    for (u0, u1, d0, d1, z0, z1, mat) in fs.boxes:
        face.box(tr, u0, u1, d0, d1, z0, z1, mat)
    for (u0, u1, z0, z1, kind, reveal, kw) in fs.ops:
        seed = _h(face.name, round((u0 + u1) / 2, 1), round(z0, 1))
        if kind == 'w66':
            win66(B, face, u0, u1, z0, z1, seed, kw.get('ac', False))
        elif kind == 'multi':
            multipane(B, face, u0, u1, z0, z1, 3, 2)
        elif kind == 'panel':
            panel_infill(B, face, u0, u1, z0, z1)
    # connector to Brown (modern limestone + finely mullioned dark curtain-wall glazing, matching
    # southeast_andrew_2019_crop): fluted limestone piers, closely-spaced vertical aluminum mullions,
    # dark reflective spandrel glass bands, and stepped limestone cornice over the open 1st-floor breezeway.
    c = B('WTHR2_Connector_Stub')
    c.box(38.473, 4.10, STUB_Z0 + 0.18, 39.30, 20.31, 13.85, 'lime')
    c.box(38.473, 3.98, STUB_Z0, 39.42, 20.43, STUB_Z0 + 0.18, 'lime')          # stepped soffit fascia
    c.box(38.473, 4.02, STUB_Z0 + 0.18, 39.38, 20.39, STUB_Z0 + 0.32, 'lime')
    # fluted vertical limestone piers flanking the curtain-wall bays along east face
    for k in range(7):
        yp = 4.35 + k * 2.60
        c.box(39.26, yp - 0.28, STUB_Z0 + 0.32, 39.38, yp + 0.28, 13.85, 'lime')
        for fl in (-0.14, 0.0, 0.14):
            c.box(39.38, yp + fl - 0.035, STUB_Z0 + 0.45, 39.41, yp + fl + 0.035, 13.72, 'lime_carved')
    # finely divided curtain-wall bays on east face (4 narrow vertical lites per bay, crisp aluminum mullions)
    for k in range(6):
        y0, y1 = 4.63 + k * 2.60, 6.67 + k * 2.60
        c.box(39.29, y0, 2.85, 39.31, y1, 13.55, 'panel_dark')
        # spandrel bands at floor slabs
        for (sa, sb) in ((5.95, 6.95), (9.95, 10.95)):
            c.box(39.31, y0, sa, 39.34, y1, sb, 'panel_grey')
            c.box(39.34, y0, sa - 0.025, 39.365, y1, sa + 0.025, 'steel')
            c.box(39.34, y0, sb - 0.025, 39.365, y1, sb + 0.025, 'steel')
        # perimeter frame & intermediate transoms
        for zm in (2.85, 4.45, 8.45, 12.25, 13.55):
            c.box(39.31, y0, zm - 0.028, 39.36, y1, zm + 0.028, 'steel')
        # 4 closely-spaced vertical aluminum mullions per bay
        for j in range(5):
            ym = y0 + (y1 - y0) * j / 4.0
            c.box(39.31, ym - 0.026, 2.85, 39.365, ym + 0.026, 13.55, 'steel')
    # stepped cornice & parapet coping at roof of connector stub
    c.box(38.473, 3.96, 13.85, 39.44, 20.45, 14.02, 'lime')
    c.box(38.473, 3.92, 14.02, 39.48, 20.49, 14.16, 'lime')
    # south & north return faces of connector stub: finely mullioned vertical glass bay matching southeast photo
    for yr, sgn in ((4.09, -1), (20.32, 1)):
        ya, yb = sorted((yr, yr + sgn * 0.04))
        c.box(38.62, ya, 2.85, 39.24, yb, 13.55, 'panel_dark')
        for zm in (2.85, 5.95, 6.95, 9.95, 10.95, 13.55):
            c.box(38.60, ya - 0.015, zm - 0.028, 39.26, yb + 0.015, zm + 0.028, 'steel')
        for xm in (38.62, 38.82, 39.03, 39.24):
            c.box(xm - 0.022, ya - 0.015, 2.85, xm + 0.022, yb + 0.015, 13.55, 'steel')


def plinth_and_belts(B):
    P = RING
    acc = B('WTHR2_Belts')
    # plinth (water table): S/W faces top 0.35, N/E faces top -0.30
    def plinth(path, top, e0, e1):
        sweep(acc, ext_path(path, e0, e1), [(0.0, ZB), (0.07, ZB), (0.07, top - 0.07), (0.0, top)], 'lime',
              False, True)
    # west face: broken at the two stair grade exits (west_door)
    xw, e = P[0][0], W_DOOR_HW + 0.30
    dn, ds = W_BRICK[W_DOOR_K], W_1S06
    plinth([P[13], (xw, dn + e)], 0.35, 0.07, 0.0)
    plinth([(xw, dn - e), (xw, ds + e)], 0.35, 0.0, 0.0)
    plinth([(xw, ds - e), P[0], P[1]], 0.35, 0.0, 0.02)
    plinth([P[4], P[5]], 0.35, 0.02, 0.07)
    # east face: broken at the 1S02 grade exit (east_door) and the 1H02 breezeway door (r02 C6)
    xe, e2, e3 = P[5][0], E_DOOR_HW + 0.30, E_1H02_HW + 0.10
    plinth([P[5], (xe, E_1S02 - e2)], -0.30, 0.0, 0.0)
    plinth([(xe, E_1S02 + e2), (xe, E_1H02 - e3)], -0.30, 0.0, 0.0)
    plinth([(xe, E_1H02 + e3), P[6], P[7], P[8], P[9], P[10], P[11], P[12], P[13]], -0.30, 0.0, 0.0)

    def belts(path, e0, e1):
        pp = ext_path(path, e0, e1)
        sweep(acc, pp, [(0.0, DB[0]), (0.05, DB[0]), (0.05, DB[1]), (0.10, DB[1] + 0.03), (0.16, DB[1] + 0.08),
                        (0.16, DB[2] - 0.03), (0.0, DB[2])], 'lime', False, True)
        sweep(acc, pp, [(0.0, BB[0]), (0.04, BB[0]), (0.04, BB[1] - 0.22), (0.09, BB[1] - 0.18),
                        (0.15, BB[1] - 0.10), (0.15, BB[1] - 0.03), (0.0, BB[1])], 'lime', False, True)
    belts([P[12], P[13], P[0], P[1]], 0.0, 0.02)
    belts([P[4], P[5], P[6], P[7], P[8], P[9]], 0.02, 0.0)


def build_exterior_faces(B):
    face_south_wings(B)
    face_west(B)
    face_north(B)
    face_east(B)
    plinth_and_belts(B)
