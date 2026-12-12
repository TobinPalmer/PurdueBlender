"""Yue-Kong Pao Hall second-pass builder, part 3: glass stair towers, upper volumes (box A, fly tower, box C),
buff-brick faces (main band, north blocks, dock), north canopy, rooftop equipment, evidence tags.

Grid coordinates (u, v, z); baked to campus-local XY by the main script. Heights: LiDAR (measured). Tower grids,
louver bank, L3 windows: lead schedule (photos/plans). North/east faces, canopy, dock: plans only (estimate).
"""
import bmesh

ZT = [0.0, 1.83, 3.66, 5.49, 7.11, 8.74, 10.36, 11.81, 13.27, 14.72]      # tower rows, aligned to floors


def run(C):
    K, A, WG, acc, op, st = C['K'], C['A'], C['WG'], C['acc'], C['op'], C['strips']
    box = K.bm_box_oriented
    H = C['H']

    # ---------------------------------------------------------- buff-brick faces
    W = WG['main']
    for u, kind in ((5.6, 'w'), (8.1, 'w'), (10.6, 'd'), (13.1, 'w'), (15.6, 'w')):        # L3 step wall
        if kind == 'd':
            op(W, 0, u - 3.35, 10.75, 1.0, 2.3, mull=(1, 1), door=True, sill=False)
        else:
            op(W, 0, u - 3.35, 11.5, 1.5, 2.3, mull=(1, 2))
    for u in (18.5, 24.5, 30.5, 36.5, 42.5, 48.5, 54.5):         # 7 office windows (p12), clear of the AHU (u 56)
        op(W, 0, u - 3.35, 11.5, 2.0, 2.3, mull=(2, 1))
    op(W, 1, 1.59, 0.0, 1.8, 2.4, mull=(2, 1), door=True, sill=False, depth=0.4)          # SE egress door
    for i in (3, 9):                                                                         # terracotta core walls
        a,t,normal,length = W.edge(i)
        centre = 9.70 if i == 3 else 2.09
        for lo,hi in ((0.0,centre-.91),(centre+.91,length)):
            W.panel(i,lo,hi,0.0,H['tower'][0],proj=0.02,mat='red')
        for lo,hi in ((2.24,5.49),(7.73,10.36),(12.60,H['tower'][0])):
            box(W.part('red'),a,t,normal,centre-.91,centre+.91,lo,hi,-.006,.020)
    op(W, 5, 1.9, 0.0, 1.8, 2.4, mull=(2, 1), door=True, sill=False)                       # east double door
    op(W, 5, 6.0, 11.4, 1.5, 1.8)
    for u, w in ((13.2, 1.0), (23.2, 1.0), (33.2, 1.0), (48.2, 1.8)):                        # canopy-court doors
        op(W, 6, 92.70 - u, 0.0, w, 2.2, mull=(2 if w > 1.5 else 1, 1), door=True, sill=False)
    for u in (30.2, 36.2, 42.2, 48.2):
        op(W, 6, 92.70 - u, 6.5, 1.5, 1.8)
    for k in range(13):
        op(W, 6, 92.70 - (1.3 + k * (89.2 - 1.3) / 12), 11.4, 1.5, 1.8)
    for zb in (1.2, 6.5, 11.4):                                                              # west paired windows
        for ds in (-0.675, 0.675):
            op(W, 7, 6.45 + ds, zb, 1.05, 1.8)
    for i in (5, 6, 7):
        st(W, i, [5.5, 10.4])
    W = WG['nw']
    for zb in (1.2, 6.5):
        for ds in (-0.675, 0.675):
            op(W, 3, 5.87 + ds, zb, 1.05, 1.8)
    for i in (1, 2, 3):
        st(W, i, [5.5])
    W = WG['ne']
    for s in (2.75, 6.75, 10.75):
        for ds in (-0.65, 0.65):
            op(W, 1, s + ds, 7.2, 1.0, 1.8)
    for s in (13.69, 8.69, 3.69):
        for ds in (-0.65, 0.65):
            op(W, 2, s + ds, 7.2, 1.0, 1.8)
    for s in (5.7, 2.2):
        op(W, 4, s, 6.5, 1.5, 1.8)
    for i in (1, 2, 4, 5):
        st(W, i, [5.5])
    op(WG['dock'], 2, 3.9, 0.0, 3.0, 3.6, mull=(1, 8), door=True, sill=False, depth=0.15, glass_mat='metal')

    # ---------------------------------------------------------- glass stair towers
    for P, outer, door_edge, door_cols in ((C['TOWER_W'], 3, 3, (0, 1)), (C['TOWER_E'], 1, 2, (0,))):
        for i in range(4):
            a, t, n, L = K.edge_frame(P, i)
            if abs(n.x) > 0.5 and i != outer:
                continue                                    # side against the main band: no glazing
            cols = 6 if i == outer else 3
            curtain(C, P, i, cols, door_cols if i == door_edge else (), spandrel_top=(i != outer))
        K.box(A, 'Tower_%d_Roof' % int(P[0][0]), P, H['tower'][0], H['tower'][1], 'spandrel')
        K.box(A, 'Tower_%d_Coping' % int(P[0][0]), K.offset_poly(K.ccw(P), 0.04), H['tower'][1], H['tower'][1] + 0.05,
              'frame')
        stairs(C, P, west=(outer == 3))

    # ---------------------------------------------------------- box A, fly tower, box C
    K.box(A, 'BoxA', C['BOXA'], 15.0, H['boxa'][0], 'metal')
    K.flat_roof(A, 'BoxA', C['BOXA'], H['boxa'][0], parapet=H['boxa'][1] - 0.08 - H['boxa'][0], coping=0.08,
                wall_mat='metal', coping_mat='stone', deck_mat='roof_grey', thick=0.3)
    K.box(A, 'FlyTower', C['FLY'], 15.0, H['fly'][0], 'metal')
    K.flat_roof(A, 'FlyTower', C['FLY'], H['fly'][0], parapet=H['fly'][1] - 0.08 - H['fly'][0], coping=0.08,
                wall_mat='metal', coping_mat='stone', deck_mat='roof_grey', thick=0.3)
    K.box(A, 'FlyTower_Collar', K.offset_poly(K.ccw(C['FLY']), 0.02), 15.0, 17.5, 'collar')
    fins = acc('Upper_RibFins', 'metal')
    lv = (2.75, 8.25, 18.15, 20.55)                         # louver bank on box A south face (s0, s1, z0, z1)
    for P, z0, z1, skip in ((C['BOXA'], 16.14, H['boxa'][1] - 0.1, (1,)), (C['FLY'], 17.64, H['fly'][1] - 0.1, ())):
        for i in range(len(P)):
            if i in skip:
                continue
            a, t, n, L = K.edge_frame(P, i)
            zlo = 21.5 if (P is C['FLY'] and i == 3) else z0
            z = zlo
            while z < z1:
                if P is C['BOXA'] and i == 0 and lv[2] < z < lv[3]:
                    box(fins, a, t, n, -0.03, lv[0], z, z + 0.06, 0.0, 0.03)
                    box(fins, a, t, n, lv[1], L + 0.03, z, z + 0.06, 0.0, 0.03)
                else:
                    box(fins, a, t, n, -0.03, L + 0.03, z, z + 0.06, 0.0, 0.03)
                z += 0.28
    a, t, n, L = K.edge_frame(C['BOXA'], 0)
    for c in range(5):
        for z0, z1 in ((18.2, 19.3), (19.4, 20.5)):
            s0 = lv[0] + 0.05 + c * 1.1
            box(acc('BoxA_Louvers', 'dark'), a, t, n, s0, s0 + 1.0, z0, z1, 0.0, 0.05)
    box(acc('BoxA_LouverFrame', 'frame'), a, t, n, lv[0], lv[1], lv[2], lv[2] + 0.05, 0.0, 0.07)
    box(acc('BoxA_LouverFrame', 'frame'), a, t, n, lv[0], lv[1], lv[3] - 0.05, lv[3], 0.0, 0.07)
    hz = acc('FlyTower_SmokeHatches', 'stone')
    for u0 in (70.2, 74.2):
        K.bm_prism(hz, [(u0, 29.0), (u0 + 2.8, 29.0), (u0 + 2.8, 33.0), (u0, 33.0)], H['fly'][0], 23.9)
    K.box(A, 'BoxC', C['BOXC'], 10.0, H['boxc'][0], 'boxc')
    K.flat_roof(A, 'BoxC', C['BOXC'], H['boxc'][0], parapet=H['boxc'][1] - 0.08 - H['boxc'][0], coping=0.08,
                wall_mat='boxc', coping_mat='stone', deck_mat='roof_grey', thick=0.3)
    for i in (0, 1, 3):
        a, t, n, L = K.edge_frame(C['BOXC'], i)
        s = 1.5
        while s < L - 0.5:
            box(acc('BoxC_PanelJoints', 'joint'), a, t, n, s - 0.01, s + 0.01, 10.7, H['boxc'][1], -0.01, 0.003)
            s += 1.5

    # ---------------------------------------------------------- north canopy, screen wall, kiln shed
    cp = [(8.6, 50.85), (51.0, 50.85), (51.0, 59.6), (8.6, 59.6)]
    K.box(A, 'NorthCanopy_Roof', cp, 4.85, 5.25, 'membrane')
    K.box(A, 'NorthCanopy_Fascia', K.offset_poly(K.ccw(cp), 0.03), 4.95, 5.30, 'metal')
    K.box(A, 'NorthCanopy_Skylight', [(19.0, 53.5), (23.0, 53.5), (23.0, 57.0), (19.0, 57.0)], 5.30, 5.45, 'glass')
    colm = acc('NorthCanopy_Columns', 'steel')
    for k in range(7):
        u = 10.5 + k * 6.5
        K.bm_prism(colm, [(u - 0.125, 59.0), (u + 0.125, 59.0), (u + 0.125, 59.25), (u - 0.125, 59.25)], 0.0, 4.85)
    sw = acc('North_ScreenWall', 'steel')
    a, b = (11.9, 61.4), (30.1, 57.1)
    L = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
    t = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    box(sw, a, t, (t[1], -t[0]), 0.0, L, 0.0, 2.8, 0.0, 0.12)
    K.box(A, 'North_KilnShed', [(28.5, 55.5), (32.0, 55.5), (32.0, 59.0), (28.5, 59.0)], 0.0, 3.0, 'buff')
    K.box(A, 'North_KilnShedRoof', [(28.4, 55.4), (32.1, 55.4), (32.1, 59.1), (28.4, 59.1)], 3.0, 3.12, 'bronze')

    # ---------------------------------------------------------- rooftop equipment (LiDAR clusters, 0.5 m cells)
    # r01: positions/heights from tools/lidar_roof_objects.py + lidar_grid.py (modeler_measurements.md section 7);
    # unit shapes are estimates. Builder 4c6d5fc6 had a 4.5 m AHU block to 19.1 m that the LiDAR does not show.
    eq = acc('Roof_Equipment', 'metal')
    for u0, v0, du, dv, z0, z1 in (
            (8.0, 48.0, 1.5, 1.5, 15.6, 17.4), (13.0, 47.0, 1.5, 2.0, 15.6, 17.28), (16.0, 44.0, 1.0, 1.0, 15.6, 17.95),
            (33.0, 46.0, 1.5, 1.5, 15.6, 17.45), (33.2, 48.0, 1.3, 1.5, 15.6, 16.65), (35.5, 47.5, 2.5, 2.5, 15.6, 16.75),
            (53.6, 45.1, 1.2, 1.2, 15.6, 16.6), (2.0, 41.2, 0.5, 0.6, 15.6, 16.5), (1.5, 48.0, 0.5, 0.5, 15.6, 16.5),
            (5.0, 33.4, 0.9, 0.6, 15.6, 16.5), (5.0, 35.5, 0.5, 1.0, 15.6, 16.45), (14.6, 33.0, 1.2, 0.9, 15.6, 16.5),
            (14.6, 31.4, 0.8, 0.6, 15.6, 16.45), (24.4, 44.6, 0.6, 0.8, 15.6, 16.43), (32.1, 44.6, 0.8, 0.8, 15.6, 16.5),
            (40.95, 40.1, 0.6, 0.8, 15.6, 16.45), (86.1, 46.9, 0.8, 0.7, 15.6, 16.6), (89.4, 45.5, 0.7, 1.0, 15.6, 16.74),
            (38.0, 31.0, 1.5, 1.1, 21.0, 22.38), (38.0, 32.4, 1.5, 1.1, 21.0, 22.15),                 # box A vents
            (5.5, 53.5, 2.5, 2.0, 10.7, 12.3), (0.0, 53.5, 1.5, 1.5, 10.7, 12.0), (1.5, 54.5, 0.5, 1.0, 10.7, 11.7),
            (1.5, 57.5, 1.0, 1.5, 10.7, 11.68), (5.0, 58.0, 1.0, 1.0, 10.7, 11.66), (-0.3, 51.6, 2.8, 1.4, 10.7, 11.2),
            (2.5, 52.0, 2.0, 1.2, 10.7, 15.1), (4.5, 52.0, 1.0, 1.2, 10.7, 13.6),                       # NW roof
            (79.5, 57.0, 1.0, 0.6, 10.75, 11.57), (81.0, 58.4, 1.0, 0.6, 10.75, 11.69), (81.4, 61.0, 0.7, 1.0, 10.75, 11.55),
            (82.5, 55.0, 1.0, 1.0, 10.75, 11.7), (87.5, 53.0, 1.0, 1.0, 10.75, 11.61),                  # NE roof
            (46.5, 14.5, 1.0, 1.0, 10.71, 11.55)):                                                     # south roof hatch
        K.bm_prism(eq, [(u0, v0), (u0 + du, v0), (u0 + du, v0 + dv), (u0, v0 + dv)], z0, z1)
    for uc, vc in ((36.25, 48.75), (36.75, 47.85), (37.75, 48.25)):                 # thin stacks to 19.0-19.1 m
        K.bm_prism(acc('Roof_Stacks', 'steel'), [(uc - 0.15, vc - 0.15), (uc + 0.15, vc - 0.15), (uc + 0.15, vc + 0.15),
                                                  (uc - 0.15, vc + 0.15)], 16.75, 19.05)
    # south roof: E-W duct (top 12.2) along box C, N-S duct (12.2), air handler (13.2) against the L3 wall
    for name, P, z0, z1, mat in (('Roof_SouthDuct', [(56.5, 10.6), (62.0, 10.6), (62.0, 13.5), (56.5, 13.5)], 11.3, 12.2,
                                  'stone'),
                                 ('Roof_SouthDuct', [(56.2, 13.5), (58.5, 13.5), (58.5, 17.0), (56.2, 17.0)], 11.3, 12.2,
                                  'stone'),
                                 ('Roof_SouthAHU', [(56.0, 17.0), (60.3, 17.0), (60.3, 24.4), (56.0, 24.4)], 10.71, 13.2,
                                  'stone')):                  # white ductwork/AHU (lead README 4.1, 2023 ortho)
        K.bm_prism(acc(name, mat), P, z0, z1)
    for uc, vc in ((57.0, 11.0), (61.5, 11.0), (57.0, 13.1), (61.5, 13.1), (56.6, 15.2), (58.1, 15.2), (56.6, 16.6),
                   (58.1, 16.6)):
        K.bm_prism(acc('Roof_DuctSupports', 'steel'), [(uc - 0.1, vc - 0.1), (uc + 0.1, vc - 0.1), (uc + 0.1, vc + 0.1),
                                                       (uc - 0.1, vc + 0.1)], H['south'][0], 11.3)


