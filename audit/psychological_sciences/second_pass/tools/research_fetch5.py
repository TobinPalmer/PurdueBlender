"""Fifth targeted reference pass for psychological_sciences (PSYC).

Leads from fetch4 (research/fetch4_summary.json, section "redirects"): the search_web citations resolve to
Purdue Libraries' campus-building pages (collections.lib.purdue.edu/campus/buildings/195 and /196), the Purdue
CAPS hours-and-locations page (CAPS is housed in PSYC) and HHS Psychological Sciences pages.

Documented public sources only, descriptive User-Agent, polite delays, backoff on HTTP 429/503:
  colls  : Purdue Libraries campus-building pages 195/196 (+ index links naming PSYC/Peirce): page text and
           the images / e-Archives items they link
  earch5 : Purdue e-Archives CONTENTdm documented Server API (dmQuery) searches for PSYC / Peirce terms;
           IIIF thumbnails of the hits
  pages  : CAPS / HHS / catalog pages: large images only, plus PSYC text mentions
  hhs    : contact sheet of the hhs.purdue.edu hero images cached by fetch3 (no network)
Raw output -> cache folder; compact summary -> audit/.../research/fetch5_summary.json
Usage: python research_fetch5.py [sections...]
"""
import json
import math
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin, quote

import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageOps

