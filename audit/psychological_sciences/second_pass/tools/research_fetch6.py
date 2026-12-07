"""research_fetch6.py - PSYC second pass: follow the 1997-2005 department-site leads.

Leads (from fetch4 wayback sheet): the 1997 masthead (w031) shows a PSYC photo and links
"About this building" / "Other buildings"; the 2001/2002 site carried Building2.jpg (w004/w025)
which appears to show a PSYC facade (long low brick wing, wall lamp).

Sections:
  links : fetch raw (id_) Wayback captures of the old homepages, list <a>/<area> links
  pages : fetch the building-related linked pages (closest capture), save html/text, download images
  cdx   : CDX listing of psych.purdue.edu images + html whose URL suggests building photos/pages
  sheets: enlarged crops of the known building photos and every new image (cache sheets)

Only public Wayback Machine (documented CDX + id_ replay) requests, descriptive UA, >=1.2 s spacing.
Writes: <cache>/research/fetch6/*, <cache>/research/sheets/fetch6_*.jpg,
        audit/psychological_sciences/second_pass/research/fetch6_summary.json
"""
import json, re, sys, time, io, os, traceback
from pathlib import Path
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[4]
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences")
OUT = CACHE / "research" / "fetch6"
SHEETS = CACHE / "research" / "sheets"
WB4 = CACHE / "research" / "fetch4" / "wayback"
SUMMARY = REPO / "audit" / "psychological_sciences" / "second_pass" / "research" / "fetch6_summary.json"
OUT.mkdir(parents=True, exist_ok=True); SHEETS.mkdir(parents=True, exist_ok=True)
UA = "PurdueBlenderSecondPass/1.0 (non-commercial Purdue campus 3D model research; reference discovery for one building; python-requests)"
S = requests.Session(); S.headers["User-Agent"] = UA
LAST = [0.0]
summary = {"retrieved": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "user_agent": UA, "errors": {}}
sections = sys.argv[1:] or ["links", "pages", "cdx", "sheets"]


def get(url, timeout=40, tries=3):
    for k in range(tries):
        dt = time.time() - LAST[0]
        if dt < 1.2:
            time.sleep(1.2 - dt)
        LAST[0] = time.time()
        try:
            r = S.get(url, timeout=timeout, allow_redirects=True)
            if r.status_code in (429, 503, 504):
                time.sleep(8 * (k + 1)); continue
            return r
        except Exception as e:
            if k == tries - 1:
                raise
            time.sleep(5 * (k + 1))
    return r


def save_text(name, html):
    (OUT / (name + ".html")).write_text(html, encoding="utf-8", errors="replace")
    txt = BeautifulSoup(html, "html.parser").get_text("\n")
    txt = re.sub(r"\n\s*\n+", "\n", txt)
    (OUT / (name + ".txt")).write_text(txt, encoding="utf-8", errors="replace")
    return txt


def orig_url(wb_url):
    m = re.match(r"https?://web\.archive\.org/web/(\d+)(?:[a-z_]+)?/(.*)", wb_url)
    return (m.group(1), m.group(2)) if m else (None, wb_url)


HOMES = [("19970217091813", "http://www.psych.purdue.edu:80/"),
         ("19980117202218", "http://www.psych.purdue.edu:80/"),
         ("19990125091533", "http://psych.purdue.edu:80/"),
         ("20010202054600", "http://psych.purdue.edu:80/"),
         ("20030205033947", "http://psych.purdue.edu:80/"),
         ("20050107092207", "http://www.psych.purdue.edu:80/")]
KEY = re.compile(r"build|bldg|about|facil|tour|map|direction|history|psyc\b|locat|campus|photo", re.I)

