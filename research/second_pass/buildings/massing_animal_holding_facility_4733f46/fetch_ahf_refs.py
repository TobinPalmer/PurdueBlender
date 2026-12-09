import json
import math
import os
import urllib.parse
import urllib.request

OUT_DIR = "research/second_pass/buildings/massing_animal_holding_facility_4733f46"
os.makedirs(OUT_DIR, exist_ok=True)

# 1. Exact campus CRS
ORIGIN_LAT = 40.4274
ORIGIN_LON = -86.9137
M_PER_LAT = 111040.0
M_PER_LON = 111412.84 * math.cos(math.radians(ORIGIN_LAT))

# AHF centroid & bbox from building_footprints_mask.json (FID 266)
CX, CY = -44.6711, -993.0343
LAT = ORIGIN_LAT + CY / M_PER_LAT
LON = ORIGIN_LON + CX / M_PER_LON
print(f"AHF Lat/Lon: {LAT:.7f}, {LON:.7f}")

# 2. Fetch crisp high-res Esri World Imagery ortho (1024x1024, ~110m x 110m box around AHF)
dlat = 60.0 / M_PER_LAT
dlon = 60.0 / M_PER_LON
bbox = f"{LON - dlon:.7f},{LAT - dlat:.7f},{LON + dlon:.7f},{LAT + dlat:.7f}"
esri_url = (
    "https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export"
    f"?bbox={bbox}&bboxSR=4326&imageSR=4326&size=1024,1024&format=jpg&f=image"
)
try:
    req = urllib.request.Request(esri_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        data = r.read()
    p_esri = os.path.join(OUT_DIR, "esri_aerial_ahf.jpg")
    with open(p_esri, "wb") as f:
        f.write(data)
    print(f"Saved Esri aerial: {p_esri} ({len(data)} bytes)")
except Exception as e:
    print("Esri aerial failed:", e)

# 3. Fetch IndianaMap / Purdue high-res ortho (if available via IndianaMap Imagery)
in_url = (
    "https://gis.iu.edu/arcgis/rest/services/Imagery/BestAvailable/ImageServer/exportImage"
    f"?bbox={bbox}&bboxSR=4326&imageSR=4326&size=1024,1024&format=jpg&f=image"
)
try:
    req = urllib.request.Request(in_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        data = r.read()
    if len(data) > 10000:
        p_in = os.path.join(OUT_DIR, "indianamap_aerial_ahf.jpg")
        with open(p_in, "wb") as f:
            f.write(data)
        print(f"Saved IndianaMap aerial: {p_in} ({len(data)} bytes)")
    else:
        print("IndianaMap response small:", data[:200])
except Exception as e:
    print("IndianaMap aerial failed:", e)

# 4. Query USGS 3DEP / IndianaMap LiDAR DSM vs DEM if accessible, plus Purdue Campus GIS FeatureServer
for label, url in [
    ("purdue_buildings", "https://maps.purdue.edu/arcgis/rest/services/Purdue/CampusBuildings/MapServer/0/query?where=UPPER(BLDG_NAME)+LIKE+%27%25ANIMAL+HOLDING%25%27+OR+UPPER(ABBR)+%3D+%27AHF%27&outFields=*&f=json"),
    ("osm_way_301832276", "https://api.openstreetmap.org/api/0.6/way/301832276.json"),
]:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            txt = r.read().decode("utf-8", errors="replace")
        p_out = os.path.join(OUT_DIR, f"{label}.json")
        with open(p_out, "w", encoding="utf-8") as f:
            f.write(txt)
        print(f"Saved {label}: {len(txt)} chars")
    except Exception as e:
        print(f"{label} failed:", e)

# 5. Extract local neighborhood context (roads, walkways, parking, nearby buildings, arboretum trees)
osm = json.load(open("research/campus_environment/osm_campus_full.json"))
arb = json.load(open("research/campus_environment/arboretum_plants_full.json"))
bfm = json.load(open("research/campus_environment/building_footprints_mask.json"))

def near_bbox(bb, pad=45.0):
    return not (bb[2] < -65.6 - pad or bb[0] > -23.6 + pad or bb[3] < -1031.0 - pad or bb[1] > -955.4 + pad)

ctx = {"roads": [], "parking": [], "walkways": [], "barriers": [], "nearby_buildings": [], "trees": []}
for k in ("roads", "parking", "walkways", "barriers"):
    for w in osm["features"].get(k, []):
        if near_bbox(w["bbox_xy_m"], pad=30.0):
            ctx[k].append({"id": w["id"], "tags": w.get("tags", {}), "bbox": w["bbox_xy_m"], "n_pts": len(w.get("xy_m", []))})
for b in bfm["buildings"]:
    if b["id"] != "massing_animal_holding_facility_4733f46" and near_bbox(b["envelope_bbox_xy_m"], pad=50.0):
        ctx["nearby_buildings"].append({"id": b["id"], "bbox": b["envelope_bbox_xy_m"], "z": b["z_bounds_m"]})
for p in arb["plants"]:
    px, py = p["xy_m"]
    if -85 <= px <= 0 and -1050 <= py <= -935:
        ctx["trees"].append({"name": p.get("common_name"), "habit": p.get("habit"), "xy": [round(px, 2), round(py, 2)], "h_m": p.get("height_m")})

with open(os.path.join(OUT_DIR, "local_context.json"), "w", encoding="utf-8") as f:
    json.dump(ctx, f, indent=2)
print("Local context:", {k: len(v) for k, v in ctx.items()})
