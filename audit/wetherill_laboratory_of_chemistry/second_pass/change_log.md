# Wetherill Laboratory of Chemistry: second-pass change log (Rossen batch)

Base asset (first pass, graded 8.3): SHA-256 `e94d053c69ce3ca462e0bbee0f44f8c395c39e880964c72c9b8425ef847790c7`
(exact copy `cache/wetherill_laboratory_of_chemistry/assets/base_e94d053c69ce.blend`; recoverable from git history).

## r04 (2026-12-08, built & rendered in Blender 5.3.0 OPTIX)

- **Asset SHA-256:** `744115ff56a901079f793d5ec81a0b15341d2207830398cc70a428584a363ed8`
  (15,390,506 bytes = 14.68 MiB, compressed; 208 objects, 191 meshes, 130 procedural materials,
  0 linked libraries, 0 external images, 0 objects without material; bounds `(-39.325, -38.047, -0.620)..(39.453, 31.785, 22.300)`).
- **Builder:** frozen `modular/buildings/build_wetherill_laboratory_of_chemistry_second_pass_r04.py` (0 static check problems, `dry_run.py` OK).
- **Fresh-open check:** `r04/fresh_open_check.json` & `r04/renders/inspection.json` (PASS; exact SHA match `744115ff56a9`).
- **Package:** `r04/renders/` (13 official views at 1100 px / 24 spp), `r04/extra/` (38 extra interior, detail, glazing, matched, and cutaway views incl. `int_library`), `r04/comparisons/` (18 side-by-side comparison sheets).

### What changed from r03 (resolving `review_r03` finding `WTHR-R03-01` + polish)

- **Deleted orphaned first-pass Floor-5 lab/fume-hood objects (`WTHR-R03-01`):** added `WTHR_LabBaseCabinet_F5`, `WTHR_LabBenchTop_F5`, `WTHR_FumeHoodBody_F5`, `WTHR_FumeHoodSash_F5`, `WTHR_FumeHoodSill_F5`, and `WTHR_FumeHoodMullion_F5` to `DELETE_PREFIXES` (`p7_cleanup_main.py`, 238 first-pass objects deleted vs 232 in r03) and hardened `Builder.flush()` (`p2_materials_mesh.py`) to delete/unlink any existing base mesh object when an accumulator has `not acc.f`. Verified zero stale base meshes and zero floating objects inside both West and East light courts across `top_roof.jpg`, `cmp_roof_aerial.jpg`, `cmp_plan_f5.jpg`, and `cut_long_y-6.jpg`.
- **Caffeine-molecule globe glow polish (`p2_materials_mesh.py`):** calibrated `sculpt_cyan`, `sculpt_green`, and `sculpt_coral` emission strength (`0.76–0.78`) with saturated pure hues for AgX `+2.0 EV` interior exposure so the globes glow vivid electric sky-cyan, emerald-green, and coral-pink matching `leighty_commons_1.jpg` (`cmp_commons.jpg`).

## r03 (2026-12-08, built & rendered in Blender 5.3.0 OPTIX)

- **Asset SHA-256:** `40429da9215ca44d4c379af4f6403aaf4ce31e87d21979efa5f72f47531a4c0c`
  (15,419,812 bytes = 14.71 MiB, compressed; 214 objects, 197 meshes, 428,450+ faces, 130 materials,
  0 linked libraries, 0 external images, 0 objects without material; bounds `(-39.325, -38.047, -0.620)..(39.453, 31.785, 22.300)`).
- **Builder:** frozen `modular/buildings/build_wetherill_laboratory_of_chemistry_second_pass_r03.py` (assembled cleanly from `tools/builder_src/` via `assemble_builder.py r03`, 0 static check problems, `dry_run.py` OK).
- **Fresh-open check:** `r03/fresh_open_check.json` (PASS; matches `40429da9215c`).
- **Package:** `r03/renders/` (13 official views at 1100 px / 24 spp + `inspection.json` + `render_settings.json`), `r03/extra/` (38 extra interior, detail, glazing, matched, and cutaway views incl. `int_library` + `render_meta_extra.json`), `r03/comparisons/` (18 side-by-side sheets including `cmp_plan_f1`..`cmp_plan_f5`, `cmp_roof_aerial`, `cmp_portico`, `cmp_commons`, `cmp_southeast`, `cmp_southwest`, `cmp_far_south`, `cmp_north_service`, `cmp_northwest`, `cmp_northeast`, and 4 `before_after_*` r02 vs r03 sheets).

