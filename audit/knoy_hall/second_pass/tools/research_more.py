"""Knoy Hall second pass: research for the faces without references (S, W, NW/tower, N).

Plain Python (requests + bs4 + PIL). Public sources only, descriptive User-Agent,
polite delays, no bulk scraping (a handful of individual pages).

  python research_more.py <out_dir> [--steps redirects,commons,earchives,images] [--maximg 60]

Steps
  redirects  resolve search-tool redirect URLs (Location header), fetch each page once,
             list its title, Knoy snippets and content images
  commons    Wikimedia Commons API file search for nearby buildings / streets
  earchives  Purdue e-Archives CONTENTdm dmQuery (pbuildings, psd) for neighbours of Knoy
  images     download candidate images (thumb size) and write labelled contact sheets
Writes <out_dir>/research2.json and <out_dir>/sheet_NN.jpg (+ index in research2.json).
"""
import argparse
import io
import json
import os
import re
import sys
import time
from urllib.parse import urljoin, urlparse, quote

import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageFont

UA = ("PurdueBlender-research/1.0 (campus 3D model reference research; "
      "Rossen second-pass knoy_hall agent; contact via Purdue student project)")
S = requests.Session()
S.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.8"})

R = "https://vertexaisearch.cloud.google.com/grounding-api-redirect/"
REDIRECTS = [
    "AUZIYQHO7W1Q0cVa6PdC_HhR-1zEB0m0ckafcMCCNtyzc0WTjJid9UW11Dvol4nPYIPaIWBuZVJ4Fz8kIzBtMMc_UR3K6ZSR4fWL3AULc6vTqebm32_8xjSWOOLE_D8S25GtebGfgElMbAMjsMr_VKNwY7StdeqFpIOi-DFW056cvx941fsDFMv2eLqYaClzCxGCKlGHwd663SkIGj3yTroNtIy1VXb2fV2Rg7DFGRnm44gmEQ8OrcJZOhuz",
    "AUZIYQG_4MXkMKPK7va8nO7HMjUylF-PfS5ag8Q2sfQyDmb9BEQa2qIyKjXU9nziCaLqXyWwseglBph2xVqx1NRxwjBGjZh7J1VbhaDg-OM9OTywpSqfVeb-OudEdBZKt2WMT5GSq9QMCX7Y16vGVYgQyES9hKVCjDBoxDPCfK_z3jph-uaUDgJGYi_FeQgIFjqBwiodR6znZwDkEE-74hFs-6Wt3r_7TMve_RQf7XxrouQg0rL30PLRlR1n",
    "AUZIYQFknqABbXhDiEZNJhaBiXmxNwkHf4287bPPzBG_O5RgYQaNKSC-rNPSMRbXxViYe0R8eUnVLDKCVbbMTlmbCRz31CDgLjbVCAU8zY7zrddfenZEXHzmH3mIrgV9R53oZR9sfw2OqpkygcluJPdE5odTzEqrL_tyIGso_mWBBYqJACLs1M2NP_bqWlr4hqv69ha77JgCFMTLWHC6yu45YsfUu-NPXMzUKi6P9UKo_pG1XrhoTPttg_4=",
    "AUZIYQH14lWic6PP5C52F3IMJnJbkJzLh2XAiCDFD8icc-WwT_4TChnxOXQbhhO0Ft93wSgcb3YAQe8xpV6p1DG_XXERX6y2IlpPzBmIwdD_5IHN43avtIt_OEx6fYvEWwfOFChp1b3F_aMdUD6_1aqLtGOlTzk1t0gg9zMtYmumBr5ir-agfIb1uHihy05JJQ==",
    "AUZIYQFlnQ0LxiId0U4AnsBO60i_C61_tZ4GjwSC7oWqoOx6o30TD0NxTHAPKBPJwUXUeKHNHQWSW6hvq_ldDNLbQWuEc1tjcpMohtowjOlBNgfh-zej0gWSTcxw8iEeqdZmQTlLQWgIx4OwB3DX4QAT6km0_OL-AkUMWBJZ-IAs70Z9mJ8n-hLej7myGD7OffFK5vmqRTh1KU3QaJCgJPVZU0keZDqSXTYcK5acsWjoIXsLbh3Ey5E1hvlP",
    "AUZIYQGsq--eseGVC3c-QRGgw6kq0zznForZVJdZUnwovG5RSE1Qn61ECxvlHrda0qBQO6OS1sonxbuGBI_6L0r1o1z1uRo4G9peiO_E1C-tASXth5R-XoqcF1Y28S1TN28q-aIfoCLOtnkbltcEBKnBnCSd4NcG2CSEFb7nNKxFLLkhWhnyiWMUgzwjd5aOCq33CY94uYukybRfXt_oJ6zAPN743KNhFO8zKw9YYFrVU37w9pANCzPQfGM=",
    "AUZIYQHkYLqATy2lK0nSuCPrJ2ce3Fd0V8SuvI-SBuwASGrBS3jNUF23jjFOuYO9EHhTB6f4CMOhGi5yiGYCrqlpF0MerQfno4NRll7df27vxOEoKPV7PL4myHN6e8hdbEcXR5uRaUI3zEtDChk2AuAFxntqtHK9bDfvegXjEhWfVD8WP1mwwsy4bIwMKG-hOQoF2YeWE8FsgZMbUlbKzTkc8a4gVJJQrkNgvoTDMYCxNgAX8tkq6C-do1eRl59d1-ICY_2ZkTuCFpaBT2DPsHGX9zVRLxrPwLJ4mFhxbgm8ML1iWw==",
    "AUZIYQFu2si02fY7u5yKveT1begaawJj23LfPEBJVU0E2ijpopIxsWIbfiW6ctdFdcgde86UZ-hy_9ecIonulVfMPCNRHceslV7bWggrjaguXjvhzaRL1xrX4IM_g47aN6pVf-o7yYfkLrfQQYY9afHZME_KuYsnacW0cbpndG_095u7_3WYNDEkyfZeRK2AqF3O8gFxldksCQmsAGl_dKqUKxtwQYfM-5pcAsrz766yeKKIB-uIJIzwRFlK0Pe2NCgh1qKpo1K_IDGIbBVnCrSKpOP5D2_vK89xlojvP3c86g==",
    "AUZIYQFYdCZnLlUahVfeqIiWAU2Tx21zKV4Taz2bIPEqrtXlNdc7VsVARwt4tQP9_HxwQtf6PG4L35GM5HMMf7pX9SVu_XRSqxL-w_RKkpPTpizDKB8fYuCBdNAgUUJ3MEh70wWCS5pyVCXx_uaZeY98Ux4KY2_vOmVi7AIZxBxhL8hVnGaNX5h3XSM3w8j_pOjPv7pvZ5xs7i6RAjWmDKNdwzpZ9lz7_gzrEgFhSh3pdHn9-w8lffOxXHAn",
    "AUZIYQG9NLxcn6gNt1so6y_GUJjZnZdeEY0STnUFiuwImGtkAdbGm9K7DJA0HCkmkCEO7tzWTLMZJ7HAEqu-msbOiNymxCaUcRrhiBlmfDnrFx8JGVhzu558PRhQqCMrgjPEuR29pohAh0U8rZC7ePi2G1n7I-vV83Q4dwch5_MgrdPJlSqttNRyP848iTkrUr0kJna0mBXqQj8EvzawYBxb5-ja4uU57WH1Rxw4gd_z4EPSRFwnAmx_2ouFRKH5BnkEZDIBH3TAzkU=",
    "AUZIYQGsT2FCvKFkjJVblEUC6hAWnDje611SR2L7D0KmkxyPb3Pl6f5e_cMMVsK9Wc7Ud5stMNGioMRKyGZIESXnNOzWlszoiymydIW5NWbX-OaqBAlFAPQulBxAqgmMODmKMOjnN8TY_qc5CNLIgSj9oBa5YlmX8a3LBx9st_UApGD5tXWUWgxD5pprAHJdygugcAe26kQmJlRM0sykgwDFcD5M5mpmf-qXIwO812Aun7ikl6MlC9bPK8aQ",
    "AUZIYQGFHUZWIuRud1LITOdmeS62_9J3mBTwgzRyHN0Amp6cHUZOYb0EE-ivpVGiK_3_OyNxFVLL0xrZl1upgdJXnhHoRW1iPRuGAZ6zyDxGPyfpkvjYOpeK_R8V2Mo91NSlHm7NfxylRVUOw--FbGOCSN_WUg==",
    "AUZIYQEU73hqAGngZvr48L_QS8V2VRDXu5pFXKbq9bzh-h8sns_f3QrQUfjINeaBnEuoEQUL-5rUxlC9dmpfwphcp1AovlnS0lBwRdN29qqD-ORWi72Isc4QLZ4RAMhiiOU16x7RwW5JGO59ZYr6VimbM7UarCdjqDz9bOptVq0=",
    "AUZIYQHGICUDisQbDagH7EWCDtTdCI65l29xI5OYCmL91MxTl9St4akIO_IAzAQtcBfKevXgTBmi3SIDQ-XDzuTtc6b1rVgQZF93reP7oBhSf2KLVCnIUiIdAzAfkTbl_aMejzVGjv0wQbXnGXmnmpwkeI0EyBpY1WvDTWSESjmQBdP_8Z1LPhhjIrK4nkIToZl3smafh1GvVZsHOA5ij9whZqt6jg6w0ygR",
    "AUZIYQGnHVpzdM2NjGVJuYnPVtTS91WQU5v-pCGq3tL8ss0-egHzoj9j8LK-P3RQCk3n22alk9jye1qWPFPeh01NmWpvAIlFEpxo2AF8z4-lGro8Bx8wBqIp5qtN0-PEwYCVGQvxe4TQ2rcuUqqEytkd_Q==",
]
COMMONS_QUERIES = ["Knoy", "Lambertus Hall", "Dudley Hall Purdue", "Purdue Gateway Complex",
                   "Michael Golden Laboratories", "Grant Street West Lafayette",
                   "Northwestern Avenue West Lafayette", "Purdue University engineering buildings 2023"]
