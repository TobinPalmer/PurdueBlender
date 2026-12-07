STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/american_railway_building/research_report.md: updated ranked gap audit (G01-G08) after resolving/narrowing all 6 modeler requests with sources S10-S16
- research/second_pass/buildings/american_railway_building/findings_r02_requests.md: detailed per-request measurements and proofs for RESEARCH REQUESTS 1-6
- research/second_pass/buildings/american_railway_building/README.md: updated second-pass addendum with S10-S16 evidence, SE 2.44 m storefront, frieze belts, BOTH '1926' SW date stones, NW frieze louver, 3-course base soldier band, 2023/2025 orthophoto roof vent coordinates, and 1997 Historic DB phase closure
- audit/american_railway_building/second_pass/reference_index.json: added sources S10-S16 and outward-window notes on S05 (spoint_00/04)
- audit/american_railway_building/second_pass/sources/photo_purdue_reenvisioning_2018_sw_se.jpg: S10 Purdue CoE 2018 Space Master Plan p.11 leaf-off SW+SE+NE-gate photo (991x1046)
- audit/american_railway_building/second_pass/sources/photo_flickr_2018_sw_nw_alley.jpg: S11 Flickr 46819928604 (2018-05-28) post-2017 SW + NW alley photo (853x1024)
- audit/american_railway_building/second_pass/sources/photo_flickr_2005_sw_nw_full.jpg: S12 Flickr 64974700 (2005-11-19) frontal SW + full 6-bay NW raking photo (800x600)
- audit/american_railway_building/second_pass/sources/photo_earchives_1926_pbuildings_1871.jpg: S13 Purdue e-Archives pbuildings #1871 scan of 1926 print (638x430)
- audit/american_railway_building/second_pass/sources/ortho_indiana_2023_3in.jpg: S14 Indiana GIO 2023 3-inch (0.0762 m/px, CC0) leaf-off orthophoto crop (800x800)
- audit/american_railway_building/second_pass/sources/ortho_indiana_2023_3in_roof_grid.jpg: S14 roof 1-m homography grid overlay (1120x1040)
- audit/american_railway_building/second_pass/sources/ortho_indiana_2025_6in_leafon.jpg: S15 Indiana GIO 2025 6-inch (0.1524 m/px, CC0) leaf-on COG crop upscaled 3x (660x660)
- audit/american_railway_building/second_pass/sources/map_historic_db_phases_overlay.jpg: S16 Purdue Historic Campus DB OBJECTID=50 (1926-1997) vs OBJECTID=52 (1997-present) vs FID 107/110 plot (1200x560)
- audit/american_railway_building/second_pass/sources/proof_sw_tablet_blocks_louver.jpg: 6x/3x annotated proof sheet of both '1926' SW date blocks, 3-stone tablet joints/border, and NW frieze louver (1500x1100)

