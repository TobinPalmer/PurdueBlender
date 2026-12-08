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
  `..._second_pass_r01.py` has sha256 `7237d4685e7545399e8b3c5522fda17a960f067f4e2e7db76778402f732a794b`
  (pin `cache/<id>/tmp/r01_builder.pin`). It was re-frozen at 19:59 EST, after the 19:53 server restart
  cancelled the queued r01 jobs before chain A started (see "Re-freeze at 19:59 EST" below). The earlier
  frozen copy, `bd7c13b34135...`, was never built.
- **Asset sha256:** `f5375efb4b13574fd677e1ba22b6b50a60b51befa06b2445f218800fab910be7` (843,773 bytes), built
  by chain A at 19:59:49 EST in 16.6 s (`r01/build_record.json`). Cache copy
  `cache/<id>/assets/r01_f5375efb4b13.blend`.
- **Driver:** `second_pass/tools/agad_chain.py r01 A|B`.
  - Part A: build and save, cache copy `assets/r01_<sha12>.blend`, `build_record.json`, matched cameras
    S03/S07/S08/S09, review views N/S/E/W/NE/NW/SE.
  - Part B: SW, roof and eye_* views, plus 13 close-ups.
- **Dry run of the frozen builder** (express job `agad_chain.py r01 A --pin ... --dry`, 19:59 EST, sha 7237d468):
  - 20 objects (19 meshes plus AssetRoot), all parented to AssetRoot, procedural materials only, errors [].
  - Footprint: 24 z = 0 vertices, maximum ring deviation 1.47e-6 m, minimum z 0.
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

### Re-freeze at 19:59 EST (chain A had not started)

These changes were first committed as r02 work in progress (edef91d1). The restart cancelled both r01 jobs
before chain A started, so r01 was re-frozen with them instead of building them later as r02.

- **Paired-window width 2.59 → 2.75 m**, for every `pair` opening on F1 and F2 (`WIDTH['pair']`).
  - The README value (2.59 × 3.07 m, w/h 0.844, from S07) was scaled from the old F1 height of 3.07 m.
  - Research answer 2 set F1 to 3.36–6.68 m (3.32 m), but the width was never rescaled.
  - Modeler measurement: see "Modeler measurements". Research request 3 asks research to confirm.
- **F2 sills project unevenly**, each side limited by the free wall beside it:
  - Most faces: short lugs capped at 0.25 m. S03 E07 shows lug ends about 0.2 m past the jamb, and S08 N11
    about 0.3 m.
  - E10: capped at 0.72 m. In S07 the E1 F2 sill spans photo x 431.5–627.5 (about 4.19 m), and the E3 F2 sill runs
    about 35 px (0.75 m) past its north jamb.
  - Before this change, every F2 sill projected at most 0.15 m.

### Modeler measurements (S07, frontal pixel scale)

**Method**
- S07 is nearly frontal to E10: the sunken walk is symmetric about the portal.
- Horizontal scale, from parts whose size comes from research:
  - storefront frame: x 228.75–337.5, 108.75 px for 2.28 m (47.7 px/m)
  - stair window: about 101 px for 2.20 m
  - base panels: 90 px and 93 px for 1.93 m
  - E1 basement windows: 44.25 px and 45 px for 0.95 m (46.9 px/m)
- Vertical scale at E1:
  - F1 opening: 152.5 px for 3.32 m (45.9 px/m)
  - basement window: 72.5–73.75 px for 1.57 m (46.5 px/m)

**Results**
- **E1 F1 frame:** x 467.5–596.75 (129.25 px), y 177.5–330 (152.5 px), so w/h is 0.848.
  - That gives 2.76 ± 0.05 m.
  - The E1 F2 frame measures 124.5 px, which matches F1 after the ~3 % keystone between floor levels.
- **Positions relative to the portal centre**, at 46.8–47.7 px/m:
  - E1 window: +5.29 m
  - E1 basement pair: centre +5.45 m, spacing 1.83 m
  - E2/E1 panel: +2.63 m
  - E3/E2 panel: −2.64 m
  - E3 north jamb: −3.97 m
  - NE panel: south edge +7.27 m
