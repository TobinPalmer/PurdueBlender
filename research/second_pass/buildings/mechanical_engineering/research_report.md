STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/mechanical_engineering/facade_and_detail_schedules.md: complete per-face opening schedules, calibrated `(u, v)` entry positions, `M23`-calibrated 1932 portal/pavilion/crest geometry (`REQ 10`), `gw_low` 5-skylight + opaque mechanical penthouse + 1948/1942 roof hatch verification (`REQ 9`), `FID108` GIS/LiDAR measurements (`REQ 10e`), measured `I22` section table, and calibrated Heavilon clock dimensions (`REQ 1-10`, `G01-G10`)
- research/second_pass/buildings/mechanical_engineering/interior_layout.md: added `I22-I44` evidence, measured `I22` cross-section heights & `3'-8"` (`1.118 m`) inter-wing offsets, calibrated Heavilon clock geometry, `REQ 9` atrium 5-skylight ceiling coffer & `GF` tile orientation, `REQ 11` plaque/tour-verified locations for `I28` (`1929 F1` `1042/1044/1048`), `I38` (`1932 G` SE glazed-brick History Wall), `I40` (`1932 F1` donor wall & `1062/1064` blue-tile restroom core), `I35` (`1929 G` shop corridor walls & flammable cabinet), `I31` (`1034/1044`), and `I32/I42` (`1057`), plus SMAS Basement room schedule (`B024-B086`, `B102-B172`, `BE02-BE04`)
- research/second_pass/buildings/mechanical_engineering/README.md: added split-research summary (`M16-M26`, `I22-I44`, `T05-T07`) and link to `facade_and_detail_schedules.md`
- research/second_pass/buildings/mechanical_engineering/research_report.md: updated status of gaps `G01-G10` and `RESEARCH REQUEST 1-11`
- audit/mechanical_engineering/second_pass/reference_index.json: expanded to 71 verified image/plan/point-cloud sources (`M16-M26`, `I22-I44`) and 7 text sources (`T05-T07`) with SHA-256 hashes
- audit/mechanical_engineering/second_pass/sources/aerial_2022/ren22_p03_aerial_unannotated.jpg: `M16` un-annotated 2048x1404 3D oblique aerial
- audit/mechanical_engineering/second_pass/sources/aerial_2023/indiana_igio_2023_ortho_6in.jpg: `M17` 2023 CC0 Tippecanoe 6-inch leaf-off orthophoto (`in2023_30001885_06`)
- audit/mechanical_engineering/second_pass/sources/flickr/flickr_23053681713_wsw_aerial_2015.jpg: `M18` CC BY 2.0 WSW oblique aerial showing Gatewood W & S faces
- audit/mechanical_engineering/second_pass/sources/flickr/flickr_23053681713_me_crop.jpg: 4x detail crop of ME/Gatewood W & S faces from `M18`
- audit/mechanical_engineering/second_pass/sources/flickr/flickr_18324634072_nw_aerial_2015.jpg: `M19` NW oblique aerial showing Courtyard light-well inner walls
- audit/mechanical_engineering/second_pass/sources/portal_2025/ren22_p01_portal_carving_closeup.jpg: `M20` 1584x2048 close-up of 1932 portal carving, crest & triple F3 windows
- audit/mechanical_engineering/second_pass/sources/commons/commons_2012_dd19_overcast.jpg: `M25` CC BY-SA 3.0 single-exposure overcast colour reference (1932 vs Gatewood)
- audit/mechanical_engineering/second_pass/sources/msktd_2025/msktd_v12_portal_interior_view.jpg: `M26` post-2025 1932 portal entrance & interior landing view
- audit/mechanical_engineering/second_pass/sources/plans_2022/ren22_p03_wing_heights_section.jpg: `I22` dimensioned orthographic cross-section (Gatewood vs 1932 Bar)
- audit/mechanical_engineering/second_pass/sources/plans_2022/ren22_p03_1929_historic_highbay.jpg: `I41` historic 1929 8-bay high-bay lab interior photo
- audit/mechanical_engineering/second_pass/sources/study_2015/study2015_p25_code_story_counts.jpg: `I23` Ralph Gerdes Code Study story/basement counts per wing
- audit/mechanical_engineering/second_pass/sources/study_2015/study2015_p51_basement_room_schedule.jpg: `I24` Purdue SMAS Basement room list (`B024-B086`, `B102-B172`)
- audit/mechanical_engineering/second_pass/sources/tour_2025/tour_clock_closeup.jpg: `I25` frontal close-up of 1895 Heavilon Hall clock, stand & pendulum vitrine
- audit/mechanical_engineering/second_pass/sources/tour_2025/tour_machine_shop.jpg: `I34` 1929 Ground-floor Manufacturing Studio photo
- audit/mechanical_engineering/second_pass/sources/tour_2025/tour_instructional_hall.jpg: `I37` First-floor Instructional Labs corridor photo
- audit/mechanical_engineering/second_pass/sources/tour_2025/tour_historywall.jpg: `I38` Ground-floor exposed original brick History Wall photo
- audit/mechanical_engineering/second_pass/sources/msktd_2025/msktd_v15_portal_stair.jpg: `I27` post-2025 renovated 1932 portal hall & switch-back stair
- audit/mechanical_engineering/second_pass/sources/msktd_2025/msktd_v17_bar_corridor.jpg: `I28` post-2025 renovated 1932 bar main corridor
- audit/mechanical_engineering/second_pass/sources/msktd_2025/msktd_v11_controls_lab.jpg: `I29` post-2025 renovated controls/electronics lab
- audit/mechanical_engineering/second_pass/sources/msktd_2025/msktd_v18_instructional_lab.jpg: `I30` post-2025 renovated multi-bench instructional lab
- audit/mechanical_engineering/second_pass/sources/msktd_2025/msktd_v16_blue_conf_room.jpg: `I31` post-2025 renovated blue-accent conference room
- audit/mechanical_engineering/second_pass/sources/msktd_2025/msktd_v14_stair_and_collab.jpg: `I32` post-2025 fire-stair door & green collaboration room
- audit/mechanical_engineering/second_pass/sources/msktd_2025/pepper_computer_classroom.jpg: `I33` post-2025 renovated computer classroom
- audit/mechanical_engineering/second_pass/sources/interior/gallery_26.jpg: `I42` 1932 Bar F1 green collaboration room `1057` (`REQ 11e` & `REQ 10b`)
- audit/mechanical_engineering/second_pass/sources/interior/gallery_27.jpg: `I43` 1929 Ground corridor looking NW toward 1932 T-junction (`REQ 11b, 11d`)
- audit/mechanical_engineering/second_pass/sources/study_2015/study2015_p81_mech_third.jpg: `I44` Loftus Engineering Existing Third-Floor Mechanical Plan (`REQ 9` 5 skylights)

