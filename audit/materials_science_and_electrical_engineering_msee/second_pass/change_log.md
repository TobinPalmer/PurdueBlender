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

## r02 (2026-12-07)

- **SHA-256 `22ac12741fcc36b3bec9d7b59a52d4c3fcdd10c46a0b4c9c01fe52eead0c5322`**, 1,741,919 bytes. Exact copy: `cache/<id>/assets/r02_22ac12741fcc.blend`.
- Builder: the r02c script (SHA-256 `723990109d37...`, committed in 151034fd). Built headless from the r00 cache copy by `tools/msee_ensure_build.py` inside the same Blender job as the official set and the views; it stops the job if anything lies below z -0.021. Log: `r02/builder_log.json` (rev r02, warnings []). Fresh-open check: `r02/fresh_open_check.json` (same SHA, root present and identity, no objects without material, no external images or linked libraries).
- Counts (builder log): 33,651 faces, 723 objects (722 meshes), 62 materials, 698 furniture instances, 150 stair risers.
- World bounds (fresh-open check): X -38.27..38.271, Y -41.247..41.248, Z -0.02..19.68. z-min -0.02 is the 1F finish plate at grade (r01: -12.0, the sub-basement).
- Not reviewed: r03 replaced it before a review slot was free. Its official set and `r02/views/` are the "before" renders for r03.
- Official set: stock `scripts/second_pass/sp_render.py`. r01's `tools/sp_render_grade.py --ground-z 0` is no longer needed and is kept only as the r01 record.

### Below grade (brief 1.5)

- Removed the basement (-4.85) and sub-basement (-11.70): slabs, walls, ceilings, end-stair flights, the B012 lecture hall and the SB plant. Both levels are documented in `interior_layout.md`, section "Below grade (not modelled: sp_render ground constraint)".
- The 1F floor is a 20 mm plate on grade out to the wall faces. The stair stringers and the elevator shaft start at 1F, and the plinth stops at GRADE - 0.02. The builder logs `z_min` and the lowest objects, and warns if anything lies lower.

### 1st-floor plan (E1 BEP_MSEE_PLAN_1F, a photo of the posted 1F plan; positions scaled, dimensions are estimates)

- NE portal front: a fixed, slightly convex glazed wall with 8 facets, bronze base/transom/head rails and mullions at the joints. It stands 0.80 m beyond the wall face at its ends and 1.05 m at the centre, with terrazzo inside. No centre doors; this supersedes the r01 reading of pb315.
- Four glazed corner vestibules:
  - NE 1H07/1H06, behind the portal wing doors: inner door line Y' 14.1, glazing head 4.10, cream closure up to the 5.30 lobby ceiling.
  - SW 1H05/1H04, behind the arch side doors: inner door line Y' -13.6, head 3.79.
  - All four have brushed-metal frames, inner door pairs, pull handles and entrance mats.
- Stair 1S04 (marked DN only): well X'' -1.33..1.33, from Y' -4.11 to a semicircular NE end. Limestone guard 1.0 m high with a flat stainless rail; the finish follows ECE2019_BROWN. The stair runs below grade, so the well is closed at grade with a dark finish.
- Four round spine columns, 0.9 m diameter, at X'' +-3.71, Y' +5.37 (lobby) and -5.92 (atrium).
- Removed the atrium up-stair and its 2F landing (E1 shows no stair up). The 2F gallery has a limestone balustrade with a stainless rail along the whole corridor edge.

### Interior zones and finishes

- NE entrance lobby (X'' -7.42..7.42): terrazzo, 5.30 m ceiling with a bulkhead at the corridor, 1.0 m limestone wainscot, directory screen on the NW wall, lounge seating (estimate). On 2F above it: two windowless service rooms and an office, because pb315 shows no 2F windows in bays 8-11.
- Cafe moved to the SW side (X'' 7.42..14.84): glass front facing the atrium alcove, wood floor and cladding, counter and back bar, pendants and tables. A conference room sits behind it on the window side. The layout is an estimate.
- Max W. Brown atrium SE wall (ECE2019_BROWN): a one-storey light blue-grey feature wall to 3.30 m under a beige stone band (3.30-3.75 m). Larger, deeper brushed-metal lettering, centred at Y' -10.0. The cafe alcove opens at the wall's NE end.
- Rice Design Studio (ECE2019_RICE):
  - charcoal dado with a plum band from 2.65 m;
  - title-case brushed-metal lettering centred at X'' 22.26, facing the table rows, with a wood double door to its left;
  - 24 two-seat tables in rows, light-grey chairs and maroon tablet-arm chairs;
  - 54 square downlights instead of troffers (replaced in r02c by the beam ceiling, see "r02c additions" below).
