"""Builds review_views.json (independent reviewer cameras, knoy_hall r01).

Asset-local metres, +X east, +Y north.  Ring copied from
modular/buildings/build_knoy_hall_geometry.py (r01) only to aim cameras.
Consumed by render_knoy_extra.py (copied unchanged into this folder).
Usage: python make_views.py <out.json>
"""
import json
import math
import sys

RING = [
    (-22.462, -29.385), (-15.465, -29.259), (-15.509, -14.372), (-16.863, -14.470),
    (-17.005, 2.721), (-22.010, 2.712), (-22.074, 6.648), (-21.160, 6.667),
    (-15.732, 13.524), (-15.798, 24.829), (-12.016, 28.708), (-14.637, 31.255),
    (-12.342, 33.409), (-9.818, 31.011), (5.230, 46.581), (12.042, 39.905),
    (7.200, 34.641), (13.878, 28.697), (11.398, 26.020), (18.169, 20.233),
    (15.605, 17.520), (22.463, 11.447), (9.982, -1.184), (10.098, -14.626),
    (16.609, -20.144), (16.928, -45.998), (-15.416, -46.581), (-15.454, -33.285),
    (-22.400, -33.412),
]
V = {"v%d" % i: p for i, p in enumerate(RING)}

# bldg75 camera: least-squares fit (solve_bldg75_v4.py, reviewer cache folder) to five landmarks
# (v24 L4 head, entrance letters, SED strip N/S sill ends, v23 parapet); rms 13.5 px, fitted roll -2.4 deg
# is not supported by render_knoy_extra.py and is dropped.  Ground-level camera (photo is NOT elevated).
BLDG75 = {"loc": [73.6, -19.14, 1.57], "target": [43.94, -15.20, 3.73], "lens": 35.8}

R, R_INT = 900, 800
S_EXT, S_INT = 12, 16
CZ = 11.334


def outward(a, b):
    """Clockwise ring: outward normal of edge a->b is (-dy, dx)."""
    (x0, y0), (x1, y1) = V[a], V[b]
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    return (-dy / L, dx / L), ((x0 + x1) / 2, (y0 + y1) / 2), L


def elev(a, b, zc, width, aspect, centre=None, note=""):
    n, c, L = outward(a, b)
    if centre:
        c = centre
    return {"group": "elev", "loc": [round(c[0] + n[0] * 90, 3), round(c[1] + n[1] * 90, 3), zc],
            "target": [round(c[0], 3), round(c[1], 3), zc], "ortho": width, "aspect": aspect,
            "res": 1000, "samples": S_EXT,
            "note": note or "orthographic elevation normal to %s-%s (face %.2f m)" % (a, b, L)}


def persp(group, loc, target, lens, res=R, samples=S_EXT, **kw):
    v = {"group": group, "loc": loc, "target": target, "lens": lens, "res": res, "samples": samples}
    v.update(kw)
    return v


views = {}
# ---- standard set: same cameras as scripts/second_pass/sp_render.py for this asset's bounds
std = {"north": ([0.0, 204.03, 12.77], 35), "south": ([0.0, -204.03, 12.77], 35),
       "east": ([179.91, 0.0, 12.77], 35), "west": ([-179.91, 0.0, 12.77], 35),
       "northeast": ([117.90, 117.90, 31.69], 32), "northwest": ([-117.90, 117.90, 31.69], 32),
       "southeast": ([117.90, -117.90, 31.69], 32), "southwest": ([-117.90, -117.90, 31.69], 32)}
for k, (loc, lens) in std.items():
    views["std_" + k] = persp("std", loc, [0.0, 0.0, CZ], lens)
views["std_roof"] = {"group": "std", "loc": [0.0, 0.0, 238.86], "rot": [0, 0, 0], "ortho": 120.94,
                     "aspect": 1.0, "res": 1000, "samples": S_EXT}

