# ---- part a ----
# -*- coding: utf-8 -*-
"""Stewart Center second-pass review r01 (primary) - evaluator.

Sums the awarded points (unrounded) for the exterior and interior rubrics (AGENT_BRIEF.md section 10
rules 7-10), evaluates the gates, re-checks the asset SHA-256 and writes result.json next to this file.
Run from anywhere:  python evaluator.py
"""
import datetime
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ASSET_REL = "modular/buildings/stewart_center.blend"
ASSET = os.path.join(WC, *ASSET_REL.split("/"))
EXPECTED_SHA = "329aa63f295911066df6e9a0a3eebc769de80ab377a55121d0c6915b5f15b436"
CACHE = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\stewart_center\review_r01"
THRESHOLD = 9.5
THRESHOLD_APPROVAL = ("User (Rossen) /goal instruction, 2026-12-07: 'Follow the guidance of the agent.md file to figure out "
                      "how to grade models ... Don't stop until every Rossen assigned building gets a 10 out of 10, or the "
                      "highest you can make, including the interior.' Target 10/10; the AGENT.md user direction of "
                      "2026-11-03 sets 9.5/10 as the acceptance bar for this upgrade run; a building that plateaus below "
                      "9.5 is finished as 'best achievable' (not accepted) per the same instruction.")
REVIEWER = ("Independent second-pass visual review agent (Stewart Center independent reviewer r01, "
            "conversation 17d1c53d-bc51-40a4-a6a5-b2c4ae098a39)")
REL = "audit/stewart_center/second_pass/"
SRC = REL + "sources/"
RV = REL + "review_r01/"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def D(points, reason, evidence, view):
    return {"points": points, "reason": reason, "evidence": evidence, "view": view}


def crit(name, mx, deductions, note=""):
    awarded = mx - sum(d["points"] for d in deductions)
    out = {"name": name, "max": mx, "awarded": awarded, "deductions": deductions}
    if note:
        out["note"] = note
    return out

# ---- part a2 ----


CACHE_FWD = CACHE.replace("\\", "/")
IL = "research/second_pass/buildings/stewart_center/interior_layout.md"
RM = "research/second_pass/buildings/stewart_center/README.md"
CL = REL + "change_log.md"
R01 = REL + "r01/"


def src(*names):
    """Reference files in the sources folder (paths relative to the working copy)."""
    return "; ".join(SRC + n for n in names)


def cv(*names):
    """Reviewer renders (cache copy of this SHA, Cycles CPU)."""
    return "; ".join(CACHE_FWD + "/views/" + n + ".png" for n in names)


def sv(*names):
    """Reviewer sp_render 13-view set of the cache copy."""
    return "; ".join(CACHE_FWD + "/sp_render/" + n + ".png" for n in names)


def rv(*names):
    """Reviewer comparison and contact sheets in the review folder."""
    return "; ".join(RV + n + ".jpg" for n in names)


def mv(*names):
    """The modeler's official r01 sp_render set of the same SHA (supplementary)."""
    return "; ".join(R01 + n + ".png" for n in names)


def J(*parts):
    return "; ".join(p for p in parts if p)

# ---- part b ----


# ---------------------------------------------------------------- exterior rubric (rule 7)
EXT_WINDOWS = [
    D(0.30, "Both south pavilions (SW 1H17 X -40.5..-31.4, SE 1H16 X 28.5..37.1), all 6 bays: the photographs show per bay a "
            "pair of light-framed glazed double doors (z 1.1-3.1) under a 2-light transom (3.2-4.4) and 2-light upper glazing "
            "(6.0-8.1); the model has 3 lights over a door panel with a dark band at 3-4 and no transom on 1F and a 3-light upper "
            "grid on 2F, so the six entrance door pairs (3 per pavilion on the AED plans) cannot be read on the principal facade.",
      J(src("pulibraries_150_pavilions_crop.jpg", "pulibraries_150_south_1982.jpg", "pmu_stewart_1_se_drone.jpg",
            "oep_stew_130a_aed_plan.jpg", "oep_stew_1f_se_aed_plan.jpg"), IL + " line 45 (1H16: 3 pairs of double doors)", RM + " 4.1"),
      J(rv("cmp_ext_pavilions", "cmp_ext_se_drone", "cmp_ext_south_1982"), cv("elev_s_w", "elev_s_e", "match_pmu_stewart_1_se_drone"))),
    D(0.10, "Pavilion third-floor windows (3 per pavilion) are 3-light 2.0 m units; the photographs show 2-light windows (2-2-2).",
      J(src("pulibraries_150_pavilions_crop.jpg", "pmu_stewart_1_se_drone.jpg", "ea_1328_facade_1958.jpg"), RM + " 4.1"),
      J(rv("cmp_ext_pavilions"), cv("elev_s_w", "elev_s_e"))),
    D(0.20, "West main-block setback (X -57.5) third floor: 5 narrow (2.0 m) 3-light windows at a 6 m pitch (Y 0, -6, -12, -18, -24); "
            "the evidence has exactly 3 wide (~3.2 m) 3-light windows at Y -2.6, -9.8, -17.2 with blank brick at both ends.",
      J(src("pced_stew_clean.jpg", "pmu_plan_third.jpg"), IL + " line 72", RM + " 4.3"),
      J(rv("cmp_ext_west_pced", "sheet_elevations"), cv("elev_w", "match_pced_stew_clean"))),
    D(0.05, "South-wing west setback (X -43.4): the third-floor 3-light window at Y ~-29.8 is missing.",
      J(src("ea_1335.jpg", "pmu_plan_third.jpg"), RM + " 4.3"), J(cv("elev_w"))),
    D(0.30, "North service-yard walls (half weight: plans, leaf-off orthophotos and LiDAR only, no frontal photograph): the Loeb north "
            "wall has 3 blind third-floor windows and 2 doors where the plans show 3 double egress doors and no windows; the fly-tower "
            "north wall has an invented 3.8 m service door, 2 windows and a concrete pad where the evidence shows blank brick; the "
            "scene-shop egress door is 3.8 m wide instead of ~1.8 m; the main north wall (Y ~14.2) has 3 instead of 6 windows on each "
            "of 2F and 3F.",
      J(src("pmu_plan_first.jpg", "pmu_plan_second.jpg", "pmu_plan_third.jpg", "indiana_ortho_2018_leafoff.jpg",
            "indiana_ortho_2023_leafoff.jpg"), RM + " 4.4", RV + "window_counts.md rows N"),
      J(rv("sheet_elevations"), cv("elev_n"), sv("north", "northwest"))),
    D(0.15, "NE entrance (north end of the NE block, Y 30.23): the limestone ground storey with 2 pairs of white glazed double doors "
            "and transoms (X 30.5..34.2) and narrow windows at X 28.5 and 35.5 is replaced by an enclosed porch with 1 glazed double "
            "door and 3 windows; the porch also hides the X 39.2 bay of the NE wing north end (2 of 3 bays visible).",
      J(src("pced_academy_park_stew_ne.jpg", "pmu_plan_first.jpg"), RM + " 4.4"),
      J(rv("cmp_ext_ne_academy"), cv("rv_match_ne_academy", "rv_ne_north", "elev_n"))),
    D(0.10, "NE (1913) block east face, south end pavilion (Y -19..-2.6): 4 plain openings per floor (Y -16.8, -12.4, -8.0, -4.2) "
            "where the 1913 plan and photographs give 3 (Y -4.2, -10.2, -16.2). Moderated: historic and plan evidence only.",
      J(src("ea_lib_780_plan_1913.jpg", "ea_lib_1904.jpg", "ea_lib_1932.jpg"), RM + " 4.2"),
      J(rv("sheet_elevations"), cv("elev_e"))),
    D(0.05, "East entrance 1H15 (Y ~-29.2): 1 pair of doors where the AED plan shows 2 pairs (4 leaves).",
      J(src("oep_stew_1f_se_aed_plan.jpg"), RM + " 4.2"), J(cv("elev_e"))),
    D(0.05, "NE block sashes are dark single-light units; the photographs show white multi-pane sashes.",
      J(src("pced_academy_park_stew_ne.jpg", "ea_lib_1932.jpg"), RM + " 6"),
      J(rv("cmp_ext_ne_academy"), cv("rv_match_ne_academy", "elev_e"))),
    D(0.05, "Fowler block south wall: a single 1.0 m glazed door at X -67.5 where the evidence shows an out-swinging solid double "
            "service door (~1.8 m).",
      J(src("oep_stew_130a_aed_plan.jpg", "ea_1332.jpg"), IL + " line 42", RM + " 4.1"),
      J(rv("cmp_ext_south_ea_1332"), cv("elev_s_w"))),
    D(0.05, "Interior visible through glazing: the Welcome Center video wall (STEW_Welcome_Screen, X 49-55, Y -33.2, material "
            "Stewart_Screen_Emissive, emission strength 4.0 white) reads as a blown-out white panel in the east section's first-floor "
            "middle bay (also noted, undiagnosed, in change_log line 64).",
      J(src("pmu_stewart_1_se_drone.jpg", "pt_welcome_5114.jpg"), CL + " line 64"),
      J(cv("elev_s_e"), mv("south"))),
]

