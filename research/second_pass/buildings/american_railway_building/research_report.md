STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/american_railway_building/README.md: appended 2026-12-09 post-review_r02 construction brief (4K S11 profiles/depths at 4.45 mm/px, NE/NW S17 verification, multi-view calibrated material table S20, interior evidence inventory)
- research/second_pass/buildings/american_railway_building/coverage_matrix.md: created canonical per-face/feature x source (S01-S20) matrix separating measured, observed, plan-backed, and bounded gaps
- research/second_pass/buildings/american_railway_building/viewpoint_log.json: created canonical 14-viewpoint camera log (V01-V14) spanning ground fitted pinholes, 4K homography, interior-outward stations, 35 m ECN webcam, elevated drone/aerial views, 3-in/6-in orthophotos, and 2018 LiDAR
- research/second_pass/buildings/american_railway_building/discrepancy_checklist.md: created canonical discrepancy checklist (D01-D29) adding post-review_r02 (9.50/10) r03 construction items D25-D29 alongside preserved D01-D24 history
- research/second_pass/buildings/american_railway_building/findings_r02_requests.md: appended post-review_r02 follow-up measurements (D25-D29) for r03
- research/second_pass/buildings/american_railway_building/research_report.md: updated report and ranked gap register after consuming review_r02 (commit bdd5bec9e) and adding S11-4K and S17-S20
- audit/american_railway_building/second_pass/reference_index.json: upgraded S11 with 4K (3262x3914) master provenance/measurements and added S17-S20
- audit/american_railway_building/second_pass/sources/photo_flickr_2018_sw_nw_4k_details.jpg: 4K S11 1:1 detail sheet (4-stone tablet joints, shouldered SW door surround, r=0.122 m saucer barn sconces, SW clear glass + roller shades, NW 8-blade louver)
- audit/american_railway_building/second_pass/sources/photo_structurepoint_ne_and_outward_windows.jpg: S17 native S05 NE zoom + interior-outward spoint_00/03/04 window proof sheet
- audit/american_railway_building/second_pass/sources/photo_elevated_obliques_ecn_walc.jpg: S18/S19 elevated oblique sheet (Purdue ECN cam18 Math roof 2015 winter/summer, Purdue Libraries 2017-08-02 WALC opening, Flickr 23053681713 CC BY 2.0 aerial)
- audit/american_railway_building/second_pass/sources/material_brick_limestone_calibration.jpg: S20 multi-view brick & limestone linear-RGB chroma/contrast calibration vs r02 matched render

Verified:
- `python -c "import json; [json.load(open(p, encoding='utf-8')) for p in ['audit/american_railway_building/second_pass/reference_index.json', 'research/second_pass/buildings/american_railway_building/viewpoint_log.json']]; print('JSON_OK')"` -> `JSON_OK`
- `python -c "import pathlib; s=pathlib.Path('audit/american_railway_building/second_pass/sources'); bad=[f.name for f in s.glob('*.jpg') if f.stat().st_size>3*1024*1024]; print('IMG_OK', len(list(s.glob('*.jpg'))), bad)"` -> `IMG_OK 27 []` (all 27 source JPEGs <= 0.75 MB)
- `S11` 4K (`3262x3914`, `4.45 mm/px`) + `S10` + `S03` cross-check (`photo_flickr_2018_sw_nw_4k_details.jpg`): proves SW tablet has 4 limestone ashlar blocks (`AMERICAN | RAILWAY | ASSOCIATION | BUILDING`, 3 flush joints at `24.65% / 46.70% / 77.38%`, outer ~3.9 cm margin only), SW door surround has `+0.050 m` shouldered crossette ears at `z=2.09-2.66 m` + `0.067 m` top cornice cap + jamb joints at `z=0.26, 1.00, 2.16 m`, gooseneck RLM sconces have `r=0.122 m` (`0.245 m` dia) shallow `0.045 m` saucer reflectors (`-18.7%` vs `r02`), and SW upper flanking + ground-left windows have clear reflective Low-E glass with interior white roller shades
- `S17` (`photo_structurepoint_ne_and_outward_windows.jpg`): native `2096x1034` `spoint_02` NE crop directly proves NE Corner B & A capped blocks, both continuous NE frieze belts, plain brick NE frieze (zero tablet/louver), zero NE `1926` blocks, and NE ground-window #1/#2 glass & white limestone sills (`z=1.21-1.39 m`) visible through the 1.95 m khaki gate slat gaps, while `spoint_00/03/04` prove post-2017 sash on NW upper bays 1-6 and NW ground bays 4-5
- `S20` (`material_brick_limestone_calibration.jpg`): matched SW pier linear-RGB measurement quantifies `r02` vs `S03` (`chroma [0.510, 0.268, 0.221]` vs `[0.487, 0.270, 0.243]`; `std_lin 0.060` vs `0.125`) and provides 4-class brick albedos + ~9-10 mm cool grey mortar
- GIS coordinate check (`official_purdue_buildings_wgs84_snapshot.json`): proves `S03` right-edge black fence (`bldg_x ~ 13.2, y ~ -4.3..-7.1`) lies outside RAIL `FID 110` (`bldg_x = 7.92..11.62, y = 0.97..4.14`) inside adjacent Mechanical Engineering service context

