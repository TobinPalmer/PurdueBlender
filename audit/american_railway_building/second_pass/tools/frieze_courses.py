"""r02 evidence: S03 (SW face) frieze in course units. For columns through the tablet and beyond its right end, list the
stone runs and dark lines, and the local running-bond course pitch (autocorrelation), so band, tablet and gap heights can
be compared with the S05 fit (course 0.0715 m) without relying on the S03 camera fit. Same for S05 columns (check)."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

CA = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\american_railway_building")


def lum_of(p):
    a = np.asarray(Image.open(p).convert("RGB")).astype(float)
    return a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11


def pitch(sig):
    s = sig - np.convolve(sig, np.ones(15) / 15, mode="same")
    s = s[8:-8]
    best, lag = -1e9, None
    for k in range(4, 15):
        c = float(np.dot(s[:-k], s[k:]) / (len(s) - k))
        if c > best:
            best, lag = c, k
    # parabolic refinement
    def ac(k):
        return float(np.dot(s[:-k], s[k:]) / (len(s) - k))
    c0, c1, c2 = ac(lag - 1), ac(lag), ac(lag + 1)
    den = c0 - 2 * c1 + c2
    return lag + (0.5 * (c0 - c2) / den if den != 0 else 0.0)


def analyse(lum, cols, y0, y1, stone_thr, dark_rel, rb_window):
    out = {}
    for x in cols:
        col = lum[y0:y1, x - 1:x + 2].mean(axis=1)
        sm = np.convolve(col, np.ones(3) / 3, mode="same")
        med = float(np.median(sm))
        st, runs, k = sm > stone_thr, [], 0
        while k < len(st):
            if st[k]:
                j = k
                while j < len(st) and st[j]:
                    j += 1
                if j - k >= 6:
                    runs.append([y0 + k, y0 + j - 1])
                k = j
            else:
                k += 1
        dark = [[y0 + y, round(float(sm[y]))] for y in range(4, len(sm) - 4)
                if sm[y] < med * dark_rel and sm[y] == sm[y - 4:y + 5].min()]
        a, b = rb_window(x)
        p = pitch(lum[a:b, x - 1:x + 2].mean(axis=1)) if b - a > 30 else None
        out[x] = {"median": round(med), "stone_runs": runs, "dark_lines": dark, "course_pitch_px": p and round(p, 2)}
    return out


s3 = lum_of(CA / "sources" / "emerg_Rail-Building-1.jpg")
res = {"S03": analyse(s3, [420, 500, 580, 640, 655, 675, 695, 715, 740], 0, 330, 140, 0.62,
                      lambda x: (int(170 - 0.24 * (x - 600)) + 20, int(170 - 0.24 * (x - 600)) + 110))}
s5 = lum_of(sorted((CA / "sources").glob("spoint_02_*"))[0])
res["S05"] = analyse(s5, [1352, 1384, 1416], 0, 300, 175, 0.62, lambda x: (215, 300))
print(json.dumps(res, indent=0))
