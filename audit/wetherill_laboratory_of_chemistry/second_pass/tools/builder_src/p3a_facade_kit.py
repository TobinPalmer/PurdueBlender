

# ----------------------------------------------------------------------------------------------
# Exterior constants (BF metres; see research_notes.md "Floor levels" and the facade schedules)
# ----------------------------------------------------------------------------------------------

TW = 0.45                       # exterior wall thickness
ZB = -0.62                      # wall bottom (below the lowest grade)
ZTOP = 14.95                    # wall top (under the copper crown)
DB = (2.15, 2.85, 3.05)         # D belt: fascia bottom, fascia top, moulding top
BB = (10.0, 11.2)               # B belt (4th-floor sill belt)
ROW_C = (3.31, 5.70)
ROW_B = (7.34, 9.72)
ROW_A = (11.37, 13.37)
ROW_D_NE = (-0.24, 1.62)
ROW_D_SW = (0.32, 2.12)
CORN0 = 14.19                   # cornice bottom
RING = [(-38.457, -28.26), (-14.287, -28.26), (-14.287, -31.035), (14.284, -31.035), (14.284, -28.26),
        (38.473, -28.26), (38.473, 20.054), (38.65, 20.054), (38.65, 30.865), (17.547, 30.865),
        (17.547, 28.47), (-17.464, 28.47), (-17.464, 30.865), (-38.457, 30.865)]
INNER = [(-38.007, -27.81), (-13.837, -27.81), (-13.837, -30.585), (13.837, -30.585), (13.837, -27.81),
         (38.023, -27.81), (38.023, 30.415), (17.997, 30.415), (17.997, 28.02), (-17.914, 28.02),
         (-17.914, 30.415), (-38.007, 30.415)]


def _h(*a):
    """Deterministic small hash (0..999) for per-window variation."""
    s = ','.join('%.2f' % x if isinstance(x, float) else str(x) for x in a)
    return int(hashlib.md5(s.encode()).hexdigest()[:6], 16) % 1000


def ext_path(pts, e0, e1):
    """Extend the first and last segments of an open polyline by e0 and e1 metres."""
    p = [list(q) for q in pts]
    (x0, y0), (x1, y1) = pts[0], pts[1]
    L = math.hypot(x1 - x0, y1 - y0)
    p[0] = [x0 - (x1 - x0) / L * e0, y0 - (y1 - y0) / L * e0]
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    L = math.hypot(x1 - x0, y1 - y0)
    p[-1] = [x1 + (x1 - x0) / L * e1, y1 + (y1 - y0) / L * e1]
    return [tuple(q) for q in p]


# ----------------------------------------------------------------------------------------------
# Window and opening infill
# ----------------------------------------------------------------------------------------------

BLIND_F = (0.0, 0.0, 0.0, 0.22, 0.0, 0.45, 0.0, 0.3, 0.0, 0.0, 0.6, 0.0)


