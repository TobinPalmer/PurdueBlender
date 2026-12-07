import hashlib, json, os
W = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
C = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\materials_science_and_electrical_engineering_msee"
BID = "materials_science_and_electrical_engineering_msee"
RS = f"research/second_pass/buildings/{BID}/sources/"
AS = f"audit/{BID}/second_pass/sources/"
RD = f"research/second_pass/buildings/{BID}/data/lidar/"
RET = "2026-12-07"

def sha(p):
    full = p if os.path.isabs(p) else os.path.join(W, p)
    if not os.path.isfile(full):
        return None, None
    b = open(full, "rb").read()
    return hashlib.sha256(b).hexdigest(), len(b)

refs = [
 dict(id="M01", kind="photo", url="https://commons.wikimedia.org/wiki/File:Material_Science_and_Electrical_Engineering_Building,_Purdue_University_(2007).jpg",
      provider="Wikimedia Commons", author="Jainrajat11", license="CC BY-SA 3.0 (GFDL notice retained)", capture_date="2007-11-23 (EXIF)", retrieved="2026-10-29 (first pass); re-inspected 2026-12-07",
      shows=["SW (Mall/fountain) long facade, full width, frontal", "18-bay rhythm on 2nd and 3rd floors", "central half-round arch and tall bays 8/11", "pale stone sill bands, window ears", "modillion cornice in shadow, red tile hipped roof band", "SW stair/walkway with pineapple piers (site, not asset)"],
      viewpoint="On the Mall axis walkway SW of the facade centre, about 85-100 m from the wall, eye height ~1.6 m, heading ~51 deg true (NE, square to the facade); normal lens. Trees hide most of the ground floor.",
      local_paths=[RS + "MSEE_jainrajat11_2007.jpg", AS + "M01_center_ruler_measure.jpg", AS + "M01_right_ruler_measure.jpg"],
      use="Primary measurement source: bay count, bay spacing, end-piece width, band/sill/head/eave heights (photo scale 15.07 px/m vertical, 14.66 px/m horizontal at the facade plane, anchored to the 75.0 m GIS facade length)."),
 dict(id="M03", kind="photo", url="https://commons.wikimedia.org/wiki/File:Engineeringmallentrance.jpg", provider="Wikimedia Commons (from Flickr)", author="English106", license="CC BY 2.0",
      capture_date="2010-02-14", retrieved="2026-10-29", shows=["Engineering Mall entrance arch context; MSEE not usable"], viewpoint="Far axial view along the Engineering Mall; MSEE identity at the far end not registered.",
      local_paths=[RS + "engineering_mall_entrance_english106_2010.jpg"], use="Context only; no schedule taken from it."),
 dict(id="M04", kind="photo", url="https://engineering.purdue.edu/~ips/photos/msee_rear.jpg (embedded on https://engineering.purdue.edu/~ips/visit.html)", provider="Purdue VIPER laboratory web page",
      author="not stated", license="not stated (kept in cache only, not committed)", capture_date="unknown (leaf-on season; pre-2019 doors)", retrieved=RET,
      shows=["SW entrance close-up: half-round arch fanlight muntin pattern (transom at springing, centre bar, two radials, two inner concentric rings)", "tall glazed bays 8 and 11 with transom", "3 glazed GF entrance openings under the arch with pale impost blocks", "GF doors in bays 8/11", "eared stone lintels over GF windows", "entrance stair with central handrail, brick cheek walls, stone piers with pineapple finials", "planting beds with brick walls"],
      viewpoint="On the SW plaza ~20-25 m from the entrance, eye height ~1.6 m, heading ~51 deg (NE), looking at bays 6-13.",
      local_paths=[C + r"\refs\M04_VIPER_msee_rear.jpg"], use="Detail source for the arch, entrance and tall bays; confirms SW ground-floor opening types near the centre."),
 dict(id="M05", kind="photo", url="Daniel Klass Purdue 2013 gallery (page snapshot " + RS + "Daniel_Klass_Purdue_2013_gallery.html), image DSC0214", provider="photographer web gallery",
      author="Daniel Klass", license="not stated (kept in cache only, not committed)", capture_date="2013 (gallery date)", retrieved="2026-12-07",
      shows=["SW facade oblique from the W/NW end", "18-bay count independently confirmed", "ground-floor opening pattern (paired 4-light openings under eared lintels, single end windows)", "NW end corner and roof hip"],
      viewpoint="On the Mall lawn W of the facade, ~60-80 m from the W corner, eye height ~1.6 m, heading ~70-80 deg (ENE), oblique to the SW facade.",
      local_paths=[C + r"\refs\M05_DanielKlass_2013_DSC0214.jpg", C + r"\refs\view\M05_DanielKlass_2013_DSC0214_1600.jpg", C + r"\refs\view\M05_gf_left.jpg", C + r"\refs\view\M05_gf_mid.jpg", C + r"\refs\view\M05_gf_right.jpg"],
      use="Second independent count of the SW bays and the ground-floor schedule."),
 dict(id="DD19", kind="photo", url="https://commons.wikimedia.org/wiki/File:Purdue_University,_West_Lafayette,_Indiana,_Estados_Unidos,_2012-10-15,_DD_19.jpg",
      provider="Wikimedia Commons", author="Diego Delso", license="CC BY-SA 3.0", capture_date="2012-10-15", retrieved=RET,
      shows=["SW facade frontal behind the Engineering Fountain", "hipped roof ends at both short sides (red tile)", "window ears and both sill bands", "Physics (left) and EE (right) context"],
      viewpoint="Engineering Fountain plaza, ~120-140 m SW of the facade, eye height ~1.6 m, heading ~51 deg (NE).", local_paths=[AS + "DD19_DiegoDelso_2012-10-15_1600.jpg"],
      use="Roof hip geometry and the overall silhouette; corroborates M01 bands and ears."),
 dict(id="DD26_DD27_Herzog2016_Amerique2009_ChrisLight2005", kind="photo (negative result)", url="Commons: DD_26, DD_27 (Diego Delso 2012-10-15), Engineering_Fountain_Purdue_University_2016_01 and Physics_Building_Purdue_University_2016_01 (Julian Herzog), Purdue_Engineering_Fountain.JPG (Amerique 2009), Purdue_University_Engineering_Quad_Fountain.JPG (Chris Light)",
      provider="Wikimedia Commons", author="various", license="CC BY-SA / CC BY (per file page)", capture_date="2005-2016", retrieved=RET,
      shows=["MSEE not visible or not usable (other buildings / fountain only)"], viewpoint="various", local_paths=[C + r"\refs\commons2000"], use="Inspected; no MSEE evidence."),
 dict(id="ECN_EXT", kind="photo", url="https://engineering.purdue.edu/ECN/AboutUs/History/MSEE/msee", provider="Purdue ECN", author="not stated", license="not stated",
      capture_date="unknown", retrieved="2026-10-29", shows=["SW centre facade (same composition as M01)"], viewpoint="as M01", local_paths=[RS + "ECN_MSEE_exterior.jpg"], use="Corroboration only (200x150)."),
 dict(id="ECN_HALL", kind="interior photo", url="https://engineering.purdue.edu/ECN/AboutUs/History/MSEE/mseeHall", provider="Purdue ECN history page", author="not stated", license="not stated (cache only)",
      capture_date="unknown (pre-2014)", retrieved=RET, shows=["typical double-loaded corridor: cream walls, light glossy resilient floor, lay-in ceiling with 2x4 troffers, wood doors with narrow vision panels in steel frames"],
      viewpoint="1st-floor ECN corridor (104/150 hallway per page text), eye height", local_paths=[C + r"\refs\interior\ECN_mseeHall.jpg"], use="Corridor finish and ceiling type."),
 dict(id="ECE2019_BROWN", kind="interior photo", url="https://engineering.purdue.edu/ECE/News/2019/msee-building-opens-two-new-spaces-for-students/brown.jpg", provider="Purdue Elmore Family School of ECE news (2019-11-26)",
      author="Purdue ECE (photographer not stated)", license="not stated (cache only)", capture_date="2019-11 (dedication)", retrieved=RET,
      shows=["Max W. Brown Atrium (1st floor): blue-grey painted wall with metal letters, pale limestone-look wainscot/base, beige stone band, dark ceiling with linear LED strips", "stone-clad stair balustrade with stainless handrail", "glass-fronted cafe with wood-lined interior at the atrium edge"],
      viewpoint="Inside the atrium, eye height, facing an inner (NE) wall", local_paths=[C + r"\refs\interior\ECE2019_brown_atrium.jpg", C + r"\refs\view\ECE2019_brown_atrium_1600.jpg"], use="Atrium finishes and features."),
 dict(id="ECE2019_RICE", kind="interior photo", url="https://engineering.purdue.edu/ECE/News/2019/msee-building-opens-two-new-spaces-for-students/rice.jpg", provider="Purdue Elmore Family School of ECE news (2019-11-26)",
      author="Purdue ECE (photographer not stated)", license="not stated (cache only)", capture_date="2019-11", retrieved=RET,
      shows=["Bill and Shirley Rice Design Studio (MSEE 190, converted 1st-floor computer lab near the atrium): charcoal walls, maroon upper band with letters, wood double door, white tables in rows, grey chairs, red lounge chairs, grey carpet tile, high ceiling"],
      viewpoint="Inside the studio, eye height", local_paths=[C + r"\refs\interior\ECE2019_rice_studio.jpg", C + r"\refs\view\ECE2019_rice_studio_1600.jpg"], use="Signature room finishes and furniture."),
 dict(id="ECE2019_TEXT", kind="text", url="https://engineering.purdue.edu/ECE/News/2019/msee-building-opens-two-new-spaces-for-students", provider="Purdue ECE news", author="Purdue ECE", license="n/a (snapshot)", capture_date="2019-11-26", retrieved="2026-10-29",
      shows=["Brown Atrium renovated Aug-Nov 2019; Rice Design Studio is a converted and expanded first-floor computer lab near the atrium"], viewpoint="n/a", local_paths=[RS + "ECE_MSEE_atrium_renovation_2019.html"], use="Interior programme."),
 dict(id="IMPRINTS2018", kind="text", url="https://engineering.purdue.edu/Imprints/fall-2018/materials-and-electrical-engineering-atrium-gets-a-major-upgrade", provider="Purdue College of Engineering Imprints", author="Purdue Engineering", license="n/a (snapshot)", capture_date="Fall 2018", retrieved="2026-10-29",
      shows=["MSEE completed 1989; large open atrium with views toward the Purdue Mall; first-floor student commons; ECE advising and administrative offices on the 1st floor"], viewpoint="n/a", local_paths=[RS + "ECE_MSEE_atrium_upgrade_2018.html"], use="Atrium position (Mall side, behind the arch) and 1st-floor programme."),
 dict(id="ECN_TEXT", kind="text", url="https://engineering.purdue.edu/ECN/AboutUs/History/MSEE", provider="Purdue ECN", author="Purdue ECN", license="n/a (snapshot)", capture_date="page modified 2014-03-18", retrieved="2026-10-29",
      shows=["ECN central staff on the 1st floor (104 and 150 hallways); moved in 1988"], viewpoint="n/a", local_paths=[RS + "ECN_MSEE_history_page.html"], use="Room-number/hallway evidence for the 1st floor."),
 dict(id="BEP", kind="document", url="https://engineering.purdue.edu/ECE/Safety/MSEE_BEP_12-3-13.pdf ; https://engineering.purdue.edu/MSE/research/safety/BuildingEmergencyPlan.pdf", provider="Purdue ECE / MSE", author="Purdue", license="n/a", capture_date="2013-12-03 / undated", retrieved="2026-10-29",
      shows=["no floor plans (Attachment 2 missing); campus assembly map only"], viewpoint="n/a", local_paths=[RS + "MSEE_building_emergency_plan_2013.pdf", RS + "MSEE_building_emergency_plan_web_version.pdf"], use="Negative result for plans."),
 dict(id="REGISTRAR_B012", kind="search lead", url="https://www.purdue.edu/registrar/calendars/classrooms/index.html (Purdue classroom database, via search_web summary)", provider="Purdue Office of the Registrar", author="Purdue", license="n/a", capture_date="unknown", retrieved=RET,
      shows=["MSEE B012: 96 fixed tiered stations, 24 ft whiteboard, dual projection (search summary; the database page itself was not opened)"], viewpoint="n/a", local_paths=[], use="Lead for the basement lecture hall size (estimate status)."),
 dict(id="GIS_FID646", kind="GIS", url="Purdue BuildingShapes FeatureServer, FID 646", provider="Purdue GIS", author="Purdue", license="public service", capture_date="snapshot 2026-10-29", retrieved="2026-10-29",
      shows=["footprint polygon (4 vertices, 75.0 x 34.7 m rotated rectangle)", "Elevation 624.8 ft (ground at NE side)", "floor heights F02 +6.31, F03 +10.79, R +15.27 above G"], viewpoint="plan", local_paths=[RS + "Purdue_BuildingShapes_FID646_feature_snapshot.json"], use="Footprint (kept exactly) and storey heights."),
 dict(id="LIDAR2018", kind="point cloud", url="Indiana statewide LiDAR 2018 (IndianaMap / USGS 3DEP), tile in2018_30001885_12", provider="State of Indiana / USGS", author="State of Indiana", license="public domain", capture_date="2018-04-20", retrieved="2026-12-07",
      shows=["roof: perimeter hipped tile band ~24-25 deg, eave ~206.6 m NAVD88 (~15.45 m above the SW terrace), ridge ring 209.86 m (~18.73 m), flat deck ~15.42 m, two penthouses (~19.7 m), stacks and units", "grades around the building"],
      viewpoint="overhead", local_paths=[RD + "in2018_30001885_12.msee_clip.laz", RD + "lidar_analysis.json", RD + "lidar_hmax_building_frame.png", RD + "profiles.txt", RD + "rooftop_objects.json"],
      use="Absolute heights, roof geometry and rooftop equipment. CRS NAD83(HARN) Indiana West ftUS; NAVD88 (Geoid12B) ftUS; converted to metres; shift to GIS frame: x-0.76, y+1.25 m."),
 dict(id="ESRI_Z18_Z20", kind="orthophoto", url="Esri World Imagery tiles z18 and z20 (tools/tiles.py)", provider="Esri, Maxar and partners", author="Esri", license="Esri terms (reference use)", capture_date="unknown (current mosaic)", retrieved="2026-12-07",
      shows=["roof plan: perimeter red tile band, flat grey centre deck, penthouses and units; skybridge toward EE; SW stair and planters"], viewpoint="overhead", local_paths=[AS + "esri_aerial_context_z18.jpg", AS + "esri_aerial_msee_z20.jpg"], use="Roof plan and connections."),
]
for r in refs:
    hs = []
    for p in r["local_paths"]:
        h, n = sha(p)
        hs.append({"path": p, "sha256": h, "bytes": n})
    r["files"] = hs
out = {"building_id": BID, "updated": RET, "notes": "Viewpoint headings are true-north degrees; the building frame is u=(-0.632,0.775) along the long axis (NW) and v=(0.775,0.632) across it (NE); the SW facade faces heading ~231 deg. Cache paths are outside git (unlicensed images are not committed).", "references": refs}
json.dump(out, open(os.path.join(W, f"audit/{BID}/second_pass/reference_index.json"), "w", encoding="utf-8"), indent=1)
print("ok", len(refs))