EARCH = [("pbuildings", "golden"), ("pbuildings", "nuclear"), ("pbuildings", "technology"),
         ("pbuildings", "grant"), ("psd", "knoy"), ("psd", "golden laboratories"),
         ("psd", "gateway complex")]
SKIP_IMG = re.compile(r"(logo|icon|sprite|avatar|favicon|badge|social|facebook|twitter|"
                      r"instagram|linkedin|youtube|placeholder|spacer|pixel|\.svg|\.gif)", re.I)


def get(url, **kw):
    kw.setdefault("timeout", 25)
    time.sleep(0.8)
    return S.get(url, **kw)


def resolve(rid):
    try:
        r = S.get(R + rid, allow_redirects=False, timeout=20)
        loc = r.headers.get("Location")
        return loc or ("status %d" % r.status_code)
    except Exception as e:
        return "error %s" % e


def page_info(url):
    out = {"url": url}
    try:
        r = get(url)
        out["status"] = r.status_code
        out["final_url"] = r.url
        if r.status_code != 200 or "html" not in r.headers.get("Content-Type", ""):
            return out
        soup = BeautifulSoup(r.text, "html.parser")
        out["title"] = (soup.title.string or "").strip() if soup.title else ""
        txt = soup.get_text(" ", strip=True)
        sn = []
        for m in re.finditer(r"Knoy", txt):
            s = txt[max(0, m.start() - 160): m.end() + 160]
            if not any(s[:60] in x for x in sn):
                sn.append(s)
            if len(sn) >= 6:
                break
        out["knoy_snippets"] = sn
        imgs = []
        for tag in soup.find_all(["img", "source", "meta", "a"]):
            cands = []
            if tag.name == "meta" and tag.get("property") in ("og:image", "twitter:image"):
                cands.append(tag.get("content"))
            elif tag.name == "a":
                h = tag.get("href") or ""
                if re.search(r"\.(jpe?g|png|webp)(\?|$)", h, re.I):
                    cands.append(h)
            else:
                for k in ("src", "data-src", "data-lazy-src", "data-original"):
                    if tag.get(k):
                        cands.append(tag.get(k))
                for k in ("srcset", "data-srcset"):
                    if tag.get(k):
                        parts = [p.strip().split(" ")[0] for p in tag.get(k).split(",") if p.strip()]
                        if parts:
                            cands.append(parts[-1])
            for c in cands:
                if not c or c.startswith("data:"):
                    continue
                u = urljoin(r.url, c)
                if SKIP_IMG.search(u):
                    continue
                if u not in imgs:
                    imgs.append(u)
        out["images"] = imgs[:80]
        alts = []
        for im in soup.find_all("img"):
            a = (im.get("alt") or "").strip()
            if a and a not in alts:
                alts.append(a)
        out["img_alts"] = alts[:40]
    except Exception as e:
        out["error"] = str(e)
    return out