# ---- orthographic elevations (window counts)
views["elev_SBE"] = elev("v24", "v25", 11.0, 34.0, 0.72)
views["elev_CHA"] = elev("v23", "v24", 11.0, 26.0, 0.92)
views["elev_ENT"] = elev("v22", "v23", 6.5, 22.0, 0.6)
views["elev_SED"] = elev("v21", "v22", 7.0, 26.0, 0.55)
views["elev_NE"] = elev("v16", "v17", 11.0, 46.0, 0.55, centre=(13.8, 29.0),
                        note="orthographic from NE normal to the NE end faces NE14/16/18/20")
views["elev_jogs"] = elev("v17", "v18", 9.0, 44.0, 0.55, centre=(13.5, 28.0),
                          note="orthographic from SE normal to the jog faces J15/J17/J19")
views["elev_NW"] = elev("v13", "v14", 12.0, 46.0, 0.62, centre=(-3.0, 35.0),
                        note="orthographic from NW normal to NW_13_14 (tower, NW_9_10)")
views["elev_W_s"] = {"group": "elev", "loc": [-90.0, -30.0, 10.5], "target": [0.0, -30.0, 10.5],
                     "ortho": 38.0, "aspect": 0.66, "res": 1000, "samples": S_EXT, "note": "west, y -49..-11"}
views["elev_W_n"] = {"group": "elev", "loc": [-90.0, 6.0, 10.5], "target": [0.0, 6.0, 10.5],
                     "ortho": 42.0, "aspect": 0.62, "res": 1000, "samples": S_EXT, "note": "west, y -15..27"}
views["elev_S"] = {"group": "elev", "loc": [0.75, -120.0, 10.5], "target": [0.75, 0.0, 10.5],
                   "ortho": 40.0, "aspect": 0.62, "res": 1000, "samples": S_EXT, "note": "south elevation"}
views["elev_N"] = {"group": "elev", "loc": [0.0, 120.0, 12.0], "target": [0.0, 0.0, 12.0],
                   "ortho": 56.0, "aspect": 0.55, "res": 1000, "samples": S_EXT, "note": "north elevation"}

# ---- reference matches (aspect = photo aspect without caption bars)
views["m_featured"] = persp("match", [19.0, -17.0, 1.6], [9.0, -9.2, 3.8], 26, aspect=0.5625,
                            ref="purdue_polytechnic_knoy_featured.jpg", note="modeler camera re-used")
views["m_hist152"] = persp("match", [37.1, -29.5, 1.6], [10.06, -10.6, 8.7], 24, aspect=0.686,
                           ref="hist152_2018_knoy_main_entrance.jpg", note="modeler camera re-used")
views["m_p38"] = persp("match", [22.76, -19.49, 1.6], [8.42, -9.45, 4.0], 26, aspect=0.67,
                       ref="gateway2018_p38_knoy_hall_1984_entrance.jpg", note="modeler camera re-used")
views["m_1125"] = persp("match", [47.0, -8.0, 1.7], [11.8, 11.5, 7.5], 35, aspect=0.625,
                        ref="archives_PPBUC01785_cdm1125_exterior.jpg", note="modeler camera re-used")
views["m_1125_wide"] = persp("match", [38.0, -12.0, 1.7], [10.0, 16.0, 8.0], 22, aspect=0.625,
                             ref="archives_PPBUC01785_cdm1125_exterior.jpg",
                             note="reviewer wide variant: SED + jog faces J19/J17/J15 + tower")
views["m_1126"] = persp("match", [60.0, 0.0, 2.0], [5.0, -12.0, 8.0], 35, aspect=0.65,
                        ref="archives_PPBUC01786_cdm1126_exterior_winter.jpg", note="modeler camera re-used")
views["m_bldg75"] = persp("match", BLDG75["loc"], BLDG75["target"], BLDG75["lens"], aspect=0.486,
                          ref="purdue_campus_bldg75_historic_photo.jpg",
                          note="reviewer ground-level fit (photo is ground level, not elevated)")
views["m_pv"] = persp("match", [8.0, -28.0, 20.5], [0.0, -40.0, 20.5], 24, aspect=0.5625,
                      ref="polytechnic_news_2017_knoy_rooftop_pv.jpg", note="modeler camera re-used")
