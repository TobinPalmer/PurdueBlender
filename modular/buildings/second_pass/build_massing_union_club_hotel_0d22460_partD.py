"""Union Club Hotel second pass, builder part D: the porte-cochere (from r02).

Research-local metres, z = 0 at the porte drive (pier base). Plan positions are measured from the
city GIS ring (outer pier faces y 11.08 / 17.71, east face x 40.71). Heights are photo estimates
(DD33 face-on 2012, MARR-EXT-02 2020, MARR-EXT-01) scaled to the LiDAR eave/ridge heights; the
flagpole lean and the flags are estimates (see change_log.md, r02).
"""
import math

import bmesh
from mathutils import Matrix, Vector

PY0, PY1, PXE, PXW, PW = 11.08, 17.71, 40.71, 33.0, 0.72
PYC = (PY0 + PY1) / 2            # 14.395
HALF = (PY1 - PY0) / 2           # 3.315
LINTEL = (2.87, 3.08)            # east lintel (clear opening 2.87)
BAND2 = (4.26, 0.18)
EAVE = 5.14                      # gable eave band 4.98-5.14 = beam caps
APEX = 7.68                      # gable apex (coping top ~7.88)
RIDGE = 7.50
ROOF_EAVE = 5.28                 # slate top at the eave edge: the 0.14 slab edge sits on the beam cap
BEAM = (4.0, 5.0)                # south / north / west limestone beams
BEAM_D = 0.45
SOFFIT = 4.25
PIER_BAND = (0.65, 0.85)
VEST_BAND = (3.05, 3.30)         # vestibule string course, carried across the inner (west) piers
FLAG_LEAN = 27.0                 # deg from vertical, leaning east (est.: MARR-EXT-02 fit ~32, DD33 ~20)
POLE_LEN = 2.75                  # (est.)
NF = 20                          # flag fly subdivisions (shared by every strip so overlays follow the folds)


def rectp(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def pole(bm, p0, p1, r, seg=12):
    """Closed cylinder from p0 to p1 (3D points)."""
    a, b = Vector(p0), Vector(p1)
    d = b - a
    rot = Vector((0.0, 0.0, 1.0)).rotation_difference(d).to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r,
                          depth=d.length, matrix=Matrix.Translation((a + b) / 2) @ rot)


def ball(bm, c, r):
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=r, matrix=Matrix.Translation(c))


def zscale(ob, zc, f):
    """Stretch a text mesh vertically about z = zc."""
    ob.data.transform(Matrix.Translation((0, 0, zc)) @ Matrix.Diagonal((1.0, 1.0, f, 1.0)) @
                      Matrix.Translation((0, 0, -zc)))


