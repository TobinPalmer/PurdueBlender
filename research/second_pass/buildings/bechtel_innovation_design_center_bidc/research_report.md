# Second-Pass Research Report — `bechtel_innovation_design_center_bidc`

- **Building:** Bechtel Innovation Design Center (`BIDC`, `1090 3rd Street`, GIS `FID 912`)
- **Queue Rank / Mode:** Rank `84` · Mode `exterior_only`
- **STATUS:** `DONE_WITH_CONCERNS`

---

## Changed

Created the complete second-pass exterior research dossier, discrepancy audit, viewpoint log, provenance index, and 26 downscaled local reference & calibration snapshots (strictly within the Research Lead write set; zero `.blend`, builder, or shared campus files touched):

- `research/second_pass/buildings/bechtel_innovation_design_center_bidc/README.md`
- `research/second_pass/buildings/bechtel_innovation_design_center_bidc/coverage_matrix.md`
- `research/second_pass/buildings/bechtel_innovation_design_center_bidc/viewpoint_log.json`
- `research/second_pass/buildings/bechtel_innovation_design_center_bidc/discrepancy_checklist.md`
- `research/second_pass/buildings/bechtel_innovation_design_center_bidc/research_report.md`
- `audit/bechtel_innovation_design_center_bidc/second_pass/reference_index.json`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P01_shive_hattery_n48_sw_hero.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P02_purdue_dsc0066_south_twilight.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P03_purdue_2017_dedication_south_canopy.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P04_purdue_2025_north_overhead_doors_brick.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P05_purdue_2026_north_door_plaza_container.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P06_purdue_2025_north_coiling_door_view.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P07_purdue_2025_north_highbay_doors_interior.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P08_shive_hattery_n20_f2_west_south_glazing.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P09_shive_hattery_n22_f2_atrium_west_slots.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P10_shive_hattery_n33_f1_west_slots_vestibule.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P11_purdue_2026_f2_south_sloped_cw_interior.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P12_purdue_2025_f1_west_slot_window_closeup.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P13_purdue_2017_f1_south_storefront_interior.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/R01_shive_hattery_2017_rendering_design_intent.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/PLAN1_purdue_first_floor_plan.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/PLAN2_purdue_second_floor_plan.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/PLAN3_purdue_basement_plan.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/MAP1_purdue_bep_site_context.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/A01_igio_2023_3in_leafoff_ortho.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/A02_igio_2018_leafoff_ortho.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/A03_igio_2025_6in_leafon_ortho.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/A04_esri_world_imagery_z20_mosaic.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/D1_lidar_2018_and_orthos_2018_2023_2025.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/D2_calibrated_floor_plans_local_grid.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/D3_south_and_west_facade_calibration.jpg`
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/D4_north_and_east_evidence_sheet.jpg`

---

## Verified