views["m_top_ortho"] = {"group": "match", "loc": [0.0, 0.0, 150.0], "rot": [0, 0, 0], "ortho": 110,
                        "aspect": 1.0, "res": 1000, "samples": S_EXT,
                        "ref": "esri_world_imagery_z20_mosaic_with_gis_ring.jpg"}
# ECN webcam 67 (2020-06-01 overview, 1920x1080): reviewer least-squares camera solve (solve_cam.py, cache
# folder; 9 landmarks incl. tower/flagpole; rms 6.2 px): loc (-73.53,-91.25,16.98), yaw 41.54 deg (from +X
# CCW), pitch -12.90, roll -1.50, horizontal half-FOV 38.96 deg -> lens 22.26 mm on the 36 mm sensor.
# rot = Euler XYZ of the camera basis [right, up, -forward].
views["m_cam67"] = {"group": "match", "loc": [-73.53, -91.25, 16.98], "rot": [77.0957, 1.4621, -48.7949],
                    "lens": 22.26, "res": 1920, "aspect": 0.5625, "samples": 16,
                    "ref": "ecn_cam67_2020_06_01_overview.jpg",
                    "note": "reviewer solved camera for the ECN cam67 overview (S + W faces, PH, tower)"}
# 1980s east plaza slide (750x502): reviewer solve rms 6.7 px but camera z at the 0.3 m bound and roll -6.0
# deg (slide likely rotated in the scan) -> approximate alignment only.
views["m_shorthand"] = {"group": "match", "loc": [24.11, -2.47, 0.30], "rot": [109.1078, 5.6906, 124.6074],
                        "lens": 19.30, "res": 900, "aspect": 0.6693, "samples": 16,
                        "ref": "purdue_shorthand_1980s_knoy_east_plaza.jpg",
                        "note": "approximate solved camera: CH_A + D 4-storey face, PH, ENT porch"}
views["m_flickr_nw"] = persp("match", [-27.0, 38.0, 1.6], [-15.8, 19.5, 5.5], 30, aspect=0.75, samples=16,
                             ref="flickr_69087768_knoy_west_nw_entrance.jpg",
                             note="approximate hand-placed camera: NW_9_10 + W_8_9 (west entrance)")

# ---- close-ups
views["close_ne_ends"] = persp("close", [40.0, 48.0, 6.0], [12.0, 30.0, 8.0], 24)
views["close_j19"] = persp("close", [32.0, 8.0, 1.8], [16.9, 18.9, 3.0], 28)
views["close_tower"] = persp("close", [-35.0, 50.0, 4.0], [-10.0, 30.0, 14.0], 24)
views["close_wbump"] = persp("close", [-42.0, 2.0, 3.0], [-20.0, 4.7, 3.0], 28)
views["close_terraces"] = persp("close", [45.0, 12.0, 14.0], [2.0, 12.0, 10.0], 28)
views["close_roof"] = persp("close", [30.0, -75.0, 45.0], [0.0, -35.0, 19.0], 45)

# ---- exterior close-ups through glazing
views["glaze_sb_e_L2"] = persp("glaze", [24.0, -37.0, 6.6], [13.0, -33.0, 6.6], 35)
views["glaze_sed"] = persp("glaze", [21.9, -0.5, 2.2], [16.2, 5.1, 2.0], 28)
views["glaze_ne14_L3"] = persp("glaze", [20.0, 52.0, 11.5], [8.6, 43.2, 11.2], 35)

# ---- interiors (first eight re-use modeler camera positions; last two are reviewer cameras)
views["int_lobby"] = persp("int", [4.73, -7.23, 1.6], [2.6, -14.2, 1.2], 18, R_INT, S_INT, exposure=0.3)
views["int_lobby_to_entrance"] = persp("int", [1.8, -10.6, 1.65], [9.0, -10.2, 1.6], 18, R_INT, S_INT,
                                       exposure=0.3)
views["int_lab_L1"] = persp("int", [11.0, -28.8, 2.1], [-6.0, -40.0, 1.0], 16, R_INT, S_INT, exposure=0.3)
views["int_lab_L3"] = persp("int", [10.6, -30.9, 11.0], [-2.0, -38.0, 9.9], 16, R_INT, S_INT, exposure=0.3)
views["int_corridor_L2"] = persp("int", [-10.6, -30.0, 6.6], [-10.6, -8.0, 6.4], 20, R_INT, S_INT,
                                 exposure=0.3)