Verified:
- `python "...\_update_index_req9_11.py"` -> `Verified 70 source files on disk; total sources=71` (all local file paths asserted present on disk, all newly added JPEGs <= 621 KB and <= 2048 px long edge)
- Calibrated `M23` (`75.39 px/m` from `265 px = 3.515 m` regular bay pitch; square pixels verified by semicircular arch `R_x = 152.5 px, R_y = 153.0 px`), `M20`, `I02-I05`, `I10-I14`, `I44`, `GIS FID108`, and `2018 LiDAR` (`8,625` non-ground pts in `gw_low`) to resolve `RESEARCH REQUEST 9, 10, and 11`
- Calibrated `study2015_p43..p46` (`15.181 px/m` in `u`, `15.006 px/m` in `v`) against `M16` and `M17` to verify exact bay counts and `(u, v)` coordinates across all five wings (`facade_and_detail_schedules.md`)
- Checked IGIO `Indiana_Current_Imagery` catalog (`OBJECTID=1` `Indiana_2025_SPW_2ft` returned `NoData` over Tippecanoe; `OBJECTID=272464` `in2023_30001885_06` 6-in 2023 ortho is latest state tile)

Unverified:
- Close eye-level post-2023 ground photographs inside the narrow NE service alley (`1942/48 NE`), enclosed central light court (`1929 NE`), and SE shipping court (`1929/1942 SE`) were not found in public non-StreetView web sources (Wikimedia, Flickr, Purdue pages, MSKTD, Pepper); opening counts and positions on those faces are instead verified by cross-matching `M16` (2048px oblique aerial), `M17` (2023 6-in leaf-off orthophoto), `M05-M07` (2015 winter ground photos), `I02-I05` (to-scale CAD existing plans), and `T05` (MSKTD confirmation that the 2023-2025 renovation remained inside the existing building envelope).
- Proprietary brick manufacturer/blend SKU, limestone quarry grade, and clay roof tile SKU are not publicly published; colours remain matched to overcast (`M25`, `M05-M07`) and daylight (`M01-M03`, `M21-M23`) photographs.
- Post-2025 interior photos of Research Lab `1164` (high bay + crane) and the interior of the `1942/48` wing were not found in public galleries (`1164` was excluded from the 2023-2025 renovation scope, `T05`).

