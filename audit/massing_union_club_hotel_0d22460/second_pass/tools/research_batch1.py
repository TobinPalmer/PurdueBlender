"""Union Club Hotel second pass, research batch 1 (plain Python 3.14, run from the working copy).

Parts (each guarded so one failure does not stop the rest):
  commons  Wikimedia Commons API: 960 px thumbnails of candidate files, category listing,
           file searches, contact sheet.
  esri     Esri World Imagery z20 + z21 mosaics (batch tools/tiles.py) with the GIS ring and
           a local-metre grid.
  lidar    Indiana 2018 QL2 clip: ground reference, 1 m DSM image, E-W / N-S height profiles,
           per-wing height statistics.
  pdf      Purdue BOT 2019 renovation PDF: embedded image extraction.
  osm      OpenStreetMap Overpass: building tags around the hotel.
  web      Architect / contractor / hotel pages: resolve and list image URLs.
All outputs go to the cache folder (outside git).

Local frame used throughout: x east from the GIS ring's west edge, y north from its south edge;
campus XY = (OX + x, OY + y) with OX/OY printed at start.
"""
import io
import json
import math
import os
import re
import subprocess
import sys
import time
import zlib

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fetch_refs as FR  # noqa: E402

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
CACHE = FR.CACHE
TMP = os.path.join(CACHE, "tmp")
os.makedirs(TMP, exist_ok=True)
DOSS = os.path.join(WC, "research", "second_pass", "buildings", "massing_union_club_hotel_0d22460")
KX = 111412.84 * math.cos(math.radians(40.4274))
KY = 111040.0
FONT = ImageFont.load_default()


def ll_to_xy(lat, lon):
    return (lon + 86.9137) * KX, (lat - 40.4274) * KY


def load_ring():
    g = json.load(open(os.path.join(DOSS, "sources", "purdue_footprint_live_2026-10-30.geojson"), encoding="utf-8"))
    feats = g["features"] if "features" in g else [g]
    geom = feats[0]["geometry"]
    coords = geom["coordinates"]
    if geom["type"] == "MultiPolygon":
        coords = coords[0]
    ring = coords[0]
    return [ll_to_xy(lat, lon) for lon, lat in ring]


RING_C = load_ring()
OX = min(p[0] for p in RING_C)
OY = min(p[1] for p in RING_C)
RING = [(x - OX, y - OY) for x, y in RING_C]
print("ORIGIN campus OX=%.3f OY=%.3f ; ring local max x=%.2f y=%.2f ; n=%d" % (
    OX, OY, max(p[0] for p in RING), max(p[1] for p in RING), len(RING)))


def inside(px, py, poly):
    """Vectorised even-odd point-in-polygon."""
    px = np.asarray(px); py = np.asarray(py)
    res = np.zeros(px.shape, dtype=bool)
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        cond = ((y1 > py) != (y2 > py))
        with np.errstate(divide="ignore", invalid="ignore"):
            xint = (x2 - x1) * (py - y1) / (y2 - y1 + 1e-12) + x1
        res ^= cond & (px < xint)
    return res