views["int_stair_B"] = persp("int", [-12.3, -5.5, 6.7], [-13.8, -1.6, 7.6], 14, R_INT, S_INT, exposure=0.3)
views["int_office_SBE_L2"] = persp("int", [14.4, -33.0, 6.7], [16.6, -33.0, 6.4], 16, R_INT, S_INT,
                                   exposure=0.3, note="reviewer: east office looking out of the SB_E strip")
views["int_L1_SED"] = persp("int", [14.8, 6.54, 2.0], [16.22, 5.13, 1.9], 16, R_INT, S_INT, exposure=0.3,
                            note="reviewer: L1 room behind the SED strip")

# ---- cutaways
PLAN = {"group": "cut", "loc": [0.0, 0.0, 100.0], "rot": [0, 0, 0], "ortho": 100, "aspect": 1.75,
        "exposure": -0.2, "res": 1100, "samples": S_INT}
for k, z in ((1, 2.45), (2, 6.92), (3, 11.39), (4, 15.86), (5, 20.33)):
    v = dict(PLAN)
    v["cuts"] = [[[0, 0, 1], [0, 0, z]]]
    views["plan_L%d" % k] = v
views["section_ew_lobby"] = {"group": "cut", "loc": [0.0, -150.0, 12.0], "target": [0.0, 0.0, 12.0],
                             "ortho": 52, "aspect": 0.62, "res": 1000, "samples": S_INT,
                             "cuts": [[[0, -1, 0], [0, -10.5, 0]]]}
views["section_ew_s"] = {"group": "cut", "loc": [0.0, -150.0, 12.0], "target": [0.0, 0.0, 12.0],
                         "ortho": 52, "aspect": 0.62, "res": 1000, "samples": S_INT,
                         "cuts": [[[0, -1, 0], [0, -33.0, 0]]]}
views["section_ns_mid"] = {"group": "cut", "loc": [150.0, 0.0, 12.0], "target": [0.0, 0.0, 12.0],
                           "ortho": 100, "aspect": 0.36, "res": 1300, "samples": S_INT,
                           "cuts": [[[1, 0, 0], [-2.0, 0, 0]]]}
views["section_ne_diag"] = {"group": "cut", "loc": [80.0, 80.0, 10.0], "target": [0.0, 0.0, 10.0],
                            "ortho": 60, "aspect": 0.5, "res": 1100, "samples": S_INT,
                            "cuts": [[[0.7071, 0.7071, 0], [6.0, 6.0, 0]]],
                            "note": "section parallel to the D line through the NE wing (x + y = 12)"}
views["cut3d_L1"] = persp("cut", [60.0, -80.0, 60.0], [0.0, -5.0, 0.0], 30, 1000, S_INT, exposure=-0.3,
                          cuts=[[[0, 0, 1], [0, 0, 2.45]]])
views["cut3d_L2"] = persp("cut", [60.0, -80.0, 64.0], [0.0, -5.0, 4.5], 30, 1000, S_INT, exposure=-0.3,
                          cuts=[[[0, 0, 1], [0, 0, 6.92]]])
views["cut3d_lobby"] = persp("cut", [22.0, -28.0, 18.0], [4.0, -10.0, 0.5], 30, 1000, S_INT, exposure=-0.3,
                             cuts=[[[0, 0, 1], [0, 0, 3.3]]])

OUT = sys.argv[1] if len(sys.argv) > 1 else "review_views.json"
doc = {"about": "Independent reviewer cameras for knoy_hall r01 (asset-local metres; cut [n, p] removes "
                "points with (x - p).n > 0). Generated by make_views.py.",
       "defaults": {"res": 900, "samples": 12, "exposure": -0.4, "aspect": 0.62},
       "views": views}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(doc, f, indent=1)
groups = {}
for k, v in views.items():
    groups.setdefault(v["group"], []).append(k)
print("wrote", OUT, len(views), {g: len(k) for g, k in groups.items()})
