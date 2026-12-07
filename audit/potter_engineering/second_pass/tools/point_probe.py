"""Plain-Python probe: is a camera point inside geometry, and what does it see? (uses coplanar_export.py's faces JSON)

usage: python point_probe.py <faces.json> x,y,z[:tx,ty,tz] [...]
For each point casts rays along +-X, +-Y, +-Z (and toward the optional target) and prints the nearest hit
object/material, distance and whether the hit face points back at the ray (front) or away (back = inside a solid).
"""
import json
import sys

import numpy as np


def main():
    d = json.load(open(sys.argv[1]))
    objs = d["objects"]
    v0, v1, v2, nrm, own = [], [], [], [], []
    for f in d["faces"]:
        oi, mi, nx, ny, nz, _off, pts = f
        for k in range(1, len(pts) - 1):
            v0.append(pts[0]); v1.append(pts[k]); v2.append(pts[k + 1])
            nrm.append((nx, ny, nz)); own.append((oi, mi))
    v0, v1, v2, nrm = (np.array(a, dtype=np.float64) for a in (v0, v1, v2, nrm))
    e1, e2 = v1 - v0, v2 - v0

    def cast(o, dvec):
        dvec = dvec / np.linalg.norm(dvec)
        p = np.cross(dvec, e2)
        det = np.einsum("ij,ij->i", e1, p)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1.0 / np.where(ok, det, 1.0), 0.0)
        t = o - v0
        u = np.einsum("ij,ij->i", t, p) * inv
        q = np.cross(t, e1)
        v = (q @ dvec) * inv
        dist = np.einsum("ij,ij->i", e2, q) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (dist > 1e-4)
        if not hit.any():
            return None
        i = np.where(hit)[0][np.argmin(dist[hit])]
        oi, mi = own[i]
        name = objs[oi]["name"]
        mats = objs[oi]["mats"]
        side = "front" if nrm[i] @ dvec < 0 else "BACK"
        return f"{dist[i]:7.3f} m {side:5s} {name}[{mats[mi] if mi < len(mats) else '?'}]"

    for arg in sys.argv[2:]:
        parts = arg.split(":")
        o = np.array([float(c) for c in parts[0].split(",")])
        dirs = {"+X": (1, 0, 0), "-X": (-1, 0, 0), "+Y": (0, 1, 0), "-Y": (0, -1, 0), "+Z": (0, 0, 1), "-Z": (0, 0, -1)}
        if len(parts) > 1:
            dirs["->target"] = tuple(np.array([float(c) for c in parts[1].split(",")]) - o)
        print("POINT", parts[0])
        for k, dv in dirs.items():
            print(f"  {k:9s}", cast(o, np.array(dv, dtype=np.float64)))


if __name__ == "__main__":
    main()
