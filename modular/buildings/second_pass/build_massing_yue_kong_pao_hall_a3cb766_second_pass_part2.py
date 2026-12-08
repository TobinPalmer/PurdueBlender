"""Yue-Kong Pao Hall second-pass builder, part 2: south wing (plaza arc facade, SW windows, SE niches, lettering).

Loaded by build_massing_yue_kong_pao_hall_a3cb766_second_pass.py; run(C) adds openings/details to the SouthWing Wing
before the main script builds it. All coordinates are grid (u, v, z); the main script bakes them to campus-local XY.
Sources (modeler_measurements.md 3-4; lead README south schedule):
  tall bays: centres u = 32.974 + 4.256k, 2.84 wide, z 0.15-10.20, columns 0.42|2.0|0.42, door band 2.29-2.60,
             rows 2.60-3.67 + 5 x 1.306 (measured, rea_gallery1 bay-4 zoom vs 12.55 m LiDAR parapet);
  vestibules at bays 1 and 7 = GIS bumps u 31.55-34.39 / 57.09-59.93, 1.8 m deep (GIS), 3.05 m tall (estimate);
  W1-W3, E1-E3 (modeler_measurements.md 8): on the same 4.256 m module, 2.84 wide, symmetric about bay 4
              (ortho canopies/vestibules at 13.8 px/m, P1 fitted camera W3/E1, P4 bay fits); head 5.25, columns
              0.45|1.94|0.45, transom band 2.78, rails 3.90 / 1.25, single door leaf at W3 (P1); canopies on
              W1-W3 and E3 (ortho, P4), z 2.70-2.95; heights from P4 brick coursing (measurements section 9),
              shapes from P1; E2 and the E3 door layout are estimates (not seen frontally);
  lettering extent u 35.8-55.7, z 10.62-11.06 (measured in P1/P2, estimate grade);
  control joints z 1.54/3.97/6.41/8.85/11.29 (P4: 36 brick courses apart, FFT of the coursing, anchored on
              the brick top under the coping, 12.47; also found on the SW wall in PTF p01); vertical joints
              every 8.512 m above W1/W3/bays 1-3-5-7/E1/E3 (seen in P1 and P4);
  SW wall (r02, PTF p01, modeler_measurements_2.md 10): 3 windows centred 7.34 / 11.67 / 15.95 m from the SW
              corner (along-wall scale from the running-bond head joints), 3.06 wide, z 3.03-10.10 (from the
              control-joint lines), columns ~0.47|2.07|0.47, 5 rails 4.01/5.29/6.45/7.68/8.875, no spandrel,
              no stone sill; the brick wall runs the whole 24.69 m GIS edge, so the MainBand segment on the
              same line (MAIN edge 11, v 24.4-27.62) gets a brick skin, joints and coping up to 12.55.
"""
import math

import bmesh
import bpy

TEXT = 'YUE-KONG PAO HALL of VISUAL and PERFORMING ARTS'
W_BAYS = [(15.950, True, False), (20.206, True, False), (24.462, True, True)]    # (centre u, canopy, door)
E_BAYS = [(67.022, False, False), (71.278, False, False), (75.534, True, True)]
JOINTS = [1.54, 3.97, 6.41, 8.85, 11.29]   # 36 brick courses (2.438 m) apart, from the brick top 12.47 (P4)
VJOINTS = [32.974 + 8.512 * k for k in range(-2, 6)]                            # 15.950 ... 75.534
HEAD = 5.25                                # side-bay head (P4 W1/E1 brick coursing 5.17-5.30; P1 5.1 +-0.3)
SW_WIN = (7.34, 11.67, 15.95)              # SW-wall window centres, m from the SW corner (PTF p01, +-0.1)
SW_W, SW_Z = 3.06, (3.03, 10.10)           # opening width; sill / head (PTF p01 joint lines, +-0.05)
SW_RAILS = [4.01, 5.29, 6.45, 7.68, 8.875]  # transom rails (3 of them on the control-joint lines)


def seg_of(C, u):
    B = C['BREAKS']
    for k in range(len(B) - 1):
        if B[k] <= u < B[k + 1]:
            return k
    raise ValueError('u %.3f outside the arc' % u)