# ---------------------------------------------------------------------------
def part_commons():
    titles = ["File:Purdue University, West Lafayette, Indiana, Estados Unidos, 2012-10-15, DD %02d.jpg" % n
              for n in (1, 2, 3, 4, 5, 6, 7, 33)]
    titles += ["File:Purdue Memorial Union Purdue University 2016 01.jpg"]
    FR.fetch(titles, 960)
    lists = {}
    for cat in ["Category:Purdue Memorial Union", "Category:Grant Street (West Lafayette, Indiana)"]:
        try:
            d = FR.api({"action": "query", "list": "categorymembers", "cmtitle": cat, "cmlimit": "200",
                        "cmtype": "file|subcat"})
            lists[cat] = [m["title"] for m in d["query"]["categorymembers"]]
            for sub in [t for t in lists[cat] if t.startswith("Category:")][:8]:
                d2 = FR.api({"action": "query", "list": "categorymembers", "cmtitle": sub, "cmlimit": "200",
                             "cmtype": "file"})
                lists[sub] = [m["title"] for m in d2["query"]["categorymembers"]]
                time.sleep(1)
        except Exception as e:  # noqa: BLE001
            lists[cat] = ["ERROR %s" % e]
        time.sleep(1)
    for q in ["Union Club Purdue", "Purdue Memorial Union Club", "\"Union Club Hotel\"",
              "Purdue Memorial Union Grant Street", "Purdue Union hotel West Lafayette",
              "Purdue Memorial Union east"]:
        try:
            d = FR.api({"action": "query", "list": "search", "srsearch": q, "srnamespace": "6", "srlimit": "40"})
            lists["search: " + q] = [m["title"] for m in d["query"]["search"]]
        except Exception as e:  # noqa: BLE001
            lists["search: " + q] = ["ERROR %s" % e]
        time.sleep(1)
    with open(os.path.join(TMP, "commons_lists.json"), "w", encoding="utf-8") as f:
        json.dump(lists, f, indent=1)
    print("COMMONS lists:", {k: len(v) for k, v in lists.items()})
    meta = json.load(open(os.path.join(CACHE, "refs", "meta.json"), encoding="utf-8"))
    ims = []
    for t in titles:
        if t in meta and os.path.exists(meta[t]["local"]):
            ims.append((t, meta[t]["local"]))
    cols, cw, ch = 3, 520, 380
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cw, rows * ch), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for k, (t, p) in enumerate(ims):
        im = Image.open(p).convert("RGB")
        im.thumbnail((cw - 6, ch - 22))
        x = (k % cols) * cw; y = (k // cols) * ch
        sheet.paste(im, (x + 3, y + 3))
        lab = t.replace("File:Purdue University, West Lafayette, Indiana, Estados Unidos, 2012-10-15, ", "")
        d.text((x + 6, y + ch - 18), "%d %s" % (k, lab[:70]), fill=(0, 0, 0), font=FONT)
    sheet.save(os.path.join(TMP, "contact_commons1.jpg"), quality=85)
    print("COMMONS sheet:", os.path.join(TMP, "contact_commons1.jpg"), len(ims))


# ---------------------------------------------------------------------------
def mosaic(out):
    meta = json.load(open(os.path.join(out, "tiles.json"), encoding="utf-8"))
    T = meta["tiles"]

    def txy(fn):
        parts = fn.split("_")
        return int(parts[2]), int(parts[3].split(".")[0])

    txs = sorted({txy(t["file"])[0] for t in T}); tys = sorted({txy(t["file"])[1] for t in T})
    W = len(txs) * 256; H = len(tys) * 256
    M = Image.new("RGB", (W, H))
    stds = []
    for t in T:
        tx, ty = txy(t["file"])
        im = Image.open(os.path.join(out, t["file"])).convert("RGB")
        if im.size != (256, 256):
            im = im.resize((256, 256))
        stds.append(float(np.asarray(im).std()))
        M.paste(im, ((tx - txs[0]) * 256, (ty - tys[0]) * 256))
    x0 = min(t["x_min"] for t in T); x1 = max(t["x_max"] for t in T)
    y0 = min(t["y_min"] for t in T); y1 = max(t["y_max"] for t in T)
    return M, (x0, x1, y0, y1), stds


def part_esri():
    tiles_py = os.path.join(WC, "audit", "second_pass_rossen_next30", "tools", "tiles.py")
    box = (OX - 8, OY - 10, OX + 50, OY + 128)
    for z in (20, 21):
        out = os.path.join(CACHE, "aerial", "z%d" % z)
        r = subprocess.run([sys.executable, "-I", tiles_py, out] + ["%.3f" % v for v in box] + [str(z)],
                           capture_output=True, text=True, timeout=900)
        print("ESRI z%d rc=%d %s %s" % (z, r.returncode, r.stdout.strip()[-80:], r.stderr.strip()[-300:]))
        if r.returncode != 0:
            continue
        M, (x0, x1, y0, y1), stds = mosaic(out)
        W, H = M.size
        print("ESRI z%d mosaic %dx%d m/px=%.4f tile std min/med/max=%.1f/%.1f/%.1f" % (
            z, W, H, (x1 - x0) / W, min(stds), float(np.median(stds)), max(stds)))

        def P(x, y):
            return ((OX + x - x0) / (x1 - x0) * W, (y1 - (OY + y)) / (y1 - y0) * H)

        clean = M.copy()
        ov = Image.new("RGBA", M.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for gx in range(-5, 50, 5):
            d.line([P(gx, -8), P(gx, 126)], fill=(255, 255, 0, 70 if gx % 10 else 130), width=1)
        for gy in range(-5, 130, 5):
            d.line([P(-6, gy), P(48, gy)], fill=(255, 255, 0, 70 if gy % 10 else 130), width=1)
        pts = [P(x, y) for x, y in RING] + [P(*RING[0])]
        d.line(pts, fill=(255, 0, 0, 200), width=1 if z == 20 else 2)
        ann = Image.alpha_composite(M.convert("RGBA"), ov).convert("RGB")
        da = ImageDraw.Draw(ann)
        for gx in range(0, 50, 10):
            da.text(P(gx + 0.2, -7), "x%d" % gx, fill=(255, 255, 0), font=FONT)
        for gy in range(0, 130, 10):
            da.text(P(-5.8, gy + 1.2), "y%d" % gy, fill=(255, 255, 0), font=FONT)
        for name, (xa, ya, xb, yb) in {"full": (-6, -8, 48, 126), "S": (-6, -8, 46, 46), "M": (-2, 34, 46, 88),
                                       "N": (-6, 74, 46, 126), "SE": (12, -4, 44, 32), "T": (14, 34, 40, 60)}.items():
            a = P(xa, yb); b = P(xb, ya)
            box_px = (int(a[0]), int(a[1]), int(b[0]), int(b[1]))
            for tag, img in (("ann", ann), ("clean", clean)):
                c = img.crop(box_px)
                if name == "full" and c.size[1] > 1600:
                    s = 1600 / c.size[1]
                    c = c.resize((int(c.size[0] * s), 1600), Image.LANCZOS)
                c.save(os.path.join(TMP, "aerial_z%d_%s_%s.jpg" % (z, name, tag)), quality=90)
        print("ESRI z%d crops saved" % z)


# ---------------------------------------------------------------------------
RAMP_H = [0, 3, 7, 11, 15, 19, 23, 26]
RAMP_C = [(0, 0, 60), (0, 0, 255), (0, 200, 255), (0, 220, 0), (255, 255, 0), (255, 120, 0), (255, 0, 0), (255, 255, 255)]


def ramp(h):
    h = max(RAMP_H[0], min(RAMP_H[-1], h))
    for i in range(len(RAMP_H) - 1):
        if h <= RAMP_H[i + 1]:
            f = (h - RAMP_H[i]) / (RAMP_H[i + 1] - RAMP_H[i])
            return tuple(int(RAMP_C[i][k] + f * (RAMP_C[i + 1][k] - RAMP_C[i][k])) for k in range(3))
    return RAMP_C[-1]


def part_lidar():
    import laspy
    from pyproj import CRS, Transformer
    p = os.path.join(DOSS, "data", "lidar", "in2018_30001885_12.massing_union_club_hotel_0d22460_clip.laz")
    las = laspy.read(p)
    crs = None
    try:
        crs = las.header.parse_crs()
    except Exception as e:  # noqa: BLE001
        print("LIDAR crs parse error", e)
    hcrs = None
    if crs is not None:
        hcrs = crs.sub_crs_list[0] if crs.is_compound else crs
    if hcrs is None:
        hcrs = CRS.from_epsg(2966)
    print("LIDAR crs:", (crs.name if crs is not None else None), "| horizontal:", hcrs.name, hcrs.axis_info[0].unit_name)
    tr = Transformer.from_crs(hcrs, "EPSG:4326", always_xy=True)
    X = np.asarray(las.x); Y = np.asarray(las.y); Z = np.asarray(las.z)
    cls = np.asarray(las.classification)
    lon, lat = tr.transform(X, Y)
    cx = (lon + 86.9137) * KX - OX
    cy = (lat - 40.4274) * KY - OY
    zf = 1200.0 / 3937.0 if np.median(Z) > 400 else 1.0
    Zm = Z * zf
    print("LIDAR n=%d classes=%s z-scale=%.6f local x %.1f..%.1f y %.1f..%.1f" % (
        len(Z), {int(c): int((cls == c).sum()) for c in np.unique(cls)}, zf, cx.min(), cx.max(), cy.min(), cy.max()))
    g = cls == 2
    inr = inside(cx, cy, RING)
    zones = {"east_grant": (32, 70, -10, 125), "west": (-30, 0, -10, 125), "north": (-10, 45, 120, 150),
             "south": (-10, 45, -30, 0)}
    gref = {}
    for k, (xa, xb, ya, yb) in zones.items():
        m = g & (cx >= xa) & (cx < xb) & (cy >= ya) & (cy < yb) & ~inr
        gref[k] = (float(np.median(Zm[m])) if m.any() else None, int(m.sum()))
    near = g & ~inr
    G0 = float(np.median(Zm[near]))
    print("LIDAR ground medians (m NAVD88):", {k: (round(v[0], 2) if v[0] else None, v[1]) for k, v in gref.items()},
          "overall %.2f" % G0)
    # ground grid (5 m) for local heights
    gx0, gy0, gs = -40.0, -40.0, 5.0
    nxg, nyg = 26, 42
    grid = np.full((nyg, nxg), np.nan)
    gi = ((cx[g] - gx0) // gs).astype(int); gj = ((cy[g] - gy0) // gs).astype(int)
    for (i, j), v in zip(zip(gi, gj), Zm[g]):
        if 0 <= i < nxg and 0 <= j < nyg:
            if np.isnan(grid[j, i]):
                grid[j, i] = v
            else:
                grid[j, i] = min(grid[j, i], v) if False else (grid[j, i] + v) / 2
    gyy, gxx = np.nonzero(~np.isnan(grid))
    gvals = grid[gyy, gxx]
    gcx = gx0 + (gxx + 0.5) * gs; gcy = gy0 + (gyy + 0.5) * gs

    def ground_at(x, y):
        d2 = (gcx[None, :] - x[:, None]) ** 2 + (gcy[None, :] - y[:, None]) ** 2
        w = 1.0 / (d2 + 25.0) ** 2
        return (w * gvals[None, :]).sum(1) / w.sum(1)

    nb = (cls != 2) & (cls != 7)
    bx, by, bz = cx[nb], cy[nb], Zm[nb]
    gl = ground_at(bx, by)
    hh = bz - gl
    hg = bz - G0
    lines = ["ground overall %.2f m; per-zone %s" % (G0, json.dumps(gref)),
             "local ground (IDW of 5 m class-2 cells) at ring corners: SW %.2f SE %.2f NE %.2f NW %.2f" % tuple(
                 ground_at(np.array([0.0, 40.0, 34.0, 0.0]), np.array([0.0, 11.0, 119.0, 115.0])) - G0)]
    # DSM image (1 m cells), height above local ground
    S = 8
    xa, xb, ya, yb = -10, 50, -10, 130
    nx, ny = xb - xa, yb - ya
    dsm = np.full((ny, nx), np.nan)
    ii = np.floor(bx - xa).astype(int); jj = np.floor(by - ya).astype(int)
    ok = (ii >= 0) & (ii < nx) & (jj >= 0) & (jj < ny)
    for i, j, h in zip(ii[ok], jj[ok], hh[ok]):
        if np.isnan(dsm[j, i]) or h > dsm[j, i]:
            dsm[j, i] = h
    img = Image.new("RGB", (nx * S, ny * S), (0, 0, 0))
    d = ImageDraw.Draw(img)
    for j in range(ny):
        for i in range(nx):
            v = dsm[j, i]
            if not np.isnan(v):
                x0p = i * S; y0p = (ny - 1 - j) * S
                d.rectangle([x0p, y0p, x0p + S - 1, y0p + S - 1], fill=ramp(v))

    def Pp(x, y):
        return ((x - xa) * S, (yb - y) * S)

    for gx_ in range(-10, 51, 10):
        d.line([Pp(gx_, ya), Pp(gx_, yb)], fill=(90, 90, 90), width=1)
        d.text(Pp(gx_ + 0.3, ya + 2), "x%d" % gx_, fill=(255, 255, 255), font=FONT)
    for gy_ in range(-10, 131, 10):
        d.line([Pp(xa, gy_), Pp(xb, gy_)], fill=(90, 90, 90), width=1)
        d.text(Pp(xa + 0.3, gy_ + 1.5), "y%d" % gy_, fill=(255, 255, 255), font=FONT)
    d.line([Pp(*q) for q in RING] + [Pp(*RING[0])], fill=(255, 255, 255), width=1)
    for k, hv in enumerate(RAMP_H):
        d.rectangle([nx * S - 60, 10 + k * 14, nx * S - 48, 22 + k * 14], fill=ramp(hv))
        d.text((nx * S - 44, 10 + k * 14), "%dm" % hv, fill=(255, 255, 255), font=FONT)
    img.save(os.path.join(TMP, "lidar_dsm.png"))
    # profiles
    def prof_ew(yc, half=1.5):
        row = []
        for x in range(-4, 45):
            m = (by >= yc - half) & (by < yc + half) & (bx >= x) & (bx < x + 1)
            row.append("%5.1f" % hh[m].max() if m.any() else "    .")
        return "".join(row)

    def prof_ns(xc, half=1.5):
        row = []
        for y in range(-4, 124, 2):
            m = (bx >= xc - half) & (bx < xc + half) & (by >= y) & (by < y + 2)
            row.append("%5.1f" % hh[m].max() if m.any() else "    .")
        return "".join(row)

    lines.append("E-W profiles: max height above local ground per 1 m x-bin, band +-1.5 m; columns x=-4..44")
    lines.append("y    |" + "".join("%5d" % x for x in range(-4, 45)))
    for yc in [2, 6, 10, 13, 15, 17, 20, 23, 27, 31, 35, 39, 42, 45, 48, 51, 55, 60, 65, 70, 74, 78, 81, 85, 90,
               95, 100, 104, 107, 110, 113, 116, 118]:
        lines.append("%4d |%s" % (yc, prof_ew(yc)))
    lines.append("N-S profiles: max height per 2 m y-bin, band +-1.5 m; columns y=-4..122")
    lines.append("x    |" + "".join("%5d" % y for y in range(-4, 124, 2)))
    for xc in [2, 5, 8, 11, 13, 16, 19, 22, 25, 28, 30, 33, 36, 39]:
        lines.append("%4d |%s" % (xc, prof_ns(xc)))
    zonesw = {"S_end": (4.7, 25.1, 0.4, 8.8), "S_body": (5.2, 21.4, 8.8, 41.6), "E_part": (20.3, 29.8, 8.9, 26.3),
              "PorteC": (30.0, 40.7, 11.1, 17.9), "Mid": (14.1, 30.6, 41.0, 77.0), "Tower": (25.0, 31.5, 42.0, 52.0),
              "Mid_noTower": (14.1, 30.6, 53.0, 77.0), "Conn": (15.4, 30.5, 77.0, 82.9),
              "N_west": (0.0, 15.3, 78.6, 103.9), "N_cross": (0.0, 32.5, 103.9, 119.4), "N_proj": (32.5, 34.9, 106.5, 116.6)}
    lines.append("Zone stats (height above local ground, non-ground non-noise returns): n p50 p75 p90 p95 p99 max ; 1 m histogram counts from 0 m")
    for k, (x0z, x1z, y0z, y1z) in zonesw.items():
        m = (bx >= x0z) & (bx < x1z) & (by >= y0z) & (by < y1z)
        if not m.any():
            lines.append("%-12s none" % k)
            continue
        v = hh[m]
        q = np.percentile(v, [50, 75, 90, 95, 99])
        hist = np.histogram(v, bins=np.arange(0, 27, 1))[0]
        lines.append("%-12s n=%4d p50=%5.1f p75=%5.1f p90=%5.1f p95=%5.1f p99=%5.1f max=%5.1f | %s" % (
            k, m.sum(), q[0], q[1], q[2], q[3], q[4], v.max(), " ".join(str(int(c)) for c in hist)))
    with open(os.path.join(TMP, "lidar_profiles.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    np.savez_compressed(os.path.join(TMP, "lidar_points_local.npz"), x=bx, y=by, h=hh, hg=hg, z=bz)
    print("LIDAR wrote lidar_dsm.png, lidar_profiles.txt, lidar_points_local.npz")


# ---------------------------------------------------------------------------
def part_pdf():
    p = os.path.join(DOSS, "sources", "purdue_bot_uch_renovation_2019.pdf")
    data = open(p, "rb").read()
    out = os.path.join(CACHE, "bot")
    os.makedirs(out, exist_ok=True)
    n = 0; info = []
    for m in re.finditer(rb"(\d+)\s+0\s+obj(.*?)endobj", data, re.S):
        body = m.group(2)
        if not re.search(rb"/Subtype\s*/Image", body):
            continue
        k = body.find(b"stream")
        hdr = body[:k]
        s = body[k + 6:]
        if s.startswith(b"\r\n"):
            s = s[2:]
        elif s[:1] in (b"\n", b"\r"):
            s = s[1:]
        e = s.rfind(b"endstream")
        s = s[:e]
        w = re.search(rb"/Width\s*(\d+)", hdr); h = re.search(rb"/Height\s*(\d+)", hdr)
        w = int(w.group(1)) if w else 0; h = int(h.group(1)) if h else 0
        if w * h < 200 * 200:
            continue
        fn = None
        try:
            if b"DCTDecode" in hdr:
                fn = os.path.join(out, "img_%s.jpg" % m.group(1).decode())
                open(fn, "wb").write(s.rstrip(b"\r\n"))
            elif b"FlateDecode" in hdr:
                raw = zlib.decompress(s)
                bpc = int(re.search(rb"/BitsPerComponent\s*(\d+)", hdr).group(1))
                mode = "RGB" if b"DeviceRGB" in hdr else ("L" if b"DeviceGray" in hdr else None)
                if mode and bpc == 8:
                    ch = 3 if mode == "RGB" else 1
                    if len(raw) >= w * h * ch:
                        im = Image.frombytes(mode, (w, h), raw[:w * h * ch])
                        fn = os.path.join(out, "img_%s.png" % m.group(1).decode())
                        im.save(fn)
                elif bpc == 1:
                    rowb = (w + 7) // 8
                    if len(raw) >= rowb * h:
                        im = Image.frombytes("1", (w, h), raw[:rowb * h])
                        fn = os.path.join(out, "img_%s.png" % m.group(1).decode())
                        im.save(fn)
        except Exception as ex:  # noqa: BLE001
            info.append("obj %s error %s" % (m.group(1).decode(), ex))
        if fn:
            n += 1
            info.append("%s %dx%d" % (os.path.basename(fn), w, h))
    pages = len(re.findall(rb"/Type\s*/Page[^s]", data))
    print("PDF pages~%d images extracted=%d" % (pages, n), info[:30])


# ---------------------------------------------------------------------------
def part_osm():
    import requests
    cx = OX + 20; cy = OY + 60
    lat = 40.4274 + cy / KY; lon = -86.9137 + cx / KX
    q = "[out:json][timeout:60];(way(around:90,%.6f,%.6f)[building];relation(around:90,%.6f,%.6f)[building];);out tags center;" % (
        lat, lon, lat, lon)
    r = requests.post("https://overpass-api.de/api/interpreter", data={"data": q},
                      headers={"User-Agent": FR.UA}, timeout=90)
    print("OSM status", r.status_code)
    if r.status_code == 200:
        els = r.json().get("elements", [])
        with open(os.path.join(TMP, "osm_buildings.json"), "w", encoding="utf-8") as f:
            json.dump(els, f, indent=1)
        for e in els:
            t = e.get("tags", {})
            c = e.get("center", {})
            if c:
                x, y = ll_to_xy(c["lat"], c["lon"])
                pos = "(%.0f,%.0f)" % (x - OX, y - OY)
            else:
                pos = ""
            keep = {k: v for k, v in t.items() if k in ("name", "building", "building:levels", "roof:shape", "height",
                                                          "roof:levels", "start_date", "addr:housenumber", "addr:street",
                                                          "building:material", "roof:material", "min_height")}
            print("OSM", e["type"], e["id"], pos, keep)


def part_web():
    import requests
    from bs4 import BeautifulSoup
    S = requests.Session(); S.headers.update({"User-Agent": FR.UA.replace("python-requests", "requests")})
    out = os.path.join(CACHE, "web"); os.makedirs(out, exist_ok=True)
    redirects = [
        "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE1_YZAdzXCuTAxWxrX5Nt15jwb5W8ZUcpvs4D2xShiHHc_bngt3aDz2D178RKX3aiCBP4sXJhpVI5-RL6PdtJpV4tz8USBH4g2LI9K-7VTue5pa539LihzhpsSZlJ7K03h1ULb-Uk8fWaD4hJAwN_7cwPkWrIDKPoM1B68a3ts",
        "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEMPeEeOqdAfwYAOb18bVFt8XTwjTsZFEJjMnIXKWrX33SrSgSiN9_X18vkLbr0Gh_5F0d2jhkJucXMHVhXOqTsCqCFCz-iBlCGOLDVDoKg0o1ELm3kEtStEbHNGrwABGjaT7pyrbbEvPR8GJUUO4DYmJvp62u3aIWEcC-I-9u1BeWYacbmYgOMLKA0vWzlxkzF",
        "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHGRYnGZK4X9fu-8Agxv0d0Ttcea6iCfatYlVYNAOxacgt6aog31AbbR7A0b-F2xck1Hah0z8iX1oGIXKc7UhY6zLwUFdR0Ni_PwqQRYjlle-LXN25uqpdbXMgpxAF7OyXB1fbioW2eefl1WZwnqbqNb3fXnw2A4Vw7Bg5mP_Q=",
    ]
    urls = []
    for u in redirects:
        try:
            r = S.head(u, allow_redirects=False, timeout=30)
            loc = r.headers.get("Location")
            print("WEB redirect ->", r.status_code, loc)
            if loc:
                urls.append(loc)
        except Exception as e:  # noqa: BLE001
            print("WEB redirect error", e)
    urls += ["https://www.hksinc.com/our-projects/the-union-club-hotel-at-purdue-university/",
             "https://www.hksinc.com/our-projects/union-club-hotel-at-purdue-university/",
             "https://www.unionclubhotel.com/", "https://www.unionclubhotel.com/gallery/"]
    seen = set()
    for k, u in enumerate(urls):
        if u in seen:
            continue
        seen.add(u)
        try:
            r = S.get(u, timeout=40)
        except Exception as e:  # noqa: BLE001
            print("WEB get error", u, e)
            continue
        print("WEB", r.status_code, r.url, len(r.content))
        if r.status_code != 200 or "html" not in r.headers.get("Content-Type", ""):
            continue
        fn = os.path.join(out, "page_%02d.html" % k)
        open(fn, "wb").write(r.content)
        soup = BeautifulSoup(r.text, "html.parser")
        imgs = set()
        for tag in soup.find_all(["img", "source", "a", "meta"]):
            for attr in ("src", "data-src", "srcset", "data-srcset", "href", "content"):
                v = tag.get(attr)
                if not v:
                    continue
                for piece in re.split(r"[ ,]+", v):
                    if re.search(r"\.(jpe?g|png|webp)(\?|$)", piece, re.I):
                        imgs.add(piece)
        imgs = sorted(imgs)
        with open(fn + ".images.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(imgs))
        print("WEB   images:", len(imgs), [i for i in imgs if re.search(r"ext|facade|exterior|entr|porte|aerial|building|union|club", i, re.I)][:25])


if __name__ == "__main__":
    which = sys.argv[1:] or ["commons", "esri", "lidar", "pdf", "osm", "web"]
    for name in which:
        t0 = time.time()
        try:
            globals()["part_" + name]()
        except Exception as e:  # noqa: BLE001
            import traceback
            print("PART %s FAILED: %s" % (name, e))
            traceback.print_exc(limit=3)
        print("PART %s done in %.0f s" % (name, time.time() - t0))
