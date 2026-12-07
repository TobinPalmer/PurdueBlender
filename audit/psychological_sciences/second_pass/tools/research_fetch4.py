"""Fourth targeted reference discovery pass for psychological_sciences (PSYC).

Why: the registration check (lidar_peirce.py + discrepancy_checklist.md) shows that the 2014 Commons
sign photo (PSYC-V2) and the Purdue Events photo (P1) show Peirce Hall, not PSYC, so PSYC's own
elevations still need direct photographs.

Documented public sources only, descriptive User-Agent, polite delays, backoff on HTTP 429:
  earch4    : Purdue e-Archives CONTENTdm (correct host earchives.lib.purdue.edu; fetch3 used a dead
              hyphenated host): IIIF image of pbuildings/2615 (Bell Tower aerial, 2007-10-30)
  localist  : Purdue Events (Localist platform) documented public API v2 /places search: place photos
  wayback   : Internet Archive Wayback Machine CDX API (documented): old Psychological Sciences
              department home pages and old Purdue campus-map pages; images named like the building
  kartaview : KartaView (ex-OpenStreetCam, CC BY-SA 4.0) documented public API: street-level photos
              within 130 m of the PSYC origin (thumbnails only, one contact sheet)
  redirects : resolve the search_web citation redirects to their real URLs (provenance only)
Raw output -> cache folder; compact summary -> audit/.../research/fetch4_summary.json
Usage: python research_fetch4.py [sections...]
"""
import json
import math
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from PIL import Image, ImageDraw, ImageOps

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences\research")
OUT = WC / "audit/psychological_sciences/second_pass/research"
F4 = CACHE / "fetch4"
for d in (CACHE, F4, F4 / "wayback", F4 / "kartaview", F4 / "localist", F4 / "earch4", CACHE / "sheets", OUT):
    d.mkdir(parents=True, exist_ok=True)

UA = ("PurdueBlenderSecondPass/1.0 (non-commercial Purdue campus 3D model research; "
      "reference discovery for one building; python-requests)")
S = requests.Session()
S.headers.update({"User-Agent": UA})
KX = 111412.84 * math.cos(math.radians(40.4274))
KY = 111040.0
ORIGIN = (-106.6966, -48.275)


def ll_to_local(lat, lon):
    return (lon + 86.9137) * KX - ORIGIN[0], (lat - 40.4274) * KY - ORIGIN[1]


def local_to_ll(x, y):
    return 40.4274 + (y + ORIGIN[1]) / KY, -86.9137 + (x + ORIGIN[0]) / KX


def get(url, params=None, timeout=60, delay=1.5, tries=3, stream=False, method="GET", data=None, **kw):
    r = None
    for k in range(tries):
        time.sleep(delay)
        try:
            if method == "POST":
                r = S.post(url, data=data, timeout=timeout, **kw)
            else:
                r = S.get(url, params=params, timeout=timeout, stream=stream, **kw)
        except requests.RequestException as e:
            print("  request error", type(e).__name__, str(e)[:140])
            time.sleep(6 * (k + 1))
            continue
        if r.status_code in (429, 503, 504):
            ra = r.headers.get("Retry-After")
            wait = min(int(ra) if (ra and ra.isdigit()) else 15 * (k + 1), 60)
            print("  HTTP %d, waiting %ds" % (r.status_code, wait))
            time.sleep(wait)
            continue
        return r
    return r


def save_img(url, path, timeout=60):
    r = get(url, timeout=timeout)
    if r is None or r.status_code != 200 or not r.headers.get("content-type", "").startswith("image"):
        return None
    path.write_bytes(r.content)
    try:
        im = Image.open(path)
        return im.size
    except Exception:
        return None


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


# ------------------------------------------------------------------ e-Archives
def section_earch4(summary):
    base = "https://earchives.lib.purdue.edu"
    got = []
    for alias, ptr in (("pbuildings", 2615),):
        info = get("%s/digital/iiif/%s/%d/info.json" % (base, alias, ptr), timeout=40)
        print("info", alias, ptr, info.status_code if info is not None else None)
        meta = get("%s/digital/bl/dmwebservices/index.php?q=dmGetItemInfo/%s/%d/json" % (base, alias, ptr), timeout=40)
        if meta is not None and meta.status_code == 200:
            (F4 / "earch4" / ("%s_%d_meta.json" % (alias, ptr))).write_text(meta.text, encoding="utf-8")
        for url in ("%s/digital/iiif/%s/%d/full/2000,/0/default.jpg" % (base, alias, ptr),
                    "%s/utils/ajaxhelper/?CISOROOT=%s&CISOPTR=%d&action=2&DMSCALE=100&DMWIDTH=2000&DMHEIGHT=2000" % (base, alias, ptr)):
            p = F4 / "earch4" / ("%s_%d.jpg" % (alias, ptr))
            sz = save_img(url, p, timeout=90)
            print("earch4", url[:90], sz)
            if sz:
                got.append({"alias": alias, "ptr": ptr, "url": url, "size": sz, "file": str(p)})
                break
    summary["earch4"] = got