def flag(A, L, name, top, u, kind, hoist=0.91, fly=1.52, breeze=0.22, folds=0.045):
    """Slack flag (MARR-EXT-02, 2020: the three flags hang limp from just below the finials).
    The hoist edge runs down the pole (unit vector u, up the pole) from 0.10 below the top; the fly
    hangs under gravity with a slight northward drift (`breeze`) and soft folds. Flag-local
    coordinates: s along the hoist (0 at the top), f along the fly (0 at the pole).
    kind: 'us' | 'purdue' | 'indiana'. Sizes are the standard 3 x 5 ft flag (est.)."""
    d = Vector((0.0, breeze, -1.0)).normalized()
    nrm = u.cross(d).normalized()
    T = Vector(top) - u * 0.10 + d * 0.03
    bm = bmesh.new()

    def fpt(k, s, off):
        f = fly * k / NF
        w = folds * math.sin(2.0 * math.pi * f / 0.55) * min(1.0, f / 0.25)
        return T - u * s + d * f + nrm * (w + off)

    def strip(s0, s1, k0, k1, mi, off=0.0, both=False):
        for o in ((off, -off) if both else (off,)):
            vs = [(bm.verts.new(fpt(k, s0, o)), bm.verts.new(fpt(k, s1, o))) for k in range(k0, k1 + 1)]
            for i in range(len(vs) - 1):
                fc = bm.faces.new((vs[i][0], vs[i][1], vs[i + 1][1], vs[i + 1][0]))
                fc.material_index = mi

    if kind == 'us':
        h = hoist / 13
        for i in range(13):
            strip(i * h, (i + 1) * h, 0, NF, i % 2)            # stripes run along the (hanging) fly
        strip(0.0, 7 * h, 0, int(0.4 * NF), 2, 0.003, both=True)   # canton
        mats = ['flag_red', 'flag_white', 'flag_navy']
    elif kind == 'purdue':
        strip(0.0, hoist, 0, NF, 0)
        strip(hoist / 3, 2 * hoist / 3, 0, NF, 1, 0.003, both=True)
        mats = ['flag_gold', 'flag_black']
    else:
        strip(0.0, hoist, 0, NF, 0)
        c = hoist / 2
        strip(c - 0.10, c + 0.22, NF // 2 - 1, NF // 2 + 1, 1, 0.003, both=True)   # torch
        strip(c - 0.20, c - 0.10, NF // 2 - 2, NF // 2 + 2, 1, 0.003, both=True)   # flame
        mats = ['flag_blue', 'flag_gold']
    L.add(A, name, bm, mats, uv=None)


def build(A, L, K):
    br = bmesh.new()
    st = bmesh.new()
    # ---- piers: the outer (east) pair carry the east lintel, the inner (west) pair the beam ring
    for y0 in (PY0, PY1 - PW):
        K.bm_prism(br, rectp(PXE - PW, y0, PXE, y0 + PW), 0.0, LINTEL[0])
        K.bm_prism(br, rectp(PXW, y0, PXW + PW, y0 + PW), 0.0, BEAM[0])
        for x0 in (PXE - PW, PXW):
            K.bm_prism(st, rectp(x0 - 0.04, y0 - 0.04, x0 + PW + 0.04, y0 + PW + 0.04), *PIER_BAND)
        # MARR-EXT-02: the vestibule's cream string course continues across the inner piers
        K.bm_prism(st, rectp(PXW, y0 - 0.05, PXW + PW + 0.05, y0 + PW + 0.05), *VEST_BAND)
    # ---- east lintel, wrapping both outer corners
    K.bm_prism(st, rectp(PXE - PW, PY0 - 0.05, PXE + 0.05, PY1 + 0.05), *LINTEL)
    # ---- band 2 carried round the south / north ends of the east wall
    for y0, y1 in ((PY0 - 0.05, PY0 + 0.02), (PY1 - 0.02, PY1 + 0.05)):
        K.bm_prism(st, rectp(PXE - PW, y0, PXE + 0.05, y1), BAND2[0], BAND2[0] + BAND2[1])
    # ---- beams (south one lettered) and their caps (= the gable's eave band, wrapping the corners)
    K.bm_prism(st, rectp(PXW, PY0, PXE - PW, PY0 + BEAM_D), *BEAM)
    K.bm_prism(st, rectp(PXW, PY1 - BEAM_D, PXE - PW, PY1), *BEAM)
    K.bm_prism(st, rectp(PXW, PY0 + BEAM_D, PXW + BEAM_D, PY1 - BEAM_D), *BEAM)
    K.bm_prism(st, rectp(PXW - 0.05, PY0 - 0.05, PXE + 0.05, PY0 + BEAM_D + 0.05), BEAM[1], EAVE)
    K.bm_prism(st, rectp(PXW - 0.05, PY1 - BEAM_D - 0.05, PXE + 0.05, PY1 + 0.05), BEAM[1], EAVE)
    L.add(A, 'PortePiers', br, 'brick')
    L.add(A, 'PorteStone', st, 'stone')
    K.box(A, 'PorteSoffit', rectp(PXW + BEAM_D, PY0 + BEAM_D, PXE - PW, PY1 - BEAM_D), SOFFIT, SOFFIT + 0.06,
          'soffit')
    # ---- roof and the two coped gables
    # r03: SHIEL-EXT (2024) shows the slate starting on top of the beam caps with no drip edge past
    # the cap face (r02 hung a 0.10 m slate overhang over the caps). ov_side 0 puts the slab edge
    # 0.05 behind the cap face at z 5.14-5.28 (LiDAR eave 5.3-5.5).
    L.gable_roof(A, 'Porte', (PXE - 0.3, PYC), (PXW + 0.1, PYC), HALF, ROOF_EAVE, RIDGE, ov_side=0.0)
    L.gable_wall(A, 'PorteE', (PXE, PY0), (PXE, PY1), LINTEL[1], EAVE, APEX, thick=PW,
                 bands=(BAND2, (4.98, 0.16), (6.18, 0.17)))
    # r03: the (6.18, 0.17) course is the limestone band across the east gable triangle: DD33 (2012,
    # face-on) column profile at the gable's left third gives band rows 166-190 px against the eave
    # band top (334 px = 5.14) and the coping apex (-47 px = 7.88), i.e. 139 px/m -> z 6.18-6.35
    # (+-0.08); FLICKR-52518027190 (2022) shows the same band after the 2020 renovation.
    L.gable_wall(A, 'PorteW', (PXW, PY1), (PXW, PY0), BEAM[1], EAVE, APEX, thick=BEAM_D)
    # ---- lettering (2020+: black raised caps on the east gable and the south beam).
    # MARR-EXT-02 (fitted camera): east lettering spans y ~12.38-16.60, caps ~0.33 m, centre z ~3.6;
    # south lettering centre x 37.3, z ~4.42. r03: SHIEL-EXT 2024 (shiel_ext_2024.jpg) shows clear gaps to
    # both lanterns: text span / lantern spacing = 273 / 324 px = 0.84 -> span ~4.15 m between the
    # lanterns at 34.8 / 39.75 (r02 size 0.49 spanned 34.99-39.64 and touched the lantern bodies);
    # caps ~6% of the span (16.5 / 273 px) -> ~0.25 m, so the 0.8 vertical squash is kept. The photo gaps
    # are equal (18 / 19 px), so the text is centred on the lantern midpoint 37.275 (r02 mesh centre sat
    # 0.015 m east of the text origin: inspect_copy x 270.79-275.44 = local 34.99-39.64).
    L.text_mesh(A, 'PorteE_Letters', 'UNION CLUB HOTEL', (PXE + 0.012, PYC, 3.60), (90, 0, 90),
                size=0.45, extrude=0.012, mat='metal', bold=0.014)
    o = L.text_mesh(A, 'PorteS_Letters', 'UNION CLUB HOTEL', (37.26, PY0 - 0.012, 4.42), (90, 0, 0),
                    size=0.435, extrude=0.012, mat='metal', bold=0.012)
    zscale(o, 4.42, 0.8)
    # ---- slim box lanterns on the south beam fascia at both ends of the lettering (z ~4.16-4.63)
    rod = bmesh.new()
    s = 0.25
    for x in (34.8, 39.75):
        yc = PY0 - 0.06 - s / 2
        L.lantern(A, f'PorteLantern{int(x)}', x, yc, 4.13, s, fin=0.06)
        K.bm_prism(rod, rectp(x - 0.025, yc + s / 2, x + 0.025, PY0), 4.45, 4.50)        # bracket arm
        K.bm_prism(rod, rectp(x - 0.06, PY0 - 0.02, x + 0.06, PY0), 4.30, 4.60)          # back plate
    # ---- floodlight under band 2, centred on the east gable
    K.bm_prism(rod, rectp(PXE, PYC - 0.175, PXE + 0.22, PYC + 0.175), 4.04, 4.24)
    L.add(A, 'PorteLampRods', rod, 'metal')
    lens = bmesh.new()
    K.bm_prism(lens, rectp(PXE + 0.22, PYC - 0.145, PXE + 0.226, PYC + 0.145), 4.07, 4.21)
    L.add(A, 'PorteFloodLens', lens, 'lamp', uv=None)
    # ---- three flagpoles on arrowhead brackets (Purdue south, US centre, Indiana north)
    alu = bmesh.new()
    th = math.radians(FLAG_LEAN)
    u = Vector((math.sin(th), 0.0, math.cos(th)))
    tops = []
    for y, zt in ((12.05, 3.60), (PYC, 4.96), (16.70, 3.60)):
        K.bm_profile_extrude(alu, (PXE, y), (0.0, 1.0), (1.0, 0.0), [(-0.13, zt), (0.13, zt), (0.0, zt - 0.46)],
                             0.0, 0.035, 0)
        K.bm_prism(alu, rectp(PXE, y - 0.045, PXE + 0.12, y + 0.045), zt - 0.15, zt - 0.02)   # socket
        b = Vector((PXE + 0.09, y, zt - 0.06))
        top = b + u * POLE_LEN
        pole(alu, b, top, 0.028)
        tops.append(top)
    L.add(A, 'PorteFlagpoles', alu, 'alu', uv=None)
    fin = bmesh.new()
    for tp in tops:
        ball(fin, tp + Vector((0.0, 0.0, 0.05)), 0.055)
    L.add(A, 'PorteFlagFinials', fin, 'alu', uv=None)
    flag(A, L, 'PorteFlagS', tops[0], u, 'purdue')
    flag(A, L, 'PorteFlagC', tops[1], u, 'us')
    flag(A, L, 'PorteFlagN', tops[2], u, 'indiana')
