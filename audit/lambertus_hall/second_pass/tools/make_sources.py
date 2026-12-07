# Build downscaled source snapshots + reference_index.json + viewpoint_log.json for lambertus_hall.
# Plain Python (PIL). Run from the working copy root.
import json, os, hashlib, shutil
from PIL import Image

WC = os.getcwd()
CACHE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\lambertus_hall"
OUT = os.path.join(WC, "audit", "lambertus_hall", "second_pass", "sources")
os.makedirs(OUT, exist_ok=True)
RES = "research/second_pass/buildings/lambertus_hall/sources/"
AUD = "audit/lambertus_hall/sources/"
D = "2026-12-07"

man = json.load(open(os.path.join(CACHE, "img_manifest.json"), encoding="utf-8"))
url_of = {m["file"]: m["url"] for m in man}

ENNEAD_PAGE = "https://ennead.com/work/purdue-university-dudley-and-lambertus-hall/"
BSA_PAGE = "https://www.bsadesign.com/projects/purdue-university-dudley-hall-and-lambertus-hall/"
BW_PAGE = "https://www.brickworkssupply.com/inspiration-resources/articles/purdue-university-dudley-hall-lambertus-hall"
SAFTI_PAGE = "https://safti.com/case-studies/fire-rated-glass-elevates-stairwell-design-at-purdue-university/"
PDF_URL = "https://www.bsadesign.com/wp-content/uploads/2023/02/03590127.00A-Dudley-Hall-and-Lambertus-Hall-Project-Story.pdf"

def snap(src, name, edge=1400, q=86):
    im = Image.open(src).convert("RGB")
    s = edge / max(im.size)
    if s < 1:
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    p = os.path.join(OUT, name)
    im.save(p, "JPEG", quality=q, optimize=True)
    return "audit/lambertus_hall/second_pass/sources/" + name

refs = []
def add(id_, kind, provider, url, author, local, faces, viewpoint, notes, capture="2022-2023 (post-completion) unless stated", page=None, design_intent=False):
    refs.append({"id": id_, "kind": kind, "provider": provider, "url": url, "page_url": page,
                 "author_license": author, "retrieved": D, "capture_date": capture,
                 "faces_features_spaces": faces, "viewpoint": viewpoint, "local_path": local,
                 "design_intent_only": design_intent, "notes": notes})

IMG = os.path.join(CACHE, "img")
ENN = "Ennead Architects project page; photo credit Jeff Goldberg/Esto or Aislinn Weidele per page; copyright holder; used here as reference only"
BSA = "BSA LifeStructures project page; copyright BSA LifeStructures/photographer; reference only"

# ---- exterior photos
add("ennead_ext_0007", "photo", "Ennead", url_of["ennead__Ennead-1922-Purdue-Gateway-01-FinalExtPhoto-0007_medium-1.jpg"], ENN,
    RES + "ennead_exterior_0007.jpg", ["west face S segment pier + LAMBERTUS HALL letters (left edge)", "hinge (Dudley) west glass box", "brick colour/bond"],
    "ground ~1.6 m, west of the hinge on the Engineering Mall, approx local (-50,-45), heading ~E-NE", "Key photo for the S pier, letters, brick.", page=ENNEAD_PAGE)
p = snap(os.path.join(CACHE, "crop_e0007_brick.jpg"), "crop_e0007_brick.jpg")
add("ennead_ext_0007_crop", "crop", "derived (Ennead 0007)", None, ENN, p, ["S pier brick, letters, coping"], "crop of ennead_ext_0007", "Crop for brick/letters.", page=ENNEAD_PAGE)
add("purdue_dedication_2023", "photo", "Purdue University News (dedication story)", "https://www.purdue.edu/newsroom/", "Purdue University photo (John O'Malley per page); reference only",
    RES + "purdue_dedication_2023.jpg", ["west face all three segments (oblique, wide angle)", "west bays: tall bay + L5 ribbon, brick bands, notches, piers", "LAMBERTUS HALL letters", "hinge"],
    "ground ~1.5 m, SW of the hinge, approx local (-28,-58), heading ~NNE (25-35 deg), very wide lens", "Key photo for west composition and lite counts. Page snapshot: research sources purdue_dedication_photo_page.html.", capture="2023 (dedication, spring)")