def win66(B, face, u0, u1, z0, z1, seed=0, ac=False, blinds=True, sb=0.15, lites=(3, 2)):
    """Double-hung window, each sash lites[0] wide x lites[1] high, dark frames, glass, optional blind/AC."""
    fr = B('WTHR2_Window_Frames')
    gl = B('WTHR2_Window_Glass')
    fw = 0.065
    d0, d1 = -sb - 0.08, -sb
    face.box(fr, u0, u1, d0, d1, z0, z0 + 0.09, 'frame')
    face.box(fr, u0, u1, d0, d1, z1 - fw, z1, 'frame')
    face.box(fr, u0, u0 + fw, d0, d1, z0, z1, 'frame')
    face.box(fr, u1 - fw, u1, d0, d1, z0, z1, 'frame')
    zm = (z0 + 0.09 + z1 - fw) / 2
    face.box(fr, u0 + fw, u1 - fw, d0 - 0.02, d1 + 0.005, zm - 0.04, zm + 0.04, 'frame')
    mw = 0.024
    nc, nr = lites
    for k in range(1, nc):
        uu = u0 + fw + (u1 - u0 - 2 * fw) * k / nc
        face.box(fr, uu - mw / 2, uu + mw / 2, d0 + 0.015, d1 - 0.015, z0 + 0.09, z1 - fw, 'frame')
    for (za, zb) in ((z0 + 0.09, zm - 0.04), (zm + 0.04, z1 - fw)):
        for k in range(1, nr):
            zz = za + (zb - za) * k / nr
            face.box(fr, u0 + fw, u1 - fw, d0 + 0.015, d1 - 0.015, zz - mw / 2, zz + mw / 2, 'frame')
    face.quad(gl, u0 + fw * 0.5, u1 - fw * 0.5, z0 + 0.05, z1 - fw * 0.5, -sb - 0.042, 'glass')
    if blinds:
        f = BLIND_F[seed % len(BLIND_F)]
        if f > 0:
            face.quad(B('WTHR2_Window_Blinds'), u0 + fw, u1 - fw, z1 - fw - f * (z1 - z0 - 0.2), z1 - fw,
                      -sb - 0.14, 'blind')
    if ac:
        # Compact dark recessed sash-mounted AC unit sitting cleanly at the bottom of the lower sash
        # (no stark white filler square rising up the glass; matches front_full_1600 / front_pavilion_crop).
        a = B('WTHR2_Window_AC')
        uc = (u0 + u1) / 2
        ac_z0, ac_z1 = z0 + 0.09, z0 + 0.45
        # Dark accordion side-wing fillers ONLY at AC unit height
        face.box(a, u0 + fw, uc - 0.30, -sb - 0.06, -sb - 0.015, ac_z0, ac_z1, 'frame')
        face.box(a, uc + 0.30, u1 - fw, -sb - 0.06, -sb - 0.015, ac_z0, ac_z1, 'frame')
        # Recessed weathered grey-charcoal chassis and dark louvered front grille
        face.box(a, uc - 0.30, uc + 0.30, -sb - 0.36, -sb + 0.14, ac_z0, ac_z1, 'ac')
        face.box(a, uc - 0.27, uc + 0.27, -sb + 0.14, -sb + 0.155, ac_z0 + 0.03, ac_z1 - 0.03, 'louver')
        for k in range(5):
            zl = ac_z0 + 0.06 + k * 0.055
            face.box(a, uc - 0.26, uc + 0.26, -sb + 0.155, -sb + 0.165, zl, zl + 0.014, 'frame')


def multipane(B, face, u0, u1, z0, z1, nc=3, nr=2, sb=0.15, glass='glass'):
    """Fixed or hopper multi-pane window (row D near grade)."""
    fr = B('WTHR2_Window_Frames')
    fw = 0.06
    d0, d1 = -sb - 0.08, -sb
    face.box(fr, u0, u1, d0, d1, z0, z0 + fw, 'frame')
    face.box(fr, u0, u1, d0, d1, z1 - fw, z1, 'frame')
    face.box(fr, u0, u0 + fw, d0, d1, z0, z1, 'frame')
    face.box(fr, u1 - fw, u1, d0, d1, z0, z1, 'frame')
    mw = 0.03
    for k in range(1, nc):
        uu = u0 + fw + (u1 - u0 - 2 * fw) * k / nc
        face.box(fr, uu - mw / 2, uu + mw / 2, d0 + 0.01, d1 - 0.01, z0, z1, 'frame')
    for k in range(1, nr):
        zz = z0 + fw + (z1 - z0 - 2 * fw) * k / nr
        face.box(fr, u0, u1, d0 + 0.01, d1 - 0.01, zz - mw / 2, zz + mw / 2, 'frame')
    tgt = B('WTHR2_Window_Glass') if glass == 'glass' else fr
    face.quad(tgt, u0 + fw * 0.5, u1 - fw * 0.5, z0 + fw * 0.5, z1 - fw * 0.5, -sb - 0.04, glass)


def panel_infill(B, face, u0, u1, z0, z1, mat='panel_grey', split=0.62, sb=0.12):
    """Opaque infill panel in a dark frame (row D wings / north ground row)."""
    fr = B('WTHR2_Window_Frames')
    fw = 0.06
    d0, d1 = -sb - 0.06, -sb
    face.box(fr, u0, u1, d0, d1, z0, z0 + fw, 'frame')
    face.box(fr, u0, u1, d0, d1, z1 - fw, z1, 'frame')
    face.box(fr, u0, u0 + fw, d0, d1, z0, z1, 'frame')
    face.box(fr, u1 - fw, u1, d0, d1, z0, z1, 'frame')
    if split:
        zz = z0 + (z1 - z0) * split
        face.box(fr, u0, u1, d0, d1, zz - 0.025, zz + 0.025, 'frame')
    face.quad(fr, u0 + fw * 0.5, u1 - fw * 0.5, z0 + fw * 0.5, z1 - fw * 0.5, -sb - 0.03, mat)


