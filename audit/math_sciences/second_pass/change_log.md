# Math Sciences — second-pass change log (exterior-only mode)

Building `math_sciences`, asset `modular/buildings/math_sciences.blend`, collection `Asset_math_sciences`,
scene `Building_math_sciences`, root `AssetRoot_math_sciences` (identity, ancestor of every object).
Mode: exterior-only (brief 1.6, user instruction 2026-12-07 01:15 EST). Interior objects are kept; they were only
moved, clamped or nudged where they produced an exterior-visible defect (logged below and in `build_report.json`).

## Baseline

- r00 = first pass (graded 8.1), SHA-256 `6b9b873d0f82dfc411a450c03e4f21849bbb40c9c3472bb0e7a653f92e4b7c3f`.
- Every revision is rebuilt from the exact r00 cache copy (the main builder verifies the SHA before it starts), so a
  revision is fully described by its builder sources (`rNN/builder_src/`).

## Builders

| File | Role |
| --- | --- |
| `modular/buildings/build_math_sciences_second_pass.py` | main: baseline check, deletions, interior fixes, slabs, materials, hidden-mesh bake, report, save |
| `modular/buildings/build_math_sciences_sp_lib.py` | mesh helpers (`MB`, `Facade`), materials, layout constants |
| `modular/buildings/build_math_sciences_sp_tower.py` | brick tower, stepped massing, window strips/singles, coping, louvre band, 35.5 rail, roof plant |
| `modular/buildings/build_math_sciences_sp_ground.py` | canopies, storefronts, ground boxes, SW/S/NW projections, neck, north wing, glazing support |

## r01 — exterior rebuild (first reviewed revision)

Asset SHA-256 `604fd8fde85ff247fceafd373f29cf74bb493bf40f1da2fca6e84abe5e292a77` (869,285 bytes; cache copy
`r01_604fd8fde85f.blend`); 580 objects in `Asset_math_sciences`, world bounds x −18.815..18.58, y −33.995..33.805,
z −0.005..40.5 (inside the manifest bounds), root identity, no images or libraries (`r01/build_report.json`).

### Removed (superseded first-pass exterior; regex list in the main builder)

`^MATH_SP_` (stale second-pass objects), `^MATH_Ground_Slab`, `^MATH_Corner_Tower`, `^MATH_End_(Glass|Mullion|Wall)`,
`^MATH_Pilotis`, `^MATH_Ground_Curtain`, `^MATH_Entrance_Canopy`, `^MATH_Fin_`, `^MATH_Rooftop_Penthouse`,
`^MATH_Penthouse_`, `^MATH_Communications_Mast`, `^MATH_Antenna`, `^MATH_West_Plaza`, `^MATH_Lantern`,
`^MATH_Corrected_GIS_`, `^MATH_2026_(Perforated_Brick|Recessed_Facade|Limestone_Window|Aluminum_Mullion|East_Entrance)`,
`^MATH_10th_Ribbon_Glass_(East|West)` (first-pass 10th-floor ribbon glazing; it sat inside the new central block and
is superseded by the new facade, so it is deleted rather than hidden). Children of deleted objects are re-parented to
the AssetRoot with their world transform kept.

### New exterior (evidence ids from `research/reference_index.json`)

- Stepped massing from LIDAR2018 and HIST823: central block x −2.60..14.45, y −28.40..14.75, roof 36.48, coping
  36.40–37.10; side zones x −5.55..−2.60 / 14.45..17.35, y −27.05..13.35, deck 33.0, coping 32.70–33.40.
- Red-brown brick with white precast; five full-height paired strips per long face between the canopy notches,
  single-window columns north and south of the pairs, single columns on the end faces, one centred pair on the
  central south/north faces (HIST824, HIST823, STATS). Two panes per floor (STATS), white bars at floor line and
  mid-floor; coping drops 0.90 m and white feet 0.60 m at the strip ends (HIST824, HIST823).
- Louvre band on the central long walls above the side zones (HIST824 top crop): 4 rows × 30 squares 0.42 m.
- 35.5 m side-zone element (LIDAR2018 top ≈35.5, AERIAL_Z20 thin light line): light ribbed rail on slender posts.
- Ground storey: white canopies at 2.95–4.40 with the GIS V-notch edge on the west (mirrored on the east, clipped at
  x 18.55 for the footprint gate), dark-bronze storefronts with doors, white end bays, columns at the group centres.
- Projections from the GIS ring, LIDAR2018 and AERIAL_Z20: SW white precast block (3.70 + 0.18 coping, raised part to
  5.20), south projection (4.60 + 0.40 parapet, roof units), NW glazed vestibule (y 9.0–11.9, closed back to the
  storefront line under the canopy, door on its axis y 10.45), enclosed glazed neck to the north wing, brick north
  wing with white/dark bands.
