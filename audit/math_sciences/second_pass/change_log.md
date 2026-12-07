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

### Ground storey [W −0.70, Sig −0.40, Mat −0.05]

- Open breezeway at y −21.46..−4.59 under the tower: square precast columns with joint rings, a soffit with
  downlights, and paving. The enclosed storefront is gone from that stretch (PURDUE_EVENTS_EAST, PURDUE_ALUMNUS_2019,
  OEP_MATH, BOT2022_EXB).
- Precast south core (y −27.05..−21.46) and north lobby (y −4.59..7.2): white walls with punched silver doors.
- NW vestibule: white north wall with a slot window and a sconce, storefronts on W and S (RCAC2024_NEWS).
- Lecture hall 175 set hidden, lights included; it stood in the breezeway. The object count is logged in
  `build_report.json` "hidden".

### Strips and singles [W −0.30, −0.10]

- Per storey, above each floor level: white sill frame 1.00–1.16, dark hopper 1.16–1.45, white rail 1.45–1.61, light
  vision pane 1.61–2.71, white head frame 2.71–2.91, black-glass spandrel above. Estimate from my FLICKR_4062109632 1:1
  row-luminance profile (171 px = one 3.444 m storey); PURDUE_EVENTS_EAST shows the same per-storey split.
- Pairs re-fitted to the BOT2022_EXB F3 plan: centres at y −19.90, −13.83, −7.74, −1.66 and 4.45. Singles at −24.47
  (1.02 m wide) and 9.00 (0.96 m). Strips are 0.99 m wide with 0.15 m jambs.

### Crown and roof [Sig −0.60, Prop −0.15/−0.10/−0.05, Mat −0.10]

- Side-zone cornice band 32.31–32.96, deck 32.62. That leaves a 0.69 m gap from the top window head to the cornice
  (estimate, FLICKR profile; review: about 0.7–0.8 m).
- Solid ribbed light-grey metal screen from the deck to 35.47, with a metal cap to 35.55, a trim line at 35.17–35.27,
  raised pilaster panels over each strip, tie-backs to the central block, and two west exhaust hoods (FLICKR_4062109632,
  PURDUE_EVENTS_EAST, BRNG_DJI_0527, AERIAL_Z20, LIDAR2018). The open rail and the louvre grid (HIST824 design drawing,
  not visible in any modern photo) are removed.
- Brick penthouse at x 3.8–8.1, y −25.5..8.0, with pilasters, metal coping to 40.50 and braced steel end frames; plant
  inside. The plant strip continues north to y ≈11.8 and ends in a dark box (GIO_ORTHO_2023; heights estimated).
- Precast details: a 0.35 m base belt at 4.40–4.75 links the strip feet (top 5.60); longer drops; relief blocks on the
  cornice over the pairs.

### Low wings [Sig −0.15/−0.10, Prop −0.05, Mat −0.10]

- SW block: raised roof box, steel stair with a landing on the south side, gravel stop flush with the GIS walls.
- South projection: low west bay (roof 4.45) and east plant bay (deck 5.05, 2.55 m parapet) with two large white units
  with dark tops (GIO_ORTHO_2023). East steel stair to a landing and upper door, louvred ground door; west platform,
  short stair and upper door.
- North wing: brick frieze between a pale coping and a pale trim band (the dark band is gone); pilasters about 3 m
  apart. The north edge is inset 0.12 m so the band, pilasters and coping stay inside the manifest y bound.

### Materials and lights

- Precast warmed to base colour (0.66, 0.625, 0.58); review_r01 measured about sRGB 187/180/173 in the photos.
- The nine first-pass library ceiling point lights `MATH_Lib_Ceiling_*` are hidden. Each is 700 W, sits 0.39 m below
  the F03 ceiling, and blew the ceiling out (the review_r01 hot spot at y 5.8, z 10.7 through the W strip). The
  bankers lamps and the F10 lights are kept. Logged in `build_report.json` "hidden".

### Pre-build check

- `tools/dry_run_builder.py` runs the builder code with stub bpy/bmesh/mathutils in plain Python: 0 errors, 54
  objects, 0 degenerate faces, 0 same-normal coincident face pairs, nothing outside the manifest bounds. It found and
  fixed the north-wing and SW gravel-stop bound overruns, stair stringers 0.022 m below grade, and storefront corner
  overlaps.
