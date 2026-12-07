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