- Roof: penthouse screen walls x 3.8–8.1, y −25.5..8.0 to 40.5, unit clusters, round fan, dark box, north room,
  three light cross bands (AERIAL_Z20, LIDAR2018).
- Glazing support behind every window (ceilings, back walls, partitions on the piers, deterministic blinds) so the
  glass never shows voids or black boxes. Ground-floor ceiling emission 0.12 → 0.045 (no blow-out through the
  storefronts).

### Interior objects (kept; fixes only where they showed outside)

- Lecture hall 175 moved (9.0, 0, −0.4): its 0.4 m plinth slab was deleted with the old ground slab.
- Third-floor library set moved (4.6, −18.0, 1.47); 10th-floor set moved (6.8, −3.5, 2.57) and its floor, ceiling and
  feature walls clamped to the central plate.
- Typical floor slabs rebuilt as plates at the measured floor levels (F02–F10).
- Hidden first-pass objects (Lib_Stack_1 and 32 books, hidden in the first pass) baked to world-space mesh data with
  identity transforms and clamped into the manifest bounds (Blender 5 keeps matrix_world at runtime only).
- Coplanar nudges (coincident faces render black in Cycles, visible through the glazing): `MATH_Lib_Border_Terrazzo`
  −3 mm z; `MATH_175_Screen_Display_*` +4 mm y (in front of the blackboard frame).

### Defect fixes found during the r01 work-in-progress checks

- The "black doorway" at the NW arcade end was not a void: a ground-box face was coplanar with the tower's white end
  face at y 13.35. All coincident exterior faces found by `tools/coplanar_audit.py` were removed or separated
  (NW/NE end-bay north faces, vestibule floor vs paving, duplicate corner mullion, storefront mullion/rail/jamb
  planes, neck canopy vs glass, coping corner overlaps on the north wing, south and SW projections).
- Portability: the first-pass image URL stored in a custom property was removed (cited in the reference index);
  no external images or libraries.

### Open items for human review (also in `discrepancy_checklist.md`)

North faces and the NW vestibule have no photo; nature of the 35.5 m element; east canopy depth (clipped at the
footprint bound); louvre band extent; pane pattern (STATS vs HIST824); exact single-window positions (±0.4 m);
south projection unit sizes; the 2025–26 RCAC east showcase window (position undocumented).

## r02 — response to review_r01 (6.5, not accepted)

Asset: ASSET_LINE_R02 (filled from `r02/build_report.json` after the build). Builders now also include
`build_math_sciences_sp_roof.py` (roofs, crown screen, penthouse) and `build_math_sciences_sp_wings.py` (low wings,
glazing support). Evidence ids are from `reference_index.json`; review_r01 deductions are given in brackets.
RESEARCH ANSWER 7 (research README "RA7", commit b62687f2) gave LiDAR and photo datums; builder commit 2d33e1a9
moves every height below onto that datum.

### Vertical datum (RA7) [Prop, W, Sig]

- Storey grid: floor levels `FL = 4.600 + 3.556 i` for F02..F09; F10 = 33.31 (RA8, below). RA7: F02 sill 5.20, storey pitch 3.556 m from LiDAR
  and the calibrated EVENTS/FLICKR views; review_r01 measured about 1.04 x the old GIS pitch. Top side-zone window
  head (F09) = 32.00 (RA7: 32.00–32.08).
- The kept legacy floor plates stay at the GIS levels (`FL_GIS`, 4.602..32.370). They sit inside the 1.6 m opaque
  spandrels (largest drift 0.78 m). The glazing support boxes span min(FL, FL_GIS), so no gap shows through glass.
- Base belt 4.35–4.73; strip feet from the belt to the F02 sill 5.20 (RA7 LiDAR canopy roof 4.35).
- Side-zone cornice band 32.74–33.41, deck 33.00, curb 33.41–33.62 (RA7 LiDAR deck 32.96–33.05, ledge 33.41; gap from
  the F09 head 0.74 m, RA7 0.74–0.78). My FLICKR_4062109632 column profile agrees: storey 144–146 px, gap ≈ 0.20
  storey, band ≈ 0.19 storey, light curb strip ≈ 0.06 storey above it.
- Central band 36.58–37.40 (main fascia 36.58–37.24 + projecting cap ledge 37.24–37.40), deck 37.10: see RESEARCH
  ANSWER 8 below.

### RESEARCH ANSWER 8 (research commit 7bbc528f; crops in the cache `refs/req8*`)

- F10 (central block only) at 33.31: RA8 measured the F10 head at 35.82 on FLICKR_4062109632 (central N face, 1:1,
  anchored to the LiDAR coping 37.40). The GIS levels also have a taller top storey (3.658 vs 3.444 m), which scales
  to 3.777 m, giving 33.27.
