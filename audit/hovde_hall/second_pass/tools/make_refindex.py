"""Build reference_index.json and downscaled CC/PD source copies for hovde_hall.
Run from the working copy root: python audit/hovde_hall/second_pass/tools/make_refindex.py"""
import json, math, os, re
from PIL import Image

WC = os.getcwd()
CACHE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\hovde_hall"
OUT = os.path.join(WC, "audit", "hovde_hall", "second_pass")
SRC = os.path.join(OUT, "sources")
DOS = "research/second_pass/buildings/hovde_hall/sources"
os.makedirs(SRC, exist_ok=True)
RET = "2026-12-07"

U = (-0.6334, 0.7738)
V = (0.7738, 0.6334)


def local_xy(lat, lon):
    x = (lon + 86.9137) * 111412.84 * math.cos(math.radians(40.4274)) + 49.8027
    y = (lat - 40.4274) * 111040 - 78.2442
    return x, y


def uv(x, y):
    return (x * U[0] + y * U[1], x * V[0] + y * V[1])


def r2(t):
    return [round(a, 2) for a in t]


def shrink(src, dst, edge=2048):
    im = Image.open(src).convert("RGB")
    s = edge / max(im.size)
    if s < 1:
        im = im.resize((round(im.size[0] * s), round(im.size[1] * s)), Image.LANCZOS)
    im.save(dst, quality=88)
    return os.path.relpath(dst, WC).replace("\\", "/")


entries = []
cm = json.load(open(os.path.join(CACHE, "commons", "meta.json"), encoding="utf-8"))
commons_notes = {
    "File:Frederick L Hovde Hall of Administration Purdue University 2016 02.jpg": (
        "herzog_2016_02.jpg",
        ["NE front full elevation", "portico (columns, entablature, pediment, acroterion, back wall openings)",
         "both recessed wings (5 bays each, all floors)", "pavilion inner edges", "front hip roof slopes and antefixes", "grand stair"],
        "On the portico axis, about 48 m in front of the portico face, eye height about 1.6 m, looking SW (bearing about 230.7 deg); 38 mm on full frame (f about 4300 px at 3840 px width); verticals level. Calibration photo for the wing and portico elevations.",
        "measured (calibrated: GPS distance + LiDAR eave 15.05 m)"),
    "File:Hovde Hall of Administration - panoramio.jpg": (
        "panoramio_2013_zhao.jpg",
        ["NE front (summer, trees)", "portico", "wings"], "From the mall NE of the portico, looking SW.", "estimated"),
    "File:Purdue HovdeHall.jpg": (
        "purdue_hovdehall_pd.jpg", ["NE front (low resolution)"], "From the mall in front of the building.", "corroboration"),
    "File:Engineering Fountain Purdue University 2016 01.jpg": (
        "fountain_2016_01.jpg", ["NE front behind the Engineering Fountain (wide panorama)"], "From the mall NE of the building.", "corroboration"),
    "File:Engineering Fountain Purdue University 2016 02.jpg": (
        "fountain_2016_02.jpg", ["NE front, portico and NW wing behind the fountain"], "From the mall NE of the building.", "corroboration"),
    "File:Engineering Fountain Purdue University 2016 03.jpg": (
        "fountain_2016_03.jpg", ["NE front from a distance (roof profile, cross gable, acroterion)"], "From the north end of the mall, looking SSW.", "corroboration"),
}
for k, v in cm.items():
    fn, faces, view, kind = commons_notes[k]
    lp = shrink(v["local"], os.path.join(SRC, fn))
    e = {"id": "commons:" + k[5:], "provider": "Wikimedia Commons", "url": v["page_url"], "author": v.get("author") or "unknown (public domain)",
         "license": v["license"], "retrieved": RET, "captured": v.get("date_original") or None,
         "faces_or_spaces": faces, "viewpoint": view, "evidence_type": kind,
         "local_path": lp, "full_size_cache": v["local"]}
    if v.get("gps") and v["gps"][0]:
        x, y = local_xy(float(v["gps"][0]), float(v["gps"][1]))
        e["camera_gps"] = [float(v["gps"][0]), float(v["gps"][1])]
        e["camera_local_xy"] = r2((x, y))
        e["camera_uv"] = r2(uv(x, y))
    entries.append(e)