- **Model values** (portal 4.37, E1 9.57, panels 6.95 / 1.80 / 12.6): within about 0.1 m of these, except the E1
  basement pair, which is off by about 0.25 m. Positions are left unchanged. Research request 3 asks for a refit.
- **Earlier back-projection through V07** (E1 ≈ 10.05, pilaster ≈ 7.22): withdrawn. See the next section.

### Diagnostic: V07 camera fit (research viewpoint_log, not changed by the modeler)

- **V07 fit:** camera (44.04, −1.80, 0.66), yaw 85°, shift_x −0.336, RMSE 9.4 px. That puts the camera about 6 m
  south of the portal axis.
- **Projected through V07, r01 shows a horizontal-scale gradient that the photo does not have:**
  - E3 basement window: 51 px wide; E1 basement windows: 38–39 px. The photo has 46 px and 44–45 px.
  - E1 F1 projects to x 452–560; the photo has 468–597.
- **Consequence:** S07 matched renders show E1 misaligned by 16–37 px whatever the model does. Research request 3
  asks for a refit with control points spread across E10.

## r02 (frozen; build queued, not built yet)

- **Frozen** at 21:26 EST: `_r02.py` sha256 `11c24ecdd471...`. That version was never built.
- **Re-frozen** at 21:57 EST, before its queued AB job started: sha256
  `20f3f168892346ad14ad7240cc57c80a5a0483bf9f9c5007f7e2e17ba1110db4`. This version adds research answer 3 and the
  pediment correction (section "Re-freeze at 21:57 EST" below).
- The r01 review has not run yet, so its findings go into r03.

- **Scene engine:** set to Cycles with the CPU device. The scene was still EEVEE, inherited from the baseline;
  headless EEVEE crashes on this machine (brief section 4). Renders are not affected, because `sp_render.py` sets
  its own engine.
- **Paired-window centre strip and frames (all `pair` windows, F1 and F2):**
  - Centre strip goes from 0.16 to 0.36 m, outer sash frame from 0.065 to 0.11 m (`KIND`, `MAIN_BW`). Single and
    narrow-pair windows get the same 0.11 m frame.
  - Method: S07 grey-level profiles across the E1 window (north of the portal), averaged over rows 296–306 (F1) and
    60–70 (F2). Dark/bright transitions at F1: frame 468.5–473.5, glass 473.5–521.5, strip 521.5–538.5,
    glass 539–586.5, frame plus north reveal 587–595.5 px. The strip is 17 px of 127 px (0.134 of the width) at F1
    and 17 of 124.5 px (0.137) at F2, so 0.37 m at the 2.75 m width; the left frame is 5 px (0.11 m).
  - Rails were checked on the same window (column 545–580, rows 170–340): upper rail at 0.62 and lower rail at
    0.33 of the frame height, 2–3 px thick. They match r01 (0.62 / 0.31), so they are unchanged.
  - Side note for research request 3(a): the right-hand 8.5 px includes about 3.5 px of visible reveal, so the
    frame-to-frame opening may be closer to 2.67 m than 2.75 m. The width is unchanged until research answers.
- **Glass:** more reflective and lighter (Fresnel IOR 2.1 to 3.0, metallic base colour (0.80, 0.88, 0.95),
  transparent tint (0.50, 0.55, 0.58) to (0.80, 0.84, 0.86)).
  - Method: r01 matched renders V03/V07/V08 show every pane near-black (sRGB about 52–62). In S03, S07 and S08 the
    unobstructed panes read light (S07 grey level 150–200 against brick at about 50, from the profiles above).
  - `sp_render` lights with a uniform sky at strength 0.6, so a physical 4–8 % reflection reads as black. This is a
    look match under the review lighting, not a measured reflectance.
- **Blinds:** cream blinds are more frequent and the logic changes. Per sash column:
  - 12 % full height;
  - otherwise 40 % get an upper-sash shade, either at the meeting rail or part-way down from the head;
  - independently, 30 % get a lower blind of varied height.
  - The sheets do not overlap. r01 had 30 % lower and 8 % full, seen through a 0.5 tint, so they barely showed.
  - Evidence: dossier materials table ("off-white / cream interior roller blinds pulled to varied heights", S04,
    S07, S08). S07 E1 F1 has shaded upper panes, and S08/S03 show white blinds in many sashes.
