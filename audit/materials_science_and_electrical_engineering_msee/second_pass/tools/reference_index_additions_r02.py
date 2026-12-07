"""r02 source entries for reference_index.json (idempotent: existing ids are replaced).

Run with plain Python from the working copy:
    python audit/materials_science_and_electrical_engineering_msee/second_pass/tools/reference_index_additions_r02.py
"""
import json
import os

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
REL_SP = "audit/materials_science_and_electrical_engineering_msee/second_pass"
SP = os.path.join(WC, REL_SP.replace("/", os.sep))
CACHE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\materials_science_and_electrical_engineering_msee"
IDX = os.path.join(SP, "reference_index.json")
EV6 = CACHE + r"\sources\evidence6"

NEW = [
    {
        "id": "EARCHIVES_PB315",
        "kind": "design drawings (two elevations, b&w, 1987), cache only",
        "url": "https://earchives.lib.purdue.edu/digital/collection/pbuildings/id/315 "
               "(image: https://earchives.lib.purdue.edu/iiif/2/pbuildings:315/full/full/0/default.jpg)",
        "provider": "Purdue University Libraries, Karnes Archives and Special Collections (e-Archives, Purdue Buildings and Campus Scenes, PPBUC00266)",
        "author": "unknown (architect's presentation drawings, sheet titled 'Addition To Electrical Engineering Building')",
        "license": "Copyright Purdue University Libraries. All rights reserved. Kept cache-only; facts recorded here.",
        "capture_date": "1987 (design stage; the as-built building opened 1988 and may differ in detail)",
        "retrieved": "2026-12-07",
        "shows": [
            "top elevation: the NE (Northwestern Avenue) face as designed: regular bay rhythm (counted on the zoomed crops, see the dossier NE schedule), three storeys of windows, hipped tile roof band, "
            "the centred three-part entrance portal (taller centre bay with dark glazed doors and clerestory, lower wings either side), "
            "and the two skybridges leaving the end walls at 2F level",
            "bottom elevation: the SW (Mall) face with the central arch and fanlight, matching the as-built M01 / DD19 photos",
            "386 x 510 px only: opening counts and the portal composition are legible; mullion detail and exact sizes are not",
        ],
        "viewpoint": "orthographic elevations (not registered; scaled to the GIS wall length 75.0 m)",
        "local_paths": [EV6 + r"\pb315_pbuildings_315_full.jpg (cache only)", EV6 + r"\pb315_zoom.jpg (cache only)",
                        EV6 + r"\pb315_zoom_1f.jpg (cache only)"],
        "use": "NE face opening schedule (counts and rhythm per floor) and the NE entrance portal composition; portal "
               "depth and width cross-checked with LIDAR_NE_PORTAL. Design-stage evidence, labelled as such.",
        "files": [],
    },
    {
        "id": "EARCHIVES_PB1137",
        "kind": "photograph (interior, looking out), cache only",
        "url": "https://earchives.lib.purdue.edu/digital/collection/pbuildings/id/1137 "
               "(image: https://earchives.lib.purdue.edu/iiif/2/pbuildings:1137/full/full/0/default.jpg)",
        "provider": "Purdue University Libraries, Karnes Archives and Special Collections (e-Archives, PPBUC01797; courtesy University News Service)",
        "author": "Purdue University News Service",
        "license": "no licence stated ('Courtesy Purdue University Libraries, Archives and Special Collections'); kept cache-only",
        "capture_date": "undated (late 1980s / early 1990s: young trees on the Mall, Engineering Fountain present)",
        "retrieved": "2026-12-07",
        "shows": [
            "the SW arch fanlight seen from inside the building, looking SW across the Engineering Mall to Hovde Hall",
            "fanlight tracery: semicircle with a horizontal bar at the springing, a central vertical bar, two concentric inner "
            "arcs (about 0.43 R and 0.30 R), a small hub at the base centre and two radial bars at 45 deg",
            "deep dark interior reveal around the fanlight; the camera height suggests the 2F level of the two-storey atrium",
        ],
        "viewpoint": "inside the Max W. Brown atrium, about on the arch axis (X'' ~ 0), 2F gallery height, heading ~231 deg (SW)",
        "local_paths": [EV6 + r"\pb1137_pbuildings_1137_full.jpg (cache only)"],
        "use": "Fanlight tracery pattern (builder fanlight()) and the two-storey atrium behind the arch (interior evidence).",
        "files": [],
    },
    {
        "id": "LIDAR_NE_PORTAL",
        "kind": "derived data (LiDAR point analysis)",
        "url": "derived from LIDAR2018 (Indiana statewide LiDAR tiles in the cache) by tools/lidar_ne_portal.py and lidar_ne_portal2.py",
        "provider": "this repository (Rossen second-pass agent)",
        "author": "Rossen second-pass agent",
        "license": "derived from public-domain LiDAR",
        "capture_date": "2018 (LiDAR)",
        "retrieved": "2026-12-07",
        "shows": [
            "a projecting entrance portal on the NE face, centred on the long axis: centre block projects ~1.10 m over a "
            "half-width of ~4.45 m, lower wings project ~0.60 m out to a half-width of ~7.90 m (+-0.3 m, point spacing)",
            "portal head heights are not resolved by the point spacing; they come from the pb315 elevation, scaled (estimate)",
        ],
        "viewpoint": "overhead point cloud",
        "local_paths": [REL_SP + "/tools/lidar_ne_portal.py", REL_SP + "/tools/lidar_ne_portal2.py"],
        "use": "Position, width and projection of the NE portal (as built), confirming the design-stage pb315 portal.",
        "files": [],
    },
]


def main():
    idx = json.load(open(IDX, encoding="utf-8"))
    refs = idx["references"]
    ids = {e["id"] for e in NEW}
    refs[:] = [r for r in refs if r.get("id") not in ids] + NEW
    idx["updated"] = "2026-12-07"
    with open(IDX, "w", encoding="utf-8") as fh:
        json.dump(idx, fh, indent=1, ensure_ascii=False)
    print("reference_index.json: %d entries (%s)" % (len(refs), ", ".join(r["id"] for r in refs)))


if __name__ == "__main__":
    main()
