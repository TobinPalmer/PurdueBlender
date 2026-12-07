


# ----------------------------------------------------------------------------------------------
# Signature interior spaces: entrance lobby, WTHR 200 lecture hall, WTHR 120, Leighty Commons.
# First-pass Commons objects keep their names and get new geometry at the 2nd-floor level.
# Plan outlines are evidence (BCCE 2006 2nd-floor plan); the fit-out is an ESTIMATE (interior_layout.md).
# ----------------------------------------------------------------------------------------------

def mat_marble(name, c0, c1, vein, rough=0.2, vscale=0.7, distortion=14.0):
    """Polished veined stone: distorted wave bands; the band troughs give thin light veins."""
    m, nt, out = _new_mat(name)
    b = _principled(nt, c1, rough)
    uv = _uv(nt)
    w = nt.nodes.new('ShaderNodeTexWave')
    w.wave_type = 'BANDS'
    w.bands_direction = 'DIAGONAL'
    _set(w, 'Scale', vscale)
    _set(w, 'Distortion', distortion)
    _set(w, 'Detail', 6.0)
    _set(w, 'Detail Scale', 1.4)
    nt.links.new(uv, w.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB')
    els = r.color_ramp.elements
    els[0].position, els[0].color = 0.0, _rgba(vein)
    els[1].position, els[1].color = 0.012, _rgba(c1)
    for pos, c in ((0.35, c0), (0.75, c1), (1.0, c0)):
        e = els.new(pos)
        e.color = _rgba(c)
    nt.links.new(w.outputs['Fac'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


def mat_reeded(name, color, rough=0.35, scale=15.0):
    """Translucent reeded (horizontally ribbed) glass: rough transmission plus a banded bump."""
    m, nt, out = _new_mat(name)
    b = _principled(nt, color, rough)
    _set(b, ('Transmission Weight', 'Transmission'), 0.9)
    _set(b, 'IOR', 1.45)
    uv = _uv(nt)
    w = nt.nodes.new('ShaderNodeTexWave')
    w.wave_type = 'BANDS'
    w.bands_direction = 'Y'
    _set(w, 'Scale', scale)
    _set(w, 'Distortion', 0.0)
    nt.links.new(uv, w.inputs['Vector'])
    _bump(nt, b, w.outputs['Fac'], 0.3, 0.003)
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


MATDEF['display'] = lambda n: mat_emit(n, (0.32, 0.52, 0.75), 1.0)
# Leighty Commons / lobby finishes read from audit/wetherill_lab/reference_commons.jpg (2014 Commons photo):
# dark burgundy veined stone piers and bands, white stepped ceiling with warm cove light, glass cylinder
# pendants, stone-topped study counter with a reeded glass divider on steel posts
MATDEF['marble_dark'] = lambda n: mat_marble(n, (0.13, 0.035, 0.03), (0.27, 0.085, 0.07), (0.60, 0.52, 0.50))
MATDEF['glass_reeded'] = lambda n: mat_reeded(n, (0.82, 0.85, 0.86))
MATDEF['cove_light'] = lambda n: mat_emit(n, (1.0, 0.84, 0.62), 5.0)
MATDEF['pendant_glow'] = lambda n: mat_emit(n, (1.0, 0.92, 0.78), 4.0)
MATDEF['counter_stone'] = lambda n: mat_stone(n, (0.58, 0.52, 0.42), (0.68, 0.62, 0.51), 0.35, 6.0, 0.01)
MATDEF['carpet'] = lambda n: mat_plain(n, (0.17, 0.12, 0.11), 0.95, noise=0.08)
MATDEF['label_white'] = lambda n: mat_plain(n, (0.85, 0.85, 0.82), 0.5)

MATDEF['pedestal_grey'] = lambda n: mat_plain(n, (0.40, 0.41, 0.42), 0.55, noise=0.05)
MATDEF['mosaic'] = lambda n: mat_plain(n, (0.16, 0.36, 0.34), 0.3, noise=0.45)
MATDEF['banner_blue'] = lambda n: mat_plain(n, (0.04, 0.10, 0.28), 0.6)
MATDEF['booth_grey'] = lambda n: mat_plain(n, (0.28, 0.29, 0.30), 0.85, noise=0.05)
MATDEF['display_blue'] = lambda n: mat_plain(n, (0.01, 0.025, 0.08), 0.4)
MATDEF['disc_glow'] = lambda n: mat_emit(n, (0.15, 0.45, 1.0), 2.5)
MATDEF['letter_green'] = lambda n: mat_emit(n, (0.35, 1.0, 0.55), 3.0)

LOBBY_W = 4.95                    # lobby side walls on the portico pilaster centres (photos: ~4.4, deviations.md)
VEST_Y, VEST_Z = -27.2, 0.80      # entrance landing behind the vestibule screen = head of all three flights
SCREEN_Y = -27.6                  # glazed vestibule screen
LOBBY_TOP = -23.6                 # head of the two side flights = edge of the 2nd-floor lobby
FLIGHT_X, STRINGER_X = 1.8, 2.8   # centre flight half width / outer face of the marble stringer walls
COUNTER_SIDE = 1                  # the Commons study bar (reeded divider, Commons photo 1) is on the east side
PORTAL_HEAD = 2.60                # 2nd-floor portal head above FFL[2]: head fascia ~2.6 m in Commons photo 1 (r02)
DISP_X0, DISP_X1, DISP_SAG = -3.1, 3.3, 0.25   # 2H01 display wall between the WTHR 200 doors; plan bulge
DOOR_PLAQUE_X = (-5.75, 5.8)      # room plaques beside the two WTHR 200 doors (outer jamb side)
H_ROWS = 17                       # WTHR 200 tiers (16 seat rows + back cross aisle)
H_CY = 35.0                       # centre of the seat arcs (north of the lecture bench)
FACING = {'N': (0.0, 1.0), 'S': (0.0, -1.0), 'E': (1.0, 0.0), 'W': (-1.0, 0.0)}


def pbox(acc, cx, cy, t, b, u0, u1, v0, v1, z0, z1, mat):
    """Box in a turned plan frame at (cx, cy): u along the unit vector t, v along the unit vector b."""
    o = (cx + t[0] * u0 + b[0] * v0, cy + t[1] * u0 + b[1] * v0, z0)
    acc.obox(o, (t[0] * (u1 - u0), t[1] * (u1 - u0), 0.0), (b[0] * (v1 - v0), b[1] * (v1 - v0), 0.0),
             (0.0, 0.0, z1 - z0), mat)


def chair(seat, back, leg, cx, cy, facing, zf, mat='seat', w=0.44, sh=0.44):
    """Side chair; sh = seat height (0.62 for counter chairs)."""
    f = FACING[facing]
    t = (-f[1], f[0])
    b = (-f[0], -f[1])
    h = w / 2.0
    pbox(seat, cx, cy, t, b, -h, h, -h, h, zf + sh, zf + sh + 0.04, mat)
    pbox(back, cx, cy, t, b, -h, h, h - 0.035, h, zf + sh + 0.06, zf + sh + 0.44, mat)
    for su in (-1, 1):
        for sv in (-1, 1):
            u, v = su * (h - 0.035), sv * (h - 0.035)
            pbox(leg, cx, cy, t, b, u - 0.014, u + 0.014, v - 0.014, v + 0.014, zf, zf + sh, 'steel')


def fume_hood(H, face, u0, u1, zf, zc=None, d0=0.0, D=0.85):
    """Bench-type fume hood against a wall face (d grows into the room): base cabinet, work top, hood, sash."""
    body, sash, sill, mull = H
    face.box(body, u0, u1, d0, d0 + D, zf, zf + 0.86, 'casework')
    face.box(sill, u0 - 0.01, u1 + 0.01, d0, d0 + D + 0.03, zf + 0.86, zf + 0.91, 'phenolic')
    face.box(body, u0, u0 + 0.10, d0, d0 + D, zf + 0.91, zf + 2.35, 'hood')
    face.box(body, u1 - 0.10, u1, d0, d0 + D, zf + 0.91, zf + 2.35, 'hood')
    face.box(body, u0 + 0.10, u1 - 0.10, d0, d0 + 0.06, zf + 0.91, zf + 1.90, 'hood')
    face.box(body, u0, u1, d0, d0 + D, zf + 1.90, zf + 2.35, 'hood')
    face.quad(sash, u0 + 0.10, u1 - 0.10, zf + 1.12, zf + 1.90, d0 + D - 0.05, 'glass')
    face.box(mull, u0 + 0.10, u1 - 0.10, d0 + D - 0.07, d0 + D - 0.03, zf + 1.08, zf + 1.13, 'steel')
    um = (u0 + u1) / 2.0
    face.box(mull, um - 0.015, um + 0.015, d0 + D - 0.07, d0 + D - 0.03, zf + 1.13, zf + 1.90, 'steel')
    if zc is not None and zc - (zf + 2.35) > 0.1:
        face.box(body, um - 0.16, um + 0.16, d0 + 0.20, d0 + 0.52, zf + 2.35, zc, 'galv')      # exhaust duct


# ---------------------------------------------------------------------------------------------- lobby

def bust(acc, ped, cx, cy, ang, zf):
    """Bronze portrait bust on a grey pedestal, turned ang (rad) from facing south (Commons photo 2)."""
    t, b = (math.cos(ang), math.sin(ang)), (-math.sin(ang), math.cos(ang))
    pbox(ped, cx, cy, t, b, -0.26, 0.26, -0.26, 0.26, zf, zf + 1.10, 'pedestal_grey')
    pbox(ped, cx, cy, t, b, -0.30, 0.30, -0.30, 0.30, zf + 1.10, zf + 1.15, 'pedestal_grey')
    pbox(acc, cx, cy, t, b, -0.21, 0.21, -0.10, 0.10, zf + 1.15, zf + 1.36, 'bronze')        # shoulders
    acc.cyl(cx, cy, zf + 1.36, zf + 1.45, 0.055, 'bronze', 10)                           # neck
    acc.sphere(cx, cy, zf + 1.56, 0.115, 'bronze', 12, 8)                                 # head
    pbox(acc, cx, cy, t, b, -0.12, 0.12, -0.275, -0.26, zf + 0.80, zf + 0.95, 'bronze')      # name plate


def build_lobby(B):
    """Entrance lobby: from the entrance landing the centre flight runs DOWN to the 1st-floor lobby 1S01 and
    the two side flights run UP to the 2nd-floor lobby; double-height void with the caffeine sculpture."""
    lb = B('WTHR2_Lobby')
    ls = B('WTHR2_Lobby_Stairs')
    gl = B('WTHR2_Interior_Glass')
    W = LOBBY_W - 0.1
    y_in = -30.585
    # vestibule at the entrance landing level behind the three portico doors
    ls.box(-W, y_in, FFL[1], W, VEST_Y, VEST_Z, 'marble')
    # centre flight down to the 1st floor: 9 risers, 8 treads of 0.30 (solid below)
    n1 = 9
    r1 = (VEST_Z - FFL[1]) / n1
    for k in range(n1 - 1):
        ls.box(-FLIGHT_X, VEST_Y + k * 0.30, FFL[1], FLIGHT_X, VEST_Y + (k + 1) * 0.30, VEST_Z - (k + 1) * r1,
               'marble')
    y_foot = VEST_Y + (n1 - 1) * 0.30
    # side flights up to the 2nd floor: 12 risers, 11 treads, the top riser on the slab edge (solid below)
    n2 = 12
    r2, t2 = (FFL[2] - VEST_Z) / n2, (LOBBY_TOP - VEST_Y) / (n2 - 1)
    for s in (-1, 1):
        a, b = sorted((s * STRINGER_X, s * W))
        for k in range(n2 - 1):
            ls.box(a, VEST_Y + k * t2, FFL[1], b, VEST_Y + (k + 1) * t2, VEST_Z + (k + 1) * r2, 'marble')
        # marble stringer wall between the flights, top 0.95 above the side-flight nosings, dark stone cap
        x0 = FLIGHT_X if s > 0 else -STRINGER_X
        Face('x', x0, 1).prism(ls, [(VEST_Y, FFL[1]), (LOBBY_TOP, FFL[1]), (LOBBY_TOP, FFL[2] + 0.95),
                                    (VEST_Y, VEST_Z + 0.95)], 0.0, STRINGER_X - FLIGHT_X, 'marble')
        Face('x', x0 - 0.02, 1).prism(ls, [(VEST_Y, VEST_Z + 0.95), (LOBBY_TOP, FFL[2] + 0.95),
                                           (LOBBY_TOP, FFL[2] + 1.0), (VEST_Y, VEST_Z + 1.0)],
                                      0.0, STRINGER_X - FLIGHT_X + 0.04, 'marble_dark')
        # wall handrails: side flight on both of its walls (outer one stops at the void pier), centre flight
        ye = -24.05
        ze = VEST_Z + 0.9 + (ye - VEST_Y) * (FFL[2] - VEST_Z) / (LOBBY_TOP - VEST_Y)
        ls.beam((s * (W - 0.07), VEST_Y, VEST_Z + 0.9), (s * (W - 0.07), ye, ze), 0.05, 0.05, 'steel')
        xr = s * (STRINGER_X + 0.07)
        ls.beam((xr, VEST_Y, VEST_Z + 0.9), (xr, LOBBY_TOP, FFL[2] + 0.9), 0.05, 0.05, 'steel')
        xr = s * (FLIGHT_X - 0.07)
        ls.beam((xr, VEST_Y, VEST_Z + 0.9), (xr, y_foot, FFL[1] + r1 + 0.9), 0.05, 0.05, 'steel')
        # bronze busts (Brown, Negishi) on grey pedestals against the wall under WTHR 200, facing the foot of
        # the centre flight across 1S01/1H01 (interior_layout.md 6), each before a reeded glass screen with
        # mosaic edge strips (Commons photo 2; exact positions ESTIMATE)
        bust(lb, lb, s * 1.4, -18.05, -s * math.radians(15.0), FFL[1])
        xa, xb = sorted((s * 0.5, s * 2.3))
        gl.box(xa, -17.49, FFL[1] + 0.1, xb, -17.46, FFL[1] + 2.4, 'glass_reeded')
        for (xs0, xs1) in ((xa - 0.14, xa), (xb, xb + 0.14)):
            lb.box(xs0, -17.51, FFL[1], xs1, -17.455, FFL[1] + 2.5, 'mosaic')
        # square stone piers at the two ends of the void balustrade (interior_layout.md 6)
        pa, pb = sorted((s * 2.55, s * 3.05))
        lb.box(pa, LOBBY_TOP, FFL[1], pb, LOBBY_TOP + 0.5, CEIL[2] - 0.005, 'marble_dark')
    lb.box(-0.30, -17.49, FFL[1] + 0.35, 0.30, -17.465, FFL[1] + 2.45, 'banner_blue')   # banner between the busts
    # glass balustrade on the 2nd-floor edge above the centre flight
    gl.box(-FLIGHT_X, LOBBY_TOP - 0.03, FFL[2], FLIGHT_X, LOBBY_TOP - 0.01, FFL[2] + 1.05, 'glass')
    lb.box(-FLIGHT_X, LOBBY_TOP - 0.05, FFL[2] + 1.05, FLIGHT_X, LOBBY_TOP + 0.01, FFL[2] + 1.10, 'steel')
    # glazed vestibule screen with three pairs of glass doors
    zt = VEST_Z + 2.6
    gl.poly([(-W, SCREEN_Y, VEST_Z), (W, SCREEN_Y, VEST_Z), (W, SCREEN_Y, zt), (-W, SCREEN_Y, zt)], 'glass',
            (0, 1, 0))
    for x in (-W, -4.4, -3.5, -2.6, -1.6, 0.0, 1.6, 2.6, 3.5, 4.4, W):
        lb.box(x - 0.04, SCREEN_Y - 0.05, VEST_Z, x + 0.04, SCREEN_Y + 0.05, zt, 'frame')
    for (za, zb) in ((VEST_Z, VEST_Z + 0.10), (VEST_Z + 2.15, VEST_Z + 2.23), (zt - 0.08, zt)):
        lb.box(-W, SCREEN_Y - 0.05, za, W, SCREEN_Y + 0.05, zb, 'frame')
    for xm in (-3.5, 0.0, 3.5):
        for dx in (-0.14, 0.14):
            for dy in (-0.09, 0.09):
                lb.box(xm + dx - 0.015, SCREEN_Y + dy - 0.015, VEST_Z + 0.85, xm + dx + 0.015,
                       SCREEN_Y + dy + 0.015, VEST_Z + 1.75, 'steel')
    # lobby side walls (double height). 2nd floor: a counter-height portal from the Commons study bar (east)
    # and a parapet portal plus a doorway from the 281 lounge (west) onto the void (Commons photos 1 and 3).
    # West parapet: cap ~1.20, reeded band to the rail at ~1.45-1.48 (Commons photo 1 geometry, r02)
    for s in (-1, 1):
        sill = 0.95 if s == COUNTER_SIDE else 1.20
        ents = [(-29.9, -24.1, sill, PORTAL_HEAD, 'open')]
        ents += [D(-22.5)] if s == COUNTER_SIDE else [(-23.4, -22.4, 0.0, DOOR_H, 'open')]
        thin_wall(lb, 'x', s * LOBBY_W, y_in, -20.075, FFL[1] - 0.02, CEIL[2], FFL[2], ents, mat='plaster_warm',
                  t=0.2, leaf=lb, glass=gl)
        x0 = s * W
        xa, xb = sorted((x0, x0 - s * 0.03))
        # dark veined stone cladding on the lobby faces (up to the portal sill), full-height piers at the void
        lb.box(xa, y_in, FFL[1], xb, LOBBY_TOP, FFL[2] + sill, 'marble_dark')
        lb.box(xa, LOBBY_TOP, FFL[1], xb, -20.075, CEIL[1], 'marble_dark')
        xp0, xp1 = sorted((x0, x0 - s * 0.09))
        for (ya, yb) in ((y_in, y_in + 0.6), (-24.0, -23.4)):
            lb.box(xp0, ya, FFL[1], xp1, yb, CEIL[2] - 0.5, 'marble_dark')
        # light fascia lip over the portal head; 2nd-floor stone wainscot north of the void pier
        xf0, xf1 = sorted((x0, x0 - s * 0.05))
        lb.box(xf0, -29.9, FFL[2] + PORTAL_HEAD, xf1, -24.1, FFL[2] + PORTAL_HEAD + 0.10, 'ceiling')
        lb.box(xa, -21.98 if s == COUNTER_SIDE else -22.38, FFL[2], xb, -20.075, FFL[2] + 0.85, 'marble_dark')
        if s != COUNTER_SIDE:
            # west portal: stone sill cap and a reeded glass parapet band on steel posts
            xw = s * LOBBY_W
            xc0, xc1 = sorted((s * (LOBBY_W - 0.13), s * (LOBBY_W + 0.13)))
            lb.box(xc0, -29.9, FFL[2] + sill, xc1, -24.1, FFL[2] + sill + 0.04, 'marble_dark')
            gl.box(xw - 0.01, -29.9, FFL[2] + sill + 0.04, xw + 0.01, -24.1, FFL[2] + sill + 0.25, 'glass_reeded')
            lb.box(xw - 0.02, -29.9, FFL[2] + sill + 0.25, xw + 0.02, -24.1, FFL[2] + sill + 0.28, 'steel')
            for yp in (-29.85, -27.0, -24.15):
                lb.box(xw - 0.02, yp - 0.02, FFL[2] + sill + 0.04, xw + 0.02, yp + 0.02, FFL[2] + sill + 0.25,
                       'steel')
    # bronze dedication plaque and directory board on the vestibule walls (proud of the stone cladding)
    lb.box(-W + 0.03, -29.6, 1.9, -W + 0.05, -28.4, 2.7, 'bronze')
    lb.box(W - 0.05, -29.8, 1.6, W - 0.03, -28.2, 2.8, 'wood_panel')
    # stepped white ceiling over the entrance volume (two 0.25 m steps) with warm cove-light lines
    lt = B('WTHR2_Lobby_Lights')
    cf = B('WTHR2_Lobby_Coffer')
    zc = CEIL[2] - 0.005
    xa, xb, ya, yb = -W, W, y_in, -20.075
    for k, (inset, dz) in enumerate(((0.0, 0.50), (0.75, 0.25))):
        x0, x1, y0, y1 = xa + inset, xb - inset, ya + inset, yb - inset
        w = 0.75
        for (bx0, by0, bx1, by1) in ((x0, y0, x1, y0 + w), (x0, y1 - w, x1, y1), (x0, y0 + w, x0 + w, y1 - w),
                                     (x1 - w, y0 + w, x1, y1 - w)):
            cf.box(bx0, by0, zc - dz, bx1, by1, zc, 'ceiling')
        zl = zc - dz + 0.02
        xi0, xi1, yi0, yi1 = x0 + w + 0.005, x1 - w - 0.005, y0 + w + 0.005, y1 - w - 0.005
        lt.poly([(xi0, yi0, zl), (xi1, yi0, zl), (xi1, yi0, zl + 0.05), (xi0, yi0, zl + 0.05)], 'cove_light', (0, 1, 0))
        lt.poly([(xi0, yi1, zl), (xi1, yi1, zl), (xi1, yi1, zl + 0.05), (xi0, yi1, zl + 0.05)], 'cove_light', (0, -1, 0))
        lt.poly([(xi0, yi0, zl), (xi0, yi1, zl), (xi0, yi1, zl + 0.05), (xi0, yi0, zl + 0.05)], 'cove_light', (1, 0, 0))
        lt.poly([(xi1, yi0, zl), (xi1, yi1, zl), (xi1, yi1, zl + 0.05), (xi1, yi0, zl + 0.05)], 'cove_light', (-1, 0, 0))
    # glass cylinder pendants on long stems around the sculpture (hung from the central ceiling field)
    for x in (-3.0, 3.0):
        for y in (-28.6, -26.3, -24.0, -21.8):
            lt.cyl(x, y, 5.0, zc, 0.006, 'steel', 6)
            lt.cyl(x, y, 4.62, 4.66, 0.075, 'steel', 12)
            lt.cyl(x, y, 4.66, 5.0, 0.07, 'pendant_glow', 12)
            lt.cyl(x, y, 5.0, 5.03, 0.075, 'steel', 12)


# ---------------------------------------------------------------------------------------------- WTHR 200

def hall_row_y(i, x):
    R = H_CY + 1.0 + i * 0.93125
    return H_CY - math.sqrt(R * R - x * x)


def hall_row_z(i):
    return FFL[1] + (i + 1) * (FFL[2] - FFL[1]) / H_ROWS


def build_hall200(B):
    x0, y0, x1, y1 = HALL
    tf = B('WTHR2_Hall200_Tiers')
    tf.box(HALL_X[0], HALL_X[1], ZB, HALL_X[2], HALL_X[3], FFL[1], 'vinyl')
    zp = FFL[1] + 0.15
    tf.box(x0, 0.7, FFL[1], x1, y1, zp, 'oak')                                   # lecture platform
    xs = [x0 + (x1 - x0) * k / 16.0 for k in range(17)]
    for i in range(H_ROWS):
        z = hall_row_z(i)
        zq = FFL[1] if i == 0 else hall_row_z(i - 1)
        for k in range(16):
            xa, xb = xs[k], xs[k + 1]
            fa, fb = hall_row_y(i, xa), hall_row_y(i, xb)
            if i < H_ROWS - 1:
                ba, bb = hall_row_y(i + 1, xa), hall_row_y(i + 1, xb)
            else:
                ba = bb = y0
            tf.poly([(xa, ba, z), (xb, bb, z), (xb, fb, z), (xa, fa, z)], 'carpet', (0, 0, 1))
            tf.poly([(xa, fa, zq), (xb, fb, zq), (xb, fb, z), (xa, fa, z)], 'wood_panel', (0, 1, 0))
    # fixed seats with continuous writing desks, three blocks and two radial aisles in line with the doors
    st = B('WTHR2_Hall200_Seating')
    for i in range(H_ROWS - 1):
        z = hall_row_z(i)
        R = H_CY + 1.0 + i * 0.93125
        for (xa, xb) in ((-9.2, -4.9), (-3.7, 3.7), (4.9, 9.2)):
            n = int((xb - xa) / 0.55)
            s0 = xa + (xb - xa - n * 0.55) / 2.0 + 0.275
            for j in range(n):
                xsj = s0 + j * 0.55
                fy = hall_row_y(i, xsj)
                b = (xsj / R, (fy - H_CY) / R)
                t = (-b[1], b[0])
                pbox(st, xsj, fy, t, b, -0.275, 0.275, 0.05, 0.35, z + 0.70, z + 0.73, 'oak')
                pbox(st, xsj, fy, t, b, -0.275, 0.275, 0.05, 0.08, z, z + 0.70, 'wood_panel')
                pbox(st, xsj, fy, t, b, -0.23, 0.23, 0.50, 0.88, z + 0.40, z + 0.46, 'seat_fabric')
                pbox(st, xsj, fy, t, b, -0.23, 0.23, 0.84, 0.90, z + 0.46, z + 0.95, 'seat_fabric')
                pbox(st, xsj, fy, t, b, -0.03, 0.03, 0.62, 0.80, z, z + 0.40, 'steel')
    # lecture bench, lectern, boards, projection screen, fume hoods on the side walls
    fr = B('WTHR2_Hall200_Front')
    fr.box(-4.0, 2.1, zp, 4.0, 3.0, zp + 0.86, 'casework')
    fr.box(-4.05, 2.05, zp + 0.86, 4.05, 3.05, zp + 0.90, 'phenolic')
    fr.box(-4.0, 2.06, zp + 0.02, 4.0, 2.10, zp + 0.84, 'wood_panel')
    fr.box(-0.35, 2.35, zp + 0.90, 0.35, 2.80, zp + 0.905, 'steel')
    fr.cyl(0.0, 2.9, zp + 0.90, zp + 1.25, 0.015, 'steel', 8)
    fr.box(5.0, 2.2, zp, 5.6, 2.8, zp + 1.10, 'oak')
    fn = Face('y', y1, -1)
    for (a, b) in ((-6.4, -2.2), (-2.1, 2.1), (2.2, 6.4)):
        fn.box(fr, a, b, 0.0, 0.04, 0.35, 2.55, 'chalkboard')
    fn.box(fr, -6.5, 6.5, 0.0, 0.05, 2.55, 2.62, 'oak')
    fn.box(fr, -6.5, 6.5, 0.0, 0.12, 0.31, 0.35, 'oak')
    fn.box(fr, -4.5, 4.5, 0.0, 0.02, 3.40, 7.40, 'screen')
    fn.box(fr, -4.7, 4.7, 0.0, 0.16, 7.40, 7.58, 'frame')
    for f in (Face('x', x1, -1), Face('x', x0, 1)):
        fume_hood((fr, fr, fr, fr), f, 2.0, 3.8, zp)
    # projection booth at the back centre (on the cross aisle)
    zb = FFL[2]
    fr.box(-1.3, y0, zb, 1.3, -15.95, zb + 1.0, 'wood_panel')
    fr.box(-1.3, y0, zb + 1.6, 1.3, -15.95, zb + 2.1, 'wood_panel')
    for (a, b) in ((-1.3, -1.2), (1.2, 1.3)):
        fr.box(a, y0, zb + 1.0, b, -15.95, zb + 1.6, 'wood_panel')
    B('WTHR2_Interior_Glass').poly([(-1.2, -15.97, zb + 1.0), (1.2, -15.97, zb + 1.0), (1.2, -15.97, zb + 1.6),
                                    (-1.2, -15.97, zb + 1.6)], 'glass', (0, 1, 0))
    # suspended plaster ceiling with light panels (ESTIMATE: 8.8 m; the roof deck is at 11.3)
    cl = B('WTHR2_Hall200_Ceiling')
    zc = 8.8
    cl.box(x0, y0, zc, x1, y1, zc + 0.1, 'ceiling')
    for cx in (-6.75, -2.25, 2.25, 6.75):
        for cy in (-14.5, -11.0, -7.5, -4.0, -0.5, 3.0):
            cl.poly([(cx - 0.6, cy - 0.6, zc - 0.01), (cx + 0.6, cy - 0.6, zc - 0.01),
                     (cx + 0.6, cy + 0.6, zc - 0.01), (cx - 0.6, cy + 0.6, zc - 0.01)], 'light_panel', (0, 0, -1))


# ---------------------------------------------------------------------------------------------- WTHR 120 / 160

def table_room(acc, ch, x_rows, y_spans, zf):
    """Rows of 0.6 m tables facing west with chairs on their east side."""
    for xt in x_rows:
        for (ya, yb) in y_spans:
            acc.box(xt, ya, zf + 0.72, xt + 0.6, yb, zf + 0.75, 'oak')
            for yl in (ya + 0.05, (ya + yb) / 2.0 - 0.02, yb - 0.09):
                for xl in (xt + 0.05, xt + 0.51):
                    acc.box(xl, yl, zf, xl + 0.04, yl + 0.04, zf + 0.72, 'steel')
            nseat = int((yb - ya) / 0.6)
            for j in range(nseat):
                chair(ch, ch, ch, xt + 0.85, ya + (yb - ya - nseat * 0.6) / 2.0 + 0.3 + 0.6 * j, 'W', zf)


def board_wall(acc, face, u0, u1, zf):
    face.box(acc, u0, u1, 0.0, 0.03, zf + 0.9, zf + 2.15, 'chalkboard')
    face.box(acc, u0 - 0.1, u1 + 0.1, 0.0, 0.10, zf + 0.86, zf + 0.9, 'oak')


def build_room120(B):
    zf = FFL[1]
    acc = B('WTHR2_Room120')
    ch = B('WTHR2_Room120_Chairs')
    board_wall(acc, Face('x', 12.575 + PT / 2, 1), -13.6, -4.4, zf)
    acc.box(13.2, -11.0, zf, 14.0, -6.5, zf + 0.86, 'casework')
    acc.box(13.15, -11.05, zf + 0.86, 14.05, -6.45, zf + 0.90, 'phenolic')
    table_room(acc, ch, [15.0 + 1.3 * k for k in range(8)], ((-16.5, -10.5), (-9.5, -3.5)), zf)
    # lecture room under the west court (OEP: WTHR 160/172 are 1st-floor lecture rooms; position ESTIMATE)
    acc = B('WTHR2_Room160')
    board_wall(acc, Face('x', -26.95 + PT / 2, 1), -13.3, -6.7, zf)
    acc.box(-26.1, -11.4, zf, -25.3, -8.6, zf + 0.86, 'casework')
    acc.box(-26.15, -11.45, zf + 0.86, -25.25, -8.55, zf + 0.90, 'phenolic')
    table_room(acc, ch, [-24.4 + 1.3 * k for k in range(7)], ((-16.6, -10.6), (-9.6, -3.6)), zf)


# ---------------------------------------------------------------------------------------------- Leighty Commons

def build_commons(B):
    zf = FFL[2]
    cc = B('Leighty_Commons_CafeCounter')                    # Catalyst Cafe: front counter and back bar
    cc.box(11.6, -26.5, zf, 12.3, -21.5, zf + 1.02, 'oak')
    cc.box(11.5, -26.6, zf + 1.02, 12.35, -21.4, zf + 1.07, 'marble')
    cc.box(13.2, -26.4, zf, 13.76, -21.6, zf + 0.88, 'casework')
    cc.box(13.15, -26.45, zf + 0.88, 13.76, -21.55, zf + 0.92, 'marble')
    cc.box(13.3, -25.4, zf + 0.92, 13.7, -24.6, zf + 1.45, 'steel')          # espresso machine
    cc.box(13.3, -23.2, zf + 0.92, 13.7, -22.6, zf + 1.75, 'steel')          # cooler
    sg = B('Leighty_Commons_CafeSign')
    sg.box(13.70, -26.2, zf + 1.25, 13.76, -21.8, zf + 2.75, 'teal')
    sg.box(13.66, -25.9, zf + 2.0, 13.70, -22.1, zf + 2.6, 'accent_green')
    stl = B('Leighty_Commons_CafeStool')
    for y in (-25.6, -24.8, -24.0, -23.2, -22.4):
        stl.cyl(11.15, y, zf, zf + 0.03, 0.22, 'steel', 12)
        stl.cyl(11.15, y, zf + 0.03, zf + 0.74, 0.025, 'steel', 8)
        stl.cyl(11.15, y, zf + 0.74, zf + 0.79, 0.19, 'oak', 12)
    tb, tl = B('Leighty_Commons_StudyTable'), B('Leighty_Commons_TableLeg')
    cs, cbk, clg = B('Leighty_Commons_ChairSeat'), B('Leighty_Commons_ChairBack'), B('Leighty_Commons_ChairLeg')
    for xc in (7.7, 9.85):                                   # clear of the study-bar chairs

        for yc in (-22.6, -25.4, -28.2):
            tb.box(xc - 0.6, yc - 0.4, zf + 0.72, xc + 0.6, yc + 0.4, zf + 0.75, 'oak')
            for sx in (-1, 1):
                for sy in (-1, 1):
                    tl.box(xc + sx * 0.52 - 0.02, yc + sy * 0.32 - 0.02, zf, xc + sx * 0.52 + 0.02,
                           yc + sy * 0.32 + 0.02, zf + 0.72, 'steel')
            for dx in (-0.3, 0.3):
                chair(cs, cbk, clg, xc + dx, yc + 0.68, 'S', zf, 'accent_green')
                chair(cs, cbk, clg, xc + dx, yc - 0.68, 'N', zf, 'accent_green')
    # study bar on the lobby portal (Commons photo 1): desk-height stone counter, a raised dark ledge with
    # white power outlets on its riser, a reeded glass divider on steel posts on the wall line, lime chairs
    sb = B('Leighty_Commons_StudyBar')
    gl = B('WTHR2_Interior_Glass')
    xw = LOBBY_W + 0.1                                       # Commons face of the lobby wall
    sb.box(xw, -29.9, zf + 0.74, xw + 0.75, -24.1, zf + 0.78, 'counter_stone')
    for yp in (-29.8, -27.0, -24.2):
        sb.box(xw + 0.68, yp - 0.02, zf, xw + 0.72, yp + 0.02, zf + 0.74, 'steel')
    sb.box(xw, -29.9, zf + 0.78, xw + 0.2, -24.1, zf + 0.95, 'casework')
    sb.box(LOBBY_W - 0.13, -29.9, zf + 0.95, xw + 0.2, -24.1, zf + 0.98, 'phenolic')
    gl.box(LOBBY_W - 0.01, -29.9, zf + 0.98, LOBBY_W + 0.01, -24.1, zf + 1.45, 'glass_reeded')
    sb.box(LOBBY_W - 0.02, -29.9, zf + 1.45, LOBBY_W + 0.02, -24.1, zf + 1.48, 'steel')
    for yp in (-29.85, -28.4, -27.0, -25.55, -24.15):
        sb.box(LOBBY_W - 0.02, yp - 0.02, zf + 0.98, LOBBY_W + 0.02, yp + 0.02, zf + 1.45, 'steel')
    for k in range(7):
        y = -29.3 + 0.8 * k
        sb.box(xw + 0.2, y - 0.05, zf + 0.83, xw + 0.21, y + 0.05, zf + 0.90, 'label_white')
        chair(cs, cbk, clg, xw + 1.15, y, 'W', zf, 'accent_green')
    # charging cubbies on the east wall (the lobby wall now holds the study-bar portal)
    cb, cd, chd = B('Leighty_Commons_ChargingCubbies'), B('Leighty_Commons_CubbyDoor'), B('Leighty_Commons_CubbyHandle')
    xf = 13.362
    cb.box(xf, -30.0, zf, 13.762, -27.4, zf + 1.65, 'casework')
    for r in range(3):
        for j in range(3):
            ya, za = -29.95 + j * 0.85, zf + 0.15 + (2 - r) * 0.5
            cd.box(xf - 0.02, ya, za, xf, ya + 0.8, za + 0.45, 'teal')
            chd.box(xf - 0.05, ya + 0.14, za + 0.17, xf - 0.02, ya + 0.18, za + 0.30, 'steel')
    # Catalyst Cafe finishes (Commons photos 4 and 6): teal back wall, mosaic backsplash, reeded glass counter
    # front and a wood-slat canopy on two steel bearers hung from the ceiling
    cf = B('Leighty_Commons_CafeFinish')
    cf.box(13.752, -27.3, zf + 0.92, 13.762, -20.2, zf + 3.4, 'teal')
    cf.box(13.745, -26.4, zf + 0.92, 13.752, -21.6, zf + 1.25, 'mosaic')
    gl.box(11.56, -26.4, zf + 0.08, 11.6, -21.6, zf + 0.98, 'glass_reeded')
    for k in range(22):
        y = -26.9 + k * 0.27
        cf.box(11.1, y, zf + 3.0, 13.74, y + 0.07, zf + 3.08, 'oak')
    for xh in (11.35, 13.45):
        cf.box(xh - 0.03, -26.95, zf + 3.08, xh + 0.03, -21.1, zf + 3.14, 'steel')
        for yh in (-26.5, -24.0, -21.5):
            cf.cyl(xh, yh, zf + 3.14, CEIL[2], 0.006, 'steel', 6)
    build_display_wall(B, zf)
    build_booths(B, zf)


def disp_y(x):
    """Front face of the curved 2H01 display wall (plan parabola bulging south from the hall wall)."""
    xm, hw = (DISP_X0 + DISP_X1) / 2.0, (DISP_X1 - DISP_X0) / 2.0
    return -17.50 - DISP_SAG * (1.0 - ((x - xm) / hw) ** 2)


def disp_angle(x):
    """Plan angle (rad) of the display tangent at x; the outward normal is (sin a, -cos a)."""
    xm, hw = (DISP_X0 + DISP_X1) / 2.0, (DISP_X1 - DISP_X0) / 2.0
    return math.atan(2.0 * DISP_SAG * (x - xm) / (hw * hw))


def build_display_wall(B, zf):
    """Multimedia display in 2H01 (interior_layout.md 6): a curved wall of backlit blue discs between the two
    WTHR 200 doors (HALL_DOORS_S), a central screen, the title in glowing letters (fonts), door plaques."""
    md, ds = B('Leighty_Commons_MultimediaDisplay'), B('Leighty_Commons_DisplayScreen')
    za, zb = zf + 0.3, zf + 3.1
    n = 16
    xs = [DISP_X0 + (DISP_X1 - DISP_X0) * k / n for k in range(n + 1)]
    for k in range(n):
        xa, xb = xs[k], xs[k + 1]
        ya, yb = disp_y(xa), disp_y(xb)
        L = math.hypot(xb - xa, yb - ya)
        ix, iy = -(yb - ya) / L * 0.06, (xb - xa) / L * 0.06          # inward, toward the hall wall
        md.obox((xa, ya, za), (xb - xa, yb - ya, 0.0), (ix, iy, 0.0), (0.0, 0.0, zb - za), 'display_blue')
    # backlit disc grid; the central panel (screen and two title lines) is left clear
    xm = (DISP_X0 + DISP_X1) / 2.0
    r = 0.11
    for i in range(21):
        x = DISP_X0 + 0.2 + 0.3 * i
        a = disp_angle(x)
        tx, ty, nx, ny = math.cos(a), math.sin(a), math.sin(a), -math.cos(a)
        cx, cy = x + 0.004 * nx, disp_y(x) + 0.004 * ny
        for j in range(9):
            z = zf + 0.45 + 0.3 * j
            if abs(x - xm) < 1.5 and z > zf + 0.95:
                continue
            pts = [(cx + r * math.cos(t) * tx, cy + r * math.cos(t) * ty, z + r * math.sin(t))
                   for t in [2.0 * math.pi * q / 8.0 for q in range(8)]]
            ds.poly(pts, 'disc_glow', (nx, ny, 0.0))
    # central screen in a dark bezel
    y0 = disp_y(xm)
    md.box(xm - 1.05, y0 - 0.04, zf + 1.05, xm + 1.05, y0 + 0.02, zf + 2.25, 'frame')
    ds.poly([(xm - 1.0, y0 - 0.041, zf + 1.1), (xm + 1.0, y0 - 0.041, zf + 1.1), (xm + 1.0, y0 - 0.041, zf + 2.2),
             (xm - 1.0, y0 - 0.041, zf + 2.2)], 'display', (0, -1, 0))
    # room plaques beside the two hall doors (text: fonts DisplaySubtitle_-6 / _6)
    for xc in DOOR_PLAQUE_X:
        md.box(xc - 0.17, -17.50, zf + 1.44, xc + 0.17, -17.45, zf + 1.60, 'frame')


def build_booths(B, zf):
    """Four high-back booth seats with small round tables on the hall wall between the east WTHR 200 door
    and the lift (interior_layout.md 6, 2H01; sizes ESTIMATE)."""
    bo = B('Leighty_Commons_Booths')
    f = Face('y', -17.45, -1)                                # d grows south into 2H01
    for k in range(4):
        u0 = 6.0 + 0.95 * k
        u1 = u0 + 0.9
        f.box(bo, u0, u1, 0.0, 0.12, zf, zf + 1.40, 'booth_grey')                  # high back
        f.box(bo, u0 + 0.06, u1 - 0.06, 0.12, 0.15, zf + 0.62, zf + 1.30, 'teal')   # upholstered back panel
        f.box(bo, u0 + 0.05, u1 - 0.05, 0.12, 0.62, zf, zf + 0.42, 'booth_grey')    # seat base
        f.box(bo, u0 + 0.05, u1 - 0.05, 0.12, 0.60, zf + 0.42, zf + 0.50, 'teal')   # seat cushion
        for uw in (u0, u1 - 0.05):
            f.box(bo, uw, uw + 0.05, 0.12, 0.70, zf, zf + 1.25, 'booth_grey')     # side wings
        p = f.p((u0 + u1) / 2.0, 1.05, 0.0)
        bo.cyl(p[0], p[1], zf + 0.72, zf + 0.75, 0.28, 'oak', 16)                 # round table
        bo.cyl(p[0], p[1], zf + 0.02, zf + 0.72, 0.03, 'steel', 8)
        bo.cyl(p[0], p[1], zf, zf + 0.02, 0.2, 'steel', 12)


def place_font(name, pos, theta_deg, width, height, mat):
    ob = bpy.data.objects.get(name)
    if ob is None or ob.type != 'FONT':
        log('font object missing:', name)
        return
    ob.parent = bpy.data.objects[ROOT]
    ob.matrix_parent_inverse = Matrix.Identity(4)
    cu = ob.data
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    cu.materials.clear()
    cu.materials.append(M(mat))
    ob.rotation_mode = 'XYZ'
    ob.rotation_euler = (math.pi / 2.0, 0.0, math.radians(theta_deg) + THETA)
    ob.scale = (1.0, 1.0, 1.0)
    ob.location = to_local(pos)
    bpy.context.view_layer.update()
    dx, dy = ob.dimensions.x, ob.dimensions.y
    s = min(width / dx, height / dy) if dx > 1e-6 and dy > 1e-6 else 0.1
    ob.scale = (s, s, s)
    log('font', name, repr(cu.body), 'scale %.4f' % s)


def set_font_body(name, body):
    ob = bpy.data.objects.get(name)
    if ob is not None and ob.type == 'FONT':
        ob.data.body = body


def relocate_commons_fonts():
    zf = FFL[2]
    place_font('Leighty_Commons_CafeLabel_9', (13.64, -24.0, zf + 2.3), -90.0, 3.4, 0.42, 'label_white')
    for k in range(1, 10):
        r, j = (k - 1) // 3, (k - 1) % 3
        ya, za = -29.95 + j * 0.85, zf + 0.15 + (2 - r) * 0.5
        place_font('Leighty_Commons_CubbyNumber_%d' % k, (13.335, ya + 0.68, za + 0.36), -90.0, 0.10,
                   0.07, 'label_white')
    # display title in two lines over the central screen (the wall curve is tangent to the text at its centre)
    xm = (DISP_X0 + DISP_X1) / 2.0
    yt = disp_y(xm) - 0.012
    for key, body, zt in (('-6', 'Shaping the Future', zf + 2.72), ('6', 'Through Chemistry', zf + 2.44)):
        set_font_body('Leighty_Commons_DisplayTitle_' + key, body)
        place_font('Leighty_Commons_DisplayTitle_' + key, (xm, yt, zt), 0.0, 2.8, 0.24, 'letter_green')
    for key, xc in zip(('-6', '6'), DOOR_PLAQUE_X):
        set_font_body('Leighty_Commons_DisplaySubtitle_' + key, 'WTHR 200')
        place_font('Leighty_Commons_DisplaySubtitle_' + key, (xc, -17.505, zf + 1.52), 0.0, 0.28, 0.08,
                   'label_white')
    # building name on the directory board in the vestibule (facing west)
    xd = LOBBY_W - 0.1 - 0.053
    set_font_body('Leighty_Commons_DisplayTitle_0', 'WETHERILL LABORATORY OF CHEMISTRY')
    place_font('Leighty_Commons_DisplayTitle_0', (xd, -29.0, 2.62), -90.0, 1.45, 0.10, 'label_white')
    set_font_body('Leighty_Commons_DisplaySubtitle_0', 'DEPARTMENT OF CHEMISTRY')
    place_font('Leighty_Commons_DisplaySubtitle_0', (xd, -29.0, 2.45), -90.0, 1.2, 0.07, 'label_white')


def hang_sculpture():
    """Caffeine-molecule light sculpture: re-hung in the double-height entrance volume, 0.75 scale."""
    M4 = (Matrix.Translation(to_local((0.0, -27.2, 5.65))) @ Matrix.Rotation(THETA, 4, 'Z') @
          Matrix.Scale(0.75, 4) @ Matrix.Translation((0.0, 0.0, -5.6)))
    objs = [o for o in bpy.data.objects if o.name.startswith('Leighty_Commons_Molecular')]
    apply_world(objs, M4)
    n = len(objs)
    for o in objs:
        for ms in o.material_slots:
            m = ms.material
            if m is None or m.node_tree is None:
                continue
            for nd in m.node_tree.nodes:
                for nm in ('Emission Strength', 'Strength'):
                    s = nd.inputs.get(nm)
                    if s is not None and isinstance(getattr(s, 'default_value', None), float) and s.default_value > 1.0:
                        s.default_value = 1.0
    log('sculpture objects re-hung:', n)
