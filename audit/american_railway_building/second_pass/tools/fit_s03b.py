# Refit the S03 camera (Rail-Building-1.jpg, 1396x930) from the SW-face window corners of fit_s03.py PLUS
# vertical-edge constraints on the SE face (window left jambs and corner C), so the SE-face foreshortening
# is fixed too (a single-plane fit leaves the camera position along the SW face poorly constrained).
#   python fit_s03b.py <out.json> [--k1]     (--k1 also fits one radial distortion term, for diagnosis only)
import json, math, sys
import numpy as np

L, W = 15.85466274666689, 8.282116078126856
ROT = math.radians(39.37181979057327)
ORG = np.array([-0.4781379699707031, -0.6578778028488159])
CS, SN = math.cos(ROT), math.sin(ROT)
FACES = {"SE": ((-L / 2, -W / 2), (1, 0), (0, -1)), "NW": ((L / 2, W / 2), (-1, 0), (0, 1)),
         "SW": ((-L / 2, W / 2), (0, -1), (-1, 0)), "NE": ((L / 2, -W / 2), (0, 1), (1, 0))}
IMW, IMH = 1396, 930
USE_K1 = "--k1" in sys.argv


def F(face, u, z, d=0.0):
    p0, t, n = FACES[face]
    xb, yb = p0[0] + u * t[0] + d * n[0], p0[1] + u * t[1] + d * n[1]
    return np.array([ORG[0] + CS * xb - SN * yb, ORG[1] + SN * xb + CS * yb, z])


def to_b(P):
    X, Y = P[0] - ORG[0], P[1] - ORG[1]
    return CS * X + SN * Y, -SN * X + CS * Y


def rot(ex, ey, ez):
    cx, sx, cy, sy, cz, sz = math.cos(ex), math.sin(ex), math.cos(ey), math.sin(ey), math.cos(ez), math.sin(ez)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Rz @ Ry @ Rx


def project(p, P):
    R = rot(p[3], p[4], p[5])
    pc = (P - p[:3]) @ R
    xn, yn = pc[:, 0] / -pc[:, 2], pc[:, 1] / -pc[:, 2]
    if USE_K1:
        s = 1 + p[7] * (xn * xn + yn * yn)
        xn, yn = xn * s, yn * s
    return np.stack([IMW / 2 + p[6] * xn, IMH / 2 - p[6] * yn], 1)


# SW-face points (face, u, z, x_px, y_px), as in fit_s03.py
FIT = [
    ("SW", 5.935, 3.477, 581.5, 470.0), ("SW", 6.805, 3.477, 662.3, 464.0),
    ("SW", 1.475, 3.477, 274.6, 512.0), ("SW", 2.345, 3.477, 327.7, 510.0),
    ("SW", 3.381, 3.477, 392.3, 497.0), ("SW", 4.901, 3.477, 500.0, 492.0),
    ("SW", 5.935, 2.349, 577.1, 585.0), ("SW", 6.805, 2.349, 662.9, 583.6),
    ("SW", 5.935, 1.387, 577.1, 695.7), ("SW", 6.805, 1.387, 662.9, 697.1),
    ("SW", 1.475, 2.349, 261.4, 607.9), ("SW", 2.345, 2.349, 315.0, 606.4),
    ("SW", 1.475, 1.387, 261.4, 697.9), ("SW", 2.345, 1.387, 315.0, 697.9),
]
# SE-face vertical edges (face, u, d, x_px, y_px): the brick face ends at the left jamb of each upper arch
# window (u = centre - 0.585) and at corner C; read from grid crops g_0..g_2 (cache dev/s03fit2)
VLINES = [
    ("SE", 1.465, 0.0, 879.0, 470.0), ("SE", 3.585, 0.0, 953.0, 480.0), ("SE", 6.265, 0.0, 1024.0, 500.0),
    ("SE", 8.425, 0.0, 1064.0, 510.0), ("SE", 11.095, 0.0, 1106.0, 520.0), ("SE", 13.225, 0.0, 1128.0, 530.0),
    ("SE", 0.0, 0.0, 800.0, 200.0), ("SE", 0.0, 0.0, 800.0, 320.0),
]


def resid(p):
    P = np.array([F(f, u, z) for f, u, z, _, _ in FIT])
    obs = np.array([(x, y) for *_, x, y in FIT])
    r = list((project(p, P) - obs).ravel())
    for f, u, d, x, y in VLINES:
        a, b = project(p, np.array([F(f, u, 0.0, d), F(f, u, 10.0, d)]))
        t = (y - a[1]) / (b[1] - a[1])
        r.append(a[0] + t * (b[0] - a[0]) - x)
    return np.array(r)


def lm(p):
    lam = 1e-3
    r = resid(p)
    for it in range(400):
        J = np.zeros((r.size, p.size))
        for k in range(p.size):
            h = 1e-6 * max(1.0, abs(p[k]))
            q = p.copy(); q[k] += h
            J[:, k] = (resid(q) - r) / h
        A = J.T @ J
        g = J.T @ r
        while True:
            dp = -np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), g)
            rn = resid(p + dp)
            if rn @ rn < r @ r:
                p, r, lam = p + dp, rn, max(lam / 3, 1e-9)
                break
            lam *= 4
            if lam > 1e9:
                return p, r
        if np.abs(dp).max() < 1e-10:
            break
    return p, r