# Herzog 2016 01 is in the dossier already
lp = shrink(os.path.join(WC, DOS, "commons_2016_3840.jpg"), os.path.join(SRC, "herzog_2016_01.jpg"))
x, y = local_xy(40.42866, -86.913958)
entries.append({"id": "commons:Frederick L Hovde Hall of Administration Purdue University 2016 01.jpg", "provider": "Wikimedia Commons",
                "url": "https://commons.wikimedia.org/wiki/File:Frederick_L_Hovde_Hall_of_Administration_Purdue_University_2016_01.jpg",
                "author": "Julian Herzog (Website)", "license": "CC BY 4.0", "retrieved": RET, "captured": "2016-12-19",
                "faces_or_spaces": ["NE front, portico and NW half", "NW pavilion front", "front roof slopes"],
                "viewpoint": "NE of the building, slightly NW of the portico axis, eye height, 34 mm (GPS may be imprecise).",
                "evidence_type": "estimated", "local_path": lp, "dossier_path": DOS + "/commons_2016_3840.jpg",
                "camera_gps": [40.42866, -86.913958], "camera_local_xy": r2((x, y)), "camera_uv": r2(uv(x, y))})

em = json.load(open(os.path.join(CACHE, "earchives", "meta.json"), encoding="utf-8"))
ea_notes = {
    "pbuildings/595": (["NE front, general view"], "corroboration"),
    "pbuildings/596": (["NE front with fountain, general view"], "corroboration"),
    "pbuildings/597": (["NE front, general view"], "corroboration"),
    "pbuildings/598": (["NE front frontal from the mall (1940s)", "front pavilions (4 pilasters, 3 bays)", "roof profile and central monitor of the 1940s"], "estimated"),
    "pbuildings/599": (["NE front with fountain, general view"], "corroboration"),
    "pbuildings/600": (["NE front, general view"], "corroboration"),
    "pbuildings/601": (["SE-front oblique (about 1937-40)", "portico SE side face: 2 windows per floor F01-F03 plus ground opening", "SE wing F01 hoods alternating T/S", "SE pavilion front"], "estimated"),
    "pbuildings/602": (["NE front, general view"], "corroboration"),
    "pbuildings/603": (["grand stair from near the upper flight looking SE", "cheek walls, lantern pedestals, picket balustrades", "SE wing hoods"], "estimated"),
    "pbuildings/604": (["NW end face (1960s): 5 bays, limestone F01-F02 between pilasters with spandrel panels, limestone ground storey, F03 in brick"], "estimated"),
    "pbuildings/605": (["NE front frontal (1940s)", "front pavilions", "roof profile"], "estimated"),
    "pbuildings/606": (["exterior, general view"], "corroboration"),
    "pbuildings/607": (["exterior, general view"], "corroboration"),
    "pbuildings/608": (["NE front wing (1977): triangular F01 hood beside a segmental one"], "estimated"),
    "pbuildings/609": (["mis-catalogued Italianate building (not Hovde); excluded"], "excluded"),
    "pbuildings/610": (["NE front frontal (1950s)", "front pavilions"], "estimated"),
    "pbuildings/1123": (["NW front wing in winter (2005): five F01 hoods alternating T,S,T,S,T outward from the portico", "portico NW side"], "estimated"),
    "pbuildings/1124": (["NE front, general view"], "corroboration"),
    "pbuildings/1137": (["distant view of the front from the Materials and Electrical Engineering building"], "corroboration"),
    "pbuildings/1455": (["roofs from a tall building NE: red tile hips and the light central deck"], "estimated"),
    "pbuildings/1456": (["roofs from a tall building NE"], "estimated"),
    "pbuildings/1457": (["roofs from a tall building NE"], "estimated"),
    "pbuildings/1458": (["roofs from a tall building NE"], "estimated"),
    "pbuildings/2242": (["NE front (1940s), general view"], "corroboration"),
    "pbuildings/2253": (["NE front (1947)", "front pavilion frontispiece"], "estimated"),
    "pbuildings/2741": (["NW front wing (2005): hood sequence"], "estimated"),
    "puhistphot/278": (["interior: Elliott's office in the Executive Building (1940), dark wood bookshelves"], "interior, estimated"),
    "pada/197": (["interior: Trustees' Room, Executive Building (1954): dark flush wood panelling with fluted pilasters, portrait ledge about 2.3-2.5 m, tall windows with blinds, two inverted-bowl pendants, long conference table with leather armchairs, plaster ceiling"], "interior, estimated"),
    "pada/195": (["portico stair and column plinths at the top step (1943)"], "estimated"),
    "puhistphot/291": (["interior: Executive Building room (1944): light plaster walls, dark stained door with architrave casing, dark baseboard"], "interior, estimated"),
    "puhistphot/292": (["interior: same room as 291 (1944)"], "interior, estimated"),
    "pada/408": (["interior: provost's office in Hovde Hall (2008), head shot; little room detail"], "interior, corroboration"),
    "puhistphot/515": (["interior: president's office (about 1948): vertical dark wood panelling, framed pictures"], "interior, estimated"),
}
for k, v in em.items():
    faces, kind = ea_notes[k]
    info = v["info"]
    rights = info.get("rights") or ("Courtesy of University News Service" if "News Service" in (info.get("descri") or "") else "not stated")
    entries.append({"id": "earchives:" + k, "provider": "Purdue University Libraries, Karnes Archives and Special Collections (e-Archives)",
                    "url": v["item_url"], "author": "Purdue University Libraries / University News Service",
                    "license": rights + " (analysis only; image kept in the cache, not committed)", "retrieved": RET,
                    "captured": info.get("date"), "title": info.get("title"), "description": (info.get("descri") or "")[:200],
                    "faces_or_spaces": faces, "evidence_type": kind,
                    "local_path": None, "full_size_cache": os.path.join(CACHE, v["local"])})

