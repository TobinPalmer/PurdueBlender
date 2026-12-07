"""Fit a pinhole camera to the Structurepoint 2017 photo (spoint_02, SE + NE faces) and measure SE-face heights.

Joint fit. Camera level, verticals vertical (true for this architectural photo). Unknowns: camera X, Y (local
frame) and heading (grid search + refinement); focal f and principal x (linear, horizontal); principal y, camera
height h and the common heights of each horizontal feature group (linear, vertical).
- Horizontal observations: SE window centres (pale-glass runs on a scanline through the tall panes) at the window
  centre positions measured on the 2015 MSKTD study plans (idx105/106/109-112, symmetrised), and the two corners.
- Vertical observations: coping top = 9.66 m (Indiana 2017-18 LiDAR edge band p95) along the sky edge (automatic,
  visible for u ~0-6.5 m); SE storefront door threshold = 0.0 m; and, with unknown common heights, the upper sill
  tops, upper crowns, transoms, lower bars, keystone tops, ground-window heads and bottoms of several windows
  (rows read from 10-px grid crops zoom_sp02_*.jpg, about +-2 view px).
Every feature height then follows from its image row and its depth.
Coordinates: 1600-px-wide view of the 2096 x 1034 original (scale 1.31).
Writes second_pass/research_spoint02_fit.json.
"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
RAW = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\american_railway_building\sources")
OUT = WC / "audit" / "american_railway_building" / "second_pass" / "research_spoint02_fit.json"

A = np.array([3.024857, 7.573456])
C = np.array([-3.981125, -8.889172])
B = np.array([8.275253, 1.16824])
L_SE = float(np.linalg.norm(B - C))
e_se = (B - C) / L_SE
e_ne = (A - B) / float(np.linalg.norm(A - B))
n_se = np.array([e_se[1], -e_se[0]])
n_ne = np.array([e_ne[1], -e_ne[0]])
SE_U = [2.05, 4.17, 6.85, 9.01, 11.68, 13.81]
Z_COPING = 9.66

im = Image.open(sorted(RAW.glob("spoint_02_*"))[0]).convert("RGB")
a = np.asarray(im).astype(int)
Hn, Wn = a.shape[:2]
S = Wn / 1600.0
VH = Hn / S
r, g, b = a[..., 0], a[..., 1], a[..., 2]
sky = (b > 140) & (b > r + 35) & (b > g + 5)
glass = (g > r + 8) & (np.abs(g - b) < 40) & (b > r) & (g > 110)


def first_nonsky(xv):
    x = int(round(xv * S))
    col = sky[:, x]
    if not col[:6].all():
        return None
    for y in range(6, Hn - 4):
        if not col[y:y + 4].any():
            return y / S
    return None


def glass_runs(p0, p1, minlen=4):
    n = int(max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1])) * S) + 1
    xs = np.linspace(p0[0], p1[0], n)
    ys = np.linspace(p0[1], p1[1], n)
    v = np.array([glass[int(round(y * S)), int(round(x * S))] for x, y in zip(xs, ys)])
    runs, k = [], 0
    while k < n:
        if v[k]:
            j = k
            while j < n and v[j]:
                j += 1
            if j - k >= minlen:
                runs.append((float(xs[k]), float(xs[j - 1])))
            k = j
        else:
            k += 1
    merged = []
    for r0, r1 in runs:
        if merged and r0 - merged[-1][1] < 6:
            merged[-1] = (merged[-1][0], r1)
        else:
            merged.append((r0, r1))
    return merged


se_runs = [rr for rr in glass_runs((300, 459.3), (1110, 328.0)) if rr[1] - rr[0] > 18]
assert len(se_runs) == 6, se_runs
hx_u = SE_U + [0.0, L_SE]
hx_x = [(x0 + x1) / 2 for x0, x1 in se_runs] + [286.0, 1125.5]
hx_w = [1.0] * 6 + [0.7, 0.7]
HP = np.array([C + u * e_se for u in hx_u])
HX = np.array(hx_x)
HW = np.array(hx_w)

cop = [(xv, first_nonsky(xv)) for xv in range(292, 751, 30)]
cop = [(x, y) for x, y in cop if y is not None]
# vertical groups: name -> list of (u, y); None = known height
VG = {
    "threshold": (0.0, [(7.93, 741.6)]),
    "sill_top": (None, [(2.05, 522.5), (4.17, 518.7), (6.85, 505.7), (13.81, 460.0)]),
    "crown": (None, [(2.05, 373.7), (4.17, 356.0), (6.85, 331.7), (13.81, 236.0)]),
    "spring": (None, [(2.05, 413.0), (13.81, 298.0)]),
    "lower_bar": (None, [(2.05, 486.0), (13.81, 406.0)]),
    "keystone_top": (None, [(2.05, 341.0), (4.17, 319.5), (6.85, 287.4), (13.81, 183.0)]),
    "ground_head": (None, [(2.05, 591.0), (13.81, 558.0)]),
    "ground_bottom": (None, [(2.05, 646.0), (13.81, 642.0)]),
}
GROUPS = [k for k, (z, _) in VG.items() if z is None]


def evaluate(cam, psi, full=False):
    fwd = np.array([math.cos(psi), math.sin(psi)])
    right = np.array([fwd[1], -fwd[0]])
    d = HP - cam
    depth = d @ fwd
    if (depth <= 2.0).any():
        return None
    t = (d @ right) / depth
    M = np.stack([np.ones_like(t), t], 1) * HW[:, None]
    (cx, f), *_ = np.linalg.lstsq(M, HX * HW, rcond=None)
    if f <= 100:
        return None
    hres = cx + f * t - HX

    def u_of_x(x):
        tt = (x - cx) / f
        ray = fwd + tt * right
        # cam + s*ray = C + u*e_se
        Mm = np.array([[ray[0], -e_se[0]], [ray[1], -e_se[1]]])
        s, u = np.linalg.solve(Mm, C - cam)
        return u

    def dep(u):
        return float((C + u * e_se - cam) @ fwd)

    rows, rhs, tags = [], [], []
    ncol = 2 + len(GROUPS)
    for x, y in cop:
        dd = dep(u_of_x(x))
        row = np.zeros(ncol)
        row[0], row[1] = 1.0, f / dd
        rows.append(row)
        rhs.append(y + f * Z_COPING / dd)
        tags.append(("coping", x, y))
    for name, (z, pts) in VG.items():
        for u, y in pts:
            dd = dep(u)
            row = np.zeros(ncol)
            row[0], row[1] = 1.0, f / dd
            if z is None:
                row[2 + GROUPS.index(name)] = -f / dd
                rhs.append(y)
            else:
                rhs.append(y + f * z / dd)
            rows.append(row)
            tags.append((name, u, y))
    Mv, yv = np.array(rows), np.array(rhs)
    sol, *_ = np.linalg.lstsq(Mv, yv, rcond=None)
    vres = Mv @ sol - yv
    cost = float(np.sum((hres * HW) ** 2) + np.sum(vres ** 2))
    if not full:
        return cost
    return dict(cost=cost, cx=float(cx), f=float(f), cy=float(sol[0]), h=float(sol[1]),
                groups={k: float(sol[2 + i]) for i, k in enumerate(GROUPS)}, hres=hres, vres=vres, tags=tags,
                fwd=fwd, dep=dep, u_of_x=u_of_x)


best = None
for X in np.arange(-10, 46, 1.5):
    for Y in np.arange(-46, 6, 1.5):
        cam = np.array([X, Y])
        if (cam - C) @ n_se < 3 or (cam - B) @ n_ne < 0.3:
            continue
        mid = C + 0.5 * L_SE * e_se - cam
        brg = math.degrees(math.atan2(mid[1], mid[0]))
        for dpsi in range(-40, 41, 2):
            psi = math.radians(brg + dpsi)
            c = evaluate(cam, psi)
            if c is not None and (best is None or c < best[0]):
                best = (c, X, Y, psi)
state = np.array([best[1], best[2], best[3]])
step = np.array([0.75, 0.75, math.radians(1.0)])
cur = best[0]
for _ in range(400):
    improved = False
    for i in range(3):
        for sgn in (1, -1):
            s2 = state.copy()
            s2[i] += sgn * step[i]
            c = evaluate(s2[:2], s2[2])
            if c is not None and c < cur:
                state, cur, improved = s2, c, True
    if not improved:
        step *= 0.5
        if step[0] < 2e-4:
            break
R = evaluate(state[:2], state[2], full=True)
cam, psi, f, cx, cy, h = state[:2], state[2], R["f"], R["cx"], R["cy"], R["h"]
fwd = R["fwd"]


def z_at(u, y):
    return h - (y - cy) * R["dep"](u) / f


feat = {
    "w1 keystone top": (2.05, 341.0), "w1 crown": (2.05, 373.7), "w1 spring/transom": (2.05, 413.0),
    "w1 lower bar": (2.05, 486.0), "w1 sill top": (2.05, 522.5), "w1 sill bottom": (2.05, 532.0),
    "g1 lintel top": (2.05, 577.5), "g1 head": (2.05, 591.0), "g1 bottom": (2.05, 646.0),
    "w2 keystone top": (4.17, 319.5), "w2 crown": (4.17, 356.0), "w2 sill top": (4.17, 518.7),
    "w3 keystone top": (6.85, 287.4), "w3 crown": (6.85, 331.7), "w3 sill top": (6.85, 505.7),
    "w6 keystone top": (13.81, 183.0), "w6 crown": (13.81, 236.0), "w6 spring/transom": (13.81, 298.0),
    "w6 lower bar": (13.81, 406.0), "w6 sill top": (13.81, 460.0), "w6 sill bottom": (13.81, 477.0),
    "g6 lintel top": (13.81, 539.0), "g6 head": (13.81, 558.0), "g6 bottom": (13.81, 642.0),
    "g6 sill bottom": (13.81, 656.0),
    "door head": (7.93, 577.5), "door threshold": (7.93, 741.6), "barn light top": (6.43, 604.0),
    "barn light bottom": (6.43, 631.0),
    "C cornice top (grid)": (0.0, 264.5), "C cornice bottom (grid)": (0.0, 291.0),
    "C corner block top (grid)": (0.0, 327.0), "C corner block bottom (grid)": (0.0, 350.0),
    "C coping top (grid)": (0.0, 180.5), "C coping top (sky edge x=292)": (0.0, cop[0][1]),
}
heights = {k: round(float(z_at(u, y)), 3) for k, (u, y) in feat.items()}
W_IMG, H_IMG = 1600.0, VH
yaw_blender = math.degrees(math.atan2(-fwd[0], fwd[1]))
cam_json = {
    "location_local_m": [round(float(cam[0]), 3), round(float(cam[1]), 3), round(float(h), 3)],
    "distance_to_SE_face_m": round(float((cam - C) @ n_se), 2),
    "heading_deg_math": round(math.degrees(psi) % 360, 2),
    "blender_rotation_deg": [90.0, 0.0, round(yaw_blender, 2)],
    "focal_px_view": round(f, 2), "focal_mm_36mm_sensor_horizontal_fit": round(f * 36.0 / W_IMG, 3),
    "principal_px_view": [round(cx, 1), round(cy, 1)],
    "shift_x": round((W_IMG / 2 - cx) / W_IMG, 4), "shift_y": round((cy - H_IMG / 2) / W_IMG, 4),
    "render_size": [1600, int(round(H_IMG))], "cost": round(R["cost"], 2),
    "horizontal_residuals_px": [round(float(x), 2) for x in R["hres"]],
    "vertical_residuals_px": [[t[0], round(float(t[1]), 2), round(float(v), 2)] for t, v in zip(R["tags"], R["vres"])],
    "group_heights_m": {k: round(v, 3) for k, v in R["groups"].items()},
}
res = {"image": list(im.size), "view_scale": S, "se_glass_runs": [[round(x, 1) for x in rr] for rr in se_runs],
       "coping_sky_edge": [[x, round(y, 1)] for x, y in cop], "camera": cam_json, "feature_heights_m": heights,
       "plan_u_used": SE_U, "method": __doc__.strip()}
OUT.write_text(json.dumps(res, indent=1))
print(json.dumps({k: v for k, v in cam_json.items() if k != "vertical_residuals_px"}, indent=0))
print("max |vres|", round(float(np.max(np.abs(R["vres"]))), 2), "rms vres", round(float(np.sqrt(np.mean(R["vres"] ** 2))), 2))
for k, v in heights.items():
    print(f"  {k:32s} {v:7.3f}")