def curtain(C, P, i, cols, door_cols=(), spandrel_top=False):
    K, acc = C['K'], C['acc']
    box = K.bm_box_oriented
    a, t, n, L = K.edge_frame(P, i)
    fr = acc('Tower_Mullions', 'frame')
    top = ZT[-1]
    box(acc('Tower_Glass', 'glass_t'), a, t, n, 0.02, L - 0.02, 0.0, ZT[-2] if spandrel_top else top, -0.06, -0.045)
    if spandrel_top:
        box(acc('Tower_Spandrels', 'spandrel'), a, t, n, 0.02, L - 0.02, ZT[-2], top, -0.06, -0.03)
    for c in range(cols + 1):
        s = L * c / cols
        w = 0.12 if c in (0, cols) else 0.065
        box(fr, a, t, n, s - w / 2, s + w / 2, 0.0, top, -0.10, 0.07)
    for r, z in enumerate(ZT):
        for c in range(cols):
            if r == 1 and c in door_cols:
                continue
            h = 0.10 if r in (0, 3, 6, 9) else 0.06
            zlo = max(z - h / 2, 0.0)                     # sill rail sits on grade, not below it
            box(fr, a, t, n, L * c / cols, L * (c + 1) / cols, zlo, zlo + h, -0.10, 0.06)
    for c in door_cols:
        s0, s1 = L * c / cols, L * (c + 1) / cols
        box(fr, a, t, n, s0, s1, 2.27, 2.33, -0.10, 0.06)
        sm = 0.5 * (s0 + s1)
        box(fr, a, t, n, sm - 0.03, sm + 0.03, 0.0, 2.3, -0.08, 0.04)
        box(fr, a, t, n, sm - 0.16, sm - 0.13, 0.9, 1.7, 0.04, 0.09)
        box(fr, a, t, n, sm + 0.13, sm + 0.16, 0.9, 1.7, 0.04, 0.09)


