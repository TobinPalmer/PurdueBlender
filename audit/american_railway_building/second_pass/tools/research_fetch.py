"""american_railway_building second-pass research fetch (public, documented sources only).

python research_fetch.py [part ...]      parts: esri pdf web commons cdm osm lidar   (default: all)

- Raw downloads go to the cache folder (cache/american_railway_building/sources/).
- Downscaled / derived snapshots that may be committed go to audit/american_railway_building/second_pass/sources/.
- Every network fetch is recorded in cache/.../scratch/fetch_log.json (url, bytes, sha256, retrieved).
- One attempt per URL; failures are printed and skipped (no retries, no work-arounds).
Local frame: campus XY (modular/AGENTS.md) minus placement origin (83.03792572, 60.04324341); +X east, +Y north.
"""
import hashlib
import io
import json
import math
import re
import sys
from pathlib import Path

import requests
from PIL import Image, ImageDraw

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\american_railway_building")
RAW = CACHE / "sources"
SCR = CACHE / "scratch"
SRC = WC / "audit" / "american_railway_building" / "second_pass" / "sources"
for d in (RAW, SCR, SRC):
    d.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "PurdueBlenderResearch/1.0 (Purdue campus model second-pass exterior research; gotsevrossen@github)"}
TODAY = "2026-12-07"
ORIGIN = (83.03792572, 60.04324341)
KX = 111412.84 * math.cos(math.radians(40.4274))
KY = 111040.0
RAIL_LL = (40.42794, -86.91272)
# FID 107 (outer wall line) A(N) D(W) C(S) B(E), CCW; FID 110 equipment polygon (local m)
FID107 = [(3.024857, 7.573456), (-9.231537, -2.484035), (-3.981125, -8.889172), (8.275253, 1.16824)]
FID110 = [(5.88, 9.853), (7.879, 7.48), (5.026, 5.116), (4.027, 6.347), (3.029, 7.577)]
LOG = []


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def get(url, out, timeout=120, stream=True, max_bytes=None):
    out = Path(out)
    if out.exists() and out.stat().st_size > 0:
        return {"url": url, "path": str(out), "cached": True}
    r = requests.get(url, headers=UA, timeout=timeout, stream=stream)
    r.raise_for_status()
    n = 0
    with open(out, "wb") as fh:
        for chunk in r.iter_content(1 << 16):
            fh.write(chunk)
            n += len(chunk)
            if max_bytes and n > max_bytes:
                break
    rec = {"url": url, "path": str(out), "bytes": out.stat().st_size, "sha256": sha(out), "retrieved": TODAY,
           "content_type": r.headers.get("content-type")}
    LOG.append(rec)
    return rec


def text(url, timeout=60):
    r = requests.get(url, headers=UA, timeout=timeout)
    LOG.append({"url": url, "status": r.status_code, "bytes": len(r.content), "retrieved": TODAY, "kind": "html/json"})
    return r


def xy_to_ll(x, y):
    return 40.4274 + y / KY, -86.9137 + x / KX


def ll_to_local(lat, lon):
    return (lon + 86.9137) * KX - ORIGIN[0], (lat - 40.4274) * KY - ORIGIN[1]


def ll_to_tile(lat, lon, z):
    n = 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def save_jpg(img, path, long_edge=1600, q=88):
    img = img.convert("RGB")
    s = long_edge / max(img.size)
    if s < 1:
        img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.LANCZOS)
    img.save(path, quality=q)
    return path


