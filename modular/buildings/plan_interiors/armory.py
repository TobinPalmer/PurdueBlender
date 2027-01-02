"""Armory: basement, floors 1-2 and the floor-3 gallery from ar-{b,1,2}.pdf. python3 armory.py out.json
The B and 1 drawings are break-shortened across the drill hall, so sheets are anchored at the south wall."""
import os, sys
from sheetfloors import *
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../research/second_pass/buildings/armory/references/')
def fr(uL, uR, vbot):
    s = 51.6 / (uR - uL)
    return frame(uL, -35.6, vbot, -44.9, s, s)
sc = Scene()
HEAD = [(-35.4, -44.7), (15.8, -44.7), (15.8, -17.0), (-35.4, -17.0)]
xb, bb = fr(90, 605, 727); x1, b1 = fr(118, 787, 1002); x2, b2 = fr(148, 692, 959)
main = b1(500, 851, 578, 891); west = b1(124, 778, 200, 806); upper = b2(229, 782, 290, 804)
floor(sc, 'ARM_Plan_B', R + 'ar-b.pdf', xb, HEAD, -3.5, -0.1, [main, west,
    (-26.4, -35.2, -24.2, -33.0), (5.3, -38.7, 8.7, -36.7)],   # handwritten room labels, not walls
    perimeter=True, min_dim=34)
floor(sc, 'ARM_Plan_L1', R + 'ar-1.pdf', x1, HEAD, 0.3, 4.3, [main, west], min_dim=34)
floor(sc, 'ARM_Plan_L2', R + 'ar-2.pdf', x2, HEAD, 4.6, 9.0, [main, west, upper], min_dim=30)
sc.slab([(-35.4, -30.0), (15.8, -30.0), (15.8, -24.0), (-35.4, -24.0)], [], 9.0, 9.2, 'slab', 'ARM_Plan_L3_Gallery')
for i, r in enumerate((main, west)): stairs(sc, f'ARM_Plan_Stair{i}', r, [-3.5, 0.3, 4.6])
sc.dump(sys.argv[1], delete=r'(Armory_Interior_Headhouse|ARM_Plan_)')
