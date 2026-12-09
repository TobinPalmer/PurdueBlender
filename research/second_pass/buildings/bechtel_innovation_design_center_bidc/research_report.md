# Second-Pass Research Report — `bechtel_innovation_design_center_bidc`

- **Building:** Bechtel Innovation Design Center (`BIDC`, `1090 3rd Street`, GIS `FID 912`)
- **Queue Rank / Mode:** Rank `84` · Mode `exterior_and_interior` (Exterior dossier preserved; full Interior evidence added 2026-12-09)
- **STATUS:** `DONE_WITH_CONCERNS`

---

## Changed

Extended the existing exterior dossier with a complete second-pass interior specification, interior coverage matrix block, 10 new downscaled interior reference photographs (`P14..P23`), a 3-level metric plan/stair/core calibration sheet (`D5`), and provenance updates (`strictly within the Research write set; zero .blend, builder, or shared campus files touched`):

- `research/second_pass/buildings/bechtel_innovation_design_center_bidc/interior_layout.md`: created full interior dossier (levels, structural column grid, `Open To Below` voids, twin-lane monumental stair `1S01/2S01/BS01`, room-by-room coordinates & uses across F1/F2, PBR materials & accent colors, exterior-through-glazing sightlines, and documented below-grade Basement exclusion)
- `research/second_pass/buildings/bechtel_innovation_design_center_bidc/coverage_matrix.md`: preserved exterior matrix (`§1`) and added 14-row interior spaces/systems/glazing coverage block (`§2`) + `VP-13` provenance note
- `research/second_pass/buildings/bechtel_innovation_design_center_bidc/README.md`: updated mode header and `§7` cross-reference to `interior_layout.md`, plus `P13` provenance note and West Course 5 upper clerestory note
- `research/second_pass/buildings/bechtel_innovation_design_center_bidc/discrepancy_checklist.md`: added `[DISC-07]` covering missing interior slabs/voids, stairs, tilted/raw columns, oak portals, and glazing-visible accent walls
- `research/second_pass/buildings/bechtel_innovation_design_center_bidc/viewpoint_log.json`: refined interior camera bearings on `VP-07..VP-11`, corrected `VP-13` to HCRN EAA across street, and added `VP-14..VP-23` (`27` viewpoints total)
- `research/second_pass/buildings/bechtel_innovation_design_center_bidc/research_report.md`: updated report with interior verification, gaps, and watchlist
- `audit/bechtel_innovation_design_center_bidc/second_pass/reference_index.json`: added `P14..P23`, `D5`, and `H4` (OEP BEP Rev. `07/02/2026` + 48 BIDC operational pages), refined `P07..P11`, and quarantined `P13` foreground (`37` image snapshots + `8` datasets)
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P14_shive_hattery_n17_f2_atrium_banquette_columns.jpg`: Floor 2 Central Atrium, 3 raw steel columns, grey elliptical cloud, cyan U-banquette & `229` glass wall
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P15_shive_hattery_n29_f1_south_corridor_oak_portals.jpg`: Floor 1 `1H01` South Corridor `5` reclaimed-oak portals, Tectum ceiling, diagonal LEDs & `103` glass wall
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P16_purdue_2026_f2_design_studio_north_overlook.jpg`: Floor 2 `203 Design Studio` 2-tier north overlook windows into `137` High Bay, `203E` maple doors & `229` red-orange accent wall
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P17_purdue_2021_f1_monumental_stair_1s01.jpg`: Floor 1 frontal view of twin-lane Monumental Stair `1S01` (`West` upward flight + `East` `BS01` opening under dark `203C` soffit)
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P18_purdue_2017_f1_gene_haas_shop_wide.jpg`: Floor 1 `103 Gene Haas Manufacturing` glossy epoxy floor, lime-green `103A` & grey slotted acoustic CMU walls
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P19_purdue_2025_f1_cnc_atrium_glazing_interface.jpg`: Floor 1 `103` Haas `UMC-500SS` 5-axis CNC adjacent to double-height Central Atrium glazing & oak pier
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P20_purdue_2025_f1_103b_hot_work_interior.jpg`: Floor 1 `103B Hot Work` white square ceramic tile wainscot, welding curtain, forging press & West slot window
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P21_purdue_2019_f2_229_prototyping_3d_printers.jpg`: Floor 2 `229 Prototyping` 3D printer counter, Atrium glass wall, and `230/232` wavy 3D white tile & water coolers
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P22_purdue_2017_bsmt_south_hallway_bh01_stair.jpg`: Below-grade Basement `BH01` South Hallway, `BS01` stair, `B011`/`B012` glass storefronts, lime-green & cyan walls
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/P23_purdue_2017_oversized_elevator_1e01_cab.jpg`: Floor 1 `1E01` oversized freight/project elevator `200×200 mm` grey block wall, stainless doors & deep cab
- `audit/bechtel_innovation_design_center_bidc/second_pass/sources/D5_interior_plans_local_grid_and_stairs.jpg`: 3-level calibrated `2 m` local coordinate plan sheet + 4 zoomed `1 m` stair/atrium/core insets

