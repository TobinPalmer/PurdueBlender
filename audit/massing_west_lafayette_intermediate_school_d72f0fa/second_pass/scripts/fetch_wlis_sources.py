"""Phase 1 Primary Source Harvester & Exact 45-Node OSM Footprint Calibration for Rank 229: West Lafayette Intermediate School."""
import hashlib, json, math, pathlib, shutil, urllib.request
from PIL import Image, ImageDraw

ROOT = pathlib.Path("/mnt/c/Users/Tobin/Documents/Blender/PurdueMap")
BID = "massing_west_lafayette_intermediate_school_d72f0fa"
LEGACY_SRC = ROOT / "audit" / "west_lafayette_intermediate_school" / "sources"
OUT_SRC = ROOT / "audit" / BID / "second_pass" / "sources"
OUT_SRC.mkdir(parents=True, exist_ok=True)

# 1. Copy verified primary official sources from legacy read-only archive into second_pass/sources/
COPY_FILES = [
    ("osm_way_772742586_full.json", "OSM way/772742586 exact 45-node footprint JSON"),
    ("schmidt_exterior_main_entry.jpg", "Official Schmidt Associates main entry exterior photo (red-steel truss canopy, brick/limestone wings, flagpole)"),
    ("schmidt_interior_media_center.jpg", "Official Schmidt Associates Media Center photo (J.K. Rowling open-book mural, wave benches, brick clerestory)"),
    ("schmidt_interior_gymnasium.jpg", "Official Schmidt Associates Robert 'Lefty' Troyer Court Gymnasium photo (red bleachers, WL court, 6 hoops)"),
    ("schmidt_interior_cafeteria.jpg", "Official Schmidt Associates Cafeteria & Stage photo (red/white checkered VCT border, folding stool tables, stage)"),
    ("schmidt_interior_classroom.jpg", "Official Schmidt Associates 4-6th Grade Classroom photo (birch cubbies, collaborative Chromebook pods)"),
    ("schmidt_interior_science_classroom.jpg", "Official Schmidt Associates STEM/Science Lab photo (geometric VCT, birch lab cabinets/sinks, lab stools)"),
    ("schmidt_interior_orchestra_room.jpg", "Official Schmidt Associates Orchestra/Strings Room photo (cello/bass racks, red-striped geometric carpet)"),
    ("idea_award_p61.png", "2019 IIDA Indiana IDEA Awards p.61 spread (KJG Architecture: red-steel truss clerestory corridor, gym, media center, classroom)"),
    ("esri_world_imagery_site_aerial.jpg", "Esri World Imagery top-down aerial showing exact X-wings, SE commons/gym/cafeteria, bus loop, parking & playground"),
]
manifest = []
for fn, desc in COPY_FILES:
    src = LEGACY_SRC / fn
    dst = OUT_SRC / fn
    if src.exists():
        shutil.copy2(src, dst)
        manifest.append({"file": fn, "bytes": dst.stat().st_size,
                         "sha256": hashlib.sha256(dst.read_bytes()).hexdigest(), "notes": desc})

# 2. Extract exact 45-node OSM polygon in campus world coordinates matching modular/manifest.json origin!
m_json = json.loads((ROOT / "modular" / "manifest.json").read_text())
orig = m_json["origin"]
lat0, lon0 = float(orig["lat"]), float(orig["lon"])
m_lat = 111132.954 - 559.822 * math.cos(2 * math.radians(lat0)) + 1.175 * math.cos(4 * math.radians(lat0))
m_lon = 111412.84 * math.cos(math.radians(lat0)) - 93.5 * math.cos(3 * math.radians(lat0))

osm = json.loads((OUT_SRC / "osm_way_772742586_full.json").read_text())
nodes = {e["id"]: (e["lat"], e["lon"]) for e in osm["elements"] if e["type"] == "node"}
way = next(e for e in osm["elements"] if e["type"] == "way" and e["id"] == 772742586)
ring_ids = way["nodes"][:-1] if way["nodes"][0] == way["nodes"][-1] else way["nodes"]
ring_ll = [nodes[nid] for nid in ring_ids]
ring_xy = [((lon - lon0) * m_lon, (lat - lat0) * m_lat) for lat, lon in ring_ll]
# Ensure CCW winding
area2 = sum(ring_xy[i][0] * ring_xy[(i + 1) % len(ring_xy)][1] - ring_xy[(i + 1) % len(ring_xy)][0] * ring_xy[i][1] for i in range(len(ring_xy)))
if area2 < 0:
    ring_xy.reverse()
    ring_ll.reverse()
    area2 = -area2