Verified:
- `python -c "import json; json.load(open('audit/american_railway_building/second_pass/reference_index.json', encoding='utf-8'))"` -> valid JSON (S01-S16)
- REQUEST 1 (NW face): S11 (2018-05-28) + S05 (`spoint_00`/`04` outward views) + S12 + S15 confirm all 6 NW bays have post-2017 black/dark-bronze 3-tier arched upper sash and frosted/tinted ground sash (zero doors, zero AC units), continuous frieze belts and 3-course base soldier band, PLUS an active dark 8-blade louver vent (~0.41 x 0.50 m, z ~7.10-7.60 m) centred over NW bay 6 (`u_NW = 13.81 m` from corner A)
- REQUEST 2 (NE face & yard): S05 `spoint_00` confirms NE upper `rect-arch-rect` post-2017 sash divisions looking out at ME's 1932 herringbone brick; S10 + S05 + S15 reconcile the ~1.95 m tan/khaki-bronze SE slat gate with the dark bronze/black NE/NW yard security fence, and S14/S15 prove the small bronze canopy at far right of S05 belongs to ME (~8 m east of B), not RAIL
- REQUEST 3 (Roof): S14 (2023 3-inch CC0 ortho, 4-corner coping homography) + S15 (2025 6-inch CC0 ortho) + S07 (2018 LiDAR, 453 inner points) prove NO roof hatch, NO RTUs, two ~0.20-0.25 m dia x ~0.40-0.45 m tall pipe vents at `(u_SW=5.92, v_SE=3.94; local -1.90, -2.09)` and `(u_SW=9.23, v_SE=3.71; local +0.80, -0.17)`, and a low drain strainer (<0.10 m) at `(u_SW=1.74, v_SE=3.73; local -5.01, -4.90)`
- REQUEST 4 (SE storefront): S10 (leaf-off SSW oblique) plumb-line check against Upper Arches 3 & 4 confirms `r02` frame `u_SE = 6.62-9.06 m` and mullions `7.44 / 8.35 m` within 0.01-0.04 m, matte-black/dark-bronze finish, concrete landing pad (~2.6 x 1.7 m, ~0.14 m curb) with dark mat, and 3-course (~0.21 m) vertical-soldier base course
- REQUEST 5 (SW tablet & date stones): S11 (grazing sun, 2D planar homography rms 1.63 px) + S10 + S12 brick counts prove BOTH left (`u_SW = 1.910 m`) and right (`u_SW = 6.370 m`) limestone blocks are symmetrically centred over the 13-soldier-brick window lintels (`0.00 ± 0.01 m` offset) and BOTH are incised `1926`; tablet is 3 stones (`RAILWAY|ASSOCIATION` at 47.3%, `ASSOCIATION|BUILDING` at 76.6% — within 1.5-3.5 cm of `r02`), `z ~7.11-7.60 m`, with a ~3.5-4 cm raised perimeter panel border
- REQUEST 6 (1997 footprint phase, D13): S16 live query of `collections.lib.purdue.edu/campus/buildings/37` + `mapsweb.lib.purdue.edu` FeatureServer `OBJECTID IN (50, 52)` proves `OBJECTID=50` (1926-1997) equals FID 107 to 0.03 m, and `OBJECTID=52` (1997-present, *"In 1997 an air conditioning unit was added"*) is FID 107 unioned with FID 110; the 1926 brick shell never changed

Unverified:
- Ground-level exterior photo of the lower NE brick wall below the 1.95 m equipment-yard fence and exact condenser model inside shadowed FID 110 (no public ground photo inside the locked yard found; constrained by 2015 plans, 2018 LiDAR 2.0-2.7 m, and 2025 ortho)
- Ground-level post-2017 exterior close-up of NW bays 1-4 (`u_NW = 0-10 m` near corner A; upper windows verified from inside via `spoint_00`/`04`, alley floor verified unshadowed in 2025 ortho S15, pre-2017 masonry verified in S12 and S02 p.104)
- Purdue Exponent 2025-05-22 article (`HTTP 429` rate limit) and `archives.lib.purdue.edu` (`HTTP 403` Forbidden) skipped per section 6 rules

Skipped (out of scope):
- Interior layout and room walls (`mode: exterior_only`, AGENT_BRIEF.md section 1.6)
- Asset geometry, Blender renders, and `audit/american_railway_building/second_pass/{discrepancy_checklist.md,coverage_matrix.md,viewpoint_log.json}` (owned by modeler `44c39c05-3820-4f09-9eac-e5ec8c66843b` per literal brief 1.7 write sets)

Concerns:
- Modeler is still running (waiting for `FINISHED` signal before sending `RESEARCH DONE` to coordinator); standing by for any follow-up `RESEARCH REQUEST` after `review_r02`.

---

## Ranked Evidence Gap List (updated after S10–S16 hunt, 2026-12-07)

