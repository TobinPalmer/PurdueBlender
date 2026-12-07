"""Second, rate-limited reference discovery pass for psychological_sciences (PSYC).

Documented public APIs only, descriptive User-Agent, polite delays, backoff on HTTP 429:
  commons2 : Wikimedia Commons MediaWiki API, geosearch titles only (image files), imageinfo +
             coordinates in batches of 50, 330 px standard thumbnails, captioned contact sheets
  earch2   : Purdue e-Archives CONTENTdm dmwebservices, restricted to the photo collections
             pbuildings + puhistphot, plus a title listing of pbuildings filtered by keyword
  osm2     : OpenStreetMap Overpass (small around: query), fallback to the kumi.systems mirror
  campus   : grep the cached Purdue campus building-history page for PSYC / Peirce links
Raw output -> cache folder; compact summary -> audit/.../research/fetch2_summary.json
Usage: python research_fetch2.py [sections...]
"""
import json
import math
import re
import sys
import time
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageOps

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences\research")
OUT = WC / "audit/psychological_sciences/second_pass/research"
for d in (CACHE, CACHE / "commons2_thumbs", CACHE / "earch2_thumbs", CACHE / "sheets", OUT):
    d.mkdir(parents=True, exist_ok=True)

UA = ("PurdueBlenderSecondPass/1.0 (non-commercial Purdue campus 3D model research; "
      "reference discovery for one building; python-requests)")