EXT_SIGNATURE = [
    D(0.25, "Invented enclosed limestone porch with a tile hip roof (X 30.15..41.8, out to Y ~36.4-37.7, up to z ~8.4) at the NE "
            "entrance; the evidence shows an open +1.1 landing with steps, an E-W ADA ramp with dark pipe rails and the limestone "
            "ground storey with white double doors (LiDAR <= 1.2 m there).",
      J(src("pced_academy_park_stew_ne.jpg", "lidar2017_zoom.jpg", "lidar2017_zones.json", "indiana_ortho_2023_leafoff.jpg",
            "indiana_ortho_2018_leafoff.jpg", "pmu_plan_first.jpg"), RM + " 4.4"),
      J(rv("cmp_ext_ne_academy"), cv("rv_match_ne_academy", "rv_ne_north"))),
    D(0.20, "West Foyer main entrance: the photographs show three separate deep limestone frames set in brick (brick between the "
            "frames), each with a 4 x 2 upper grid, an ornamental grille band at transom level and its own flight of steps; the model "
            "has one continuous limestone portal with narrow piers, a 4 x 3 upper grid, the transom band (STW2_Glazing_Grille) "
            "reading as a plain grey strip and one continuous flight of steps.",
      J(src("ea_1324.jpg", "ea_1331.jpg", "pced_stew_clean.jpg", "ea_1326.jpg"), RM + " 4.3"),
      J(rv("cmp_ext_west_entrance_ea_1324", "cmp_ext_west_pced"), cv("match_ea_1324", "elev_w"))),
    D(0.10, "South pavilion faces: the light-grey ribbed spandrel panels (z 4.4-6.0) that define the pavilion bays are replaced by a "
            "limestone band (4.0-4.6) and glazing.",
      J(src("pulibraries_150_pavilions_crop.jpg", "pmu_stewart_1_se_drone.jpg"), RM + " 4.1, 6"),
      J(rv("cmp_ext_pavilions", "cmp_ext_se_drone"), cv("elev_s_w", "elev_s_e"))),
    D(0.10, "NE (1913) block south end pavilion: no limestone gable trim (Y -14.6..-5.8) and no tall arched 2F/3F window. Moderated: "
            "historic and plan evidence only.",
      J(src("ea_lib_1904.jpg", "ea_lib_1932.jpg", "ea_lib_780_plan_1913.jpg"), RM + " 4.2"),
      J(cv("elev_e"))),
]

EXT_MASSING = [
    D(0.10, "Extra porch volume (about 11.7 x 6-7 m, 8.4 m high) on the north end of the NE block where LiDAR shows only the "
            "landing and steps (<= 1.2 m) and the orthophotos show open paving.",
      J(src("lidar2017_zoom.jpg", "lidar2017_zones.json", "indiana_ortho_2023_leafoff.jpg", "pced_academy_park_stew_ne.jpg")),
      J(rv("cmp_ext_ne_academy", "cmp_ext_roof_ortho"), cv("rv_ne_north"), sv("roof", "northeast"))),
    D(0.15, "The 13 dormers on the NE (1913) block hip roofs are missing.",
      J(src("indiana_ortho_2023_leafoff.jpg", "wm_hawkins_se_oblique.jpg", "pced_academy_park_stew_ne.jpg"), RM + " 5"),
      J(rv("cmp_ext_roof_ortho"), sv("roof", "northeast"))),
    D(0.10, "Roof plan: a ~52 x 4.4 m solid black band across the main deck north of the penthouse (X -38..14, Y -23.6..-19.2) and "
            "two black squares on the pavilion decks (Y -42.3..-40.2). The top surface there is STW2_RoofDeck_Membrane at z 16.0, "
            "i.e. overlapping coplanar deck faces (same mechanism as the wall seams), so the roof reads as having a black trench.",
      J(src("indiana_ortho_2023_leafoff.jpg", "indiana_ortho_2018_leafoff.jpg"),
        CACHE_FWD + "/analyze_roof_out.txt", CL + " line 64 (black rectangles noted, undiagnosed)"),
      J(rv("cmp_ext_roof_ortho"), sv("roof"), mv("roof"))),
    D(0.05, "Fly-tower roof: the ~4 x 12.5 m six-panel smoke-vent skylight is missing (an L-shaped curb instead).",
      J(src("indiana_ortho_2023_leafoff.jpg"), IL + " line 36", RM + " 5"),
      J(rv("cmp_ext_roof_ortho"), sv("roof"))),
    D(0.05, "NE block and north-centre roof form: the NE court sits ~5 m too far north inside its hip ring (narrow north hip, very "
            "deep south hip) and the north-centre tile roof is a hip ring round a flat top instead of a narrow E-W hip band.",
      J(src("indiana_ortho_2023_leafoff.jpg", "wm_hawkins_se_oblique.jpg"), RM + " 5"),
      J(rv("cmp_ext_roof_ortho"), sv("roof"))),
]

