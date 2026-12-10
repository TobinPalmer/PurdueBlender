# Research Report — Veterinary Pathology Building (`veterinary_pathology_building_48b5a5b`)

STATUS: DONE_WITH_CONCERNS

## Changed
- Created the second-pass construction-ready exterior research dossier [README.md](README.md) covering multi-era architectural history (1916 original construction, c. 1959–1960 Lynn Hall link & elevator tower, post-1978 roof/window modernization), coordinate/placement contracts, 71-vertex GIS footprint decomposition (`M1`–`M4b`), 2018 USGS 3DEP QL2 LiDAR roof & grade analysis, calibrated vertical `Z` datum schedule, per-face/per-floor opening schedules, defining 3D profiles/depths, multi-view sRGB material comparisons, construction brief, exterior-only interior presence note, and explicit gap register (`G-01`–`G-05`).
- Created [coverage_matrix.md](coverage_matrix.md) documenting observational coverage and confidence levels across all sub-masses, facades, and roof slopes.
- Created [viewpoint_log.json](viewpoint_log.json) logging `10` distinct real-world ground and aerial camera viewpoints (`VP-01`–`VP-10`) while explicitly excluding derived diagrams, CAD plans, interior photos, and duplicate archival prints (`pbuildings:1851`, `pbuildings:797/798`).
- Created [discrepancy_checklist.md](discrepancy_checklist.md) auditing baseline asset `sha256: af5322599937769084f6cc3b80fd66e7b6725cbf62914fc773fd09ee604f9aa8` (`8.2/10`) into `[P0]`/`[P1]`/`[P2]` actionable fixes (`D-01`–`D-15`).
- Staged `14` curated reference snapshots (`S01`–`S14`, each `<= 1600 px` long edge and `22–367 KB`, total `2.50 MB`) in `audit/veterinary_pathology_building_48b5a5b/second_pass/sources/` and indexed them with SHA-256 checksums and provenance in [reference_index.json](../../../../audit/veterinary_pathology_building_48b5a5b/second_pass/reference_index.json).

## Verified
- **Footprint & Facility Identity:** Verified 71-vertex polygon equivalence (`0.09 mm` max vertex delta, area `1,125.023 m²`, centroid `(-162.8213, -816.2568) m`) between Purdue Libraries GIS (`OBJECTID = 165`) and Purdue Enterprise GIS `BuildingShapesZip4` (`FID = 514`, Facility `#1268`, `725 Harrison Street`, base elevation `617.3 ft = 188.153 m NAVD88`, floor intervals `F02 = +13.3 ft = +4.054 m`, `F03 = +26.6 ft = +8.108 m`).
- **Historical & Era Provenance:** Verified construction dates (1914–June 1916), acceptance cost (`$49,009.90`), and naming sequence (*Veterinary Building* -> *Veterinary Science Building* -> *Veterinary Pathology Building* `VPTH`) in Purdue Board of Trustees Minutes (`doc_bot:29723, 29522, 29436`), the 1916 Annual Report (`ua35:6212`), and Purdue Campus Buildings DB `#60`.
- **3D Roof & Sub-Mass Heights (2018 USGS 3DEP QL2 LiDAR):** Extracted `45,961` points (`4,795` inside the 71-vertex GIS footprint) from `in2018_29951880_12.copc.laz`, calibrated the `(-0.81 m X, +0.83 m Y)` horizontal datum shift to Purdue GIS walls, and fit RANSAC 3D roof planes (`std = 0.041–0.058 m`) confirming a uniform **`26.0° ± 0.2°` (`~6:12`)** design pitch across all four hip slopes of `M1` (`eave +10.30 m`, `ridge +15.05 m`) and both gable slopes of `M2` (`eave +4.98 m / wall +5.25 m`, `ridge +9.56 m`), plus `M3a` SE 4-story elevator cap (`+15.37 m`), `M3b` SE 1-story lobby (`+4.90 m`), `M4` 1-story curved brick corridor (`+4.35 m` membrane / `+4.80 m` coping), and `M4b` north shed (`+4.19 m`).
- **Exterior Bay Schedules & Modern Details:** Cross-registered the official 2026 Purdue CAD Floor 1 Exit Plan (`S05`) with modern high-resolution color ground photographs (`S07` NE close-up, `S08` West full-length frontal, `S09` 2007 NE unobstructed) and archival aerial/ground photos (`S10`–`S13`) to verify `M1` North (`9` bays + arched limestone portal + iron balconette), `M1` East & West (`5` bays + semicircular limestone eyebrow dormers + arched stair windows + stepped West limestone portal `1S01`), `M2` West (`2` open bronze windows + West chimney + `4` brick-infilled blind segmental arches), and `M4` (`1`-story windowless curved brick corridor).
- **File Integrity:** Programmatically verified JSON syntax, SHA-256 hashes, JPEG dimensions (`<= 1600 px`) and byte sizes (`< 0.4 MB` each), relative Markdown links, and `git_sync.py --status` clean write-set scope.

## Unverified
- **`G-01` (`M2` South Gable Ground-Floor Trim):** Modern door hardware/transom detail on South exit `1H04` and modern sash/grille detail on `F01` windows `132A/134` lack a post-2000 close-up ground photo (jamb positions are measured in 2026 CAD `S05`, and upper `2` gable windows are resolved in 1978 aerial `S13`).
- **`G-02` (`M2` East Courtyard Sash Subdivision):** Modern mullion division inside the `6` open window bays on `M2` East (`s = 4.99–21.20 m`, jambs measured in 2026 CAD `S05` and seen in `S04`/`S12`) is inferred from matching `M2` West dark-bronze sash.
- **`G-03` (`M1` SW Re-Entrant `F02` Windows):** `F02` windows on the `7.58 m` SW South return (`v34->v35`) are inferred from the measured `F01` CAD bays (`1.61 m` + `1.09 m`) and `M1` vertical bay stacking.
- **`G-04` (`M4b` Small North Shed Wall Cladding/Door):** Screened at eye level by courtyard shrubs; footprint (`4.60 × 3.01 m`), red metal roof (`S01`), and height (`+4.19 m` in `S03`) are measured, while lower brick wall & service door side are inferred.

## Skipped
- **Blender Execution & Asset/Script Edits:** Strictly skipped per research-lead role constraints (`SESSION_2026-12-08.md` §C & `AGENT_BRIEF.md` §1.7).
- **Interior Layout Dossier (`interior_layout.md`):** Skipped per `mode = exterior_only`; available interior evidence (`S05`, `S14`) is noted in `README.md` §10 only.
- **Unofficial Street View / CAPTCHA-Gated Endpoints:** Skipped per hard behavioral guidelines; public Mapillary/KartaView/Wikimedia/OSM endpoints were checked and documented in `reference_index.json`.

## Concerns
- **`manifest.json` vs `.blend` Local/World Coordinate Convention (`G-05`):** `modular/manifest.json` lists `"placement_transform": "identity"` with campus-world `bounds_world_m`, whereas first-pass r2 centered mesh vertices on the GIS centroid `(-162.8213, -816.2568) m`. The modeler MUST run `inspect_blend.py` and `fresh_open_check.py` before transforming geometry.
- **First-Pass `Z = -1.90 m` `SP_Ground` Trap (`D-03`):** First-pass `VPTH_Floor_0` at `Z = -1.90 m` drops `SP_Ground` by `1.90 m` in `sp_render.py`. Second-pass geometry must enforce `min_z = 0.000 m` strictly.