# ---------------------------------------------------------------- links
links = []
if "links" in sections or "pages" in sections:
    for ts, u in HOMES:
        try:
            r = get(f"http://web.archive.org/web/{ts}id_/{u}")
            html = r.text
            save_text(f"home_{ts}", html)
            soup = BeautifulSoup(html, "html.parser")
            for tag in soup.find_all(["a", "area"]):
                href = tag.get("href")
                if not href:
                    continue
                label = (tag.get_text(" ", strip=True) or tag.get("alt") or "")[:80]
                absu = urljoin(u, href)
                links.append({"home_ts": ts, "href": href, "abs": absu, "label": label,
                              "key": bool(KEY.search(href + " " + label))})
            for im in soup.find_all("img"):
                links.append({"home_ts": ts, "img": urljoin(u, im.get("src", "")), "alt": im.get("alt", "")})
        except Exception as e:
            summary["errors"][f"home_{ts}"] = repr(e)[:300]
    summary["links"] = links

# ---------------------------------------------------------------- pages
pages = []
if "pages" in sections:
    seen = set()
    cands = []
    for l in links:
        if l.get("key") and l.get("abs"):
            a = l["abs"].split("#")[0]
            if a in seen or a.rstrip("/") in ("http://www.psych.purdue.edu:80", "http://psych.purdue.edu:80"):
                continue
            if not re.search(r"psych\.purdue\.edu", a):
                continue
            seen.add(a); cands.append((l["home_ts"], a, l["label"]))
    cands = cands[:14]
    img_n = 0
    for ts, a, label in cands:
        rec = {"from_home": ts, "url": a, "label": label}
        try:
            r = get(f"http://web.archive.org/web/{ts}id_/{a}")
            rec["status"] = r.status_code; rec["final"] = r.url
            ct = r.headers.get("content-type", "")
            rec["ctype"] = ct
            if r.status_code == 200 and "html" in ct:
                nm = "page_" + re.sub(r"[^A-Za-z0-9]+", "_", urlparse(a).path).strip("_")[:60]
                txt = save_text(nm, r.text)
                rec["text_file"] = str(OUT / (nm + ".txt"))
                rec["text_head"] = txt[:1500]
                soup = BeautifulSoup(r.text, "html.parser")
                imgs = []
                for im in soup.find_all("img"):
                    src = im.get("src")
                    if not src:
                        continue
                    iu = urljoin(a, src)
                    if iu in seen:
                        continue
                    seen.add(iu)
                    try:
                        ri = get(f"http://web.archive.org/web/{ts}im_/{iu}")
                        if ri.status_code == 200 and ri.content[:4] != b"<!DO":
                            im0 = Image.open(io.BytesIO(ri.content))
                            w, h = im0.size
                            if w >= 120 and h >= 90:
                                img_n += 1
                                ext = (im0.format or "img").lower().replace("jpeg", "jpg")
                                fn = OUT / f"p{img_n:03d}.{ext}"
                                fn.write_bytes(ri.content)
                                imgs.append({"idx": f"p{img_n:03d}", "url": iu, "alt": im.get("alt", ""), "size": [w, h], "file": str(fn)})
                    except Exception as e:
                        imgs.append({"url": iu, "error": repr(e)[:200]})
                rec["images"] = imgs
                # one more level: links on this page that look building related
                sub = []
                for tag in soup.find_all(["a", "area"]):
                    href = tag.get("href")
                    if href and re.search(r"build|bldg|photo|pict|image|tour|history", href, re.I):
                        sub.append(urljoin(a, href))
                rec["sub_links"] = sub[:30]
        except Exception as e:
            rec["error"] = repr(e)[:300]
        pages.append(rec)
    # follow building-related sub links once (limit 8)
    extra = []
    for rec in list(pages):
        for su in rec.get("sub_links", [])[:4]:
            if su in seen or len(extra) >= 8 or "psych.purdue.edu" not in su:
                continue
            seen.add(su)
            e = {"from": rec["url"], "url": su}
            try:
                r = get(f"http://web.archive.org/web/{rec['from_home']}id_/{su}")
                e["status"] = r.status_code; ct = r.headers.get("content-type", ""); e["ctype"] = ct
                if r.status_code == 200 and "html" in ct:
                    nm = "sub_" + re.sub(r"[^A-Za-z0-9]+", "_", urlparse(su).path).strip("_")[:60]
                    e["text_head"] = save_text(nm, r.text)[:800]
                    soup = BeautifulSoup(r.text, "html.parser")
                    e["images"] = []
                    for im in soup.find_all("img")[:12]:
                        iu = urljoin(su, im.get("src", ""))
                        if iu in seen:
                            continue
                        seen.add(iu)
                        try:
                            ri = get(f"http://web.archive.org/web/{rec['from_home']}im_/{iu}")
                            if ri.status_code == 200:
                                im0 = Image.open(io.BytesIO(ri.content)); w, h = im0.size
                                if w >= 120 and h >= 90:
                                    img_n += 1
                                    ext = (im0.format or "img").lower().replace("jpeg", "jpg")
                                    fn = OUT / f"p{img_n:03d}.{ext}"; fn.write_bytes(ri.content)
                                    e["images"].append({"idx": f"p{img_n:03d}", "url": iu, "size": [w, h], "file": str(fn)})
                        except Exception as ex:
                            e["images"].append({"url": iu, "error": repr(ex)[:160]})
                elif r.status_code == 200 and "image" in ct:
                    im0 = Image.open(io.BytesIO(r.content)); w, h = im0.size
                    img_n += 1
                    ext = (im0.format or "img").lower().replace("jpeg", "jpg")
                    fn = OUT / f"p{img_n:03d}.{ext}"; fn.write_bytes(r.content)
                    e["images"] = [{"idx": f"p{img_n:03d}", "url": su, "size": [w, h], "file": str(fn)}]
            except Exception as ex:
                e["error"] = repr(ex)[:200]
            extra.append(e)
    summary["pages"] = pages; summary["sub_pages"] = extra