for n in ["zoom_ded_west.jpg", "zoom_bays_count.jpg"]:
    p = snap(os.path.join(CACHE, n), n)
    add(n[:-4], "crop", "derived (Purdue dedication photo)", None, "derived crop", p, ["west bays lite counts, transoms, ribbon"], "crop of purdue_dedication_2023", "Used to count lites (7/7/8) and transoms.")
for f, faces in [("bsadesign__03590127_01A_N307_websitefull.jpg", ["Dudley south/west exterior (context)", "hinge"]),
                 ("bsadesign__03590127_01A_N313_large-scaled.jpg", ["Dudley south facade with brick screens (context)"])]:
    nm = "bsa_" + f.split("_01A_")[1].split("_")[0].lower() + ".jpg"
    p = snap(os.path.join(IMG, f), nm)
    add(nm[:-4], "photo", "BSA LifeStructures", url_of[f], BSA, p, faces, "ground, south/south-west of Dudley", "Context only: Dudley exterior and brick; Lambertus not visible or marginal.", page=BSA_PAGE)

# ---- interior photos
INT = [
 ("bsadesign__03590127_01A_N248_websitefull.jpg", "bsa_n248.jpg", ["high bay: yellow bridge crane, runway beams, green grating catwalk + green rails at L2, glass corridor wall"], "L2 catwalk level looking along the high bay"),
 ("bsadesign__03590127_01A_N266_large-scaled.jpg", "bsa_n266.jpg", ["high bay: crane, catwalk, west glazing, polished concrete"], "L1 floor of high bay looking north/south"),
 ("bsadesign__03590127_01A_N277_websitefull.jpg", "bsa_n277.jpg", ["double-height lobby with wood-slat volume, benches (location in complex uncertain: Lambertus north lobby or hinge)"], "L1 lobby"),
 ("bsadesign__03590127_01A_N283_websitefull.jpg", "bsa_n283.jpg", ["lounge/collaboration space, yellow accent wall, exposed ceiling"], "L1/L2"),
 ("bsadesign__03590127_01A_N284_large-scaled.jpg", "bsa_n284.jpg", ["double-height lobby/atrium with tall glazing, overlook rails, wood volumes"], "L1"),
 ("bsadesign__03590127_01A_N286_large-scaled.jpg", "bsa_n286.jpg", ["yellow feature stair (hinge; Dudley polygon; not modelled in Lambertus)"], "stair"),
 ("bsadesign__03590127_01A_N290_large-scaled.jpg", "bsa_n290.jpg", ["high bay seen through glass corridor wall with wood base/bench"], "corridor L1 looking west into high bay"),
 ("bsadesign__03590127_01A_N292_large.jpg", "bsa_n292.jpg", ["study nook at window, blue wall"], "upper floor"),
 ("bsadesign__03590127_01A_N298_large-scaled.jpg", "bsa_n298.jpg", ["glass-walled meeting room, carpet tile, linear LEDs"], "office floor"),
 ("bsadesign__03590127_01A_N299_large-scaled.jpg", "bsa_n299.jpg", ["lounge with blue wall, exposed ceiling, polished concrete corridor"], "upper floor"),
 ("ennead__1922__DSC_5014-copy.jpg", "ennead_dsc5014.jpg", ["teaching lab/high bay with benches, orange crane rail"], "L1"),
 ("ennead__1922__DSC_6339-copy.jpg", "ennead_dsc6339.jpg", ["lab/classroom with large windows, workstations"], "upper floor"),
 ("ennead__Ennead-1922-Purdue-Gateway-03-FinalIntPhoto-0001_N3_medium.jpg", "ennead_int0001.jpg", ["high bay/lab with yellow crane, machines, west glazing"], "L1"),
 ("ennead__Ennead-1922-Purdue-Gateway-03-FinalIntPhoto-0004_N2_medium.jpg", "ennead_int0004.jpg", ["wood wall + yellow stair beyond glass (hinge)"], "L1"),
 ("ennead__Ennead-1922-Purdue-Gateway-03-FinalIntPhoto-0007_medium.jpg", "ennead_int0007.jpg", ["lounge/study under exposed ceiling with tall glazing (location uncertain)"], "L1"),
 ("ennead__Ennead-1922-Purdue-Gateway-03-FinalIntPhoto-0028_N2_medium.jpg", "ennead_int0028.jpg", ["glass wall from corridor into high bay, wood wall panels, bench"], "corridor L1"),
 ("safti__Purdue-Engineering-and-Polytechnic-Gateway-2.jpg", "safti_2.jpg", ["yellow fire-rated glass stair (hinge; not modelled)"], "stair"),
 ("safti__Purdue-Engineering-and-Polytechnic-Gateway-5.jpg", "safti_5.jpg", ["yellow glass stair enclosure along corridor (hinge; not modelled)"], "stair"),
]
for f, nm, faces, vp in INT:
    p = snap(os.path.join(IMG, f), nm)
    prov = "BSA LifeStructures" if f.startswith("bsa") else ("SAFTI First" if f.startswith("safti") else "Ennead")
    lic = BSA if prov.startswith("BSA") else (ENN if prov == "Ennead" else "SAFTI First case study page; copyright holder; reference only")
    page = BSA_PAGE if prov.startswith("BSA") else (ENNEAD_PAGE if prov == "Ennead" else SAFTI_PAGE)
    add(nm[:-4], "photo", prov, url_of[f], lic, p, faces, vp, "Interior reference.", page=page)