EXT_MATERIALS = [
    D(0.40, "Window frames and mullions on every face are dark bronze (Stewart2_Bronze #4d463f, metallic 0.6); the modern colour "
            "photographs show off-white/silver frames on the south main bays, both pavilions and the east section, so the glazing "
            "bands read as dark voids instead of a white grid (change_log line 62 lists the light silver frames as not applied).",
      J(src("pmu_stewart_1_se_drone.jpg", "pced_stew_clean.jpg", "pulibraries_150_south_1982.jpg"), RM + " 6", CL + " line 62"),
      J(rv("cmp_ext_se_drone", "cmp_ext_south_1982", "sheet_sp_render_13"), sv("south", "southeast", "eye_south"))),
    D(0.15, "Spandrels are a charcoal metallic wave texture (Stewart2_Spandrel, #454548-#656569); the photographs show reddish-brown "
            "ribbed panels on the main and east bays (about RGB 166,118,92) and light-grey ribbed panels on the pavilions.",
      J(src("pmu_stewart_1_se_drone.jpg", "pulibraries_150_pavilions_crop.jpg"), RM + " 6"),
      J(rv("cmp_ext_se_drone"), sv("south", "southeast"))),
    D(0.05, "Clay tile roofs read as a flat, lighter salmon texture with no barrel/ridge relief; the photographs and orthophoto show a "
            "darker reddish-brown barrel tile.",
      J(src("pced_stew_clean.jpg", "wm_hawkins_se_oblique.jpg", "indiana_ortho_2023_leafoff.jpg")),
      J(rv("cmp_ext_hawkins_se", "cmp_ext_roof_ortho"), sv("southeast", "roof"))),
    D(0.05, "Flat roofs of the west wing (Fowler, West Foyer, HSSE west) and the scene shop are light membrane; the orthophotos show "
            "dark ballast/gravel decks there.",
      J(src("indiana_ortho_2023_leafoff.jpg", "indiana_ortho_2018_leafoff.jpg")),
      J(rv("cmp_ext_roof_ortho"), sv("roof"))),
]

EXT_CONSISTENCY = [
    D(0.25, "Solid black vertical stripes (and black squares at pavilion pier tops) at wall junctions in every view, including the "
            "modeler's own sp_render set. The reviewer's seam probe shows coplanar duplicate end faces 0.45-0.55 m wide (= wall "
            "thickness) inside the merged STW2_Walls_Brick and limestone objects: SE pavilion X 25.1-25.55 and 39.7-40.1 (Y -49.6), "
            "SW pavilion X -28.95..-28.55 (Y -49.96), West Foyer brick Y -12.4..-12.0, -8.15..-7.75, 2.7..3.15 (X -73.1) and "
            "limestone piers Y -4.4..-4.2, -0.8..-0.6 (X -72.4), east side Y -3.05..-2.65 (X 51.3) and Y 9.45..9.95 (X 51.0). "
            "Cycles self-shadows these twins to black.",
      J(src("pmu_stewart_1_se_drone.jpg", "pced_stew_clean.jpg", "ea_1324.jpg"), CACHE_FWD + "/seam_probe_out.json",
        CACHE_FWD + "/q_seam_an.txt"),
      J(rv("cmp_ext_seam_se_pavilion_zoom", "cmp_ext_west_entrance_ea_1324", "sheet_elevations"),
        cv("elev_w", "elev_s_e", "match_ea_1324"), sv("eye_north", "eye_west", "eye_south"),
        mv("eye_south", "northeast"))),
]

EXT_CRITERIA = {
    "windows_and_openings": crit("Windows and openings", 3.0, EXT_WINDOWS),
    "signature_architecture": crit("Signature architecture", 2.5, EXT_SIGNATURE),
    "proportions_massing_roof": crit("Proportions, massing and roof", 2.0, EXT_MASSING),
    "materials_colour": crit("Materials and colour", 1.5, EXT_MATERIALS),
    "consistency_across_views": crit("Consistency across views", 1.0, EXT_CONSISTENCY),
}

# ---- part c ----


# ---------------------------------------------------------------- interior rubric (rule 8, exterior-and-interior mode)
INT_LEVELS = [
    D(0.40, "Loeb lobby (1H05 / 2H10): the +5.2 upper balcony lobby slab is not built. Only a ~2.7 m deep ledge runs along the "
            "house rear wall (X ~-69..-66.4), so the lobby is one full-height volume from +1.1 to the +12.4 ceiling. The +9.0 "
            "rooms above it (330 projection booth, 328/331 mechanical rooms) are also missing. As a result the 6 square "
            "third-floor windows of the Loeb block west wall (10.6-11.5) and the upper west glazing look into a void instead "
            "of the documented floors, and the dog-leg stairs up to 2H10 are missing.",
      J(src("pmu_plan_second.jpg", "pmu_plan_third.jpg", "pmu_plan_first.jpg"), IL + " lines 25, 33, 57",
        CL + " line 62 (Loeb lobby stairs and upper lobby listed as superseded, not applied)", RV + "window_counts.md line 19"),
      J(rv("cmp_int_loeb_lobby", "cmp_plan_f2", "cmp_plan_f3", "sheet_sections"),
        cv("sec_loeb_y22", "plan_f2", "plan_f3", "int_loeb_lobby"))),
    D(0.25, "Fourth/attic level: STEW 462 (Virginia Kelly Karnes Archives and Special Collections, +12.6, central HSSE zone) "
            "is not modelled. The reviewer's Y -10 section and the X -27 and X -52 sections show an empty dark attic above "
            "the third-floor ceiling (~12.3) under the hip roof, with no floor, walls or room anywhere along the HSSE block. "
            "interior_layout.md says the room is modelled.",
      J(src("hsse_3d_map_2021.pdf", "libblog_hsse_asc_sheet.jpg"), IL + " lines 27, 77"),
      J(rv("cmp_int_462_attic", "sheet_sections"), cv("sec_rv_y-10", "sec_hsse_x-27", "sec_rv_x-52"))),
]

INT_LAYOUT = [
    D(0.30, "Theatre (X 12.35..29.9, Y -19.1..-4.0) has the wrong orientation and seat count. The model has 300 burgundy "
            "seats (STW2_TheatreSeats_SeatBurgundy = 300 seat units) in 12 E-W rows facing a white board on the north wall "
            "(change_log line 45). The plan and photographs show the room facing west to a wide screen on the west wall "
            "(X ~12.8), entered from the east pre-event lobby, with 9 tiered rows of ~165-185 seats and an accessible ramp "
            "along the north wall. The raked floor itself is built (STW2_Theatre_CarpetGrey steps from 1.1 to 0) and was not "
            "deducted.",
      J(src("pmu_plan_first.jpg", "wa_theater.jpg", "wa_theater_preevent.jpg"), IL + " line 47", CL + " lines 45, 62"),
      J(rv("cmp_int_theatre_plan", "cmp_int_theatre", "cmp_plan_f1"), cv("plan_f1", "int_theatre", "sec_rv_y-10"))),
    D(0.15, "Partitions do not match the plans in documented rooms. The Welcome Center (STEW 102) is one open room, without "
            "offices 102A-E and the conference room. Admissions is an open strip of six cells without the plan's offices. "
            "The HSSE iDesk canted counter and the angled study alcoves are missing. The Ringel Gallery has invented "
            "white stepped stub walls instead of one open white room.",
      J(src("pmu_plan_first.jpg", "oep_stew_1f_se_aed_plan.jpg", "hsse_3d_map_2021.pdf", "ringel_gallery_pyp6.jpg"),
        IL + " lines 39, 40, 43, 46"),
      J(rv("cmp_int_south_lobby_plan", "cmp_plan_f1", "cmp_int_ringel", "cmp_int_hsse"),
        cv("plan_f1", "int_welcome", "int_admissions", "int_ringel", "int_hsse"))),
    D(0.10, "South entrance lobby 1H21: the four freestanding square columns (X ~30.8 / 39.2, Y ~-44.2 / -35.2) are missing. "
            "The model has an open lobby with two small green planters and two benches.",
      J(src("pmu_plan_first.jpg", "oep_stew_1f_se_aed_plan.jpg", "pmu_workshop_20.jpg"), IL + " line 45"),
      J(rv("cmp_int_south_lobby_plan", "cmp_plan_f1"), cv("plan_f1"))),
    D(0.05, "NE (1913) block first floor has a generic layout: round tables and central stacks. The plan shows a central "
            "corridor and vestibule, stacks to the NW and partitioned Registrar/Bursar offices. The dossier labels the "
            "offices as estimates, so this is moderated.",
      J(src("pmu_plan_first.jpg"), IL + " line 49"),
      J(rv("cmp_int_ne_block_plan"), cv("plan_f1"))),
    D(0.05, "Three crimson-velvet boxes (Loeb_Balcony_Seats_1-3, the first-pass balcony seats; X -67.25..-66.6, z 1.1-1.55) "
            "are left on the Loeb lobby floor along the house rear wall.",
      J(IL + " lines 33, 110", CACHE_FWD + "/inspect_r01.json"),
      J(rv("cmp_int_loeb_lobby"), cv("int_loeb_lobby"))),
]

