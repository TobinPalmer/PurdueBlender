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
ROOF_EAVE = 5.20
BEAM = (4.0, 5.0)                # south / north / west limestone beams
BEAM_D = 0.45
SOFFIT = 4.25
PIER_BAND = (0.65, 0.85)
FLAG_LEAN = 27.0                 # deg from vertical, leaning east (est.: MARR-EXT-02 fit ~32, DD33 ~20)
POLE_LEN = 2.75                  # (est.)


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
    """Stretch a text mesh vertically about z = zc (the 2020 slab-serif caps are taller than the
    default font's caps at the same lettering length)."""
    ob.data.transform(Matrix.Translation((0, 0, zc)) @ Matrix.Diagonal((1.0, 1.0, f, 1.0)) @
                      Matrix.Translation((0, 0, -zc)))


def flag(A, L, K, name, top, kind, hoist=0.85, fly=1.40, head=100.0):
    """Flat flag in a vertical plane facing roughly east (normal heading `head`), flying north
    from just below the finial. kind: 'us' | 'purdue' | 'indiana'."""
    n = Vector((math.sin(math.radians(head)), math.cos(math.radians(head))))
    t = Vector((-n.y, n.x))
    o = Vector((top.x, top.y)) + t * 0.035
    z1 = top.z - 0.08
    z0 = z1 - hoist
    bm = bmesh.new()
    if kind == 'us':
        h = hoist / 13
        for i in range(13):
            K.bm_box_oriented(bm, o, t, n, 0.0, fly, z1 - (i + 1) * h, z1 - i * h, -0.004, 0.004, i % 2)
        K.bm_box_oriented(bm, o, t, n, -0.002, 0.4 * fly, z1 - 7 * h, z1 + 0.002, -0.006, 0.006, 2)
        mats = ['flag_red', 'flag_white', 'flag_navy']
    elif kind == 'purdue':
        K.bm_box_oriented(bm, o, t, n, 0.0, fly, z0, z1, -0.004, 0.004, 0)
        K.bm_box_oriented(bm, o, t, n, -0.002, fly + 0.002, z0 + hoist / 3, z1 - hoist / 3, -0.006, 0.006, 1)
        mats = ['flag_gold', 'flag_black']
    else:
        K.bm_box_oriented(bm, o, t, n, 0.0, fly, z0, z1, -0.004, 0.004, 0)
        cx, cz = 0.5 * fly, (z0 + z1) / 2
        K.bm_box_oriented(bm, o, t, n, cx - 0.05, cx + 0.05, cz - 0.22, cz + 0.10, -0.006, 0.006, 1)
        K.bm_box_oriented(bm, o, t, n, cx - 0.10, cx + 0.10, cz + 0.10, cz + 0.20, -0.006, 0.006, 1)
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
    L.gable_roof(A, 'Porte', (PXE - 0.3, PYC), (PXW + 0.1, PYC), HALF, ROOF_EAVE, RIDGE, ov_side=0.15)
    L.gable_wall(A, 'PorteE', (PXE, PY0), (PXE, PY1), LINTEL[1], EAVE, APEX, thick=PW,
                 bands=(BAND2, (4.98, 0.16)))
    L.gable_wall(A, 'PorteW', (PXW, PY1), (PXW, PY0), BEAM[1], EAVE, APEX, thick=BEAM_D)
    # ---- lettering (2020+: black raised slab-serif caps on the east gable and the south beam)
    zc = 3.60
    o = L.text_mesh(A, 'PorteE_Letters', 'UNION CLUB HOTEL', (PXE + 0.012, PYC, zc), (90, 0, 90),
                    size=0.38, extrude=0.012, mat='metal', bold=0.014)
    zscale(o, zc, 1.2)
    xs = (PXW + PW + PXE - PW) / 2
    L.text_mesh(A, 'PorteS_Letters', 'UNION CLUB HOTEL', (xs, PY0 - 0.012, 4.47), (90, 0, 0), size=0.42,
                extrude=0.012, mat='metal', bold=0.012)
    # ---- box lanterns bracketed to the south beam at both ends of the lettering
    rod = bmesh.new()
    s = 0.30
    for x in (34.27, 39.44):
        yc = PY0 - 0.08 - s / 2
        L.lantern(A, f'PorteLantern{int(x)}', x, yc, 4.13, s)
        K.bm_prism(rod, rectp(x - 0.03, yc + s / 2, x + 0.03, PY0), 4.52, 4.58)          # bracket arm
        K.bm_prism(rod, rectp(x - 0.07, PY0 - 0.025, x + 0.07, PY0), 4.40, 4.75)         # back plate
    # ---- floodlight under band 2, centred on the east gable
    K.bm_prism(rod, rectp(PXE, PYC - 0.175, PXE + 0.22, PYC + 0.175), 4.04, 4.24)
    L.add(A, 'PorteLampRods', rod, 'metal')
    lens = bmesh.new()
    K.bm_prism(lens, rectp(PXE + 0.22, PYC - 0.145, PXE + 0.226, PYC + 0.145), 4.07, 4.21)
    L.add(A, 'PorteFloodLens', lens, 'lamp', uv=None)
    # ---- three flagpoles on arrowhead brackets (Purdue south, US centre, Indiana north)
    alu = bmesh.new()
    th = math.radians(FLAG_LEAN)
    tops = []
    for y, zt in ((12.05, 3.60), (PYC, 4.96), (16.70, 3.60)):
        K.bm_profile_extrude(alu, (PXE, y), (0.0, 1.0), (1.0, 0.0), [(-0.13, zt), (0.13, zt), (0.0, zt - 0.46)],
                             0.0, 0.035, 0)
        K.bm_prism(alu, rectp(PXE, y - 0.045, PXE + 0.12, y + 0.045), zt - 0.15, zt - 0.02)   # socket
        b = Vector((PXE + 0.09, y, zt - 0.06))
        top = b + Vector((math.sin(th), 0.0, math.cos(th))) * POLE_LEN
        pole(alu, b, top, 0.028)
        tops.append(top)
    L.add(A, 'PorteFlagpoles', alu, 'alu', uv=None)
    fin = bmesh.new()
    for tp in tops:
        ball(fin, tp + Vector((0.0, 0.0, 0.05)), 0.055)
    L.add(A, 'PorteFlagFinials', fin, 'alu', uv=None)
    flag(A, L, K, 'PorteFlagS', tops[0], 'purdue')
    flag(A, L, K, 'PorteFlagC', tops[1], 'us')
    flag(A, L, K, 'PorteFlagN', tops[2], 'indiana')