def commons(q):
    try:
        r = get("https://commons.wikimedia.org/w/api.php", params={
            "action": "query", "format": "json", "generator": "search", "gsrsearch": q,
            "gsrnamespace": 6, "gsrlimit": 30, "prop": "imageinfo", "iiprop": "url|extmetadata",
            "iiurlwidth": 640})
        pages = r.json().get("query", {}).get("pages", {})
        res = []
        for p in pages.values():
            ii = (p.get("imageinfo") or [{}])[0]
            md = ii.get("extmetadata", {})
            desc = re.sub("<[^>]+>", "", (md.get("ImageDescription", {}) or {}).get("value", ""))[:200]
            res.append({"title": p.get("title"), "thumb": ii.get("thumburl"), "page": ii.get("descriptionurl"),
                        "date": re.sub("<[^>]+>", "", (md.get("DateTimeOriginal", {}) or {}).get("value", ""))[:40],
                        "license": (md.get("LicenseShortName", {}) or {}).get("value", ""),
                        "desc": desc})
        return res
    except Exception as e:
        return [{"error": str(e)}]


def earchives(coll, term):
    q = quote(term.replace(" ", "+"), safe="+")
    url = ("https://earchives.lib.purdue.edu/digital/bl/dmwebservices/index.php?q=dmQuery/%s/"
           "CISOSEARCHALL^%s^all^and/title!date!descri/title/100/1/0/0/0/0/0/0/json" % (coll, q))
    try:
        r = get(url)
        js = r.json()
        recs = js.get("records", [])
        out = []
        for rec in recs:
            out.append({"coll": coll, "pointer": rec.get("pointer"), "title": rec.get("title"),
                        "date": rec.get("date"), "descri": (rec.get("descri") or "")[:200],
                        "thumb": "https://earchives.lib.purdue.edu/iiif/2/%s:%s/full/400,/0/default.jpg"
                                 % (coll, rec.get("pointer")),
                        "page": "https://earchives.lib.purdue.edu/digital/collection/%s/id/%s"
                                % (coll, rec.get("pointer"))})
        return {"total": js.get("pager", {}).get("total"), "records": out}
    except Exception as e:
        return {"error": str(e), "url": url}