1. **Identity, Provenance & Story Count:** Verified architect (**Shive-Hattery Architecture & Engineering**, Project `7151300`), general contractor (**MacDougall Pierce Construction**, Purdue Historic DB `OBJECTID=767` / `buildingidlong=321`), May 15, 2015 Board of Trustees naming approval, July 1, 2017 occupancy, September 23, 2017 dedication, and **34,465 GSF** across **2 above-grade stories + 1 full subterranean basement** (resolving legacy GIS `NUM_LEVELS=0` / `Extrution=48`).
2. **Footprint (`FID 912`) & CAD Registration (`±0.04 m`):** Registered Purdue's official First, Second, and Basement CAD floor plans (`PLAN1..PLAN3`) to the 24-vertex `FID 912` ring (`placement_origin_xy_m = [-431.493128, 14.837793]`, `36.250 × 33.539 m`, `1,112.124 m²`) with `±0.03–0.04 m` wall fit (`D2`), establishing the exact structural role of every projecting South/SW portal fin (`v08..v09`, `v12..v13`, `v20..v23`) and `1H02` vestibule (`v17..v20`).
3. **2018 3DEP QL2 LiDAR & Multi-Year Orthophoto Roofscape (`±0.05 m`):** Clipped `25,353` returns from `in2018_29951885_12.copc.laz` (`Z0 = 190.10 m NAVD88`) and cross-verified across 2018 (`A02`), 2023 3-inch (`A01`), 2025 6-inch (`A03`), and Esri z20 (`A04`) orthos (`D1`):
   - Main white TPO roof `+9.81 m` (`West metal parapet +9.98 m`, `East/NE brick parapet +10.07 m`), `3` drains & `2` East vents.
   - South & SW outward-sloped curtain-wall silver eyebrow fascia `+10.39..+10.42 m` projecting to `y = -17.73 m` / `x = -18.77 m`.
   - Central **5-sided pentagonal atrium clerestory monitor** `+11.61 m` (North) → `+11.50 m` (South) with South & angled SW clerestory glazing.
   - NW sunken high-bay mechanical roof well `+7.32 m` with `+10.12 m` silver louver screens (W/S/E), stepped-down `+7.81 m` North brick parapet, and **2 grey RTUs** (`+10.11 m` & `+8.51 m`).
   - NE square mechanical penthouse `+10.91 m` + `2` exhaust stacks (`+12.08..+12.64 m`).
   - NW (`13.21 × 1.20 m`, `+3.45..+3.53 m`) & NE (`3.05 × 0.80 m`, `+3.47 m`) galvanized steel North canopies + `137B` North exterior paint-booth duct unit (`+6.95 m` / `+5.54 m`).
4. **Facade Schedules & Multi-View Material Lock:**
   - **South & SW (`P01..P03`, `P08`, `P11`, `P13`, `D3`):** `16 × 5` outward-tilted (`~9.1°`) curtain wall + `4 × 5` SW return, `2` horizontal tubular sunshade racks (`Z ≈ +7.70, +9.25 m`), Row 1 dark spandrel with 2-line brushed-silver `BECHTEL` / `INNOVATION DESIGN CENTER` dimensional letters, dark charcoal canopy (`Z = +3.35..+3.85 m`), dual-entry glass vestibule `1H02`, `4`-bay angled storefront `e14`, `3`-bay SE storefront `e10` with red-brick piers, East Silver Fin (`+10.42 m`), and SE red-brick bay `e06`.
   - **West (`PLAN1/2`, `P01`, `P08..P10`, `P12`, `A03`):** `5`-course light silver-grey flat metal panel wall `e01` with exact coordinates of all **`14` F1** and **`10` F2** narrow barcode vertical slot windows, plus windowless red-brick NW wall `e03`.
   - **North (`P04..P07`, `PLAN1/2`, `L1`, `D4`):** 32-MP brick-course calibration (`0.06773 m/course`) of running-bond red brick, both coiling steel overhead doors (`3.07 m` & `4.84 m` wide, `Z = 0..+3.20 m`), upper high-bay clerestory transom windows (`Z = +4.05..+6.65 m`, `P07`) above the `+3.48 m` galvanized canopy, `BIDC-4`, `137B` duct unit, `BIDC-5`, and `241 PESC` / `2S02` windows.
   - **As-Built vs Rendering (`R01`):** Identified and quarantined `3` design-intent differences in `R01` (signage location/lines, NW louver height, West slot count).
5. **Write-Set & JSON Integrity:** Verified all 26 JPEGs in `audit/.../second_pass/sources/` are `55–611 KB` (well below the 2–3 MB cap) and validated JSON syntax of `reference_index.json` and `viewpoint_log.json`.

---

## Unverified

