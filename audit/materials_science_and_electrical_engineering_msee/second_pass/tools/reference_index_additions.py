"""Add the second-pass source entries to reference_index.json (idempotent: existing ids are replaced).

Run with plain Python from the working copy:
    python audit/materials_science_and_electrical_engineering_msee/second_pass/tools/reference_index_additions.py
"""
import hashlib
import json
import math
import os
import shutil

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
REL_SP = "audit/materials_science_and_electrical_engineering_msee/second_pass"
SP = os.path.join(WC, REL_SP.replace("/", os.sep))
CACHE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\materials_science_and_electrical_engineering_msee"
IDX = os.path.join(SP, "reference_index.json")

# local tangent frame used by tools/gis_query.py (ring centre of the GIS footprint)
RING = [(-86.9131066, 40.4295078), (-86.9127908, 40.4297059), (-86.9122319, 40.4291827), (-86.9125476, 40.4289843)]
CLON = sum(p[0] for p in RING) / 4
CLAT = sum(p[1] for p in RING) / 4
MX = 111320.0 * math.cos(math.radians(CLAT))
MY = 110574.0
A = (0.63204, -0.77481)   # X'' (long axis, + toward the SE end)
B = (0.77237, 0.63501)    # Y'  (across, + toward the NE face)


def fpp(lon, lat):
    x = (lon - CLON) * MX
    y = (lat - CLAT) * MY
    return round(x * A[0] + y * A[1], 1), round(x * B[0] + y * B[1], 1)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def files_for(paths):
    out = []
    for p in paths:
        full = p if os.path.isabs(p) else os.path.join(WC, p.replace("/", os.sep))
        if os.path.isfile(full):
            out.append({"path": p, "sha256": sha(full), "bytes": os.path.getsize(full)})
        else:
            out.append({"path": p, "sha256": None, "bytes": None, "missing": True})
    return out


