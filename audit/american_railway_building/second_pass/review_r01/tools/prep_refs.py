# Reviewer prep (plain Python): buildings.json + manifest entries, GIS footprint check, reference crops.
import json, math, os, sys
from PIL import Image

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
CACHE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\american_railway_building"
OUT = os.path.join(CACHE, "review_r01", "refcrops")
os.makedirs(OUT, exist_ok=True)
BID = "american_railway_building"
res = {}

# --- buildings.json entry
bj = json.load(open(os.path.join(WC, "audit/second_pass_rossen_next30/buildings.json"), encoding="utf-8"))
items = bj if isinstance(bj, list) else bj.get("buildings", bj)
entry = None
if isinstance(items, dict):
    entry = items.get(BID)
else:
    for it in items:
        if isinstance(it, dict) and it.get("id") == BID or (isinstance(it, dict) and it.get("building_id") == BID):
            entry = it
res["buildings_json_entry"] = entry

# --- manifest entry
man = json.load(open(os.path.join(WC, "modular/manifest.json"), encoding="utf-8"))
mitems = man.get("buildings", man) if isinstance(man, dict) else man
ment = None
if isinstance(mitems, dict):
    ment = mitems.get(BID)
else:
    for it in mitems:
        if isinstance(it, dict) and (it.get("id") == BID or it.get("building_id") == BID or it.get("stable_id") == BID):
            ment = it
res["manifest_entry"] = ment

# --- GIS footprint (FID 107 / 110) -> local frame using the project conversion
ORIGIN = (83.03792572, 60.04324341)
def to_local(lon, lat):
    X = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274))
    Y = (lat - 40.4274) * 111040.0
    return (X - ORIGIN[0], Y - ORIGIN[1])

gis = json.load(open(os.path.join(WC, "research/second_pass/shared/official_purdue_buildings_wgs84_snapshot.json"), encoding="utf-8"))
feats = gis.get("features", gis) if isinstance(gis, dict) else gis
found = []
def walk_rings(geom):
    if geom is None:
        return []
    t = geom.get("type")
    c = geom.get("coordinates")
    if t == "Polygon":
        return c
    if t == "MultiPolygon":
        return [r for p in c for r in p]
    if "rings" in geom:
        return geom["rings"]
    return []
for f in feats if isinstance(feats, list) else []:
    props = f.get("properties", f.get("attributes", {})) or {}
    s = json.dumps(props)
    if "Railway" in s or "RAILWAY" in s:
        rings = walk_rings(f.get("geometry"))
        loc = [[to_local(p[0], p[1]) for p in r] for r in rings]
        edges = []
        for r in loc:
            for i in range(len(r) - 1):
                (x0, y0), (x1, y1) = r[i], r[i + 1]
                edges.append({"len": round(math.hypot(x1 - x0, y1 - y0), 3),
                              "bearing_deg_from_east": round(math.degrees(math.atan2(y1 - y0, x1 - x0)), 2)})
        found.append({"props": {k: props[k] for k in list(props)[:25]},
                      "rings_local": [[(round(a, 3), round(b, 3)) for a, b in r] for r in loc], "edges": edges})
res["gis"] = found

# --- reference crops
def crop(src, box, scale, name):
    im = Image.open(src).convert("RGB")
    W, H = im.size
    x0, y0, x1, y1 = box
    c = im.crop((max(0, x0), max(0, y0), min(W, x1), min(H, y1)))
    c = c.resize((int(c.width * scale), int(c.height * scale)), Image.LANCZOS)
    c.save(os.path.join(OUT, name + ".jpg"), quality=90)
    return [W, H]

S = os.path.join(CACHE, "sources")
s03 = os.path.join(S, "emerg_Rail-Building-1.jpg")
s05 = os.path.join(S, "spoint_02_8ec4b1_ef4e9508884c44678387f12200a29f47~mv2.jpg")
p104 = os.path.join(S, "study_idx104_img1_660x758.jpeg")
s01 = os.path.join(WC, "audit", "american_railway", "purdue_rail_history_1926.jpg")
sizes = {}
sizes["s03"] = crop(s03, (180, 20, 700, 500), 1.8, "s03_sw_upper")
crop(s03, (180, 520, 720, 900), 1.8, "s03_sw_ground")
crop(s03, (760, 150, 1200, 720), 1.6, "s03_se_face")
crop(s03, (1100, 380, 1396, 800), 2.0, "s03_far_right_yard")
crop(s03, (150, 0, 520, 320), 2.0, "s03_top_left")
sizes["s05"] = crop(s05, (330, 120, 1100, 1000), 1.2, "s05_se_left")
crop(s05, (1000, 60, 1900, 1000), 1.1, "s05_se_right_ne")
crop(s05, (1400, 100, 1800, 900), 1.4, "s05_ne_face")
crop(s05, (320, 0, 1900, 420), 0.9, "s05_top")
sizes["p104"] = crop(p104, (55, 130, 185, 690), 4.0, "p104_nw_face")
crop(p104, (150, 90, 660, 330), 2.5, "p104_sw_upper")
crop(p104, (150, 330, 660, 700), 2.0, "p104_sw_ground")
sizes["s01"] = crop(s01, (0, 0, 10000, 10000), 3.0, "s01_full_x3")
res["image_sizes"] = sizes
json.dump(res, open(os.path.join(CACHE, "review_r01", "prep_refs.json"), "w"), indent=1, default=str)
print(json.dumps({"entry_keys": list(entry.keys()) if isinstance(entry, dict) else str(type(entry)),
                  "manifest_found": ment is not None, "gis_n": len(found), "sizes": sizes}, default=str))