1. **East Service Alley (`e05`) Direct Ground-Level Photography (`GAP-1`):** No public street-level photo exists inside the narrow `~4.5 m` residential/fraternity alley east of `x = +17.61 m` (KartaView & Panoramax also have zero coverage). Horizontal positions and widths of all `4` F1 and `7` F2 East windows are measured to `±0.04 m` from `PLAN1/PLAN2`, and red-brick material + `+10.07 m` parapet height are confirmed by `P01/P02/A01/L1`; vertical sill/head `Z` bounds (`+0.90..+3.05 m` F1, `+5.55..+7.95 m` F2) are estimated by alignment with measured West/SE datums (`±0.20 m`).
2. **East Half of North Elevation (`e04`, `x > +1.5 m`) Close-Up Photography (`GAP-2`):** Plan bounds, canopy height (`+3.47 m`), `137B` exterior duct heights (`+6.95 / +5.54 m`), and parapet height (`+10.07 m`) are directly measured (`PLAN1/2`, `L1`, `A01`), while door vision-lite divisions on `BIDC-4`/`BIDC-5` and exact sill/head `Z` of `241 PESC` / NE stair windows are estimated from adjacent F1/F2 datums.
3. **Manufacturer Spec Codes (`GAP-3`):** Exact brick manufacturer blend name and fluoropolymer paint product codes are not in public university records; PBR targets are calibrated from multi-angle daylight and twilight photography (`README.md` §6).

---

## Skipped (out of scope)

- **Blender Asset & Builder Edits (`modular/buildings/*`):** Skipped per Research Lead role rules (`SESSION_2026-12-08.md` §C & `AGENT_BRIEF.md` §1.7 — no `.blend` edits, no builder edits, no Blender runs).
- **Detailed Interior Room Modeling Spec (`interior_layout.md`):** Skipped per `exterior_only` mode (`AGENT_BRIEF.md` §1.6); available interior plans (`PLAN1..3`) and photos (`P07..P13`) were inventoried in `README.md` §7 and used strictly to lock exterior window/clerestory positions and glazing-visible structural cues.
- **Below-Grade Basement Geometry (`B003..B041`) & North Plaza Shipping Container:** Excluded from target 3D model scope per `sp_render.py` `Z >= 0` ground plane rule and `FID 912` building-vs-site-prop boundary (`README.md` §1.2, §3.1).

---

## Concerns

### Ranked Evidence Gap & Builder Watchlist Register

| Rank | ID | Severity | Description & Recommended Builder Action |
| :---: | :--- | :---: | :--- |
| **1** | `GAP-1` | Low | **East Alley (`e05`) Window Sill/Head `Z` Estimates:** Use exact CAD `y`-coordinates from `README.md` §4.4 (`4` F1 + `7` F2 openings) with `F1 Z = +0.90..+3.05 m` and `F2 Z = +5.55..+7.95 m` in running-bond red brick; leave the `22.75 m` F1 and `14.97 m` F2 shop/lab stretches solid brick. |
| **2** | `GAP-2` | Low | **North-East (`e04`, `x > +1.5 m`) Punched Window & Door Detail:** Model `BIDC-4` (`1.40 m` w) and `BIDC-5` (`2.38 m` w) as painted grey hollow-metal service doors under their respective `+3.48 m` / `+3.47 m` galvanized steel canopies, include the `137B` exterior galvanized duct assembly (`x ∈ [-0.85, +5.82] m`, `+6.95 / +5.54 m`), and step the North brick parapet cleanly at `x = +1.50 m` (`+7.81 m` West → `+10.07 m` East). |
| **3** | `WATCH-1` | Geometric Trap | **Do NOT Extrude `FID 912` Uniformly to 2 Stories:** `v11..v14` (East Dark Canopy Pier, `Z <= +3.85 m`) and `v17..v20` (`1H02` Glass Vestibule, `Z <= +3.35 m`) are 1-story ground projections, while Floor 2 slopes outward (`~9.1°`) above `e10`/`e14` to `y = -17.73 m` at `Z = +10.42 m`! |
| **4** | `WATCH-2` | Source Trap | **Do NOT Copy `R01` Rendering Canopy Text or Tall Louver Box:** Built `P01`/`P03`/`L1` prove the 2-line brushed-silver sign sits on the Row 1 dark spandrel (`Z = +3.88..+4.50 m`) above a blank dark-charcoal canopy fascia, and the NW louver screen tops out at `Z = +10.12 m` (`4` blades). |