- **Roof colour:** standing-seam base colour (0.40, 0.125, 0.085) becomes (0.48, 0.15, 0.10), which is the
  dossier's sunlit sRGB #B86B58 converted to linear.
  - Method: r01 V03 roof median sRGB (111, 79, 77) against S03 (224, 180, 175) over the same box
    (x 560–640, y 118–148 at 1000 px). Part of the gap is lighting: `sp_render`'s sun stands south-east at 40°
    elevation, so the north slope gets cos ≈ 0.12, while the May-noon sun in S03 gives about 0.45.
  - The base colour moves only to the dossier value. It is not pushed to the photo brightness.
- **Roof seams:** the seam band widens from 0.075 to 0.09 of the 0.42 m pitch (0.038 m) and is now darker than the
  pan (base x0.72; it was a x1.18 highlight). The bump is unchanged.
  - Method: in S09 the standing seams read as dark vertical lines about 19 px apart. At the dossier's S09 scale of
    42.4 px/m (modillions, same depth as the lower roof) that is 0.45 m, which matches the 0.42 m pitch. So in the
    photos the shadowed side of the rib is what reads, not a highlight. In the r01 review views the light seams
    barely show (4x crop of `r01/south.png`, roof band).
- **r01 review views checked (21:25 EST, all 7 at full frame plus 4x/5x crops of the roof):** no new geometry
  defects. Rooftop items (white hatch and curb, dark stack and caps) match the evidence in the `vents()` docstring.
  The open gaps are the ones listed above (dark glass, narrow centre strip, few blinds, roof tone).

### Re-freeze at 21:57 EST (r02 AB job still queued, position 22; it reads the pin when it starts)

**Pediment: corona apex 16.72 → 17.08 m, rake 21.4° → 24.0°.** This departs from the dossier (21.4°, apex 16.72,
README line ~140). Research request 4 (sent 21:52 EST) asks research to cross-check it.
- **S03:** compared with the r01 V03 matched render through a linear vertical map, render y → photo y
  (y_p ≈ 1.036·y_r + 5.8).
  - The map is fitted on the parts that agree: rake tips, horizontal cornice, modillion row and wing blocks.
  - Corona apex: the photo is 9.4 px higher (photo 207.3, mapped model 216.7). At ~0.040 m/px (pediment half-width
    143 px for 5.56 m) that is ≈ 0.38 m.
  - Apex pedestal top: photo 205.1, mapped model 209.8, so ≈ 0.2 m higher.
  - The pedestal clears the corona apex by ~2 px (~0.08 m) in the photo and by 0.33 m in r01.
- **S09:** measured from the horizontal cornice, the photo apex is ~21 px (~0.5 m) higher than in the r01 V09
  render. The apparent rake is ~23.5° in the photo and 20.5° in the render.
- **LiDAR** (research `agad_lidar_merged.npz`):
  - The merged cloud is offset about +0.88 m in x and −0.73 m in y from the GIS frame. This comes from the
    roof-edge extents on opposite faces (scratch `lidar_offset.py`).
  - After removing the offset, per-side gable-plane fits to the pediment rake returns give:
    - west: apex 17.10–17.19 m, slope 22.9–23.0°
    - east: apex 16.85–16.96 m, slope 22.4–23.6°
    - rmse 0.05–0.11 m
  - Datum check: the main-ridge p98 is 21.22 m, against 21.28 in the dossier.
- **Chosen values:**
  - Corona apex 17.08 m with tan 0.445 (24.0°), so the rake tips still land at 14.61 m, under the 14.66 crown.
  - Tympanum apex 16.55 → 16.91 (same 0.17 m below the corona).
  - Gable-roof profile apex 16.67 → 17.03 (same 0.05 m below the corona).
  - 7 raking modillions per side, unchanged (photo count).
  - Wing blocks unchanged at 15.85.
- **Apex pedestal:** 1.35 → 1.50 m wide (S03 reads ~1.6 m, S09 ~1.8 m). Brick 16.70–17.13 with a stone cap
  17.13–17.22; it was 16.40–16.96 and 16.96–17.05.
- **Tympanum diamond:** the 0.5 m square centred at 15.6 becomes a flat lozenge 0.44 × 0.24 m centred at 15.98,
  about 1.1 m below the apex (S03 crop).
