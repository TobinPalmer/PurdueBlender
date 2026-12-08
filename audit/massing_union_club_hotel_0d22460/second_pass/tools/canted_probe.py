"""Express-lane probe (no save): why UCH_CantedBay_Walls came out empty (0 vertices) in r02.

usage: python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_union_club_hotel_0d22460 \
         --quick -- --python audit/massing_union_club_hotel_0d22460/second_pass/tools/canted_probe.py -- <ABS r00 base>
Rebuilds only the canted bay (partA lines 212-241 of builder commit 37a5f064) in several variants,
each under its own name, and prints the vertex/face count of each walls mesh after the boolean.
"""
import importlib
import os
import sys

import bpy
import bmesh

BID = 'massing_union_club_hotel_0d22460'
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
base = sys.argv[sys.argv.index('--') + 1]
sys.path.insert(0, os.path.join(REPO, 'modular', 'buildings', 'second_pass'))
L = importlib.import_module(f'build_{BID}_lib')
PA = importlib.import_module(f'build_{BID}_partA')
K = L.K
A = K.Asset(base, BID, keep_regex='^Union Club Hotel$', prefix='UCH')
if A.col.name not in [c.name for c in bpy.context.scene.collection.children_recursive]:
    bpy.context.scene.collection.children.link(A.col)
L.setup_materials(A)
PA._BOX = K.bm_box_oriented


def canted(tag, poly, frieze='full', spandrel=True, solver='EXACT', windows=True):
    cb_floors = ((0.35, 1.47, (2, 2), 0.73), (3.08, 2.30, (3, 5), None), (7.78, 1.62, (3, 4), None))
    W = K.Wing(A, 'CantedBay' + tag, poly, 0, 10.30, wall_mat='stone')
    ed = [e for e in PA.live_edges(W) if W.edge(e)[2].x < 0.5]
    for (x, y), lw, gap, n in (((3.53, 2.14), 0.65, 0.22, 2), ((4.015, 3.80), 0.58, 0.0, 1),
                               ((4.015, 0.485), 0.58, 0.0, 1)):
        i, u = L.edge_for(W, x, y)
        a, t, nn, ln = W.edge(i)
        tot = n * lw + (n - 1) * gap
        u0 = u - tot / 2
        if windows:
            for zb, h, mull, trn in cb_floors:
                for k in range(n):
                    uc = u0 + lw / 2 + k * (lw + gap)
                    W.opening(i, uc, zb, lw, h, mull=mull, frame_w=0.05, sill=False, transom=trn)
        if spandrel:
            for z0, z1 in ((1.98, 2.68), (5.75, 7.35)):
                W.cutters.append((a, t, nn, [(u - tot / 2, z0), (u + tot / 2, z0), (u + tot / 2, z1),
                                             (u - tot / 2, z1)], 0.04))
    for i in ed:
        a, t, nn, ln = W.edge(i)
        if frieze == 'full':
            W.cutters.append((a, t, nn, [(0.0, 9.65), (ln, 9.65), (ln, 10.25), (0.0, 10.25)], 0.04))
        elif frieze == 'short':
            W.cutters.append((a, t, nn, [(0.03, 9.65), (ln - 0.03, 9.65), (ln - 0.03, 10.25), (0.03, 10.25)], 0.04))
    print('PROBE', tag, 'edges', len(W.P), 'ed', ed, 'cutters', len(W.cutters), 'solver', solver)
    W.build(solver=solver)
    ob = bpy.data.objects.get(f'UCH_CantedBay{tag}_Walls')
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    nm = sum(1 for e in bm.edges if not e.is_manifold)
    zs = sorted({round(v.co.z, 2) for v in bm.verts})
    print('PROBE RESULT', tag, 'verts', len(ob.data.vertices), 'faces', len(ob.data.polygons),
          'non_manifold_edges', nm, 'z_levels', len(zs), zs[:3], zs[-3:])
    bm.free()


C6 = PA.CANTED
C5 = [(4.71, 0.00), (4.71, 4.29), (4.50, 4.29), (3.53, 3.31), (3.53, 0.97)]   # no south return (test)
canted('R02', C6)
canted('NoFrieze', C6, frieze='none')
canted('NoSpandrel', C6, spandrel=False)
canted('Short', C6, frieze='short')
canted('Float', C6, solver='FLOAT')
canted('FriezeOnly', C6, spandrel=False, windows=False)
canted('Poly5', C5)
print('PROBE DONE')