def run(C):
    K, A, W = C['K'], C['A'], C['WG']['south']
    acc, op, cs = C['acc'], C['op'], C['chord_s']
    box = K.bm_box_oriented
    fr = acc('South_Mullions', 'frame')
    gl = acc('South_DoorGlass', 'glass')

    def bars(i, s_list, z0, z1, w, d0, d1, bm=fr):
        a, t, n, L = W.edge(i)
        for s in s_list:
            box(bm, a, t, n, s - w / 2, s + w / 2, z0, z1, d0, d1)

    def hbars(i, s0, s1, z_list, h, d0, d1, bm=fr):
        a, t, n, L = W.edge(i)
        for z in z_list:
            box(bm, a, t, n, s0, s1, z - h / 2, z + h / 2, d0, d1)

    def door_pair(i, s, z0, z1, d_glass):
        """Double door in a glazed column: centre stile + two pulls."""
        bars(i, [s], z0, z1, 0.06, d_glass - 0.005, d_glass + 0.07)
        bars(i, [s - 0.13, s + 0.13], z0 + 0.8, z0 + 1.6, 0.03, d_glass + 0.04, d_glass + 0.09)

    # ---------------------------------------------------------- two-storey side bays (W1-W3, E1-E3)
    for uc, canopy, door in W_BAYS + E_BAYS:
        i = seg_of(C, uc)
        a, t, n, L = W.edge(i)
        s0, s1 = cs(W, i, uc - 1.42), cs(W, i, uc + 1.42)
        sc, w = 0.5 * (s0 + s1), s1 - s0
        op(W, i, sc, 0.0, w, HEAD, depth=0.21, mull=(1, 1), sill=False, door=True, frame_w=0.07)
        gd = -0.21 + 0.03
        cl, cr = s0 + 0.45, s1 - 0.45                                       # column mullions (P1 W3, P4 W1)
        bars(i, [cl, cr], 0.0, HEAD, 0.07, gd - 0.005, gd + 0.09)
        hbars(i, s0, s1, [2.78], 0.20, gd - 0.005, gd + 0.09)              # transom band (P1 E1/W3, + P4 shift)
        hbars(i, s0, s1, [3.90], 0.06, gd - 0.005, gd + 0.07)              # upper rail (P4 W1 coursing)
        hbars(i, s0, cl, [1.25], 0.05, gd - 0.005, gd + 0.07)              # lower rails of the fixed panels
        hbars(i, cr, s1, [1.25], 0.05, gd - 0.005, gd + 0.07)
        if door:                                                           # single leaf east of the west column
            d1 = cl + 0.95
            bars(i, [d1], 0.0, 2.68, 0.07, gd - 0.005, gd + 0.09)
            hbars(i, d1, cr, [1.25], 0.05, gd - 0.005, gd + 0.07)
            bars(i, [cl + 0.08, d1 - 0.08], 0.0, 2.68, 0.10, gd + 0.01, gd + 0.07)   # door stiles
            hbars(i, cl, d1, [0.12, 2.62], 0.12, gd + 0.01, gd + 0.07)             # bottom / top rails
            hbars(i, cl + 0.15, d1 - 0.15, [1.0], 0.035, gd + 0.07, gd + 0.11)    # push bar
        else:
            hbars(i, cl, cr, [1.25], 0.05, gd - 0.005, gd + 0.07)
        if canopy:                                                         # opening + 0.2 m each side (ortho)
            box(acc('South_Canopies', 'frame'), a, t, n, s0 - 0.2, s1 + 0.2, 2.70, 2.95, -0.02, 1.1)

    # ---------------------------------------------------------- seven tall plaza bays
    for k in range(7):
        uc = 32.974 + 4.256 * k
        i = seg_of(C, uc)
        a, t, n, L = W.edge(i)
        s0, s1 = cs(W, i, uc - 1.42), cs(W, i, uc + 1.42)
        sc, w = 0.5 * (s0 + s1), s1 - s0
        op(W, i, sc, 0.15, w, 10.05, depth=0.25, mull=(1, 1), sill=False, door=True, frame_w=0.07)
        gd = -0.25 + 0.03
        bars(i, [sc - 1.0, sc + 1.0], 0.15, 10.2, 0.07, gd - 0.005, gd + 0.12)
        hbars(i, s0, s1, [2.445], 0.31, gd - 0.005, gd + 0.10)            # door-head band 2.29-2.60
        hbars(i, s0, s1, [3.67 + 1.306 * r for r in range(5)], 0.06, gd - 0.005, gd + 0.10)
        if k in (2, 4):
            door_pair(i, sc, 0.15, 2.29, gd)
        if k in (0, 6):                                                    # projecting glass vestibule
            vb = acc('South_Vestibules', 'frame')
            hw = 1.421
            box(vb, a, t, n, sc - hw - 0.05, sc + hw + 0.05, 2.85, 3.05, -0.02, 1.87)
            box(vb, a, t, n, sc - hw, sc - hw + 0.10, 0.0, 2.85, -0.02, 1.82)
            box(vb, a, t, n, sc + hw - 0.10, sc + hw, 0.0, 2.85, -0.02, 1.82)
            box(gl, a, t, n, sc - hw + 0.10, sc + hw - 0.10, 0.0, 2.85, 1.74, 1.76)
            for s in (sc - hw + 0.13, sc - 0.9, sc + 0.9, sc + hw - 0.13):
                box(vb, a, t, n, s - 0.03, s + 0.03, 0.0, 2.85, 1.72, 1.80)
            for z0, z1 in ((0.0, 0.08), (2.22, 2.30), (2.77, 2.85)):
                box(vb, a, t, n, sc - hw + 0.10, sc + hw - 0.10, z0, z1, 1.72, 1.80)
            box(vb, a, t, n, sc - 0.025, sc + 0.025, 0.0, 2.22, 1.72, 1.80)
            box(vb, a, t, n, sc - 0.15, sc - 0.12, 0.85, 1.65, 1.80, 1.84)
            box(vb, a, t, n, sc + 0.12, sc + 0.15, 0.85, 1.65, 1.80, 1.84)

    # ---------------------------------------------------------- SW slanted wall: 3 tall windows (r02, PTF p01)
    iw = len(C['BREAKS']) + 1                       # edge index of the SW wall (starts at its north end)
    a, t, n, L = W.edge(iw)
    for s_c in SW_WIN:
        s = L - s_c
        op(W, iw, s, SW_Z[0], SW_W, SW_Z[1] - SW_Z[0], depth=0.21, mull=(1, 1), sill=False, frame_w=0.07)
        gd = -0.21 + 0.03
        bars(iw, [s - 1.04, s + 1.04], SW_Z[0], SW_Z[1], 0.07, gd - 0.005, gd + 0.09)
        hbars(iw, s - SW_W / 2, s + SW_W / 2, SW_RAILS, 0.07, gd - 0.005, gd + 0.07)

    # r02: the brick wall continues on the same line past the south wing (PTF p01: brick parapet up to the
    # west stair tower, GIS edge 24.69 m), over the MainBand segment v 24.4-27.62 (MAIN edge 11)
    M = C['WG']['main']
    a, t, n, L = M.edge(11)
    M.panel(11, 0.0, L, 0.0, 12.47, proj=0.006, mat='brick')
    box(M.part('stone'), a, t, n, 0.0, L, 12.47, 12.55, -0.02, 0.05)
    for z in JOINTS:
        box(M.part('joint'), a, t, n, 0.0, L, z, z + 0.012, -0.004, 0.008)

    # ---------------------------------------------------------- SE slanted wall: 3 blind brick niches
    ie = len(C['BREAKS']) - 1
    extra = []
    for s in (6.95, 12.35, 17.75):
        op(W, ie, s, 1.8, 3.0, 7.5, depth=0.18, mull=(1, 1), sill=False, door=True, glass_mat='brick',
           frame_mat='brick', frame_w=0.02)
        W.panel(ie, s - 1.85, s - 1.5, 1.8, 9.3, proj=0.04, mat='precast')
        W.panel(ie, s + 1.5, s + 1.85, 1.8, 9.3, proj=0.04, mat='precast')
        W.panel(ie, s - 1.85, s + 1.85, 9.3, 9.85, proj=0.06, mat='dark')
        extra.append((s - 1.9, s + 1.9, 1.8, 9.85))

    # ---------------------------------------------------------- control joints
    for i in range(len(C['BREAKS']) - 1):
        C['strips'](W, i, JOINTS)
    C['strips'](W, iw, JOINTS)
    C['strips'](W, ie, JOINTS, extra=extra)
    for u in VJOINTS:
        i = seg_of(C, u)
        C['vstrips'](W, i, [cs(W, i, u)], 0.0, C['H']['south'][1] - 0.08)

    lettering(C, W)


