"""Write audit/mechanical_engineering/second_pass/reference_index.json (r03): the exterior sources of the Rossen
local index (rossen_local_2026-10-30/reference_index.json, M-ids) plus the interior/plan sources (I-ids).
Checks that every listed file exists and records its SHA-256. Run from the working copy root."""
import hashlib
import json
import os

SP = "audit/mechanical_engineering/second_pass"
SRC = SP + "/sources"
STUDY = "https://engineering.purdue.edu/~frosch/Renderings/Masterplans/ME-RAIL-HAMP%20Study.pdf"
HIST = ("https://engineering.purdue.edu/ME/News/2025/"
        "purdues-mechanical-engineering-building-represents-more-than-a-century-of-history")
SCH = ("Scholer Corp. portfolio page 'Gatewood Wing - Scholer Corp.' (https://www.scholer.com), image path "
       "images/portfolio/education/colleges_universities/pu_wl/gatewood/")
SAFE = "https://engineering.purdue.edu/ME/AboutUs/Safety"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def I(i, file, url, prov, date, face, vp, used, lic):
    return {"id": i, "file": file, "url": url, "provider": prov, "source_date": date, "face": face,
            "viewpoint": vp, "used_for": used, "licence": lic, "retrieved": "2026-12-07"}


ST = SRC + "/study_2015/study2015_"
NEW = [
    I("I01", ST + "p42_existing_basement.jpg", STUDY + " (PDF page 42)", "MSKTD & Associates / Purdue", "2015 study",
      "plan: basement (all wings)", "orthographic plan, to scale (graphic scale on sheet)",
      "basement extent (not modelled; noted in interior_layout.md)", "MSKTD/Purdue rights; reference only"),
    I("I02", ST + "p43_existing_ground.jpg", STUDY + " (PDF page 43)", "MSKTD & Associates / Purdue", "2015 study",
      "plan: ground floor (1932 bar G, 1929 and 1942 wings, Gatewood floor 1)", "orthographic plan, to scale",
      "corridor lines, stairs, elevator, 1929 machine shop and dock, Gatewood atrium floor 1",
      "MSKTD/Purdue rights; reference only"),
    I("I03", ST + "p44_existing_first.jpg", STUDY + " (PDF page 44)", "MSKTD & Associates / Purdue", "2015 study",
      "plan: first floor (bar F1, Gatewood atrium voids, W block, east wing)", "orthographic plan, to scale",
      "bar corridor and office rows, Research Lab 1164 high bay, atrium voids A/B, kitchen 1138 block",
      "MSKTD/Purdue rights; reference only"),
    I("I04", ST + "p45_existing_second.jpg", STUDY + " (PDF page 45)", "MSKTD & Associates / Purdue", "2015 study",
      "plan: second floor (bar F2, Gatewood floor 2 rooms 2121-2142, 1929 floor 2)", "orthographic plan, to scale",
      "Gatewood floor-2 class/office rows, corridor 21.0-22.6, rooms 2121/2122 position, void edges",
      "MSKTD/Purdue rights; reference only"),
    I("I05", ST + "p46_existing_third.jpg", STUDY + " (PDF page 46)", "MSKTD & Associates / Purdue", "2015 study",
      "plan: third floor (bar F3, Gatewood floor 3)", "orthographic plan, to scale",
      "bar F3 rows, Gatewood floor-3 labs, stair positions", "MSKTD/Purdue rights; reference only"),
    I("I06", ST + "p47_existing_fourth.jpg", STUDY + " (PDF page 47)", "MSKTD & Associates / Purdue", "2015 study",
      "plan: fourth floor / attic", "orthographic plan, to scale", "attic level of the bar (15.75)",
      "MSKTD/Purdue rights; reference only"),
    I("I07", ST + "x325_area_table.jpg", STUDY, "MSKTD & Associates / Purdue", "2015 study",
      "area table by floor", "table", "floor count per wing", "MSKTD/Purdue rights; reference only"),
    I("I08", ST + "x484_photo_stair.jpg", STUDY, "MSKTD & Associates / Purdue", "2015 study",
      "interior: 1932 bar stair (pre-renovation)", "interior photo", "stair materials (terrazzo, rails)",
      "MSKTD/Purdue rights; reference only"),
    I("I09", ST + "x483_photo.jpg", STUDY, "MSKTD & Associates / Purdue", "2015 study", "study photo (pre-renovation)",
      "photo", "general condition context", "MSKTD/Purdue rights; reference only"),
    I("I10", "audit/complete_me/me_safety2025_page_12.png", SAFE + " (safety2025.pdf, page 12)", "Purdue ME Safety",
      "2025 evacuation plans (post-renovation)", "plan: ground floor, schematic", "schematic plan, not to scale",
      "room numbers and corridor topology after the 2025 renovation; elevator, stairs, exits",
      "Purdue rights; reference only"),
    I("I11", "audit/complete_me/me_safety2025_page_13.png", SAFE + " (safety2025.pdf, page 13)", "Purdue ME Safety",
      "2025 evacuation plans", "plan: first floor, schematic", "schematic plan, not to scale",
      "portal hall stair, elevator next to it, 1929 rooms, atrium", "Purdue rights; reference only"),
    I("I12", "audit/complete_me/me_safety2025_page_14.png", SAFE + " (safety2025.pdf, page 14)", "Purdue ME Safety",
      "2025 evacuation plans", "plan: second floor, schematic", "schematic plan, not to scale",
      "Gatewood floor 2 and 1929 floor 2 cross corridor; the drawn party line (v~43.7) is schematic",
      "Purdue rights; reference only"),
    I("I13", "audit/complete_me/me_safety2025_page_15.png", SAFE + " (safety2025.pdf, page 15)", "Purdue ME Safety",
      "2025 evacuation plans", "plan: third floor, schematic", "schematic plan, not to scale",
      "bar F3, 1929 F3 elevator stop (penthouse not visible in exterior)", "Purdue rights; reference only"),
    I("I14", SRC + "/scholer/scholer_0727-24_atrium.jpg", SCH + "0727-24.jpg", "Scholer Corp.", "c. 2011-2012",
      "interior: Hollander atrium (Gatewood)", "atrium floor 1, looking across the voids to the floor-2 bridge",
      "atrium double-height voids, balcony rails, column grid, finishes", "Scholer rights; reference only"),
    I("I15", SRC + "/scholer/scholer_0727-22_tiered_classroom.jpg", SCH + "0727-22.jpg", "Scholer Corp.",
      "c. 2011-2012", "interior: Gatewood tiered classroom", "rear of room toward the front wall",
      "tiered lecture room 1130 (rows, finishes)", "Scholer rights; reference only"),
    I("I16", SRC + "/scholer/scholer_0727-20_lab.jpg", SCH + "0727-20.jpg", "Scholer Corp.", "c. 2011-2012",
      "interior: Gatewood learning lab", "eye level", "lab benches and ceiling", "Scholer rights; reference only"),
    I("I17", SRC + "/scholer/scholer_0727-35_gatewood_exterior.jpg", SCH + "0727-35.jpg", "Scholer Corp.",
      "c. 2011-2012", "exterior: Gatewood wing", "ground oblique", "Gatewood facade and glazing",
      "Scholer rights; reference only"),
    I("I18", SRC + "/purdue_me/purdue_gatewood_atrium.jpg", HIST + " (gatewood-atrium.jpg)", "Purdue ME", "2025 article",
      "interior: Hollander atrium with the Heavilon Hall clock", "atrium floor 1, wide view",
      "atrium, clock tower position and dial, floor-2 balcony", "Purdue rights; reference only"),
    I("I19", SRC + "/purdue_me/purdue_me_renovation.jpg", HIST + " (renovation.jpg)", "Purdue ME", "2025 article",
      "interior: renovated 1932 building", "interior photo", "renovated corridor/room finishes",
      "Purdue rights; reference only"),
    I("I20", SRC + "/commons/commons_purdue_me_toys.jpg",
      "https://commons.wikimedia.org/wiki/File:Purdue_Mechanical_Engineering_Toys.jpg", "Wikimedia Commons",
      "2024-06-20", "interior: ME444 toy display in the ME building", "display case", "interior finishes context",
      "CC BY-SA 4.0"),
    I("I21", SRC + "/commons/commons_me_postcard_77514.jpg",
      "https://commons.wikimedia.org/wiki/File:Mechanical_Engineering_Building,_Purdue_University,"
      "_West_Lafayette,_Indiana_(77514).jpg", "Wikimedia Commons (postcard)", "c. 1930-1945",
      "exterior: 1932 building", "ground oblique", "historic massing and portal", "Public domain"),
]
TEXT = [
    {"id": "T01", "url": HIST, "provider": "Purdue ME", "used_for": "Gatewood atrium photo, building history"},
    {"id": "T02", "url": "https://engineering.purdue.edu/ME/News/2025/me-building-grand-reopening-october-24",
     "provider": "Purdue ME", "used_for": "2025 renovation scope; floor-2 connection to Gatewood"},
    {"id": "T03", "url": "https://engineering.purdue.edu/150/News/Events-2025/2025-0822-me-building-grand-reopening",
     "provider": "Purdue Engineering 150", "used_for": "reopening context"},
    {"id": "T04", "url": "https://engineering.purdue.edu/ME/Giving/Giving/Renovation/ME-Building-Renovation-2022.pdf",
     "provider": "Purdue ME", "used_for": "renovation programme context (listed in the dossier)"},
]


def main():
    old = json.load(open(SP + "/rossen_local_2026-10-30/reference_index.json", encoding="utf-8"))
    out = {"building_id": "mechanical_engineering", "revision": "r03",
           "retrieved": "exterior 2026-10-28/30 (Rossen local index); interior and plans 2026-12-07",
           "dossier": "research/second_pass/buildings/mechanical_engineering/README.md",
           "interior_layout": "research/second_pass/buildings/mechanical_engineering/interior_layout.md",
           "snapshot_index": SRC + "/snapshot_index_r03.json", "sources": [], "text_sources": TEXT}
    missing = []
    for e in old["sources"] + NEW:
        e = dict(e)
        f = e.get("file", "")
        if f and os.path.isfile(f):
            e["sha256"] = sha(f)
        elif f:
            e["file_status"] = "not on disk in this checkout (git history / cache)"
            missing.append(e["id"] + " " + f)
        out["sources"].append(e)
    json.dump(out, open(SP + "/reference_index.json", "w", encoding="utf-8", newline="\n"), indent=1)
    print("REFINDEX", len(out["sources"]), "sources;", len(missing), "missing:", missing)


main()
