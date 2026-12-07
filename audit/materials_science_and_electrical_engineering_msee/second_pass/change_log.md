# MSEE second pass: change log

Building `materials_science_and_electrical_engineering_msee` (rank 12, Rossen next30). Asset `modular/buildings/materials_science_and_electrical_engineering_msee.blend`. Frame F'': X'' along the long axis (+ toward the SE end), Y' across (+ toward the NE face).

## r00 (baseline, first pass R6, graded 8.2)

- SHA-256 `c43c7459528fc5858842823ca3d45ecc518413f1bf4acff0b197bb48586e8701`, 524,054 bytes. Exact copy: `cache/<id>/assets/r00_baseline_c43c7459528f.blend`. Baseline renders and inspection: `baseline_next30/`.
- Content: 1,203 objects (the 1,202 removed in r01 plus the GIS shell). The first-pass mesh set (MSEE_*, R2_*, R4_*, R6_*), 6 R6 curves (fanlight spokes, arched head), a FONT identity label, a preview camera and two AREA lights, the GIS shell `materials_science_and_electrical_engineering_msee_official_GIS_shell`. A schematic interior collection (`MSEE_SCHEMATIC_INTERIOR_NOT_AS_BUILT`: schematic floors, cores, studio partitions, atrium furniture). No `AssetRoot` object.

## r01 (2026-12-07)

- **SHA-256 `3dbb22bfffbe5df20a0d5fa910c4665de3c7eacad38e7b19ec80e8cfb33c4aa6`**, 1,462,969 bytes. Exact copy: `cache/<id>/assets/r01_3dbb22bfffbe.blend`.
- Builder: `modular/buildings/build_materials_science_and_electrical_engineering_msee_second_pass.py`, revision copy `build_materials_science_and_electrical_engineering_msee_second_pass_r01.py`. It runs headless through `run_blender.py` on the r00 cache copy (base SHA checked) and saves to the official asset path. Log: `r01/builder_log.json`. Fresh-open check: `r01/fresh_open_check.json` (PASS).
- Counts: 917 objects (916 meshes + `AssetRoot`), 48 procedural materials, 31,613 faces, 889 furniture instances sharing 12 library meshes (linked duplicates), 838 troffers, 245 stair risers. No linked libraries, no external images.
- World bounds: x[-38.27, 38.271], y[-41.247, 41.248], z[-12.0, 19.68]. The wall footprint is the GIS rectangle (corner fit residual 0.0055 m); the XY growth over the manifest bounds is the eave and gutter overhang; z-min is the sub-basement (see `discrepancy_checklist.md` in the research folder).

### Removed (1,202 first-pass objects; builder log `deleted`)

| Prefix (type) | Count | Reason |
| --- | ---: | --- |
| MSEE_* (MESH) | 1,149 | Replaced: per-window objects, walls, bands, roof and cornice, schematic interior |
| MSEE_* (FONT) | 1 | identity label (not part of the building) |
| PreviewCamera (CAMERA), PreviewLight (LIGHT) | 1 + 2 | preview strays |
| R2_* (MESH) | 16 | approach apron (site) and atrium furniture, rebuilt as instances |
| R4_* (MESH) | 18 | atrium skyway deck and study seats; the deck has no evidence |
| R6_* (CURVE) | 6 | fanlight spokes and arched head, rebuilt as meshes |
| R6_* (MESH) | 8 | entry door leaves and frames, rebuilt |
| flat roof surface (MESH) | 1 | replaced by the LiDAR roof (hip band, ring, deck, penthouses) |

The GIS shell object is kept (hidden from render, wire display) and is parented to the new `AssetRoot`.

### Old to new mapping