| Rank / ID | Face or Feature | Original Gap | Resolution / Remaining Limit | Modeler Request | Status |
| --- | --- | --- | --- | --- | --- |
| **G01** | **NW long face** (alley side, A->D) | Only steep pre-2015 oblique (`S02` p.104); post-2017 treatments inferred (-0.10 to -0.15 pts). | **Substantially closed:** `S11` (2018-05-28) directly photographs post-2017 NW bays 5–6 in sun, `S05` (`spoint_00`/`04`) shows all 6 NW upper arches from inside, `S15` (2025 ortho) shows unshadowed NW alley with zero doors/AC units, and `S11` reveals an **active dark 8-blade louver (~0.41 x 0.50 m, z 7.10–7.60 m) in the NW frieze over bay 6 (`u_NW = 13.81 m`)**. Minor residual limit: bays 1–4 exterior brick seen pre-2017 (`S12`, `p.104`) + overhead (`S15`) + inside (`spoint_00`/`04`). | REQUEST 1 | **Closed (minor residual on bays 1–4 exterior)** |
| **G02** | **NE short face** (B->A) & **FID 110 yard** | Lower NE wall behind fence unphotographed; upper storey foreshortened; fence/canopy/units estimated (-0.05 to -0.10 pts). | **Partially closed:** `S05` `spoint_00` directly confirms post-2017 NE upper `rect-arch-rect` sash from inside; `S10`+`S05`+`S15` reconcile the 1.95 m tan/khaki SE slat gate + dark NE/NW metal fence; `S14`/`S15` prove the far-right bronze canopy in `S05` is on ME (exclude from RAIL); `S16` proves FID 110 is the 1997 AC yard. Lower wall below 1.95 m fence & exact condenser unit inside shadowed yard remain plan/LiDAR/ortho-constrained estimates. | REQUEST 2 | **Narrowed (lower wall behind fence unobtainable publicly)** |
| **G03** | **Roof** (vents, hatches, drainage) | Esri aerial (`S06`) too blurry; 2 vents approximate (-0.05 pts). | **Closed:** `S14` (2023 3-inch CC0 ortho, homography-rectified) + `S15` (2025 6-inch CC0 ortho) + `S07` LiDAR prove NO roof hatch, NO RTUs, two ~0.22 m dia x ~0.42 m tall pipe vents at `(u_SW=5.92, v_SE=3.94)` and `(u_SW=9.23, v_SE=3.71)`, low drain strainer at `(1.74, 3.73)`, and ~2.1% membrane slope down toward SE. | REQUEST 3 | **Closed** |
| **G04** | **SE ground storefront** (`u` 6.62–9.06 m) | Left jamb/mullion occluded by shrubs in `S05` (-0.20 pts + gate fail in `r01`). | **Closed:** Leaf-off `S10` (from SSW) confirms `u_SE = 6.62, 7.44, 8.35, 9.06 m` (`±0.03 m`), matte-black/dark-bronze frame, concrete landing pad (`~2.6 x 1.7 m`, `~0.14 m` curb) with dark mat (`S10`, `S14`), and 3-course (`~0.21 m`) vertical-soldier base course. | REQUEST 4 | **Closed** |
| **G05** | **SW tablet, date stones & frieze** | Left block assumed plain & 0.125 m off-centre in `S03`; tablet joints/serifs from oblique (-0.10 pts). | **Closed (with key model fix):** `S11` + `S10` prove **BOTH left (`u=1.910 m`) and right (`u=6.370 m`) blocks are incised `1926`** and brick-count-verified dead-centred (`±0.01 m`); 3-stone tablet joints confirmed at 47.3% / 76.6% (`±0.03 m` of `r02`), `z ~7.11–7.60 m`, with ~3.5–4 cm raised perimeter panel border. | REQUEST 5 | **Closed** |
| **G06** | **Vertical datums & base course** | Photogrammetric datums only; base strip estimated (`D14`). | **Narrowed:** Brick course counts (`0.0715 m/course` in `S10`, `S11`) cross-check `S05`+LiDAR datums to `±0.02–0.03 m` and establish the 3-course (`~0.21 m`) vertical-soldier water-table base band above a thin concrete foundation edge. | — | **Closed (to +/-0.03 m)** |
| **G07** | **1997 footprint phase (`D13`)** | Only `open` row in `discrepancy_checklist.md` (DB timed out earlier). | **Closed:** `S16` (`OBJECTID=50` & `52` polygons + Building 37 record) proves `1926–1997` = `FID 107` (to `0.03 m`) and `1997–present` = `FID 107` union `FID 110` (1997 AC unit addition); brick shell unchanged. | REQUEST 6 | **Closed** |
| **G08** | **Dossier `README.md` stale claims** | Stale `r01` 1.78 m double door, missing frieze belts, "no NW photo". | **Closed:** `README.md` second-pass addendum updated to match `S01–S16`. | — | **Closed** |
