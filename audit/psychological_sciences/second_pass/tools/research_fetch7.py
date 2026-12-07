"""research_fetch7.py - PSYC second pass: SLA building pages + Purdue image hunts (Wayback only).

Lead (fetch6): the 1997/1998 psych.purdue.edu homepages link "About this building" to
http://www.sla.purdue.edu/buildings/psych/ and "Other buildings" to http://www.sla.purdue.edu/buildings/.

Sections (default: all, in this order):
  compact6 : rewrite research/fetch6_summary.json compactly (drop the embedded CDX listings;
             mark c001-c040 as personal/event photos that are not used and not committed)
  sla      : Wayback CDX of www.sla.purdue.edu/buildings/ ; fetch every distinct capture of the
             psych building page(s) and of the /buildings/ index, download their images
  cdxscan  : narrow keyword scan of fetch6's cached psych.purdue.edu CDX listings
  hunt     : regex-filtered Wayback CDX queries under Purdue prefixes (campus maps, physical
             facilities, news service, HHS/CLA/SLA department sites); download candidate images
  colls    : parse the cached collections.lib.purdue.edu HTML (fetch5) for og:image/static images
  sources  : committed source JPEGs for the department Wayback photos w004/w031/w001/w022 + provenance
  sheets   : grid contact sheets of every new image (cache only)

Only documented public endpoints (Wayback CDX API + id_/im_ replay; a page's own og:image),
descriptive User-Agent, >= 1.2 s between requests.
Writes: <cache>/research/fetch7/*, <cache>/research/sheets/fetch7_*.jpg,
        audit/psychological_sciences/second_pass/research/fetch7_summary.json, fetch7_cdx_hits.txt,
        audit/psychological_sciences/second_pass/sources/wayback_*.jpg + wayback_provenance.json
"""
import hashlib
import io
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[4]
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences")
R = CACHE / "research"
OUT = R / "fetch7"
SHEETS = R / "sheets"
WB4 = R / "fetch4" / "wayback"
F6 = R / "fetch6"
F5C = R / "fetch5" / "colls"
AUD = REPO / "audit" / "psychological_sciences" / "second_pass"
RES = AUD / "research"
SRC = AUD / "sources"
SUMMARY = RES / "fetch7_summary.json"
for d in (OUT, SHEETS, RES, SRC):
    d.mkdir(parents=True, exist_ok=True)

UA = ("PurdueBlenderSecondPass/1.0 (non-commercial Purdue campus 3D model research; "
      "reference discovery for one building; python-requests)")
S = requests.Session()
S.headers["User-Agent"] = UA
LAST = [0.0]
T0 = time.time()
DEADLINE = T0 + 1500  # hard cap on downloads (s)
summary = {"retrieved": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "user_agent": UA, "errors": {}}
sections = sys.argv[1:] or ["compact6", "sla", "cdxscan", "hunt", "colls", "sources", "sheets"]
LOGF = OUT / "log.txt"
LOGF.write_text("", encoding="utf-8")


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    with LOGF.open("a", encoding="utf-8") as f:
        f.write(s + "\n")


def get(url, timeout=40, tries=3, params=None):
    r = None
    for k in range(tries):
        dt = time.time() - LAST[0]
        if dt < 1.2:
            time.sleep(1.2 - dt)
        LAST[0] = time.time()
        try:
            r = S.get(url, params=params, timeout=timeout, allow_redirects=True)
            if r.status_code in (429, 503, 504):
                time.sleep(8 * (k + 1))
                continue
            return r
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(5 * (k + 1))
    return r


CDXB = "http://web.archive.org/cdx/search/cdx"
FL = "timestamp,original,mimetype,statuscode,digest,length"


def cdx(url, match="prefix", filters=(), collapse="urlkey", limit=2000, timeout=150):
    params = [("url", url), ("matchType", match), ("output", "json"), ("fl", FL), ("limit", str(limit))]
    if collapse:
        params.append(("collapse", collapse))
    for f in filters:
        params.append(("filter", f))
    try:
        r = get(CDXB, timeout=timeout, params=params, tries=2)
    except Exception as e:
        return [], "exc " + repr(e)[:120]
    if r is None:
        return [], "none"
    if r.status_code != 200:
        return [], r.status_code
    t = r.text.strip()
    if not t:
        return [], 200
    try:
        rows = json.loads(t)
    except Exception:
        return [], "badjson"
    if rows and rows[0] and rows[0][0] == "timestamp":
        rows = rows[1:]
    return [dict(zip(FL.split(","), x)) for x in rows], 200


