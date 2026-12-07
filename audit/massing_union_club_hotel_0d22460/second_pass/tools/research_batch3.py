"""Union Club Hotel second pass, research batch 3 (plain Python 3.14; cache outputs only).

Parts (run all by default, or name them on the command line):
  plans    fit the BOT 2019 overall floor plans (L01-L05, north to the right on the sheet)
           to the GIS ring (similarity transform, chamfer-style score on H/V wall lines),
           then resample each level north-up in local metres with the ring + 1 m grid
           -> cache/plans/L0k_{S,M,N}.jpg and plans/fits.json
  oblique  z20 Esri crops (upscaled x3) of the south/west facade strips that the
           orthophoto's lean exposes -> cache/tmp/obl_*.jpg
  commons  Commons: DD 33 at 2400 px, four more candidates at 1600 px, extra searches
           and a contact sheet of new candidates -> cache/refs/, cache/tmp/contact_commons2.jpg
  earch    Purdue e-Archives (CONTENTdm public web services) searches for Union Club images
           -> cache/earchives/, cache/tmp/contact_earchives.jpg
  misc     Shiel Sexton page canonical URL; OSM neighbours; LiDAR heights just outside the
           ring (party-wall check)
"""
import json
import math
import os
import re
import sys
import time

import numpy as np
import requests
from numpy.lib.stride_tricks import sliding_window_view as swv
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fetch_refs as FR  # noqa: E402
import research_batch1 as B1  # noqa: E402  (prints the origin; defines RING, OX, OY, mosaic)

CACHE = FR.CACHE
TMP = os.path.join(CACHE, "tmp")
BOT = os.path.join(CACHE, "bot")
PLANS = os.path.join(CACHE, "plans")
EAR = os.path.join(CACHE, "earchives")
REFS = os.path.join(CACHE, "refs")
FONT = ImageFont.load_default()
R = B1.RING[:-1] if B1.RING[0] == B1.RING[-1] else B1.RING[:]
Image.MAX_IMAGE_PIXELS = None


# ---------------------------------------------------------------------------
def ring_samples(step):
    pts = []
    n = len(R)
    for i in range(n):
        (x0, y0), (x1, y1) = R[i], R[(i + 1) % n]
        L = math.hypot(x1 - x0, y1 - y0)
        k = max(1, int(L / step))
        for j in range(k):
            t = j / k
            pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    return np.array(pts)


def to_plan(P, s, th, u0, v0):
    c, sn = math.cos(th), math.sin(th)
    x, y = P[..., 0], P[..., 1]
    return u0 + s * (y * c + x * sn), v0 + s * (x * c - y * sn)


def open1d(a, L, axis):
    h = L // 2
    pw = [(0, 0), (h, L - 1 - h)] if axis == 1 else [(h, L - 1 - h), (0, 0)]
    er = swv(np.pad(a, pw), L, axis=axis).min(axis=-1)
    return swv(np.pad(er, pw), L, axis=axis).max(axis=-1)


