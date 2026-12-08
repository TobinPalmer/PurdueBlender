"""Pre-check of int_b partition specs (no Blender): dropped doors, holes near crossing walls, collinear overlaps.

usage: python door_check.py <wc> <dryrun_build.py dir> [levels]
"""
import os
import sys

wc, tools = sys.argv[1], sys.argv[2]
levels = sys.argv[3].split(",") if len(sys.argv) > 3 else ["F1", "F2", "F3"]
sys.path.insert(0, tools)
import dryrun_build  # noqa: E402

sys.path.insert(0, os.path.join(wc, "modular", "buildings", "second_pass"))
dryrun_build.install_stubs()
import build_potter_engineering_int_b as ib  # noqa: E402

T = 0.15
n_drop = n_near = n_ovl = n_short = 0
for lv in levels:
    walls = []
    for spec in ib.SPECS[lv]:
        ax, c, a, b, doors, side, h = spec
        if b < a:
            a, b = b, a
        a2, b2 = ib.clip(ax, c, a, b, lv)
        if b2 - a2 < 0.2:
            n_short += 1
            print("%s SHORT  %s c=%.2f %.2f-%.2f -> %.2f-%.2f (not built)" % (lv, ax, c, a, b, a2, b2))
            continue
        kept = [p for p in doors if 0.6 < p - a2 < (b2 - a2) - 0.6]
        for p in doors:
            if p not in kept:
                n_drop += 1
                print("%s DROP   %s c=%.2f span %.2f-%.2f door %.2f" % (lv, ax, c, a2, b2, p))
        walls.append((ax, c, a2, b2, kept))
    for (ax, c, a, b, kept) in walls:
        for p in kept:
            h0, h1 = p - 0.475, p + 0.475
            for (ax2, c2, a2, b2, _) in walls:
                if ax2 == ax or not (a2 - T / 2 - 0.01 <= c <= b2 + T / 2 + 0.01):
                    continue
                f0, f1 = c2 - T / 2, c2 + T / 2
                gap = max(f0 - h1, h0 - f1)
                if gap < 0.05:
                    n_near += 1
                    print("%s NEAR   %s c=%.2f door %.2f: crossing %s c=%.2f (%.2f-%.2f) gap %.3f"
                          % (lv, ax, c, p, ax2, c2, a2, b2, gap))
    for i, (ax, c, a, b, _) in enumerate(walls):
        for (ax2, c2, a2, b2, _) in walls[i + 1:]:
            if ax2 == ax and abs(c2 - c) < T + 0.01 and min(b, b2) - max(a, a2) > 0.01:
                n_ovl += 1
                print("%s OVERLAP %s c=%.2f %.2f-%.2f with c=%.2f %.2f-%.2f" % (lv, ax, c, a, b, c2, a2, b2))
    print("%s walls %d doors kept %d" % (lv, len(walls), sum(len(w[4]) for w in walls)))
runs = 0
for (ax, c, face, mat) in ib.BASE_RUNS:
    m = [s for s in ib.SPECS["F1"] if s[0] == ax and abs(s[1] - c) < 1e-6]
    runs += len(m)
    if not m:
        print("BASE_RUN without a matching F1 wall:", ax, c)
print("summary: dropped %d, near %d, overlaps %d, short %d, base-run walls %d" % (n_drop, n_near, n_ovl, n_short, runs))