WC = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30")
CACHE = Path(r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\psychological_sciences\research")
OUT = WC / "audit/psychological_sciences/second_pass/research"
F5 = CACHE / "fetch5"
for d in (CACHE, F5, F5 / "colls", F5 / "earch5", F5 / "pages", CACHE / "sheets", OUT):
    d.mkdir(parents=True, exist_ok=True)

UA = ("PurdueBlenderSecondPass/1.0 (non-commercial Purdue campus 3D model research; "
      "reference discovery for one building; python-requests)")
S = requests.Session()
S.headers.update({"User-Agent": UA})


def get(url, params=None, timeout=60, delay=1.5, tries=3, **kw):
    r = None
    for k in range(tries):
        time.sleep(delay)
        try:
            r = S.get(url, params=params, timeout=timeout, **kw)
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


SKIP = re.compile(r"(spacer|logo|icon|sprite|button|arrow|bullet|blank|pixel|facebook|twitter|instagram|linkedin|"
                  r"youtube|social|favicon|badge|signature-|wordmark)", re.I)


def page_images(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for tag in soup.find_all(["img", "source"]):
        for attr in ("src", "data-src", "data-lazy-src", "srcset", "data-srcset"):
            v = tag.get(attr)
            if not v:
                continue
            if "srcset" in attr:
                cands = [c.strip().split(" ")[0] for c in v.split(",") if c.strip()]
                if not cands:
                    continue
                v = cands[-1]
            out.append((urljoin(base_url, v), (tag.get("alt") or "")[:80]))
    for m in re.finditer(r"""url\(\s*['"]?([^'")]+\.(?:jpe?g|png|webp))""", html, re.I):
        out.append((urljoin(base_url, m.group(1)), "css"))
    for a in soup.find_all("a", href=True):
        h = a["href"]
        if re.search(r"\.(jpe?g|png|webp)(\?|$)", h, re.I):
            out.append((urljoin(base_url, h), a.get_text(" ", strip=True)[:80]))
    seen, res = set(), []
    for u, alt in out:
        if u in seen or u.startswith("data:") or SKIP.search(u):
            continue
        seen.add(u)
        res.append((u, alt))
    return res, soup


def download_list(imgs, folder, prefix, limit=50, min_wh=(200, 150)):
    out, seen, k = [], set(), 0
    for u, cap in imgs:
        if u in seen:
            continue
        seen.add(u)
        if k >= limit:
            break
        ext = Path(u.split("?")[0]).suffix.lower()
        if ext not in (".jpg", ".jpeg", ".png", ".webp", ".gif"):
            ext = ".jpg"
        fn = folder / ("%s%03d%s" % (prefix, k, ext))
        sz = save_img(u, fn, timeout=60)
        k += 1
        print("  img", fn.name, sz, u[:110])
        if not sz or sz[0] < min_wh[0] or sz[1] < min_wh[1]:
            continue
        out.append({"idx": fn.stem, "url": u, "caption": cap, "size": sz, "file": str(fn)})
    return out


def sheets(dl, name, cols=6, tw=260, th=200):
    items = [(Path(d["file"]), "%s %s" % (d["idx"], d["caption"])) for d in dl]
    for s in range(0, len(items), 36):
        make_sheet(items[s:s + 36], CACHE / "sheets" / ("%s_%02d.jpg" % (name, s // 36)), cols=cols, tw=tw, th=th)


def sv(v):
    return v if isinstance(v, str) else ""


# ------------------------------------------------------------------ Purdue Libraries campus buildings
def section_colls(summary):
    base = "https://collections.lib.purdue.edu"
    targets = [base + "/campus/buildings/195", base + "/campus/buildings/196"]
    found_links = []
    for u in (base + "/campus/buildings", base + "/campus/buildings/", base + "/campus/", base + "/campus"):
        r = get(u, timeout=45)
        print("colls index", u, r.status_code if r is not None else None, len(r.text) if r is not None else 0)
        if r is None or r.status_code != 200:
            continue
        (F5 / "colls" / "index.html").write_text(r.text, encoding="utf-8")
        soup = BeautifulSoup(r.text, "html.parser")
        for a in soup.find_all("a", href=True):
            t = a.get_text(" ", strip=True)
            if re.search(r"psych|peirce|physics|biolog|annex", t, re.I):
                full = urljoin(u, a["href"])
                found_links.append({"text": t[:100], "url": full})
                if "/campus/buildings/" in full and full not in targets:
                    targets.append(full)
        break
    recs, imgs = [], []
    for u in targets[:10]:
        r = get(u, timeout=45)
        st = r.status_code if r is not None else None
        print("colls page", u, st)
        if r is None or st != 200:
            recs.append({"url": u, "status": st})
            continue
        slug = re.sub(r"[^A-Za-z0-9]+", "_", u.split("//")[1])[-60:]
        (F5 / "colls" / (slug + ".html")).write_text(r.text, encoding="utf-8")
        found, soup = page_images(r.text, u)
        title = soup.title.get_text(" ", strip=True) if soup.title else ""
        main = soup.find("main") or soup.body or soup
        text = main.get_text("\n", strip=True)
        (F5 / "colls" / (slug + ".txt")).write_text(text, encoding="utf-8")
        items = sorted(set(re.findall(r"earchives\.lib\.purdue\.edu/digital/collection/([A-Za-z0-9_]+)/id/(\d+)", r.text)))
        recs.append({"url": u, "status": st, "title": title, "text_head": text[:2500], "n_img": len(found),
                     "cdm_items": items[:40], "images": [f[0] for f in found][:40]})
        for iu, alt in found:
            imgs.append((iu, "%s | %s" % (title[:28], alt)))
        for alias, ptr in items[:30]:
            imgs.append(("https://earchives.lib.purdue.edu/digital/iiif/%s/%s/full/1000,/0/default.jpg" % (alias, ptr),
                         "cdm %s/%s" % (alias, ptr)))
    summary["colls"] = {"index_links": found_links[:60], "pages": recs}
    dl = download_list(imgs, F5 / "colls", "c", limit=50, min_wh=(200, 150))
    summary["colls"]["downloaded"] = dl
    sheets(dl, "colls")


# ------------------------------------------------------------------ e-Archives CONTENTdm dmQuery
def section_earch5(summary):
    base = "https://earchives.lib.purdue.edu/digital/bl/dmwebservices/index.php?q="
    terms = ["psychological sciences", "psychological sciences building", "psychology building", "peirce hall",
             "peirce"]
    hits = {}
    for t in terms:
        q = "dmQuery/all/CISOSEARCHALL^%s^all^and/title!descri!date!subjec/nosort/200/1/1/0/0/0/0/0/json" % t
        url = base + quote(q, safe="/^!")
        r = get(url, timeout=60)
        if r is None or r.status_code != 200:
            print("earch5 fail", t, r.status_code if r is not None else None)
            continue
        try:
            js = r.json()
        except Exception:
            print("earch5 non-json", t, r.text[:200])
            continue
        (F5 / "earch5" / ("q_%s.json" % re.sub(r"\W+", "_", t))).write_text(json.dumps(js, indent=1), encoding="utf-8")
        recs = js.get("records", []) or []
        print("earch5", t, (js.get("pager") or {}).get("total"), len(recs))
        for rec in recs:
            key = (rec.get("collection"), rec.get("pointer"))
            if key in hits:
                continue
            hits[key] = {"term": t, "collection": rec.get("collection"), "pointer": rec.get("pointer"),
                         "title": sv(rec.get("title")), "date": sv(rec.get("date")),
                         "descri": sv(rec.get("descri"))[:300], "subjec": sv(rec.get("subjec"))[:200],
                         "filetype": rec.get("filetype")}

    def rank(h):
        s = (h["title"] + " " + h["descri"] + " " + h["subjec"]).lower()
        return 0 if "psych" in s else (1 if "peirce" in s else 2)

    lst = sorted(hits.values(), key=rank)
    summary["earch5"] = {"n_hits": len(lst), "hits": lst[:160]}
    imgs = []
    for h in lst[:60]:
        alias = sv(h["collection"]).strip("/")
        ptr = h["pointer"]
        if h.get("filetype") == "cpd":
            u = "https://earchives.lib.purdue.edu/utils/getthumbnail/collection/%s/id/%s" % (alias, ptr)
        else:
            u = "https://earchives.lib.purdue.edu/digital/iiif/%s/%s/full/700,/0/default.jpg" % (alias, ptr)
        imgs.append((u, "%s/%s %s %s" % (alias, ptr, h["date"][:10], h["title"][:50])))
    dl = download_list(imgs, F5 / "earch5", "e", limit=60, min_wh=(100, 80))
    summary["earch5"]["downloaded"] = dl
    sheets(dl, "earch5")


# ------------------------------------------------------------------ CAPS / HHS / catalog pages
PAGES = ["https://www.purdue.edu/caps/about/hours-and-locations.php",
         "https://www.purdue.edu/caps/",
         "https://hhs.purdue.edu/psy/",
         "https://hhs.purdue.edu/psy/undergraduate-research-opportunities/",
         "https://hhs.purdue.edu/psy/about/",
         "https://hhs.purdue.edu/psy/contact/",
         "https://catalog.purdue.edu/preview_entity.php?catoid=7&ent_oid=1777"]


def section_pages(summary):
    imgs, recs = [], []
    for u in PAGES:
        r = get(u, timeout=45)
        st = r.status_code if r is not None else None
        print("page", u, st)
        if r is None or st != 200:
            recs.append({"url": u, "status": st})
            continue
        found, soup = page_images(r.text, u)
        text = (soup.find("main") or soup.body or soup).get_text(" ", strip=True)
        hits = [m.group(0) for m in re.finditer(r".{0,120}(Psychological Sciences Building|PSYC|703 Third).{0,160}", text)][:6]
        recs.append({"url": u, "status": st, "title": soup.title.get_text(" ", strip=True) if soup.title else "",
                     "n_img": len(found), "psyc_mentions": hits})
        for iu, alt in found:
            imgs.append((iu, "%s | %s" % (u.split("/")[2][:14], alt)))
    dl = download_list(imgs, F5 / "pages", "p", limit=60, min_wh=(400, 250))
    summary["pages"] = {"pages": recs, "downloaded": dl}
    sheets(dl, "pages")


# ------------------------------------------------------------------ cached hhs hero images
def section_hhs(summary):
    files = sorted(p for p in (CACHE / "hhs").glob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"))
    items = [(p, p.name[:60]) for p in files]
    if items:
        make_sheet(items, CACHE / "sheets" / "hhs_00.jpg", cols=3, tw=520, th=200)
    summary["hhs"] = [p.name for p in files]


def main():
    secs = sys.argv[1:] or ["hhs", "colls", "earch5", "pages"]
    sp = OUT / "fetch5_summary.json"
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