def louver_infill(B, face, u0, u1, z0, z1, sb=0.12):
    fr = B('WTHR2_Window_Frames')
    fw = 0.06
    face.box(fr, u0, u1, -sb - 0.08, -sb, z0, z0 + fw, 'frame')
    face.box(fr, u0, u1, -sb - 0.08, -sb, z1 - fw, z1, 'frame')
    face.box(fr, u0, u0 + fw, -sb - 0.08, -sb, z0, z1, 'frame')
    face.box(fr, u1 - fw, u1, -sb - 0.08, -sb, z0, z1, 'frame')
    z = z0 + fw + 0.02
    while z < z1 - fw - 0.06:
        face.box(fr, u0 + fw, u1 - fw, -sb - 0.07, -sb - 0.01, z, z + 0.035, 'louver')
        z += 0.09
    face.quad(fr, u0 + fw, u1 - fw, z0 + fw, z1 - fw, -sb - 0.09, 'dock_dark')


def door_infill(B, face, u0, u1, z0, z1, leaves=2, transom=0.0, mat='door_dark', sb=0.25, glass_frac=0.0):
    """Door leaves (dark), optional transom light, optional vision glass."""
    fr = B('WTHR2_Doors')
    fw = 0.07
    d0, d1 = -sb - 0.06, -sb
    face.box(fr, u0, u1, d0, d1, z1 - fw, z1, 'frame')
    face.box(fr, u0, u0 + fw, d0, d1, z0, z1, 'frame')
    face.box(fr, u1 - fw, u1, d0, d1, z0, z1, 'frame')
    zt = z1 - transom if transom > 0 else z1 - fw
    if transom > 0:
        face.box(fr, u0, u1, d0, d1, zt - 0.05, zt, 'frame')
        face.quad(B('WTHR2_Window_Glass'), u0 + fw, u1 - fw, zt, z1 - fw, -sb - 0.03, 'glass')
        face.quad(fr, u0 + fw, u1 - fw, zt, z1 - fw, -sb - 0.20, 'dock_dark')
    w = (u1 - u0 - 2 * fw) / leaves
    for k in range(leaves):
        a, b = u0 + fw + k * w, u0 + fw + (k + 1) * w
        face.box(fr, a + 0.005, b - 0.005, -sb - 0.05, -sb - 0.01, z0, zt - 0.05, mat)
        if glass_frac > 0:
            ga, gb = a + 0.12, b - 0.12
            gz0, gz1 = zt - 0.05 - (zt - z0) * glass_frac, zt - 0.2
            face.box(fr, ga, gb, -sb - 0.012, -sb - 0.0, gz0, gz1, 'glass')
        # pull handle
        hu = b - 0.12 if k == 0 else a + 0.12
        face.box(fr, hu - 0.015, hu + 0.015, -sb, -sb + 0.06, z0 + 0.85, z0 + 1.25, 'steel')


def grille_infill(B, face, u0, u1, z0, z1, sb=0.12):
    """Low window with an ornamental iron scroll grille in front (portico ground storey)."""
    multipane(B, face, u0, u1, z0, z1, 2, 2, sb + 0.05)
    g = B('WTHR2_Iron_Grilles')
    n = 7
    for k in range(n + 1):
        uu = u0 + 0.05 + (u1 - u0 - 0.1) * k / n
        face.box(g, uu - 0.012, uu + 0.012, -0.06, -0.035, z0 + 0.02, z1 - 0.02, 'iron')
    for zz in (z0 + 0.12, z0 + (z1 - z0) * 0.55, z1 - 0.12):
        face.box(g, u0 + 0.04, u1 - 0.04, -0.07, -0.03, zz - 0.015, zz + 0.015, 'iron')
    # scrolls: small rings between the bars in the top register
    zc = z0 + (z1 - z0) * 0.78
    for k in range(n):
        uc = u0 + 0.05 + (u1 - u0 - 0.1) * (k + 0.5) / n
        r = min(0.09, (u1 - u0) / n * 0.42)
        pts = []
        for i in range(10):
            a = 2 * math.pi * i / 10
            pts.append((uc + r * math.cos(a), zc + r * math.sin(a)))
        for i in range(10):
            (ua, za), (ub, zb) = pts[i], pts[(i + 1) % 10]
            g.beam(face.p(ua, -0.05, za), face.p(ub, -0.05, zb), 0.02, 0.02, 'iron', up=face.n())


# ----------------------------------------------------------------------------------------------
# Facade spec: flush material regions, openings, proud trim, inscriptions
# ----------------------------------------------------------------------------------------------