INT_SIGNATURE = [
    D(0.25, "West Foyer (main entrance hall):"
            " (1) The Savage 'Land Grant' mural (~17.7 m on the east wall) is a blank dark panel."
            " (2) The deep stepped coffered ceiling is reduced to one perimeter soffit."
            " (3) The north wall (Y ~7.2) is plain grey with one small dark doorway. It should have full-height vertical wood "
            "panelling, two pairs of glazed double doors under the 'LOEB PLAYHOUSE' canopy, and the wall clock.",
      J(src("ea_1350.jpg", "ea_1352.jpg", "ea_1355.jpg"), IL + " line 38"),
      J(rv("cmp_int_foyer", "cmp_int_foyer_north"), cv("int_foyer", "int_rv_foyer_north"))),
    D(0.20, "Theatre finishes:"
            " (1) Ceiling: flat wood bands with downlights, not the matte black open plenum with suspended faceted "
            "diamond/trapezoid warm-wood clouds."
            " (2) Side walls: plain white over a wainscot, not warm-oak angled acoustic panels with 5 vertical LED coves."
            " (3) Front wall: white, not the matte black screen wall with the wide screen over an oak wainscot."
            " (4) Seats: blocky burgundy, not dark taupe upholstered.",
      J(src("wa_theater.jpg"), IL + " line 47"),
      J(rv("cmp_int_theatre"), cv("int_theatre"))),
    D(0.15, "Loeb Playhouse house is simplified:"
            " (1) The rear orchestra rows read as continuous red bands and the front rows as jumbled single cubes; the "
            "aisles are barely legible from the stage."
            " (2) The balcony fascia is plain and the ceiling coves are unlit."
            " (3) The tall perforated grilles beside the proscenium are flat grey panels.",
      J(src("pced_loeb_IMG_9719.jpg", "ea_1359.jpg", "conv_loeb_house.jpg", "conv_loeb_seating_map.jpg"),
        IL + " line 34", CL + " line 39"),
      J(rv("cmp_int_loeb_house", "cmp_int_loeb_stage"), cv("int_loeb_house", "int_loeb_stage"))),
    D(0.05, "Fowler Hall: small downlights instead of the large round ceiling diffusers, and the wainscot has no wood slats. "
            "The pink walls, maroon ceiling, centre aisle and west stage match.",
      J(src("pced_fowler_IMG_0953.jpg"), IL + " line 42", CL + " line 40"),
      J(rv("cmp_int_fowler"), cv("int_fowler"))),
]

INT_MATERIALS = [
    D(0.15, "HSSE Library (STEW 135) has legacy finishes (navy rug, light-brown floor, green banker's lamps). The dossier "
            "and photograph show modern grey/taupe carpet tiles, a 2x2 white acoustic ceiling with troffers, and cream "
            "drywall with teal/wood accents.",
      J(src("libblog_hsse_asc_sheet.jpg"), IL + " line 39"),
      J(rv("cmp_int_hsse"), cv("int_hsse"))),
    D(0.15, "Boilermaker Station Welcome Center (STEW 102):"
            " (1) Beige striped floor instead of the black/gold/grey chevron carpet."
            " (2) Plain beige walls with a flat gold band instead of light-maple wood-slat walls with gold graphics."
            " (3) Dark brown desk instead of the light-maple Boilermaker Station desk with a white top."
            " (4) The touchscreen/video wall (Stewart_Screen_Emissive, emission 4.0) is a blown-out white panel, which also "
            "shows through the south glazing. The linear LED ceiling lights match.",
      J(src("pt_welcome_5114.jpg", "pt_welcome_5070.jpg", "pt_welcome_5128.jpg"), IL + " line 46",
        CACHE_FWD + "/mat_table.txt"),
      J(rv("cmp_int_welcome"), cv("int_welcome", "elev_s_e"))),
    D(0.10, "Main E-W corridor: plain grey floor without the terrazzo and its dark grid strips, and a plain white wainscot "
            "band instead of light marble.",
      J(src("ea_1344.jpg", "pmu_workshop_20.jpg"), IL + " line 41"),
      J(rv("cmp_int_corridor"), cv("int_corridor"))),
    D(0.10, "Ringel Gallery: plain pinkish-tan floor instead of light oak/maple narrow-strip hardwood, plus yellow wall "
            "panels that are not in the reference (a white drywall gallery).",
      J(src("ringel_gallery_pyp6.jpg"), IL + " line 40"),
      J(rv("cmp_int_ringel"), cv("int_ringel"))),
    D(0.10, "Board of Trustees Room 326: brick and dark wood-panelled walls instead of smooth off-white painted walls (the "
            "dossier says 'not full wood panelling'), and cube stools instead of boardroom chairs.",
      J(src("bot_stew326_trustees_2024.jpg"), IL + " line 69", CL + " line 62"),
      J(rv("cmp_int_trustees"), cv("int_trustees"))),
    D(0.05, "West Foyer floor and lower wall: large grey tiles with dark joints instead of light terrazzo with small dark "
            "square inserts, and a plain lower wall instead of the ~3 m light marble lower wall.",
      J(src("ea_1350.jpg", "ea_1355.jpg"), IL + " line 38"),
      J(rv("cmp_int_foyer", "cmp_int_foyer_north"), cv("int_foyer", "int_rv_foyer_north"))),
    D(0.05, "Admissions: plain white columns without the cladding and dark marble bases, white tile instead of speckled "
            "cream terrazzo (the red/green inlay lines match), and blocky lounge chairs.",
      J(src("wa_admissions_desk.jpg", "wa_admissions_lounge.jpg"), IL + " line 43"),
      J(rv("cmp_int_admissions"), cv("int_admissions"))),
    D(0.05, "In finished rooms (Loeb lobby, Welcome Center, Admissions, West Foyer window jambs) the inner faces of the "
            "exterior walls show the exterior brick. The references show plaster/drywall or stone.",
      J(src("pt_welcome_5114.jpg", "wa_admissions_desk.jpg", "ea_1350.jpg"), IL + " lines 38, 43, 46"),
      J(rv("cmp_int_loeb_lobby", "cmp_int_welcome", "cmp_int_admissions"),
        cv("int_loeb_lobby", "int_welcome", "int_admissions", "int_rv_foyer_north"))),
]