def main():
    idx = json.load(open(IDX, encoding="utf-8"))
    refs = idx["references"]
    os.makedirs(os.path.join(SP, "sources"), exist_ok=True)

    # 1. GIS accessible entries (public ArcGIS service; small JSON snapshot committed)
    src_ae = os.path.join(CACHE, "refs", "gis", "accessible_entries_near_MSEE.json")
    rel_ae = REL_SP + "/sources/gis_accessible_entries_near_MSEE_2026-12-07.json"
    shutil.copyfile(src_ae, os.path.join(WC, rel_ae.replace("/", os.sep)))
    ae = json.load(open(src_ae, encoding="utf-8"))
    pts = []
    for f in ae.get("features", []):
        nm = f["attributes"].get("Join_")
        g = f["geometry"]
        xx, yy = fpp(g["x"], g["y"])
        pts.append({"name": nm, "lon": round(g["x"], 7), "lat": round(g["y"], 7), "Xpp": xx, "Yp": yy})
    pts.sort(key=lambda p: p["name"])
    print("accessible entries (X'', Y'):")
    for p in pts:
        print("  %-6s %7.1f %7.1f" % (p["name"], p["Xpp"], p["Yp"]))

    # 2. current building-shape record (public ArcGIS service)
    src_bs = os.path.join(CACHE, "refs", "gis", "buildingshapes_MSEE_current.json")
    rel_bs = REL_SP + "/sources/gis_buildingshapes_MSEE_2026-12-07.json"
    if os.path.isfile(src_bs):
        shutil.copyfile(src_bs, os.path.join(WC, rel_bs.replace("/", os.sep)))

    roof_spec = None
    for cand in (REL_SP + "/roof_spec.json", REL_SP + "/tools/roof_spec.json",
                 "research/second_pass/buildings/materials_science_and_electrical_engineering_msee/data/lidar/roof_spec.json"):
        if os.path.isfile(os.path.join(WC, cand.replace("/", os.sep))):
            roof_spec = cand
            break

    ee_sv = "research/second_pass/buildings/electrical_engineering/sources/streetview_northwest_corner_2025.png"
    phys = "research/second_pass/buildings/physics_building/sources/purdue_physics_event_2022.jpg"
    cam = os.path.join(CACHE, "refs", "gis", "campus_map_MSEE.jpg")

    new = [
        {
            "id": "GIS_ACCESSIBLE_ENTRIES",
            "kind": "GIS",
            "url": "https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BldgAccessibleEntry_view/FeatureServer/0 (query: envelope around MSEE, outSR 4326)",
            "provider": "Purdue GIS (public ArcGIS Online service)",
            "author": "Purdue University",
            "license": "public service",
            "capture_date": "service snapshot 2026-12-07",
            "retrieved": "2026-12-07",
            "shows": [
                "accessible entrance points with building codes; positions converted to F'' with the GIS ring-centre tangent frame (layer precision ~2 m)",
                "MSEE1 NW end wall centre; MSEE4 SE end wall centre; MSEE2 NE face at bay 8 (X'' ~ -5.0)",
                "MSEE5 (NW wall, Y' ~ 6.6) and MSEE6 (SE wall, Y' ~ 9.3) on the skybridge lines, matching PHYS1 and EE3 at the far bridge ends",
                "no MSEE point at the SW arch entrance in this layer",
            ],
            "points_Fpp": pts,
            "viewpoint": "plan",
            "local_paths": [rel_ae],
            "use": "Supports the NE door position (bay 8), the end-wall centre doors and the skybridge Y' positions.",
            "files": files_for([rel_ae]),
        },
        {
            "id": "GIS_BUILDINGSHAPES_2026_12_07",
            "kind": "GIS",
            "url": "https://services1.arcgis.com/mLNdQKiKsj5Z5YMN/arcgis/rest/services/BuildingShapesZip4/FeatureServer/0/query?where=BLDG_ABBR='MSEE'",
            "provider": "Purdue GIS",
            "author": "Purdue University",
            "license": "public service",
            "capture_date": "service snapshot 2026-12-07",
            "retrieved": "2026-12-07",
            "shows": ["current MSEE footprint record (FIDs are not stable; query by BLDG_ABBR)", "same 4-vertex ring as GIS_FID646"],
            "viewpoint": "plan",
            "local_paths": [rel_bs],
            "use": "Re-check of the footprint and floor attributes used by the frame fit.",
            "files": files_for([rel_bs]),
        },
        {
            "id": "EE_SV2025",
            "kind": "Street View screenshot (cache-only licence status; file lives in the EE dossier, not copied)",
            "url": "Google Maps Street View, 499 Northwestern Ave, image capture Aug 2025 (screenshot in the Electrical Engineering dossier)",
            "provider": "Google Street View (via the public Maps interface)",
            "author": "Google",
            "license": "Google terms; not reusable, not copied into this building's folders",
            "capture_date": "2025-08",
            "retrieved": "2026-12-07 (read from the EE dossier)",
            "shows": [
                "EE-MSEE skybridge: glazed sides, dark frame, sloped metal roof, at 2F level",
                "MSEE NE corner region at the right edge: brick, pale stone band, deep dark eave",
                "no MSEE end-wall windows visible",
            ],
            "viewpoint": "Northwestern Ave, camera 40.4293465, -86.9120099 (F'' ~ 35.2, 43.4), height ~2.5 m, heading ~190 deg",
            "local_paths": [ee_sv],
            "use": "Skybridge type and level (site object); corroborates the eave and band treatment continuing onto the NE side.",
            "files": files_for([ee_sv]),
        },
        {
            "id": "PHYS_P2_2022",
            "kind": "photo (Physics dossier)",
            "url": "see the Physics building dossier (research/second_pass/buildings/physics_building/) for provenance",
            "provider": "Purdue (per the Physics dossier)",
            "author": "per the Physics dossier",
            "license": "per the Physics dossier; not copied",
            "capture_date": "2022 (file name)",
            "retrieved": "2026-12-07 (read from the Physics dossier)",
            "shows": ["Physics building along Northwestern Ave; at the left edge the Physics end of the Physics-MSEE skybridge (glazed, dark frame, on a pale stone pier)", "MSEE itself is not in frame"],
            "viewpoint": "Northwestern Ave near Physics; not registered",
            "local_paths": [phys],
            "use": "Bridge type only (site object).",
            "files": files_for([phys]),
        },
        {
            "id": "CAMPUS_MAP_PHOTO",
            "kind": "photo (cache only)",
            "url": "https://www.purdue.edu/campus-map/campus-buildings/MSEE.jpg",
            "provider": "Purdue campus map",
            "author": "Purdue University",
            "license": "not stated (cache only, not committed)",
            "capture_date": "unknown (leaf-on spring)",
            "retrieved": "2026-12-07",
            "shows": ["SW face centre from the Mall walkway: arch, fanlight, central bays, planters with stone piers; trees hide most bays", "350x225 px"],
            "viewpoint": "Mall walkway ~100-120 m SW of the facade centre, eye height, heading ~51 deg",
            "local_paths": [cam],
            "use": "Corroboration of the arch and entrance composition only.",
            "files": files_for([cam]),
        },
        {
            "id": "ARCHIVE_RECORD",
            "kind": "text",
            "url": "Purdue Archives historic-building record for MSEE (cited in the first-pass dossier; direct access returned HTTP 403 in this pass)",
            "provider": "Purdue University Archives and Special Collections",
            "author": "Purdue",
            "license": "n/a",
            "capture_date": "unknown",
            "retrieved": "2026-10-29 (first pass, via search summary)",
            "shows": ["built/opened 1988", "two-story glass atrium", "two pedestrian skyways toward Electrical Engineering and Physics"],
            "viewpoint": "n/a",
            "local_paths": [],
            "use": "Atrium height and the two skybridges (existence).",
            "files": [],
        },
        {
            "id": "EE_MSEE_STUDY_2014",
            "kind": "document (negative result)",
            "url": "2014 'EE-MSEE Study' (indexed in the Electrical Engineering dossier)",
            "provider": "Purdue",
            "author": "Purdue",
            "license": "n/a",
            "capture_date": "2014",
            "retrieved": "2026-10-29 (first pass)",
            "shows": ["interior renovation study inside the older Electrical Engineering building; no MSEE plans or elevations"],
            "viewpoint": "n/a",
            "local_paths": [],
            "use": "Excluded as MSEE evidence.",
            "files": [],
        },
        {
            "id": "REGISTRAR_B012",
            "kind": "official room data + seating-chart diagram",
            "url": "https://www.purdue.edu/registrar/faculty-staff/scheduling/seating-charts/msee-b012/ (listing: https://www.purdue.edu/registrar/location/west-lafayette/page/3/)",
            "provider": "Purdue University Office of the Registrar",
            "author": "Purdue",
            "license": "not openly licensed: facts recorded here, diagram kept cache-only",
            "capture_date": "current page (chart image uploaded 2026-07 per its URL path)",
            "retrieved": "2026-12-07",
            "shows": ["MSEE B012: 96 stations (9 left-handed), exam capacity 53, fixed seating, tiered floor, 22' AV screen, 24' whiteboard, two document cameras, hearing loop",
                      "seating chart: rows A-J with a middle aisle; left block 6 seats (rows H and I: 5, outermost omitted); right block 5 seats in rows C-I, 3 (aisle side) in row B, none in rows A and J; the 9 red (left-handed) seats are the aisle seats of the left block in rows A-I"],
            "viewpoint": "n/a (plan diagram without room outline or compass)",
            "local_paths": [CACHE + r"\sources\registrar\room_msee_b012_img0.png (cache only)"],
            "use": "Lecture-hall seat count, rows, aisle, entry gaps and AV equipment (r02). Room position, orientation and size remain estimates.",
            "files": [],
        },
    ]
    if roof_spec:
        new.append({
            "id": "ROOF_SPEC",
            "kind": "derived data",
            "url": "derived from LIDAR2018 and ESRI_Z18_Z20 by the second-pass agent",
            "provider": "this repository",
            "author": "Rossen second-pass agent",
            "license": "derived from public-domain LiDAR",
            "capture_date": "2018-04-20 (LiDAR)",
            "retrieved": "2026-12-07",
            "shows": ["roof dimensions used by the builder: hip band slope, ring height 18.69, deck 15.42, penthouse extents and tops 19.68, rooftop units"],
            "viewpoint": "overhead",
            "local_paths": [roof_spec],
            "use": "Roof geometry input.",
            "files": files_for([roof_spec]),
        })
    ids = {e["id"] for e in new}
    refs[:] = [r for r in refs if r.get("id") not in ids] + new
    idx["updated"] = "2026-12-07"
    with open(IDX, "w", encoding="utf-8") as fh:
        json.dump(idx, fh, indent=1, ensure_ascii=False)
    print("reference_index.json: %d entries (%s)" % (len(refs), ", ".join(r["id"] for r in refs)))
    missing = [f["path"] for e in new for f in e["files"] if f.get("missing")]
    print("missing files:", missing)


if __name__ == "__main__":
    main()
