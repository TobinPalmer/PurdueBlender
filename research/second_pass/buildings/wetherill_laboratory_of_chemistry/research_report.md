STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/wetherill_laboratory_of_chemistry/research_report.md: initial ranked evidence gap audit on joining running building (brief 1.7 / 1.8), incorporating dossier gaps, interior_layout.md estimates, discrepancy_checklist.md open items, first-pass review notes, and modeler RESEARCH REQUESTs 1-7.

Verified:
- `python audit/second_pass_rossen_next30/tools/git_sync.py --building wetherill_laboratory_of_chemistry --status` -> confirmed handover commit `ab0c9a8f` ("research files handed to the research lead (brief 1.7)") and zero `review_r*` folders on disk (`status.json` `reviews: []`).
- Read `research/second_pass/buildings/wetherill_laboratory_of_chemistry/README.md` (lines 1-155), `interior_layout.md` (lines 1-124), `audit/wetherill_laboratory_of_chemistry/second_pass/reference_index.json` (28 entries), `coverage_matrix.md`, `discrepancy_checklist.md` (15 items), `viewpoint_log.json`, `research_notes.md`, `status.json`, `HANDOFF.md`, `change_log.md`, and first-pass `audit/wetherill_lab/REVIEW.md`, `independent_review.md`, `evidence.json`, and `reference_commons.jpg`.

Unverified:
- Ranked gaps 1-10 below remain open pending targeted source/photo/plan retrieval.
- No second-pass independent review (`review_r01`) exists yet; score-impact figures below are rubric-weighted estimates from `AGENT_BRIEF.md` section 10 rules 7-9.

Skipped (out of scope):
- Blender asset inspection, builder scripts, `status.json`, `HANDOFF.md`, and `change_log.md` edits (owned by modeler `7bf5eb53-f13f-46ee-80d3-fdb5f27cfe6d` under brief 1.7).

Concerns:
- `audit/wetherill_laboratory_of_chemistry/second_pass/coverage_matrix.md:43` states no interior photos of Leighty Commons or labs were found, whereas first-pass `audit/wetherill_lab/reference_commons.jpg` (from `https://www.chem.purdue.edu/commons/images/Leighty%20Commons%20Photos/commons1.jpg`, cited in `audit/wetherill_lab/evidence.json:83`) is already on disk and shows dark veined stone/marble piers, stepped coffered ceiling with cove lighting, cylindrical pendants, frosted-glass/brick study counter, and the 14-node cyan/green/pink/black caffeine sculpture; additional photos on `chem.purdue.edu/commons/` and the cited `BEPJuly2014.pdf` need immediate inspection under Gap 2 and Gap 4.
- Older second-pass helper tables (`coverage_matrix.md`, `discrepancy_checklist.md`, `viewpoint_log.json`, `research_notes.md`) sit in `audit/wetherill_laboratory_of_chemistry/second_pass/`; per brief 1.7 write sets and modeler handover, canonical updates will be maintained in `research/second_pass/buildings/wetherill_laboratory_of_chemistry/` plus `audit/wetherill_laboratory_of_chemistry/second_pass/reference_index.json` and `sources/`.

---

## Ranked Evidence Gap List (Highest Visual / Score Impact First)

Mode: `exterior_and_interior` (brief 1.5). Both exterior (10.0 max: Windows/openings 3.0, Signature architecture 2.5, Proportions/massing/roof 2.0, Materials/colour 1.5, Consistency 1.0) and interior (10.0 max: Floor levels/slabs 3.0, Layout/evidence 3.0, Signature spaces 2.0, Materials/ceilings/glazing 2.0) are scored.