# ---------------------------------------------------------------- cdx
if "cdx" in sections:
    cdx = {"images": [], "html": [], "downloaded": []}
    pat_img = re.compile(r"build|bldg|psyc[^h]|psych\.|exterior|outside|front|aerial|entr|north|south|east|west|campus|photo|pic", re.I)
    for mt, key in (("image/.*", "images"), ("text/html", "html")):
        try:
            q = ("http://web.archive.org/cdx/search/cdx?url=psych.purdue.edu&matchType=domain"
                 f"&filter=mimetype:{mt}&filter=statuscode:200&output=json&collapse=urlkey&limit=6000"
                 "&from=1996&to=2012&fl=timestamp,original,mimetype,length")
            r = get(q, timeout=120)
            rows = r.json()[1:] if r.status_code == 200 and r.text.strip() else []
            (OUT / f"cdx_{key}.json").write_text(json.dumps(rows), encoding="utf-8")
            cdx[f"n_{key}"] = len(rows)
            for ts, orig, mime, ln in rows:
                path = urlparse(orig).path
                if key == "images":
                    if pat_img.search(path) and not re.search(r"button|bullet|arrow|spacer|line|logo|icon|nav|back|bg|head\w*\.gif", path, re.I):
                        cdx["images"].append([ts, orig, ln])
                else:
                    if re.search(r"build|bldg|facilit|tour|history|about|direction|map|locat", path, re.I):
                        cdx["html"].append([ts, orig])
        except Exception as e:
            summary["errors"][f"cdx_{key}"] = repr(e)[:300]
    # download candidate images (largest first, cap 40)
    def ln_int(x):
        try:
            return int(x)
        except Exception:
            return 0
    cands = sorted(cdx["images"], key=lambda t: -ln_int(t[2]))[:40]
    n = 0
    for ts, orig, ln in cands:
        try:
            r = get(f"http://web.archive.org/web/{ts}im_/{orig}")
            if r.status_code != 200:
                continue
            im0 = Image.open(io.BytesIO(r.content)); w, h = im0.size
            if w < 150 or h < 100:
                continue
            n += 1
            ext = (im0.format or "img").lower().replace("jpeg", "jpg")
            fn = OUT / f"c{n:03d}.{ext}"; fn.write_bytes(r.content)
            cdx["downloaded"].append({"idx": f"c{n:03d}", "ts": ts, "url": orig, "size": [w, h], "file": str(fn)})
        except Exception as e:
            cdx["downloaded"].append({"url": orig, "error": repr(e)[:160]})
    # fetch up to 10 building-ish html pages (text only, plus their large images)
    hp = []
    pri = sorted(cdx["html"], key=lambda t: (0 if re.search(r"build|bldg|facilit", t[1], re.I) else 1, t[0]))[:10]
    for ts, orig in pri:
        rec = {"ts": ts, "url": orig}
        try:
            r = get(f"http://web.archive.org/web/{ts}id_/{orig}")
            rec["status"] = r.status_code
            if r.status_code == 200:
                nm = "cdxpage_" + re.sub(r"[^A-Za-z0-9]+", "_", urlparse(orig).path).strip("_")[:60]
                rec["text_head"] = save_text(nm, r.text)[:1200]
                soup = BeautifulSoup(r.text, "html.parser")
                rec["imgs"] = [urljoin(orig, i.get("src", "")) for i in soup.find_all("img")][:20]
        except Exception as e:
            rec["error"] = repr(e)[:200]
        hp.append(rec)
    cdx["html_pages"] = hp
    summary["cdx"] = cdx

