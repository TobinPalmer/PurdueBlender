# Agricultural Administration Building (AGAD): second-pass change log

Exterior-only mode (brief 1.6). Split research mode (brief 1.7): references come from the research lead
(`research/second_pass/buildings/agricultural_administration_building/`). Modeler photo measurements are listed
under each revision and marked "modeler". Overlay and crop images are diagnostic projections, not renders.

## baseline (first-pass asset, unchanged)

- **Asset sha256:** `58aa4ae10ced6f0814616b7ad7afc624a72925c2d48c708bab8554771eee0b8b`
  (`modular/buildings/agricultural_administration_building.blend` at batch start).
  Cache copy: `cache/agricultural_administration_building/assets/baseline_58aa4ae10ced.blend`.
- **Structure** (`baseline_next30/inspect_detail.json`, `fresh_open_check.json`):
  - 6 meshes in `Asset_agricultural_administration_building` and no AssetRoot.
  - The 24-vertex GIS ring is extruded 0–17.2 m as one closed brick shell, with a flat roof cap at 17.12–17.22.
  - Facade details are merged into 4 meshes (glazing, frames, limestone, 2 steel rail posts).
  - `AGAD_Preview_Only` (300 × 300 m ground plane, area light, camera) renders together with the asset.
  - The scene engine is EEVEE, and `render.filepath` is another machine's absolute path.
  - World bounds: x −34.490..29.587, y −28.783..16.887, z −0.065..17.220.
- **Renders:** `baseline_next30/` holds 11 of the 13 official views. Chain B of r01 renders eye_east and eye_west
  from the cached baseline copy.
- **Known errors** (research `discrepancy_checklist.md`):
  - The west terrace and the south porch are extruded to full height.
  - The roof is flat; the real roof is hipped standing seam at 38.1°.
  - The east accessible portal sits on E11 with a slab stoop and two rail posts, which is why y reaches −28.78.
    The real portal is on E10, bay E2.
  - There is no cornice, pediment, portal composition or window family detail.

## r01

- **Builder:** `modular/buildings/build_agricultural_administration_building_second_pass.py`. The frozen copy
  `..._second_pass_r01.py` has sha256 `bd7c13b341353992d4ecf1ef396aa82cb240c0a4a46172f1f6f994384d3dae19`
  (pin `cache/<id>/tmp/r01_builder.pin`).
- **Asset sha256:** not yet known. It is filled in from `r01/build_record.json` after chain A.
- **Driver:** `second_pass/tools/agad_chain.py r01 A|B`.
  - Part A: build and save, cache copy `assets/r01_<sha12>.blend`, `build_record.json`, matched cameras
    S03/S07/S08/S09, review views N/S/E/W/NE/NW/SE.
  - Part B: SW, roof and eye_* views, plus 13 close-ups.
- **Dry run of the frozen builder** (express job, `cache/<id>/tmp/dryrun_a2.json`):
  - 20 objects (19 meshes plus AssetRoot), all parented to AssetRoot, procedural materials only.
  - Footprint: 24 z = 0 vertices, maximum ring deviation 1.5e-6 m, minimum z 0.
  - Bounds: x −34.480..29.577, y −25.886..16.884, z 0..21.80.

### Changes

**Asset hygiene**
- Added the AssetRoot empty at identity as the parent of every mesh. The collection, scene, local frame and
  object name `AGAD_GIS_outline_primary_shell` are preserved.
- `AGAD_Preview_Only` is kept but hidden from renders. `render.filepath` is now `//`.
- The 5 merged baseline detail meshes are replaced by 18 material meshes:
  - `AGAD_Brick_Walls`, `AGAD_Brick_Pilasters`, `AGAD_Base_Panels`
  - `AGAD_Limestone_Trim`, `AGAD_Cornice`, `AGAD_Terrace_Ashlar`, `AGAD_Inscription`
  - `AGAD_Window_Frames`, `AGAD_Glass`, `AGAD_Blinds`, `AGAD_Interior_Backing`, `AGAD_Doors`
  - `AGAD_Rails`, `AGAD_Roof`, `AGAD_Porch_Roof`, `AGAD_Terrace_Deck`, `AGAD_Roof_Vents_Dark`, `AGAD_Roof_Vents_White`