sv = [
    ("streetview_southeast_rear_oblique_2019", ["SW rear: SE rear pavilion (pilasters, 3 bays, limestone ground storey)", "rear centre (window counts per floor)", "rear central projection and pediment", "SE end face edge"], (-14.3, -44.8), 29.33),
    ("streetview_front_southeast_oblique_2017", ["SE end face (partly behind a tree)", "SE front pavilion", "front roof"], (-36.4, 26.7), 300.0),
    ("streetview_northwest_rear_oblique_2009", ["NW end face", "NW rear pavilion"], (75.3, -37.2), 102.4),
    ("streetview_rear_northwest_context_2009", ["rear and Elliott connector context"], (67.6, -42.6), None),
    ("streetview_northwest_distant_2009", ["NW end, distant"], (117.2, -28.9), None),
    ("streetview_south_approach_2019", ["SW rear and SE end from the south approach"], (-20.1, -64.7), 30.0),
    ("maps_front_stairs_tyler_2013", ["grand stair and portico from the plaza"], (21.1, 31.6), 155.98),
]
for name, faces, xy, hd in sv:
    txt = open(os.path.join(WC, DOS, name + ".txt"), encoding="utf-8", errors="replace").read()
    m = re.search(r"@(-?\d+\.\d+),(-?\d+\.\d+),[^h]*?([\d.]+)h", txt)
    dm = re.search(r"text ((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{4})", txt)
    if m:
        xy = local_xy(float(m.group(1)), float(m.group(2)))
    entries.append({"id": "dossier:" + name, "provider": "Google Maps Street View page (public web page captured by the first-pass dossier agent; this repo's dossier)",
                    "url": None, "author": "Google / contributors", "license": "Google Maps terms (reference only, already in the repo dossier)",
                    "retrieved": "dossier (first pass)", "captured": dm.group(1) if dm else None,
                    "faces_or_spaces": faces, "evidence_type": "estimated",
                    "camera_local_xy": r2(xy), "camera_uv": r2(uv(*xy)), "heading_deg": hd,
                    "camera_gps": [float(m.group(1)), float(m.group(2))] if m else None,
                    "local_path": DOS + "/" + name + ".png", "metadata_path": DOS + "/" + name + ".txt"})