- Per-window `MSEE_window` / `MSEE_mullion` / `MSEE_sill` / `MSEE_atrium_mullion` objects: `MSEE2_glazing`, `MSEE2_window_frames`, `MSEE2_stone_trim` (measured SW schedule, estimated NE and end walls).
- Walls, brick bands, roof and cornice objects: `MSEE2_exterior_walls`, `MSEE2_stone_trim`, `MSEE2_cornice`, `MSEE2_roof_*`.
- Schematic interior collection: `MSEE2_slabs`, `MSEE2_walls_<level>`, `MSEE2_doors_<level>`, `MSEE2_fitout_<level>`, `MSEE2_stairs`, `MSEE2_atrium`, `MSEE2_ceilings`, `MSEE2_subbasement` and the furniture instances.

### Changes

- **Structure:** created `AssetRoot` (identity) in `Asset_materials_science_and_electrical_engineering_msee` and parented everything to it. Sub-collections `MSEE2_Exterior`, `MSEE2_Roof`, `MSEE2_Interior`, `MSEE2_Furniture`.
- **Frame:** fitted to the GIS shell corners (F'' frame, X'' half-length 37.5, Y' half-depth 17.335).
- **SW facade (measured, M01/M04/M05/DD19):** 18 bays at 3.71 m (the first pass had a 16-opening reading); 3F 18 windows, 2F 14 windows plus tall glazed bays 8/11 with transoms and spandrels; half-round arch (R 3.67, soldier ring to R 3.86) with the M04 fanlight pattern (transom, centre bar, two radials, two inner rings); door and side-light openings below; stone bands notched to the sills, window ears, eared 1F lintel band, stone 1F sills, plinth; entrance soldier band and impost blocks.
- **NE face and end walls (estimates):** NE face mirrored without the arch, with a 1F door at bay 8 (GIS accessible entry MSEE2); end walls with 7 windows per upper floor, centre doors (GIS MSEE1 / MSEE4) and the 2F skybridge portals (SE Y' 8.4-11.6, NW Y' 5.62-9.22, LiDAR) with the adjacent 2F windows omitted.
- **Cornice:** brick corbel, 0.62 m-pitch modillions, soffit, dark fascia, gutter. Downspouts removed (none in M01/M04/DD19).
- **Roof (LiDAR, `roof_spec.json`):** 24 deg barrel-tile hip band with hip caps to a ring at z 18.69, metal-panel inner walls, membrane deck 15.42, penthouses A and B (tops 19.68), rooftop units.
- **Glazing:** glass-like material (angle-dependent reflection mixed with tinted transmission) so the interior reads faintly in daylight.
- **Interior (exterior_and_interior mode):** five levels (SB -11.70, B -4.85, 1F 0, 2F 6.31, 3F 10.79, roof slab 15.27) with slabs that stop between head and sill lines; double-loaded corridor; rooms on the 7.42 m grid; two-storey Max W. Brown Atrium behind the arch with stone-clad feature stair, gallery landing, LED-strip dark ceiling and lettering; café, NE lobby, Rice Design Studio, reception, offices, labs, tiered basement lecture hall, elevator and restroom core, end stairs (SE to the roof), sub-basement plant. Lay-in ceilings with emissive troffers kept dim (1.2) so nothing blows out through the glass. Details and evidence labels: `research/second_pass/buildings/<id>/interior_layout.md`.

### Evidence used

M01, DD19, M04 (cache), M05 (cache), ECN_EXT, LIDAR2018, ESRI_Z18_Z20, GIS_FID646, GIS_ACCESSIBLE_ENTRIES, ECE2019_BROWN / ECE2019_RICE / ECN_HALL (cache), ECE2019_TEXT, IMPRINTS2018, ECN_TEXT, BEP, REGISTRAR_B012 (lead), ARCHIVE_RECORD.

### Remaining uncertainties

- NE face and end-wall opening schedules (no photos); the exact portal widths (+-1 m).
- Whether GIS entries MSEE5 / MSEE6 are bridge connections or 1F doors beneath the bridges.
- Interior layout outside the atrium, café and Rice studio; basement and sub-basement depths.
- NE grade possibly ~0.7 m lower than the SW terrace (single grade line kept).