- Central band: main fascia 36.58–37.24 (0.10 m proud) and a cap ledge 37.24–37.40 (0.16 m proud) that gives the drip
  shadow line. White drops over both central pairs run from the F10 head to just under the cap (37.235), with a
  mid-pier block like the side zones. Nothing stands above 37.40 at the central edges.
- Central S face: the spandrel above F09 in both strips is a pale ribbed louvre panel (EA_2770_SE, EARCH_2617_SW,
  GIO_ORTHO_2023). The N face stays black glass there (FLICKR_4062109632).
- NW vestibule opening header on the tower W face: 3.05–3.60 (was 2.90).
- Low precast bench in front of the E wall north of the lobby: y 9.6..13.8, x 17.9..18.5, seat 0.38–0.52 on two
  pedestals (PURDUE_EVENTS_EAST, calibrated).
- W lobby: RA8 reported the S door set (y −3.8..−2.0) in FLICKR_4062109632. Superseded by RESEARCH ANSWER 9: there is
  no W lobby south of y 6.87 (see Ground storey).

### Ground storey [W −0.70, Sig −0.40, Mat −0.05]

- Open breezeway under the tower from y −21.46 north to y 6.87 for x < 9.80 and to y −2.45 for x > 9.80 (RESEARCH
  ANSWER 9, research commit 197de67e). Twelve freestanding precast columns, 0.86 m square, on the BOT2022_EXB F3 grid:
  x −2.45 / 5.88 / 14.21 × y −16.85 / −10.74 / −4.63 / +1.46, joint rings at 0.90/1.80/2.70. Flat soffit at 3.60 with
  downlights (none over the lobby wing or within 0.73 m of a column) and paving. The canopy fascia runs 3.60–4.35 (RA7
  LiDAR fascia; calibrated soffit 3.55–3.60). The enclosed storefront is gone from that stretch (PURDUE_EVENTS_EAST,
  PURDUE_ALUMNUS_2019, OEP_MATH, BOT2022_EXB).
- Precast south core (y −27.05..−21.46) with the north-wall door at x 15.6 (RA7: doors x 14.5–16.5).
- North core (RA9): solid precast walls 0–3.60 from y 6.87 to the north face (13.35) on the tower faces, with the
  interior ceiling and floor behind them. RA9 gives the core as x −5.45..17.25; the builder keeps the tower faces at
  −5.55 / 17.35.
- Recessed E lobby wing (RA9): x 9.80..13.30, y −2.45..6.87. E wall at x 13.30 with two silver door sets, y −1.95..−0.35
  (1.60 m) and y 3.95..6.15 (2.20 m with sidelites), openings 0–2.55 (PURDUE_EVENTS_EAST, RL ruler overlay; the
  transom line at 2.13 is an estimate). S wall at y −2.45 (SE corner seen in PURDUE_EVENTS_EAST). The W wall at x 9.80
  has no photo: solid, ESTIMATE.
- NW vestibule (x −10.74..−5.45, y 9.01..11.93): precast N wall with a slot window and a sconce (RCAC2024_NEWS), solid
  precast S wall (RA9), W glass doors under a band to 3.10. The tower W face carries the opening header at 3.05–3.60.
- Removed per RA9: the W lobby (RA7/RA8 walls at x −4.30, doors y −3.8..−2.0 and 1.9..4.1), the old E lobby wall at
  x 15.80, the lobby-zone columns at x −5.25 / 17.05, and the vestibule S storefront.
- Before RA9 (ESTIMATE, commit 4007b030) the columns stood on x −2.30 / 5.90 / 14.10 in three rows, from my own
  PURDUE_EVENTS_EAST back-projection (`evidence/breezeway_columns_backprojection.md`). RA9 moves them by at most
  0.15 m in x and adds the y +1.46 row.
- Lecture hall 175 set hidden, lights included; it stood in the breezeway. The object count is logged in
  `build_report.json` "hidden".

### Strips and singles [W −0.30, −0.10]

- Per storey, above each floor level: white sill frame 0.60–0.77, dark hopper 0.77–1.06, white rail 1.06–1.22, light
  vision pane 1.22–2.31, white head frame 2.31–2.51, black-glass spandrel above (frame 0.99 x 1.91 m). Source: RA7
  single-window measurement (head 0.19 / vision 1.09 / rail 0.16 / hopper 0.29 / sill 0.17). My earlier FLICKR
  profile (171 px per storey) was wrong; the storey there is 144–146 px.
- Pairs re-fitted to the BOT2022_EXB F3 plan: centres at y −19.90, −13.83, −7.74, −1.66 and 4.45. Singles at −24.47
  (1.02 m wide) and 9.00 (0.96 m). Strips are 0.99 m wide with 0.15 m jambs.