class FaceSpec:
    def __init__(self, face, u0, u1, z0=ZB, z1=ZTOP, base='brick', wall_obj='WTHR2_Walls',
                 trim_obj='WTHR2_Limestone_Trim'):
        self.face, self.u0, self.u1, self.z0, self.z1, self.base = face, u0, u1, z0, z1, base
        self.wall_obj, self.trim_obj = wall_obj, trim_obj
        self.ops = []
        self.rects = []
        self.boxes = []
        self.texts = []
        self.ucuts, self.zcuts = set(), set()

    def rect(self, u0, u1, z0, z1, mat):
        self.rects.append((u0, u1, z0, z1, mat))
        self.ucuts.update((u0, u1))
        self.zcuts.update((z0, z1))

    def matfn(self, u, z):
        for r in self.rects:
            if r[0] <= u <= r[1] and r[2] <= z <= r[3]:
                return r[4]
        return self.base

    def op(self, u0, u1, z0, z1, kind='w66', reveal=None, **kw):
        self.ops.append((u0, u1, z0, z1, kind, reveal, kw))

    def box(self, u0, u1, d0, d1, z0, z1, mat='lime'):
        self.boxes.append((u0, u1, d0, d1, z0, z1, mat))

    def text(self, body, uc, zc, d=0.0, size=0.16, kind='serif', mat='incised', spacing=1.0):
        self.texts.append((body, uc, zc, d, size, kind, mat, spacing))


def build_face(B, fs):
    face = fs.face
    acc = B(fs.wall_obj)
    tr = B(fs.trim_obj)
    ops = []
    for (u0, u1, z0, z1, kind, reveal, kw) in fs.ops:
        rv = reveal or fs.matfn((u0 + u1) / 2, z0 - 0.02)
        ops.append((u0, u1, z0, z1, rv))
    wall(acc, face, fs.u0, fs.u1, fs.z0, fs.z1, getattr(fs, 'T', TW), ops, fs.matfn, getattr(fs, 'inner', 'plaster'),
         sorted(fs.ucuts), sorted(fs.zcuts), top=getattr(fs, 'top', True), bottom=False,
         caps=getattr(fs, 'caps', (False, False)))
    for (u0, u1, d0, d1, z0, z1, mat) in fs.boxes:
        face.box(tr, u0, u1, d0, d1, z0, z1, mat)
    for (u0, u1, z0, z1, kind, reveal, kw) in fs.ops:
        seed = _h(face.name, round((u0 + u1) / 2, 1), round(z0, 1))
        if kind == 'w66':
            win66(B, face, u0, u1, z0, z1, seed, kw.get('ac', False), kw.get('blinds', True),
                  lites=kw.get('lites', (3, 2)))
        elif kind == 'multi':
            multipane(B, face, u0, u1, z0, z1, kw.get('nc', 3), kw.get('nr', 2))
        elif kind == 'panel':
            panel_infill(B, face, u0, u1, z0, z1, kw.get('mat', 'panel_grey'), kw.get('split', 0.62))
        elif kind == 'louver':
            louver_infill(B, face, u0, u1, z0, z1)
        elif kind == 'door':
            door_infill(B, face, u0, u1, z0, z1, kw.get('leaves', 2), kw.get('transom', 0.0),
                        kw.get('mat', 'door_dark'), kw.get('sb', 0.25), kw.get('glass_frac', 0.0))
        elif kind == 'grille':
            grille_infill(B, face, u0, u1, z0, z1)
        elif kind == 'open':
            pass
    for (body, uc, zc, d, size, kind, mat, spacing) in fs.texts:
        text_on_face(tr, face, body, uc, zc, d, size, mat, kind=kind, extrude=0.003, spacing=spacing)


# ----------------------------------------------------------------------------------------------
# Composite bay helpers (south-wing type window column, row A unit, quoins)
# ----------------------------------------------------------------------------------------------