IMGS = []
SHA = {}


def fetch_img(ts, orig, prefix, minw=100, minh=70, note="", direct=False):
    if time.time() > DEADLINE:
        return {"url": orig, "ts": ts, "skipped": "deadline"}
    try:
        u = orig if direct else f"http://web.archive.org/web/{ts}im_/{orig}"
        r = get(u, timeout=60, tries=2)
        if r is None or r.status_code != 200:
            return {"url": orig, "ts": ts, "status": getattr(r, "status_code", None)}
        head = r.content[:16].lower()
        if head.startswith(b"<!doc") or head.startswith(b"<html") or not r.content:
            return {"url": orig, "ts": ts, "skipped": "not image"}
        h1 = hashlib.sha1(r.content).hexdigest()[:12]
        if h1 in SHA:
            return {"url": orig, "ts": ts, "dup_of": SHA[h1]}
        im0 = Image.open(io.BytesIO(r.content))
        w, h = im0.size
        if w < minw or h < minh:
            return {"url": orig, "ts": ts, "size": [w, h], "skipped": "small"}
        n = sum(1 for x in IMGS if x["idx"].startswith(prefix)) + 1
        ext = (im0.format or "img").lower().replace("jpeg", "jpg")
        fn = OUT / f"{prefix}{n:03d}.{ext}"
        fn.write_bytes(r.content)
        rec = {"idx": f"{prefix}{n:03d}", "ts": ts, "url": orig, "size": [w, h], "file": str(fn),
               "note": note[:200], "sha1_12": h1}
        SHA[h1] = rec["idx"]
        IMGS.append(rec)
        log("  img", rec["idx"], ts, orig[:110], w, h)
        return rec
    except Exception as e:
        return {"url": orig, "ts": ts, "error": repr(e)[:160]}


def fetch_page(ts, orig, name, img_prefix, img_filter=None, minw=100, minh=70, max_imgs=40, note="",
               text_len=2500):
    rec = {"ts": ts, "url": orig}
    try:
        r = get(f"http://web.archive.org/web/{ts}id_/{orig}", timeout=60)
        rec["status"] = r.status_code
        rec["final"] = r.url
        if r.status_code != 200:
            return rec
        html = r.text
        (OUT / f"{name}.html").write_text(html, encoding="utf-8", errors="replace")
        soup = BeautifulSoup(html, "html.parser")
        txt = re.sub(r"\n\s*\n+", "\n", soup.get_text("\n"))
        (OUT / f"{name}.txt").write_text(txt, encoding="utf-8", errors="replace")
        rec["title"] = (soup.title.get_text(strip=True) if soup.title else "")[:200]
        rec["text_head"] = txt[:text_len]
        rec["text_file"] = str(OUT / f"{name}.txt")
        links = []
        for tag in soup.find_all(["a", "area"]):
            href = tag.get("href")
            if href:
                links.append([urljoin(orig, href), (tag.get_text(" ", strip=True) or tag.get("alt") or "")[:60]])
        rec["links"] = links[:80]
        imgs = []
        for im in soup.find_all("img"):
            src = im.get("src")
            if not src:
                continue
            iu = urljoin(orig, src)
            if img_filter and not img_filter(iu):
                continue
            if len(imgs) >= max_imgs:
                break
            imgs.append(fetch_img(ts, iu, img_prefix, minw, minh,
                                  note=f"{note}; img on {orig} alt={str(im.get('alt', ''))[:60]}"))
        rec["images"] = imgs
        log(" page", ts, orig[:110], r.status_code, rec["title"][:60], "imgs", len(imgs))
    except Exception as e:
        rec["error"] = repr(e)[:300]
    return rec


def norm(u):
    return re.sub(r"^https?://(www\.)?", "", u).replace(":80/", "/").lower()