def font(sz):
    for f in ("arial.ttf", "segoeui.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def sheets(items, out_dir, per=12, cols=3, tw=520):
    th = int(tw * 0.68)
    f = font(14)
    names = []
    for s in range(0, len(items), per):
        chunk = items[s:s + per]
        rows = (len(chunk) + cols - 1) // cols
        sh = Image.new("RGB", (cols * tw, rows * (th + 22)), (20, 20, 20))
        d = ImageDraw.Draw(sh)
        for i, (lab, im) in enumerate(chunk):
            im = im.convert("RGB")
            im.thumbnail((tw - 4, th - 2))
            x, y = (i % cols) * tw, (i // cols) * (th + 22)
            sh.paste(im, (x + 2, y + 20))
            d.text((x + 4, y + 2), lab[:70], fill=(255, 220, 80), font=f)
        p = os.path.join(out_dir, "sheet_%02d.jpg" % (s // per))
        sh.save(p, "JPEG", quality=85)
        names.append(p)
    return names


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--steps", default="redirects,commons,earchives,images")
    ap.add_argument("--maximg", type=int, default=60)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    steps = a.steps.split(",")
    jp = os.path.join(a.out, "research2.json")
    data = json.load(open(jp, encoding="utf-8")) if os.path.exists(jp) else {}

    if "redirects" in steps:
        res = []
        seen = set()
        for rid in REDIRECTS:
            loc = resolve(rid)
            ent = {"redirect": rid[:24], "resolved": loc}
            if loc.startswith("http") and loc not in seen:
                seen.add(loc)
                ent.update(page_info(loc))
            res.append(ent)
            print("PAGE", loc[:150], "|", ent.get("status"), "|", (ent.get("title") or "")[:90],
                  "| imgs", len(ent.get("images", [])), "| knoy", len(ent.get("knoy_snippets", [])))
            for s in ent.get("knoy_snippets", [])[:3]:
                print("   K:", s[:330].replace("\n", " "))
        data["pages"] = res

    if "commons" in steps:
        cm = {}
        for q in COMMONS_QUERIES:
            cm[q] = commons(q)
            print("COMMONS", q, len(cm[q]))
            for e in cm[q][:30]:
                if e.get("title"):
                    print("   ", e["title"][:95], "|", e.get("date", "")[:20], "|", e.get("desc", "")[:90])
        data["commons"] = cm

    if "earchives" in steps:
        ea = {}
        for coll, term in EARCH:
            k = "%s:%s" % (coll, term)
            ea[k] = earchives(coll, term)
            recs = ea[k].get("records", [])
            print("EARCH", k, "total", ea[k].get("total"), ea[k].get("error", ""))
            for rec in recs[:40]:
                print("   ", rec["pointer"], "|", (rec.get("title") or "")[:90], "|", rec.get("date"))
        data["earchives"] = ea

    if "images" in steps:
        items, index = [], []
        cand = []
        for ent in data.get("pages", []):
            for u in ent.get("images", [])[:25]:
                cand.append(("P%s" % (ent.get("final_url") or "")[8:40], u, ent.get("final_url")))
        for q, lst in data.get("commons", {}).items():
            for e in lst:
                t = (e.get("title") or "")
                if e.get("thumb") and re.search(r"knoy|lambertus|dudley|gateway|golden|grant|northwestern|purdue", t, re.I):
                    cand.append(("C " + t[5:50], e["thumb"], e.get("page")))
        for k, v in data.get("earchives", {}).items():
            for rec in v.get("records", [])[:25]:
                cand.append(("E %s %s %s" % (rec["coll"], rec["pointer"], (rec.get("title") or "")[:40]),
                             rec["thumb"], rec["page"]))
        seen = set()
        for lab, u, page in cand:
            if u in seen or len(items) >= a.maximg:
                continue
            seen.add(u)
            try:
                r = get(u, timeout=25)
                if r.status_code != 200:
                    continue
                im = Image.open(io.BytesIO(r.content))
                if min(im.size) < 160:
                    continue
                n = len(items)
                items.append(("%02d %s" % (n, lab), im))
                index.append({"n": n, "label": lab, "url": u, "page": page, "size": im.size})
            except Exception:
                continue
        data["image_index"] = index
        data["sheets"] = sheets(items, a.out)
        print("IMAGES", len(items), "sheets", data["sheets"])

    with open(jp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    print("wrote", jp)


if __name__ == "__main__":
    sys.exit(main())