- Corridors (ECN_HALL): glossy VCT and fixtures about every 1.86 m. White door frames with honey-wood leaves and narrow vision lites; about half the doors are closed. Framed posters. Troffer emission raised from 1.2 to 2.0; it is dimmed for rays that have crossed a glazing pane, so nothing blows out in exterior views.

### Exterior

- NE entrance portal (EARCHIVES_PB315 1987 design elevation, scaled; LiDAR): a projecting, raised centre bay between lower wings with door pairs. The NE 2F windows are omitted in bays 8-11, and the portal replaces the plinth across its width.
- Materials:
  - brick: a less saturated red-brown; roof tile: a muted terracotta (both sampled from M01/DD19);
  - fanlight bars painted white (M01/M04);
  - glazing: tinted transmission mixed with a near-mirror, reflection 0.16-0.85 depending on angle.
- Roof equipment (LiDAR plus the Esri z20 orthophoto; heights are estimates), 23 units in total:
  - PH3 as a domed round tank on a curb;
  - a fan unit with an exhaust stack in place of the solid block;
  - smaller units and exhaust stacks.
- PH1 is left at its LiDAR extent. My reading, not checked by a reviewer: the shorter extent cited in the r01 review matches the penthouse's shadow in the orthophoto, not the LiDAR returns.

### Evidence used (new or newly applied in r02)

E1 BEP_MSEE_PLAN_1F (cache only; handed to the research lead for indexing), EARCHIVES_PB315, EARCHIVES_PB1137, LIDAR_NE_PORTAL, ESRI_Z18_Z20, M01/DD19/M04 colour samples, ECE2019_BROWN, ECE2019_RICE, ECN_HALL. REGISTRAR_B012 now supports documentation only, because that level is not modelled.

### Before/after proof

No r02 pairs were made (r02 was not reviewed). The r03 section lists r02 -> r03 pairs for the r03 changes.

### Remaining uncertainties

- The NE face and both end walls are now covered by the research lead's RA1/RA2 photo sets (WANG2013 elevated views from Wang Hall, BEP_PHYS_EAST, the NW/SE end sheet), which answer the r01 reference_coverage failure. Still estimates there: bow depth, alcove depth, bridge-door heads.
- Cafe and Brown wall position: E1 shows an egress stair (DN/UP) at X'' +7.4..+9, Y' -2.7..+1.3 and possible restrooms near the SW face. The model has neither; the cafe stays an estimate.
- Not modelled: E1's NW lobby door pair (Y' 5.9-8.0), its column at X'' +7.7, Y' +5.4, and the thin outer arc (r about 2.04 m) around the stair end.
- The SW centre door between the arch side doors is kept from M01.
- Still unresolved: whether GIS entries MSEE5/MSEE6 are bridge connections or 1F doors, and whether the NE grade is about 0.7 m lower than the SW terrace.

### Additions after research answers RA1-RA3 (research commit 0fd6271a; installed 22:30Z)

"RA" items are the research lead's photo readings (pixel rulers on the cited photos); "estimate" marks my own readings.

