"""Tiny level-camera solver (numpy Gauss-Newton) for matched views.

Camera: position (X, Y, Z) research-local m, heading deg (compass), level (pitch 0), focal f px,
vertical principal-point offset s px (lens shift). Image u right, v down; centre (W/2, H/2).
usage: python camsolve.py <pairs.json>   pairs: {"W","H","init":[X,Y,Z,hdg,f,s],"pairs":[[u,v,x,y,z],...]}
"""
import json
import math
import sys

import numpy as np


def project(p, P, W, H):
    X, Y, Z, hdg, f, s = p
    h = math.radians(hdg)
    fwd = np.array([math.sin(h), math.cos(h), 0.0])
    right = np.array([math.cos(h), -math.sin(h), 0.0])
    d = P - np.array([X, Y, Z])
    zc = d @ fwd
    u = W / 2 + f * (d @ right) / zc
    v = H / 2 + s - f * d[:, 2] / zc if d.ndim > 1 else None
    return u, v


def resid(p, uv, P, W, H):
    X, Y, Z, hdg, f, s = p
    h = math.radians(hdg)
    fwd = np.array([math.sin(h), math.cos(h), 0.0])
    right = np.array([math.cos(h), -math.sin(h), 0.0])
    d = P - np.array([X, Y, Z])
    zc = d @ fwd
    u = W / 2 + f * (d @ right) / zc
    v = H / 2 + s - f * d[:, 2] / zc
    return np.concatenate([u - uv[:, 0], v - uv[:, 1]])


def solve(cfg):
    W, H = cfg["W"], cfg["H"]
    A = np.array(cfg["pairs"], float)
    uv, P = A[:, :2], A[:, 2:5]
    p = np.array(cfg["init"], float)
    fixed = set(cfg.get("fixed", []))
    for it in range(200):
        r = resid(p, uv, P, W, H)
        J = np.zeros((len(r), 6))
        for k in range(6):
            if k in fixed:
                continue
            dp = np.zeros(6); dp[k] = 1e-4 * max(1.0, abs(p[k]))
            J[:, k] = (resid(p + dp, uv, P, W, H) - r) / dp[k]
        lam = 1e-3
        step = np.linalg.lstsq(J.T @ J + lam * np.eye(6), -J.T @ r, rcond=None)[0]
        p = p + step
        if np.linalg.norm(step) < 1e-6:
            break
    r = resid(p, uv, P, W, H)
    n = len(uv)
    return p, r[:n], r[n:], float(np.sqrt(np.mean(r ** 2)))


if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    p, ru, rv, rms = solve(cfg)
    W = cfg["W"]
    hfov = 2 * math.degrees(math.atan(W / 2 / p[4]))
    out = dict(X=p[0], Y=p[1], Z=p[2], heading=p[3] % 360, f_px=p[4], s_px=p[5], hfov=hfov,
               shift_y=p[5] / max(cfg["W"], cfg["H"]), rms=rms,
               res=[[round(a, 1), round(b, 1)] for a, b in zip(ru, rv)])
    print(json.dumps(out, indent=1))
