"""Polite fetcher for public research sources (one request every ~2.5 s, descriptive User-Agent).

python audit/lawson_hall/second_pass/tools/fetch.py <out_dir> <url> [<url> ...]

Saves each response to <out_dir>/<sanitised name>. For HTML it prints the title, og:image and every <img> src
(absolute) plus links to image files, so photo URLs can be chosen for individual download.
"""
import re
import sys
import time
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests

UA = "PurdueBlenderResearch/1.0 (Lawson Hall second-pass building-model research; non-commercial; low rate)"
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
for k, url in enumerate(sys.argv[2:]):
    if k:
        time.sleep(2.5)
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=60)
    except Exception as e:
        print("FAIL", url, e); continue
    p = urlparse(r.url)
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", (p.netloc + p.path).strip("/"))[-120:] or "index"
    ctype = r.headers.get("content-type", "")
    if "html" in ctype and not name.endswith((".html", ".htm")):
        name += ".html"
    f = out / name
    f.write_bytes(r.content)
    print("%s %d %s %d bytes -> %s" % (url, r.status_code, ctype.split(";")[0], len(r.content), f))
    if "html" in ctype:
        try:
            from bs4 import BeautifulSoup
            s = BeautifulSoup(r.text, "html.parser")
            t = s.title.get_text(strip=True) if s.title else ""
            print("  title:", t[:150])
            for m in s.find_all("meta"):
                if m.get("property") in ("og:image", "og:title", "og:description") or m.get("name") in ("description",):
                    print("  meta", m.get("property") or m.get("name"), ":", (m.get("content") or "")[:200])
            seen = set()
            for im in s.find_all("img"):
                src = im.get("src") or im.get("data-src") or ""
                if not src or src.startswith("data:"):
                    continue
                a = urljoin(r.url, src)
                if a in seen:
                    continue
                seen.add(a)
                print("  img", a, "|", (im.get("alt") or "")[:80], "|", im.get("width") or "", im.get("height") or "")
            for a_ in s.find_all("a"):
                h = a_.get("href") or ""
                if re.search(r"\.(jpe?g|png|webp|tif)(\?|$)", h, re.I):
                    a = urljoin(r.url, h)
                    if a not in seen:
                        seen.add(a)
                        print("  link-img", a, "|", a_.get_text(strip=True)[:80])
        except Exception as e:
            print("  parse error", e)
