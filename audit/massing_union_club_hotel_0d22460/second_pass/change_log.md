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

## r02 (2026-12-07): answers the r01 review (6.55)

- **Asset SHA-256:** `2040c37d354c16c0a94a32cc9333acdfe7b48e45174d613e3626376759d05278` (1,129,669 bytes).
  It was built into the cache as `cache/.../assets/wip_r02d.blend` and copied byte-for-byte to the asset path.
  Exact copy: `cache/.../assets/r02_2040c37d354c.blend`.
- **Base:** the same first-pass r00 file as r01 (SHA-256 `716e12ab...f313`). The builder refuses any other base.
- **Builder:** the same entry point and parts as r01, plus `..._partD.py` (porte-cochere and vestibule).
  The sources that built this file are committed (last source commit 22cc3b89). Frozen copies:
  `modular/buildings/build_massing_union_club_hotel_0d22460_r02.py` and
  `modular/buildings/second_pass/build_massing_union_club_hotel_0d22460_r02_{lib,partA,partB,partC,partD}.py`.
- **Build report** (Blender 5.2.3, background):
  - OBJECTS 209 (meshes 208).
  - BOUNDS x 235.652..277.905, y -284.826..-165.255, z -0.25..21.6. The x maximum is the three flag poles, which lean 27 deg east from the porte-cochere beam; the building itself stays within r01's x 276.932.
  - HYGIENE removed objects Cube, Light and Camera, the collection `Collection`, and the orphan data Cube, Material, Camera and Light.
  - BRUSH/LIBRARY CLEANUP: libraries_left [], brushes_left []. The weak reference on `Material` was replaced by a plain copy, which then went with the Cube. `file_dirs_cleared` 1.

### What changed against r01, by r01 finding

Windows and openings:

- S_body east, floors 2-3: pairs at y 15.6, 21.6, 27.6 and 33.7. Floor 1, north of E_part, keeps only 27.6 and 33.7. The D-bay pair is kept, and the F-bay pair is at 38.0. r01 had six pairs from 14.0 to 32.4.
  - Evidence: MARR-EXT-02 and SHIEL through the reviewer's fitted cameras, plus LiDAR window-head ticks.
- S_body west (plan only): a single at 10.0 and pairs at 15.6, 21.6, 27.6 and 33.7. Source: BoT 2019 plan reading shifted -1 m into the photo/LiDAR frame (est.).
- Middle block east and west pairs at 50.0, 56.1, 62.4 and 68.3; west single at 45.4.
- North block west windows (80.6 to 112.9) and courtyard windows (83.7 to 99.6) from the plan reading (est.).
- Dormers moved between the window pairs (MARR-EXT-02 through the fitted camera):
  - S_body east and west at y 18.4 and 30.6;
  - middle east at 53.0 and 65.1;
  - middle west unchanged at 48.0, 58.5 and 69.0.
- E_part roof skylight: a light-glazed panel x 26.98-28.4, y 19-23, with a perimeter frame and five glazing bars (MARR-EXT-02, est.). The r01 dark flat panel is gone.

Signature features:

- **Tower top:** the crenellation is replaced by a flat brick parapet (14.0-14.9) with a projecting stone coping, small corner blocks and small peaks over the panels. Each face has a recessed carved-stone panel (13.37-14.88) in a raised stone frame, plus 0.3 m vertical strips. The S and E faces are measured on the MARR-EXT-01 crop; N and W mirror them (est.).
- **Tower string courses** at 10.25 and 13.15. The belfry stage gets paired round-arched lights (0.76 m) in flat limestone frames (head ~12.93) on the S and E faces.
- **Oriel:** wall top lowered to 9.85, with a dentil course (9.45-9.65) and a two-step cornice to 10.32. The r01 flat roof cap is removed.
- **Dormers** rebuilt as broad louvred gablets: 2.45 m wide, rise 1.2, depth 1.6, stone trim.
- **Block A:** the r01 quoins are removed (MARR-EXT-01/02 show plain brick corners).
- **Porte-cochere and vestibule** (partD): refitted to the GIS ring; bold beam lettering; box lanterns on the beam face; floodlight; three slack flags on leaning poles; vestibule string course.

Massing:

- **F bay:** moved to y 35.9-40.1 (r01 34.1-37.9), with its gable centred at 38.0 (MARR-EXT-02 fitted camera less the ~1 m plan-frame bias).
- **New W bay** on the west face (x 4.89-5.26, y 35.9-40.1). Source: plan step plus a LiDAR west-slope ridge bump at y ~38. Its detail mirrors the F bay (est.).
- **Middle block:** gable bay at y 71.7-75.7, and a west step-out bay (plan ~74.5 less 1 m, est.).
- **North block:** the mansard outline now covers N_proj; the LiDAR 18.6 flat top runs on over it. A stone-coped brick end wall with kneelers closes N_proj's east end (MARR-EXT-01 crop). The r01 parapet box and its flat roof are gone.

Materials:

- **Brick:** variegated, with per-brick colour stops toward deeper red-orange and dark headers, a 10 mm warm-grey mortar joint and recessed-joint bump. r01 read pink and uniform.
- **Glass:** per-pane tone variation plus a Fresnel sky tint, roughness 0.04. r01 was a flat opaque dark material.
- **New materials:** light skylight glass, and a carved-stone material (Voronoi bump) for the tower panels.

Consistency and file:

- Every oriented box in the builder grows by 0.25 mm plus (k mod 11) x 0.12 mm, so coincident faces no longer z-fight. This targets the r01 black squares and slivers.
- `hygiene()` removes the factory-startup collection and orphan data.
- `scrub_paths()` empties the stored file-browser directory. Residual: the old path bytes stay after the new terminator in the fixed-size buffer. The decompressed file still holds the string `:\Users\gotse\OneDrive\Documents` once. It is not a link or a file reference, and Blender reads the directory as empty.
- The builder fails closed: there are no fallbacks in the material socket lookup, the orphan purge or the user map.
