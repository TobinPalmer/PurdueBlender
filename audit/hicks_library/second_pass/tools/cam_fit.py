"""Fit the PHYS23_NE camera (single photo, known 3D points) and measure photo features on known planes.

python cam_fit.py <out_json>

v1: pinhole, axis-aligned box, 8 control points (output kept in research/cam_fit_phys23.json).
v2 (2026-12-07): the box is rotated 0.38 deg CCW about its centre (GIS ring orientation); optional
radial distortion k1 (u = c + f*x*(1+k1*r^2)); two more control points (berm cheek tops at the faces);
feature rays are intersected with the face plane AND with candidate glazing planes 1.12 m (LiDAR lower
bound) and 1.60 m (estimate) behind the face; output includes a Blender camera.
Pure numpy Levenberg-Marquardt. Local frame = asset local frame (metres). "Box frame" = local frame
rotated -0.38 deg about the box centre, i.e. axis-aligned with the pavilion walls; feature
intersections are reported in box-frame coordinates (what the builder uses).
The 2D points were read off cache scratch phys_grid.jpg / phys_zoom_*.jpg (original 616x409 px).
"""
import json
import math
import sys

import numpy as np

W, H = 616, 409
E, Wf, S, N = 13.13, -13.08, -7.55, 6.35   # box-frame wall faces (LiDAR roof edges + ~0.08 m)
ZT, ZB = 4.80, 1.55                        # parapet top, berm height at the face
CX, CY = 0.5 * (E + Wf), 0.5 * (S + N)     # box centre (0.025, -0.60)
TH = math.radians(0.38)                    # box rotation (CCW) to match the GIS ring
CT, ST = math.cos(TH), math.sin(TH)


def rot(xb, yb):
    """box frame -> local frame"""
    dx, dy = xb - CX, yb - CY
    return CX + CT * dx - ST * dy, CY + ST * dx + CT * dy


def unrot(x, y):
    """local frame -> box frame"""
    dx, dy = x - CX, y - CY
    return CX + CT * dx + ST * dy, CY - ST * dx + CT * dy


def P(xb, yb, z):
    x, y = rot(xb, yb)
    return (x, y, z)


# (label, 3D local, 2D px, weight)
PTS = [
    ("NE top corner", P(E, N, ZT), (311, 34), 1.0),
    ("SE top corner", P(E, S, ZT), (129, 161), 1.0),
    ("NW top corner", P(Wf, N, ZT), (531, 194), 1.0),
    ("hip top (NE corner at berm top)", P(E, N, ZB), (311, 186), 1.0),
    ("hip toe (ring NE corner)", (15.682, 8.773, 0.05), (316, 386), 0.8),
    ("NE berm east toe end (ring)", (15.69, 4.853, 0.05), (114, 286), 0.8),
    ("NE berm north toe end (ring)", (8.551, 8.759, 0.05), (535, 274), 0.8),
    ("NW berm cheek toe (ring)", (-8.743, 8.762, 0.05), (577, 252), 0.5),
    ("NW berm cheek top at N face (ring cheek x)", P(-8.57, N, ZB), (527, 225), 0.4),
    ("SE berm cheek top at E face (ring cheek y)", P(E, -2.42, ZB), (161, 210), 0.4),
]


def basis(p):
    cx, cy, cz, psi, th, ph = p[:6]
    fwd = np.array([math.cos(th) * math.cos(psi), math.cos(th) * math.sin(psi), math.sin(th)])
    r0 = np.array([math.sin(psi), -math.cos(psi), 0.0])
    u0 = np.cross(r0, fwd)
    right = math.cos(ph) * r0 + math.sin(ph) * u0
    up = -math.sin(ph) * r0 + math.cos(ph) * u0
    return np.array([cx, cy, cz]), fwd, right, up


def project(p, X):
    C, fwd, right, up = basis(p)
    f, k1 = p[6], p[7]
    d = np.asarray(X, float) - C
    zc = d @ fwd
    xn, yn = (d @ right) / zc, (d @ up) / zc
    k = 1.0 + k1 * (xn * xn + yn * yn)
    return np.array([W / 2 + f * xn * k, H / 2 - f * yn * k])


