STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/wetherill_laboratory_of_chemistry/README.md: reconciled West facade to **19 columns total** (`RR13a`: plain brick NW corner with no quoins + 14 punched brick cols at ~2.77 m pitch [`1S05` double door + overdoor lantern under the 7th brick col N of pilasters, `y~+7.6`] + rusticated pier + 4 Ionic-pilaster bays [5 pilasters, `1S06` modern flush grey metal double door under 3rd pilaster bay, `y~-18.85`] + rusticated pier + 1 SW bay; `pbuildings:1170` clips the northernmost 5-6 brick cols at its left frame edge); confirmed East facade 17 cols (`RR13e`: plain brick NE corner, 4 Ionic-pilaster bays w/ 5 pilasters, `1S02` double door w/ `CHEMISTRY` hood & 2 jamb lanterns); added measured vertical belt/sill schedule (`RR13f`: Row D belt `+1.86..+2.35 m`, `0.90 m` brick band `+2.35..+3.25 m` below Row C sills).
- research/second_pass/buildings/wetherill_laboratory_of_chemistry/interior_layout.md: updated Room `281` & `277` (`Brown Archive`) from `SW-1..SW-7`-anchored 3x pixel calibration (`RR12a-f`: `277|281` wall at `x=-21.1 m`, `2H03` doors at `-28.3/-22.3/-15.4/-12.0 m`, `281->277` door at `y~-22.1..-22.6 m`, **3 yellow drum pendants just inside west portal at `x~-5.6 m`** proven by linear-LED occlusion in `reference_commons.jpg`, `277` `Brown Archive` extending to `SW-3|SW-4` pier `x~-26.6..-27.5 m`, north blue entry alcove `x=-13.3..-8.0` w/ white partition bar `y=-22.3..-22.9` + white enclosed room `x=-8.0..-4.4`).
- research/second_pass/buildings/wetherill_laboratory_of_chemistry/coverage_matrix.md: updated to 46 indexed sources, 19-col West schedule, and `RR12` Commons details.
- research/second_pass/buildings/wetherill_laboratory_of_chemistry/discrepancy_checklist.md: updated item #9 to 19 West columns + 0.90 m Row D belt-to-C-sill brick band.
- research/second_pass/buildings/wetherill_laboratory_of_chemistry/research_report.md: recorded completion of `RESEARCH REQUEST 12 (a-f)` and `RESEARCH REQUEST 13 (a-h)`.
- audit/wetherill_laboratory_of_chemistry/second_pass/reference_index.json: expanded to 46 entries with SHA-256 hashes (`rr12_rr13_west19_belts_281_proof` + updated `earchives_pbuildings_1170`).
- audit/wetherill_laboratory_of_chemistry/second_pass/sources/{rr12_rr13_west19_belts_281_proof.jpg,earchives_pbuildings_1170_west_14cols.jpg}: added pixel-calibrated RR12/RR13 proof sheet and updated `1170` caption.

Verified:
- Pixel-calibrated `wthr_floorplan_2.jpg` at 3x NEAREST against `SW-1..SW-7` (`15.405 px/m` X, `13.80 px/m` Y) and compared with `bcce_2006` + `reference_commons.jpg` -> confirmed `277|281` partition at `x=-21.1 m`, corridor doors (`-28.3, -22.3, -15.4, -12.0 m`), `281->277` door (`y~-22.1..-22.6 m`), **3** yellow drum pendants at `x~-5.6 m` (occluding the mid-room linear LED bar in `reference_commons.jpg`), `277` (`Brown Archive`) west boundary on `SW-3|SW-4` pier, and north alcove/enclosed-room layout (`RR12a-f`).
- Counted West & East exterior columns on `wthr_floorplan_3.jpg` + `sergeev_1999_june_nw_west.jpg` + `sv_northwest_2017` + `pbuildings:1170` + `pbuildings:1411` -> confirmed **19 West columns** (plain brick NW corner, 14 brick cols w/ `1S05` at 7th N of pilasters, 4 Ionic-pilaster bays w/ `1S06` modern flush grey metal double door at 3rd, 1 SW bay) and **17 East columns** (4 southern Ionic-pilaster bays w/ 5 pilasters & `1S02` double door + `CHEMISTRY` hood + 2 jamb lanterns; plain brick NE corner) (`RR13a,b,c,e`).
- Measured vertical schedules at 3x NEAREST on `pbuildings:1170` (`30.8 px/m`) and `pbuildings:1408` (`26.5 px/m`) from grade `-0.60 m` to eave `+14.90 m` -> confirmed Row D limestone belt sits at **`z=+1.86..+2.35 m`** with **`~0.90 m` (12-13 brick courses)** of red brick (`+2.35..+3.25 m`, holding brick vents and `1S05` overdoor lantern `z~+2.45..+3.05 m`) below Row C stone sills (`+3.25..+3.38 m`) (`RR13f`).
- Verified archival interior photograph `pbuildings:2368` (`sources/earchives_wthr_interiors_sheet.jpg`) of Mellon Chemistry Library `301` -> full-height two-tier glazed dark-wood bookcases with rolling ladder, shallow rectangular coffered plaster ceiling with stem opal globes, and long dark-wood reading tables (`RR13h`).

Unverified:
- Chemist inscriptions in the 4 West pilaster spandrels (`pbuildings:1170`, ~42 px wide), 4 East pilaster spandrels (`pbuildings:1411`), and `SW-6/SW-7` (21-28 px wide): no text list exists in `wetherill_landmark.html`, `UA136`, or `pbuildings`, and pixel resolution is below character legibility (`RR13d`, left blank).
- Interior photographs inside `281`'s north entry alcove (`y > -23 m`), inside `277` (`Brown Archive`), inside `WTHR 200`, or inside modern wet synthetic labs (unobtainable on public web).

Skipped (out of scope):
- Blender asset, builders, renders, `status.json`, `HANDOFF.md`, `deviations.md`, and `change_log.md` (modeler write set).

Concerns:
- none