### What changed from r02 (addressing every finding in `review_r02`)

- **Exterior — Roof & Silhouette (`WTHR-EXT-01`):** Slimmed and lowered all rooftop exhaust ducts (`top 18.12..18.42 m`, width `0.65..0.85 m`, depth `0.48..0.62 m`) and added branched silver-white galvanized collector spurs matching `aerial_esri_z20_plain.jpg` so ducts never loom as a continuous grey wall behind the `18.05 m` hipped tile ridge (`south.png`, `southeast.png`, `m_far_south.jpg`), leaving only the discrete silver exhaust stack clusters and penthouses rising cleanly above the skyline. Split the central `WTHR 200` roof deck into its real two-tone aerial pattern (dark charcoal south third over Balcony 300 + bright white north two-thirds + drains & seam flashing) and added light-well roof detail.
- **Exterior — Materials, Windows, Portico & Surrounds (`WTHR-EXT-02`):**
  - Deepened terracotta hipped roof tile to weathered crimson-terracotta with strong fluted barrel-tile rib relief (`mat_tile`).
  - Enriched facade brick with multi-scale variegated dark crimson-red kiln variation and warmer buff mortar (`mat_brick`), and added subtle Indiana limestone ashlar joints on `lime`.
  - Removed the oversized bright-white AC filler panel in `win66` (`p3a_facade_kit.py`), replacing it with a compact recessed dark-charcoal sash-mounted AC unit with dark accordion side fillers strictly at AC height (`det_portico.jpg`, `glz_east.jpg`).
  - Tallened and darkened South wing Row D grade-level openings (`ROW_D_SW = (0.32, 2.12)`, `panel_dark`) to match `front_full_1600.jpg`.
  - Upgraded the Brown connector stub (`p3b_faces.py`) with fluted limestone piers, 4 closely-spaced vertical aluminum mullions per bay, dark reflective spandrel glass bands, and a stepped limestone cornice matching `southeast_andrew_2019_crop.jpg`.
  - Sculpted volumetric multi-layered limestone bas-relief plaques inside moulded frames for all 5 south portico panels AND incised the 5 discipline labels (`ANALYTICAL`, `INORGANIC`, `GENERAL`, `ORGANIC`, `PHYSICAL`) per `front_pavilion_crop.jpg`.
  - Upgraded south entrance stairs to double-bar white tubular handrails (top + intermediate rail) and 8-ribbed octagonal bronze lantern cages; enriched East `1S02` (`CHEMISTRY`) and West `1S05`/`1S06` surrounds with moulded architraves, stone console brackets, and ribbed lantern cages.
  - Synced `audit/.../coverage_matrix.md` with the 46-source verified `research/.../coverage_matrix.md` (direct coverage of all 17 East columns via `pbuildings:1411, 1412` and NE north face via `pbuildings:1403`).
- **Interior — Per-Floor CAD Layouts (`WTHR-INT-01`):**
  - Rebuilt **Floor 5** (`wthr_floorplan_5.jpg`) as an open structural column-grid attic mechanical/storage floor (`~6.3 m` column grid, attic AHUs & overhead supply trunks) with ONLY the real CAD rooms: TA offices `501-505` + south corridor `599A`, Library Storage `506/596A`, Swihart/Safety `560` & Wolinsky `561/562`, north rooms `537/535/527`, west `565`, east `516/513` (perimeter walls clipped cleanly under the sloped tile roof).
  - Rebuilt **Floor 3** (`wthr_floorplan_3.jpg`) and **Floor 4** (`wthr_floorplan_4.jpg`): removed the nonexistent north perimeter corridor and NE east corridor north of the middle corridor; extended middle corridors `3H02`/`499C` east to the Brown connector; modeled full-depth Biology/research suites (`316/317`, `327` split cleanly around stair `S6`, `333/345`, `357/358`; `415/417`, `419/423`, `427`, `428/430/440`, `450/454`, `465`, `413`), and fitted `WTHR 320` as a classroom.
  - Refined **Floor 2** (`wthr_floorplan_2.jpg`) so north corridor `2H03` terminates at `x = 17.9` (preserving NE block `216/217` Biology/Tasker), middle corridor `2H02` runs east to Brown, and `214` ITaP / `225-227` Business Office are fitted as offices.
  - Refined **Floor 1** (`wthr_floorplan_1.jpg`): removed the nonexistent north corridor so `127` Store Room and `141A` Shop span full depth, fitted `114` ITaP and `116/117` offices, and rebuilt SE stair **S7 (`1S02`)** with a true at-grade east terrazzo entrance landing (`x = 36.6..38.023, FFL -0.60`) and straight 18-riser CAD flight rising west to Floor 2.
