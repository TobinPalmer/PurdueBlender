"""Update reference_index.json (I01/I02 text, add I03, add text sources T01-T03).

Keeps the original formatting (indent=1, CRLF, no trailing newline). Idempotent.
Run from the working copy: python audit/<id>/second_pass/tools/update_refs.py
"""
import hashlib, json, os, re, sys

BID = "massing_forney_hall_of_chemical_engineering_frny_d94ba3a"
SP = f"audit/{BID}/second_pass"
REF = f"{SP}/reference_index.json"
DOS = f"research/second_pass/buildings/{BID}"
CACHE = rf"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\{BID}"
NEWS = ("https://engineering.purdue.edu/ChE/news/2023/the-davidson-school-of-chemical-engineering-"
        "establishes-its-first-named-research-area-8211-the-dr-norman-and-jane-li-chemical-"
        "engineering-separations-area-")


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def dump(obj, ea):
    return json.dumps(obj, indent=1, ensure_ascii=ea).replace("\n", "\r\n")


raw = open(REF, encoding="utf-8", newline="").read()
ea = not any(ord(c) > 127 for c in raw)
obj = json.loads(raw)
print("round-trip identical before edit:", dump(obj, ea) == raw, "ensure_ascii:", ea)

i03_local = f"{SP}/sources/I03_che_news_li_dedication_henson_atrium.jpg"
i03_orig = os.path.join(CACHE, "photos", "interior", "li_image_web.jpg")
s_orig, s_snap = sha(i03_orig), sha(i03_local)
print("I03 original sha", s_orig[:12], "snapshot sha", s_snap[:12])
assert s_orig.startswith("cc6a2c246a52"), s_orig
assert s_snap.startswith("03c6743fbf1b"), s_snap

# T01 URL: take it from the dossier README line that cites T01
t01_url = None
for line in open(f"{DOS}/README.md", encoding="utf-8"):
    if "T01" in line:
        m = re.search(r"https?://[^\s)\]>|\"'`]+", line)
        if m:
            t01_url = m.group(0).rstrip(".,;:")
            print("T01 line:", line.strip()[:300])
            break
assert t01_url, "no T01 URL found in dossier README"

imgs = obj["images"]
ids = [e["id"] for e in imgs]
i01 = imgs[ids.index("I01")]
i01["shows"] = [
    "interior (room not stated): cream full-height wall of horizontal panels (strips about 0.45-0.5 m high)",
    "loose cluster of small textured-gold and black hexagons (about 0.3-0.35 m across) at about 1.4-2.8 m",
    "square two-tone orange pier; an orange surface at the far left",
]
i01["viewpoint"] = "interior, eye height; dimensions approximate (estimated by scale, not measured)"
i02 = imgs[ids.index("I02")]
i02["shows"] = [
    "interior corridor (location not stated): purple-painted lower wall",
    "large white pinboard of photos and posters; beige far wall with framed art",
    "dark floor, acoustic-tile ceiling",
]
i02["viewpoint"] = "interior corridor, eye height; dimensions approximate (estimated by scale, not measured)"

i03 = {
    "id": "I03",
    "local_path": i03_local,
    "original_cache_file": "photos/interior/li_image_web.jpg",
    "original_size_px": [900, 599],
    "original_sha256": s_orig,
    "snapshot_size_px": [900, 599],
    "snapshot_sha256": s_snap,
    "retrieved": "2026-12-07",
    "url": NEWS + "/image-web.jpg",
    "page": NEWS,
    "title": ("The Davidson School of Chemical Engineering Establishes its First Named Research Area - "
              "the Dr. Norman and Jane Li Chemical Engineering Separations Area"),
    "provider": ("Purdue Davidson School of Chemical Engineering (news); re-fetched 2026-12-07, "
                 "byte-identical to the cached original"),
    "author": "Purdue ChE (photographer not credited)",
    "license": "Purdue University; research reference only",
    "capture_date": "2023-04-14 (dedication ceremony; the story places it in the Robert T. Henson Atrium)",
    "shows": [
        "ChE display wall at the dedication (Henson Atrium per the story): white/grey hexagonal tiles "
        "(about 0.4 m across) with a large outline motion-P (about 2.2 m wide, z about 1.3-2.25 m), cream inside",
        "title lettering about 3.9 m long (cap about 0.28 m) with a subtitle of the same width (cap about 0.11 m)",
        "row of narrow banners (about 0.45 m wide, pitch about 0.75 m, z about 1.05-2.0 m) with a taller "
        "centre poster banner (z about 0.85-2.0 m); gold horizontal band at about 1.8 m behind the banners",
        "wood benches on steel frames along the full wall; light grey terrazzo floor with large tiles; "
        "acoustic-tile ceiling at about 3 m with 2x4 troffers; black text panels at both display ends",
        "the black ribbon with gold text held at about 1 m is the temporary ceremonial ribbon, not part of the wall",
    ],
    "viewpoint": ("interior, about 5 m from the display wall, eye height, square-on; "
                  "dimensions approximate (scaled from people and benches, not measured)"),
}
if "I03" in ids:
    imgs[ids.index("I03")] = i03
else:
    imgs.insert(ids.index("I02") + 1, i03)

texts = [
    {"id": "T01", "url": t01_url, "provider": "Purdue WIEP student blog",
     "shows": ["interior colour description only (no measurements)"], "retrieved": "2026-12-07"},
    {"id": "T02", "url": "https://engineering.purdue.edu/Engr/AboutUs/Facilities",
     "provider": "Purdue College of Engineering, Facilities page",
     "shows": ["facility description text for Forney Hall; 44,687 assignable sq ft"], "retrieved": "2026-12-07"},
    {"id": "T03", "url": "https://www.purdue.edu/uns/x/2007a/070412VarmaChe.html",
     "provider": "Purdue University News Service (2007)",
     "shows": ["Robert T. Henson Atrium with multi-level balconies; 200-seat auditorium"],
     "retrieved": "2026-12-07"},
]
oth = obj["other_sources"]
oth[:] = [e for e in oth if e["id"] not in ("T01", "T02", "T03")]
pos = [e["id"] for e in oth].index("DOSSIER0") + 1
oth[pos:pos] = texts

out = dump(obj, ea)
with open(REF, "w", encoding="utf-8", newline="") as f:
    f.write(out)
json.loads(open(REF, encoding="utf-8").read())
print("reference_index.json written:", len(out), "chars; images", len(imgs), "other", len(oth))

# validate the other JSON files I maintain
for p in (f"{DOS}/viewpoint_log.json", f"{SP}/status.json"):
    if os.path.exists(p):
        try:
            json.loads(open(p, encoding="utf-8").read())
            print("valid JSON:", p)
        except Exception as e:
            print("INVALID JSON:", p, e)
            sys.exit(2)