# ------------------------------------------------------------------ Localist (Purdue Events)
def section_localist(summary):
    out = []
    for term in ("Psychological", "PSYC", "Peirce"):
        r = get("https://events.purdue.edu/api/2/places", params={"search": term, "pp": 20}, timeout=40)
        if r is None or r.status_code != 200:
            print("localist", term, r.status_code if r is not None else None)
            continue
        try:
            js = r.json()
        except Exception:
            print("localist non-json", term, r.text[:200])
            continue
        (F4 / "localist" / ("places_%s.json" % term)).write_text(json.dumps(js, indent=1), encoding="utf-8")
        for it in js.get("places", []):
            pl = it.get("place", it)
            rec = {k: pl.get(k) for k in ("id", "name", "urlname", "localist_url", "photo_url", "address",
                                           "location", "geo", "updated_at", "description_text")}
            if rec in out:
                continue
            ph = pl.get("photo_url") or ""
            if ph and "placeholder" not in ph:
                big = re.sub(r"/(big|medium|small|square|huge)/", "/huge/", ph)
                fn = F4 / "localist" / ("place_%s.jpg" % pl.get("id"))
                sz = save_img(big, fn) or save_img(ph, fn)
                rec["photo_saved"] = str(fn) if sz else None
                rec["photo_size"] = sz
            print("localist", term, rec.get("name"), rec.get("localist_url"), rec.get("photo_size"))
            out.append(rec)
    summary["localist"] = out
    items = [(r["photo_saved"], "%s" % r["name"]) for r in out if r.get("photo_saved")]
    if items:
        make_sheet(items, CACHE / "sheets" / "localist_00.jpg", cols=4, tw=380, th=260)


# ------------------------------------------------------------------ Wayback
def cdx(params):
    p = {"output": "json", "limit": "400"}
    p.update(params)
    r = get("https://web.archive.org/cdx/search/cdx", params=p, timeout=90, delay=2.0)
    if r is None or r.status_code != 200:
        print("cdx fail", params.get("url"), r.status_code if r is not None else None)
        return []
    try:
        rows = r.json()
    except Exception:
        return []
    if not rows:
        return []
    hdr = rows[0]
    return [dict(zip(hdr, row)) for row in rows[1:]]


