"""Baseline prep for lawson_hall (plain Python, read-only on the repo except the cache scratch folder).

1. Summarize the deep_inspect JSON of the first-pass asset (prefix groups with counts, z ranges, materials).
2. List audit/batch2_lawson files and extract <img src> values from its saved HTML pages.
3. Crop facade strips from the three registered plan rasters (L1/L2/L3), stacked and aligned, into
   cache/lawson_hall/scratch/plan_strip_<face>.png.

python audit/lawson_hall/second_pass/tools/prep_batch.py
"""
import json, re, os, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

REPO = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\lawson_hall")
SCR = CACHE / "scratch"
SCR.mkdir(parents=True, exist_ok=True)

what = sys.argv[1:] or ["inspect", "html", "strips"]

# ---------------------------------------------------------------- 1. deep inspect summary
if "inspect" in what:
    d = json.load(open(SCR / "deep_inspect_baseline.json"))
    objs = d["objects"]
    groups = defaultdict(list)
    for o in objs:
        key = re.sub(r"(_\d+)+$", "", o["name"])
        key = re.sub(r"\.\d+$", "", key)
        key = re.sub(r"_\d+(_|$)", r"_#\1", key)
        groups[key].append(o)
    lines = []
    for k in sorted(groups):
        g = groups[k]
        ms = [o for o in g if "bmin" in o]
        if ms:
            zmin = min(o["bmin"][2] for o in ms); zmax = max(o["bmax"][2] for o in ms)
            xmin = min(o["bmin"][0] for o in ms); xmax = max(o["bmax"][0] for o in ms)
            ymin = min(o["bmin"][1] for o in ms); ymax = max(o["bmax"][1] for o in ms)
            mats = sorted({m for o in ms for m in (o.get("mats") or []) if m})
            v = sum(o["verts"] for o in ms)
            colls = sorted({c for o in g for c in o["colls"]})
            par = sorted({str(o["parent"]) for o in g})
            lines.append(f"{len(g):4d} {k[:58]:58s} x[{xmin:7.1f},{xmax:7.1f}] y[{ymin:7.1f},{ymax:7.1f}] z[{zmin:6.2f},{zmax:6.2f}] v{v:6d} | {','.join(mats)[:70]} | coll {','.join(colls)[:50]} | par {','.join(par)[:30]}")
        else:
            lines.append(f"{len(g):4d} {k[:58]:58s} ({g[0]['type']}) par {g[0]['parent']}")
    (SCR / "inspect_summary.txt").write_text("\n".join(lines), encoding="utf-8")
    print("== groups:", len(groups), "objects:", len(objs))
    for l in lines:
        print(l)
    print("== collections", json.dumps(d["collections"])[:1500])
    print("== roots", d["roots"])
    print("== scenes", json.dumps(d["scenes"])[:800])
    print("== materials", len(d["materials"]))
    for m, i in d["materials"].items():
        print("  ", m[:40], i.get("users"), i.get("base"), i.get("rough"), i.get("transmission"), i.get("alpha"), i.get("emission_strength"))

# ---------------------------------------------------------------- 2. batch2 files and html img srcs
if "html" in what:
    b2 = REPO / "audit" / "batch2_lawson"
    files = sorted(b2.iterdir())
    print("== batch2_lawson files:", len(files))
    print(", ".join(f"{f.name}({f.stat().st_size//1024}k)" for f in files))
    try:
        from bs4 import BeautifulSoup
        for f in files:
            if f.suffix.lower() in (".html", ".htm"):
                s = BeautifulSoup(f.read_text(encoding="utf-8", errors="ignore"), "html.parser")
                t = s.title.string.strip() if s.title and s.title.string else ""
                imgs = [i.get("src") for i in s.find_all("img") if i.get("src")]
                links = [a.get("href") for a in s.find_all("a") if a.get("href") and re.search(r"lawson|\.jpe?g|\.png|photo|image", a.get("href"), re.I)]
                print(f"-- {f.name}: {t[:80]}")
                for i in imgs[:40]:
                    print("   img", i[:160])
                for a in links[:25]:
                    print("   a  ", a[:160])
    except Exception as e:
        print("html err", e)