---

## Verified

1. **Story Count, Level Datums & Zero Window-Slab Conflict (`interior_layout.md` §2):** Cross-verified `PLAN1..PLAN3`, `L1` 2018 3DEP QL2 LiDAR (`25,353` returns), `H4` OEP BEP, and `P01`/`P08`/`P11`/`P14`:
   - `Floor 1 = 0.00 m` (`190.10 m NAVD88`); `Floor 2 = +4.65 m` (concealed behind Row 1 opaque dark spandrel `Z = +3.65..+4.65 m`, meeting Row 2 vision glass cleanly at `Z = +4.65 m`); `NW 137 High-Bay Roof Deck = +7.32 m`; `Main Roof Deck = +9.81 m`; `Pentagonal Central Atrium Monitor = +11.50..+11.61 m`; `Basement ≈ -4.20 m` (100% subterranean, zero exterior wells, documented unmodeled per `sp_render.py` `Z >= 0` constraint).
2. **Complete Room, Void, Column & Stair Geometry (`±0.05 m`, `D5`, `interior_layout.md` §3–§4):**
   - Extracted local `(x, y)` coordinates from `FID 912`-registered CAD plans (`PLAN1..PLAN3`) for every room across Floor 1 (`103`, `103A`, `103B`, `122..143`, `1H01..1H03`, `1S01/02`, `1E01`), Floor 2 (`203`, `203A–E`, `220..241`, `2H01`, `2S01..03`, `2E01`), and Basement (`B003..B041`, `BH01`, `BS01/02`, `BE01`), plus both Floor 2 `Open To Below` voids (`5-Sided Central Atrium` + `NW 137 High Bay`), the `30.0°` canted twin-lane monumental stair (`1S01/2S01/BS01`), `1S02` dogleg fire stair, `1E01` deep project elevator (`P23`), `7` outward-tilted (`~9.1°`) South perimeter pipe columns, and `3` raw mill-scale Atrium wide-flange columns.
3. **Interior Material Palette, Wayfinding Accents & Glazing Sightlines (`interior_layout.md` §5–§6):**
   - Verified charcoal neon-linework carpet (`1H01`, `2H01`, `203`), glossy light-grey epoxy shop floor (`103`, `137`), dark resilient vinyl (`229`), `5` warm reclaimed-oak inverted-U portals (`1H01`, `P15`) & Atrium piers (`P01`, `P08..P10`, `P14`), Tectum ceiling panels (`P15`), curved grey elliptical drywall cloud (`P08`, `P14`), slotted acoustic CMU (`P10`, `P18`), wavy 3D white restroom corridor tile (`P21`), white ceramic tile wainscot (`103B`, `P20`), and the 4 wayfinding accent colors visible through exterior glazing (`cyan #0095B6`, `lime-green #9EC41C`, `magenta #C42466`, `red-orange #C83E1D`).
4. **Photo Provenance & Upper West Clerestory Check (`interior_layout.md` §1.2):**
   - Proved via exterior signage read-through that `P13` (`BIDC-BEP-Foul-weather-gathering-spot.jpg`) was taken inside **Honors College North (`HCRN`)** looking NE across 3rd & Russell at BIDC (preventing false tile/ceiling transfer into `1H01`), and confirmed from `P11`, `P09`, and `P01` that Course 5 (`Z ≈ +8.05..+9.40 m`) of West wall `e01` along `203 Design Studio` contains an upper horizontal clerestory window band above the `10` F2 narrow barcode slots.