- **Interior — Signature Spaces, Ceilings & Lighting (`WTHR-INT-02`):**
  - **Caffeine-molecule sculpture (`cmp_commons.jpg`):** thickened all bond rods radially (`2.45x`, matte-black `sculpt_black`), turned ring carbon hubs (`C2/C4/C5/C6/C8`) and methyl carbons into bold matte-black spheres, added 3D tetrahedral methyl-hydrogen branches with glowing electric-cyan globes, and calibrated cyan/emerald-green/coral-pink globe emission for vivid AgX color saturation matching `leighty_commons_1.jpg`.
  - **Lobby & Leighty Commons (`int_lobby.jpg`, `cmp_commons.jpg`, `int_2h01_east.jpg`):** deepened `marble_dark` to rich mahogany-burgundy with 3D Object-mapped veining (eliminating sloped balustrade UV stretching); replaced corrugated study screen with smooth semi-frosted translucent glass + slim chrome clamps; added smooth white plaster coffer field; warmed `2H01` strip lights (removing blue-grey ceiling cast) and upgraded the 4 charging booths with tapered oak-capped acoustic wings and bolstered cushions.
  - **WTHR 200, WTHR 104/172/160, Mellon Library & Labs:** brightened WTHR 200 under-balcony soffits (`plaster_warm` + 24 recessed warm LED downlights + front cove strip + vertical oak wall ribs/sconces + stage wash + contoured armchair seating); added 2×2 ft suspended acoustic T-bar ceiling grids (`mat_ceiling_grid`), contoured lecture seats in WTHR 104/172/160, warmer Mellon Library globe lighting, and lab side-wall detail (dark vinyl baseboard, steel utility raceway, dry-erase whiteboards, glassware drying pegboards, safety placards, and detailed benchtop instruments).

## r02 (2026-12-08, built 05:09Z; renders finished in a second session)

- **Asset SHA-256:** `6e18481186d414e33e2c3a72d99dd34ad7d0ff695dbd699e8d5016b1d18ce7af`
  (14,104,180 bytes = 13.45 MiB, compressed; 211 objects, 194 meshes, 422,002 faces, 741,894 verts, 120 materials,
  no libraries or file images; bounds (-39.33, -38.05, -0.62)..(39.37, 31.79, 22.30); build log
  `cache/.../session_r02_blender.log` lines 57-65). Exact copy: `cache/wetherill_laboratory_of_chemistry/assets/r02_6e18481186d4.blend`.
- **Builder:** frozen `modular/buildings/build_wetherill_laboratory_of_chemistry_second_pass_r02.py` (committed e0e4f785),
  run from the base asset `base_e94d053c69ce.blend` (SHA-checked).
- **Session:** first session (build, fresh-open, probe, monitor gate 0.683 vs court roof 0.673 -> PASS) stopped during
  render_extra when the previous builder session ended; a second session (`--steps extra,sp`, log
  `cache/.../session_r02b_blender.log`) re-rendered all extra views and the official 13-view sp_render set from the
  unchanged asset. `r02/session_steps.json` is from the second session.
- **Fresh-open check:** `r02/fresh_open_check.json` (refers to 6e18481186d4).
- **Review status:** r01 was never scored (its review stopped before result.json), so r02 is the first revision for
  independent review in the 2026-12-08 session.

### What changed from r01 (commits 05c8eb22 .. e0e4f785)