def stairs(C, P, west):
    """Switchback steel stair (2 flights per storey) along v, visible through the clear tower glass (estimate)."""
    acc = C['acc']
    us = sorted(p[0] for p in P)
    vs = sorted(p[1] for p in P)
    u0, u1, v0, v1 = us[0] + 0.25, us[-1] - 0.25, vs[0] + 0.3, vs[-1] - 0.3
    fa = (u0, u0 + 1.7) if west else (u1 - 1.7, u1)          # flight next to the outer glass
    fb = (u1 - 1.7, u1) if west else (u0, u0 + 1.7)
    vl, vh = v0 + 1.4, v1 - 2.0
    tr, stg, lnd = acc('Tower_StairTreads', 'stone'), acc('Tower_StairSteel', 'steel'), acc('Tower_Landings', 'steel')
    floors = [0.0, 5.49, 10.36, 14.72]
    for f in range(3):
        za, zb = floors[f], floors[f + 1]
        zm = 0.5 * (za + zb)
        for (ua, ub), (ys, ye), (z0, z1) in ((fa, (vl, vh), (za, zm)), (fb, (vh, vl), (zm, zb))):
            n_st = 14
            rise = (z1 - z0) / n_st
            for j in range(n_st):
                y0 = ys + (ye - ys) * j / n_st
                y1 = ys + (ye - ys) * (j + 1) / n_st
                zt = z0 + rise * (j + 1)
                K_prism(tr, ua, ub, min(y0, y1), max(y0, y1), zt - 0.06, zt)
            for us_ in ((ua, ua + 0.06), (ub - 0.06, ub)):
                slope(stg, us_, ys, ye, z0, z1, 0.30)
                slope(stg, us_, ys, ye, z0 + 0.95, z1 + 0.95, 0.05)
        K_prism(lnd, u0, u1, vh, v1, zm - 0.25, zm)
        if f > 0:
            K_prism(lnd, u0, u1, v0, vl, za - 0.25, za)