INT_CRITERIA = {
    "levels_and_slabs": crit("Floor levels and slabs agree with openings and floor counts", 3.0, INT_LEVELS,
                             "Pavilion +5.2/+9.0 slabs, the double-height 278/279 rooms, the central stack tiers, the "
                             "2-level 1913 south part and the open-to-below halls were verified in sections and agree."),
    "layout": crit("Layout follows evidence (estimates plausible, consistent and labelled)", 3.0, INT_LAYOUT,
                   "South-wing 2F/3F meeting rooms and classrooms, HSSE 2F/3F stacks and study rooms, Fowler and the Loeb "
                   "house plan (3 blocks, 2 aisles, balcony) are plausible and agree with the plans."),
    "signature_spaces": crit("Signature interior spaces", 2.0, INT_SIGNATURE),
    "materials_ceilings_lighting": crit("Interior materials, ceilings and lighting; nothing wrong through glazing", 2.0,
                                        INT_MATERIALS),
}

SCOPE_EXCLUSIONS = [
    "Ground storey (about -3.0) and Basement (about -7.0) are fully below grade. Under the brief section 1.5 below-grade "
    "rule (sp_render ground constraint) they are documented but not modelled (interior_layout.md section 4, line 79 "
    "onward), so they are not deducted.",
]

# ---- part d ----


# ---------------------------------------------------------------- gates (rule 9)
def gates(final_sha):
    insp = CACHE_FWD + "/inspect_r01.json"
    return {
        "identity": {"result": "pass", "evidence": (
            "File modular/buildings/stewart_center.blend, scene Building_stewart_center, collection Asset_stewart_center, root "
            "AssetRoot_stewart_center (reviewer fresh open, " + insp + "). The massing (Loeb block with fly tower and scene shop at "
            "the NW, West Foyer and Fowler wing on the west, 17-bay south wing with two projecting pavilions, 1913 library block "
            "at the NE, penthouse) matches Stewart Center in " + src("indiana_ortho_2023_leafoff.jpg", "pced_stew_clean.jpg",
                                                                   "pmu_stewart_1_se_drone.jpg") + "; asset SHA-256 " + final_sha + ".")},
        "reference_coverage": {"result": "pass", "evidence": (
            "91 downloaded sources (" + SRC + "); south, west and roof covered by modern colour photographs, near-orthographic "
            "historic photographs, plans and orthophotos; north and east partial (no frontal photograph of the north service yard, "
            "historic/plan evidence only for the NE block east face), and the deductions there are moderated. See " + RV +
            "viewpoint_coverage.json.")},
        "no_unresolved_material_discrepancy": {"result": "fail", "evidence": (
            "Unresolved material discrepancies against the references: invented enclosed porch at the NE entrance "
            "(pced_academy_park_stew_ne, LiDAR); south pavilion bay composition (doors, transoms, ribbed spandrels, 2-light units); "
            "dark bronze frames and charcoal spandrels instead of off-white frames and reddish-brown/light-grey ribbed spandrels; "
            "west setback 5 windows instead of 3; invented openings on the Loeb and fly-tower north walls and 3 of 6 main north "
            "windows; black junction stripes and black roof band from coplanar duplicate faces; Loeb lobby atrium instead of the "
            "+5.2 2H10 slab and +9.0 rooms; theatre facing north with 300 seats instead of west with ~165-185 "
            "(interior_layout.md line 47); STEW 462 fourth-floor level absent although interior_layout.md lines 27/77 say it "
            "is modelled; West Foyer mural and north wall (Loeb entrance) are placeholders. Details in criteria and "
            "findings.")},
        "reopen": {"result": "pass", "evidence": (
            "Reviewer's own fresh open of the cache copy (SHA 329aa63f...) through run_blender.py: " + insp + " (1121 objects, "
            "Blender 5.2.3, no load errors); the same copy was reopened for the seam probe (" + CACHE_FWD + "/seam_probe_out.json, "
            "sha256 recorded) and for every reviewer render job.")},
        "collection": {"result": "pass", "evidence": (
            "Asset_stewart_center contains all 1121 objects; AssetRoot_stewart_center is an EMPTY at identity (location 0, "
            "rotation 0, scale 1); 0 objects outside the root hierarchy (" + insp + ").")},
        "portability": {"result": "pass", "evidence": (
            "0 linked libraries, 0 image datablocks, no linked or external data (" + insp + "; r01/build_report.json "
            "libraries 0).")},
        "no_footprint_regression": {"result": "pass", "evidence": (
            "Collection bounds X -74.30..64.25, Y -51.79..44.20, Z 0..24.0 (" + insp + ") lie inside the registry local_bounds "
            "X -74.335..74.65, Y -60.375..60.375 (buildings.json); the footprint matches the 2023 orthophoto outline. Z max 24.0 "
            "(fly-tower vent) exceeds the registry Z 22.5 but agrees with the LiDAR fly-tower top 23.3-23.6 (README 2), so it is "
            "not a regression. Object count 1121 vs manifest 2764: the r01 build_report deletes 1565 first-pass GIS fragments and "
            "other superseded exterior groups and creates 194 objects; no part of the footprint was lost.")},
    }

# ---- part d2 ----


# ---------------------------------------------------------------- findings (ranked by visibility)
def F(feature, problem, correction, priority):
    return {"facade_or_feature": feature, "problem": problem, "required_correction": correction, "priority": priority}


