"""Exterior reference discovery for psychological_sciences (PSYC), second pass.

Documented public APIs only, with a descriptive User-Agent and a polite delay:
  - Wikimedia Commons MediaWiki API (geosearch, search, categorymembers, imageinfo)
  - OpenStreetMap Overpass API (buildings, entrance nodes, paths near PSYC)
  - Openverse API (openly licensed images, mostly Flickr), anonymous access
  - Purdue e-Archives (CONTENTdm dmwebservices API and its documented utils thumbnails)
  - Public Purdue web pages (campus building history database, HHS Psychological Sciences)

Raw responses and thumbnails go to the cache folder. A compact summary goes to
audit/psychological_sciences/second_pass/research/fetch_summary.json.
Usage: python research_fetch.py [sections...]   sections: commons osm openverse earchives pages (default all)
"""
import json
import math
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote

import requests
from PIL import Image, ImageDraw, ImageOps

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences\research")
OUT = WC / "audit/psychological_sciences/second_pass/research"
CACHE.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

UA = ("PurdueBlenderSecondPass/1.0 (non-commercial Purdue campus 3D model research; "
      "reference discovery for one building; python-requests)")
S = requests.Session()
S.headers.update({"User-Agent": UA})
CENTER = (40.42697, -86.91496)  # lat, lon of the PSYC local origin area
ORIGIN = (-106.6966, -48.275)
DELAY = 0.6


def lonlat_to_local(lon, lat):
    return (lon + 86.9137) * 84810.604 - ORIGIN[0], (lat - 40.4274) * 111040.0 - ORIGIN[1]


def get(url, params=None, timeout=40, stream=False):
    time.sleep(DELAY)
    r = S.get(url, params=params, timeout=timeout, stream=stream)
    return r


def commons_api(params):
    p = {"format": "json", "formatversion": "2"}
    p.update(params)
    r = get("https://commons.wikimedia.org/w/api.php", p)
    r.raise_for_status()
    return r.json()