- WTHR 200 tiered hall rebuilt to the registrar seating chart: per-row seat arcs from the RR11 grid, balcony, booth.
- First-floor lecture rooms 172/160/104/120 (p6b3) with tiered seating.
- Room 281 West Study Lounge extended to the 277 wall (RR11d), 277 Brown Archive office, F2 west corridor doors,
  counter soffit + downlights, 3 drums per Commons photo 1; RR12 281 alcove/door; Mellon Library 301/301D.
- SW stair S8 (1S06) replaces the SWL rooms; S3 mid-landings kept off the glass; S5 stair removed (no CAD evidence).
- West facade rework: 14 brick columns, plain NW corner, 4 Ionic pilaster bays, 1S05/1S06 grade doors with lanterns,
  surface vents, Row D windows per RR13b.
- East facade rework: 5 Ionic pilasters, 2.77 m brick pitch from the plan, glazed 1S02 with CHEMISTRY hood, S7 vestibule.
- Roof equipment from the 2018 LiDAR (2 overruns, 26 exhaust fans in 5 clusters, 13 duct runs, 10 vents),
  LiDAR penthouse position, aerial roof colours; first-pass rooftop units deleted.
- C6 Brown-link breezeway (door 1H02 at y 7.49 + 5 Row D windows per CAD F1, stub raised to 2.30), F1 1H02
  vestibule and 116B/D/F offices; colour corrections from the r01 reviewer's draft notes.
- Portal head +2.6 m and west parapet 1.20-1.48 m per Commons photo 1; per-wall court window schedule.

## r01 (2026-12-07, built 22:25Z in one Blender session, task-2029)

- **Asset SHA-256:** `7d83dc5062c5cd30b79796c8d9baa678b3f5645e355c4043f69357941185e1fd`
  (`modular/buildings/wetherill_laboratory_of_chemistry.blend`, 12,674,201 bytes = 12.09 MiB, compressed; 239 objects,
  222 meshes, 379,413 faces, 668,064 verts, 87 materials, no libraries or file images; build log
  `cache/.../session_r01_blender.log` lines 57-60). Exact copy: `cache/wetherill_laboratory_of_chemistry/assets/r01_7d83dc5062c5.blend`
  (same SHA, checked 2026-12-07 23:27Z).
- **Builder:** the frozen copy `modular/buildings/build_wetherill_laboratory_of_chemistry_second_pass_r01.py`
  (181,024 bytes). The session ran the main builder `build_..._second_pass.py` as committed in c26aa3e0, which is
  byte-identical to `_r01.py` (same length and SHA, checked against `git show c26aa3e0:...`); the main file has since
  moved on to r02. Assembled from `tools/builder_src/` by `tools/assemble_builder.py` (static checks: duplicate defs,
  undefined globals, call signatures). It opens the base asset (SHA-checked), so the first-pass interior objects are
  carried forward by name.
- **Session:** `r01/session_steps.json` (build, fresh-open, probe, monitor gate 0.684 vs court roof 0.672 -> PASS,
  render_extra 38 views, sp_render 13 views; asset SHA unchanged after all renders). Package: `r01/comparisons/`
  (14 sheets), `r01/renders/`, `r01/extra/`. The first r01 draft `847190a37c0b` (commit e1cece0) was never reviewed.
- **Fresh-open check:** `r01/fresh_open_check.json` (refers to 7d83dc50).

### Changes from the unreviewed draft 847190a37c0b (in the r01 build)

- Lobby re-finished per `reference_commons.jpg`: red marble cladding on piers and balustrades, stepped ceiling coffer
  with cove light, glass pendant cylinders, busts on the hall wall, void piers (bacd6206, c4c9721b).
- SE stair S7 per the 2006 plan, with a grade exit (bacd6206, c4c9721b); corridor light runs kept clear of end walls.
- Darker brick and RR7 colours, E_U grey panels, spandrel name panels (7 SW columns kept per
  `sources/south_west_wing_7_cols_proof.jpg`), east exit door with lanterns (53136786, d21f6fdf).
- East-court monitor as an opaque curbed plenum box with a ring curb (research ANSWER 4; d50f68b1, 53136786).
- Leighty Commons: study bar per Commons photo 1, curved 2H01 multimedia display with booths (c4c9721b).
- Matched-view suns and new interior views in `tools/render_extra.py`.

### What changed