### Crown and roof [Sig −0.60, Prop −0.15/−0.10/−0.05, Mat −0.10]

- Side-zone cornice band, deck and curb: see Vertical datum above.
- Solid ribbed light-grey metal screen from the deck to 35.47, with a metal cap to 35.55 (RA7 LiDAR 35.55), a trim line
  at 35.05–35.15 (FLICKR crop: about 0.45 m below the top), raised panels to 35.40 over each strip pair, tie-backs to
  the central block, and two west exhaust hoods (FLICKR_4062109632,
  PURDUE_EVENTS_EAST, BRNG_DJI_0527, AERIAL_Z20, LIDAR2018). The open rail and the louvre grid (HIST824 design drawing,
  not visible in any modern photo) are removed.
- Brick penthouse at x 3.8–8.1, y −25.5..8.0, 6 recessed bays (7 pilasters, RA7 W wall), metal coping to 40.50 and
  braced steel end frames; plant inside.
- Removed the two plant boxes north of the penthouse: RA7 LiDAR shows a flat 37.0–37.1 membrane there, and the dark
  ortho patch is the penthouse shadow.
- Precast details: the drops run from the window head to just below the band top, 0.01 m proud of the band (RA7
  crop); a cornice relief block sits on the pier between the two drops of each pair.

### Low wings [Sig −0.15/−0.10, Prop −0.05, Mat −0.10]

- SW block: raised roof box, steel stair with a landing on the south side, gravel stop flush with the GIS walls.
- South projection: low west bay (roof 4.45) and east plant bay (deck 5.05, 2.55 m parapet) with two large white units
  with dark tops (GIO_ORTHO_2023). East steel stair to a landing and upper door, louvred ground door; west platform,
  short stair and upper door.
- North wing: brick frieze between a pale coping and a pale trim band (the dark band is gone); pilasters about 3 m
  apart. The north edge is inset 0.12 m so the band, pilasters and coping stay inside the manifest y bound.

### Materials and lights

- Precast base colour (0.84, 0.75, 0.645). Derivation: in review_r01, r01 albedo (0.78, 0.77, 0.73) rendered as
  about sRGB 170/173/173, while the PURDUE_EVENTS_EAST sunlit precast is 187/180/173 (hue about 31°, saturation 0.07).
  I used the per-channel render gain from that sample to pick an albedo aimed at hue 31–35°, with red held at 0.84.
  Predicted render about 176/171/164. This is an estimate until I sample the r02 render.
- Crown screen (0.60, 0.67, 0.76) for RA7 sRGB [183,197,212]; breezeway soffit (0.72, 0.69, 0.64).
- The nine first-pass library ceiling point lights `MATH_Lib_Ceiling_*` are hidden. Each is 700 W, sits 0.39 m below
  the F03 ceiling, and blew the ceiling out (the review_r01 hot spot at y 5.8, z 10.7 through the W strip). The
  bankers lamps and the F10 lights are kept. Logged in `build_report.json` "hidden".

### Pre-build check

- `tools/dry_run_builder.py` runs the builder code with stub bpy/bmesh/mathutils in plain Python. Before the RA7 edits
  it found and fixed the north-wing and SW gravel-stop bound overruns, stair stringers 0.022 m below grade, and
  storefront corner overlaps. After the RA7 and RA8 edits (the tool now reads FL/FL_GIS from the main builder):
  0 errors, 55 objects, 9076 faces, 0 degenerate faces, 0 same-normal coincident pairs, nothing outside the bounds.
  After the late column edit: 0 errors, 55 objects, 9026 faces, 0 degenerate, 0 same-normal coincident pairs, nothing
  outside the bounds. New option `DRY_ALT_DIR` runs an alternative part builder from another folder (what-if checks).
  After the RA9 ground storey (installed builder, no `DRY_ALT_DIR`): 0 errors, 54 objects, 8881 faces, 0 degenerate,
  0 same-normal coincident pairs, nothing outside the bounds. `MATH_SP_Ground_soffit` is gone; its soffit faces are now
  in `MATH_SP_Breezeway_soffit` (no builder or tool refers to the old name).
  These dry runs check geometry only; they are not review evidence.

### Run note

- `make_revision.py r02` was first queued at 22:44Z. The server restarts and the 01:21Z pause stopped those queued
  runs before Blender started, and it was re-queued at 02:22Z (12-08). The late column edit was committed after that
  but before Blender started, so the build uses it. The RA9 ground storey was installed at 03:09Z, also before Blender
  started (no `multi_r02_blender.log` at copy time). `CHANGED_DURING_RUN` compares against builder hashes taken at
  queue time, so that warning is expected for `build_math_sciences_sp_ground.py`. `builder_src/` is copied at the end
  of the run, and the builders were not edited after Blender started.
