"""Add research round 2 (REA site plan, Gateway context) to reference_index.json and make source snapshots.
Run once from the working copy: python audit/knoy_hall/second_pass/tools/add_research2.py
"""
import json, os
from PIL import Image

WC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
SP = os.path.join(WC, "audit", "knoy_hall", "second_pass")
FULL = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\knoy_hall\research2\full"

SNAPS = [("c62_knoy.jpg", "rea_gateway_site_plan_knoy_crop.jpg"),
         ("c62_legend.jpg", "rea_gateway_site_plan_legend.jpg"),
         ("c44_win.jpg", "bsa_dudley_highbay_window_view_brick_neighbour.jpg")]
for src, dst in SNAPS:
    im = Image.open(os.path.join(FULL, src)).convert("RGB")
    s = min(1.0, 1600.0 / max(im.size))
    if s < 1.0:
        im = im.resize((int(im.size[0] * s), int(im.size[1] * s)), Image.LANCZOS)
    out = os.path.join(SP, "sources", dst)
    im.save(out, "JPEG", quality=88)
    print("snapshot", out, im.size, os.path.getsize(out))

ri_path = os.path.join(SP, "reference_index.json")
ri = json.load(open(ri_path, encoding="utf-8"))
ids = {s["id"] for s in ri["sources"]}
new = [
 {"id": "rea_gateway_site_plan",
  "title": "REA (Rundell Ernstberger Associates) Gateway Complex landscape site plan, labels 'KNOY HALL (BUILDING INDEX #T-5)'",
  "provider": "Rundell Ernstberger Associates (landscape architect) project page",
  "page_url": "https://www.reasite.com/projects/gateway-bldg-purdue",
  "image_url": "https://cdn.prod.website-files.com/60e86456955487486ef5835e/618bf1121c7fde50c150ed92_PU%20Gateway%20Bldg_web01.JPG",
  "author_license": "REA; rights reserved; reference only",
  "retrieval_date": "2026-12-07", "capture_date": "design drawing c. 2019-2021",
  "shows": ["Knoy plan outline in context: straight west face with the small rotated NW tower bump, NE notch/terrace, east ENT notch with main entrance, flat south face",
            "'02 KNOY Access' door markers on the west face near the NW end (local y about +25..+28), on the west face near the SW end (local y about -29) and at the east ENT notch (main entrance)",
            "Gateway N-S wing (Dudley) west of Knoy across '06 Bike/Ped/Service Drive' and '07 Service Area' (about 10-12 m); Gateway E-W wing (Lambertus) south of Knoy across '09 Outdoor Working Area' (about 12 m); Potter further west, Electrical Engineering north, Brown Lab south"],
  "viewpoint": {"type": "plan", "scale_note": "about 11.46 px/m in the 2x crop; west face about 72 m (ring v26-v9 71.4 m)"},
  "local_path": "audit/knoy_hall/second_pass/sources/rea_gateway_site_plan_knoy_crop.jpg; audit/knoy_hall/second_pass/sources/rea_gateway_site_plan_legend.jpg",
  "measured_or_estimated": "plan positions scaled (about +/-1.5 m); door marker positions approximate"},
 {"id": "polytechnic_gateway_dedication_2023",
  "title": "Purdue Polytechnic news: Dudley and Lambertus halls Gateway Complex dedication (2023)",
  "provider": "Purdue Polytechnic Institute",
  "page_url": "https://polytechnic.purdue.edu/newsroom/dudley-lambertus-halls-gateway-complex-dedication-signals-kinship-between-polytechnic",
  "image_url": "https://polytechnic.purdue.edu/sites/default/files/styles/featured_image/public/article-images/Gateway-dedication-wide-featured.png?itok=z9vbETB1",
  "author_license": "Purdue University; reference only", "retrieval_date": "2026-12-07", "capture_date": "2023-04",
  "shows": ["text: Michael Golden Laboratories' eastern part (Michael Golden Hall) was removed in 1982 and replaced by Knoy Hall; MGL and the Nuclear Engineering Building were demolished from 2020 for the Gateway Complex (dedicated 2023-04-14)",
            "photo: Gateway brick wing with cylindrical brick tower (NOT Knoy)"],
  "viewpoint": None, "local_path": "cache only (research2/full/04.png)",
  "measured_or_estimated": "historical context (text)"},
 {"id": "ie_mgl_history_2019",
  "title": "Purdue IE news 2019 'MGL history' (Michael Golden Laboratories)",
  "provider": "Purdue School of Industrial Engineering",
  "page_url": "https://engineering.purdue.edu/IE/news/2019/mgl-history",
  "author_license": "Purdue University; reference only", "retrieval_date": "2026-12-07",
  "shows": ["text: Michael Golden Hall removed 1982, replaced by Knoy; MGL demolition for the Gateway project; initial Gateway rendering (gateway-initial.jpg)"],
  "viewpoint": None, "local_path": "cache only (research2/full/23.jpg)",
  "measured_or_estimated": "historical context (text)"},
 {"id": "bsa_dudley_highbay_44",
  "title": "BSA LifeStructures Dudley Hall high-bay lab photo (window view of a neighbouring brick building)",
  "provider": "BSA LifeStructures project page",
  "page_url": "https://www.bsadesign.com/project/dudley-hall-and-lambertus-hall/",
  "image_url": "https://www.bsadesign.com/wp-content/uploads/2022/12/03590127_01A_N248_websitefull.jpg",
  "author_license": "BSA LifeStructures; rights reserved; reference only", "retrieval_date": "2026-12-07", "capture_date": "2022",
  "shows": ["through a Dudley window: a red-brown brick building about 10-15 m away with two continuous ribbon windows (light/bronze frames, one open hopper sash) and deep brick spandrels; position and distance are consistent with Knoy's west face across the service drive, but the building is NOT identified in the source"],
  "viewpoint": {"note": "from inside the Gateway N-S wing looking east (inferred, unconfirmed)"},
  "local_path": "audit/knoy_hall/second_pass/sources/bsa_dudley_highbay_window_view_brick_neighbour.jpg",
  "measured_or_estimated": "UNCONFIRMED identity; used only as weak support for ribbon windows with operable hopper sashes on the west face"},
 {"id": "purdue_today_2022q3_construction",
  "title": "Purdue Today 2022 Q3: projects continue to transform campus",
  "provider": "Purdue University News", "page_url": "https://www.purdue.edu/newsroom/archive/purduetoday/releases/2022/Q3/projects-continue-to-transform-west-lafayette-campus-as-new-academic-year-gets-underway.html",
  "author_license": "Purdue University; reference only", "retrieval_date": "2026-12-07",
  "shows": ["text: 'Pedestrians and bicyclists can access Knoy Hall of Technology from Northwestern Avenue' (west-side access during Gateway construction)"],
  "viewpoint": None, "local_path": "cache only", "measured_or_estimated": "context (text)"},
 {"id": "bsa_brickworks_gateway_context",
  "title": "Gateway Complex photos and renderings (BSA LifeStructures 36/37/45; Brickworks 55/56; REA gallery 61/63-66; Purdue 06/21)",
  "provider": "BSA LifeStructures, Brickworks Supply, REA, Purdue News",
  "page_url": "https://www.bsadesign.com/project/dudley-hall-and-lambertus-hall/; https://www.brickworkssupply.com/inspiration-resources/articles/purdue-university-dudley-hall-lambertus-hall; https://www.reasite.com/projects/gateway-bldg-purdue",
  "author_license": "rights reserved; reference only", "retrieval_date": "2026-12-07",
  "shows": ["the neighbouring Gateway buildings only (brick wings, cylindrical brick tower, dark roofs); none shows a usable view of Knoy's S, W, N or NW faces"],
  "viewpoint": None, "local_path": "cache only (research2/full, research2/sheet_00..05.jpg)",
  "measured_or_estimated": "context only"},
]
for s in new:
    if s["id"] not in ids:
        ri["sources"].append(s)
ri["searches_without_usable_results"].append(
    {"where": "search_web + page scraping round 2 (Purdue News/Today, Polytechnic, IE, BSA, Brickworks, REA, Flickr-style pages): 72 candidate images reviewed on contact sheets",
     "date": "2026-12-07", "result": "site plan and history found; no photo of Knoy's S, W, N or NW faces (only the Gateway neighbours)"})
ri["coverage_gap"] = ("No public photos of the south (S), west (W3, W_3_4, W_8_9), north-west (NW_13_14, tower) or north faces were found after two research rounds "
    "(72 more candidates reviewed 2026-12-07); those opening schedules are estimates continuing the documented east-side ribbon-window system, constrained by plan room widths "
    "(Gateway p24), LiDAR/ortho massing, the REA site plan door markers and one unconfirmed window view (bsa_dudley_highbay_44).")
ri["compiled"] = "2026-12-07 (round 2 added)"
json.dump(ri, open(ri_path, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
print("reference_index sources:", len(ri["sources"]))