EXT_FINDINGS = [
    F("All faces and roof: junction seams",
      "Solid black vertical stripes at wall junctions (both pavilions, West Foyer block and piers, east-side junctions, black "
      "squares at pavilion pier tops) and a ~52 x 4.4 m black band plus two black squares on the roof deck; caused by coplanar "
      "duplicate faces (wall end caps coinciding with adjacent outer faces; overlapping STW2_RoofDeck_Membrane slabs at z 16.0).",
      "Remove every coplanar twin: stop each side/return wall box 5-10 mm short of the adjacent outer face (or boolean-union the "
      "boxes and delete the interior faces) at the probe locations listed under consistency; merge or offset the overlapping deck "
      "slabs (X -38..14, Y -23.6..-19.2; pavilion decks Y -42.3..-40.2) so one top face remains. Re-render south, eye_south, "
      "northeast and roof to prove no black stripes remain.", "high"),
    F("South face: both pavilions (1H17 SW, 1H16 SE)",
      "Each of the 6 bays has a 3-light lower grid with no door articulation or transom, a limestone band and a 3-light upper "
      "grid; 3F windows are 3-light.",
      "Per bay: a pair of light-framed glazed double doors z 1.1-3.1 under a 2-light transom 3.2-4.4, a light-grey ribbed "
      "spandrel 4.4-6.0 and 2-light upper glazing 6.0-8.1; 3F windows 2-light (2-2-2), per pulibraries_150_pavilions_crop and "
      "pmu_stewart_1_se_drone.", "high"),
    F("All glazing: frames and spandrels",
      "Frames and mullions are dark bronze (Stewart2_Bronze #4d463f, metallic) and spandrels a charcoal metallic wave texture.",
      "Off-white/silver frames and mullions (about #d8d8d2, low metallic) on the post-1958 glazing; reddish-brown vertically "
      "ribbed spandrels (about RGB 166,118,92) on the main and east bays; light-grey ribbed spandrels on the pavilions.", "high"),
    F("North face: NE entrance (north end of the NE block)",
      "Invented enclosed limestone porch with a tile hip roof (X 30.15..41.8, to Y ~37.7, z to 8.4) hiding the real entrance "
      "and the X 39.2 bay.",
      "Delete the porch block and its roof; model the open +1.1 landing, steps and the E-W ADA ramp with dark pipe rails in "
      "front of the limestone ground storey, 2 pairs of white glazed double doors with transoms at X 30.5..34.2, narrow windows "
      "at X 28.5 and 35.5, and the X 39.2 bay (pced_academy_park_stew_ne, LiDAR <= 1.2 m).", "high"),
    F("West face: West Foyer entrance",
      "One continuous limestone portal with narrow piers, a 4 x 3 upper grid, a plain grey transom strip and one flight of steps.",
      "Three separate deep limestone frames set in brick with brick between, each with a 4 x 2 upper grid, an ornamental grille "
      "band at transom level and its own flight of steps (ea_1324, ea_1331, pced_stew_clean).", "medium"),
    F("West face: third-floor setback windows",
      "X -57.5 setback has 5 narrow windows at a 6 m pitch; the X -43.4 window is missing.",
      "Exactly 3 wide (~3.2 m) 3-light windows at Y -2.6, -9.8, -17.2 with blank brick at both ends; add the 3-light window on "
      "X -43.4 at Y ~-29.8 (pced_stew_clean, pmu_plan_third).", "medium"),
    F("North face: service-yard walls",
      "Loeb north wall has 3 blind 3F windows and 2 doors; fly-tower north wall has a 3.8 m door, 2 windows and a pad; scene-shop "
      "door 3.8 m; main north wall 3 of 6 windows per floor.",
      "Loeb north wall: 3 double egress doors at X -63.2, -59.5, -41.5 and no windows; fly-tower north wall blank brick; "
      "scene-shop door ~1.8 m at X ~-17.8; main north wall (Y ~14.2) 6 windows on 2F and 3F at X -12.5, -8.5, -0.5, 2.8, 6.2, "
      "9.5 (pmu_plan_first/second/third).", "medium"),
    F("Roof: NE block, fly tower and decks",
      "No dormers on the NE block; no fly-tower skylight; NE court ~5 m too far north; north-centre tile roof is a ring round a "
      "flat top; west-wing and scene-shop decks light instead of dark; tile flat and too light.",
      "Add the 13 dormers on the NE block hips and the ~4 x 12.5 m six-panel fly-tower skylight; move the NE court south and "
      "narrow the south hip; make the north-centre tile roof a narrow E-W hip band; dark ballast on the west-wing and scene-shop "
      "decks; darker reddish-brown barrel tile with visible relief (indiana_ortho_2023_leafoff, wm_hawkins_se_oblique).", "medium"),
    F("South face: Welcome Center video wall seen through glazing",
      "STEW_Welcome_Screen (Stewart_Screen_Emissive, emission 4.0 white) blows out to a white panel in the east section's 1F "
      "middle bay.",
      "Lower the emission to 0.3-0.6 or use a dark image texture (the real wall reads dark from outside); check the HSSE laptop "
      "screens that share the material.", "medium"),
    F("East face: 1H15 entrance, 1913 south end pavilion, NE sashes",
      "1 pair of doors at 1H15; 4 plain openings without gable trim or arched window on the 1913 south end pavilion; dark "
      "single-light NE sashes.",
      "2 pairs of doors at 1H15 (oep_stew_1f_se_aed_plan); 3 openings at Y -4.2, -10.2, -16.2 with the limestone gable trim "
      "(Y -14.6..-5.8) and the tall arched 2F/3F window (ea_lib_1904, ea_lib_780_plan_1913); white multi-pane sashes.", "low"),
    F("South face: Fowler service door",
      "Single 1.0 m glazed door at X -67.5.",
      "Out-swinging solid double service door ~1.8 m wide (oep_stew_130a_aed_plan, ea_1332).", "low"),
]

# ---- part c2 ----


INT_FINDINGS = [
    F("Interior: Loeb lobby upper floor",
      "No +5.2 2H10 upper balcony lobby slab and no +9.0 rooms 330/328/331; the lobby is a full-height atrium behind the 6 "
      "square third-floor windows; leftover Loeb_Balcony_Seats_1-3 boxes stand on the lobby floor.",
      "Build the continuous 2H10 slab at +5.2 (Y 8.0..37.0) with its curved west edge and the NW/SW dog-leg stairs "
      "(1S07/2S07, 2S06), and enclosed +9.0 rooms 330/328/331 behind the 6 square windows (pmu_plan_second/third, "
      "interior_layout.md lines 33, 57). Delete Loeb_Balcony_Seats_1-3.", "high"),
    F("Interior: Theatre",
      "300 burgundy seats in 12 E-W rows facing a white board on the north wall; flat wood ceiling bands, white walls.",
      "Turn the room to face west: wide 16:9 screen on a matte black front wall over an oak wainscot at X ~12.8, 9 tiered "
      "rows of ~165-185 dark taupe seats stepping down E to W, an accessible ramp with a black pipe rail along the north "
      "wall, entry from the east pre-event lobby; a matte black open plenum with faceted diamond/trapezoid warm-wood clouds "
      "and round downlights, oak angled side panels with 5 vertical LED coves (wa_theater, interior_layout.md line 47).",
      "high"),
    F("Interior: West Foyer",
      "Mural is a blank dark panel; one perimeter soffit instead of the stepped coffers; plain grey north wall with one "
      "small doorway; grey tile floor and plain lower wall.",
      "Give the ~17.7 m east-wall mural a muted multi-colour figure field (procedural or packed texture), build the deep "
      "stepped coffered ceiling, and model the north wall as full-height vertical wood panelling with two pairs of glazed "
      "double doors under the stainless 'LOEB PLAYHOUSE' canopy (z ~3.2) and the wall clock (z ~5.7); light terrazzo "
      "floor with dark square inserts and a ~3 m light marble lower wall (ea_1350, ea_1352, ea_1355).", "high"),
    F("Interior: fourth/attic level (STEW 462)",
      "No 4th-floor level or room above the third floor; the attic under the hip roof is empty.",
      "Model Room 462 (Archives and Special Collections) at +12.6 in the central HSSE zone with striped olive/grey carpet, "
      "dark wood display cases, cream walls and a 2x2 ceiling (hsse_3d_map_2021, libblog_hsse_asc_sheet, "
      "interior_layout.md line 77), or correct the dossier if it is dropped.", "medium"),
    F("Interior: Welcome Center (STEW 102)",
      "Open room without offices 102A-E and the conference room; beige striped floor, plain walls, dark desk, blown-out "
      "white video wall.",
      "Add offices 102A-E and the conference room (pmu_plan_first, oep_stew_1f_se_aed_plan); black/gold/grey chevron "
      "carpet, light-maple wood-slat walls with gold graphics, light-maple Boilermaker Station desk with a white top, video "
      "wall emission 0.3-0.6 or a dark texture (pt_welcome_5114/5070/5128).", "medium"),
    F("Interior: HSSE Library",
      "Legacy navy rug, light-brown floor and banker's lamps; iDesk and angled study alcoves missing.",
      "Grey/taupe carpet tiles, 2x2 white acoustic ceiling with 2x4 troffers, cream drywall with teal/wood accents; add "
      "the canted iDesk at the west and the angled N/S study alcoves (libblog_hsse_asc_sheet, hsse_3d_map_2021, "
      "interior_layout.md line 39).", "medium"),
    F("Interior: Loeb Playhouse house",
      "Rear rows read as continuous bands and front rows as jumbled cubes; plain balcony fascia; unlit coves; flat grey "
      "proscenium side panels.",
      "Regular individual seats with visible gaps on every curved row and clear radial aisles; detailed balcony fascia; lit "
      "ceiling coves; tall perforated grilles beside the proscenium (pced_loeb_IMG_9719, ea_1359, conv_loeb_house).",
      "medium"),
    F("Interior: South entrance lobby 1H21",
      "The four freestanding columns are missing.",
      "Add four square columns clad in warm beige veined marble with dark reddish-brown bases at X ~30.8 / 39.2 x Y ~-44.2 / "
      "-35.2 (pmu_plan_first, interior_layout.md line 45).", "medium"),
    F("Interior: Main corridor",
      "Plain grey floor and plain white wainscot.",
      "Terrazzo with dark grid strips and a light marble wainscot (ea_1344, interior_layout.md line 41).", "medium"),
    F("Interior: Ringel Gallery and Trustees Room 326",
      "Ringel: pinkish floor, yellow panels, invented stepped stub walls. Trustees: brick and dark wood walls, cube stools.",
      "Ringel: one open white drywall gallery with light oak/maple strip floor and white pedestals (ringel_gallery_pyp6). "
      "Trustees: smooth off-white painted walls, grey/taupe carpet tile, boardroom chairs, cherry/walnut podium and "
      "cabinets (bot_stew326_trustees_2024, interior_layout.md line 69).", "low"),
    F("Interior: finishes on exterior walls, Admissions, Fowler",
      "Exterior brick on the inner faces of exterior walls in finished rooms; Admissions columns plain white; Fowler "
      "small downlights and plain wainscot.",
      "Plaster/drywall inner lining on exterior walls in finished rooms; stone-clad Admissions columns with dark marble "
      "bases; large round Fowler ceiling diffusers and a wood-slat wainscot (wa_admissions_desk, pced_fowler_IMG_0953).",
      "low"),
    F("Interior: NE (1913) block first floor",
      "Generic round tables and central stacks.",
      "Central corridor and vestibule, NW stacks and partitioned Registrar/Bursar offices per pmu_plan_first.", "low"),
]