xs = [p[0] for p in ring_xy]
ys = [p[1] for p in ring_xy]
cx, cy = 0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys))
c_lat = lat0 + cy / m_lat
c_lon = lon0 + cx / m_lon

# Analyze dominant edge orientations
edges = []
for i in range(len(ring_xy)):
    x0, y0 = ring_xy[i]
    x1, y1 = ring_xy[(i + 1) % len(ring_xy)]
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0)) % 180.0
    edges.append({"idx": i, "p0": [round(x0, 3), round(y0, 3)], "p1": [round(x1, 3), round(y1, 3)],
                  "len_m": round(L, 3), "ang_deg": round(ang, 2)})

geom_out = {
    "origin_lat": lat0, "origin_lon": lon0,
    "centroid_world": [round(cx, 4), round(cy, 4)],
    "centroid_latlon": [round(c_lat, 6), round(c_lon, 6)],
    "bounds_x": [round(min(xs), 4), round(max(xs), 4)],
    "bounds_y": [round(min(ys), 4), round(max(ys), 4)],
    "area_m2": round(0.5 * area2, 2),
    "n_verts": len(ring_xy),
    "ring_xy": [[round(x, 4), round(y, 4)] for x, y in ring_xy],
    "edges": edges,
}
gp = OUT_SRC / "osm_footprint_geometry.json"
gp.write_text(json.dumps(geom_out, indent=2))
manifest.append({"file": gp.name, "bytes": gp.stat().st_size,
                 "sha256": hashlib.sha256(gp.read_bytes()).hexdigest(), "notes": "Exact 45-node CCW campus-world footprint & edge azimuths"})

# 3. Fetch crisp Esri World Imagery + 2023 Indiana IGIO 6-inch Orthophoto + labeled V0..V44 footprint overlay!
def fetch(url, fn, notes):
    dst = OUT_SRC / fn
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 PurdueMapSecondPass/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            data = r.read()
        if len(data) > 4000:
            dst.write_bytes(data)
            manifest.append({"file": fn, "bytes": len(data),
                             "sha256": hashlib.sha256(data).hexdigest(), "url": url, "notes": notes})
            print(f"OK {fn}: {len(data)} bytes")
            return dst
    except Exception as e:
        print(f"WARN {fn}: {e}")
    return None

min_lon, max_lon = min(p[1] for p in ring_ll) - 0.00055, max(p[1] for p in ring_ll) + 0.00055
min_lat, max_lat = min(p[0] for p in ring_ll) - 0.00045, max(p[0] for p in ring_ll) + 0.00045
bbox_s = f"{min_lon:.6f},{min_lat:.6f},{max_lon:.6f},{max_lat:.6f}"
esri_p = fetch(
    f"https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox={bbox_s}&bboxSR=4326&size=1400,1400&format=png&f=image",
    "esri_z20_wlis_aerial.png", "Esri World Imagery high-res georeferenced site aerial (1400x1400)"
)
fetch(
    f"https://gisdata.in.gov/server/rest/services/Hosted/Indiana_Imagery_2023_6in/ImageServer/exportImage?bbox={bbox_s}&bboxSR=4326&size=1400,1400&format=jpg&f=image",
    "indiana_2023_6in_ortho.jpg", "2023 Indiana IGIO 6-inch leaf-off orthophoto"
)