Unverified:
- Direct ground-level exterior photograph of the lower blank NE brick wall behind `FID 110` (`u_NE = 5.1-8.28 m`) and exact condenser model inside the locked 1.95 m `FID 110` enclosure (constrained by 2015 plans, 2018 LiDAR `2.0-2.7 m`, and 2025 6-inch ortho `S15`)
- Post-2017 ground-level exterior close-up of NW bays 1-3 (`u_NW = 0-7.5 m` near Corner A; upper sash verified from inside in `S17` `spoint_00/04`, ground bays 4-5 verified in `spoint_03`, full 6-bay masonry in `S12` & `S02 p.104`, unshadowed alley pavement in `S15`)
- Dimensioned architectural section drawings (vertical datums are photogrammetric + 4K brick-course-counted anchored to 2018 LiDAR coping `9.66 m +/- 0.03 m`)

Skipped (out of scope):
- Interior layout modeling (`mode: exterior_only`, `SESSION_2026-12-08.md` section A/C and `AGENT_BRIEF.md` section 1.6; interior evidence `spoint_00..04` + `S02` plans is catalogued for future full-campus 10/10 pass)
- Asset `.blend`, builder `.py` scripts, Blender renders, and modeler-owned `audit/american_railway_building/second_pass/{status.json,HANDOFF.md,coverage_matrix.md,viewpoint_log.json,discrepancy_checklist.md}` (`SESSION_2026-12-08.md` section C write set)

Concerns:
- `review_r02/result.json` (`bdd5bec9e`) scored `r02` at `9.50/10.0` exterior (7/7 exterior gates pass), noting `rossen_9_5_exterior_bar_met: true` while `exterior_accepted_10: false` (`accepted: false` for full 10/10 exterior+interior policy). Items `D25`-`D29` provide source-backed specifications to address every remaining exterior deduction (`-0.30` visual/material + `-0.20` coverage packaging).

---

## Ranked Gap & `r03` Action Register (2026-12-09)

| ID | Topic | `review_r02` Impact | Resolution Status |
| --- | --- | --- | --- |
| **D25** | Brick chroma & unit contrast (`S20`) | `-0.10` Materials | **Spec ready for `r03`:** 4-class linear RGB brick albedos + cool grey mortar to shift `chroma_R` `0.510 -> 0.486` and `std_lin` `0.060 -> 0.125`. |
| **D28** | SW shouldered door surround, 4-stone tablet, capped corner blocks & cornice ashlar/weathering (`S11 4K`, `S20`) | `-0.075` (`-0.025` Sig + `-0.05` Mat) | **Spec ready for `r03`:** `+5.0 cm` crossette ears (`z=2.09-2.66 m`), `0.067 m` cap & jamb joints on SW surround; 4th tablet joint (`AMERICAN\|RAILWAY` at `24.65%`); `0.07 m` corner-block caps; `~1.3 m` cornice/coping joints + rainwater streaks. |
| **D26** | SW upper flanking & ground-left clear Low-E glass + roller shades (`S10`, `S11 4K`, `S17`) | `-0.05` Windows | **Spec ready for `r03`:** replace opaque frosted-mint glass on SW upper rects (`u=1.91, 6.37`) & ground-left (`u=1.91`) with clear reflective Low-E glass + partially drawn interior white roller shades. |
| **D27** | Gooseneck RLM barn lamp saucer profile (`S11 4K`) | `-0.025` Signature | **Spec ready for `r03`:** `r=0.122 m` (`0.245 m` dia, `-18.7%`) × `0.045 m` shallow saucer brim below `0.080 m` neck + `0.142 m` canopy (`z=1.90 m`). |
| **D29 / G1-G3** | NE frieze/sills & NW sash git-committed proof (`S17`-`S19`) | `-0.20` Coverage | **Substantially closed in `sources/`:** `S17` commits visual proof of NE capped corners A & B, plain NE frieze, zero NE `1926` stones, NE ground sills through gate slats, and `spoint_00/03/04` NW sash; residual unphotographed surfaces are limited to blank NE lower brick behind `FID 110` (`u_NE > 5 m`), exact condenser model inside `FID 110`, and exterior ground brick of NW bays 1-3. |