INT_EVIDENCE = [
    IL, CL + " (lines 35-47 interior build notes; 57 estimates; 62 superseded evidence; 63 unverified items)",
    RV + "viewpoint_coverage.json (interior spaces section)",
    CACHE_FWD + "/views/render_meta_interiors_part1.json, render_meta_interiors.json (camera, target, lens, SHA)",
    CACHE_FWD + "/inspect_r01.json (object names, bounds and materials used to confirm seat counts and leftovers)",
    src("pmu_plan_first.jpg", "pmu_plan_second.jpg", "pmu_plan_third.jpg", "oep_stew_1f_se_aed_plan.jpg",
        "oep_stew_130a_aed_plan.jpg", "hsse_3d_map_2021.pdf", "conv_loeb_seating_map.jpg", "conv_fowler_seating_map.jpg"),
    src("pced_loeb_IMG_9719.jpg", "ea_1359.jpg", "conv_loeb_house.jpg", "pced_fowler_IMG_0953.jpg", "ea_1350.jpg",
        "ea_1352.jpg", "ea_1355.jpg", "libblog_hsse_asc_sheet.jpg", "ringel_gallery_pyp6.jpg", "ea_1344.jpg",
        "wa_admissions_desk.jpg", "wa_admissions_lounge.jpg", "pt_welcome_5114.jpg", "pt_welcome_5070.jpg",
        "pt_welcome_5128.jpg", "wa_theater.jpg", "wa_theater_preevent.jpg", "bot_stew326_trustees_2024.jpg",
        "pmu_workshop_20.jpg"),
]


def list_int_views():
    out = []
    d = os.path.join(CACHE, "views")
    if os.path.isdir(d):
        for n in sorted(os.listdir(d)):
            if n.lower().endswith(".png") and n.split("_")[0] in ("int", "sec", "plan"):
                out.append(CACHE_FWD + "/views/" + n)
    for n in sorted(os.listdir(HERE)):
        if n.lower().endswith(".jpg") and (n.startswith("cmp_int_") or n.startswith("cmp_plan_")
                                           or n in ("sheet_interiors.jpg", "sheet_sections.jpg",
                                                    "sheet_glazing_closeups.jpg")):
            out.append(RV + n)
    return out

# ---- part e ----


# ---------------------------------------------------------------- uncertainties, evidence, views
UNCERTAINTIES = [
    "North service yard (Loeb and fly-tower north walls, main north walls, scene shop, dock): no frontal ground photograph; "
    "opening counts rest on pmu_plan_first/second/third, two leaf-off orthophotos and LiDAR, so those deductions are taken at "
    "about half weight.",
    "NE (1913) block east face: no modern frontal photograph; the south end pavilion bays, gable trim and arched window rest on the "
    "1913 plan, historic photographs and the dossier's symmetry argument; deductions moderated.",
    "Matched cameras are approximate (no camera data in the sources): match_ea_1332 is closer than the photograph, "
    "match_pced_stew_clean is farther and at a different heading, match_pulibraries_150_south_1982 is closer and "
    "match_pmu_stewart_1_se_drone lower than the drone. Opening counts were therefore taken from the orthographic elevations "
    "(elev_*) and the reviewer's facade scan, not from the matched views.",
    "Colour judgement: the reviewer's interior/elevation renderer (review_render.py, 10 samples, denoised, flat world light) "
    "washes out brick and tile hues; exterior colours were judged from the sp_render sets (the reviewer's and the modeler's r01 "
    "set of the same SHA) against the modern colour photographs.",
    "Low-sample interior renders (10 samples + denoise): blotches and the green ceiling streaks in int_hsse are sampling noise "
    "and were not deducted.",
    "Tall exhaust stack: shown in historic photographs but not clearly in wm_hawkins_se_oblique (2019); neither presence nor "
    "absence was deducted.",
    "Historic black-and-white photographs cannot give the frame colour; the frame colour deduction rests on the modern colour "
    "photographs (pmu_stewart_1_se_drone, pced_stew_clean, pulibraries_150_south_1982).",
    "viewpoint_log.json still describes 'dark charcoal' spandrels, 'dark' doors and '3-3-3 / 2-3-2' pavilion windows; the "
    "photographs and the refined README (4.1, 6) disagree with it and were used.",
    "Loeb upper lobby (2H10) overlook shapes rest on plans only (no modern photograph of the upper lobby).",
    "West Foyer lamp pylon (ea_1331, 1958): its present-day existence is not shown in the modern photographs; not deducted.",
    "interior_layout.md (lines 27, 77) states that Room 462 is modelled at +12.6. The reviewer's sections (sec_rv_y-10, "
    "sec_hsse_x-27, sec_rv_x-52) and the object list show an empty attic, so the dossier note is wrong for r01.",
    "Interior cameras for the photographs are approximate (no camera data in the sources), and the interior renders use 10 "
    "samples with denoising. Finishes were judged on colour and pattern families, not exact tones.",
    "Theatre rake: the Y -10 section cuts along one E-W row, so it cannot show the rake. The carpet object steps from "
    "1.1 to 0 (14 boxes) and the seats span z 0.54-2.0, so the rake is treated as built and not deducted.",
    "Team Store, corridor lounges, south-wing 2F/3F rooms and HSSE 2F/3F stacks were checked only in plans and sections "
    "(no close-up interior view). No deductions were taken there.",
    "The Loeb stage view and the house plan show the 3 blocks and 2 aisles from the seating map. The orchestra and balcony "
    "seat counts were not recounted (change_log line 35: 504 Loeb seat objects as linked duplicates).",
]