# ---------------------------------------------------------------- sheets
if "sheets" in sections:
    tiles = []
    def add(path, label, crop=None, scale=None):
        try:
            im = Image.open(path).convert("RGB")
            if crop:
                im = im.crop(crop)
            if scale:
                im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
            tiles.append((im, label))
        except Exception as e:
            summary["errors"][f"sheet_{label}"] = repr(e)[:200]
    add(WB4 / "w004.jpg", "w004 2001 Building2.jpg x3", None, 3)
    add(WB4 / "w031.gif", "w031 1997 masthead photo x3", (6, 48, 224, 202), 3)
    add(WB4 / "w001.gif", "w001 1999 psychmap photo x3", (6, 48, 224, 198), 3)
    add(WB4 / "w022.gif", "w022 2000 psychmap photo x3", (6, 48, 224, 198), 3)
    news = sorted(OUT.glob("p*.*")) + sorted(OUT.glob("c*.*"))
    for p in news:
        if p.suffix.lower() in (".jpg", ".png", ".gif", ".jpeg", ".bmp"):
            add(p, p.name, None, None)
    # pack: each tile scaled to max 1560 wide / 700 high; sheets of up to ~2000 px tall
    sheet_paths = []; cur = []; cur_h = 0
    def flush():
        global cur, cur_h
        if not cur:
            return
        W = 1580; H = sum(t[0].height + 24 for t in cur) + 8
        sh = Image.new("RGB", (W, H), (28, 28, 28)); d = ImageDraw.Draw(sh); y = 4
        for im, lab in cur:
            sh.paste(im, (4, y)); d.text((8, y + im.height + 4), lab, fill=(255, 235, 120)); y += im.height + 24
        fp = SHEETS / f"fetch6_{len(sheet_paths):02d}.jpg"; sh.save(fp, quality=86); sheet_paths.append(str(fp))
        cur = []; cur_h = 0
    for im, lab in tiles:
        s = min(1.0, 1560 / im.width, 700 / im.height)
        if s < 1.0:
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
        if cur_h + im.height + 24 > 2000:
            flush()
        cur.append((im, lab)); cur_h += im.height + 24
    flush()
    summary["sheets"] = sheet_paths

SUMMARY.write_text(json.dumps(summary, indent=1), encoding="utf-8")
print("links", len(summary.get("links", [])), "pages", len(summary.get("pages", [])),
      "cdx_imgs", len(summary.get("cdx", {}).get("downloaded", [])), "sheets", summary.get("sheets"), "errors", summary["errors"])