**Exterior (rebuilt from the second-pass research; the first-pass shell was deleted):**

- 186 first-pass shell objects deleted (perimeter walls, simple window grids, cornice, entry, reliefs, text, roof
  pieces); 176 first-pass objects kept, 76 of them rebuilt by name with new geometry.
- Footprint follows the measured Purdue GIS ring (`research_notes.md`, "Footprint ring"): south wings at y -28.3,
  central pavilion projecting to y -31.0 (x -14.1..14.5), north service recess (x -17.7..17.4, y 28.4-28.6), east wall
  with the Brown connector abutment, building frame turned 0.38 deg CCW as measured. The first pass was a simplified
  box (x -39.60..39.47, y -36.29..32.03, top 19.04 m); r01 bounds are x -39.33..39.37, y -38.05..31.79, z -0.62..22.60
  (the extra y on the south is the entrance stair to y -38, the extra height is the penthouse/stacks measured by LiDAR at
  ~22 m; the outer walls are on the measured ring, plus the 0.66 m copper cornice).
- Levels from the projective height fit of the north street-view photo and LiDAR: window rows D/C/B/A
  (sills -0.24 / 3.31 / 7.34 / 11.37, heads 1.62 / 5.70 / 9.72 / 13.37), cornice 14.2-14.9, red tile hipped perimeter
  band 14.9 -> curb 18.0 (6 m wide, hips at the corners and over the pavilion), flat roof 17.5, light wells (W court
  roof 3.3, WTHR 200 roof 11.3, E court 3.5-5.2 with its raised middle).
- Per-face opening schedules from the photos: south wings 7 + 7 window columns (pitch ~3.17 m) with limestone strips,
  name panels (BUNSEN, CURIE, DALTON on the east wing; FARADAY, GIBBS, PASTEUR, RAMSAY on the west wing, placement
  assumed nearest the pavilion), quoined SW/SE corner bays; pavilion with 6 Ionic pilasters, 5 portico bays with relief
  panels, frieze "WETHERILL CHEMISTRY LABORATORY", BOYLE / BERZELIUS end bays, rusticated base with 3 doors and the
  entrance stair (landing +0.80-1.0, nine risers) with lamp posts; west facade with the pilastered SW section and 8
  wing-type columns; north recess with 11 columns, louvers and the drive-under loading dock; NW/NE blocks 6 columns;
  east face on the south-wing rhythm (estimate). 6/6 double-hung sashes with dark charcoal frames, limestone belts,
  copper dentil cornice.
- North recess orientation: the recess columns are numbered from the EAST. The compass needle in
  `streetview_north_service_2017.png` points down (camera facing south, image left = east), the dock is at the image
  left, the NW street view shows the dark drive-under opening at the far east end of the recess, and the BCCE 2nd-floor
  plan shows the unlabelled space over it at x 10.7..18.4. The drive-under dock is therefore at x 10.45..16.25 (5.8 m
  wide, 3.5 m clear) with a concrete apron, side walls, a soffit under the 2nd-floor slab, a dock platform, bumpers and
  three bollards; the tall service door, louvers and AC sleeves follow the column order from the east.
- North recess openings re-checked against the matched street-view camera (`m_north_service`, below): row D has
  solid panels at cols 3 and 5-9 (col 3 was a window in the first r01 draft), and small louvered brick vents
  (0.8 x 0.3 m) sit under row C (cols 2-3), row B (cols 0-3) and row A (col 3), where the photo shows them.
- East court roof monitor: its inner deck (z 3.8) is a light laylight with glazing bars instead of the flat black face
  that showed in the draft plan cutaway.
- Brown connector abutment stub (east face, outside the asset ring, a deliberate stub): limestone frame with a grid of
  separate dark glazing per floor (transoms and a mullion per bay), matching the SE photo's 4-storey glazed grid.
- The 1st-floor room behind the dock is a normal full-depth room except over the dock bay; the dock interior no longer
  pokes into the 2nd floor (r01 draft defect, fixed before review).
- First-pass rooftop units re-levelled onto the 17.5 m flat roof (46 objects moved; units that stood over the light
  wells were moved onto the roof deck).

**Interior (kept and extended; no first-pass interior object removed):**