EVIDENCE = [
    RV + "viewpoint_coverage.json (which references cover which faces and spaces; gaps that reduce points)",
    RV + "window_counts.json / window_counts.md (36 facade-floor rows; 16 match)",
    CACHE_FWD + "/inspect_r01.json (reviewer fresh open: collection, root, bounds, libraries, images, materials)",
    CACHE_FWD + "/probe_out.json (reviewer BVH facade and roof scan of the cache copy)",
    CACHE_FWD + "/seam_probe_out.json (coplanar twin faces at the black junction stripes)",
    CACHE_FWD + "/analyze_roof_out.txt (top-surface material/height in the black roof band)",
    CACHE_FWD + "/mat_probe_out.json, mat_table.txt (material colours, metallic, emission)",
    REL + "reference_index.json",
    RM, IL,
    "research/second_pass/buildings/stewart_center/coverage_matrix.md",
    "research/second_pass/buildings/stewart_center/discrepancy_checklist.md",
    "research/second_pass/buildings/stewart_center/viewpoint_log.json",
    CL,
    R01 + "build_report.json, render_meta.json (modeler's r01 build and sp_render set, same SHA)",
    src("pmu_stewart_1_se_drone.jpg", "pced_stew_clean.jpg", "pced_academy_park_stew_ne.jpg", "pulibraries_150_south_1982.jpg",
        "pulibraries_150_pavilions_crop.jpg", "ea_1332.jpg", "ea_1348.jpg", "ea_1324.jpg", "ea_1331.jpg", "ea_1335.jpg",
        "ea_1336.jpg", "indiana_ortho_2023_leafoff.jpg", "indiana_ortho_2018_leafoff.jpg", "lidar2017_zoom.jpg",
        "wm_hawkins_se_oblique.jpg", "oep_stew_130a_aed_plan.jpg", "oep_stew_1f_se_aed_plan.jpg", "pmu_plan_first.jpg",
        "pmu_plan_second.jpg", "pmu_plan_third.jpg", "ea_lib_1904.jpg", "ea_lib_1932.jpg", "ea_lib_780_plan_1913.jpg"),
]

RENDER_SETTINGS = {
    "reviewer_views": "Cycles CPU via audit/second_pass_rossen_next30/tools/run_blender.py on the cache copy; "
                      + CACHE_FWD + "/review_render.py; 10 samples with denoising; elevations orthographic at 0.85 scale, "
                                    "matched views 0.6, interiors and sections 0.5 of 1600 x 900; render_meta_interiors*.json "
                                    "in the views folder records SHA and settings.",
    "reviewer_sp_render": "scripts/second_pass/sp_render.py, 13 views, --res 800 --samples 8 --collection Asset_stewart_center, "
                          "absolute output path " + CACHE_FWD + "/sp_render/.",
    "modeler_r01_set": R01 + " (sp_render 1100 x 682, 24 samples, same SHA) used as supplementary evidence only.",
}


def list_views():
    out = []
    for sub in ("views", "sp_render"):
        d = os.path.join(CACHE, sub)
        if os.path.isdir(d):
            for n in sorted(os.listdir(d)):
                if n.lower().endswith(".png"):
                    out.append(CACHE_FWD + "/" + sub + "/" + n)
    for n in sorted(os.listdir(HERE)):
        if n.lower().endswith(".jpg"):
            out.append(RV + n)
    for n in ("north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "roof",
              "eye_north", "eye_south", "eye_east", "eye_west"):
        out.append(R01 + n + ".png (modeler, supplementary)")
    return out

# ---- part f ----


# ---------------------------------------------------------------- main
def _round_criteria(criteria):
    for c in criteria.values():
        c["awarded"] = round(c["awarded"], 6)
        for d in c["deductions"]:
            d["points"] = round(d["points"], 6)
    return criteria


def main():
    final_sha = sha256(ASSET)
    valid = final_sha == EXPECTED_SHA
    ext_raw = sum(c["awarded"] for c in EXT_CRITERIA.values())
    int_raw = sum(c["awarded"] for c in INT_CRITERIA.values())
    ext_criteria = _round_criteria(EXT_CRITERIA)
    int_criteria = _round_criteria(INT_CRITERIA)
    ext_score = round(sum(c["awarded"] for c in ext_criteria.values()), 6)
    int_score = round(sum(c["awarded"] for c in int_criteria.values()), 6)
    g = gates(final_sha)
    all_gates = all(v["result"] == "pass" for v in g.values())
    accepted = bool(ext_raw >= THRESHOLD and all_gates and valid)
    int_accepted = bool(int_raw >= THRESHOLD and valid)
    result = {
        "building_id": "stewart_center",
        "revision": "r01",
        "asset_path": ASSET_REL,
        "asset_sha256": final_sha,
        "expected_sha256": EXPECTED_SHA,
        "reviewer": REVIEWER,
        "reviewed_at": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace(
            "+00:00", "Z"),
        "review_type": "primary",
        "review_mode": "exterior_and_interior",
        "score": ext_score,
        "max_score": 10,
        "criteria": ext_criteria,
        "evidence": EVIDENCE,
        "reviewed_views": list_views(),
        "findings": EXT_FINDINGS,
        "uncertainties": UNCERTAINTIES,
        "gates": g,
        "failed_gates": [k for k, v in g.items() if v["result"] != "pass"],
        "acceptance_threshold": THRESHOLD,
        "threshold_approval": THRESHOLD_APPROVAL,
        "accepted": accepted,
        "interior": {
            "scored": True,
            "score": int_score,
            "max_score": 10,
            "criteria": int_criteria,
            "findings": INT_FINDINGS,
            "evidence": INT_EVIDENCE,
            "reviewed_views": list_int_views(),
            "accepted": int_accepted,
            "scope_exclusions": SCOPE_EXCLUSIONS,
        },
        "overall_accepted": bool(accepted and int_accepted),
        "valid": valid,
        "render_settings": RENDER_SETTINGS,
        "window_counts": RV + "window_counts.json",
        "viewpoint_coverage": RV + "viewpoint_coverage.json",
        "report": RV + "review.md",
    }
    if not valid:
        result["invalid_reason"] = ("Asset SHA-256 changed during the review: expected " + EXPECTED_SHA + ", found " +
                                    final_sha + ".")
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=True)
        fh.write("\n")
    print("exterior score %.6f (raw %r) accepted=%s" % (ext_score, ext_raw, accepted))
    for k, c in ext_criteria.items():
        print("  %-28s %.2f / %.1f (%d deductions)" % (k, c["awarded"], c["max"], len(c["deductions"])))
    print("interior score %.6f (raw %r) accepted=%s" % (int_score, int_raw, int_accepted))
    for k, c in int_criteria.items():
        print("  %-28s %.2f / %.1f (%d deductions)" % (k, c["awarded"], c["max"], len(c["deductions"])))
    print("gates:", {k: v["result"] for k, v in g.items()})
    print("valid:", valid, "sha:", final_sha)


if __name__ == "__main__":
    main()
