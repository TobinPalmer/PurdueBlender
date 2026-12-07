"""Derive Mechanical Engineering second-pass volume polygons (local metres, X east, Y north).

Run with ordinary Python (needs shapely):  python audit/mechanical_engineering/second_pass/derive_volumes.py
Writes audit/mechanical_engineering/second_pass/volumes.json, which the builder embeds verbatim.

Inputs: Purdue GIS FID857 ring (research dossier sources/purdue_footprint.json) converted with the project's
local conversion and the manifest placement origin. Wing rectangles are expressed in the 1932-bar frame
(u along the Purdue Mall facade toward NE, v into the building toward SE, origin at GIS vertex 103) using the
GIS vertex breaks, and their heights come from the 2018 Indiana 3DEP LiDAR profiles recorded in lidar_profiles.md.
Per the user's review (2026-10-30) the plan is regularised: every wall runs at 0/90 deg to the 1932 bar or at 45 deg
to it (the Gatewood west wing and courtyard block), and the east service block uses the user's simplified outline.
What is left inside FID857 NW of the east block is the low Gatewood connector (12.7 m).
"""
import json, math, os
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely.affinity import rotate, translate

HERE = os.path.dirname(os.path.abspath(__file__))
FP = os.path.normpath(os.path.join(HERE, '../../../research/second_pass/buildings/mechanical_engineering/sources/purdue_footprint.json'))
ORIG = (66.30000114440918, 86.5)


def ll2loc(lon, lat):
    x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274))
    y = (lat - 40.4274) * 111040.0
    return x - ORIG[0], y - ORIG[1]


feats = {f['attributes']['FID']: f for f in json.load(open(FP))['features']}
ring = [ll2loc(*p) for p in feats[857]['geometry']['rings'][0]]
fp = Polygon(ring).buffer(0)
O = ring[103]
ux, uy = ring[0][0] - O[0], ring[0][1] - O[1]
L = math.hypot(ux, uy); U = (ux / L, uy / L); V = (U[1], -U[0])


def uvp(u, v):
    return (O[0] + u * U[0] + v * V[0], O[1] + u * U[1] + v * V[1])


def uvrect(u0, u1, v0, v1):
    return [uvp(u0, v0), uvp(u1, v0), uvp(u1, v1), uvp(u0, v1)]


V = (U[1], -U[0])
# Gatewood courtyard frame: rotated exactly 45 deg from the 1932 axis (user direction 2026-10-30: every part of the
# complex is at 90 or 45 deg; the real courtyard block runs about 5.7 deg south of east, i.e. 45 deg off the 1932 bar).
ga = math.atan2(U[1], U[0]) - math.radians(45)
A_ = (math.cos(ga), math.sin(ga)); B_ = (-A_[1], A_[0])


def ab(s, t):
    return (s * A_[0] + t * B_[0], s * A_[1] + t * B_[1])


def abrect(s0, s1, t0, t1):
    return [ab(s0, t0), ab(s1, t0), ab(s1, t1), ab(s0, t1)]


G3S, G3N, G3W, G3E = -30.6, -11.5, -37.6, -3.4   # courtyard block walls (mean of the GIS/LiDAR edges in this frame)
vol = {
    'frame': {'O': O, 'U': U, 'V': V},
    'gframe': {'A': A_, 'B': B_},
    'w1932': uvrect(0.0, 69.73, 0.0, 19.55),
    'w1929': uvrect(26.80, 48.10, 19.55, 67.38),
    'w1942': uvrect(54.20, 69.42, 19.55, 67.33),
    'g1_mall': uvrect(-28.61, -3.76, 2.30, 14.30),  # LiDAR: NE hip ends at the GIS recess (u -3.76)
    # courtyard block: rectangle in the 45-degree frame. West wing: shares its north and south wall lines and the
    # courtyard west wall, but its own west wall is the GIS north-south face at x -54.2 (user review 2026-10-30:
    # the wing is not square; its light well follows the outer walls)
    'g2_west': [ab((-54.2 - G3S * B_[0]) / A_[0], G3S), ab(G3W, G3S), ab(G3W, G3N), ab((-54.2 - G3N * B_[0]) / A_[0], G3N)],
    'g3_court': abrect(G3W, G3E, G3S, G3N),
    # courtyard south wall with the GIS entrance recess (1.5 m deep, 7.4 m wide)
    'g3_south': [ab(G3W, G3S), ab(-23.6, G3S), ab(-23.6, G3S + 1.5), ab(-16.2, G3S + 1.5), ab(-16.2, G3S), ab(G3E, G3S)],
}
# east service block, simplified per the user's sketches: NW parapet on v = 39.8 (LiDAR), SW side on the courtyard
# east wall; from the courtyard SE corner the south wall climbs as a staircase -- east, north, east, north, east,
# five identical 4.5 m segments at 90 deg in the 45-degree frame -- and then runs as one straight wall parallel to
# the 1932 bar up to the 1929 wing. 4.5 m lands that straight wall on the GIS south extent (v ~ 54.4).
W_ZIG = 4.5
c_se = ab(G3E, G3S)
sp = [c_se]
for e, k in ((A_, 1), (B_, 1), (A_, 1), (B_, 1), (A_, 1)):
    sp.append((sp[-1][0] + e[0] * k * W_ZIG, sp[-1][1] + e[1] * k * W_ZIG))