- All crops (scratch `ov/s03_ped_45x.png`, `v03_ped_45x.png`, `pair_s09.png`) are diagnostics, not renders.

**Research answer 3 (dossier commit b23778df)**
- **Window widths:** npair 1.60 → 1.72, single 1.28 → 1.38. Pair stays 2.75, with centre strip 0.36 and frames
  0.11.
- **Basement wide arches:** 2.20 → 2.42. Narrow arches stay 0.95.
  - The generic base-panel margin term goes from 1.14 to 0.92, so the gap panels between wide arches keep their
    r02 widths (about 1.75–1.93 m). Research said not to rescale BASE_BRICK_PANEL (1.94 × 1.06).
- **E03 hyphen:** windows −13.95 / −9.97 → −14.21 / −9.71; pilaster −11.96, width 0.95 → 1.00.
- **E07 hyphen:** windows 5.80 / 9.76 → 5.58 / 9.98; pilaster 7.78, width 0.95 → 1.00. The basement wide arches
  follow the windows.
- **E10:**
  - E1 9.57 → 9.70 and E3 −0.83 → −0.98.
  - Portal pilasters and base panels 6.95 / 1.80 → 7.00 / 1.73.
  - Explicit narrow basement arches at 8.91 and 10.74 (E1) and at −0.18 and −2.01 (E3). In those two bays they
    replace the u ± 0.89 pair rule; the other bays keep it.
  - **Modeler choice:** the E3/E4 pilaster moves −2.83 → −2.905, so it stays centred between E3 and E4 with 0.20 m
    clear to each window. Left at −2.83, E3 at −0.98 would have only 0.125 m clear. This is provisional; research
    request 4 asks what this pilaster is and where E4/E5 are.
- **AGAD3 storefront:**
  - Head 4.22 → 4.44; transom bars 2.18 / 2.88 / 3.55 → 2.13 / 2.90 / 3.67.
  - Jambs (0.33 m) now run to 4.44, and the wall cut to 4.46.
  - Lintel 4.22–4.59 → 4.44–4.83.
  - Keystone 0.50 m wide: body 4.25–4.84 → 4.47–5.10, cap 4.84–4.90 → 5.10–5.16.
- **E10 stair window:** sill 5.94 → 6.26; the crown stays at 11.65. The 2 × 7 lights stay: S07 visibly shows at
  least 5 tiers, not the dossier's "2 columns × 3 tiers". Research was told in request 4.
- **Cornice material:**
  - Was `AGAD_SP_Limestone_Cornice`: (0.50, 0.48, 0.43), roughness 0.72, about sRGB #BCB8AF.
  - Now `AGAD_SP_Cornice_Painted_Metal`: linear (0.356, 0.376, 0.407), roughness 0.42, metallic 0.20.
  - That is sRGB #A1A5AB, the middle of the dossier's painted galvanised sheet metal range #9C9FA6–#A6AAB0.
  - Cross-check: the sunlit cornice in S09 has median sRGB (167, 176, 185), the same blue-grey cast.
- **Matched cameras:** `agad_chain.py` reads research's `viewpoint_log.json` when the job runs. The r02 matched
  renders therefore use the b23778df refits (S03: f 30.65, RMSE 9.86 px; S07: f 53.87, RMSE 1.26 px). The chain
  code did not change.

**Checks (express lane)**
- **`probe_build_dryrun.py` on the main builder (21:55:58 EST):** ok.
  - 20 objects; bounds unchanged at [−34.4799, −25.8857, 0] .. [29.5767, 16.8839, 21.8]; footprint deviation
    1.47e-6 m.
  - Face counts against the 21:26 freeze: Base_Panels 288 → 270, i.e. three gap panels gone (the two E03 hyphen
    ends and E10 E3/E4, whose gaps are now under the 0.9 m minimum); shell 1045 → 1030; brick walls 1049 → 1048.
  - Cornice material renamed. No other object changed.
- **`agad_chain.py r02 AB --pin ... --dry` (21:57:03 EST):** `errors []`.
- **Freeze:** `_r02.py` was copied from the main builder in one command that also rewrote the pin. Both now hash
  to `20f3f168...`.
  - When I did this, the newest AGAD Blender logs were my two express jobs (21:55, 21:57), so the AB job had not
    started.
