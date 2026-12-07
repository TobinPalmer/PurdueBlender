"""Fit a pinhole camera to photo<->world point pairs (research-local metres), and back-project
image points onto vertical facade planes.  Plain Python + numpy.

Usage:
  python camfit.py fit <pairs.json>           # prints the camera and residuals, writes <pairs>_cam.json
  python camfit.py back <cam.json> plane=x:21.4 u,v u,v ...   # back-project to plane x=21.4 (or y:..)

pairs.json: {"W":1600,"H":902,"pairs":[[u,v,x,y,z,weight],...],"init":[cx,cy,cz,theta_deg,phi_deg,roll_deg,f_px]}
theta = look direction, degrees CCW from +x (east); phi = pitch up; f in pixels.
Blender camera (campus frame): location = (235.802+cx, -284.826+cy, cz); rotation_euler XYZ =
(90+phi, -roll, theta-90) degrees; lens_mm = f*36/W (sensor width 36, fit horizontal).
"""
import json
import math
import sys

import numpy as np

OX, OY = 235.802, -284.826


def basis(th, ph, ro):
    t, p, r = math.radians(th), math.radians(ph), math.radians(ro)
    fwd = np.array([math.cos(p) * math.cos(t), math.cos(p) * math.sin(t), math.sin(p)])
    right = np.array([math.sin(t), -math.cos(t), 0.0])
    up = np.cross(right, fwd)
    # roll about fwd
    rr = math.cos(r) * right + math.sin(r) * up
    uu = -math.sin(r) * right + math.cos(r) * up
    return fwd, rr, uu


def project(par, X, W, H):
    cx, cy, cz, th, ph, ro, f = par
    fwd, rt, up = basis(th, ph, ro)
    d = X - np.array([cx, cy, cz])
    zc = d @ fwd
    u = W / 2 + f * (d @ rt) / zc
    v = H / 2 - f * (d @ up) / zc
    return np.stack([u, v], axis=1)


def fit(cfg):
    W, H = cfg["W"], cfg["H"]
    P = np.array(cfg["pairs"], dtype=float)
    uv, X = P[:, 0:2], P[:, 2:5]
    w = P[:, 5] if P.shape[1] > 5 else np.ones(len(P))
    par = np.array(cfg["init"], dtype=float)
    lam = 1e-2

    def res(p):
        return ((project(p, X, W, H) - uv) * w[:, None]).ravel()

    r = res(par)
    for it in range(300):
        J = np.zeros((len(r), len(par)))
        for k in range(len(par)):
            dp = np.zeros(len(par))
            dp[k] = 1e-4 * max(1.0, abs(par[k]))
            J[:, k] = (res(par + dp) - r) / dp[k]
        A = J.T @ J
        g = J.T @ r
        step = -np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), g)
        pn = par + step
        rn = res(pn)
        if rn @ rn < r @ r:
            par, r = pn, rn
            lam *= 0.5
            if np.linalg.norm(step) < 1e-7:
                break
        else:
            lam *= 4
    pred = project(par, X, W, H)
    return par, pred - uv


def back(cam, plane, pts):
    W, H = cam["W"], cam["H"]
    cx, cy, cz, th, ph, ro, f = cam["par"]
    fwd, rt, up = basis(th, ph, ro)
    ax, val = plane
    out = []
    for u, v in pts:
        ray = fwd + ((u - W / 2) / f) * rt - ((v - H / 2) / f) * up
        C = np.array([cx, cy, cz])
        i = 0 if ax == "x" else 1
        t = (val - C[i]) / ray[i]
        Pp = C + t * ray
        out.append([round(float(Pp[0]), 2), round(float(Pp[1]), 2), round(float(Pp[2]), 2)])
    return out


if __name__ == "__main__":
    if sys.argv[1] == "fit":
        cfg = json.load(open(sys.argv[2]))
        par, rr = fit(cfg)
        W = cfg["W"]
        cam = {"W": cfg["W"], "H": cfg["H"], "par": [float(x) for x in par],
               "blender": {"location": [OX + par[0], OY + par[1], par[2]],
                           "rotation_euler_deg": [90 + par[4], -par[5], par[3] - 90],
                           "lens_mm": par[6] * 36 / W, "res": [cfg["W"], cfg["H"]]},
               "residuals_px": [[round(float(a), 1), round(float(b), 1)] for a, b in rr],
               "rms_px": float(np.sqrt((rr ** 2).mean()))}
        json.dump(cam, open(sys.argv[2].replace(".json", "_cam.json"), "w"), indent=1)
        print(json.dumps({k: cam[k] for k in ("par", "rms_px", "residuals_px", "blender")}))
    else:
        cam = json.load(open(sys.argv[2]))
        ax, val = sys.argv[3].split("=")[1].split(":")
        pts = [tuple(float(t) for t in s.split(",")) for s in sys.argv[4:]]
        for (u, v), P in zip(pts, back(cam, (ax, float(val)), pts)):
            print(u, v, "->", P)