- NE portal (RA1: WANG2013 IMG_1762/1763, BEP_PHYS_EAST): all masonry is brick (centre piers, wing jambs, outer piers, the walls over the doors and the glazing); stone only in the copings, wings 4.47-4.80 m and centre 6.10-6.42 m. Centre bow 4.50 m wide (6.55 m over the piers), glass head 4.47 m, 4 facets (3 mullions) on a 0.20 m stone kerb, bronze transom 3.19-3.29 m. Wing door pairs: 2.20 m leaves under a 3.40 m head. Bow depth 0.80 m at the ends and 1.05 m at the centre is an estimate. NE reveals are brick (no stone reveal).
- NE 1F wings (RA1): singles at bays 1, 6, 13, 18 and pairs at 2/3, 4/5, 14/15, 16/17; bays 7 and 12 are blank piers.
- End walls (RA2, sheet_NW_and_SE_ends_bridges_2013_2026): an 8-bay grid (3.71 m) with 3F windows in all 8 bays and 2F windows in every bay except the bridge bay. Bridge portals are unchanged (NW Y' 4.2-7.6, SE 8.4-11.6). Under each bridge there is a 1F glazed door pair (NW bay 3, SE bay 2; 2.95 m head and 0.30 m setback are estimates). Each end has a recessed central entrance alcove 2.10 m wide and 3.05 m high (the 1.20 m depth is an estimate), with brick side and back walls, a stone soffit, a terrazzo floor and a glazed door pair. Its "wide trapezoidal eared lintel" (RA2) is simplified to the standard eared lintel band. The other bays get 1F single windows.
- The 1F corridors now end at the alcove back walls (X'' +-36.10).
- Penthouses (RA1): crimson ribbed metal siding (ribs 0.05 x 0.035 m at 0.30 m) with red copings and white tops, replacing the louvre bands; the exhaust stacks are white/silver.
- Atrium (RA3, ECE_HISTORY_309): three interlocking luminous ring-band chandeliers (radii 1.7-2.2 m, 0.40 m bands, tilts 15-23 deg) on steel cables in front of the SW arch window, z 6.1-8.3 m. Position, size and tilt are estimates from one photo. PB2751 (2005) predates them.
- New matched views: m_WANG_NE (IMG_1763) and m_WANG_NW (IMG_1748), with cameras fitted to hand-read window centres (cache `r02/work/fit_cam.py`; rms 2.5 px over 35 equations and 0.5 px over 20; both fits put the camera at about X'' -49..-55, Y' 88-92, consistent with one building at heights 5.9 m and 21.9 m), and m_PB2751 (viewpoint estimate).
- Pre-build check: a mock run of the builder outside Blender (cache `r02/work/mock_build.py`: bpy/bmesh mocked, geometry recorded) completes every build step with no undefined materials and z_min -0.02. This is not proof that the Blender build works; the build log and fresh-open check are.
- Deferred to r03 (RESEARCH REQUEST 6): the 1F layout SE of the atrium. RA3 shows an enclosed E1 UP/DN stair at X'' 7.4-9, Y' -4.8..+1.5 with the "Max W. Brown Atrium" letters on its NW face, Starbucks on the NE side facing an open NE passage, and a column at (7.7, 5.4). The model keeps the cafe alcove and the lettering on the SE feature wall at Y' -10.0.

### r02c additions (Rice studio fit-out; installed 22:45Z, before the r02 build started)

Source: ECE_HISTORY_309 photo ECE309_TL (cache only; types and arrangement read from the photo, all positions and sizes are my estimates).

- Ceiling: 14 black beams (0.22 x 0.16 m) radiating from 3 hubs, each with an emissive linear LED strip on its underside; 10 white conical pendants on cords, kept clear of the lettering wall so they do not hide the letters in i_rice / i_rice_band; 18 round perimeter downlights. These replace the 54 square downlights.
- A square white column (0.76 x 0.76 m) at X'' 18.55, Y' -9.6 (estimate), outside the i_rice_band frame. The table pair that stood there was removed (furniture instances 701 -> 698).
- 3 rolling whiteboards along the SW window side and 2 black wall displays on the NW wall (estimates).
- Atrium ring-chandelier emission 4.0 -> 2.5 to avoid blow-out from the large lit area (no render yet).
- Pre-build mock run (cache `r02/work/mock_r02c_rice.json`): every step completes, 33,651 faces, z_min -0.02, no undefined materials; opening counts unchanged from r02b. Not proof of the Blender build (see the note above).
- msee_views.py cameras unchanged, so i_rice / i_rice_band stay directly comparable with r01.

## r03 (2026-12-08)

- **SHA-256 `647e434bb1de4d32979ff3855f3205c49acc62e0d0743999ec196cd712f92a05`**, 1,794,296 bytes (the builder log's `out_sha256` matches the file). Built 01:31Z from the r00 cache copy by `tools/msee_ensure_build.py`, in the same Blender job as the stock sp_render official set and the msee_views views. Exact copy: `cache/<id>/assets/r03_647e434bb1de.blend` (made after the job).
- Counts (builder log): 36,422 faces, 690 objects (689 meshes), 68 materials, 665 furniture instances, 238 stair risers (88 of them in the core stair), z_min -0.02, warnings []. Bounds (`r03/inspection.json`) unchanged from r02: X -38.270..38.271, Y -41.247..41.248, Z -0.02..19.68.
- Fresh-open check (`r03/fresh_open_check.json`, run 01:38Z on this SHA): scene, collection and AssetRoot present, root at identity, no linked libraries, no external images, no objects without material; footprint digest `df592292...` (16 vertices), the same as r02.
- Builder: SHA-256 `517c85f9d168d2f85fe8d446557422d855396a59816cb35f0ad37cb032366ffc` (installed 00:59:40Z), made from r02c by the cache patch scripts `r03/work/patch_a.py` and `patch_b.py`. The builder log carries `r03` (sources, changes, deviations).
- Sources: research answers RA4-RA7 (research commit 513de6a3: Brown wall, core stair, elevator recess, Starbucks photos, RQ6/RQ7 measurement sheet) and RA8 a-e (c8130e34: 2F/3F corridor jog, upper elevator lobby, 3F side corridor, 2F side galleries). Positions, sizes and finishes of the additions below are estimates unless a measurement is cited.
- Pre-build mock run (cache `r03/work/mock_r03.json`; not proof of the Blender build): every step completes, 36,422 faces, z_min -0.02, no undefined materials, warnings [].

### Atrium and core (1F-3F, X'' -7.42..14.84)

- Max W. Brown atrium is two storeys (RA8 e): 1F floor X'' -7.42..7.42 out to the SW wall; 2F side galleries at |X''| 4.20..7.42 run to the SW wall with glass balustrades, bronze posts and cap rails (post spacing an estimate); the well (|X''| < 4.20) is ceiled on the 2F ceiling line (9.31). The spine columns rise to the well ceiling. The r02 SE feature wall and cafe alcove are removed.
- Brown-wall core stair (RA4-RA7): an enclosed stair at X'' 7.295..11.50, clear Y' -2.63..1.17, 1F to roof, two switchbacks per storey with a landing between (88 risers in the mock run). Its NW face (X'' 7.22) carries the raised "Max W. Brown Atrium" letters, scaled to the 4.29 m run measured on the RQ6/RQ7 sheet. Wall, base and band heights on this face are open (RESEARCH REQUEST 9).
- Elevator core SW of the stair (RA4/RA5): recess X'' 7.42..8.04, Y' -8.24..-6.11 off the atrium with a soffit at 3.90 and a double door (1.4 m, at Y' -7.53) to the 1F elevator lobby; restrooms and a janitor closet beside it. Cars at X'' 10.45 and 12.95 (passenger + freight; positions estimates).
- 1F NE passage (RA6) Y' 1.36..8.11 between the core and the Starbucks, with linear LED ceiling lights and a round column; the Starbucks (RA6/RA7) behind a black-framed glass front: 6 tables, 9 pendants, 3 menu boards, dark open ceiling.
- 2F/3F (RA8 a-c): the corridor jogs round the stair (X'' 5.525..13.275 to Y' 3.935); upper elevator lobby (SW wall at Y' 8.175, estimate); 3F side corridor to the upper lobby with a small office; 2F windowless rack room NE of the jog (BEP 2F note; rows, sizes and the CRAC unit are estimates).
- Corridor walls are shortened or skipped round the core; closed door leaves follow the BEP 1F plan E1 (estimate).
- Chandelier rings (RA3) are smaller and hung lower to fit the two-storey well.

### Rice studio

- A plum soffit band carries the perimeter downlights; the radial beams stop at the soffit and short of the hubs (ECE2019_RICE; estimates).

### Exterior

- End-wall alcoves (RA2 span + RA4-RA7): 2.80 m wide, 1.35 m deep, 3.05 m head (r02: 2.10 x 1.20 estimate), with a 1.83 m bronze door pair, side-lights and a transom at the back and a lantern on the SW pier.
- SE/NW bridge doors: 1.83 m bronze pair, leaf head 2.20, transom to 3.05, with lanterns on both jambs.

### Deviations from the research answers (estimates)

- Corridor jog SE end at X'' 13.275, not RA8 a's 12.2 (keeps a 1.6 m return).
- Bridge-door setback 0.34 m, not 0.6-0.9 m (capped by the wall depth).
- 2F NW gallery door at Y' -4.6 (a shelf blocks -3.1).

### Before/after proof

Pairs in `r03/comparisons/` (made 2026-12-08 02:50Z with cache `r04/work/ba_pair.py`). In each pair, r02 (SHA 22ac1274) is on the left and r03 (SHA 647e434b) on the right, and both renders use the same camera:
- `before_after_i_brown.jpg` and `before_after_i_cafe.jpg`: the msee_views cameras for these views have not changed since commit 49da2e46 (checked with git log of `tools/msee_views.py`). The pairs show:
  - the r02 feature wall and cafe alcove replaced by the core stair's NW face with the lettering;
  - the elevator recess with its double door and soffit downlights;
  - a defect that is new in r03: dark vertical stripes on the blue-grey face where the core cross walls meet it (coplanar end faces). r04 patch C targets this; r03 -> r04 pairs will check it.
- `before_after_eye_north_endwall.jpg`: a crop of the stock official eye_north view (same camera, bounds unchanged). It shows the new lanterns at the end-wall alcove and bridge-door openings. The 2.80 m alcove size cannot be read at this scale.
- No before/after pair exists for the following, so they are unverified: the 2F side galleries, core stair interior, NE passage and Starbucks, 2F/3F jog, upper lobby, rack room, chandelier rings, Rice soffit band and bridge-door details.
  - Why: the r03 view job was killed by the 02:15Z restart, and the m_ECE2019_BROWN camera was refit between r02 and r03.
  - r03 single views of the passage, recess and Starbucks are in `r03/views/`, with no r02 counterparts.

### Remaining uncertainties

- Brown wall heights (RESEARCH REQUEST 9): my camera fit of ECE2019_BROWN suggests about 4.6-4.8 m to the band top; the model has a 3.25-3.60 band under the 3.60 1F ceiling. This is an estimate, not applied in r03.

## r04 (2026-12-08)

- **SHA-256 `9f76c4bb66c841eea27c05ace21b4b9a52688695eb3fdc552e37243514e5a8f0`**, real `.blend` built cleanly in Windows Blender 5.3.0 from `modular/buildings/build_materials_science_and_electrical_engineering_msee_second_pass.py`. Log: `r04/builder_log.json` (`warnings: []`).
- **Fresh-open check (`r04/fresh_open_check.json`):** PASS on exact SHA `9f76c4bb66c841eea27c05ace21b4b9a52688695eb3fdc552e37243514e5a8f0` in Blender 5.3.0: `scene_present: true`, `collection_present: true` (`Asset_materials_science_and_electrical_engineering_msee`), `root_present: true`, `root_is_identity: true`, `object_count: 691` (`mesh_count: 690`), `linked_libraries: []`, `external_images: []`, `objects_without_material: []`, `world_bounds: [[-38.27, 38.271], [-41.247, 41.248], [-0.02, 19.68]]`, `footprint_vertex_digest: df5922923cb86c5f328ef565b25fced907d633400b1d8d579fb8d4ba197d92a5` (zero footprint regression).
- **Counts (`r04/builder_log.json`):** 37,722 faces, 691 objects (690 meshes + `AssetRoot`), 72 procedural materials, 665 furniture instances across 14 library meshes, 238 stair risers (88 core stair risers), 5 smooth round spine columns, `z_min = -0.02`.
- **Full verification render set (`r04/`):**
  - All 13 official views (`scripts/second_pass/sp_render.py`, 1100 px, 24 samples): `north`, `south`, `east`, `west`, `northeast`, `northwest`, `southeast`, `southwest`, `roof`, `eye_south`, `eye_north`, `eye_east`, `eye_west`, plus `inspection.json`, `render_settings.json`, `contact_sheet.jpg`.
  - All 46 extra views (`tools/msee_views.py`, 1000 px, 16/24 samples) in `r04/views/` with group contact sheets (`contact_matched`, `contact_elevations`, `contact_closeups`, `contact_cutaways`, `contact_plans`, `contact_interiors_1/2`): matched views (`m_M01`, `m_M04`, `m_M05`, `m_DD19`, `m_WANG_NE`, `m_WANG_NW`, `m_PB1137`, `m_PB2751`, `m_ECE2019_BROWN`), ortho elevations (`e_SW`, `e_NE`, `e_SE`, `e_NW`), exterior & glazing close-ups (`x_arch_detail`, `x_sw_upper_glazing`, `x_sw_gf_glazing`, `x_eave_corner_w`, `x_portal_se`, `x_portal_nw`, `x_se_alcove`, `x_nw_alcove`, `x_ne_entrance`, `x_ne_portal_glazing`, `x_roof_oblique`), 6 cutaways (`c_long_sw`, `c_long_mid`, `c_cross_atrium`, `c_cross_rice`, `c_stair_se`, `c_core_stair`), 3 floor plans (`p_1F`, `p_2F`, `p_3F`), and 20 interior views (Brown Atrium, Rice Design Studio, 2F side galleries, ring chandeliers, Starbucks `@MSEE`, elevator recess, 1F NE passage, 1F/2F/3F corridors, 2F upper elevator lobby, 2F rack room, 3F corridor jog, NE/SW vestibules, stair `1S04`).
  - Comparison sheets in `r04/comparisons/`: `M01_vs_m_M01.jpg`, `DD19_vs_m_DD19.jpg`, `ESRI_z20_vs_roof.jpg`, 7 official `r03 -> r04` exterior before/after sheets, and 5 `r03 -> r04` interior before/after sheets (`i_brown_r03`, `m_ECE2019_BROWN`, `i_starbucks`, `i_passage`, `i_recess`).

### Interior fixes (resolving all `review_r03` interior findings & RA9/RQ10)

- **Eliminated Brown wall dark vertical stripes (patch C):** recessed all three core cross-walls (`Y' = 1.265`, `-2.765`, `-6.02`) to start at `X'' = BW_X + TH = 7.37 m` behind the blue-grey Brown wall (`X'' = 7.22 m`), and made the 1F `Y' = -6.02` recess return seamlessly `paint_bluegrey` (`7.37..8.115`) transitioning to `paint_cream` inside the elevator lobby (`8.115..14.765`).
- **RA9/RQ10 calibrated Brown Atrium heights:** raised Brown wall limestone wainscot to `0.00..1.00 m` (with beveled cap `0.89..1.00 m`), blue-grey field to `1.00..4.85 m`, upper limestone frieze band to `4.85..5.295 m` (with lower lip `4.85..4.96 m`), brushed-metal `"Max W. Brown Atrium"` baseline to `z = 3.78 m` (`4.29 m` width, centred `Y' = -2.98 m`), and spine / crossing / under-gallery soffit to `5.30 m` (stepping cleanly via closed vertical bulkhead to `3.79 m` SW of `Y' = -10.2` over vestibules `1H05`/`1H04`).
- **Eliminated all black ceiling bulkhead seams & Z-fighting:** extended the SE `5.30 m` soffit continuously across the elevator recess to `X'' = 8.12 m` (closing the `7.345..7.42` gap), applied `skip=('-z',)` to all 2F gallery and corridor-edge fascias so no bottom face is coplanar with a soffit, stopped 2F side copings cleanly at `Y' = -1.28`, and made the 1F elevator-recess terrazzo continuous through the double doorway.
- **Smooth-shaded round spine columns (`MSEE2_columns`, `seg=48`, welded seams, `shade_smooth()`):** eliminated all polygon faceting on all 5 round columns; painted the two atrium spine columns `(+-3.71, -5.92)` dark charcoal (`paint_charcoal` + base collar) per RQ10 native photo check.
- **Stair `1S04` guard & round stainless tube rail (RA9/RQ10):** shifted the limestone guard inward to `|X''| = 1.11..1.33 m` (inside the `+-1.33 m` outer well line, `n=24` arc) and replaced the flat bar with a continuous smooth round stainless tube rail (`r = 0.024 m`, `z = 1.075 m`) on round stanchion posts.
- **1F NE passage (`4.85 m` 2x2 lay-in ceiling & SE wall articulation):** raised NE passage ceiling to `4.85 m` (`ceiling_2x2` + 5 parallel linear LEDs) with closed bulkheads to the `5.30 m` lobby and `3.60 m` SE corridor; added `1.00 m` limestone wainscot, architectural belt, and 3 framed Purdue ECE display/directory panels on the SE passage end wall (`X'' = 14.765`), plus matching wainscot on the core stair NE face. Split the NW lobby `1.00 m` limestone wainscot cleanly around the E1 NW lobby door pair (`Y' = 5.90..8.00`).
- **Clear interior glass & brighter Starbucks / elevator recess lighting:** added clear `glass_interior` (`tint=0.86, refl=0.04..0.22`) for Starbucks storefront (with slimmer mullions), vestibules, and 2F atrium glass balustrades; added 9 warm downlights + brighter `pendant_bright`/`led_warm` lighting inside Starbucks, 2 recessed downlights in the elevator recess, and 6 recessed downlights inside the 1F elevator lobby.

### Exterior fixes (resolving all `review_r03` exterior findings)

- **Rich variegated Purdue materials:** upgraded `mat_brick` to 3-tone variegated Purdue russet-red brick (`M01`/`DD19` calibrated) with softer mortar anti-aliasing (`Mortar Smooth = 0.28`) and macro weathering (eliminating distant flat banding); deepened `mat_tile` & `tile_cap` to weathered muted brown-terracotta (`DD19`/`Esri z20`); added multi-scale variegated warm Indiana limestone (`mat_stone`) for bands, lintels, plinth, and interior cladding.
- **Refined 1F lintels, RA2 trapezoidal alcove lintel, 0.70 m bridge-door recess, and daylight sconces:** slimmed 1F eared lintels to `3.08..3.58 m` (`0.50 m` tall, matching `M01`); built the wide trapezoidal eared stone jack-arch lintel (RA2) over both end-wall central alcoves; built genuine `0.70 m` deep brick recesses behind both end-wall bridge doors (shifted SE 1F end-suite partition to `Y' = 11.2` so interior walls stay completely clear); refined bronze sconce housings and replaced glowing `led_warm` with subtle frosted `lantern_glass` (`emit = 0.15`).
- **Roof penthouses & NW-deck equipment:** verified PH B (`X'' 6.0..15.5, Y' -3.0..6.5`) and trimmed PH A NE edge to `Y' 0.5..7.0` (`rooftop_objects.json` & Esri z20 walkway clearance); upgraded mechanical unit tops from black `spandrel` to light-grey/white metal matching `esri_aerial_msee_z20.jpg`, added NW-deck insulated horizontal duct/pipe runs and SE roof hatch, and proved alignment in `r04/comparisons/ESRI_z20_vs_roof.jpg`.

## r05 (2026-12-08)

- **SHA-256 `d37ef6b8003d8376454c68131eb2bf3266daf988bae9e5cd0113fe1c7459b2e0`**, real `.blend` built cleanly in Windows Blender 5.3.0 from `modular/buildings/build_materials_science_and_electrical_engineering_msee_second_pass.py`. Log: `r05/builder_log.json` (`warnings: []`).
- **Fresh-open check (`r05/fresh_open_check.json`):** PASS on exact SHA `d37ef6b8003d8376454c68131eb2bf3266daf988bae9e5cd0113fe1c7459b2e0` in Blender 5.3.0: `scene_present: true`, `collection_present: true` (`Asset_materials_science_and_electrical_engineering_msee`), `root_present: true`, `root_is_identity: true`, `object_count: 691` (`mesh_count: 690`), `linked_libraries: []`, `external_images: []`, `objects_without_material: []`, `world_bounds: [[-38.27, 38.271], [-41.247, 41.248], [-0.02, 19.68]]`, `footprint_vertex_digest: df5922923cb86c5f328ef565b25fced907d633400b1d8d579fb8d4ba197d92a5` (zero footprint regression).
- **Counts (`r05/builder_log.json`):** 41,670 faces, 691 objects (690 meshes + `AssetRoot`), 83 procedural materials, 665 furniture instances across 14 library meshes, 238 stair risers (88 core stair risers), 5 smooth round spine columns, `z_min = -0.02`.
- **Full verification render set (`r05/`):** all 13 official views (`r05/*.png`, 1100 px, 24 samples), all 46 extra views (`r05/views/*.jpg`, 1000 px, 16/24 samples) + group contact sheets, and complete `r05/comparisons/` sheets (`M01_vs_m_M01.jpg`, scale-aligned `DD19_vs_m_DD19.jpg`, `ESRI_z20_vs_roof.jpg`, plus `r04 -> r05` exterior & interior before/after proof sheets).

### Exterior refinements (resolving all actionable `review_r04` exterior findings)

- **SW grand arch central bay (`arch_center`):** replaced the exterior center double door (`arch_door: 1`) with fixed 2-pane storefront glazing matching the flanking central bays per `BEP_MSEE_PLAN_1F` & `EARCHIVES_PB2751` (Rank 7 — doors only in flanking bays 8 & 11).
- **Eliminated bright sky-blue hollows in full-elevation door glazing (`e_SW`, `e_NE`):** tuned exterior `glass_door` (`tint=0.35, refl=0.18..0.82`) to realistic dark bronze-tinted architectural glazing and introduced `glass_vestibule` (`tint=0.58`) for the 4 interior corner vestibules (`1H04`–`1H07`).
- **Richer elevation-distance masonry & stone:** boosted warm Purdue russet-red brick macro variegation (`mat_brick`: warmer sienna/russet tones + medium/macro weathering) and upgraded `mat_stone` to variegated cut Indiana limestone ashlar blocks (subtle block-to-block variation visible on stringcourses, lintels, and wainscot).
- **Fine NW rooftop detail & `DD19` overlay alignment:** added 9 minor NW/central rooftop mushroom exhaust vents and an extra duct leg matching `esri_aerial_msee_z20.jpg`, and calibrated `m_DD19` (`lens=26.2 mm`) so `DD19_vs_m_DD19.jpg`'s 50/50 overlay aligns cleanly in scale.

### Interior refinements (resolving all actionable `review_r04` interior findings)

- **Rice Design Studio (`i_rice`, `i_rice_band`):** brightened `paint_plum` to vibrant raspberry-plum, enlarged & brightened brushed-aluminum `"Bill and Shirley Rice Design Studio"` lettering (`letter_metal`, `size=0.54`, `depth=0.026`), boosted radial LEDs (`led_rice`, `sw=0.08`), cone pendants & 18 perimeter downlights (`pendant_rice`), added 8 acoustic-tile field downlights + 4 lettering wall-wash cans, and replaced the clipped white side screen with non-clipping `screen_rice`.
- **2F ECN Server Rack Room (`MSEE 214`, `i_rack_2F`):** rebuilt from solid black slabs into 24 individual 42U ventilated server cabinets (perforated `rack_mesh` doors, brushed `steel` vertical frames, metallic server chassis faceplates, green/blue status LEDs, overhead galvanized cable ladder trays, detailed louvered Liebert CRAC unit with control panel, and bright cold-aisle linear LEDs).
- **Max W. Brown Atrium (`m_ECE2019_BROWN`, `i_atrium_arch`, `i_brown_r03`, `i_recess`):** lifted `paint_bluegrey` lighter/cooler, upgraded `"Max W. Brown Atrium"` lettering to high-contrast `letter_metal` lit by 3 dedicated Brown wall-wash ceiling cans, refined the 3 ring chandeliers to slimmer `0.10 m` sculpted opal-acrylic rings (`mat_ring_opal`, bronze top channel), aligned the gallery soffit transition cleanly to the SW vestibule front line (`SOFFIT_Y = -13.6`, eliminating chunky hanging soffit step boxes), and cleanly butt-jointed the 1F elevator recess terrazzo at `X'' = 7.345` (eliminating the hairline dark threshold).
- **Corridors, NW Lobby & Starbucks (`i_corridor_2F`, `i_corridor_3F`, `i_core_2F`, `i_jog_3F`, `i_starbucks`):** upgraded E1's NW lobby opening (`X'' = -7.42, Y' = 6.95`) to a true single-frame `1.85 m` closed double-door pair with twin vision lites and paired steel pulls; slimmed corridor poster frames to flush `10 mm` bronze trim and warmed `poster_c`; added illuminated elevator floor indicators, center door seams, glowing call buttons, framed floor directories, and bright downlights in 2F/3F upper elevator lobbies & corridor jogs; enriched Starbucks with dark chalkboard menus (`sbux_menu`), espresso machine, pastry shelves, wood wall slat ribs, and signature green counter accent.