def wing_column(fs, c, W=1.6, name=None, ac_rows=(), rowD='panel', d_rows=ROW_D_SW, strip=0.15,
                with_A=True, a_frame=0.12):
    """Limestone strip (row C window, name panel, row B window) between brick piers, plus row A and row D."""
    a, b = c - W / 2, c + W / 2
    s0, s1 = a - strip, b + strip
    # flush limestone strip from the D-belt top to the B belt
    fs.rect(s0, s1, DB[2], BB[0], 'lime')
    fs.op(a, b, ROW_C[0], ROW_C[1], 'w66', 'lime', ac=('C' in ac_rows))
    fs.op(a, b, ROW_B[0], ROW_B[1], 'w66', 'lime', ac=('B' in ac_rows))
    # base block (C sill) and cap block under the B belt
    fs.box(s0 - 0.08, s1 + 0.08, 0.0, 0.07, DB[2], ROW_C[0], 'lime')
    fs.box(s0 - 0.12, s1 + 0.12, 0.0, 0.06, ROW_B[1] + 0.02, BB[0] + 0.01, 'lime')
    # thin proud surrounds of the two windows
    for (z0, z1) in (ROW_C, ROW_B):
        fs.box(s0, a, 0.0, 0.035, z0, z1, 'lime')
        fs.box(b, s1, 0.0, 0.035, z0, z1, 'lime')
    fs.box(a - 0.05, b + 0.05, 0.0, 0.07, ROW_B[0] - 0.09, ROW_B[0], 'lime')     # B sill
    # name panel between C and B: raised border, incised name
    pz0, pz1 = ROW_C[1] + 0.16, ROW_B[0] - 0.18
    fs.box(s0, s1, 0.0, 0.035, ROW_C[1], pz0, 'lime')
    fs.box(s0, s1, 0.0, 0.035, pz1, ROW_B[0] - 0.09, 'lime')
    fs.box(s0, a + 0.04, 0.0, 0.035, pz0, pz1, 'lime')
    fs.box(b - 0.04, s1, 0.0, 0.035, pz0, pz1, 'lime')
    if name:
        fs.text(name, c, (pz0 + pz1) / 2, 0.0, 0.17, 'serif', 'incised', 1.05)
    if with_A:
        fs.rect(a - a_frame, b + a_frame, ROW_A[0] - 0.12, ROW_A[1] + a_frame, 'lime')
        fs.op(a, b, ROW_A[0], ROW_A[1], 'w66', 'lime', ac=('A' in ac_rows), lites=(3, 2))
        fs.box(a - a_frame - 0.04, b + a_frame + 0.04, 0.0, 0.07, ROW_A[0] - 0.12, ROW_A[0], 'lime')
    if rowD == 'panel':
        fs.op(a + 0.06, b - 0.06, d_rows[0], d_rows[1], 'panel', 'brick')
    elif rowD == 'panel_dark':
        fs.op(a + 0.03, b - 0.03, d_rows[0], d_rows[1], 'panel', 'brick', mat='panel_dark', split=0.58)
    elif rowD == 'multi':
        fs.op(a + 0.06, b - 0.06, d_rows[0], d_rows[1], 'multi', 'brick', nc=3, nr=2)
    elif rowD == 'win':
        fs.op(a + 0.06, b - 0.06, d_rows[0], d_rows[1], 'w66', 'brick')


def quoins(fs, u_corner, direction, z0, z1, long=0.95, short=0.55, course=0.46, proud=0.02, mat='lime'):
    """Alternating long/short limestone blocks at a corner; direction +1 = blocks extend toward +u."""
    z = z0
    k = 0
    while z < z1 - 0.05:
        zt = min(z1, z + course)
        w = long if k % 2 == 0 else short
        if direction > 0:
            fs.box(u_corner, u_corner + w, 0.0, proud, z + 0.012, zt - 0.012, mat)
        else:
            fs.box(u_corner - w, u_corner, 0.0, proud, z + 0.012, zt - 0.012, mat)
        z = zt
        k += 1


def belts_sweep(B, path, plinth_top, with_D=True, with_B=True, e0=0.0, e1=0.0, name='WTHR2_Belts'):
    """Plinth, D belt and B belt as profile sweeps along a CCW wall polyline."""
    acc = B(name)
    pp = ext_path(path, e0, e1)
    sweep(acc, pp, [(0.0, ZB), (0.07, ZB), (0.07, plinth_top - 0.07), (0.0, plinth_top)], 'lime', False, True)
    if with_D:
        sweep(acc, pp, [(0.0, DB[0]), (0.05, DB[0]), (0.05, DB[1]), (0.10, DB[1] + 0.03), (0.16, DB[1] + 0.08),
                        (0.16, DB[2] - 0.03), (0.0, DB[2])], 'lime', False, True)
    if with_B:
        sweep(acc, pp, [(0.0, BB[0]), (0.04, BB[0]), (0.04, BB[1] - 0.22), (0.09, BB[1] - 0.18),
                        (0.15, BB[1] - 0.1), (0.15, BB[1] - 0.03), (0.0, BB[1])], 'lime', False, True)