for loc, faces in [(RES + "ennead_6866.jpg", ["high bay with yellow crane, green catwalk + rails (key)"]),
                   (RES + "ennead_6919.jpg", ["corridor with glass wall into high bay, orange accent"]),
                   (RES + "ennead_4994.jpg", ["overlook with white/wood rail, wood-slat volume, linear LEDs"]),
                   (RES + "ennead_4872.jpg", ["double-height lobby with tall glazing and wood/glass meeting box (location uncertain)"]),
                   (RES + "ennead_5729.jpg", ["lounge under exterior louvers (probably Dudley; context)"])]:
    add(os.path.basename(loc)[:-4], "photo", "Ennead", None, ENN, loc, faces, "interior", "Committed by the first research pass.", page=ENNEAD_PAGE)

# ---- design renderings (design intent only)
for f, nm, faces in [("brickworkssupply__1021-gatewaycomplex-a.jpeg", "brickworks_render_a.jpg", ["complex from SE aerial: Lambertus east face three brick blocks with punched-window grids (design intent)"]),
                     ("brickworkssupply__1021-gatewaycomplex-b.jpeg", "brickworks_render_b.jpg", ["hinge/Dudley from SW (design intent)"]),
                     ("brickworkssupply__1021-gatewaycomplex-c.jpeg", "brickworks_render_c.jpg", ["mall/courtyard context (design intent)"]),
                     ("safti__Purdue-Render.jpg", "safti_render.jpg", ["complex from SW (design intent)"])]:
    p = snap(os.path.join(IMG, f), nm)
    add(nm[:-4], "rendering", "Brickworks Supply" if "brick" in f else "SAFTI First", url_of[f], "copyright holder; design rendering; reference only", p, faces, "aerial/eye-level renderings", "Design intent only, not as-built evidence.", page=BW_PAGE if "brick" in f else SAFTI_PAGE, capture="design phase (c. 2020-2021)", design_intent=True)
p = snap(os.path.join(CACHE, "zoom_bwa_lmbs.jpg"), "zoom_bwa_lmbs.jpg")
add("zoom_bwa_lmbs", "crop", "derived (Brickworks render a)", None, "derived crop", p, ["Lambertus east blocks, punched windows, notches (design intent)"], "crop", "Design intent only.", design_intent=True)
p = snap(os.path.join(IMG, "brickworkssupply__160m.jpg"), "brickworks_160m.jpg")
add("brickworks_160m", "product", "Brickworks Supply", url_of["brickworkssupply__160m.jpg"], "copyright holder; product image", p, ["brick: Glen-Gery 160-M modular colour/texture"], "n/a", "Brick product named in the Brickworks article.", page=BW_PAGE)

# ---- aerial
for n, note in [("aerial20_ring.jpg", "Esri World Imagery z20 tiles stitched (tools/aerial_stitch.py) with FID433 ring (red)"), ("aerial20_raw.jpg", "same without overlay")]:
    p = snap(os.path.join(CACHE, n), n, edge=1600)
    add(n[:-4], "aerial", "Esri World Imagery (tools/tiles.py)", "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/20/{y}/{x}", "Esri, Maxar, Earthstar Geographics and the GIS user community", p,
        ["roof equipment, duct, fans, RTU, parapet, shadow length (height)"], "vertical (with relief displacement ~2-3 m east)", note, capture="imagery date unknown (post-2023: building complete)")

