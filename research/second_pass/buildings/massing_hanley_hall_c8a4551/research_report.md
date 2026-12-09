# Research Report — Bill and Sally Hanley Hall (`massing_hanley_hall_c8a4551`)

- **STATUS:** `COMPLETE` (Second-Pass Exterior Research Dossier — Rank `152`, Owner `Rossen`, Mode `exterior_only`)
- **Date:** `2026-12-09`

---

## Changed

Created exclusively within the permitted second-pass research write set (`research/second_pass/buildings/massing_hanley_hall_c8a4551/` and `audit/massing_hanley_hall_c8a4551/second_pass/`):

1. `research/second_pass/buildings/massing_hanley_hall_c8a4551/README.md` — Complete construction-ready exterior dossier (VOA Associates / Pepper Construction provenance, zero-basement verification, direct campus world-coordinate & `Z_min == 0.000 m` rules, Fowler Memorial House skybridge boundary rule, dual-grid 6-volume massing decomposition, 2018 USGS 3DEP LiDAR elevation/slope constraints, VOA CAD + photo-verified per-face/per-floor opening schedules across segments `S01..S95`, architectural profile depths, multi-view material/color calibration, `exterior_only` interior evidence log, and gap register).
2. `research/second_pass/buildings/massing_hanley_hall_c8a4551/coverage_matrix.md` — Per-face, per-volume, basement, and interior-evidence coverage matrix cross-referenced against CAD, OSM, 3DEP LiDAR, orthophotos, and ground photography.
3. `research/second_pass/buildings/massing_hanley_hall_c8a4551/viewpoint_log.json` — Structured camera log of `9` independent exterior viewpoints (`VP-01..VP-09`) with derived crops (`SP-SRC-01b`, `SP-SRC-01c`) nested under `VP-01.derived_crops` so zoom crops are never double-counted.
4. `research/second_pass/buildings/massing_hanley_hall_c8a4551/discrepancy_checklist.md` — Prioritized `P0–P2` discrepancy checklist (`DISC-01..DISC-08`) against legacy asset `modular/buildings/massing_hanley_hall_c8a4551.blend` (`sha256: 625665d6bd4b17b12ce43ef6ba200221ad45e35025160317c2fc4a892b76d7bf`), `build_massing_hanley_hall_c8a4551.py`, and renders `hanley_hall_facade.png` / `hanley_entry_review.png`.
5. `research/second_pass/buildings/massing_hanley_hall_c8a4551/research_report.md` — This structured research report.
6. `audit/massing_hanley_hall_c8a4551/second_pass/reference_index.json` — Full provenance, URLs, licenses, capture/retrieval dates, campus XY camera coordinates, byte sizes, pixel dimensions, and SHA-256 checksums for all `14` saved snapshots and `3` archival/vector document groups.
7. `audit/massing_hanley_hall_c8a4551/second_pass/sources/src_01_mfri_se_hero_south_and_east.jpg` — Downscaled (`1920×878`, `551 KB`) MFRI hero exterior photo of South & East facades, East canopy, and Fowler skybridge.
8. `audit/massing_hanley_hall_c8a4551/second_pass/sources/src_01b_mfri_crop_south_spine_bays.jpg` — Derived crop (`1600×1241`, `695 KB`) of South angled spine `4 × 3` window bays, limestone pier blocks, and 3F cylindrical columns.
9. `audit/massing_hanley_hall_c8a4551/second_pass/sources/src_01c_mfri_crop_east_canopy_and_skybridge.jpg` — Derived crop (`1600×1407`, `578 KB`) of East entrance canopy, glazed double doors, recessed blind brick panels, 3F blind panels, and 2F Fowler skybridge.
10. `audit/massing_hanley_hall_c8a4551/second_pass/sources/src_02_arboretum_south_bioswale_and_fowler.jpg` — Downscaled (`1800×1200`, `906 KB`) Purdue Arboretum Explorer photo of South bioswale, SE return, and Fowler skybridge.
11. `audit/massing_hanley_hall_c8a4551/second_pass/sources/src_03_hhs_north_playground_wing_and_3f_spine.jpg` — HHS News North playground photo (`450×306`, `44 KB`) resolving North-projecting 3F East Wing, 1F classroom wing, alcove canopy, and set-back 3F spine.
12. `audit/massing_hanley_hall_c8a4551/second_pass/sources/src_04_mcdls_north_playground_curtainwall_and_alcove.jpg` — MCDLS ground-level playground panorama (`1920×460`, `368 KB`) resolving 1F classroom storefront, recessed metal entry alcove, and East Wing 1F storefront.
13. `audit/massing_hanley_hall_c8a4551/second_pass/sources/src_05_mcdls_west_turnaround_entrance_and_stairs.jpg` — Downscaled (`1800×1200`, `591 KB`) MCDLS West Turnaround entrance photo resolving West canopy, `"Hanley Hall"` double doors, 1F terracotta mechanical louvers, and exterior stairs.
14. `audit/massing_hanley_hall_c8a4551/second_pass/sources/src_06_mcdls_playground_brick_bond_detail.jpg` — Downscaled (`1600×1067`, `429 KB`) close-up calibration of running-bond red/flashed brick and buff mortar.
15. `audit/massing_hanley_hall_c8a4551/second_pass/sources/src_07_hhs_lobby_interior_glazing_context.jpg` — Purdue News 2016 Hanley lobby interior photo (`450×300`, `42 KB`; logged for `exterior_only` interior evidence presence).
16. `audit/massing_hanley_hall_c8a4551/second_pass/sources/src_08_igio_2023_3in_ortho_hanley.jpg` — Spring 2023 IGIO 3-inch leaf-off orthophoto (`1400×1050`, `173 KB`).
17. `audit/massing_hanley_hall_c8a4551/second_pass/sources/src_09_igio_2018_3in_ortho_hanley.jpg` — Spring 2018 IGIO 3-inch leaf-off orthophoto (`1400×1050`, `190 KB`).
18. `audit/massing_hanley_hall_c8a4551/second_pass/sources/src_10_esri_world_imagery_z19_context.jpg` — Esri World Imagery z19 stitched tile context (`1280×1280`, `333 KB`).
19. `audit/massing_hanley_hall_c8a4551/second_pass/sources/src_11_gis_cad_osm_6volume_plan_overlay.jpg` — Synthesized VOA CAD wall/pier + OSM eave + Fowler skybridge 6-volume plan diagram (`1600×1133`, `157 KB`).
20. `audit/massing_hanley_hall_c8a4551/second_pass/sources/src_12_usgs_2018_3dep_lidar_hag_and_sections.jpg` — 2018 USGS 3DEP LiDAR HAG scatter and N-S / W-E cross-section sheet (`1600×1067`, `401 KB`).