# ------------------------------------------------------------------ compact6
if "compact6" in sections:
    p6 = RES / "fetch6_summary.json"
    try:
        d = json.loads(p6.read_text(encoding="utf-8"))
        before = p6.stat().st_size
        c = d.get("cdx", {})
        if isinstance(c.get("images"), list):
            c["images_matched_count"] = len(c["images"])
            c.pop("images")
        if isinstance(c.get("html"), list):
            c["html_matched_count"] = len(c["html"])
            c["html_matched_first30"] = c["html"][:30]
            c.pop("html")
        for dl in c.get("downloaded", []):
            dl["assessment"] = "personal/event photo, not a building view: not used, not committed"
            dl.pop("file", None)
        for hp in c.get("html_pages", []):
            if "text_head" in hp:
                hp["text_head"] = hp["text_head"][:300]
            if isinstance(hp.get("imgs"), list):
                hp["imgs"] = hp["imgs"][:8]
        d["cdx"] = c
        links = d.get("links", [])
        d["links_total"] = len(links)
        d["links"] = [l for l in links if l.get("key") or "img" in l]
        for pg in d.get("pages", []):
            if "text_head" in pg:
                pg["text_head"] = pg["text_head"][:600]
        d["compacted_by"] = ("research_fetch7.py compact6: full CDX listings stay in the cache "
                             "(research/fetch6/cdx_images.json, cdx_html.json); key finding: the 1997/1998 "
                             "homepages link 'About this building' -> http://www.sla.purdue.edu/buildings/psych/")
        p6.write_text(json.dumps(d, indent=1), encoding="utf-8")
        summary["compact6"] = {"bytes_before": before, "bytes_after": p6.stat().st_size}
        log("compact6", before, "->", p6.stat().st_size)
    except Exception as e:
        summary["errors"]["compact6"] = repr(e)[:300]
        log("compact6 ERROR", e)

# ------------------------------------------------------------------ sla
if "sla" in sections:
    sla = {}
    rows = []
    for u in ("www.sla.purdue.edu/buildings/", "sla.purdue.edu/buildings/"):
        rr, st = cdx(u, "prefix", filters=("statuscode:200",), collapse="digest", limit=3000)
        sla[f"cdx_status {u}"] = [st, len(rr)]
        rows += rr
        log("sla cdx", u, st, len(rr))
    seen = set()
    uniq = []
    for x in rows:
        k = (norm(x["original"]), x["digest"])
        if k in seen:
            continue
        seen.add(k)
        x["norm"] = k[0]
        uniq.append(x)
    (OUT / "sla_cdx.json").write_text(json.dumps(uniq), encoding="utf-8")
    sla["n_rows"] = len(uniq)
    sla["distinct_urls"] = sorted(set(x["norm"] for x in uniq))[:300]
    html_rows = [x for x in uniq if "html" in x["mimetype"]]
    img_rows = [x for x in uniq if x["mimetype"].startswith("image")]
    is_psy = lambda s: re.search(r"psy", s, re.I) is not None
    idx_rows = [x for x in html_rows if re.search(r"/buildings/?(index\.html?)?$", x["norm"])]
    psy_rows = [x for x in html_rows if is_psy(x["norm"])]
    pages = []
    for i, x in enumerate(sorted(psy_rows, key=lambda x: x["timestamp"])[:20]):
        pages.append(fetch_page(x["timestamp"], x["original"], f"sla_psy_{i:02d}_{x['timestamp']}", "s7_",
                                note="SLA psych building page"))
    if not psy_rows:
        for i, (ts, u) in enumerate((("1998", "http://www.sla.purdue.edu/buildings/psych/"),
                                     ("1998", "http://www.sla.purdue.edu/buildings/psych/index.html"),
                                     ("2000", "http://www.sla.purdue.edu/buildings/psych/"))):
            pages.append(fetch_page(ts, u, f"sla_psy_direct_{i}", "s7_", note="SLA psych building page (direct replay)"))
    for i, x in enumerate(sorted(idx_rows, key=lambda x: x["timestamp"])[:6]):
        pages.append(fetch_page(x["timestamp"], x["original"], f"sla_index_{i:02d}_{x['timestamp']}", "s7_",
                                img_filter=is_psy, note="SLA buildings index"))
    if not idx_rows:
        pages.append(fetch_page("1998", "http://www.sla.purdue.edu/buildings/", "sla_index_direct", "s7_",
                                img_filter=is_psy, note="SLA buildings index (direct replay)"))
    sla["pages"] = pages
    sla["img_rows_total"] = len(img_rows)
    loose = []
    for x in [x for x in img_rows if is_psy(x["norm"])][:30]:
        loose.append(fetch_img(x["timestamp"], x["original"], "s7_", note="SLA /buildings/ image capture"))
    sla["loose_images"] = loose
    summary["sla"] = sla