def make_sheet(items, out_path, cols=6, tw=260, th=200, cap_h=34):
    """items: list of (image_path, caption). Writes a captioned contact sheet <= 1600 px wide."""
    rows = math.ceil(len(items) / cols)
    W = cols * (tw + 4)
    H = rows * (th + cap_h + 4)
    sheet = Image.new("RGB", (W, H), (30, 30, 30))
    dr = ImageDraw.Draw(sheet)
    for k, (p, cap) in enumerate(items):
        x = (k % cols) * (tw + 4)
        y = (k // cols) * (th + cap_h + 4)
        try:
            im = Image.open(p)
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.thumbnail((tw, th))
            sheet.paste(im, (x + (tw - im.width) // 2, y + (th - im.height) // 2))
        except Exception as e:  # noqa
            dr.text((x + 4, y + 4), "load error", fill=(255, 80, 80))
        lines = [cap[i:i + 42] for i in range(0, min(len(cap), 84), 42)]
        for li, t in enumerate(lines):
            dr.text((x + 2, y + th + 2 + li * 15), t, fill=(240, 240, 120))
    sheet.save(out_path, quality=85)


def bearing_dist(lat, lon):
    x, y = lonlat_to_local(lon, lat)
    d = math.hypot(x, y)
    b = (math.degrees(math.atan2(x, y)) + 360) % 360
    return x, y, d, b


# ---------------------------------------------------------------- Commons
def section_commons(summary):
    titles = {}

    def add(t, why):
        if t.startswith("File:"):
            titles.setdefault(t, set()).add(why)

    # geosearch around PSYC (camera and object coordinates)
    for prim in ("primary", "secondary"):
        try:
            js = commons_api({"action": "query", "list": "geosearch", "gscoord": "%f|%f" % CENTER,
                              "gsradius": "450", "gsnamespace": "6", "gslimit": "500", "gsprimary": prim})
            for g in js.get("query", {}).get("geosearch", []):
                add(g["title"], "geo_%s_%dm" % (prim, int(g.get("dist", 0))))
        except Exception as e:
            print("geosearch error", prim, e)
    n_geo = len(titles)
    # text searches
    queries = ["Psychological Sciences Purdue", "Purdue psychology building", "Peirce Hall Purdue",
               "Elliott Hall of Music", "Purdue Bell Tower", "Stanley Coulter Hall",
               "Class of 1950 Lecture Hall", "Third Street Purdue University", "Purdue Memorial Mall",
               "Purdue University West Lafayette campus 1980"]
    for q in queries:
        try:
            js = commons_api({"action": "query", "list": "search", "srsearch": q, "srnamespace": "6", "srlimit": "50"})
            for s in js.get("query", {}).get("search", []):
                add(s["title"], "search:" + q)
        except Exception as e:
            print("search error", q, e)
    # categories
    cats = set()
    for q in ["Purdue Psychological", "Elliott Hall of Music", "Purdue Bell Tower", "Peirce Hall Purdue",
              "Stanley Coulter Hall", "Class of 1950 Lecture Hall", "Purdue Memorial Mall"]:
        try:
            js = commons_api({"action": "query", "list": "search", "srsearch": q, "srnamespace": "14", "srlimit": "10"})
            for s in js.get("query", {}).get("search", []):
                t = s["title"]
                if re.search(r"Psycholog|Elliott|Bell Tower|Peirce|Coulter|1950|Memorial Mall", t, re.I) and re.search(r"Purdue|Elliott", t, re.I):
                    cats.add(t)
        except Exception as e:
            print("cat search error", q, e)
    for c in sorted(cats):
        try:
            js = commons_api({"action": "query", "list": "categorymembers", "cmtitle": c, "cmtype": "file", "cmlimit": "200"})
            for m in js.get("query", {}).get("categorymembers", []):
                add(m["title"], "cat:" + c)
        except Exception as e:
            print("catmembers error", c, e)
    print("commons: %d titles (%d from geosearch), categories: %s" % (len(titles), n_geo, sorted(cats)))

    # imageinfo in batches of 50
    info = {}
    tl = sorted(titles)
    for i in range(0, len(tl), 50):
        batch = tl[i:i + 50]
        try:
            js = commons_api({"action": "query", "titles": "|".join(batch), "prop": "imageinfo|coordinates",
                              "iiprop": "url|size|extmetadata|metadata|timestamp|user", "iiurlwidth": "330",
                              "iiextmetadatafilter": "DateTimeOriginal|Artist|LicenseShortName|ImageDescription|ObjectName",
                              "coprop": "type|dim", "coprimary": "all", "colimit": "500"})
        except Exception as e:
            print("imageinfo error", e)
            continue
        for pg in js.get("query", {}).get("pages", []):
            t = pg.get("title")
            ii = (pg.get("imageinfo") or [{}])[0]
            em = ii.get("extmetadata", {}) or {}
            md = {m.get("name"): m.get("value") for m in (ii.get("metadata") or []) if isinstance(m, dict)}
            coords = pg.get("coordinates") or []
            cam = next((c for c in coords if c.get("primary")), coords[0] if coords else None)
            rec = {"title": t, "why": sorted(titles.get(t, [])), "url": ii.get("url"), "thumb": ii.get("thumburl"),
                   "w": ii.get("width"), "h": ii.get("height"), "user": ii.get("user"), "uploaded": ii.get("timestamp"),
                   "date": re.sub("<[^>]+>", "", str(em.get("DateTimeOriginal", {}).get("value", "")))[:40],
                   "artist": re.sub("<[^>]+>", "", str(em.get("Artist", {}).get("value", "")))[:80],
                   "license": em.get("LicenseShortName", {}).get("value"),
                   "desc": re.sub("<[^>]+>", "", str(em.get("ImageDescription", {}).get("value", "")))[:300],
                   "gps_dir": md.get("GPSImgDirection"), "page": "https://commons.wikimedia.org/wiki/" + quote(t.replace(" ", "_"))}
            if cam:
                x, y, d, b = bearing_dist(cam["lat"], cam["lon"])
                rec.update({"lat": cam["lat"], "lon": cam["lon"], "local_xy": [round(x, 1), round(y, 1)],
                            "dist_m": round(d, 1), "bearing_from_psyc": round(b), "coord_primary": bool(cam.get("primary"))})
            info[t] = rec
    (CACHE / "commons_candidates.json").write_text(json.dumps(info, indent=1), encoding="utf-8")

    # prioritise: near (<=260 m) or keyword hits
    kw = re.compile(r"Psycholog|Peirce|Elliott|Third|Bell Tower|Coulter|1950|Mall|PSYC", re.I)

    def score(r):
        s = 0
        if r.get("dist_m") is not None:
            s += max(0, 300 - r["dist_m"])
        if kw.search(r["title"] + " " + r.get("desc", "")):
            s += 200
        if re.search(r"Psycholog|PSYC", r["title"] + " " + r.get("desc", ""), re.I):
            s += 1000
        return s

    cand = [r for r in info.values() if r.get("thumb") and (score(r) > 0)]
    cand.sort(key=lambda r: -score(r))
    cand = cand[:180]
    tdir = CACHE / "commons_thumbs"
    tdir.mkdir(exist_ok=True)
    items = []
    for k, r in enumerate(cand):
        fn = tdir / ("c%03d.jpg" % k)
        r["idx"] = "c%03d" % k
        if not fn.exists():
            try:
                rr = get(r["thumb"], timeout=40)
                if rr.status_code == 200:
                    fn.write_bytes(rr.content)
                else:
                    print("thumb", rr.status_code, r["title"][:60])
                    continue
            except Exception as e:
                print("thumb error", e)
                continue
        cap = "%s %s %s" % (r["idx"], ("%dm b%d" % (r["dist_m"], r["bearing_from_psyc"])) if r.get("dist_m") is not None else "nogeo",
                            r["title"][5:60])
        items.append((fn, cap))
    sdir = CACHE / "sheets"
    sdir.mkdir(exist_ok=True)
    for s in range(0, len(items), 30):
        make_sheet(items[s:s + 30], sdir / ("commons_%02d.jpg" % (s // 30)))
    (CACHE / "commons_selected.json").write_text(json.dumps(cand, indent=1), encoding="utf-8")
    summary["commons"] = {"titles": len(titles), "geosearch_titles": n_geo, "categories": sorted(cats),
                          "selected": len(cand), "sheets": math.ceil(len(items) / 30)}
    print("commons sheets:", math.ceil(len(items) / 30), "selected", len(cand))
    for r in cand[:40]:
        print(" ", r["idx"], r.get("dist_m"), r.get("bearing_from_psyc"), r.get("date", "")[:10], r["title"][5:90])


# ---------------------------------------------------------------- OSM
def section_osm(summary):
    lat, lon = CENTER
    q = """[out:json][timeout:90];
(
  way(around:160,%f,%f)["building"];
  relation(around:160,%f,%f)["building"];
  node(around:160,%f,%f)["entrance"];
  node(around:160,%f,%f)["door"];
  way(around:120,%f,%f)["highway"];
  way(around:120,%f,%f)["building:part"];
  node(around:200,%f,%f)["tourism"];
  node(around:200,%f,%f)["amenity"];
);
out body geom;""" % ((lat, lon) * 8)
    time.sleep(DELAY)
    r = S.post("https://overpass-api.de/api/interpreter", data={"data": q}, timeout=120)
    r.raise_for_status()
    js = r.json()
    (CACHE / "osm_overpass.json").write_text(json.dumps(js), encoding="utf-8")
    out = {"buildings": [], "entrances": [], "highways": [], "parts": [], "pois": []}
    for el in js.get("elements", []):
        tags = el.get("tags", {})
        if el["type"] == "node":
            x, y = lonlat_to_local(el["lon"], el["lat"])
            rec = {"id": el["id"], "xy": [round(x, 2), round(y, 2)], "tags": tags}
            if "entrance" in tags or "door" in tags:
                out["entrances"].append(rec)
            else:
                if math.hypot(x, y) < 140:
                    out["pois"].append(rec)
        else:
            geom = el.get("geometry") or []
            if not geom and el["type"] == "relation":
                for m in el.get("members", []):
                    if m.get("role") == "outer" and m.get("geometry"):
                        geom = m["geometry"]
                        break
            pts = [lonlat_to_local(g["lon"], g["lat"]) for g in geom if g]
            if not pts:
                continue
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            rec = {"type": el["type"], "id": el["id"], "tags": tags,
                   "bbox": [round(min(xs), 1), round(max(xs), 1), round(min(ys), 1), round(max(ys), 1)]}
            if "building" in tags:
                rec["ring"] = [[round(a, 2), round(b, 2)] for a, b in pts]
                out["buildings"].append(rec)
            elif "building:part" in tags:
                rec["ring"] = [[round(a, 2), round(b, 2)] for a, b in pts]
                out["parts"].append(rec)
            elif "highway" in tags:
                rec["line"] = [[round(a, 1), round(b, 1)] for a, b in pts]
                out["highways"].append(rec)
    (OUT / "osm_context.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    summary["osm"] = {k: len(v) for k, v in out.items()}
    print("OSM:", summary["osm"])
    for b in out["buildings"]:
        t = b["tags"]
        print("  bldg", b["id"], t.get("name"), "levels", t.get("building:levels"), "h", t.get("height"),
              "roof", t.get("roof:shape"), "bbox", b["bbox"])
    for p in out["parts"]:
        print("  part", p["id"], p["tags"], p["bbox"])
    for e in out["entrances"]:
        print("  entrance", e["id"], e["xy"], e["tags"])
    for h in out["highways"]:
        t = h["tags"]
        print("  way", h["id"], t.get("highway"), t.get("name"), t.get("footway", ""), h["bbox"])


# ---------------------------------------------------------------- Openverse
def section_openverse(summary):
    res = {}
    for q in ["purdue psychological sciences", "purdue psychology building", "purdue peirce hall",
              "purdue elliott hall of music", "purdue bell tower", "purdue stanley coulter",
              "purdue class of 1950 lecture hall", "purdue third street"]:
        try:
            r = get("https://api.openverse.org/v1/images/", {"q": q, "page_size": "20"}, timeout=40)
            if r.status_code != 200:
                print("openverse", q, r.status_code, r.text[:120])
                continue
            for it in r.json().get("results", []):
                res.setdefault(it["id"], {"id": it["id"], "title": it.get("title"), "creator": it.get("creator"),
                                          "license": "%s %s" % (it.get("license"), it.get("license_version")),
                                          "provider": it.get("provider"), "source": it.get("source"),
                                          "landing": it.get("foreign_landing_url"), "url": it.get("url"),
                                          "thumb": it.get("thumbnail"), "w": it.get("width"), "h": it.get("height"),
                                          "tags": [t.get("name") for t in (it.get("tags") or [])][:12], "q": []})["q"].append(q)
        except Exception as e:
            print("openverse error", q, e)
    (CACHE / "openverse_results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    tdir = CACHE / "openverse_thumbs"
    tdir.mkdir(exist_ok=True)
    items = []
    for k, it in enumerate(res.values()):
        it["idx"] = "o%03d" % k
        fn = tdir / (it["idx"] + ".jpg")
        if not fn.exists() and it.get("thumb"):
            try:
                rr = get(it["thumb"], timeout=40)
                if rr.status_code == 200:
                    fn.write_bytes(rr.content)
            except Exception as e:
                print("ov thumb error", e)
        if fn.exists():
            items.append((fn, "%s %s" % (it["idx"], (it.get("title") or "")[:70])))
    (CACHE / "openverse_results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    sdir = CACHE / "sheets"
    sdir.mkdir(exist_ok=True)
    for s in range(0, len(items), 30):
        make_sheet(items[s:s + 30], sdir / ("openverse_%02d.jpg" % (s // 30)))
    summary["openverse"] = {"results": len(res), "sheets": math.ceil(len(items) / 30)}
    print("openverse:", len(res), "results;", math.ceil(len(items) / 30), "sheets")
    for it in list(res.values())[:60]:
        print(" ", it["idx"], it.get("provider"), (it.get("title") or "")[:70], "|", it.get("creator"), "|", it.get("landing"))


# ---------------------------------------------------------------- e-Archives (CONTENTdm)
def section_earchives(summary):
    base = "https://earchives.lib.purdue.edu"
    out = {"records": []}
    try:
        r = get(base + "/digital/bl/dmwebservices/index.php", {"q": "dmGetCollectionList/json"})
        print("e-archives collection list:", r.status_code, r.headers.get("content-type"))
        cols = r.json() if r.status_code == 200 else []
        out["collections"] = [[c.get("alias"), c.get("name")] for c in cols] if isinstance(cols, list) else cols
        print("  collections:", [c.get("alias") + ":" + str(c.get("name"))[:30] for c in cols][:60] if isinstance(cols, list) else str(cols)[:300])
    except Exception as e:
        print("e-archives list error", e)
    for term in ["psychology building", "psychological sciences building", "Peirce Hall", "psychology"]:
        try:
            q = "dmQuery/all/CISOSEARCHALL^%s^all^and/title!date!descri!subjec/nosort/100/1/0/0/0/0/json" % term.replace(" ", "+")
            r = get(base + "/digital/bl/dmwebservices/index.php", {"q": q})
            if r.status_code != 200:
                print("dmQuery", term, r.status_code, r.text[:160])
                continue
            js = r.json()
            recs = js.get("records", [])
            print("dmQuery '%s': %s records (pager %s)" % (term, len(recs), js.get("pager", {}).get("total")))
            for rec in recs:
                rec["term"] = term
                out["records"].append(rec)
        except Exception as e:
            print("dmQuery error", term, e)
    seen = set()
    uniq = []
    for rec in out["records"]:
        key = (rec.get("collection"), rec.get("pointer"))
        if key in seen:
            continue
        seen.add(key)
        uniq.append(rec)
    kw = re.compile(r"psycholog|peirce", re.I)
    uniq = [u for u in uniq if kw.search(json.dumps(u))]
    tdir = CACHE / "earchives_thumbs"
    tdir.mkdir(exist_ok=True)
    items = []
    for k, rec in enumerate(uniq[:60]):
        alias = str(rec.get("collection", "")).strip("/")
        ptr = rec.get("pointer")
        rec["idx"] = "e%03d" % k
        fn = tdir / (rec["idx"] + ".jpg")
        if not fn.exists():
            try:
                rr = get(base + "/utils/getthumbnail/collection/%s/id/%s" % (alias, ptr), timeout=40)
                if rr.status_code == 200 and rr.headers.get("content-type", "").startswith("image"):
                    fn.write_bytes(rr.content)
            except Exception as e:
                print("e thumb error", e)
        if fn.exists():
            items.append((fn, "%s %s %s" % (rec["idx"], rec.get("date", ""), str(rec.get("title", ""))[:60])))
    (CACHE / "earchives_records.json").write_text(json.dumps({"collections": out.get("collections"), "records": uniq}, indent=1), encoding="utf-8")
    sdir = CACHE / "sheets"
    sdir.mkdir(exist_ok=True)
    for s in range(0, len(items), 30):
        make_sheet(items[s:s + 30], sdir / ("earchives_%02d.jpg" % (s // 30)))
    summary["earchives"] = {"records": len(uniq), "thumbs": len(items)}
    for rec in uniq[:50]:
        print(" ", rec.get("idx"), rec.get("collection"), rec.get("pointer"), rec.get("date"), str(rec.get("title"))[:80], "|", str(rec.get("descri", ""))[:120])


# ---------------------------------------------------------------- public pages
def section_pages(summary):
    pages = {"campus_db": "http://collections.lib.purdue.edu/campus/",
             "hhs_psy": "https://www.purdue.edu/hhs/psy/",
             "hhs_psy_about": "https://www.purdue.edu/hhs/psy/about/"}
    res = {}
    for k, u in pages.items():
        try:
            r = get(u, timeout=40)
            (CACHE / ("page_%s.html" % k)).write_bytes(r.content)
            txt = r.text
            imgs = re.findall(r"<img[^>]+>", txt, re.I)
            hits = [i for i in imgs if re.search(r"psyc|building|exterior|peirce|hall", i, re.I)]
            links = sorted(set(re.findall(r'href="([^"]*(?:psyc|PSYC|Psych|psych)[^"]*)"', txt)))
            res[k] = {"status": r.status_code, "final_url": r.url, "n_img": len(imgs), "img_hits": hits[:15], "psy_links": links[:40]}
            print("page", k, r.status_code, r.url, "imgs", len(imgs))
            for h in hits[:15]:
                print("   img", h[:220])
            for l in links[:40]:
                print("   link", l[:200])
        except Exception as e:
            print("page error", k, e)
    (CACHE / "pages_summary.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    summary["pages"] = {k: v.get("status") for k, v in res.items()}


def main():
    secs = sys.argv[1:] or ["osm", "commons", "openverse", "earchives", "pages"]
    sp = OUT / "fetch_summary.json"
    summary = json.loads(sp.read_text(encoding="utf-8")) if sp.exists() else {}
    summary["retrieved"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    summary["user_agent"] = UA
    for s in secs:
        print("=" * 20, s)
        try:
            globals()["section_" + s](summary)
        except Exception as e:
            print("SECTION FAILED", s, repr(e)[:300])
            summary.setdefault("errors", {})[s] = repr(e)[:300]
        sp.write_text(json.dumps(summary, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