---

## Verified

- **Architect, Contractor & Program (`Purdue BOT e-Archives` + `MCDLS 2026–2027 Handbook`):** Queried Purdue Libraries e-Archives ContentDM API (`bot:32190`, `bot:34611`, `bot:34556`) to confirm architect **VOA Associates, Inc.** (`Michael Emerson`, BS '88) and contractor **Pepper Construction Company of Indiana, LLC** (`$11.5M`, `32,770 GSF`, dedicated Oct 2011). OCR-verified `2026-2027-MCDLS_Parent_Handbook.pdf` (p. 40) confirming **zero basement** in Hanley Hall.
- **2018 USGS 3DEP LiDAR Elevations & Roof Slopes (`laspy` on `USGS_LPC_IN_Indiana_Statewide_LiDAR_2017_B17_in2018_29951885_12.laz`):** Extracted `36,354` points in `EPSG:2966 -> campus XY`; verified Class-2 perimeter datum `Z0 = 191.521 m NAVD88`, 1F classroom EPDM deck `Z = 4.79 m` (`parapet Z = 5.00 m`), East canopy `Z = 5.00 m`, Fowler 2F skybridge `Z = 9.31 m`, 3F hipped ridge ring `Z = 15.55–15.58 m`, `5:12` (`22.2–22.8°`) single-return roof pitch (`RMSE 0.028–0.072 m`), and recessed central flat EPDM mechanical roof well `Z = 15.20 m` (`IQR 15.18–15.23 m`).
- **VOA CAD Pier & Bay Offsets (`purdue_campus_gis_hanley.json` vs `SP-SRC-01..05`):** Measured all `95` polygon segments in campus meters and verified 1:1 agreement between `7.920 m (26'-0")` / `2.235 m (7'-4")` / `1.219 m (4'-0")` / `0.610 m (2'-0")` CAD offsets and photographed window bays, slender limestone-accented piers, and East core recessed blind brick panels (`S23, S27, S31`).
- **Snapshot Size & Integrity Check:** All `14` JPEGs in `audit/massing_hanley_hall_c8a4551/second_pass/sources/` are `<= 1920 px` long edge and `42 KB – 906 KB` (`well under <= 2–3 MB` limit), visually inspected via `read_file`, and SHA-256 hashed in `reference_index.json`.
- **Clean Write-Scope Verification:** Verified via `python audit/second_pass_rossen_next30/tools/git_sync.py --building massing_hanley_hall_c8a4551 --status` before and after committing.

---

## Unverified

- **`GAP-01` (`SW 3-Story Nose West End Wall S72–S80` Upper Window Glass vs Blind Infill):** CAD (`DOC-03`) confirms three `2.236 m` recessed window bays separated by `0.610 m` piers on `S72–S80`, but dense trees along Mitch Daniels Blvd / MacArthur Dr block close-up ground photos of that `9.96 m` west end face without Street View.
- **`GAP-02` (`North 3-Story Spine V1a North` Western 2F Bays Behind Playground Trees):** `SP-SRC-03` resolves the eastern bays and 3F clerestory of the set-back 3-story North spine above the `5.00 m` 1F roof, while mature playground shade trees obscure the western half of `V1a North` at 2F level.
- **Exact Rooftop RTU Curb Mechanical Details inside `V1c` (`Z = 15.20 m` Well):** 2018/2023 3-inch orthophotos (`SP-SRC-08, 09`) and LiDAR (`max Z = 15.70 m`) resolve two low rectangular white equipment/skylight curbs inside the recessed well (`~0.35–0.50 m` above `15.20 m` deck), though fine louver/pipe details are sub-pixel at 3-inch GSD.

---

## Skipped (out of scope)

- **Blender Asset & Builder Edits (`modular/buildings/massing_hanley_hall_c8a4551.blend`, `build_massing_hanley_hall_c8a4551.py`):** Strictly out of scope for the Research phase per `SESSION_2026-12-08.md` §C and `AGENT_BRIEF.md` §1.7 (`do NOT edit any asset or builder, do NOT start Blender`).
- **Full Interior Room Modeling:** Assigned mode is `exterior_only` (Rank `152`); interior photographic and handbook evidence was logged for presence only (`README.md` §7).
- **Neighboring Fowler Memorial House (`massing_fowler_memorial_house_9970560`):** Separate asset; documented only where `OSM way/1072474689` (the 2nd-floor metal skybridge) crosses the boundary between `X = -752.80 m` and `X = -742.92 m`.

---

## Concerns

1. **`sp_render.py` `Z_min == 0.000 m` Ground Plane Trap on West Stairs:** Natural site grade at the West Drop-Off Turnaround (`SP-SRC-05`) is `~1.1 m` lower than the `191.521 m` building datum. The builder **must not** drop the West exterior stairs or foundation plinth below `Z = 0.000 m`, or `sp_render.py` will lower `SP_Ground` across the entire asset and expose floating walls on the South, East, and North faces (`README.md` §2.2).
2. **Fowler Skybridge Footprint Regression Guard (`no_footprint_regression`):** Extending the 2F skybridge (`OSM way/1072474689`) all the way east to Fowler House (`X = -742.92 m`) would expand Hanley's X-max by `+9.86 m` beyond baseline (`-752.779 m`) and fail `sp_gate.py`'s `2.0 m` `no_footprint_regression` check. Modeling the `3.02 m` skybridge collar cleanly out to `X = -752.80 m` preserves exact footprint bounds while capturing the iconic bridge junction seen in `SP-SRC-01c` (`README.md` §2.3).
3. **Missing `AssetRoot` in Legacy `.blend` (`Blender 5.2` LFS Pointer on Disk):** `modular/buildings/massing_hanley_hall_c8a4551.blend` is currently a Git LFS pointer on disk (run `git lfs pull --include="modular/buildings/massing_hanley_hall_c8a4551.blend"` in the build pass if inspecting baseline geometry) and lacks an `AssetRoot` empty (`DISC-03`). Because `manifest.json` has `"origin": null`, `AssetRoot` must sit at `(0,0,0)` while mesh vertices remain in direct campus world coordinates.
