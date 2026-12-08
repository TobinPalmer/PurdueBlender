# Change log: Union Club Hotel (massing_union_club_hotel_0d22460), Rossen second pass

Mode: exterior-only (brief 1.6). All geometry is authored in research-local metres
(x east from the GIS ring's west edge, y north from its south edge, z up from grade) and moved
into the asset frame (campus XY, identity placement) by (235.802, -284.826, 0).

## r01 (2026-12-07): full exterior rebuild

- **Asset SHA-256:** `38af9560ffef6ab9321268c17716687a01b5d3dffa2fa9e8ed5892b188e1e885`
  (932,672 bytes, zstd-compressed; exact copy `cache/massing_union_club_hotel_0d22460/assets/r01_38af9560ffef.blend`).
- **Base asset:** first pass, SHA-256 `716e12ab4a93c0fb20659ef54577bd3fd5d25e1d380a6a35a6e27a78b975f313`
  (graded 8.1; recoverable from git history and `cache/.../assets/r00_baseline_716e12ab4a93.blend`).
  The builder refuses any other base (SHA check).
- **Builder:** `modular/buildings/build_massing_union_club_hotel_0d22460_second_pass.py` with parts
  `modular/buildings/second_pass/build_massing_union_club_hotel_0d22460_{lib,partA,partB,partC}.py`.
  Frozen per-revision copy: `modular/buildings/build_massing_union_club_hotel_0d22460_r01.py` +
  `modular/buildings/second_pass/build_massing_union_club_hotel_0d22460_r01_{lib,partA,partB,partC}.py`
  (made with `tools/snapshot_builder.py r01`). Run:
  `python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_union_club_hotel_0d22460 -- --python modular/buildings/build_massing_union_club_hotel_0d22460_r01.py -- --base <r00 .blend>`.
  Blender 5.2.3 LTS, background, factory startup.

### What changed against the base

- Removed all 27 first-pass exterior meshes (closed GIS-extrusion shell at 19.23 m, facade
  attachments, roofs, entry). Kept the footprint object `Union Club Hotel` (name, transform and
  custom properties such as GIS_FID). Its mesh is now a 0.25 m slab just below grade
  (z -0.25..0) on the verified GIS ring (53-vertex ring, 106 vertices; vertex digest
  `97e4e7cd0179ecb0031f92ac23795b8ecc5a5f5c70cc9f7b3a7fac471b9c481b`). The footprint is not changed in plan.
- Added an `AssetRoot` empty at identity; every mesh is parented to it.
- Rebuilt the exterior as 182 meshes in the wings and heights of `build_plan.md`:
  - S_body, south end and canted bay (three storeys + mansard, eave 10.2, top 12.4);
  - block A (gabled, ridge 14.0) and the C link (brick ground storey, limestone upper storey with arched window);
  - D and F gabled bays;
  - E_part (one storey, N-S gable roof, ridge 7.2, coped gables, skylight);
  - entrance vestibule and the porte-cochere (brick piers, lettered limestone beam and east gable, slate gable roof, lanterns);
  - middle block (mansard eave 10.4, top 12.8) with louvred gablet dormers;
  - the crenellated tower (14.0 / 15.0) with paired round-arched windows, and the three-storey limestone oriel;
  - connector, stair tower with penthouse (20.4 / 21.5);
  - north block (five storeys, mansard 16.3 / 18.6), north cross bay with gable and louvre, north projection (18.0).
- Window schedule per face and floor as in `build_plan.md` (pairs with transoms in limestone
  surrounds, string courses, dentil course under the eave band, limestone plinth).
- Materials are all procedural: running-bond brick, limestone, variegated slate, cream frames,
  dark reflective glass, membrane, black metal. There are no images.

### Portability

- Removed the linked library `//..\..\..\blender\blender-4.5.15-windows-x64\4.5\datafiles\assets\brushes\essentials_brushes-gp_draw.blend`
  and its brush datablocks; ran orphans purge (`BRUSH/LIBRARY CLEANUP {'libraries_left': [], 'brushes_left': []}`).
  The fresh-open check finds no linked libraries and no external images.
- Leftover strings (none of them is a link, and the portability gate passes). `tools/blend_string_locator.py`
  found them in the decompressed file:
  - the scene tool-settings brush `AssetWeakReference`s (`brushes/essentials_brushes-*.blend/Brush/...`).
    These are relative identifiers into Blender's bundled "essentials" library and appear in every
    Blender 4.3+ file;
  - a `LibraryWeakReference` on material `Material` that still holds the old absolute brush-file path
    (append-reuse bookkeeping);
  - the user's Documents folder as a file-browser "last directory" in the stored UI (`FileSelectParams`).
  - r02 adds `scrub_paths()` to the builder to remove the last two.

### Checks

- Fresh-open check (`r01/fresh_open_check.json`): scene, collection and AssetRoot present, root at
  identity; 183 objects / 182 meshes; linked libraries none; external images none; objects
  without material none. World bounds x 235.652..276.932, y -284.826..-165.255, z -0.25..21.6,
  inside the first-pass bounds and on the verified footprint.

### Evidence used

MARR-EXT-01, MARR-EXT-02, CDG-EXT-01, SHIEL-EXT, SHIEL-EXT-2, COMMONS-DD33, Esri z20 orthophoto,
Indiana 2018 LiDAR (`research/.../lidar_roof_heights.json`), Purdue BoT 2019 plans (L02 window
rhythm), GIS footprint. Positions marked (est.) in `build_plan.md` are estimates.

### Remaining uncertainties (r01)

- The west and north window spacing, the connector, N_proj and E_part north windows, and the inner
  porte-cochere piers are estimated (no clear photo coverage).
- Block A's Tudor window bay belongs to the Memorial Union (outside the GIS ring) and is not modelled.
- Wall heights come from LiDAR (2018, pre-renovation) and are corrected for grade. Storey sill heights are estimated from the photos.

### Renders and comparisons (r01)

- 13 standard views (Cycles CPU, res 1100, 24 samples) in `r01/` with `inspection.json` and
  `render_settings.json`, made by `tools/render_rev.py` (one Blender session; it also runs
  `tools/match_render.py`).
- Matched-camera views (res 1400, 16 samples) in `r01/match/` with `match_render_meta.json`:
  marr02, se_eye, porte_e, court_ne, tower_e, north_nw, ncourt_e, marr01, shiel, dd33.
- Side-by-side sheets in `r01/comparisons/` (`tools/make_sheets.py r01 --prev baseline_next30`):
  ref_marr02, ref_cdg, ref_marr01, ref_marr01_se, ref_shiel, ref_dd33, ref_dd33_porte, ref_esri_roof,
  before_after_{elevations,obliques,eye}.
- Known r01 issues for r02 (found by the author after the r01 renders and before any review):
  porte-cochere lanterns hang below the beam on rods (photos show box lanterns on the beam's
  south face); porte-cochere piers span 7.4 m N-S where the GIS ring gives 6.63 m; the D gable bay
  looks narrow against MARR-EXT-02; the marr02 and marr01 matched cameras are badly placed
  (marr02 is a telephoto from about 65 m east).

## r02 (2026-12-07): answers the r01 review (6.55) with the research lead's measurements

- **Asset SHA-256:** `eb2f11307edb67b0ba97b2124ea9833edba84fb792a6855ca4c71339e5052ce2` (1520614 bytes), built by `second_pass/tools/build_and_render.py` in one Blender job (log `cache/.../logs/job_r02.log`).
  Exact copy: `cache/.../assets/r02_eb2f11307edb.blend` (hash-verified by the job). Build record: `second_pass/r02/build_info.json`.
- **Base:** the same first-pass r00 file as r01 (SHA-256 `716e12ab...f313`). The builder refuses any other base.
- **Builder:** `modular/buildings/build_massing_union_club_hotel_0d22460_second_pass.py` with `second_pass/build_massing_union_club_hotel_0d22460_{lib,partA,partB,partC,partD}.py` at commit 37a5f064.
  The job hashed these sources before and after the build (`builder_sources_sha256` in build_info.json). Frozen copies: the same names with `_r02`.
- **Positions** come from the research lead's answers in commits 9d4b8125, 9e109186 and a2b4574c (research-local metres, campus = (235.802 + x, -284.826 + y), +-0.22 m) unless marked est.
- **Build report** (Blender 5.2.3, background): the build took 16 s (`build_info.json`). The same job then re-opened the cache copy from disk; `r02/fresh_open_check.json`: scene, collection and identity `AssetRoot` present; 246 objects (245 meshes); no linked libraries, external images or objects without a material; world bounds x 0-277.905, y -284.94-0, z -0.25-21.55; footprint `Union Club Hotel` 106 vertices, digest `97e4e7cd...`. A decompressed byte scan of the asset (2026-12-08 01:15Z) found 0 hits for Documents, OneDrive, Users, gotse and .t3; the 4 `C:\` byte matches lie inside vertex float data, not strings.
- **Renders:** all 13 standard views and 9 reviewer views (m_marr02, m_cdg, m_marr01, m_shiel, m_shiel2, m_dd33, c_porte_se, c_tower_se, c_mid_east) were saved before the 2026-12-08 00:53Z server restart killed the job. Not rendered: c_court_e, c_north_ne, c_north_nw, c_west_s, c_west_n, g_vest, g_mid, x_ns, x_we, x_we_north and `extra/cameras.json` (the cameras are in `review_r01/tools/review_views.json`). Committed: `r02/*.png`, `r02/match/` (matched views renamed `match_<ref>.png`, close-ups as `c_*.png`) and `r02/comparisons/`

### What changed against r01, by r01 finding

Windows and openings (F1, F3, F8, F9, F10):

- **S_body east (F1):** pairs at y 15.72 and 22.19 on floors 2-3 (above E_part), and at 28.26 and 34.34 on all floors. r01 had six pairs from 14.0 to 32.4.
- **S_body west (F8):**
  - floor-1 door and floor 2-3 singles at 10.35;
  - the 2020 8Eleven glazed front (9e109186 A9(2)): a flush limestone frame 0.34 m wide round y 12.40-19.05, from grade to 6.54. It holds three dark-bronze bays (y 12.74-14.21, 14.75-16.63 and 17.17-18.71) separated by 0.54 m brick piers.
    - Every bay has a door-head transom at 3.12 and an upper transom at about 4.7.
    - Bays 1 and 3 have a centre bar above the door-head transom and a door/sidelight bar below it (at 13.69 and 17.76). Bay 3's sidelight is on the south, as measured; bay 1's door side is est.
    - Bay 2 has one bar at 15.69 over its full height.
    - The grade plinth and the 3.55 string course stop at the frame;
  - a pair above it at 15.50 (floor 3);
  - a pair at 21.88 on floors 2-3 whose floor-1 lights are blind, brick-infilled and recessed 50 mm;
  - pairs at 28.02 and 34.13;
  - a second limestone string course at 3.55.
- **Middle block (F3, F9):**
  - east pairs at 50.60, 56.68, 62.72 and 68.77;
  - west single at 46.0 and pairs at 50.45, 56.43, 62.50 and 68.68;
  - south pair at x 23.08 (9e109186 A9(5); r01 23.0).
- **North block, 1955 (F10; 9e109186 A9(4)):**
  - Windows are 1.05 m 1-over-1 dark-bronze singles, set in grouped pairs 1.70 m centre to centre. Each sits in a flush limestone surround: head 0.24, sill 0.18, and quoined jambs of five tabs alternating 0.24 / 0.15 m.
  - Sills at 1.25 / 4.45 / 7.53 / 10.61 / 13.68.
  - Courses: plinth 0-0.55, string course 3.85, a continuous F5 sill course at 13.48-13.68, and a dentil course 15.75-15.95 under the 15.95-16.30 cornice.
  - Axes on the west face (x 0.02): eight, y 85.21-108.58.
  - Axes on the courtyard face (x 15.33): six, y 85.22-101.36.
  - Axes on the north face (y 119.38): six, in three grouped pairs at x 13.02 / 14.73, 18.48 / 20.19 and 23.89 / 25.60 (a2b4574c, L01 plan, +-0.10 m). The 9d4b8125 axes at 11.33 and 13.78 had picked up the N-NW step-back and an interior partition.
  - Courtyard south face (y 103.93): x 16.68, 18.41, 23.88 and 25.70.
- **Dormers (F4):** broad louvred gablets centred between the window pairs, two per side, all 2.65 m wide with a 1.3 m rise:
  - S_body at 19.0 and 31.3;
  - middle block at 53.6 and 65.8.
  r01 had narrow dormers in other positions.

Signature architecture (F5, F11, F12, F13):

- **Tower:** the lower stone strips are on the S and E faces only. The top stage is as in the r02 work: a flat brick parapet with stone coping, corner blocks, panel peaks and recessed carved panels.
- **Stair tower** (north of the tower; 9e109186 A9(3)):
  - deck at 20.44, with a coped parapet to 21.25 on all faces;
  - string course 19.45-19.70;
  - on the east face only: four stone strips (19.70-21.05, at y 77.05 / 78.85 / 80.50 / 82.30); a stone-framed louvred vent (0.95 x 1.35 m from 17.50, 11 slats) on a stone foot block; and a central stone-coped peak 1.90 m wide whose coping tops out at 21.55;
  - the deck is an open membrane roof with a small roof-hatch curb (about 1 x 1 m, to 20.86). r01's brick machine room is removed: a2b4574c found the LiDAR flat at 20.29-20.49 inside the parapet.
- **Canted bay** (south-west; 9e109186 A9(1), a2b4574c), smooth limestone on all three storeys:
  - footprint on the full GIS ring: front at x 3.53, y 0.97-3.31, with both splays 1.37 m long. The SW splay now reaches y 0.00; r01 clipped it at y 0.41, making it only 0.80 m;
  - a stone-mullioned pair (0.65 + 0.22 + 0.65) centred on the front at y 2.14, and a 0.58 m single at the centre of each splay (a2b4574c, measured +-0.04 m). All have plain 0.05 m ashlar reveals with no projecting surround;
  - sash patterns: F1 2-over-2 with a transom; F2 3-wide by 5 high; F3 6-over-6;
  - spandrel panels recessed 40 mm (est.) with the carved slabs, a dentil course at 2.68-2.82, an F2 sill band, a recessed frieze 9.65-10.25 and a cornice necking at 10.30;
  - a flat stone parapet and coping to 10.75.
- **Entrance:** vestibule doors in dark bronze, like the curtain wall.
- **Kept from the r02 work:** the oriel cornice, porte-cochere refit, beam lettering, lanterns, flags and E_part skylight (see the r01 section for the r01 state).

Proportions, massing and roof (F2, F11):

- **F bay** (REQUEST 8, answered by 9e109186): face at x 21.65 from y 36.29 to the middle block (the wing is sunk to 41.0). The pair (0.72 + 0.20 + 0.72) and the coped gable (37.30-40.60, coping top about 12.7) are centred on 38.95.
- **W bay** (new): x 4.83-5.22, y 36.09-41.55, with a pair at 38.73 and a coped gable at about 12.65. The 3.55 string course runs across it.
- **D bay:** y 8.78-13.97 (9e109186), projecting 0.35 m, with its floor 2-3 pair at 11.31 (off-centre, as measured). Its coped gable (9.45-13.25, coping top about 12.75) has a slate roof back to x 17.0.
- **Middle block:**
  - an east front-gable bay, y 71.89-76.93 at x 31.0, with its pair at 74.22 and a coped gable (apex 12.9);
  - a west gabled step-out, x 13.78-14.16, y 71.78-76.70, with its pair at 74.00.
- **North block** (9e109186 A10):
  - Five step-outs at the measured extents, each with one 0.76 + 0.22 + 0.76 shared-mullion pair on all five floors:
    - W-S: y 78.58-83.20, pair 81.00;
    - W-N: y 110.31-114.93, pair 112.62;
    - N-NW: x 6.60-11.21, pair 8.38;
    - N-NE: x 27.86-32.21, pair 29.66;
    - the courtyard NCrossBay: x 27.88-32.22, pair 29.70.
  - Each step-out carries a stone-coped cross gable: a closed pediment on the cornice, coping tops 18.66 / 18.55 / 18.88 / 19.00 / 18.75, a limestone-framed 0.85 x 0.80 louvre at 16.75 and a cap block on the peak. Each slate ridge dies into the mansard; there is no continuous N-S ridge.
  - a dark roof-plant box at x 9-11, y 108-111 (LiDAR 19.0-19.7);
  - N_proj has one window stack, on its south return at x 33.68; its east and north walls are blank (A9(6)).

Materials and colour (F14):

- **Brick:** warm terracotta, matte, with about 10 mm light buff / cream-grey mortar joints.
  - The 1929 and 1939 walls use 5:1 American bond: every sixth course is a header course (half-length bricks with a darker russet tint).
  - The 1955 block and its step-outs use running bond.
- **Slate:** variegated charcoal / blue / purple-grey.
  - Defect fixed: in r01 and the earlier r02 work the slate colour never reached Base Color, because the shader linked sockets by a name that bound an unavailable socket. It now uses a Mix node.
  - The express-lane probe at commit a7f4f254 confirms the wiring: Base Color is driven by ShaderNodeMix, for 24 materials with 0 problems.
- **Other:** limestone buff-cream; sash frames cream; curtain wall, 1955 sashes and doors dark bronze.

Consistency and file (F6, F15):

- **Coincident faces:** every oriented box grows by 0.25 mm + (k mod 11) x 0.12 mm, so coincident faces do not z-fight. The step-outs' inner edges are sunk into the block, so no step-out face is coplanar with a block face.
- **Stored path:** `scrub_paths()` overwrites the whole 255-byte file-browser directory buffer before clearing it.
- **Missing footprint:** the build stops (`SystemExit`) if the footprint object is missing.
- **Diagnostics:** `edge_for` prints `EDGE_FAR` for any window point more than 0.15 m off its face. Result for this build: not captured. The builder prints to the wrapper's stdout, which was lost when the 00:53Z restart cancelled the job; `job_r02.log` holds only Blender's own messages. The r03 job tees stdout to a file.