def section_wayback(summary):
    res = {"homepages": [], "image_hits": [], "downloaded": []}
    pages = [("psych.purdue.edu/", "1997", "2013"), ("www.psych.purdue.edu/", "1997", "2013"),
             ("www.purdue.edu/hhs/psy/", "2012", "2025")]
    imgs = {}
    for url, fr, to in pages:
        snaps = cdx({"url": url, "from": fr, "to": to, "filter": "statuscode:200", "collapse": "timestamp:4"})
        print("cdx", url, len(snaps))
        for s in snaps[:16]:
            ts = s["timestamp"]
            page = get("https://web.archive.org/web/%sid_/%s" % (ts, s["original"]), timeout=60, delay=2.0)
            if page is None or page.status_code != 200:
                continue
            html = page.text
            found = re.findall(r"""(?:src|href|background)\s*=\s*["']([^"']+\.(?:jpe?g|png|gif))["']""", html, re.I)
            found += re.findall(r"""url\(\s*['"]?([^'")]+\.(?:jpe?g|png))""", html, re.I)
            res["homepages"].append({"ts": ts, "url": s["original"], "n_img": len(found)})
            for f in found:
                absu = urljoin(s["original"] if s["original"].startswith("http") else "http://" + s["original"], f)
                if re.search(r"(spacer|logo|icon|button|arrow|bullet|nav|blank|pixel|facebook|twitter|social)", absu, re.I):
                    continue
                imgs.setdefault(absu, ts)
    # campus-map style image names containing the building code or name
    for pref in ("www.purdue.edu/campus_map/", "www.purdue.edu/physicalfacilities/", "www.purdue.edu/campus-map/",
                 "www.purdue.edu/space/", "www.purdue.edu/hhs/psy/"):
        rows = cdx({"url": pref, "matchType": "prefix", "filter": ["original:.*([Pp][Ss][Yy][Cc]|[Pp]sycholog|[Pp][Ss][Yy][Cc][Hh]).*",
                                                                   "mimetype:image/.*"], "collapse": "urlkey", "limit": "300"})
        print("cdx prefix", pref, len(rows))
        for s in rows:
            res["image_hits"].append({"ts": s["timestamp"], "url": s["original"], "mime": s.get("mimetype")})
            imgs.setdefault(s["original"], s["timestamp"])
    print("candidate images", len(imgs))
    items = []
    for k, (u, ts) in enumerate(sorted(imgs.items())[:90]):
        fn = F4 / "wayback" / ("w%03d%s" % (k, Path(u.split("?")[0]).suffix.lower() or ".jpg"))
        sz = save_img("https://web.archive.org/web/%sim_/%s" % (ts, u), fn, timeout=60)
        if not sz or sz[0] < 120 or sz[1] < 90:
            continue
        res["downloaded"].append({"idx": "w%03d" % k, "ts": ts, "url": u, "size": sz, "file": str(fn)})
        items.append((fn, "w%03d %s %s" % (k, ts[:8], Path(u).name[:30])))
    for s in range(0, len(items), 36):
        make_sheet(items[s:s + 36], CACHE / "sheets" / ("wayback_%02d.jpg" % (s // 36)))
    (F4 / "wayback" / "wayback_index.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    summary["wayback"] = {"homepages": len(res["homepages"]), "image_hits": len(res["image_hits"]),
                          "downloaded": len(res["downloaded"])}


# ------------------------------------------------------------------ KartaView
def section_kartaview(summary):
    lat, lon = local_to_ll(0.0, 0.0)
    photos = []
    tries = [("GET", "https://api.openstreetcam.org/2.0/photo/",
              {"lat": "%.6f" % lat, "lng": "%.6f" % lon, "radius": "130", "itemsPerPage": "200"}),
             ("POST", "https://api.openstreetcam.org/1.0/list/nearby-photos/",
              {"lat": "%.6f" % lat, "lng": "%.6f" % lon, "radius": "130"})]
    for method, url, prm in tries:
        r = get(url, params=prm if method == "GET" else None, data=prm if method == "POST" else None,
                method=method, timeout=60)
        print("kartaview", method, url, r.status_code if r is not None else None)
        if r is None or r.status_code != 200:
            continue
        try:
            js = r.json()
        except Exception:
            print("  non-json", r.text[:200])
            continue
        (F4 / "kartaview" / ("raw_%s.json" % method)).write_text(json.dumps(js)[:2_000_000], encoding="utf-8")
        cand = js.get("result", {}).get("data") if isinstance(js.get("result"), dict) else None
        cand = cand or js.get("currentPageItems") or js.get("data") or []
        for p in cand:
            try:
                plat, plon = float(p.get("lat")), float(p.get("lng"))
            except Exception:
                continue
            x, y = ll_to_local(plat, plon)
            th = p.get("fileurlTh") or p.get("th_name") or p.get("imageThUrl") or ""
            lg = p.get("fileurlProc") or p.get("fileurlLTh") or p.get("lth_name") or p.get("imageLthUrl") or p.get("fileurl") or ""
            photos.append({"id": p.get("id"), "seq": p.get("sequenceId") or p.get("sequence_id"),
                           "x": round(x, 1), "y": round(y, 1), "heading": p.get("heading"),
                           "date": p.get("shotDate") or p.get("shot_date") or p.get("dateAdded"),
                           "th": th, "large": lg})
        if photos:
            break
    print("kartaview photos", len(photos))
    items = []
    photos.sort(key=lambda q: (q["y"], q["x"]))
    for k, p in enumerate(photos[:72]):
        u = p["th"] or p["large"]
        if not u:
            continue
        if u.startswith("storage"):
            u = "https://" + u
        fn = F4 / "kartaview" / ("k%03d.jpg" % k)
        sz = save_img(u, fn, timeout=40)
        if sz:
            p["file"] = str(fn)
            items.append((fn, "k%03d (%.0f,%.0f) h%s %s" % (k, p["x"], p["y"], str(p["heading"])[:5], str(p["date"])[:10])))
    for s in range(0, len(items), 36):
        make_sheet(items[s:s + 36], CACHE / "sheets" / ("kartaview_%02d.jpg" % (s // 36)))
    (F4 / "kartaview" / "kartaview_index.json").write_text(json.dumps(photos, indent=1), encoding="utf-8")
    summary["kartaview"] = {"photos": len(photos), "thumbs": len(items)}


# ------------------------------------------------------------------ search_web redirects
REDIRECTS = [
    "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGgoTYXB83NyshX5LCIRNxlrlnrEiWbvKso7-k5SCiL-5zKa-9prefg1BhwJ5VoGqG_Z5sFlEwjx7HBu3VLtufngaYcwS0HD102HyhQ5KpiU_tShXVublKQ4wDcWyAujY4-b6JESq70FX4-rL7-CaQkxGT91_QgsL2YyyhdkUODE4ruy1tzMFVq80umwg==",
    "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEGI5mWrBEbQiXUs167PrYilzVadNv-7dcTmU-gux8rJZYhijNIeKIVF9ESvJzBZp6klVT4LpURGBBUUZ32iCzAgDGKlA-ONpVy6vJUXjT94Lrbr2GuZ3aBm44-LEEwN6nrQtoOvxRLBDrpIdLDGyBQnaxPsA==",
    "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFomzgAOXCNpL3DaAoMgXcXvd4_XLa8VyU1wkp6O3jSXb4cR9Q5c1wILCSXAC29ikB2L9U8C1jkfALHLoUNr-AjfdwAteSSIKOdDMm9lyv4AU9AxdbZ8D0z64NRSGtEsgO40bfP_natQ6Luxl1ohNUEVw==",
    "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHCKfy9wBCayinr4Odmbf-vBj7fYOj1ZK_58BjovRHNO_55VDkf5r4zGzIU7SLBKUkkEz7bNRtjh4NWL3g2fo-Z_kA_HaNTHLYilIxFExqIzGHmr3-AY5xQjmonwGaedy4LkZ9Etc4jyzcjS0rFOb8Tzw==",
    "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFTvBfvqwHx4bzEirAQM9hvXGEsF8K9TvvMC6oH7wDyeJnVLxCaPBkcC3X-xy5czNxFAQ6vw7C2X3oc3pSGSzfdD0BORpDjXobCM6_lU0IS-_9yX3gP9IudLXoloQ9M1b03CJ7sg0OOshMrzIrnVadK-vzyCnINuncd7nF-QuVbT7uMHSUJNNC_3jDA_A==",
    "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGGFEgXBE9jSjCLSBJtuOCip87pq_gtBGD1B6I_ExKaOAj9SxyCQYfA5ArQTYKLsaHJgVJb6j6Nz1rxmCttjbfbLj6NTINm4iIX1hzgNOh_SiNlQm5PS-xpbX8VpuiQEnDIOfe8KvMtwPTs7vkjTiIDTVDIeg==",
    "https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEgIEzF_NEHm086Rec1sha4mlwuemWr-ZZBjWi0GnNh9ipZloJyLC0enmFw3jAtKYcjn6JQXNUMsP43AKh7Srco3UM-EsFuHQlqDmLTKJM8aB_DMhSyyeet81lXupSxjrVG9U0tasqHYYX7hADTbmiskH3_dfgAjUPaeE4=",
]


def section_redirects(summary):
    out = []
    for u in REDIRECTS:
        r = get(u, timeout=30, delay=1.0, allow_redirects=False)
        loc = r.headers.get("Location") if r is not None else None
        out.append({"redirect": u[-24:], "status": r.status_code if r is not None else None, "location": loc})
        print("redirect ->", loc)
    summary["redirects"] = out


def main():
    secs = sys.argv[1:] or ["earch4", "localist", "kartaview", "redirects", "wayback"]
    sp = OUT / "fetch4_summary.json"
    summary = json.loads(sp.read_text()) if sp.exists() else {}
    summary["retrieved"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    summary["user_agent"] = UA
    summary.setdefault("errors", {})
    for s in secs:
        t0 = time.time()
        try:
            globals()["section_" + s](summary)
        except Exception as e:
            summary["errors"][s] = repr(e)[:300]
            print("section error", s, repr(e)[:300])
        print("== %s %.0fs" % (s, time.time() - t0))
        sp.write_text(json.dumps(summary, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