def score_map(hv, r):
    im = Image.fromarray((hv * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
    a = np.asarray(im, dtype=np.float32) / 255.0
    return a / max(1e-6, a.max())


def search(Smap, P, s_list, th_list, u_list, v_list):
    H, W = Smap.shape
    best = (-1.0, None)
    u_list = np.asarray(u_list, dtype=np.float64)
    v_list = np.asarray(v_list, dtype=np.float64)
    for s in s_list:
        for th in th_list:
            u, v = to_plan(P, s, th, 0.0, 0.0)
            Ui = np.clip(np.rint(u[None, None, :] + u_list[:, None, None]).astype(np.int32), 0, W - 1)
            Vi = np.clip(np.rint(v[None, None, :] + v_list[None, :, None]).astype(np.int32), 0, H - 1)
            sc = Smap[Vi, Ui].mean(axis=-1)
            k = np.unravel_index(int(np.argmax(sc)), sc.shape)
            if sc[k] > best[0]:
                best = (float(sc[k]), (float(s), float(th), float(u_list[k[0]]), float(v_list[k[1]])))
    return best


def plan_files():
    out = {}
    for lev, stem in ((1, "img_9"), (2, "img_13"), (3, "img_17"), (4, "img_22"), (5, "img_27")):
        for ext in (".png", ".jpg", ".jpeg"):
            p = os.path.join(BOT, stem + ext)
            if os.path.exists(p):
                out[lev] = p
    return out


def render_local(gray, fit, xr, yr, ppm):
    H, W = gray.shape
    s, th, u0, v0 = fit
    xs = np.arange(xr[0], xr[1], 1.0 / ppm)
    ys = np.arange(yr[1], yr[0], -1.0 / ppm)
    X, Y = np.meshgrid(xs, ys)
    P = np.stack([X, Y], axis=-1)
    U, V = to_plan(P, s, th, u0, v0)
    inb = (U >= 0) & (U <= W - 1) & (V >= 0) & (V <= H - 1)
    Ui = np.clip(np.rint(U).astype(np.int32), 0, W - 1)
    Vi = np.clip(np.rint(V).astype(np.int32), 0, H - 1)
    img = np.where(inb, gray[Vi, Ui], 200).astype(np.uint8)
    im = Image.fromarray(img).convert("RGB")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    def Pp(x, y):
        return ((x - xr[0]) * ppm, (yr[1] - y) * ppm)

    for gx in range(int(math.ceil(xr[0])), int(xr[1]) + 1):
        a = 150 if gx % 5 == 0 else 45
        d.line([Pp(gx, yr[0]), Pp(gx, yr[1])], fill=(0, 120, 255, a), width=1)
    for gy in range(int(math.ceil(yr[0])), int(yr[1]) + 1):
        a = 150 if gy % 5 == 0 else 45
        d.line([Pp(xr[0], gy), Pp(xr[1], gy)], fill=(0, 120, 255, a), width=1)
    d.line([Pp(*p) for p in R] + [Pp(*R[0])], fill=(255, 0, 0, 150), width=2)
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    dd = ImageDraw.Draw(im)
    for gx in range(int(math.ceil(xr[0] / 5) * 5), int(xr[1]) + 1, 5):
        for gy in range(int(math.ceil(yr[0] / 5) * 5), int(yr[1]) + 1, 10):
            dd.text((Pp(gx, gy)[0] + 2, Pp(gx, gy)[1] + 2), "%d,%d" % (gx, gy), fill=(0, 90, 220), font=FONT)
    return im


def part_plans():
    os.makedirs(PLANS, exist_ok=True)
    files = plan_files()
    print("PLANS files:", {k: os.path.basename(v) for k, v in files.items()})
    Pc = ring_samples(1.0)
    Pf = ring_samples(0.25)
    fits = {}
    guess = None
    for lev in sorted(files, key=lambda k: (k != 2, k)):
        t0 = time.time()
        gray = np.asarray(Image.open(files[lev]).convert("L"))
        H, W = gray.shape
        dark = (gray < 150).astype(np.uint8)
        hv = np.maximum(open1d(dark, 9, 1), open1d(dark, 9, 0)).astype(np.float32)
        S1 = score_map(hv, 6)
        S2 = score_map(hv, 2)
        if guess is None:
            # L02 sheet reading at display scale 2000 px wide: 10.8 px/m, south end u=640, west x=0 at v=884
            k = W / 2000.0
            g = (10.8 * k, 0.0, 640 * k, 884 * k)
            s_list = np.arange(g[0] * 0.86, g[0] * 1.14, g[0] * 0.008)
            th_list = np.radians(np.arange(-1.0, 1.01, 0.25))
            u_list = np.arange(g[2] - 200, g[2] + 201, 5)
            v_list = np.arange(g[3] - 200, g[3] + 201, 5)
        else:
            g = guess
            s_list = np.arange(g[0] * 0.96, g[0] * 1.04, g[0] * 0.004)
            th_list = np.radians(np.arange(-0.5, 0.51, 0.25)) + g[1]
            u_list = np.arange(g[2] - 80, g[2] + 81, 4)
            v_list = np.arange(g[3] - 80, g[3] + 81, 4)
        sc1, f1 = search(S1, Pc, s_list, th_list, u_list, v_list)
        s_list = np.arange(f1[0] - 0.03 * f1[0], f1[0] + 0.0301 * f1[0], 0.002 * f1[0])
        th_list = f1[1] + np.radians(np.arange(-0.3, 0.301, 0.05))
        u_list = np.arange(f1[2] - 8, f1[2] + 8.1, 1)
        v_list = np.arange(f1[3] - 8, f1[3] + 8.1, 1)
        sc2, f2 = search(S2, Pf, s_list, th_list, u_list, v_list)
        # residual per edge: mean score per ring edge at the fine fit
        u, v = to_plan(Pf, *f2)
        sc_pts = S2[np.clip(np.rint(v).astype(int), 0, H - 1), np.clip(np.rint(u).astype(int), 0, W - 1)]
        fits[lev] = {"file": os.path.basename(files[lev]), "W": W, "H": H, "coarse_score": sc1, "fine_score": sc2,
                     "s_px_per_m": f2[0], "theta_deg": math.degrees(f2[1]), "u0": f2[2], "v0": f2[3],
                     "frac_pts_on_lines": float((sc_pts > 0.35).mean())}
        print("PLANS L%02d fit s=%.3f px/m th=%.3f deg u0=%.1f v0=%.1f coarse=%.3f fine=%.3f on=%.2f (%.0fs)" % (
            lev, f2[0], math.degrees(f2[1]), f2[2], f2[3], sc1, sc2, fits[lev]["frac_pts_on_lines"], time.time() - t0))
        if guess is None:
            guess = f2
        for tag, yr in (("S", (-4, 46)), ("M", (36, 88)), ("N", (74, 123))):
            im = render_local(gray, f2, (-4, 45), yr, 20)
            im.save(os.path.join(PLANS, "L%02d_%s.jpg" % (lev, tag)), quality=90)
        im = render_local(gray, f2, (-4, 45), (-4, 123), 8)
        im.save(os.path.join(PLANS, "L%02d_full.jpg" % lev), quality=88)
    json.dump(fits, open(os.path.join(PLANS, "fits.json"), "w"), indent=1)


# ---------------------------------------------------------------------------
def part_oblique():
    out = os.path.join(CACHE, "aerial", "z20")
    M, (x0, x1, y0, y1), stds = B1.mosaic(out)
    W, H = M.size

    def P(x, y):
        return ((B1.OX + x - x0) / (x1 - x0) * W, (y1 - (B1.OY + y)) / (y1 - y0) * H)

    crops = {
        "Sbody_W": (1, 4, 13, 45), "Mid_W": (10, 40, 22, 80), "Nwest_W": (-3, 76, 10, 121),
        "Ncross_S": (12, 99, 38, 114), "Conn_S": (13, 72, 34, 92), "Send_S": (0, -4, 30, 12),
        "Porte_S": (19, 6, 43, 22), "Notch_S": (18, 36, 35, 52), "Ncross_N": (-2, 114, 37, 126),
    }
    for name, (xa, ya, xb, yb) in crops.items():
        a = P(xa, yb); b = P(xb, ya)
        c = M.crop((int(a[0]), int(a[1]), int(b[0]), int(b[1])))
        k = 3
        c = c.resize((c.size[0] * k, c.size[1] * k), Image.LANCZOS)
        d = ImageDraw.Draw(c)
        for gx in range(int(math.ceil(xa)), int(xb) + 1):
            px = (P(gx, ya)[0] - a[0]) * k
            d.line([(px, 0), (px, 6 if gx % 5 else 14)], fill=(255, 255, 0), width=1)
            if gx % 5 == 0:
                d.text((px + 2, 14), "x%d" % gx, fill=(255, 255, 0), font=FONT)
        for gy in range(int(math.ceil(ya)), int(yb) + 1):
            py = (P(xa, gy)[1] - a[1]) * k
            d.line([(0, py), (6 if gy % 5 else 14, py)], fill=(255, 255, 0), width=1)
            if gy % 5 == 0:
                d.text((16, py - 5), "y%d" % gy, fill=(255, 255, 0), font=FONT)
        pts = [((P(x, y)[0] - a[0]) * k, (P(x, y)[1] - a[1]) * k) for x, y in R + [R[0]]]
        d.line(pts, fill=(255, 0, 0), width=1)
        c.save(os.path.join(TMP, "obl_%s.jpg" % name), quality=90)
        print("OBLIQUE", name, c.size)


# ---------------------------------------------------------------------------
def sheet(paths, out, cols=4, cw=420, ch=330, labels=None):
    ims = [(i, p) for i, p in enumerate(paths) if os.path.exists(p)]
    rows = max(1, (len(ims) + cols - 1) // cols)
    S = Image.new("RGB", (cols * cw, rows * ch), (255, 255, 255))
    d = ImageDraw.Draw(S)
    for k, (i, p) in enumerate(ims):
        try:
            im = Image.open(p).convert("RGB")
        except Exception as e:  # noqa: BLE001
            print("bad image", p, e)
            continue
        w0, h0 = im.size
        im.thumbnail((cw - 6, ch - 24))
        x = (k % cols) * cw; y = (k // cols) * ch
        S.paste(im, (x + 3, y + 3))
        lab = (labels[i] if labels else os.path.basename(p))
        d.text((x + 4, y + ch - 20), ("%d %s" % (k, lab))[:70], fill=(0, 0, 0), font=FONT)
    S.save(out, quality=86)
    print("SHEET", out, len(ims), S.size)


def commons_thumb(title, width, local):
    d = FR.api({"action": "query", "titles": title, "prop": "imageinfo",
                "iiprop": "url|size|extmetadata", "iiurlwidth": str(width)})
    page = d["query"]["pages"][0]
    if "imageinfo" not in page:
        return None
    ii = page["imageinfo"][0]
    em = ii.get("extmetadata", {})
    rec = {"title": title, "thumb": ii.get("thumburl"), "w": ii.get("width"), "h": ii.get("height"),
           "author": FR.strip_html(em.get("Artist", {}).get("value")),
           "license": em.get("LicenseShortName", {}).get("value"),
           "date": FR.strip_html(em.get("DateTimeOriginal", {}).get("value")),
           "desc": (FR.strip_html(em.get("ImageDescription", {}).get("value")) or "")[:200]}
    if not os.path.exists(local) and rec["thumb"]:
        r = FR.S.get(rec["thumb"], timeout=120)
        if r.status_code == 200:
            open(local, "wb").write(r.content)
        time.sleep(1.0)
    return rec


def part_commons():
    os.makedirs(REFS, exist_ok=True)
    dd33 = "File:Purdue University, West Lafayette, Indiana, Estados Unidos, 2012-10-15, DD 33.jpg"
    rec = commons_thumb(dd33, 2400, os.path.join(REFS, "DD33_2400.jpg"))
    print("COMMONS DD33", json.dumps(rec)[:400])
    FR.fetch(["File:Headquarters -- Memorial Union Bldg., Purdue University, West Lafayette, Indiana (77506).jpg",
              "File:Memorial Union Building, Purdue University, West Lafayette, Indiana (77509).jpg",
              "File:Purdue Student Union.JPG", "File:PurdueCampus 4.JPG"], 1600)
    known = set()
    L = json.load(open(os.path.join(TMP, "commons_lists.json"), encoding="utf-8"))
    for v in L.values():
        known.update(v)
    new = []
    for q in ("Union Club Purdue", "Purdue Memorial Union exterior", "Memorial Union West Lafayette",
              "Grant Street West Lafayette", "Purdue Union Club Hotel", "Purdue University 2012-10-15 DD",
              "Purdue Memorial Union Grant Street", "Purdue University campus aerial"):
        try:
            d = FR.api({"action": "query", "list": "search", "srsearch": q, "srnamespace": "6", "srlimit": "40"})
        except Exception as e:  # noqa: BLE001
            print("COMMONS search fail", q, e)
            continue
        hits = [m["title"] for m in d["query"]["search"]]
        fresh = [t for t in hits if t not in known and t not in new]
        print("COMMONS q=%r hits=%d new=%d" % (q, len(hits), len(fresh)))
        for t in fresh:
            print("    ", t)
        new.extend(fresh)
        time.sleep(0.8)
    keep = [t for t in new if re.search(r"union|club|grant|purdue", t, re.I)
            and not re.search(r"logo|seal|map|\.svg|\.pdf|football|basketball", t, re.I)][:32]
    paths, labels = [], []
    os.makedirs(os.path.join(REFS, "cand"), exist_ok=True)
    for t in keep:
        safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in t[5:])[:120]
        p = os.path.join(REFS, "cand", safe)
        try:
            commons_thumb(t, 420, p)
        except Exception as e:  # noqa: BLE001
            print("thumb fail", t, e)
            continue
        paths.append(p); labels.append(t[5:])
    json.dump(keep, open(os.path.join(TMP, "commons_cand2.json"), "w", encoding="utf-8"), indent=1)
    sheet(paths, os.path.join(TMP, "contact_commons2.jpg"), cols=4, labels=labels)
    four = [os.path.join(REFS, "Headquarters_--_Memorial_Union_Bldg._Purdue_University_West_Lafayette_Indiana_77506_.jpg"),
            os.path.join(REFS, "Memorial_Union_Building_Purdue_University_West_Lafayette_Indiana_77509_.jpg"),
            os.path.join(REFS, "Purdue_Student_Union.JPG"), os.path.join(REFS, "PurdueCampus_4.JPG"),
            os.path.join(REFS, "DD33_2400.jpg")]
    sheet(four, os.path.join(TMP, "contact_commons3.jpg"), cols=3, cw=700, ch=520)


# ---------------------------------------------------------------------------
def part_earch():
    os.makedirs(EAR, exist_ok=True)
    s = requests.Session()
    s.headers.update({"User-Agent": FR.UA})
    base = "https://earchives.lib.purdue.edu"
    found = []
    for term in ("union club", "union club hotel", "memorial union addition", "union club addition"):
        t = term.replace(" ", "+")
        urls = [
            base + "/digital/bl/dmwebservices/index.php?q=dmQuery/all/CISOSEARCHALL^%s^all^and/title!date!descri/title/80/1/0/0/0/0/0/json" % t,
            base + "/dmwebservices/index.php?q=dmQuery/all/CISOSEARCHALL^%s^all^and/title!date!descri/title/80/1/0/0/0/0/0/json" % t,
        ]
        ok = False
        for u in urls:
            try:
                r = s.get(u, timeout=60)
            except Exception as e:  # noqa: BLE001
                print("EARCH get error", u[:90], e)
                continue
            ct = r.headers.get("Content-Type", "")
            print("EARCH", r.status_code, ct[:30], len(r.content), u[:110])
            if r.status_code != 200:
                continue
            try:
                d = r.json()
            except ValueError:
                print("   not json:", r.text[:160].replace("\n", " "))
                continue
            recs = d.get("records") or []
            print("   records:", len(recs), "total:", (d.get("pager") or {}).get("total"))
            for rec in recs:
                key = (rec.get("collection", "").strip("/"), rec.get("pointer"))
                if key not in [(f["alias"], f["ptr"]) for f in found]:
                    found.append({"alias": key[0], "ptr": key[1], "title": rec.get("title"),
                                  "date": rec.get("date"), "descri": (rec.get("descri") or "")[:160],
                                  "term": term})
            ok = True
            break
        if not ok:
            print("EARCH no API response for", term)
        time.sleep(1)
    json.dump(found, open(os.path.join(EAR, "search.json"), "w", encoding="utf-8"), indent=1)
    print("EARCH unique records:", len(found))
    for f in found[:80]:
        print("   %s/%s | %s | %s | %s" % (f["alias"], f["ptr"], (f["title"] or "")[:80], f["date"], f["descri"][:70]))
    pick = [f for f in found if re.search(r"exterior|union club|building|addition|hotel|construction|grant|aerial|east",
                                           (f["title"] or "") + " " + (f["descri"] or ""), re.I)][:36]
    paths, labels = [], []
    for f in pick:
        p = os.path.join(EAR, "%s_%s.jpg" % (f["alias"], f["ptr"]))
        if not os.path.exists(p):
            for u in (base + "/utils/getthumbnail/collection/%s/id/%s" % (f["alias"], f["ptr"]),
                      base + "/digital/api/singleitem/collection/%s/id/%s/thumbnail" % (f["alias"], f["ptr"])):
                try:
                    r = s.get(u, timeout=60)
                except Exception:  # noqa: BLE001
                    continue
                if r.status_code == 200 and r.headers.get("Content-Type", "").startswith("image"):
                    open(p, "wb").write(r.content)
                    break
            time.sleep(0.5)
        if os.path.exists(p):
            paths.append(p); labels.append("%s/%s %s" % (f["alias"], f["ptr"], (f["title"] or "")[:50]))
    sheet(paths, os.path.join(TMP, "contact_earchives.jpg"), cols=6, cw=300, ch=280, labels=labels)


# ---------------------------------------------------------------------------
def part_misc():
    p = os.path.join(CACHE, "web", "page_00.html")
    if os.path.exists(p):
        t = open(p, encoding="utf-8", errors="replace").read()
        for pat in (r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"', r'<meta[^>]+property="og:url"[^>]+content="([^"]+)"',
                    r'<title>([^<]+)</title>', r'"datePublished":"([^"]+)"', r'"dateModified":"([^"]+)"'):
            m = re.search(pat, t)
            print("SHIEL", pat[:28], "->", m.group(1) if m else None)
        for m in re.finditer(r"<p>([^<]{40,400})</p>", t):
            if re.search(r"union|hotel|renovat|historic|club", m.group(1), re.I):
                print("SHIEL text:", m.group(1)[:300])
    q = os.path.join(TMP, "osm_buildings.json")
    if os.path.exists(q):
        d = json.load(open(q, encoding="utf-8"))
        els = d if isinstance(d, list) else d.get("elements", [])
        for e in els:
            if not isinstance(e, dict):
                print("OSM raw", str(e)[:200])
                continue
            tg = e.get("tags", {})
            c = e.get("center") or {}
            if "lat" not in c:
                print("OSM rec", {k: (str(v)[:120]) for k, v in e.items()})
                continue
            pos = ""
            if c:
                x, y = B1.ll_to_xy(c["lat"], c["lon"])
                pos = "(%.0f,%.0f)" % (x - B1.OX, y - B1.OY)
            print("OSM", e.get("type"), e.get("id"), pos, tg.get("name"), tg.get("building"),
                  {k: v for k, v in tg.items() if k in ("building:levels", "height", "roof:shape", "start_date", "addr:street")})
    z = np.load(os.path.join(TMP, "lidar_points_local.npz"))
    x, y, h = z["x"], z["y"], z["h"]

    def band(name, xa, xb, ya, yb, along, step):
        m = (x >= xa) & (x <= xb) & (y >= ya) & (y <= yb)
        vals = []
        lo, hi = (xa, xb) if along == "x" else (ya, yb)
        k = lo
        while k < hi - 1e-6:
            mm = m & (((x if along == "x" else y) >= k) & ((x if along == "x" else y) < k + step))
            vals.append("%.0f:%s" % (k, ("%.1f" % np.percentile(h[mm], 90)) if mm.sum() >= 3 else "-"))
            k += step
        print("LIDAR %-22s %s" % (name, " ".join(vals)))

    band("south y-3..-0.3", 0, 30, -3, -0.3, "x", 2)
    band("south y-8..-3", 0, 30, -8, -3, "x", 2)
    band("north y119.8..123", 0, 36, 119.8, 123, "x", 2)
    band("north y123..128", 0, 36, 123, 128, "x", 2)
    band("Sbody west x1..4.5", 1, 4.5, 0, 42, "y", 3)
    band("Mid west x10..13.6", 10, 13.6, 42, 78, "y", 3)
    band("Nwest west x-3..-0.4", -3, -0.4, 78, 120, "y", 3)
    band("Nwest east x15.8..18", 15.8, 18, 83, 104, "y", 3)
    band("Ncross east x35.3..38", 35.3, 38, 104, 120, "y", 2)
    band("Mid east x31..33.5", 31, 33.5, 40, 78, "y", 2)


if __name__ == "__main__":
    which = sys.argv[1:] or ["misc", "plans", "oblique", "commons", "earch"]
    for name in which:
        t0 = time.time()
        try:
            globals()["part_" + name]()
        except Exception as e:  # noqa: BLE001
            import traceback
            print("PART %s FAILED: %s" % (name, e))
            traceback.print_exc(limit=4)
        print("PART %s done in %.0f s" % (name, time.time() - t0))