# ---- plans from BSA PDF
PL = [("A", "obj79_1766x1595.jpg", "basement"), ("B", "obj80_1857x1587.jpg", "level 1"), ("C", "obj81_1636x1563.jpg", "level 2"),
      ("D", "obj82_1749x1544.jpg", "level 3"), ("E", "obj85_2127x1534.jpg", "level 4"), ("F", "obj86_1657x1596.jpg", "level 5")]
for k, f, lev in PL:
    nm = "plan_%s_%s.jpg" % (k, lev.replace(" ", ""))
    p = snap(os.path.join(CACHE, "pdfimg", f), nm, edge=1600, q=88)
    add("bsa_plan_" + k, "floor plan", "BSA LifeStructures project story PDF (embedded image %s)" % f.split("_")[0], PDF_URL, BSA, p,
        ["%s plan: walls, openings on all faces, room layout" % lev], "plan", "Calibrated to the GIS ring (dossier 'Plan calibration').", capture="2023 (publication Feb 2023)")
for n, what in [("cs_plans_BCD.jpg", "plans L1-L3 side by side"), ("cs_plans_EFA.jpg", "plans L4, L5, basement"), ("cs_ew_C6.jpg", "east and west wall strips L2 with local ticks"),
                ("cs_eastM_BDEF.jpg", "east M segment strips L1, L3-L5 (window rhythm)"), ("cs_east_C.jpg", "east wall L2 with ticks"), ("cs_westN_BCDEF.jpg", "west N segment strips L1-L5"),
                ("cs_westMS_D.jpg", "west M/S segments L3"), ("zoom_north_walls.jpg", "north wall strips (vestibule, glazed band, slot, stair)")]:
    p = snap(os.path.join(CACHE, n), n, edge=1600, q=88)
    add(n[:-4], "plan crops", "derived (BSA plans, tools/plan_strip.py)", None, "derived", p, [what], "plan", "Red ticks = local y (m), blue = local x (m).")

# ---- data sources
add("purdue_gis_fid433", "GIS", "Purdue University GIS building footprints (FID 433, LMBS)", "https://gis.purdue.edu/ (ArcGIS REST query recorded in modular/buildings/build_lambertus_hall.py)", "Purdue University", AUD + "purdue_fid433.json", ["footprint ring, notches, NW vestibule"], "n/a", "Verified footprint; 39 vertices, 1702 m2.")
add("purdue_gis_fid432", "GIS", "Purdue University GIS (FID 432, DUDL)", None, "Purdue University", AUD + "related_dudley_fid432.json", ["Dudley polygon incl. hinge strip south of Lambertus (party boundary)"], "n/a", "Shows the south side is a party wall.")
add("purdue_bep_dudl_lmbs", "web page", "Purdue Emergency Preparedness (Building Emergency Plan, DUDL/LMBS)", "https://www.purdue.edu/operations/emergency-preparedness/dudl-lmbs/", "Purdue University", "cache only (html_bep.html)", ["basement level exists; room/suite references (e.g. 5281)"], "n/a", "Text source.")
add("bsa_project_story_pdf", "document", "BSA LifeStructures", PDF_URL, BSA, RES + "bsa_project_story.pdf", ["plans (images 79-86), renderings, project text"], "n/a", "Committed by the first research pass.")
add("purdue_bot_naming_2020", "document", "Purdue Board of Trustees (2020 naming)", None, "Purdue University", "cache only", ["size about 110,000 sq ft (complex), names"], "n/a", "Context.")

json.dump({"building_id": "lambertus_hall", "generated": D, "generator": "audit/lambertus_hall/second_pass/tools/make_sources.py",
           "notes": "Measured vs estimated: see research/second_pass/buildings/lambertus_hall/README.md (second pass section). Renderings are design intent only. No public north/east facade photos were found (documented gap).",
           "references": refs}, open(os.path.join(WC, "audit", "lambertus_hall", "second_pass", "reference_index.json"), "w", encoding="utf-8"), indent=1)
print("refs", len(refs))
tot = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
print("sources dir MB %.2f, files %d, max %.2f" % (tot / 1e6, len(os.listdir(OUT)), max(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT)) / 1e6))