**Massing and roof** (research README sections 2–3)
- **Raised basement:** limestone ashlar, 0–2.70 m, on the exact GIS ring.
- **Two-storey brick block** on the ring, minus the porch (v15–v16) and the terrace (v20–v23), up to the
  cornice at 13.78 m.
- **Three hipped standing-seam solids at 38.1°**, eave base 14.50 m, unioned with the E05 pediment gable:
  - main bar, ridge 21.27 m
  - west wing, ridge 21.05 m
  - east wing, ridge 21.11 m

  These match the LiDAR roof planes (main ridge 21.05–21.28 m).
- **Rooftop equipment** from the LiDAR DSM: the east-wing dark stack to 21.8 m, a white hatch and curb, a dark cap
  and a vent pipe.
- **West terrace** (E20–E22), one storey: ashlar walls, membrane deck at 3.43 m, coping to 3.54 m, a centre door
  and 2 windows.
- **South courtyard porch** (E14–E16): stone walls to 3.05 m, double doors, low hipped roof 3.00–3.55 m.

**Vertical datum** (research answer 2, commits 1bedff0d / 52e50fce, ±0.05 m)
- Water table 2.70–3.02 m, first-floor sill course to 3.36 m.
- F1 openings 3.36–6.68 m.
- F2 lug sills 8.26–8.50 m, openings 8.50–11.50 m, tall trapezoidal keystones up to the architrave.
- E2 and W2 stair windows crown at 11.65 m.
- Giant pilaster capitals 11.88–12.48 m, architrave 12.48–12.90 m (= GIS F03 slab), brick frieze 12.90–13.78 m.
- Bed moulding 13.78–13.84 m.
- Modillions 13.84–14.08 m: 0.30 m wide × 0.24 m high at 0.60 m centres, on every wall run of at least 0.9 m.
- Corona 14.08–14.40 m, crown 14.40–14.66 m (LiDAR eave), projection 0.29–0.31 m.

**Facades** (research README section 4; dossier window families per bay)
- Every wall run is built from `facade_specs()`: window families, crossette heads and keystones, lug sills
  (h 0.24 m), segmental basement windows, recessed brick base panels and giant pilasters with capitals.
- **East portal moved to E10 bay E2** (y 4.37 m): a storefront in a limestone surround, lintel 4.22–4.59 m,
  keystone to 4.90 m, with the stair window above (S07; research 3D check at 8800dc3b).
- **West entrance** (E00 bay W2, y 6.03 m): stair-hall door in a limestone surround, with the stair window above.
- **SE exit door** (E11, x 25.35 m): limestone surround, lintel 2.60–3.02 m.

**North centre** (E05 bay N6), rebuilt at true scale (research answer 2; S03, S04, S05, S09, archival hires_pb_120)
- One continuous limestone frame, outer c ± 2.95 m and inner c ± 2.30 m, with panelled jambs. A segmental head
  carries a keystone up to the architrave.
- Portal row, left to right: sidelight, Tuscan column, door, column, sidelight.
  - Sidelights at c ± (1.80–2.30), glazed 3.30–4.98 m, over dados with raised borders.
  - Columns at c ± 1.53 on 0.36 m plinths.
  - Double door 2.47 × 3.31 m with a 4-light transom (bar at 3.80 m).
- Impost blocks 4.98–5.71 m. A segmental archivolt rises to 6.63 m over the tympanum.
- Tympanum: incised **ERECTED** (centre z 5.87 m, 1.60 × 0.30 m), **A.D. 1908.** (z 5.56 m, 1.32 × 0.23 m) and a
  carved cartouche. The letters are Blender's built-in font converted to mesh, so no font datablock remains.