### Gap 1: East facade opening schedule, bay pitch, and accessible entrance (`x ~ +38.5, y -28.3..30.7`)
- **Face / feature:** East elevation south (`y -28.1..3.75`) and north (`y 20.31..31.13`) of the Brown Laboratory connector, plus ground-floor openings and accessible east entrance under/at the connector.
- **Missing or doubtful:** Exact window column count per floor, horizontal bay spacing, ground-row D dark openings vs doors, and lower connector doorway geometry. Currently estimated in r01 using the south-wing ~3.17 m pitch because `maps_southeast_andrew_2019.png` is oblique/blurred at grade.
- **Where flagged:** Dossier `README.md:52,109,143,155`; `coverage_matrix.md:16-17,25`; `discrepancy_checklist.md:14,18` (open items #8, #12); `change_log.md:39,106`; Modeler `RESEARCH REQUEST 1`.
- **Likely effect on score:** **High (-0.3 to -0.6 exterior)** on *Windows and openings* (3.0) and *Consistency across views* (1.0), plus risk to the `reference_coverage` gate on `east` / `southeast` / `eye_east` views.

### Gap 2: Main entrance lobby and Leighty Commons interior configuration, finishes, and displays
- **Face / feature:** South pavilion entrance vestibule (`+0.80 m`), split-level stairs to 1st (`-0.6 m`) and 2nd (`+2.6 m`) floors, Leighty Commons lounge/Catalyst Cafe/display walls, and 20 ft caffeine-molecule sculpture mounting.
- **Missing or doubtful:** Exact stair arrangement behind the three south entrance doors (currently estimated as central half-flight up, side half-flights down); wall/pier finishes (r01 uses oak wood-panel wainscot to +2.3 m, whereas `audit/wetherill_lab/reference_commons.jpg` shows full-height dark veined stone/marble piers, brick/frosted-glass study counter divider, stepped plaster ceiling coffers, pendant lights, and linear wood-slat ceiling in the corridor beyond); Catalyst Cafe counter, Nobel laureate / multimedia displays, Ei-ichi Negishi bust, and exact hanging location of the caffeine sculpture.
- **Where flagged:** `interior_layout.md:56,85-95,104,122`; `coverage_matrix.md:37,43`; `discrepancy_checklist.md:17,21` (items #11, #15); first-pass `audit/wetherill_lab/independent_review.md:28,41,65`; Modeler `RESEARCH REQUEST 5`.
- **Likely effect on score:** **High (-0.5 to -1.0 interior)** across *Signature interior spaces* (2.0), *Layout follows evidence* (3.0), and *Interior materials, ceilings and lighting* (2.0).

### Gap 3: WTHR 200 lecture hall interior photos, rake section, bench, and ceiling (`x -9.5..9.5, y -16.6..5.3`)
- **Face / feature:** Primary tiered lecture hall WTHR 200 (1st-to-2nd floor central block).
- **Missing or doubtful:** Interior photographs verifying seat tier count/geometry (estimated 17 curved tiers rising `-0.6 m` to `+2.6 m`), north lecture bench / demonstration fume hood / chalkboards, rear projection booth (`~2.4 m` square on 2006 plan), wall treatments, and ceiling height/lighting (estimated flat at `z = 8.8 m` below the measured `11.3 m` roof).
- **Where flagged:** Dossier `README.md:151,155`; `interior_layout.md:73-81,104`; `coverage_matrix.md:36,43`; `discrepancy_checklist.md:16` (item #10); `change_log.md:106`; Modeler `RESEARCH REQUEST 5`.
- **Likely effect on score:** **High (-0.4 to -0.8 interior)** on *Signature interior spaces* (2.0) and *Floor levels and slabs* (3.0).

### Gap 4: Floor plans for 1st, 3rd, 4th, 5th (attic), and basement; SW/SE stairs; 1st-floor lecture rooms
- **Face / feature:** Multi-floor interior plans (`B, 1, 3, 4, 5`), SW stair (`x -37.7..-35.1, y -20..-17.8`), SE stair (`x 32.7..36.0, y -19.7..-17.8`), WTHR 120 (east court 1st floor), WTHR 104 / 160 / 172 (1st-floor lecture rooms), and 3rd-floor NMR rooms 365/367/369.
- **Missing or doubtful:** Only the historical 2006 BCCE 2nd-floor plan is in the dossier. Floors 1, 3, 4, and 5 are extrapolated estimates; basement (`~-4.2 m`) lacks room inventory (though excluded from geometry per `sp_render` ground constraint, brief 1.5); SW and SE stairs shown on the 2006 2nd-floor plan are omitted in r01 (replaced by labs due to suspected south-window conflict); exact 1st-floor locations of WTHR 104, 160, and 172 are estimated. Also check `https://www.chem.purdue.edu/docs/chemsafety/bep/BEPJuly2014.pdf` (cited in `audit/wetherill_lab/evidence.json:103`) and Purdue campus/chemistry maps.
- **Where flagged:** Dossier `README.md:72,151,155`; `interior_layout.md:9,14,59-71,104,108-109,118`; `coverage_matrix.md:33-35,39`; `discrepancy_checklist.md:15,21` (items #9, #15); `HANDOFF.md:48-49`; `change_log.md:102-105`; Modeler `RESEARCH REQUEST 6`.
- **Likely effect on score:** **Moderate-to-high (-0.4 to -0.7 interior)** on *Layout follows evidence* (3.0) and *Floor levels and slabs* (3.0), particularly for omitting two stairs present in the 2006 plan.

### Gap 5: NE block north and east elevations (`x 17.4..38.5, y 20.3..31.1`)
- **Face / feature:** Northeast wing north face (`x 17.36..38.44, y ~31.0`) and east face north of the Brown connector (`y 20.31..31.13`).
- **Missing or doubtful:** Window column counts per floor, ground-row D grey infill panels vs windows, and any service doors. Currently assumed to mirror the 6-column NW block because `streetview_northeast_connection_2017.png` suffers from sun flare and tree cover.
- **Where flagged:** Dossier `README.md:51,142,155`; `coverage_matrix.md:15,17,25`; `discrepancy_checklist.md:14,19` (open items #8, #13); `change_log.md:38,106`; Modeler `RESEARCH REQUEST 2`.
- **Likely effect on score:** **Moderate (-0.2 to -0.4 exterior)** on *Windows and openings* (3.0) and *Consistency across views* (1.0) in `north` and `northeast` renders.

### Gap 6: South-wing scientist name panels (complete inventory and column-by-column positions)
- **Face / feature:** Limestone spandrel panels between rows C and B across the 7 west-wing columns (`x -34.9..-15.8`) and 7 east-wing columns (`x 17.0..36.0`) on the south facade.
- **Missing or doubtful:** Exact column assignment of `FARADAY, GIBBS, PASTEUR, RAMSAY` on the south-west wing (currently assumed on the 4 columns closest to the pavilion), and whether the outer 3 west-wing columns and outer 4 east-wing columns (beyond `BUNSEN, CURIE, DALTON`) carry engraved scientist names or plain recessed panels. Note: first-pass `additional_download_index.json` also recorded an unretrieved ACS commemorative booklet PDF (bot-gated on acs.org) that may have mirrors or archival descriptions on `purdue.edu`.
- **Where flagged:** Dossier `README.md:47,87-88`; `research_notes.md:52-53`; `discrepancy_checklist.md:9` (open item #3); `change_log.md:34-35,106`; Modeler `RESEARCH REQUEST 3`.
- **Likely effect on score:** **Moderate (-0.2 to -0.4 exterior)** on *Signature architecture* (2.5) in south / oblique close-ups.

### Gap 7: Light courts, east-court raised monitor, rooftop penthouse, and stack clusters
- **Face / feature:** West light court (`x -26.5..-14, y -17..-3.3`, roof `3.3 m`), WTHR 200 light well (`x -9.5..9.5, y -16.6..5.3`, roof `11.3 m`), east light court and raised monitor (`x 15..26, y -15..-3`, roof `3.5-5.2 m`), rooftop penthouse (`~22 m`), and fume-hood stack clusters.
- **Missing or doubtful:** Oblique aerial or upper-level imagery showing court-wall window rhythm/heads/sills (currently estimated as `3.0-3.2 m` bays), the physical appearance of the raised structure in the east court (skylight/laylight monitor vs mechanical curb/gable), and current (post-2018) arrangement/materials of the penthouse and exhaust stacks (`aerial_world_imagery.png` acquisition date unknown; `in2018_lidar` is April 2018).
- **Where flagged:** Dossier `README.md:26,38,64,117,155`; `interior_layout.md:25-29`; `coverage_matrix.md:19-21,25`; `change_log.md:50-51`; first-pass `independent_review.md:29,42`; Modeler `RESEARCH REQUEST 4`.
- **Likely effect on score:** **Moderate (-0.2 to -0.4 exterior / -0.1 to -0.2 interior)** on *Proportions, massing and roof* (2.0) and court cutaway/roof views.

### Gap 8: West facade northern bays, ground-row D details, and SW pilaster asymmetry (`x ~ -38.5, y -28.5..30.6`)
- **Face / feature:** West elevation northern wing-type section (`s ~ 22.9..55.9 m` from SW corner), ground-row D openings/panels, and SW 4-pilaster composition (`s ~ 6.5..20.5 m`).
- **Missing or doubtful:** `oep_wthr_png` is a single SW oblique; northern bays are foreshortened and partially tree/grade-occluded at row D; no frontal west photograph or historical phase record yet explains the SW pilastered section (1928-1930 Phase I library/auditorium wing vs later northern expansion).
- **Where flagged:** Dossier `README.md:50,64,74,128,139,155`; `coverage_matrix.md:12,25`; `discrepancy_checklist.md:15` (open item #9).
- **Likely effect on score:** **Low-to-moderate (-0.15 to -0.3 exterior)** on *Windows and openings* (3.0) and *Proportions, massing and roof* (2.0) in `west` and `northwest` renders.

### Gap 9: Research laboratory and corridor interiors; post-2017 AC units and recessed door leaves
- **Face / feature:** Typical upper-floor research labs and corridors (interior); south portico recessed door leaves (`S-D1..D3`), north recess door (`N-G7` at col 10), and current window-mounted AC unit positions (exterior).
- **Missing or doubtful:** No verified Wetherill lab or standard corridor photos in the dossier (note: `sergeev_1999_page.html` lists 1999 Wetherill lab thumbnails `75-12` and `75-17` on `asergeev.com` not yet inspected, plus Purdue Chemistry news/facilities pages); window AC units in `purdue_front.jpg` and 2017 north Street View are unverified for current count/locations; recessed door leaf divisions are dark/unclear.
- **Where flagged:** Dossier `README.md:11,60,84-86,105,117,155`; `interior_layout.md:97-100,120,124`; `coverage_matrix.md:40,43`; `change_log.md:109`; Modeler `RESEARCH REQUEST 5`.
- **Likely effect on score:** **Low-to-moderate (-0.15 to -0.3 interior; -0.1 to -0.2 exterior)** on *Interior materials, ceilings and lighting* (2.0) and close-up entrance/north fidelity.

### Gap 10: Multi-daylight brick, Indiana limestone, tile roof, and copper cornice colour reference
- **Face / feature:** Exterior material palette across all elevations (red-brown brick with darker headers, Indiana limestone trim, clay/red roof tile band, dark charcoal sashes, greenish roof cornice).
- **Missing or doubtful:** Neutral daylight colour cross-check (avoiding sunlit warm bias, snow bounce, or NE sun flare) and confirmation from archival/architectural descriptions that the greenish dentil cornice is patinated sheet copper rather than painted metal or stone.
- **Where flagged:** Dossier `README.md:11,28,60,115`; first-pass `independent_review.md:27`; Modeler `RESEARCH REQUEST 7`.
- **Likely effect on score:** **Low-to-moderate (-0.15 to -0.3 exterior)** on *Materials and colour* (1.5).

---

## Summary of Dossier Estimates, Unobtainable Items, and Open Discrepancies Covered Above
- **Open items in `discrepancy_checklist.md`:** `#3` wing name panels (Gap 6), `#8` E/NE window rhythm estimates (Gaps 1, 5), `#9` west facade asymmetry cause (Gaps 4, 8), `#10` WTHR 200 vertical section estimate (Gap 3), `#11` Leighty Commons fit-out estimate (Gap 2), `#12` east face column count (Gap 1), `#13` NE block north face (Gap 5), `#15` 2006 plan vs 2014 Commons renovation (Gaps 2, 4).
- **Previously failed / gated downloads (`additional_download_index.json`, `reference_download_index.json`):** Flickr static URL `28299774094` (HTTP 403 -> inspect Flickr photo page or Purdue mirrors if public); `acs.org` landmark page and commemorative booklet PDF (anti-bot challenge -> never bypass; check Purdue Chemistry / Purdue e-Archives copies instead).
