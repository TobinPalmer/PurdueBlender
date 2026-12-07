# MSEE coverage matrix (second pass, Rossen next30, 2026-12-07)

Building `materials_science_and_electrical_engineering_msee`. Source ids refer to `audit/materials_science_and_electrical_engineering_msee/second_pass/reference_index.json`. **(C)** marks cache-only sources (no reuse licence; not committed).

Legend: **P** = primary or measured source for that feature; **s** = supporting or partial; blank = not covered.

## Exterior

| Face / feature | M01 | DD19 | M04 (C) | M05 (C) | ECN_EXT | LIDAR2018 | ESRI_Z18_Z20 | GIS_FID646 | GIS_ACCESSIBLE_ENTRIES | EE_SV2025 (C) | PHYS_P2_2022 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SW 3F and 2F windows (count, rhythm, size) | P | s | s (bays 6-13) | s (count) | s | | | | | | |
| SW 1F windows (types, pattern) | s (trees) | s | P (bays 6-13) | P | | | | | | | |
| SW arch, fanlight, tall bays 8/11, entrance doors | P | s | P | s | s | | | | | | |
| SW bands, sills, ears, lintel band, plinth | P | s | s | s | | | | | | | |
| Cornice: corbel, modillions, soffit, fascia, gutter | s (shadowed) | s | | s | | P (eave height) | | | | | |
| Roof: hipped tile band, ring, deck, penthouses, units | | s (hip ends) | | s (NW hip) | | P | P | | | | |
| NE face (Northwestern Ave) | | | | | | s (eave line) | s (roof edge) | P (wall line) | s (door at bay 8) | | |
| SE end wall (toward EE) | | s (hip silhouette) | | | | s (bridge roof) | s (bridge) | P (wall line) | s (centre door, bridge line) | s (bridge only) | |
| NW end wall (toward Physics) | | s (hip silhouette) | | s (corner, oblique) | | s (bridge roof) | s (bridge) | P (wall line) | s (centre door, bridge line) | | s (bridge type) |
| Skybridge junctions (site objects; portals only in the asset) | | | | | | P (Y' extents) | s | | s | s | s |
| Materials and colour | P | P | s | s | s | | s (roof colour) | | | | |
| Footprint, orientation, scale | | | | | | s | s | P | | | |
| Floor levels (2F, 3F, roof slab) | s (band lines) | | | | | s (terrace, eave) | | P (F02, F03, R) | | | |

### r02 additions (exterior)

| Face / feature | EARCHIVES_PB315 (C, design 1987) | LIDAR_NE_PORTAL | EARCHIVES_PB1137 (C) |
| --- | --- | --- | --- |
| NE face opening schedule (counts, rhythm per floor) | P (design stage) | | |
| NE entrance portal (centre + wings, doors, clerestory) | P (composition, scaled heights) | P (position, widths, projections) | |
| NE face eave, roof band, skybridges at both ends | s | | |
| SW arch and fanlight tracery | s (elevation) | | P (fanlight from inside) |
| SE / NW end walls | | | |

## Interior

| Space / feature | ECE2019_BROWN (C) | ECE2019_RICE (C) | ECE2019_TEXT | IMPRINTS2018 | ECN_HALL (C) | ECN_TEXT | BEP | REGISTRAR_B012 | GIS_FID646 | LIDAR2018 | Archive record (first-pass dossier) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Max W. Brown Atrium (finishes, stair, lettering, LED ceiling) | P | | s | s (Mall side, open atrium) | | | | | | | s ("two-story glass atrium") |
| Atrium extent and plan position | s | | | s | | | | | | | s |
| Café at the atrium edge | P (glass front, wood lining) | | | | | | | | | | |
| Rice Design Studio (MSEE 190) | | P | P (converted 1F lab near the atrium) | | | | | | | | |
| 1F corridor finishes, doors, ceilings | | | | | P | s (104 / 150 hallways) | | | | | |
| ECE advising and offices on 1F | | | | P (text) | | | | | | | |
| ECN staff suites on 1F | | | | | | P (text) | | | | | |
| Basement lecture hall B012 (documented, not modelled: below grade) | | | | | | | | P (room page + seating chart) | | | |
| Basement and sub-basement existence (documented, not modelled) | | | | | | | P | | | | |
| Atrium height behind the fanlight (EARCHIVES_PB1137, C) | | | | | | | | | | | s |
| NE entrance lobby behind the portal (EARCHIVES_PB315, LIDAR_NE_PORTAL: exterior only) | | | | | | | | | | | |
| Floor-to-floor heights 1F-2F-3F-roof | | | | | | | | | P | s | |
| Stairs, elevator core, restrooms | | | | | | | | | | s (SE stair head in penthouse A) | |
| 2F / 3F labs and offices | | | | | | | | | | | |
| 2F skybridge lobbies | | | | | | | | | | P (bridge roofs) | P (two skyways) |
| Roof penthouses and attic equipment | | | | | | | s ("attic equipment") | | | P | |

## Gaps that limit the supported points

1. **NE face:** still no photograph. r02 uses the 1987 design elevation EARCHIVES_PB315 (cache-only, 386 x 510 px) for the opening schedule and the portal composition, LIDAR_NE_PORTAL for the as-built portal position and projection, the GIS wall line, the LiDAR eave and the GIS entry point MSEE2. Design-stage evidence may differ from the as-built face in detail.
2. **End walls:** no photo or drawing of either end wall; window positions near the skybridge portals are estimates (LiDAR +-1 m). Searches in r02 (Commons, Purdue news, e-Archives, web) found none (see `discrepancy_checklist.md`, negative searches).
3. **Floor plans:** none public for any level; all room positions except the atrium, café, Rice studio and the 1F corridor type are estimates.
4. **Licensing:** M04, M05 and all interior photos are cache-only; reviewers can open them from the cache paths in `reference_index.json`.