# Generate labeled V0..V44 vertex overlay on the georeferenced Esri aerial!
if esri_p and esri_p.exists():
    im = Image.open(esri_p).convert("RGB")
    dr = ImageDraw.Draw(im)
    W, H = im.size
    pts_px = [((lon - min_lon) / (max_lon - min_lon) * W, (max_lat - lat) / (max_lat - min_lat) * H) for lat, lon in ring_ll]
    for i in range(len(pts_px)):
        p0, p1 = pts_px[i], pts_px[(i + 1) % len(pts_px)]
        dr.line([p0, p1], fill=(255, 220, 40), width=3)
    for i, (px, py) in enumerate(pts_px):
        dr.ellipse((px - 4, py - 4, px + 4, py + 4), fill=(255, 40, 40), outline=(255, 255, 255))
        if i % 2 == 0 or i in (0, 1, 10, 20, 30, 40):
            dr.text((px + 5, py - 8), f"V{i}", fill=(255, 255, 60))
    ov_p = OUT_SRC / "esri_z20_footprint_overlay.png"
    im.save(ov_p)
    manifest.append({"file": ov_p.name, "bytes": ov_p.stat().st_size,
                     "sha256": hashlib.sha256(ov_p.read_bytes()).hexdigest(), "notes": "Labeled 45-vertex OSM way/772742586 overlay on Esri aerial"})

# 4. Fetch real Google Street View photos from N Salisbury St & Meridian St!
import re, urllib.parse
GSV_VIEWS = [
    ("gsv_01_salisbury_sw_entry.jpg",      40.44425, -86.91325, 65,  4, "GSV SW N Salisbury St looking NE toward Main Entry & SW Wing"),
    ("gsv_02_salisbury_west_wings.jpg",    40.44495, -86.91355, 75,  3, "GSV West N Salisbury St looking E at SW & NW academic brick wings"),
    ("gsv_03_salisbury_nw_corner.jpg",     40.44560, -86.91375, 130, 3, "GSV NW N Salisbury St looking SE at NW Wing & Meridian corner"),
    ("gsv_04_meridian_north_busloop.jpg",  40.44585, -86.91260, 185, 3, "GSV North Meridian St looking South into Bus Drop-Off Loop & NW/NE Wings"),
    ("gsv_05_meridian_ne_playground.jpg",  40.44585, -86.91165, 215, 3, "GSV NE Meridian St looking SW at NE Wing, Playground & East Gym"),
    ("gsv_06_salisbury_south_approach.jpg",40.44395, -86.91315, 45,  5, "GSV South N Salisbury St approach looking NE at Red-Steel Entry & Parking"),
]
for fn, lat, lon, yaw, pitch, note in GSV_VIEWS:
    pb = f"!1m5!1sapiv3!5sUS!11m2!1m1!1b0!2m4!1m2!3d{lat}!4d{lon}!2d200!3m10!2m2!1sen!2sUS!9m1!1e2!11m4!1m3!1e2!2b1!3e2!4m10!1e1!1e2!1e3!1e4!1e8!1e6!5m1!1e2!6m1!1e2"
    meta_url = "https://maps.googleapis.com/maps/api/js/GeoPhotoService.SingleImageSearch?pb=" + urllib.parse.quote(pb, safe="!*") + "&callback=_xdc_"
    try:
        req = urllib.request.Request(meta_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            txt = r.read().decode("utf-8", errors="ignore")
        m = re.search(r'"([A-Za-z0-9_-]{22})"', txt)
        if m:
            pid = m.group(1)
            dm = re.search(r'\[(20\d\d),(\d{1,2})\]', txt)
            pdate = f"{dm.group(1)}-{int(dm.group(2)):02d}" if dm else "unknown"
            thumb = f"https://streetviewpixels-pa.clients6.google.com/v1/thumbnail?cb_client=maps_sv.tactile&w=1024&h=640&pitch={-pitch}&panoid={pid}&yaw={yaw}&thumbfov=82"
            fetch(thumb, fn, f"{note} (panoId={pid}, date={pdate})")
    except Exception as e:
        print(f"WARN GSV {fn}: {e}")

idx_p = OUT_SRC / "source_index.json"
idx_p.write_text(json.dumps({"building_id": BID, "count": len(manifest), "sources": manifest}, indent=2))
print(f"TOTAL SOURCES ARCHIVED: {len(manifest)} | bounds X={geom_out['bounds_x']} Y={geom_out['bounds_y']} area={geom_out['area_m2']} m2")