for name in ["maps_2015_rejected_context", "maps_northwest_rejected_interior", "maps_southeast_rejected_tower", "maps_north_no_imagery"]:
    entries.append({"id": "dossier:" + name, "provider": "dossier note", "url": None, "license": "n/a", "retrieved": "dossier (first pass)",
                    "faces_or_spaces": ["rejected or empty capture (see note)"], "evidence_type": "excluded", "local_path": DOS + "/" + name + ".txt"})

other = [
    ("gis:purdue_footprint", "Purdue University GIS building footprints (FID 618, Hovde Hall)", None, "Purdue GIS open data", ["footprint outline (145 vertices)", "level attributes B/G/F01/F02/F03/R"], "measured", DOS + "/purdue_footprint.json"),
    ("lidar:in2018_29951885_12", "Indiana statewide LiDAR 2018 (IndianaMap / USGS 3DEP COPC tile in2018_29951885_12)", None, "public domain (government data)", ["grade", "eave and cornice height", "hip slopes and deck height", "cross gable ridge and acroteria", "rooftop units"], "measured", DOS + "/in2018_29951885_12.copc.metadata.json"),
    ("esri:world_imagery", "Esri World Imagery tiles (tools/tiles.py)", None, "Esri terms (reference)", ["roof plan: two grey decks divided by the red-tile cross gable", "hip ends", "rooftop units"], "measured (plan positions)", DOS + "/aerial_world_imagery.png"),
    ("web:mahlmann_aerials", "Mahlmann aerial photographs page (dossier)", None, "reference only", ["oblique aerial of the mall and roofs"], "estimated", DOS + "/mahlmann_aerial_mall.jpg"),
    ("purdue:2015_front", "Purdue University web page photo (dossier)", None, "Purdue University (reference only)", ["NE front"], "corroboration", DOS + "/purdue_2015_front.jpg"),
    ("purdue:flowers", "Purdue University web page photo (dossier)", None, "Purdue University (reference only)", ["NE front with planting"], "corroboration", DOS + "/purdue_flowers.jpg"),
    ("purdue:2025_news", "Purdue news page (dossier)", None, "Purdue University", ["context: building use (President's Office, Board of Trustees office)"], "interior use", DOS + "/purdue_2025_news.html"),
    ("purdue:convocations_directions", "Purdue Convocations directions page (dossier)", None, "Purdue University", ["context: site and access"], "corroboration", DOS + "/purdue_convos_directions.html"),
]
for i, prov, url, lic, faces, kind, lp in other:
    entries.append({"id": i, "provider": prov, "url": url, "license": lic, "retrieved": "dossier (first pass) / re-analysed " + RET,
                    "faces_or_spaces": faces, "evidence_type": kind, "local_path": lp})

json.dump({"building_id": "hovde_hall", "generated": RET, "frames": {
    "local": "metres, +X east, +Y north, origin at manifest placement (-49.8027, 78.2442)",
    "uv": "u = (x,y).(-0.6334,0.7738) along the long axis toward NW; v = (x,y).(0.7738,0.6334) toward the NE front"},
    "entries": entries}, open(os.path.join(OUT, "reference_index.json"), "w", encoding="utf-8"), indent=1)
print(len(entries), "entries")
for e in entries:
    if e.get("camera_uv"):
        print(e["id"][:60], e.get("camera_uv"))