Skipped (out of scope):
- Asset `.blend`, builder scripts (`tools/r03_parts/`), `status.json`, `HANDOFF.md`, `change_log.md`, and audit-root `coverage_matrix.md` / `viewpoint_log.json` / `discrepancy_checklist.md` (modeler write set per brief 1.7; updates communicated via `facade_and_detail_schedules.md` and `RESEARCH ANSWER 1-8`)

Concerns:
- Key geometry refinements surfaced by the new evidence for `r04+` (detailed in `facade_and_detail_schedules.md`):
  1. **1942 NE Glass-Block East Entrance (`REQ 1`):** exact position is **Bay 7** from 1932 (`centered at v = 41.3 m`, `v ~ 39.8..42.8 m`), with `8x12` glass block above an open limestone door frame + semicircular arched lamp medallion, and diamond-brick top panels on flanking bays.
  2. **1929 NE Light Court (`REQ 1`):** `8` wide paired industrial bays (`pitch = 5.15 m` on `v = 25.5..67.38 m`, vs `r03` `pitch = 4.5 m`).
  3. **Gatewood Courtyard Block `g3` (`REQ 2`):** South face has **6 window columns in 3 pairs (`[2] - pier - [2] - pier - [2]`)** across 4 rows (vs uniform `9-10` columns at `pitch = 3.4 m`), and the **light-well inner walls are pale buff/stone panels (`4` bays)** rather than red brick.
  4. **Gatewood East Service Block `gw_east` (`REQ 2`):** South wall `u = 9.4..21.5, v = 54.0` (backing restrooms `1195/1197`) and East wall `v = 44..54, u = 26.8` have **no windows** (`blank brick`), with 1 stair window bay at `u ~ 22..25`.
  5. **Heavilon Clock (`REQ 8`):** sits in an **open dark-bronze double-tube steel arch frame (`2.15 x 2.55 m`)** over an **exposed green cast-iron cabriole-legged movement table** (not an enclosed wooden grandfather case), with clear `0.88 m` center window, `IIII` at 4 o'clock, frameless glass front rail, and `1.05 m` stainless/glass pendulum vitrine below the soffit.

---

# Evidence Gap Register — Updated Status (2026-12-07)