S = requests.Session()
S.headers.update({"User-Agent": UA})
CENTER = (40.42697, -86.91496)  # lat, lon of the PSYC local origin
IMG_EXT = (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp")


def lonlat_to_local(lon, lat):
    return (lon + 86.9137) * 84810.604 + 106.6966, (lat - 40.4274) * 111040.0 + 48.275


def bearing_dist(lat, lon):
    x, y = lonlat_to_local(lon, lat)
    return x, y, math.hypot(x, y), (math.degrees(math.atan2(x, y)) + 360) % 360


def get(url, params=None, timeout=60, delay=2.0, tries=4):
    for k in range(tries):
        time.sleep(delay)
        try:
            r = S.get(url, params=params, timeout=timeout)
        except requests.RequestException as e:
            print("  request error", type(e).__name__, str(e)[:120])
            time.sleep(10 * (k + 1))
            continue
        if r.status_code in (429, 503, 504):
            ra = r.headers.get("Retry-After")
            wait = int(ra) if (ra and ra.isdigit()) else 20 * (k + 1)
            wait = min(wait, 90)
            print("  HTTP %d, waiting %ds" % (r.status_code, wait))
            time.sleep(wait)
            continue
        return r
    return r


def make_sheet(items, out_path, cols=6, tw=260, th=200, cap_h=34):
    rows = max(1, math.ceil(len(items) / cols))
    sheet = Image.new("RGB", (cols * (tw + 4), rows * (th + cap_h + 4)), (30, 30, 30))
    dr = ImageDraw.Draw(sheet)
    for k, (p, cap) in enumerate(items):
        x = (k % cols) * (tw + 4)
        y = (k // cols) * (th + cap_h + 4)
        try:
            im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
            im.thumbnail((tw, th))
            sheet.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
        except Exception:
            dr.text((x + 4, y + 4), "load error", fill=(255, 80, 80))
        for li, t in enumerate([cap[i:i + 42] for i in range(0, min(len(cap), 84), 42)]):
            dr.text((x + 2, y + th + 2 + li * 15), t, fill=(240, 240, 120))
    sheet.save(out_path, quality=85)


# ------------------------------------------------------------------ Commons
def commons(params):
    p = {"format": "json", "formatversion": "2"}
    p.update(params)
    r = get("https://commons.wikimedia.org/w/api.php", p, delay=2.0)
    r.raise_for_status()
    return r.json()


def section_commons2(summary):
    titles = {}
    for prim in ("primary", "secondary"):
        try:
            js = commons({"action": "query", "list": "geosearch", "gscoord": "%f|%f" % CENTER,
                          "gsradius": "350", "gsnamespace": "6", "gslimit": "500", "gsprimary": prim})
            for g in js.get("query", {}).get("geosearch", []):
                t = g["title"]
                if t.lower().endswith(IMG_EXT):
                    titles.setdefault(t, {"geo": prim, "geo_dist": g.get("dist"), "glat": g.get("lat"), "glon": g.get("lon")})
        except Exception as e:
            print("geosearch error", prim, e)
    print("commons geosearch image titles:", len(titles))
    # category members of PSYC / Peirce categories, if such categories exist
    cats = []
    for q in ("Psychological Sciences Building Purdue", "Peirce Hall Purdue"):
        try:
            js = commons({"action": "query", "list": "search", "srsearch": q, "srnamespace": "14", "srlimit": "10"})
            for s in js.get("query", {}).get("search", []):
                if re.search(r"Psycholog|Peirce", s["title"], re.I):
                    cats.append(s["title"])
        except Exception as e:
            print("cat search error", q, e)
    for c in sorted(set(cats)):
        try:
            js = commons({"action": "query", "list": "categorymembers", "cmtitle": c, "cmtype": "file", "cmlimit": "200"})
            for m in js.get("query", {}).get("categorymembers", []):
                if m["title"].lower().endswith(IMG_EXT):
                    titles.setdefault(m["title"], {}).update({"cat": c})
        except Exception as e:
            print("catmembers error", c, e)
    summary["commons2"] = {"titles": len(titles), "categories": sorted(set(cats))}
    info = {}
    tl = sorted(titles)
    for i in range(0, len(tl), 50):
        batch = tl[i:i + 50]
        try:
            js = commons({"action": "query", "titles": "|".join(batch), "prop": "imageinfo|coordinates",
                          "iiprop": "url|size|extmetadata|timestamp", "iiurlwidth": "330",
                          "iiextmetadatafilter": "Artist|LicenseShortName|DateTimeOriginal|ImageDescription|ObjectName",
                          "coprop": "type|name", "coprimary": "all"})
        except Exception as e:
            print("imageinfo error", i, e)
            continue
        for pg in js.get("query", {}).get("pages", []):
            ii = (pg.get("imageinfo") or [{}])[0]
            em = ii.get("extmetadata", {})
            coords = pg.get("coordinates", [])
            cam = next((c for c in coords if c.get("primary")), coords[0] if coords else None)
            rec = dict(titles.get(pg["title"], {}))
            rec.update({"title": pg["title"], "url": ii.get("url"), "thumb": ii.get("thumburl"),
                        "page": ii.get("descriptionurl"), "w": ii.get("width"), "h": ii.get("height"),
                        "artist": re.sub("<[^>]+>", "", em.get("Artist", {}).get("value", ""))[:80],
                        "license": em.get("LicenseShortName", {}).get("value", ""),
                        "date": re.sub("<[^>]+>", "", em.get("DateTimeOriginal", {}).get("value", ""))[:40],
                        "desc": re.sub("<[^>]+>", "", em.get("ImageDescription", {}).get("value", ""))[:200],
                        "coords": coords})
            if cam:
                x, y, d, b = bearing_dist(cam["lat"], cam["lon"])
                rec.update({"x": round(x, 1), "y": round(y, 1), "dist": round(d, 1), "bearing": round(b)})
            info[pg["title"]] = rec
    recs = sorted(info.values(), key=lambda r: r.get("dist", 9999))
    for k, r in enumerate(recs):
        r["idx"] = "c%03d" % k
    (CACHE / "commons2_candidates.json").write_text(json.dumps(recs, indent=1), encoding="utf-8")
    items = []
    for r in recs[:150]:
        if not r.get("thumb"):
            continue
        p = CACHE / "commons2_thumbs" / (r["idx"] + ".jpg")
        if not p.exists():
            rr = get(r["thumb"], delay=1.0)
            if rr is None or rr.status_code != 200:
                print("thumb fail", r["idx"], getattr(rr, "status_code", None))
                continue
            p.write_bytes(rr.content)
        cap = "%s %sm b%s %s" % (r["idx"], r.get("dist", "?"), r.get("bearing", "?"), r["title"][5:60])
        items.append((p, cap))
    for s in range(0, len(items), 36):
        make_sheet(items[s:s + 36], CACHE / "sheets" / ("commons2_%02d.jpg" % (s // 36)))
    summary["commons2"].update({"with_info": len(recs), "thumbs": len(items), "sheets": math.ceil(len(items) / 36)})
    print("commons2 done:", summary["commons2"])


# ------------------------------------------------------------------ e-Archives
def section_earch2(summary):
    base = "https://earchives.lib.purdue.edu"
    api = base + "/digital/bl/dmwebservices/index.php"
    recs = {}
    for term in ("psychology", "psychological", "peirce", "psych building", "third street"):
        q = "dmQuery/pbuildings!puhistphot/CISOSEARCHALL^%s^all^and/title!date!descri!subjec/nosort/200/1/0/0/0/0/json" % term.replace(" ", "+")
        r = get(api, {"q": q}, delay=1.0)
        try:
            js = r.json()
        except Exception:
            print("dmQuery bad json", term, r.status_code, r.text[:200])
            continue
        n = 0
        for rec in js.get("records", []):
            key = (rec.get("collection"), rec.get("pointer"))
            rec["term"] = term
            recs.setdefault(key, rec)
            n += 1
        print("dmQuery %-16s %s records (pager total %s)" % (term, n, js.get("pager", {}).get("total")))
    # title listing of pbuildings (all records), filtered by keyword
    listing = []
    for start in (1, 1025, 2049):
        q = "dmQuery/pbuildings/0/title!date/title/1024/%d/0/0/0/0/json" % start
        r = get(api, {"q": q}, delay=1.0)
        try:
            js = r.json()
        except Exception:
            print("listing bad json", start, r.status_code, r.text[:200])
            break
        listing += js.get("records", [])
        tot = int(js.get("pager", {}).get("total", 0) or 0)
        if start + 1024 > tot:
            break
    (CACHE / "earch2_pbuildings_listing.json").write_text(json.dumps(listing, indent=0), encoding="utf-8")
    kw = re.compile(r"psych|peirce|physics|elliott|third st|bell tower|coulter|class of 1950|lecture hall", re.I)
    hits = [x for x in listing if kw.search(str(x.get("title", "")))]
    print("pbuildings listing:", len(listing), "keyword hits:", len(hits))
    for x in hits:
        key = (x.get("collection"), x.get("pointer"))
        x["term"] = "listing"
        recs.setdefault(key, x)
    out = list(recs.values())
    for k, r in enumerate(out):
        r["idx"] = "p%03d" % k
    (CACHE / "earch2_records.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    items = []
    for r in out[:120]:
        alias = str(r.get("collection", "")).strip("/")
        p = CACHE / "earch2_thumbs" / (r["idx"] + ".jpg")
        if not p.exists():
            rr = get(base + "/utils/getthumbnail/collection/%s/id/%s" % (alias, r.get("pointer")), delay=0.7)
            if rr is None or rr.status_code != 200 or not rr.headers.get("content-type", "").startswith("image"):
                continue
            p.write_bytes(rr.content)
        items.append((p, "%s %s %s %s" % (r["idx"], alias, r.get("pointer"), str(r.get("title", ""))[:60])))
    for s in range(0, len(items), 36):
        make_sheet(items[s:s + 36], CACHE / "sheets" / ("earch2_%02d.jpg" % (s // 36)))
    summary["earch2"] = {"records": len(out), "listing": len(listing), "listing_hits": len(hits), "thumbs": len(items)}
    for r in out:
        print("  ", r["idx"], r.get("collection"), r.get("pointer"), str(r.get("title", ""))[:80], "|", str(r.get("date", ""))[:20], "|", r.get("term"))


# ------------------------------------------------------------------ OSM
def section_osm2(summary):
    lat, lon = CENTER
    q = ("[out:json][timeout:50];(way(around:160,%f,%f)[building];relation(around:160,%f,%f)[building];"
         "node(around:200,%f,%f)[entrance];node(around:200,%f,%f)[door];way(around:120,%f,%f)[highway];);out tags geom;"
         % ((lat, lon) * 5))
    js = None
    for ep in ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter"):
        try:
            time.sleep(2)
            r = S.post(ep, data={"data": q}, timeout=90)
            print("overpass", ep, r.status_code)
            if r.status_code == 200:
                js = r.json()
                summary["osm2_endpoint"] = ep
                break
        except Exception as e:
            print("overpass error", ep, e)
    if js is None:
        summary["osm2"] = "failed"
        return
    (CACHE / "osm2_raw.json").write_text(json.dumps(js), encoding="utf-8")
    out = {"buildings": [], "entrances": [], "highways": []}
    for el in js.get("elements", []):
        t = el.get("tags", {})
        if el["type"] == "node":
            x, y = lonlat_to_local(el["lon"], el["lat"])
            out["entrances"].append({"id": el["id"], "x": round(x, 2), "y": round(y, 2), "tags": t})
        elif "building" in t:
            g = el.get("geometry") or []
            pts = [lonlat_to_local(p["lon"], p["lat"]) for p in g]
            cx = sum(p[0] for p in pts) / max(1, len(pts))
            cy = sum(p[1] for p in pts) / max(1, len(pts))
            out["buildings"].append({"id": el["id"], "type": el["type"], "name": t.get("name"), "tags": t,
                                     "centroid": [round(cx, 1), round(cy, 1)], "n": len(pts),
                                     "poly": [[round(a, 2), round(b, 2)] for a, b in pts]})
        elif "highway" in t:
            g = el.get("geometry") or []
            pts = [lonlat_to_local(p["lon"], p["lat"]) for p in g]
            out["highways"].append({"id": el["id"], "highway": t.get("highway"), "name": t.get("name"),
                                    "pts": [[round(a, 1), round(b, 1)] for a, b in pts]})
    (OUT / "osm2_local.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    summary["osm2"] = {"buildings": len(out["buildings"]), "entrances": len(out["entrances"]), "highways": len(out["highways"])}
    for b in out["buildings"]:
        tt = {k: v for k, v in b["tags"].items() if k in ("name", "building", "building:levels", "height", "roof:shape", "addr:street", "addr:housenumber", "ref", "start_date")}
        print("  B", b["id"], b["centroid"], tt)
    for e in out["entrances"]:
        print("  E", e["id"], e["x"], e["y"], e["tags"])
    for h in out["highways"]:
        print("  H", h["id"], h["highway"], h["name"], h["pts"][:1], h["pts"][-1:])


# ------------------------------------------------------------------ campus page
def section_campus(summary):
    from bs4 import BeautifulSoup
    p = CACHE / "page_campus_db.html"
    html = p.read_text(encoding="utf-8", errors="replace")
    soup = BeautifulSoup(html, "html.parser")
    found = []
    for a in soup.find_all("a"):
        txt = a.get_text(" ", strip=True)
        if re.search(r"psych|peirce", txt + " " + str(a.get("href")), re.I):
            found.append((txt[:80], a.get("href")))
    print("campus page links:", len(found))
    for f in found[:40]:
        print("  ", f)
    for m in list(re.finditer(r"(?i)psycholog", html))[:10]:
        s = html[max(0, m.start() - 200): m.end() + 300]
        print("  CTX:", re.sub(r"\s+", " ", s)[:500])
    summary["campus"] = {"links": found[:40]}
    got = []
    for txt, href in found[:6]:
        if not href:
            continue
        url = href if href.startswith("http") else "https://collections.lib.purdue.edu/campus/" + href.lstrip("/")
        r = get(url, delay=1.0)
        fn = CACHE / ("page_campus_%s.html" % re.sub(r"[^A-Za-z0-9]+", "_", txt)[:40])
        fn.write_text(r.text, encoding="utf-8")
        imgs = re.findall(r'<img[^>]+src="([^"]+)"', r.text)
        got.append({"url": url, "status": r.status_code, "file": str(fn), "imgs": imgs[:20]})
        print("  fetched", url, r.status_code, len(r.text), imgs[:8])
        txt2 = BeautifulSoup(r.text, "html.parser").get_text(" ", strip=True)
        for mm in list(re.finditer(r"(?i)psycholog|peirce", txt2))[:6]:
            print("     TXT:", txt2[max(0, mm.start() - 250): mm.end() + 350])
    summary["campus"]["fetched"] = got


def main():
    secs = sys.argv[1:] or ["commons2", "earch2", "osm2", "campus"]
    sp = OUT / "fetch2_summary.json"
    summary = json.loads(sp.read_text()) if sp.exists() else {}
    summary["retrieved"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    summary["user_agent"] = UA
    summary.setdefault("errors", {})
    for s in secs:
        try:
            globals()["section_" + s](summary)
        except Exception as e:
            print("SECTION FAILED", s, repr(e))
            summary["errors"][s] = repr(e)
        sp.write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