def K_prism(bm, u0, u1, v0, v1, z0, z1):
    vs = [bm.verts.new(c) for c in ((u0, v0, z0), (u1, v0, z0), (u1, v1, z0), (u0, v1, z0),
                                    (u0, v0, z1), (u1, v0, z1), (u1, v1, z1), (u0, v1, z1))]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm.faces.new([vs[k] for k in f])


def slope(bm, uu, ys, ye, z0, z1, th):
    """Sloped plate between (v=ys, z0) and (v=ye, z1), thickness th below the line, u-span uu.
    The underside is clamped to z >= 0 (ground flight) so no geometry goes below grade."""
    b0, b1 = max(z0 - th, 0.0), max(z1 - th, 0.0)
    t0, t1 = max(z0, b0 + 0.02), max(z1, b1 + 0.02)
    q = []
    for u in uu:
        q += [bm.verts.new((u, ys, b0)), bm.verts.new((u, ye, b1)), bm.verts.new((u, ye, t1)),
              bm.verts.new((u, ys, t0))]
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([q[k] for k in f])


EVID = [('Lettering', 'measured extent/height (P1/P2 pixel ratios), default font = estimate'),
        ('SouthWing', 'measured: GIS arc LS fit, LiDAR heights, photo-measured bays and side bays (ortho, P1, P4)'),
        ('South_', 'measured bays/vestibules/side bays (GIS bumps, rea_gallery1, ortho, P1, P4); E2 estimate'),
        ('MainBand', 'measured volume (GIS+LiDAR); north/east openings from plans = estimate'),
        ('Tower', 'measured volume (GIS+LiDAR); grid from photos; stair = estimate'),
        ('BoxA', 'measured volume (LiDAR); louver bank from photos'), ('FlyTower', 'measured volume (LiDAR)'),
        ('BoxC', 'measured volume (LiDAR); panel joints estimate'), ('NWBlock', 'measured volume (GIS+LiDAR)'),
        ('NEBlock', 'measured volume (GIS+LiDAR); windows from plans = estimate'),
        ('Dock', 'LiDAR 5 m structure + lead plans; door = estimate'), ('North', 'LiDAR + plans; estimate'),
        ('Roof_', 'LiDAR maxima; unit shapes estimate'), ('Upper_', 'photo (ribbed panels); rib pitch estimate')]


def evidence(name):
    for k, v in EVID:
        if k in name:
            return v
    return 'estimate'
