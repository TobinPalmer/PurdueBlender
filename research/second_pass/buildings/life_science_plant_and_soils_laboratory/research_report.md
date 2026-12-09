STATUS: DONE

Changed:
- research/second_pass/buildings/life_science_plant_and_soils_laboratory/README.md: authored complete second-pass exterior dossier (identity/chronology, 15 viewpoints, 12-vertex GIS + 2018 3DEP LiDAR plane/equipment schedules, per-face/per-floor opening schedules for M1/M2/M3, 615.2 px/m + Lot 47 photogrammetric detail profiles, multi-view material map, exterior-only brief, and gap register)
- research/second_pass/buildings/life_science_plant_and_soils_laboratory/coverage_matrix.md: compiled and updated per-face exterior coverage matrix and exterior-only interior presence summary with exact outward normals and March 2026 Lot 47 eye-level verification (S15)
- research/second_pass/buildings/life_science_plant_and_soils_laboratory/discrepancy_checklist.md: compiled and updated prioritized baseline discrepancy checklist against SHA 2929b4229137... (AssetRoot gate failure, Z=-7.30 m sp_render plinth defect, AAPF neighbor mix-up, 4S->2S height, sloped North Ramp, 1S South Connector, and exact ribbon/end-wall fenestration)
- research/second_pass/buildings/life_science_plant_and_soils_laboratory/viewpoint_log.json: logged 15 distinct camera/sensor stations (VP01-VP15) with local coordinates, bearings, distances, capture dates, and visibility limits
- research/second_pass/buildings/life_science_plant_and_soils_laboratory/research_report.md: recorded verified research checkpoint report in required Changed/Verified/Unverified/Skipped/Concerns format
- audit/life_science_plant_and_soils_laboratory/second_pass/sources/s15_repo_lilly_dossier_lot47_west_and_ramp_context.jpg: added downscaled (1600x1120, 412 KB) composite snapshot extracted via git show from existing origin/master Lilly Hall dossier/audit captures (March 2026 Lot 47 + Aug 2019 Russell St)
- audit/life_science_plant_and_soils_laboratory/second_pass/reference_index.json: updated source index to register S15 and D06 with SHA-256 hashes, provenance, and refined West/North-Ramp schedules (extending S01-S14 committed in d3afb552f)

Verified:
- `python C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\life_science_plant_and_soils_laboratory\analyze_lidar_detailed.py` -> segmented 55,104 Indiana 3DEP 2018 QL2 LiDAR points (EPSG:2968 / NAVD88): G_REF = 189.60 m, M1 bare roof deck = 197.26 m (+7.66 m, n=1,206, std=0.07 m), parapet coping = 197.87 m (+8.27 m), M2 North Ramp rising +7.71 m to +8.96 m (+5.1 deg), M3 South Connector = +3.54..+4.50 m
- Brick-course modular gauge on S01 (`2700x1857`, `6 courses = 0.4064 m -> 615.16 px/m`) cross-checked against Lot 47 vertical pixel histogram on S15 (`8.38 m / 203.0 px = 0.04128 m/px`) -> outer limestone window surround height agrees to 7 mm (`2.016 m` East vs `2.023 m` West); inner sash height agrees to 5 mm (`1.626 m` vs `1.631 m`); F02 floor-to-floor = +3.51 m
- Cubemap azimuth ray-intersection from Lot 47 station `(-49.876, +11.434) m` onto GIS edge `V01->V02` -> hits V02 (`az=110.75 deg`) and V01 (`az=141.67 deg`) within ~1 px (~4 cm) and locates columns W4 (`Y=-1.38 m`), W3 (`Y=-3.96 m`), W2 (`Y=-6.54 m`), and W1 (`Y=-9.12 m`) at exact 2.58 m center-to-center spacing with 0.98 m door-flanking piers matching S01 (`0.980 m`)
- All 15 saved JPEGs in `audit/life_science_plant_and_soils_laboratory/second_pass/sources/` verified <= 1600 px long edge and <= 486 KB each (total 4.38 MB, well under 2-3 MB/file limit)

Unverified:
- Direct eye-level mullion count along the North-East wall (`V06->V07`, Gap G-01) - concealed in deep north shadow in all public orthophotos and recessed inside gated Lot 46 service court with no public street-level photos
- Ground-level `F01` condition of East Column `E2` (`Y=-7.33 m`, Gap G-02) - screened behind the out-of-ring 3.7 m fenced chiller enclosure
- Post-2018 minor alterations (e.g., window A/C units or blanked panes) along South-West `F01` Bays `S01-S05` (`V12->V01`, Gap G-03) - screened inside the locked ~4.0 m service alley north of 2018 AAPF
- Ground-level `F01` condition of North Ramp East Bay `RE1` (`Y=+5.65 m`, Gap G-04) - screened behind the out-of-ring 1-story NE re-entrant utility shed

Skipped (out of scope):
- Interior layout modeling/research (`interior_layout.md`) and Blender asset inspection/rendering - out of scope per `SESSION_2026-12-08.md` section C (`mode: exterior_only`, research agent never edits assets/builders or starts Blender)

Concerns:
- Baseline asset `life_science_plant_and_soils_laboratory.blend` (`SHA 2929b4229137...`) has `Z_min = -7.295 m` from two schematic below-grade basement slabs (`B`, `SB`) and lacks `AssetRoot`; the second-pass modeler MUST delete below-grade geometry (`Z_min >= 0.00 m`) so `sp_render.py` does not drop `SP_Ground` by 7.3 m, while retaining the 15 sample dryers and 4 soil grinders on the corrected `F01` (`0.00 m`) / `F02` (`+3.51 m`) plates.