| ID | Request | Face / Space | Status | Resolution & Remaining Limitation |
| --- | --- | --- | --- | --- |
| **G01** | **REQ 1** | 1932 NE/SE, 1929 NE/SE/SW, 1942/48 NE/SE/SW | **CLOSED (aerial + ortho + CAD plans; ground alley photos partial)** | Exact bay counts, sash types, and `(u, v)` entry positions verified via `M16`, `M17` (2023), `M05-M07`, `I02-I05`, and `T05` (`1942` glass-block entry at `v = 41.3 m`; `1929` NE `8` bays at `5.15 m` pitch; `1942` SE central ground exit doors). Post-2023 close ground alley photos are unobtainable without disallowed Street View. |
| **G02** | **REQ 2** | Gatewood W/S, Courtyard Block, Light Well, `gw_east` S | **CLOSED (2023 6-in ortho + obliques + CAD plans)** | `M17` (2023) + `M18` + `M19` + `M24` + `I03-I05` verify `g2` W (`5` cols x `3` rows) & S (`3` cols x `3` rows), `g3` S (`6` cols in `3` pairs `2+2+2` x `4` rows, `13.0 m` stringcourse flush with `g2` + `16.5 m` stringcourse), pale buff `4`-bay light-well inner walls, and blank restroom stretches on `gw_east`. |
| **G03** | **REQ 3** | 1932 NW Historic Portal & Pavilion | **CLOSED** | `M20` (1584x2048), `M21`, `M22`, `M23`, `M26` resolve 11 alternating smooth/carved voussoirs, acanthus spring blocks, continuous inner rosette band, incised 2-line lettering, `10x5` fanlight grid + scroll, rectangular transom, `~1.8:1` octagonal crest, and pale stone mullions between triple F3 windows. |
| **G04** | **REQ 6** | Post-2025 Interior Spaces | **CLOSED (except unrenovated Lab 1164 & 1942 interior)** | `I27-I40` + `T05-T07` document post-2025 portal stair (`I27`), bar corridors (`I28, I40`), controls/instructional labs (`I29-I30, I37`), computer classroom (`I33`), blue/green teaming rooms (`I31-I32`), 1929 machine shop (`I34-I35`) & SAE bay (`I36`), exposed brick History Wall (`I38`), and sloped ME-Gatewood ramp (`I39`). Lab `1164` & `1942` interior lack public photos (plan-based, equipment estimated). |
| **G05** | **REQ 7** | Sections, Floor Heights & Basement Rooms | **CLOSED** | `I22` orthographic section provides exact Imperial floor-to-floor dimensions & `+3'-8"` (`1.118 m`) inter-wing offsets; `I23` gives code story counts; `I24` provides complete SMAS Basement room list (`B024-B086`, `B102-B172`, `BE02-BE04`). |
| **G06** | **REQ 4** | Post-2023 Roofs & Mechanicals | **CLOSED (2023 ortho + 2026 MSKTD narrative)** | `M17` (2023 6-in ortho, latest IGIO tile; 2025 2-ft layer has `NoData` over Tippecanoe) + `M16` + `T05` + `study2015` P075-P076 confirm no roof/footprint expansion in 2023-2025 (North-Wing AHUs are inside 4th-floor attic), verify `4` courtyard-edge skylights + atrium skylight, and identify `9.8 m` light-court bridge as sheet-metal HVAC duct. |
| **G07** | *(Dossier)* | Complete Mall-Side Bay Schedules | **CLOSED** | `M16` + `I02-I05` prove complete counts: `1932` NW = `3 + 2-bay pavilion + 14 = 19` bays; `Gatewood` NW = `corner stub + portal bay (2 F2/F3) + solid pier + 4 pilaster bays`. |
| **G08** | **REQ 8** | Heavilon Hall Clock in Atrium | **CLOSED** | `I25` + `I26` + `I18` + `T06` calibrate dial (`1.88 m` face / `1.96 m` bezel / `0.88 m` clear center, `IIII`, center `z ~ 10.15 m`), `2.15 x 2.55 m` double-tube dark-bronze arch frame, exposed 1895 green cast-iron cabriole stand + brass gears, frameless glass rail nose, and `1.05 m` stainless/glass pendulum vitrine. |
| **G09** | **REQ 5** | Material & Neutral Daylight Reference | **CLOSED (overcast photo + published palette; no SKU)** | `M25` (overcast single-frame comparison of 1932 + Gatewood) + `M05-M07` (winter overcast) + `T05`/Scholer verify brick/stone/copper/bronze/tile distinctions; proprietary manufacturer SKUs are unpublished. |
| **G10** | *(Dossier)* | Ramps, Ownership (`FID108`, `FID107`) & Camera Poses | **CLOSED** | `M21, M23, M26` document post-2025 portal concrete ramps/rails; `I02` + `REVIEW_R2.md` identify `FID108` as `4.2 m` single-story `Mechanical G046A` annex on 1929 SE end while `FID107` (`RAIL`) stays separate (`american_railway_building`). |