ZB_POINTS = {"hip top (NE corner at berm top)", "NW berm cheek top at N face (ring cheek x)",
             "SE berm cheek top at E face (ring cheek y)"}


def pt3(p, lab, X):
    """v2b: when p has a 9th entry it is the berm height at the face (shared by the berm-top points)"""
    if len(p) > 8 and lab in ZB_POINTS:
        return (X[0], X[1], p[8])
    return X


def resid(p):
    out = []
    for lab, X, uv, w in PTS:
        out.extend(w * (project(p, pt3(p, lab, X)) - np.array(uv, float)))
    return np.array(out)


def fit(p0, free):
    p = np.array(p0, float)
    idx = [i for i in range(len(p)) if free[i]]
    lam = 1e-2
    for _ in range(800):
        r = resid(p)
        J = np.zeros((len(r), len(idx)))
        for j, k in enumerate(idx):
            dp = np.zeros(len(p))
            dp[k] = 1e-6 * max(1.0, abs(p[k]))
            J[:, j] = (resid(p + dp) - r) / dp[k]
        A = J.T @ J
        g = J.T @ r
        step = np.linalg.solve(A + lam * np.diag(np.diag(A)) + 1e-12 * np.eye(len(idx)), -g)
        pn = p.copy()
        pn[idx] += step
        if (resid(pn) ** 2).sum() < (r ** 2).sum():
            p, lam = pn, lam * 0.5
        else:
            lam *= 4
        if np.linalg.norm(step) < 1e-10 or lam > 1e12:
            break
    return p


def undist(p, uv):
    f, k1 = p[6], p[7]
    xd, yd = (uv[0] - W / 2) / f, (H / 2 - uv[1]) / f
    xn, yn = xd, yd
    for _ in range(60):
        k = 1.0 + k1 * (xn * xn + yn * yn)
        xn, yn = xd / k, yd / k
    return xn, yn


def ray_plane(p, uv, n, c):
    C, fwd, right, up = basis(p)
    xn, yn = undist(p, uv)
    d = fwd + xn * right + yn * up
    t = (c - n @ C) / (n @ d)
    X = C + t * d
    xb, yb = unrot(X[0], X[1])
    return [round(float(xb), 3), round(float(yb), 3), round(float(X[2]), 3)]


def plane_x(xb):
    n = np.array([CT, ST, 0.0])
    q = np.array(list(rot(xb, CY)) + [0.0])
    return n, float(n @ q)


def plane_y(yb):
    n = np.array([-ST, CT, 0.0])
    q = np.array(list(rot(CX, yb)) + [0.0])
    return n, float(n @ q)


GROUND = (np.array([0.0, 0.0, 1.0]), 0.0)

FEAT_E = [
    ("E: box SE vertical edge (mid)", (128, 180)),
    ("E: small opening left edge", (133, 206)),
    ("E: small opening right edge / pier left", (150, 206)),
    ("E: small opening top", (141, 198)),
    ("E: small opening bottom", (141, 214)),
    ("E: pier right / main recess left", (159, 205)),
    ("E: SE berm cheek top at face", (161, 210)),
    ("E: fascia bottom edge a", (169, 196)),
    ("E: fascia bottom edge b", (220, 184)),
    ("E: fascia bottom edge c", (269, 168)),
    ("E: main recess right end", (269, 172)),
]
FEAT_N = [
    ("N: recess left (NE cheek side) top", (415, 184)),
    ("N: pier1 left", (450, 215)),
    ("N: pier1 right", (468, 215)),
    ("N: pier2 left", (504, 220)),
    ("N: pier2 right", (512, 220)),
    ("N: soffit band top over glazing", (486, 206)),
    ("N: NW berm cheek top at face", (527, 225)),
    ("N: NE berm cheek top at face (end of berm top edge)", (410, 200)),
]
FEAT_G = [("G: ground under pier1 (if visible)", (459, 231))]