def contact(files, out, cell=300, cols=5, labels=None):
    files = [f for f in files if Path(f).exists()]
    if not files:
        return None
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * cell, rows * (cell + 16)), (25, 25, 25))
    d = ImageDraw.Draw(sheet)
    for k, f in enumerate(files):
        try:
            im = Image.open(f).convert("RGB")
        except Exception:
            continue
        im.thumbnail((cell - 4, cell - 4))
        x, y = (k % cols) * cell, (k // cols) * (cell + 16)
        sheet.paste(im, (x + 2, y + 2))
        d.text((x + 4, y + cell), (labels[k] if labels else f"{k}:{Path(f).name}")[:46], fill=(255, 255, 0))
    sheet.save(out, quality=85)
    return out


# ---------------------------------------------------------------------------------------------
def part_esri():
    for z, half, scale in ((20, 26.0, 3), (19, 60.0, 2)):
        cx, cy = ORIGIN
        lat0, lon0 = xy_to_ll(cx - half, cy - half)
        lat1, lon1 = xy_to_ll(cx + half, cy + half)
        tx0, ty1 = ll_to_tile(lat0, lon0, z)
        tx1, ty0 = ll_to_tile(lat1, lon1, z)
        X0, X1, Y0, Y1 = int(tx0), int(tx1), int(ty0), int(ty1)
        mos = Image.new("RGB", ((X1 - X0 + 1) * 256, (Y1 - Y0 + 1) * 256))
        for tx in range(X0, X1 + 1):
            for ty in range(Y0, Y1 + 1):
                f = RAW / f"esri_{z}_{tx}_{ty}.jpg"
                url = f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{ty}/{tx}"
                try:
                    get(url, f, timeout=60)
                    mos.paste(Image.open(f).convert("RGB"), ((tx - X0) * 256, (ty - Y0) * 256))
                except Exception as e:  # noqa: BLE001
                    print("ESRI tile fail", z, tx, ty, type(e).__name__, str(e)[:120])

        def px(lx, ly):
            lat, lon = xy_to_ll(lx + ORIGIN[0], ly + ORIGIN[1])
            tx, ty = ll_to_tile(lat, lon, z)
            return (tx - X0) * 256, (ty - Y0) * 256

        a = px(-half, half)
        b = px(half, -half)
        crop = mos.crop((int(a[0]), int(a[1]), int(b[0]), int(b[1])))
        crop = crop.resize((crop.width * scale, crop.height * scale), Image.LANCZOS)
        plain = crop.copy()
        d = ImageDraw.Draw(crop)

        def cp(lx, ly):
            p = px(lx, ly)
            return (p[0] - int(a[0])) * scale, (p[1] - int(a[1])) * scale

        d.line([cp(*p) for p in FID107 + FID107[:1]], fill=(255, 40, 40), width=2)
        d.line([cp(*p) for p in FID110 + FID110[:1]], fill=(255, 230, 0), width=2)
        for lab, p in zip("ADCB", FID107):
            q = cp(*p)
            d.text((q[0] + 4, q[1] - 12), lab, fill=(255, 80, 80))
        # 5 m grid ticks + scale bar + north arrow
        x0, y0 = cp(-half + 2, -half + 2)
        x1, _ = cp(-half + 12, -half + 2)
        d.line([(x0, y0), (x1, y0)], fill=(255, 255, 255), width=3)
        d.text((x0, y0 - 14), "10 m", fill=(255, 255, 255))
        nx, ny = cp(half - 3, half - 3)
        d.line([(nx, ny + 30), (nx, ny)], fill=(255, 255, 255), width=3)
        d.text((nx - 4, ny + 32), "N", fill=(255, 255, 255))
        d.text((6, 6), f"Esri World Imagery z{z} (Maxar/Earthstar); red=FID107 outer wall line, yellow=FID110 equipment (GIS)",
               fill=(255, 255, 255))
        save_jpg(plain, SRC / f"aerial_esri_z{z}.jpg", 1600)
        save_jpg(crop, SRC / f"aerial_esri_z{z}_overlay.jpg", 1600)
        print(f"ESRI z{z}: tiles {(X1 - X0 + 1) * (Y1 - Y0 + 1)}, crop {crop.size}, m/px {(2 * half) / crop.width:.4f}")


# ---------------------------------------------------------------------------------------------
def part_pdf():
    import fitz
    url = "https://engineering.purdue.edu/~frosch/Renderings/Masterplans/ME-RAIL-HAMP%20Study.pdf"
    f = RAW / "ME-RAIL-HAMP_Study.pdf"
    try:
        get(url, f, timeout=300)
    except Exception as e:  # noqa: BLE001
        print("PDF download fail", type(e).__name__, str(e)[:200])
        return
    doc = fitz.open(f)
    print("PDF pages", doc.page_count, "bytes", f.stat().st_size)
    hits = []
    for i, pg in enumerate(doc):
        t = pg.get_text()
        n_rail = len(re.findall(r"railway|\bRAIL\b", t, re.I))
        if n_rail:
            nums = [ln.strip() for ln in t.splitlines() if re.fullmatch(r"\d{1,3}", ln.strip())]
            hits.append({"idx": i, "n_rail": n_rail, "nums": nums[-4:], "imgs": len(pg.get_images()),
                         "head": re.sub(r"\s+", " ", t)[:110]})
    for h in hits:
        print("PDFHIT", json.dumps(h))
    want = [h["idx"] for h in hits if any(n in ("103", "104", "105", "106", "107") for n in h["nums"])]
    if not want:
        want = [h["idx"] for h in sorted(hits, key=lambda h: -h["n_rail"])[:8]]
    thumbs = []
    for h in hits[:40]:
        pg = doc[h["idx"]]
        pix = pg.get_pixmap(dpi=40)
        p = SCR / f"pdf_thumb_{h['idx']:03d}.jpg"
        Image.frombytes("RGB", (pix.width, pix.height), pix.samples).save(p, quality=80)
        thumbs.append(p)
    contact(thumbs, SCR / "contact_pdf_hits.jpg", cell=260, cols=6, labels=[f"idx{h['idx']} p{','.join(h['nums'][-2:])}" for h in hits[:40]])
    for i in want[:8]:
        pg = doc[i]
        pix = pg.get_pixmap(dpi=170)
        im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        im.save(RAW / f"study_idx{i:03d}_170dpi.png")
        save_jpg(im, SCR / f"study_idx{i:03d}_1600.jpg", 1600)
        for k, info in enumerate(pg.get_images(full=True)):
            xref = info[0]
            try:
                base = doc.extract_image(xref)
            except Exception:
                continue
            if base["width"] * base["height"] >= 250 * 250:
                p = RAW / f"study_idx{i:03d}_img{k}_{base['width']}x{base['height']}.{base['ext']}"
                p.write_bytes(base["image"])
                print("PDFIMG", p.name)
    print("PDF rendered idx", want[:8])


# ---------------------------------------------------------------------------------------------
def part_web():
    from bs4 import BeautifulSoup
    got = []
    # 1) Purdue ME history page: images mentioning rail
    try:
        u = "https://engineering.purdue.edu/ME/AboutUs/History"
        r = text(u)
        s = BeautifulSoup(r.text, "html.parser")
        for im in s.find_all("img"):
            src = im.get("src") or ""
            alt = im.get("alt") or ""
            if re.search(r"rail", src + alt, re.I):
                full = requests.compat.urljoin(u, src)
                p = RAW / ("mehist_" + Path(src).name)
                try:
                    get(full, p)
                    got.append(p)
                    print("MEHIST", full, "|", alt[:80])
                except Exception as e:  # noqa: BLE001
                    print("MEHIST fail", full, type(e).__name__)
        for a in s.find_all("a"):
            if re.search(r"rail", (a.get("href") or "") + a.get_text(), re.I):
                print("MEHIST link", a.get("href"), "|", a.get_text()[:60])
    except Exception as e:  # noqa: BLE001
        print("MEHIST page fail", type(e).__name__, str(e)[:120])
    # 2) Emergency preparedness page: links to plans / images
    try:
        u = "https://www.purdue.edu/operations/emergency-preparedness/rail/"
        r = text(u)
        s = BeautifulSoup(r.text, "html.parser")
        print("EMERG status", r.status_code)
        n = 0
        for tag, attr in (("a", "href"), ("img", "src")):
            for el in s.find_all(tag):
                h = el.get(attr) or ""
                if re.search(r"\.(pdf|jpe?g|png)(\?|$)", h, re.I) and not re.search(r"logo|icon|sprite", h, re.I):
                    full = requests.compat.urljoin(u, h)
                    print("EMERG", tag, full, "|", (el.get_text() if tag == "a" else el.get("alt") or "")[:70].strip())
                    if n < 8 and re.search(r"rail|floor|evac|plan|map", full + (el.get_text() if tag == "a" else ""), re.I):
                        p = RAW / ("emerg_" + re.sub(r"[^A-Za-z0-9._-]", "_", Path(h.split("?")[0]).name))
                        try:
                            get(full, p)
                            got.append(p)
                            n += 1
                        except Exception as e:  # noqa: BLE001
                            print("EMERG fail", full, type(e).__name__)
        txt = re.sub(r"\s+", " ", s.get_text())
        k = txt.lower().find("floor")
        print("EMERG text:", txt[max(0, k - 300):k + 900] if k >= 0 else txt[:800])
    except Exception as e:  # noqa: BLE001
        print("EMERG page fail", type(e).__name__, str(e)[:120])
    # 3) American Structurepoint project page (Wix): original media
    try:
        u = "https://www.structurepoint.com/product-page/purdue-university-american-railway-building-renovations"
        r = text(u)
        ids = []
        for m in re.finditer(r"static\.wixstatic\.com/media/([A-Za-z0-9_]+~mv2\.(?:jpg|jpeg|png|webp))", r.text):
            if m.group(1) not in ids:
                ids.append(m.group(1))
        print("SPOINT status", r.status_code, "media ids", len(ids))
        s = BeautifulSoup(r.text, "html.parser")
        desc = re.sub(r"\s+", " ", s.get_text())
        k = desc.lower().find("railway")
        print("SPOINT text:", desc[max(0, k - 200):k + 1500] if k >= 0 else desc[:600])
        for i, mid in enumerate(ids[:18]):
            p = RAW / f"spoint_{i:02d}_{mid}"
            try:
                get("https://static.wixstatic.com/media/" + mid, p, max_bytes=15_000_000)
                got.append(p)
            except Exception as e:  # noqa: BLE001
                print("SPOINT fail", mid, type(e).__name__)
    except Exception as e:  # noqa: BLE001
        print("SPOINT page fail", type(e).__name__, str(e)[:120])
    # 4) Purdue historic campus facilities database page
    try:
        u = "https://collections.lib.purdue.edu/campus/buildings"
        r = text(u)
        print("HISTDB status", r.status_code, len(r.text))
        for m in re.finditer(r"[^<>\"']{0,160}[Rr]ailway[^<>\"']{0,200}", r.text):
            print("HISTDB ctx", m.group(0)[:300].replace("\n", " "))
        for m in re.finditer(r"href=\"([^\"]*(?:rail|RAIL)[^\"]*)\"", r.text):
            print("HISTDB href", m.group(1))
        for m in re.finditer(r"https?://[^\"'\s]*(?:arcgis|FeatureServer|MapServer)[^\"'\s]*", r.text):
            print("HISTDB service", m.group(0)[:200])
    except Exception as e:  # noqa: BLE001
        print("HISTDB fail", type(e).__name__, str(e)[:120])
    if got:
        contact(got, SCR / "contact_web.jpg", cell=320, cols=5)
    print("WEB files", len(got))


# ---------------------------------------------------------------------------------------------
def commons_api(params):
    params = dict(params, format="json")
    r = requests.get("https://commons.wikimedia.org/w/api.php", params=params, headers=UA, timeout=40)
    LOG.append({"url": r.url, "status": r.status_code, "retrieved": TODAY, "kind": "commons api"})
    return r.json()


def part_commons():
    titles = []
    for q in ("American Railway Building Purdue", "Purdue railway building", "American Railway Association Purdue",
              "Purdue Mechanical Engineering annex railway"):
        try:
            d = commons_api({"action": "query", "list": "search", "srsearch": q, "srnamespace": 6, "srlimit": 30})
            hits = [m["title"] for m in d["query"]["search"]]
            print("COMMONS search", q, d["query"]["searchinfo"].get("totalhits"), hits[:12])
            titles += [t for t in hits if re.search(r"rail", t, re.I)]
        except Exception as e:  # noqa: BLE001
            print("COMMONS search fail", q, type(e).__name__)
    try:
        d = commons_api({"action": "query", "list": "geosearch", "gscoord": f"{RAIL_LL[0]}|{RAIL_LL[1]}", "gsradius": 160,
                         "gsnamespace": 6, "gslimit": 100})
        for m in d["query"]["geosearch"]:
            lx, ly = ll_to_local(m["lat"], m["lon"])
            print(f"COMMONS geo {m['dist']:6.1f} m local({lx:7.1f},{ly:7.1f}) {m['title']}")
            if m["dist"] <= 120:
                titles.append(m["title"])
    except Exception as e:  # noqa: BLE001
        print("COMMONS geo fail", type(e).__name__)
    got = []
    seen = set()
    for t in titles:
        if t in seen or len(got) >= 16:
            continue
        seen.add(t)
        try:
            d = commons_api({"action": "query", "titles": t, "prop": "imageinfo", "iiprop": "url|size|extmetadata",
                             "iiurlwidth": 1280})
            for pgx in d["query"]["pages"].values():
                ii = (pgx.get("imageinfo") or [{}])[0]
                em = ii.get("extmetadata", {})
                g = lambda k: re.sub(r"<[^>]+>", "", str(em.get(k, {}).get("value", "")))[:120]  # noqa: E731
                print("COMMONS file", json.dumps({"title": t, "url": ii.get("descriptionurl"), "artist": g("Artist"),
                                                   "license": g("LicenseShortName"), "date": g("DateTimeOriginal"),
                                                   "desc": g("ImageDescription")}))
                th = ii.get("thumburl")
                if th:
                    p = RAW / ("commons_" + re.sub(r"[^A-Za-z0-9._-]", "_", t[5:])[:80] + ".jpg")
                    get(th, p)
                    got.append(p)
        except Exception as e:  # noqa: BLE001
            print("COMMONS info fail", t, type(e).__name__)
    if got:
        contact(got, SCR / "contact_commons.jpg", cell=300, cols=5)
    print("COMMONS files", len(got))


# ---------------------------------------------------------------------------------------------
def part_cdm():
    host = "https://earchives.lib.purdue.edu"
    got = []
    for term in ("american railway", "railway building", "draft gear"):
        url = (f"{host}/digital/bl/dmwebservices/index.php?q=dmQuery/all/CISOSEARCHALL^{requests.utils.quote(term)}^all^and/"
               f"title!date!descri!subjec/nosort/100/1/0/0/0/0/0/0/json")
        try:
            r = text(url)
            d = r.json()
            recs = d.get("records", [])
            print("CDM", term, "total", d.get("pager", {}).get("total"))
            for rec in recs[:40]:
                line = f"{rec.get('collection')} {rec.get('pointer')} | {rec.get('title')} | {rec.get('date')} | " \
                       f"{str(rec.get('descri') or '')[:140]}"
                print("CDM rec", line.replace("\n", " "))
                blob = f"{rec.get('title')} {rec.get('descri')} {rec.get('subjec')}"
                if re.search(r"railway", blob, re.I) and len(got) < 12:
                    alias = str(rec.get("collection")).strip("/")
                    ptr = rec.get("pointer")
                    p = RAW / f"cdm_{alias}_{ptr}.jpg"
                    try:
                        get(f"{host}/iiif/2/{alias}:{ptr}/full/1600,/0/default.jpg", p, timeout=90)
                        got.append(p)
                    except Exception as e:  # noqa: BLE001
                        print("CDM iiif fail", alias, ptr, type(e).__name__)
        except Exception as e:  # noqa: BLE001
            print("CDM fail", term, type(e).__name__, str(e)[:120])
    if got:
        contact(got, SCR / "contact_cdm.jpg", cell=300, cols=5)
    print("CDM files", len(got))


# ---------------------------------------------------------------------------------------------
def part_osm():
    q = f"[out:json][timeout:25];(way(around:35,{RAIL_LL[0]},{RAIL_LL[1]})[building];);out tags geom;"
    try:
        r = requests.post("https://overpass-api.de/api/interpreter", data={"data": q}, headers=UA, timeout=60)
        LOG.append({"url": "https://overpass-api.de/api/interpreter", "query": q, "status": r.status_code, "retrieved": TODAY})
        d = r.json()
        out = []
        for el in d.get("elements", []):
            ring = [ll_to_local(g["lat"], g["lon"]) for g in el.get("geometry", [])]
            out.append({"id": el["id"], "tags": el.get("tags"), "ring_local": [(round(x, 2), round(y, 2)) for x, y in ring]})
            print("OSM way", el["id"], json.dumps(el.get("tags")), "verts", len(ring),
                  "x", round(min(p[0] for p in ring), 2), round(max(p[0] for p in ring), 2),
                  "y", round(min(p[1] for p in ring), 2), round(max(p[1] for p in ring), 2))
        (SCR / "osm_buildings.json").write_text(json.dumps(out, indent=1))
    except Exception as e:  # noqa: BLE001
        print("OSM fail", type(e).__name__, str(e)[:120])


# ---------------------------------------------------------------------------------------------
def part_lidar():
    import laspy
    import numpy as np
    from pyproj import Transformer
    from shapely.geometry import Point, Polygon
    cands = [
        Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\sources\in2018_30001885_12.copc.laz"),
        Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\massing_forney_hall_of_chemical_engineering_frny_d94ba3a\lidar\in2018_30001885_12.copc.laz"),
    ]
    # provenance URL of the tile, as recorded by the agent that downloaded it
    for ref in (WC / "audit/knoy_hall/second_pass/reference_index.json",
                WC / "audit/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/second_pass/reference_index.json"):
        if ref.exists():
            for m in set(re.findall(r"https?://[^\"\s]*30001885[^\"\s]*", ref.read_text(encoding="utf-8", errors="ignore"))):
                print("LIDAR tile url (recorded by peer):", m)
    src = next((c for c in cands if c.exists()), None)
    if src is None:
        print("LIDAR: no local copy of in2018_30001885_12 found; skipped")
        return
    to_sp = Transformer.from_crs("EPSG:4326", "EPSG:2968", always_xy=True)
    cx, cy = to_sp.transform(RAIL_LL[1], RAIL_LL[0])
    R = 120.0  # ftUS half box (~36.6 m)
    pts = None
    try:
        from laspy import CopcReader
        with CopcReader.open(str(src)) as cr:
            hdr = cr.header
            # z bounds from the header (+-1e9 overflowed laspy's int32 cast and returned 0 points in run 1)
            b = laspy.copc.Bounds(mins=np.array([cx - R, cy - R, float(hdr.mins[2])]),
                                  maxs=np.array([cx + R, cy + R, float(hdr.maxs[2])]))
            pts = cr.query(b)
            crs = hdr.parse_crs()
    except Exception as e:  # noqa: BLE001
        print("LIDAR copc query failed, chunk scan:", type(e).__name__, str(e)[:120])
        xs, ys, zs, cs = [], [], [], []
        with laspy.open(str(src)) as fh:
            crs = fh.header.parse_crs()
            for ch in fh.chunk_iterator(3_000_000):
                X = np.asarray(ch.x); Y = np.asarray(ch.y)
                m = (X > cx - R) & (X < cx + R) & (Y > cy - R) & (Y < cy + R)
                if m.any():
                    xs.append(X[m]); ys.append(Y[m]); zs.append(np.asarray(ch.z)[m]); cs.append(np.asarray(ch.classification)[m])
        X = np.concatenate(xs); Y = np.concatenate(ys); Z = np.concatenate(zs); C = np.concatenate(cs)
    if pts is not None:
        X = np.asarray(pts.x); Y = np.asarray(pts.y); Z = np.asarray(pts.z); C = np.asarray(pts.classification)
    print("LIDAR src", src.name, "crs", getattr(crs, "name", crs), "n", len(X), "classes", sorted(set(C.tolist())))
    print("LIDAR public tile url: https://giselevationingov.s3.amazonaws.com/copc/statewide/2018/SPW/ql2/in2018_30001885_12.copc.laz")
    if len(X) == 0:
        print("LIDAR: 0 points in query box; skipped")
        return
    FT = 0.304800609601219
    Zm = Z * FT if np.median(Z) > 400 else Z
    tr = Transformer.from_crs("EPSG:2968", "EPSG:4326", always_xy=True)
    lon, lat = tr.transform(X, Y)
    lx = (lon + 86.9137) * KX - ORIGIN[0]
    ly = (lat - 40.4274) * KY - ORIGIN[1]
    fp = Polygon(FID107)
    eq = Polygon(FID110)
    inside = np.array([fp.contains(Point(a, b)) for a, b in zip(lx, ly)], dtype=bool)
    dist = np.array([0.0 if ins else fp.exterior.distance(Point(a, b)) for a, b, ins in zip(lx, ly, inside)])
    g = (C == 2) & (~inside)
    # per-side ground: side by outward normal of nearest edge
    normals = {"NW": (-0.6343, 0.7731), "SW": (-0.7734, -0.6340), "SE": (0.6343, -0.7730), "NE": (0.7734, 0.6339)}
    cxl, cyl = fp.centroid.x, fp.centroid.y
    res = {"source_file": src.name, "crs": str(getattr(crs, "name", crs)), "n_points": int(len(X)),
           "z_units_converted_from_ftUS": bool(np.median(Z) > 400), "ground": {}, "zones": {}}
    band = g & (dist > 1.0) & (dist < 8.0)
    g_all = float(np.median(Zm[band])) if band.any() else float(np.median(Zm[g]))
    res["ground"]["all_1_8m"] = {"median_navd88_m": round(g_all, 3), "n": int(band.sum())}
    for k, (nx_, ny_) in normals.items():
        dirs = (lx - cxl) * nx_ + (ly - cyl) * ny_
        m = band & (dirs > 0) & (np.abs((lx - cxl) * (-ny_) + (ly - cyl) * nx_) < (8.5 if k in ("NW", "SE") else 4.5))
        res["ground"][k] = {"median_rel_all_m": round(float(np.median(Zm[m]) - g_all), 2) if m.any() else None,
                            "n": int(m.sum())}
    H = Zm - g_all
    inner = fp.buffer(-0.9)
    edge_band = fp.difference(fp.buffer(-0.6))
    zones = {"roof_inner(-0.9m)": inner, "edge_band(0-0.6m in)": edge_band, "FID110_equipment": eq,
             "outside_0_3m": fp.buffer(3.0).difference(fp)}
    nong = C != 2
    for name, poly in zones.items():
        m = nong & np.array([poly.contains(Point(a, b)) for a, b in zip(lx, ly)])
        h = H[m]
        if len(h) == 0:
            res["zones"][name] = {"n": 0}
            continue
        res["zones"][name] = {"n": int(len(h)),
                              "pct": {str(p): round(float(np.percentile(h, p)), 2) for p in (5, 25, 50, 75, 90, 95, 99)},
                              "max": round(float(h.max()), 2),
                              "classes": {str(c): int((C[m] == c).sum()) for c in sorted(set(C[m].tolist()))}}
    # per-face edge-band maxima (parapet) and roof points list
    for k, (nx_, ny_) in normals.items():
        dirs = (lx - cxl) * nx_ + (ly - cyl) * ny_
        m = nong & inside & (dist == 0.0)
        mm = m & np.array([edge_band.contains(Point(a, b)) for a, b in zip(lx, ly)]) & (dirs > (3.5 if k in ("SW", "NE") else 7.0))
        res["zones"][f"edge_{k}"] = {"n": int(mm.sum()), "vals": sorted([round(float(v), 2) for v in H[mm]])[-12:]}
    roofm = nong & inside
    res["roof_points_local"] = [[round(float(a), 2), round(float(b), 2), round(float(h), 2)] for a, b, h in zip(lx[roofm], ly[roofm], H[roofm])]
    # 0.5 m DSM image
    cell, half = 0.5, 30.0
    n = int(2 * half / cell)
    grid = np.full((n, n), np.nan)
    for a, b_, h, c in zip(lx, ly, H, C):
        i, j = int((half - b_) / cell), int((a + half) / cell)
        if 0 <= i < n and 0 <= j < n:
            v = h if c != 2 else min(h, 0.3)
            if np.isnan(grid[i, j]) or v > grid[i, j]:
                grid[i, j] = v
    sc = 12
    img = Image.new("RGB", (n * sc, n * sc), (20, 20, 20))
    d = ImageDraw.Draw(img)

    def col(h):
        if np.isnan(h):
            return (20, 20, 20)
        t = max(0.0, min(1.0, h / 14.0))
        st = [(0, (40, 60, 160)), (0.3, (40, 170, 200)), (0.55, (60, 200, 80)), (0.7, (240, 220, 40)), (0.85, (240, 120, 30)), (1, (230, 30, 30))]
        for (t0, c0), (t1, c1) in zip(st, st[1:]):
            if t <= t1:
                f = (t - t0) / (t1 - t0)
                return tuple(int(c0[q] + f * (c1[q] - c0[q])) for q in range(3))
        return st[-1][1]
    for i in range(n):
        for j in range(n):
            d.rectangle([j * sc, i * sc, j * sc + sc - 1, i * sc + sc - 1], fill=col(grid[i, j]))
    P = lambda a, b_: ((a + half) / cell * sc, (half - b_) / cell * sc)  # noqa: E731
    d.line([P(*p) for p in FID107 + FID107[:1]], fill=(255, 255, 255), width=2)
    d.line([P(*p) for p in FID110 + FID110[:1]], fill=(255, 255, 0), width=2)
    for k2 in range(0, 15, 1):
        d.rectangle([n * sc - 70, 20 + k2 * 14, n * sc - 50, 32 + k2 * 14], fill=col(float(k2)))
        d.text((n * sc - 46, 20 + k2 * 14), f"{k2} m", fill=(230, 230, 230))
    for gx in range(-30, 31, 10):
        d.line([P(gx, half), P(gx, -half)], fill=(70, 70, 70))
        d.line([P(-half, gx), P(half, gx)], fill=(70, 70, 70))
    d.text((6, 6), f"Indiana 2017-18 QL2 LiDAR ({src.name}); max return height above local ground {g_all:.2f} m NAVD88; 0.5 m cells; local frame",
           fill=(255, 255, 255))
    save_jpg(img, SRC / "lidar_dsm_local.jpg", 1400)
    (WC / "audit/american_railway_building/second_pass/lidar_stats.json").write_text(json.dumps(res, indent=1))
    print("LIDAR", json.dumps({k: v for k, v in res.items() if k != "roof_points_local"})[:5000])
    print("LIDAR roof pts", len(res["roof_points_local"]))


PARTS = {"esri": part_esri, "pdf": part_pdf, "web": part_web, "commons": part_commons, "cdm": part_cdm, "osm": part_osm,
         "lidar": part_lidar}
if __name__ == "__main__":
    which = sys.argv[1:] or list(PARTS)
    for w in which:
        print(f"===== {w}")
        try:
            PARTS[w]()
        except Exception as e:  # noqa: BLE001
            print(f"PART {w} failed:", type(e).__name__, str(e)[:300])
        sys.stdout.flush()
    old = json.loads((SCR / "fetch_log.json").read_text()) if (SCR / "fetch_log.json").exists() else []
    (SCR / "fetch_log.json").write_text(json.dumps(old + LOG, indent=1))
    print("fetch log entries", len(LOG))
