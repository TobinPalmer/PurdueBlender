# Forney Hall of Chemical Engineering (FRNY): second-pass change log

Building id `massing_forney_hall_of_chemical_engineering_frny_d94ba3a`, asset
`modular/buildings/massing_forney_hall_of_chemical_engineering_frny_d94ba3a.blend`.
Mode: exterior and interior (brief 1.5). Evidence: `reference_index.json` and the dossier
`research/second_pass/buildings/massing_forney_hall_of_chemical_engineering_frny_d94ba3a/`.

## Baseline (first pass, not a revision)

- SHA-256 `24d28f5617a7b9a9604812a49f7c9e855d75257ac4832ea44d7e8eed6d51b216`, 21 objects, no `AssetRoot`.
- Exterior: flat 13.9 m extrusion of the outline. External image `//forney_render.png`; scene engine EEVEE.
- Renders and reopen record: `baseline_next30/`.

## r01 (2026-12-07)

- **SHA-256** `d801bd3b394179c42bb2bf9d4d9089e8016094c3388b505f5c098acad33de32e`.
  - Size 1,649,113 bytes, saved compressed by Blender 5.2.3 LTS.
  - Exact copy: `cache/<id>/assets/r01_d801bd3b3941.blend`.
- **Builder:** `modular/buildings/second_pass/build_<id>_second_pass.py`, with the per-revision copy `..._second_pass_r01.py`.
  - It runs on the exact first-pass base (SHA `24d28f56...` above, recoverable from git history; cache copy `assets/base_24d28f56.blend`).
  - Pipeline: `audit/<id>/second_pass/tools/pipeline.py build|full`.
- **Reopen check** (`r01/fresh_open_check.json`):
  - scene, collection and root present; `AssetRoot` at identity
  - 115 objects (108 meshes)
  - no linked libraries, no external images, no objects without a material

### Bounds

| | X | Y | Z |
| --- | --- | --- | --- |
| r01 world bounds | -70.733..18.535 | 191.868..279.112 | 0..26.5 |
| Manifest footprint | -69.355..17.182 | 193.22..279.034 | |
| First-pass bounds | -69.503..17.328 | 193.073..279.181 | -0.11..15.43 |

- **Footprint.** The walls are set out on the GIS 485 / GIS 12 footprint lines; the building frame is taken from the GIS S and E corners.
- **Roof eaves.** The box grows by about 1.35 m at the W, E and S extremes because the hip-roof eave overhangs the wall plane: limestone cornice, soffit and copper gutter, about 0.8 m plus the gutter.
  - The building is rotated about 39 deg, so a perpendicular overhang of about 0.96 m becomes about 1.35 m in axis-aligned X/Y at the corners.
  - The overhang depth is an **estimate** (see uncertainties).
- **Height.** Z max 26.5 m is the top of the addition's exhaust stacks (LiDAR about 26.5 m).

### Removed

- The 11 first-pass exterior objects (the flat extrusion).
- The external image `//forney_render.png`.
- Orphan data.
- EEVEE: every scene now uses Cycles on the CPU, with an empty render filepath.

### Kept and rebuilt (interior, brief 1.5)

- The 10 first-pass interior objects in `FRNY_Schematic_Interior` keep their names; their meshes are rebuilt.
  - Floor plates, Henson Atrium, 200-seat auditorium, lab benches and partitions.
  - The three first-pass label objects become interior wall signs.

### Added: exterior (`FRNY_SP_Exterior`)

- **1939 L-plan wing** (brick, limestone).
  - Trim: water table, belt courses, cornice, pilasters and patterned spandrels.
  - SW facade: 17 bays, with the central arched portal and roundel in bay 9.
  - SE facade: 15 bays (7+1+7), with the central entrance.
  - Courtyard faces.
- **Roofs and drainage.**
  - Hip roofs at 24 deg (LiDAR fit: eave about 15.9 m, ridge about 18.6 m), with the truncated SE hip and its flat inner deck.
  - Copper gutters and downspouts; soffit and fascia.
- **Henson Atrium skylight:** near-flat, 14.45 to 14.70 m.
- **2002-04 addition** (an estimate where no facade photo exists).
  - Brick walls and trim, glazing and the atrium wall.
  - Stepped flat roofs at about 17.5 and 22-23 m, rooftop penthouses and units, and stacks to about 26.5 m.

### Added or rebuilt: interior (`FRNY_Schematic_Interior`)

- **Slabs:** G 0-0.15, F1 3.35-3.65, F2 7.45-7.75, F3 11.45-11.75 m.
- **Ceilings and lighting:** ceilings with emissive light panels.
- **Corridors and rooms** as set out in `interior_layout.md`. Everything outside the evidenced spaces is labelled an estimate there.
- **Henson Atrium:** balconies, bridges, stair, clock, column and the I01-type hex accent wall.
- **G lobby:** the I03 display (hex wall, motion-P, banners, title) and benches.
- **G140 auditorium:** stage, 10 raked rows and screen.
- **G014 unit-operations lab:** viewing window and steel platform with vessels.
- **Other:** lab benches as linked duplicates, interior stairs, and the old courtyard wall.

### Evidence used

Every entry of `reference_index.json`: 19 image records (F, P, A, D and I series) and 10 other sources (GIS, OSM, LiDAR, campus database, Esri, DOSSIER0 and T01-T03).

### Remaining uncertainties

- **Addition facades:** the NE, N and NW faces have little photo coverage, so their bay rhythm and glazing are estimates.
- **Eave overhang depth:** estimated from F01 and P02, not measured.
- **Interior layout:** estimated outside the atrium, the G lobby display and the auditorium.
- **Open discrepancies** (`discrepancy_checklist.md`):
  - I11: I01 hex size and location.
  - I12: I02 pinboards are not modelled.