def report(p, tag):
    C, fwd, right, up = basis(p)
    f, k1 = float(p[6]), float(p[7])
    rep = {"model": tag,
           "camera": {"position": [round(float(v), 3) for v in C], "yaw_deg": round(math.degrees(p[3]), 3),
                      "pitch_deg": round(math.degrees(p[4]), 3), "roll_deg": round(math.degrees(p[5]), 3),
                      "f_px": round(f, 2), "k1": round(k1, 5),
                      "hfov_deg_pinhole": round(math.degrees(2 * math.atan(W / 2 / f)), 2),
                      "lens_mm_36": round(f * 36 / W, 3)},
           "rms_px": round(float(np.sqrt((resid(p) ** 2).mean())), 3), "points": []}
    if len(p) > 8:
        rep["camera"]["berm_height_at_face_fitted"] = round(float(p[8]), 3)
    for lab, X, uv, w in PTS:
        pr = project(p, pt3(p, lab, X))
        rep["points"].append({"label": lab, "w": w, "obs": uv, "proj": [round(float(v), 1) for v in pr],
                              "err_px": round(float(np.linalg.norm(pr - np.array(uv))), 2)})
    R = np.column_stack([right, up, -fwd])
    sy = math.sqrt(R[0, 0] ** 2 + R[1, 0] ** 2)
    ex = math.atan2(R[2, 1], R[2, 2])
    ey = math.atan2(-R[2, 0], sy)
    ez = math.atan2(R[1, 0], R[0, 0])
    rep["blender"] = {"location": [round(float(v), 4) for v in C], "rotation_euler_xyz": [ex, ey, ez],
                      "lens_mm": f * 36 / W, "sensor_width": 36, "sensor_fit": "HORIZONTAL", "res": [W, H],
                      "k1_for_photo_undistort": k1,
                      "note": "pinhole render of this camera matches the photo after undistorting the photo with k1"}
    feats = []
    for lab, uv in FEAT_E:
        feats.append({"label": lab, "uv": uv,
                      "face_x13.13": ray_plane(p, uv, *plane_x(E)),
                      "glaz_d1.12": ray_plane(p, uv, *plane_x(E - 1.12)),
                      "glaz_d1.60": ray_plane(p, uv, *plane_x(E - 1.60))})
    for lab, uv in FEAT_N:
        feats.append({"label": lab, "uv": uv,
                      "face_y6.35": ray_plane(p, uv, *plane_y(N)),
                      "glaz_d1.12": ray_plane(p, uv, *plane_y(N - 1.12)),
                      "glaz_d1.60": ray_plane(p, uv, *plane_y(N - 1.60))})
    for lab, uv in FEAT_G:
        feats.append({"label": lab, "uv": uv, "ground": ray_plane(p, uv, *GROUND)})
    rep["features_box_frame"] = feats
    return rep


p0 = np.array([16.688, 9.743, 0.702, math.radians(-134.96), math.radians(7.6), math.radians(0.21), 281.6, 0.0])
p_pin = fit(p0, [1, 1, 1, 1, 1, 1, 1, 0])
p_rad = fit(p_pin, [1, 1, 1, 1, 1, 1, 1, 1])
p_zb = fit(np.append(p_rad, ZB), [1, 1, 1, 1, 1, 1, 1, 1, 1])
out = {"version": 2, "box_frame": {"centre": [CX, CY], "rotation_deg_ccw": 0.38,
                                   "faces": {"E": E, "W": Wf, "S": S, "N": N}, "ZT": ZT, "ZB": ZB},
       "pinhole": report(p_pin, "pinhole (k1 = 0)"), "radial": report(p_rad, "radial k1"),
       "radial_zb": report(p_zb, "radial k1 + free berm height at the face (v2b)")}
sane = abs(p_rad[7]) < 0.6 and 150 < p_rad[6] < 600
out["radial_is_sane"] = bool(sane)
out["recommended"] = "radial" if sane and out["radial"]["rms_px"] < out["pinhole"]["rms_px"] - 0.3 else "pinhole"
json.dump(out, open(sys.argv[1], "w"), indent=1)
for key in ("pinhole", "radial", "radial_zb"):
    rr = out[key]
    print(key, json.dumps(rr["camera"]), "rms", rr["rms_px"])
    for q in rr["points"]:
        print("  P", q["label"], q["obs"], q["proj"], q["err_px"])
rr = out[out["recommended"]]
print("recommended:", out["recommended"])
for q in rr["features_box_frame"]:
    print("  F", q["label"], q["uv"], {k: v for k, v in q.items() if k not in ("label", "uv")})