- Brick spandrel to 7.20 m, then a 2-part sill band to 7.65 m on 2 corbels under the mullions.
- Window 4.60 × 4.30 m: 3 lights × 4 rows plus a dark arch head.
- Stair: 7 equal risers (0.239 m) from z 0 to the 1.67 m landing, front at d 2.20 m (y max 16.884 m; manifest
  16.887 m). Stepped cheek blocks (rear 1.92 m, front 1.45 m) and 3 aluminium rails.
- Giant pilasters at c ± (3.00–4.15).
- Plain brick corner piers carry console pendants at c ± (4.55–5.60): a 4-block drop 11.05–12.48 m and paired
  scroll consoles 12.52–13.84 m.
- Pediment: raking corona and bed moulding with raking modillions, brick tympanum, stone diamond, brick
  acroterion pedestal, and a finial cap to 17.05 m.
- Brick wing blocks behind the eave ends (u 0–1.30 and 10.32–11.62) rise to **15.85 m** under a stone cap.
  Research first gave about 15.55 m. The modeler's crops read at least 15.9 m, and research confirmed
  15.85–15.95 m at 8441666b.

### Modeler measurements

All crops are in `r01/evidence/` (`index.json`).

- **S09 portal and window** (on the research scale of 42.38 px/m):
  - window 194 px wide = 4.58 m, about 4.41 m tall
  - glazing rows about 0.95 m
  - arch head about 0.5 m
  - corbels sit under the mullions
- **S03 E03 cornice:** modillions at 0.60 m centres, about 0.30 m wide.
- **S03 / S09 pediment wing blocks:** top at 15.9 m or higher (see above).
- **Inscription orientation:** checked from the north on exported triangles (`check_inscription`). ERECTED
  reads left to right, and so does A.D. 1908.

### Diagnostic checks (not renders)

- **Overlays of the exported r01 triangles through the fitted cameras** (`tools/overlay_preview.py`):
  - S08 lines up.
  - S09 lines up after research refit V09 at 8441666b. The old fit had a 16 px horizontal offset from a crop
    margin.
  - S03 lines up on the facades. The model's main ridge projects about 13 px (about 0.7 m) above the photo's
    ridge.
- **Camera-fit convention:** the research fits use u = k·x/d + shift, but Blender's lens shift has the opposite
  sign.
  - Shown by `tools/probe_shift_sign.py` (express job 19:09 EST, `cache/<id>/tmp/probe_shift_sign.json`).
  - `agad_chain.py` now negates the fit shifts for the matched renders.
  - The matched-render meta records the Blender shifts that were used (`blender_shift_xy`).

### Evidence used

- Research README / dossier (GIS ring FID 267, LiDAR planes and heights, window families, discrepancy
  checklist).
- Research answers at 8800dc3b, 1bedff0d, 52e50fce and 8441666b.
- Photos S03, S04, S05, S07, S08 and S09 (`second_pass/sources/` and research cache `refs/helper2_external/`),
  plus the archival hires_pb_120.

### Remaining uncertainties

- **Stair:** the +0.28 m north-lawn rise is not modelled. Local grade is flat at z 0, so the stair starts at z 0
  with 7 equal risers.
- **Pilaster and column capitals:** simplified to stacked blocks with volutes, not carved.
- **South courtyard walls (E12–E18) and the post-1978 east-wing extension:** bay detail comes from the module,
  orthophoto lintels and S08 only. Research coverage notes that no close ground photo exists.
- **Roof ridge in the matched views:** the S09 fit is a telephoto with nearly planar fit points, so its camera
  distance is weakly constrained.
  - Through V09, the photo's ridge projects about 50 px above the LiDAR ridge.
  - Through V03, it projects about 13 px below it.
  - The two cameras disagree, so the ridge follows LiDAR (21.27 m), not the photos.
- **Interior:** none (exterior-only). Glazing shows blinds and a dark backing plane. Floor slabs are not modelled.