best = None
for yaw0 in (-30, -20, -10, 0):
    for dist in (7, 10, 14, 18):
        for off in (1.5, 4.0, 7.0):
            xb, yb = -L / 2 - dist, -W / 2 - off
            X = ORG[0] + CS * xb - SN * yb; Y = ORG[1] + SN * xb + CS * yb
            p0 = [X, Y, 1.6, math.radians(101), 0.0, math.radians(yaw0), 900.0] + ([0.0] if USE_K1 else [])
            p, r = lm(np.array(p0))
            rms = math.sqrt((r @ r) / len(r))
            if best is None or rms < best[2]:
                best = (p, r, rms)
p, r, rms = best
n2 = 2 * len(FIT)
R = rot(p[3], p[4], p[5])
out = {"method": "pinhole fit to 14 SW-face window corners plus 8 SE-face vertical-edge constraints (tools/fit_s03b.py)",
       "camera": {"location": list(map(float, p[:3])), "rotation_euler_deg": [math.degrees(v) for v in p[3:6]],
                  "focal_px": float(p[6]), "lens_mm_36mm_sensor": float(p[6] / IMW * 36.0), "resolution": [IMW, IMH]},
       "k1": float(p[7]) if USE_K1 else None,
       "camera_building_frame": list(map(float, to_b(p[:3]))), "rms_px": rms,
       "rms_sw_points_px": math.sqrt((r[:n2] @ r[:n2]) / len(FIT)),
       "se_vline_residuals_px": [[VLINES[i][1], round(float(r[n2 + i]), 2)] for i in range(len(VLINES))],
       "fit_residuals_px": [[FIT[i][1], FIT[i][2], round(float(r[2 * i]), 2), round(float(r[2 * i + 1]), 2)] for i in range(len(FIT))],
       "features": {}}
# back-project SW-face features (same pixel readings as fit_s03.py) onto the SW wall plane (pinhole only)
FEAT = [
    ("upper_right_rect_head_left", 581.5, 258.5, 0), ("upper_right_rect_head_right", 662.3, 256.0, 0),
    ("upper_left_rect_head_left", 274.6, 348.5, 0), ("upper_left_rect_head_right", 327.7, 344.6, 0),
    ("arch_crown", 448.5, 237.7, 0),
    ("arch_impost_left_top", 388.5, 324.0, 0), ("arch_impost_left_bot", 388.5, 335.0, 0),
    ("arch_impost_right_top", 506.5, 293.0, 0), ("arch_impost_right_bot", 506.5, 304.0, 0),
    ("tablet_TL", 288.5, 189.0, 0.02), ("tablet_BL", 288.5, 221.5, 0.02),
    ("tablet_TR", 663.0, 54.6, 0.02), ("tablet_BR", 663.0, 81.5, 0.02),
    ("date1926_TL", 604.0, 185.0, 0.02), ("date1926_BR", 638.0, 212.0, 0.02),
    ("dateblank_TL", 294.0, 281.5, 0.02), ("dateblank_BR", 317.0, 301.0, 0.02),
    ("cornerC_block_TL", 769.0, 55.0, 0.02), ("cornerC_block_BL", 769.0, 101.0, 0.02),
    ("door_head_left", 397.0, 601.0, 0), ("door_head_right", 467.0, 601.0, 0), ("door_bottom_mid", 432.0, 846.0, 0),
    ("surround_top_left", 376.0, 576.0, 0.04), ("surround_top_right", 490.0, 576.0, 0.04),
    ("light_left_mid", 342.0, 645.0, 0.25), ("light_right_mid", 515.0, 640.0, 0.25),
    ("card_reader", 358.5, 743.5, 0.02),
]
if not USE_K1:
    Cb = np.array(to_b(p[:3]))
    for name, x, y, dd in FEAT:
        v = R @ np.array([(x - IMW / 2) / p[6], -(y - IMH / 2) / p[6], -1.0])
        vb = np.array([CS * v[0] + SN * v[1], -SN * v[0] + CS * v[1]])
        t = (-L / 2 - dd - Cb[0]) / vb[0]
        yb = Cb[1] + t * vb[1]
        out["features"][name] = {"u": round(float(W / 2 - yb), 3), "z": round(float(p[2] + t * v[2]), 3),
                                 "range_m": round(float(t * np.linalg.norm(v)), 2)}
with open(sys.argv[1], "w") as f:
    json.dump(out, f, indent=1)
print("rms %.2f (SW pts %.2f)" % (rms, out["rms_sw_points_px"]), "cam", [round(v, 3) for v in p[:3]],
      "bframe", [round(v, 2) for v in out["camera_building_frame"]], "rot", [round(math.degrees(v), 2) for v in p[3:6]],
      "lens %.2f" % out["camera"]["lens_mm_36mm_sensor"], "k1", out["k1"])
print("SE vline resid", out["se_vline_residuals_px"])
for k, v in out["features"].items():
    print("%-28s u %6.3f z %6.3f" % (k, v["u"], v["z"]))