# ---------------------------------------------------------------- 3. plan strips
if "strips" in what:
    b2 = REPO / "audit" / "batch2_lawson"
    plans = {
        "L1": (b2 / "plan.png", -42.959, 0.092105, 48.552, 0.0923378),
        "L2": (b2 / "plan_l2_round8.png", -42.959, 0.0828945, 48.552, 0.083104),
        "L3": (b2 / "plan_l3_round8.png", -42.959, 0.0828945, 48.552, 0.083104),
    }
    arrs = {}
    for k, (p, x0, sx, y0, sy) in plans.items():
        if not p.exists():
            print("missing plan", p); continue
        arrs[k] = (np.asarray(Image.open(p).convert("L")).astype(np.float32), x0, sx, y0, sy)
    PPM = 30.0  # output px per metre
    r2 = 2 ** -0.5
    # name: (top-left world point, u dir, v dir, width m, depth m, label left, label right)
    faces = {
        "west_N": ((-10.5, 43.5), (0, -1), (-1, 0), 44.0, 9.0, "N end", "mid"),
        "west_S": ((-10.5, 0.5), (0, -1), (-1, 0), 45.0, 9.0, "mid", "S end"),
        "east_S": ((10.5, -44.0), (0, 1), (1, 0), 44.0, 9.0, "S end", "mid"),
        "east_N": ((10.5, 0.0), (0, 1), (1, 0), 44.0, 9.0, "mid", "N end"),
        "north": ((18.0, 36.0), (-1, 0), (0, 1), 36.0, 9.0, "E end", "W end"),
        "south": ((-18.0, -37.5), (1, 0), (0, -1), 36.0, 8.5, "W end", "E end"),
    }
    c = np.array((11.547, -39.237)); u = np.array((r2, r2)); v = np.array((r2, -r2))
    tl = c - 14.0 * u - 6.0 * v
    faces["se_diag"] = ((tl[0], tl[1]), tuple(u), tuple(v), 28.0, 10.0, "SW", "NE")
    for name, (tl, ud, vd, W, D, ll, lr) in faces.items():
        w = int(W * PPM); h = int(D * PPM)
        uu, vv = np.meshgrid(np.arange(w) / PPM, np.arange(h) / PPM)
        X = tl[0] + uu * ud[0] + vv * vd[0]
        Y = tl[1] + uu * ud[1] + vv * vd[1]
        rows = []
        for k in ("L1", "L2", "L3"):
            if k not in arrs:
                continue
            a, x0, sx, y0, sy = arrs[k]
            px = (X - x0) / sx; py = (y0 - Y) / sy
            # bilinear
            px0 = np.clip(np.floor(px).astype(int), 0, a.shape[1] - 2); py0 = np.clip(np.floor(py).astype(int), 0, a.shape[0] - 2)
            fx = np.clip(px - px0, 0, 1); fy = np.clip(py - py0, 0, 1)
            val = (a[py0, px0] * (1 - fx) * (1 - fy) + a[py0, px0 + 1] * fx * (1 - fy) + a[py0 + 1, px0] * (1 - fx) * fy + a[py0 + 1, px0 + 1] * fx * fy)
            img = Image.fromarray(np.clip(val, 0, 255).astype(np.uint8)).convert("RGB")
            dr = ImageDraw.Draw(img)
            for m in range(int(W) + 1):
                xx = int(m * PPM)
                L = 10 if m % 5 == 0 else 4
                dr.line([(xx, 0), (xx, L)], fill=(255, 0, 0))
                dr.line([(xx, h - 1 - L), (xx, h - 1)], fill=(255, 0, 0))
                if m % 5 == 0:
                    dr.text((xx + 2, 10), f"{m}", fill=(255, 0, 0))
            dr.text((4, h - 24), f"{k}  {ll} <-> {lr}", fill=(0, 0, 255))
            rows.append(img)
        H = sum(r.height + 6 for r in rows)
        out = Image.new("RGB", (w, H), (255, 255, 255))
        yy = 0
        for r in rows:
            out.paste(r, (0, yy)); yy += r.height + 6
        out.save(SCR / f"plan_strip_{name}.png")
        print("strip", name, out.size, "tl", tuple(round(t, 2) for t in tl), "u", ud, "v(down=toward viewer)", vd)