- Floor slabs at the evidence-based levels (FFL -0.6 / 2.6 / 6.6 / 10.6 / 14.5), never crossing a window; ceilings,
  corridor ring per the BCCE 2006 2nd-floor plan (south, west, east, north upper and north lower corridors) with
  terrazzo floors, ceiling light strips and doors; ranges subdivided into lab suites and offices on the plan's partition
  lines (partitions meet the outer walls only at piers).
- Stairs S1 (central north), S2 (SW of WTHR 200), S3 (west), S5 (east), S6 (north near 230 A) with flights, landings,
  rails and slab holes; elevator shaft and doors at the south corridor SE of WTHR 200.
- Signature spaces: split-level main entrance (vestibule +0.80 behind the three portico doors, glazed screen, central
  half flight up to the 2nd-floor lobby, side half flights down to the 1st floor; double-height entrance volume whose
  side walls carry a wood-panel wainscot with an oak cap rail up to +2.3 m (just below the 2nd-floor level, so it is
  seen from the vestibule and the side flights) and warm plaster above, 6 large warm-white recessed light panels and 4
  bronze wall sconces; caffeine-molecule light
  sculpture re-hung in it, its emission capped at 1.0 so it does not wash out the lobby); WTHR 200 lecture hall (17 curved tiers on arcs
  centred north of the lecture bench, fixed seats with writing desks, two radial aisles in line with the plan's doors,
  lecture bench with demonstration hood, chalkboards and projection screen, booth at the back, ceiling at 8.8 with light
  panels); Leighty Commons on the 2nd floor (Catalyst Cafe counter, study tables, charging cubbies, multimedia display:
  first-pass objects re-placed, 16 first-pass text objects placed); WTHR 120 under the east court and a lecture room under
  the west court (WTHR 160/172, estimate).
- Labs: rooms fitted from a kit (fit counts in the r01 build log: 189 lab fit-outs, 12 offices): island benches
  perpendicular to the windows and 0.9 m clear of the glass, with reagent shelves, cup sinks and goosenecks, bench
  instruments and bottles; wall benches with shelving; bench fume hoods on the corridor-side wall with exhaust ducts;
  stools; troffer lights; offices with desks; store racks. 5th-floor attic storey inside the roof band with knee walls
  and the sloped ceiling.
- Corridor finish (estimate): dark vinyl base on both faces of every corridor wall, steel door casings, and oak-framed
  cork notice boards with pinned notices in the free wall lengths on the corridor side (count in the build log).
- Interior paint values raised after the draft test renders read as dull taupe: plaster (0.72, 0.70, 0.65), ceilings
  (0.80, 0.80, 0.78), partitions (0.68, 0.67, 0.62).
- Materials procedural only; no external images or linked libraries.

### Evidence used

`reference_index.json` (28 sources): Purdue GIS footprint, IN 2018 LiDAR, Esri z20 aerial, BCCE 2006 program 2nd-floor
plan (georeferenced), Purdue front photo, OEP south-west view, street-view captures (north, NW, NE), Google Maps
contributor photos (south names, far front, SE), Purdue Chemistry pages (Leighty Commons, accessibility tour, history).

Matched cameras for the three street-view captures were solved from the frames (focal length about 395 px on the
frame, i.e. an 11.1 mm lens on a 36 mm sensor; positions, headings and pitches are in `tools/render_extra.py`, views
`m_north_service`, `m_northwest`, `m_northeast`). In `m_northeast` the Brown Laboratory (a separate asset) is absent,
so the space left of Wetherill is empty in the render.

### Remaining uncertainties / known deviations

- Basement not modelled (below grade, no plan).
- The plan's SW stair (x -37.7..-35.1, y -20..-17.8) is not modelled in r01 (that slot is a lab room); the SE stair
  is modelled as S7 since the r01 build.
- 1st, 3rd, 4th and 5th floor layouts extrapolated from the 2nd-floor plan; room uses (labs/offices) estimated.
- West-wing name panel placement, east-face window pitch, NE block (assumed to mirror NW) and the WTHR 200 section are
  estimates (see `discrepancy_checklist.md`).
- The Brown Laboratory connector itself is outside the asset footprint; only its abutment stub is modelled.
- Corridor trim and notice boards are generic (no photos of the Wetherill corridors were found).