def south_roof(C):
    """White TPO deck + parapet/coping on the arc, SE and SW edges only (open at the L3 step wall, v = 24.4)."""
    K, A = C['K'], C['A']
    P = K.ccw(C['SOUTH'])
    n = len(P)
    z, top = C['H']['south']
    cop, th = 0.08, 0.35
    vN = P[-1][1]

    def ring(d, v_end):
        """Offset polygon (d > 0 outward) whose two north vertices slide along the SE/SW lines to v = v_end."""
        R = list(K.offset_poly(P, d))
        for idx, e in ((n - 2, n - 3), (n - 1, n - 1)):
            a, t, nn, L = K.edge_frame(P, e)
            p0 = a + nn * d
            s = (v_end - p0.y) / t.y
            R[idx] = (p0.x + t.x * s, v_end)
        return R

    bm = bmesh.new()
    K.bm_prism(bm, ring(-0.2, vN + 0.1), z - 0.05, z + 0.04)
    A.add_mesh('YKPAO_SouthWing_Deck', bm, [A.mat('roof_white')])

    # r01: raised deck strip between box C and the south/SE parapets, top 11.72 (LiDAR medians 11.71-11.74,
    # lead README 4.1 "SE strip at 11.74 m"): parapet inner ring east of box C's west face, minus box C
    inner = ring(-th, vN)
    uw, ue, vs = C['BOXC'][0][0], C['BOXC'][1][0], C['BOXC'][0][1]
    k = max(i for i in range(n - 2) if inner[i][0] <= uw)
    (x0, y0), (x1, y1) = inner[k], inner[k + 1]
    apron = ([(uw, y0 + (y1 - y0) * (uw - x0) / (x1 - x0))] + [inner[i] for i in range(k + 1, n - 1)]
             + [(ue, vN), (ue, vs), (uw, vs)])
    bm = bmesh.new()
    K.bm_prism(bm, apron, z - 0.05, 11.72)
    A.add_mesh('YKPAO_SouthWing_RaisedDeck', bm, [A.mat('roof_white')])

    def open_ring(name, outer, inner, z0, z1, mat, bottom):
        bm = bmesh.new()
        ob_ = [bm.verts.new((x, y, z0)) for x, y in outer]
        ot = [bm.verts.new((x, y, z1)) for x, y in outer]
        ib = [bm.verts.new((x, y, z0)) for x, y in inner]
        it = [bm.verts.new((x, y, z1)) for x, y in inner]
        for i in range(n):
            if i == n - 2:                       # the north edge (NE -> NW) stays open
                continue
            j = (i + 1) % n
            bm.faces.new((ob_[i], ob_[j], ot[j], ot[i]))
            bm.faces.new((ib[j], ib[i], it[i], it[j]))
            bm.faces.new((ot[i], ot[j], it[j], it[i]))
            if bottom:
                bm.faces.new((ob_[j], ob_[i], ib[i], ib[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        ob = A.add_mesh(name, bm, [A.mat(mat)])
        K.uv_walls(ob)

    open_ring('YKPAO_SouthWing_Parapet', ring(0.0, vN), ring(-th, vN), z, top - cop, 'brick', False)
    open_ring('YKPAO_SouthWing_Coping', ring(0.05, vN), ring(-th - 0.03, vN), top - cop, top, 'stone', True)


def lettering(C, W):
    """Raised brushed-metal letters bent onto the arc chords (default Blender font; estimate of the real face)."""
    K, A = C['K'], C['A']
    cu = bpy.data.curves.new('YKPAO_LetterCurve', 'FONT')
    cu.body = TEXT
    cu.size = 0.61
    cu.extrude = 0.025
    tmp = bpy.data.objects.new('YKPAO_LetterTmp', cu)
    A.col.objects.link(tmp)

    def evaluate():
        dg = bpy.context.evaluated_depsgraph_get()
        return bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))

    u0, u1, z0, cap = 35.8, 55.7, 10.62, 0.44
    me = evaluate()
    xs = [v.co.x for v in me.vertices]
    cu.space_character = (u1 - u0) / (max(xs) - min(xs))
    bpy.data.meshes.remove(me)
    me = evaluate()
    bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.curves.remove(cu)
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    x0, sx, sy = min(xs), (u1 - u0) / (max(xs) - min(xs)), cap / max(ys)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    for v in bm.verts:
        x, y, z = v.co
        u = u0 + (x - x0) * sx
        i = seg_of(C, u)
        a, t, n, L = W.edge(i)
        s = C['chord_s'](W, i, u)
        p = a + t * s + n * (0.003 + z + 0.025)
        v.co = (p.x, p.y, z0 + y * sy)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    A.add_mesh('YKPAO_South_Lettering', bm, [A.mat('letters')])