def to_uv(p):
    d = (p[0] - O[0], p[1] - O[1])
    return d[0] * U[0] + d[1] * U[1], d[0] * V[0] + d[1] * V[1]


u_end, v_end = to_uv(sp[-1])
# point on the courtyard east wall (c_se + kq*B) where v = 39.8
kq = (to_uv(c_se)[1] - 39.8) / -(B_[0] * V[0] + B_[1] * V[1])
q = (c_se[0] + B_[0] * kq, c_se[1] + B_[1] * kq)
east_poly = [uvp(26.8, 39.8), uvp(26.8, v_end)] + sp[::-1] + [q]
vol['gw_east'] = [list(map(lambda p: (round(p[0], 3), round(p[1], 3)), east_poly))]
# single-storey side entrance in the inside corner under the third stair tread (user review; LiDAR 4.4-5.0 m box
# at x 2..8, y -25.5..-22): full tread length along A, 3.2 m out from the tread along -B
t3a, t3b = sp[4], sp[5]
vol['side_entry'] = [t3a, t3b, (t3b[0] - B_[0] * 3.2, t3b[1] - B_[1] * 3.2), (t3a[0] - B_[0] * 3.2, t3a[1] - B_[1] * 3.2)]
# loading dock canopy on the 1929 SW face (user review; LiDAR 3.6-4.1 m, 4.1 x 8.2 m, aligned with the 1932 axis)
vol['dock'] = uvrect(22.7, 26.8, 54.9, 63.1)
# detached two-storey block SW of the dock (user direction 2026-10-30: part of ME). Official Purdue GIS FID 107
# (American Railway Building, RAIL) is a rectangle on the 1932 axis; the LiDAR parapet edges agree within 0.5 m
vol['rail'] = uvrect(4.81, 20.67, 59.06, 67.35)
solids = unary_union([Polygon(vol[k_]) for k_ in ('w1932', 'w1929', 'w1942', 'g1_mall', 'g2_west', 'g3_court')] +
                     [Polygon(east_poly)])
# low connector = what remains of FID857 NW of the east block's parapet line, inside the regular west/south edges
low_zone = Polygon([uvp(-80, -20), uvp(80, -20), uvp(80, 39.8), uvp(-80, 39.8)])
frame_zone = Polygon(abrect(-52.4, 60, G3S, 80))
rest = fp.difference(solids.buffer(0.02))
low = rest.intersection(low_zone).intersection(frame_zone)
east = Polygon(east_poly)


def polys(g, min_area=3.0):
    gs = [g] if g.geom_type == 'Polygon' else list(g.geoms)
    out = []
    for p in gs:
        if p.area < min_area:
            continue
        p = p.simplify(0.05)
        c = list(p.exterior.coords)[:-1]
        if Polygon(c).exterior.is_ccw is False:
            c = c[::-1]
        out.append([(round(x, 3), round(y, 3)) for x, y in c])
    return out


vol['gw_low'] = polys(low)
vol['areas'] = {'fid857': fp.area, 'solids_in_fp': solids.intersection(fp).area, 'solids_outside_fp': solids.difference(fp).area,
                'gw_low': low.area, 'gw_east': east.area}
json.dump(vol, open(os.path.join(HERE, 'volumes.json'), 'w'), indent=1)
print(json.dumps(vol['areas'], indent=1), [len(p) for p in vol['gw_low']], [len(p) for p in vol['gw_east']])
