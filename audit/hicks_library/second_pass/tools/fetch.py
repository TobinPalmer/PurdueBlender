"""Fetch a public web page or image for Hicks research (descriptive UA, single request).

python fetch.py <url> <out_path>
Prints status, content-type, size and (for HTML) the image URLs found.
"""
import re
import sys
from pathlib import Path

import requests

UA = "PurdueBlenderResearch/1.0 (hicks_library second-pass exterior research; contact gotsevrossen via GitHub)"
url, out = sys.argv[1], Path(sys.argv[2])
out.parent.mkdir(parents=True, exist_ok=True)
r = requests.get(url, headers={"User-Agent": UA}, timeout=60)
out.write_bytes(r.content)
ct = r.headers.get("content-type", "")
print(r.status_code, ct, len(r.content), r.url)
if "html" in ct:
    txt = r.text
    imgs = sorted(set(re.findall(r"https?://[^\s\"'<>]+?\.(?:jpe?g|png|webp)", txt, flags=re.I)))
    for u in imgs[:80]:
        print("IMG", u)