5. **Post-Edit File, Image Budget & JSON Verification:**
   - `python` validation check confirmed valid JSON on `reference_index.json` (`37` sources, `8` datasets) and `viewpoint_log.json` (`27` viewpoints), verified all `11` newly exported JPEGs (`P14..P23`, `D5`) are `107–513 KB` each (`2.70 MB` combined, well within the `≤ 12` new images and `2–3 MB/image` budget), and `git_sync.py --building bechtel_innovation_design_center_bidc --status` confirmed only `bechtel_innovation_design_center_bidc` research/audit paths changed.

---

## Unverified

1. **Closed Support, Office, Restroom & Paint-Booth Interiors (`GAP-INT-1`):** While exact wall, door, and window coordinates for `122`, `124..132`, `137B`, `143`, `220`, `222..226`, and `230..239` are measured to `±0.05 m` on `PLAN1`/`PLAN2` (`D5`), direct interior photos inside those closed staff/utility rooms are not published; standard commercial drywall/acoustic-tile/desk/table fit-out is labeled `[ESTIMATE]` in `interior_layout.md` §4 & §8.
2. **Architectural Cross-Section CAD Drawings (`GAP-INT-2`):** Exact structural concrete-on-metal-deck slab thickness (`estimated ~0.22–0.30 m` inside the measured `Z = +3.65..+4.65 m` spandrel plenum) and exact below-grade Basement floor depth (`Z ≈ -4.20 ± 0.25 m`, unmodeled) are bounded from mullion/stair geometry rather than structural shop drawings.
3. **East Alley (`e05`) & North-East (`e04`, `x > +1.5 m`) Ground-Level Exterior Window Sill/Head `Z` (`GAP-1`, `GAP-2`):** Horizontal positions/widths are CAD-measured (`±0.04 m`), while vertical sill/head `Z` (`+0.90..+3.05 m` F1, `+5.55..+7.95 m` F2) are aligned to measured West/SE datums (`±0.20 m`).
4. **Public 360° / Matterport Tour (`GAP-INT-3`):** Confirmed none published for BIDC.

---

## Skipped (out of scope)

- **Blender Asset, Builder & Shared Campus Files (`modular/buildings/*`, `manifest.json`, `README.md`):** Untouched per Research role rules (`SESSION_2026-12-08.md` §C).
- **Exterior Dossier Re-Research:** Preserved finished exterior dossier in `README.md` per prompt instruction (*"read it, do not redo it"*), applying only header/cross-reference edits to link `interior_layout.md`.

---

## Concerns

| Rank | ID | Severity | Description & Recommended Builder Action |
| :---: | :--- | :---: | :--- |
| **1** | `WATCH-INT-1` | Provenance Trap | **Do NOT Use `P13` Foreground Finishes Inside BIDC `1H01`:** `P13` shows the Honors College North lobby across the street; build `1H01` from `P15`, `P01`, and `PLAN1` (`5` reclaimed-oak inverted-U portals, Tectum ceiling panels, diagonal LEDs, charcoal neon carpet, and `y = -10.78 m` glass wall into `103`). |
| **2** | `WATCH-INT-2` | `sp_render` Gate | **Keep All Interior Geometry `Z >= 0.00 m`:** Do not model Basement `B003..B041` (`Z ≈ -4.20 m`), and cap the East downward Basement lane (`BS01`) of Monumental Stair `1S01` at `Z = +0.01 m` inside its Floor 1 glass guardrail (`interior_layout.md` §3.3 & §7). |
| **3** | `WATCH-INT-3` | Glazing Sightlines | **Preserve High-Visibility Interior Cues Behind South & West Glass:** Include the `Z = +4.65 m` F2 slab flush with Row 2 bottom mullion, `7` outward-leaning (`~9.1°`) South round columns, curved grey elliptical ceiling cloud + `3` raw steel Atrium columns, magenta `221 Cafe` wall, cyan `1H02`/`122`/`220` walls, and keep `203` ceilings open (`Z ≈ +9.60 m`) clear of the West Course 5 upper clerestory (`Z ≈ +8.05..+9.40 m`). |
| **4** | `GAP-INT-1` | Low | **Closed East/North Support Rooms:** Use CAD room partitions from `D5` and standard procedural office/conference/shop furniture labeled as estimates in `interior_layout.md`. |