# ------------------------------------------------------------------ cdxscan
if "cdxscan" in sections:
    pat = re.compile(r"build|bldg|psyc(?!h)|psb[^a-z]|exterior|peirce|campus|outside|front|facad", re.I)
    bad = re.compile(r"~|people|faculty|staff|student|grad|personal|button|icon|logo|nav|arrow|bullet|spacer|"
                     r"line\.|bg|back", re.I)
    hits = {}
    lines = []
    for key in ("images", "html"):
        p = F6 / f"cdx_{key}.json"
        try:
            rows = json.loads(p.read_text(encoding="utf-8"))
        except Exception as e:
            summary["errors"][f"cdxscan_{key}"] = repr(e)[:200]
            continue
        hh = [r for r in rows if pat.search(urlparse(r[1]).path) and not bad.search(urlparse(r[1]).path)]
        hits[key] = hh
        lines.append(f"## {key}: {len(rows)} rows, {len(hh)} keyword hits (timestamp, original, mimetype, length)")
        lines += ["\t".join(map(str, r)) for r in hh[:300]]
    (RES / "fetch7_cdx_hits.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    def lnint(x):
        try:
            return int(x)
        except Exception:
            return 0
    dl = []
    for r in sorted(hits.get("images", []), key=lambda r: -lnint(r[3]))[:25]:
        dl.append(fetch_img(r[0], r[1], "k7_", 150, 100, note="psych.purdue.edu CDX keyword hit"))
    summary["cdxscan"] = {"n_img_hits": len(hits.get("images", [])), "n_html_hits": len(hits.get("html", [])),
                          "downloads": dl}
    log("cdxscan", summary["cdxscan"]["n_img_hits"], summary["cdxscan"]["n_html_hits"])

# ------------------------------------------------------------------ hunt
if "hunt" in sections:
    HUNT = [
        ("campus_map", "www.purdue.edu/campus_map/", "prefix", ["original:(?i).*psyc.*"]),
        ("campusmap", "www.purdue.edu/campusmap/", "prefix", ["original:(?i).*psyc.*"]),
        ("campus-map", "www.purdue.edu/campus-map/", "prefix", ["original:(?i).*psyc.*"]),
        ("maps", "maps.purdue.edu", "domain", ["original:(?i).*psyc.*"]),
        ("physfac", "www.purdue.edu/physicalfacilities/", "prefix", ["original:(?i).*psyc.*"]),
        ("hhs_psy_img", "www.purdue.edu/hhs/psy/", "prefix",
         ["mimetype:image/.*", "original:(?i).*(build|bldg|psyc[^h]|exterior|campus|header|banner|hero|slide).*"]),
        ("uns_img", "www.purdue.edu/uns/", "prefix",
         ["mimetype:image/.*", "original:(?i).*(psyc[^h]|psych.*(build|bldg|hall)).*"]),
        ("newsroom_img", "www.purdue.edu/newsroom/", "prefix",
         ["mimetype:image/.*", "original:(?i).*(psyc[^h]|psych.*(build|bldg)|psychological.?sciences.?b).*"]),
        ("sla_img", "www.sla.purdue.edu", "domain", ["mimetype:image/.*", "original:(?i).*psy.*"]),
        ("cla_img", "www.cla.purdue.edu", "domain",
         ["mimetype:image/.*", "original:(?i).*(psyc[^h]|psych.*(build|bldg)).*"]),
    ]
    hunt = {}
    budget = [120]
    for name, url, match, filt in HUNT:
        rows, st = cdx(url, match, filters=["statuscode:200"] + filt, collapse="urlkey", limit=1500, timeout=170)
        rec = {"url": url, "status": st, "n": len(rows), "first": [[x["timestamp"], x["original"], x["mimetype"]]
                                                                  for x in rows[:60]]}
        log("hunt", name, st, len(rows))
        imgs = [x for x in rows if x["mimetype"].startswith("image")]
        htmls = [x for x in rows if "html" in x["mimetype"]]

        def lnint(x):
            try:
                return int(x["length"])
            except Exception:
                return 0
        dl = []
        for x in sorted(imgs, key=lambda x: -lnint(x))[:25]:
            if budget[0] <= 0:
                break
            res = fetch_img(x["timestamp"], x["original"], "h7_", 150, 100, note=f"hunt {name}")
            if res.get("idx"):
                budget[0] -= 1
            dl.append(res)
        rec["downloads"] = dl
        pg = []
        pri = sorted(htmls, key=lambda x: (0 if re.search(r"build|bldg|detail|info|psyc", x["original"], re.I) else 1,
                                           x["timestamp"]))[:3]
        for i, x in enumerate(pri):
            p = fetch_page(x["timestamp"], x["original"], f"hunt_{name}_{i}", "h7_", minw=200, minh=130,
                           max_imgs=12, note=f"hunt page {name}", text_len=600)
            p.pop("links", None)
            pg.append(p)
        rec["pages"] = pg
        hunt[name] = rec
    summary["hunt"] = hunt

# ------------------------------------------------------------------ colls
if "colls" in sections:
    out = []
    for p in sorted(F5C.glob("*")) if F5C.exists() else []:
        if p.is_dir():
            continue
        try:
            html = p.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        rec = {"file": p.name, "bytes": len(html)}
        rec["title"] = (re.findall(r"<title>(.*?)</title>", html, re.I | re.S) or [""])[0].strip()[:200]
        rec["og_image"] = re.findall(r"<meta[^>]+(?:property|name)=[\"'](?:og:image|twitter:image)[\"'][^>]+"
                                     r"content=[\"']([^\"']+)", html, re.I)[:5]
        rec["img_urls"] = sorted(set(re.findall(r"(https?://[^\"'\s>]+?\.(?:jpe?g|png|gif|webp))", html, re.I)))[:30]
        rec["script_srcs"] = re.findall(r"<script[^>]+src=[\"']([^\"']+)", html, re.I)[:10]
        dl = []
        for u in rec["og_image"][:2]:
            dl.append(fetch_img("", u, "o7_", 150, 100, note=f"og:image of {p.name}", direct=True))
        rec["downloads"] = dl
        out.append(rec)
    summary["colls"] = out
    log("colls", len(out))

# ------------------------------------------------------------------ sources
if "sources" in sections:
    def find_recs(obj, key):
        found = []
        if isinstance(obj, dict):
            if any(isinstance(v, str) and (v == key or re.search(r"[\\/]" + key + r"\.(jpg|gif|png)$", v))
                   for v in obj.values()):
                found.append(obj)
            for v in obj.values():
                found += find_recs(v, key)
        elif isinstance(obj, list):
            for v in obj:
                found += find_recs(v, key)
        return found
    try:
        f4 = json.loads((RES / "fetch4_summary.json").read_text(encoding="utf-8"))
    except Exception as e:
        f4 = {}
        summary["errors"]["sources_f4"] = repr(e)[:200]
    items = [
        ("w004", "w004.jpg", None, "wayback_2001_psych_dept_building2_w004",
         "Department website photo Building2.jpg (also 2002 as w025): PSYC north face from near the NE corner "
         "looking west (interpretation): F1 red-brown brick with tall narrow slot windows, buff precast band above, "
         "wall lantern, projecting brick pier at left."),
        ("w031", "w031.gif", (6, 48, 224, 202), "wayback_1997_psych_dept_masthead_w031",
         "1997 department homepage masthead photo labelled 'Psychological Sciences Building (PSYC)': winter view "
         "across a lawn; dark lower band (brick F1), long light precast band, darker upper floors, taller mass at upper left."),
        ("w001", "w001.gif", (6, 48, 224, 198), "wayback_1999_psychmap_w001",
         "1999 psychmap.gif photo labelled 'Psychological Sciences Bldg (PSYC)': buff precast face with two "
         "horizontal window rows (wide + narrow panes), red-brick mass rising behind at upper left."),
        ("w022", "w022.gif", (6, 48, 224, 198), "wayback_2000_psychmap_w022",
         "2000 capture of the same psychmap.gif photo as w001."),
    ]
    prov = []
    for key, fn, crop, base, desc in items:
        p = WB4 / fn
        rec = {"key": key, "description": desc, "evidence_status": "department's own photo via Internet Archive "
               "Wayback Machine; low resolution; face identification is an interpretation"}
        try:
            im = Image.open(p).convert("RGB")
            rec["native_size"] = list(im.size)
            o1 = SRC / f"{base}.jpg"
            im.save(o1, quality=92)
            rec["file_native"] = str(o1.relative_to(REPO)).replace("\\", "/")
            src = im.crop(crop) if crop else im
            if crop:
                rec["crop_box_native_px"] = list(crop)
            big = src.resize((src.width * 3, src.height * 3), Image.LANCZOS)
            o2 = SRC / f"{base}_{'crop_' if crop else ''}x3.jpg"
            big.save(o2, quality=90)
            rec["file_x3"] = str(o2.relative_to(REPO)).replace("\\", "/")
        except Exception as e:
            rec["error"] = repr(e)[:200]
        found = find_recs(f4, key)
        if found:
            rec["fetch4_record"] = {k: v for k, v in found[0].items() if not isinstance(v, (list, dict))}
        prov.append(rec)
    (SRC / "wayback_provenance.json").write_text(json.dumps({"retrieved_via": "research_fetch4.py (Wayback CDX + im_ replay)",
                                                            "written_by": "research_fetch7.py sources",
                                                            "items": prov}, indent=1), encoding="utf-8")
    summary["sources"] = [{k: v for k, v in x.items() if k in ("key", "file_native", "file_x3", "error")} for x in prov]
    log("sources", len(prov))

# ------------------------------------------------------------------ sheets


def make_sheets(recs, base):
    tiles = []
    for rec in recs:
        try:
            im = Image.open(rec["file"]).convert("RGB")
        except Exception:
            continue
        s = 300 / im.height
        if im.width * s > 1560:
            s = 1560 / im.width
        s = min(s, 3.0)
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        lab = f"{rec['idx']} {str(rec.get('ts', ''))[:8]} {urlparse(rec['url']).path[-50:]} {rec['size'][0]}x{rec['size'][1]}"
        tiles.append((im, lab))
    paths = []
    rows = []
    row = []
    roww = 0
    for im, lab in tiles:
        if row and roww + im.width + 8 > 1580:
            rows.append(row)
            row = []
            roww = 0
        row.append((im, lab))
        roww += im.width + 8
    if row:
        rows.append(row)

    def flush(sheet):
        H = sum(max(t[0].height for t in r) + 24 for r in sheet) + 8
        canvas = Image.new("RGB", (1580, H), (28, 28, 28))
        d = ImageDraw.Draw(canvas)
        y = 4
        for r in sheet:
            x = 4
            rh = max(t[0].height for t in r)
            for im, lab in r:
                canvas.paste(im, (x, y))
                d.text((x + 2, y + rh + 4), lab[:max(12, im.width // 6)], fill=(255, 235, 120))
                x += im.width + 8
            y += rh + 24
        fp = SHEETS / f"{base}_{len(paths):02d}.jpg"
        canvas.save(fp, quality=86)
        paths.append(str(fp))
    sheet = []
    sh_h = 0
    for r in rows:
        rh = max(t[0].height for t in r) + 24
        if sheet and sh_h + rh > 1800:
            flush(sheet)
            sheet = []
            sh_h = 0
        sheet.append(r)
        sh_h += rh
    if sheet:
        flush(sheet)
    return paths


if "sheets" in sections:
    sh = {}
    for pre, base in (("s7_", "fetch7_sla"), ("k7_", "fetch7_k"), ("h7_", "fetch7_h"), ("o7_", "fetch7_o")):
        recs = [x for x in IMGS if x["idx"].startswith(pre)]
        if recs:
            sh[base] = make_sheets(recs, base)
    summary["sheets"] = sh

summary["images"] = IMGS
summary["elapsed_s"] = round(time.time() - T0, 1)
SUMMARY.write_text(json.dumps(summary, indent=1), encoding="utf-8")
log("DONE elapsed", summary["elapsed_s"], "images", len(IMGS), "sheets", json.dumps(summary.get("sheets")),
    "errors", json.dumps(summary["errors"])[:600])
