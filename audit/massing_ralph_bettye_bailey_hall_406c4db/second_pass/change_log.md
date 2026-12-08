# Ralph & Bettye Bailey Hall (BALY): second-pass change log

Building id `massing_ralph_bettye_bailey_hall_406c4db`, rank 44, mode exterior-only (brief 1.6), split research mode (brief 1.7).

## baseline (2026-12-07)

- Asset `modular/buildings/massing_ralph_bettye_bailey_hall_406c4db.blend`, SHA-256 `99e0f25c9028151179f7c28a98f2b358ad65b64c4f4bdbbc81f8658816f23b76`, 247,714 bytes (verified with Python hashlib).
- Exact copy kept at `cache/massing_ralph_bettye_bailey_hall_406c4db/assets/baseline_99e0f25c9028.blend` (same SHA).
- Baseline checks (inspection dump, fresh-open check, cutaways at z 1.2 / 5.5 and the 13-view `sp_render` set) are run by `tools/driver.py` from `baseline_next30/driver_spec.json` in one Blender session. Every step opens the byte-identical **cache copy**, not the official path, so a later r01 save cannot leak into the baseline outputs. Results go to `baseline_next30/` and `interior_status/`. Status: queued (main run_blender queue).
- First-pass content (from its builder `audit/ralph_bettye_bailey_hall/build_bailey_hall_detail.py`, read-only): one mesh "Ralph & Bettye Bailey Hall"; red-brick material with external image textures (must not survive: portability); a flat schematic first-floor plate (Bailey_Schematic_* materials); a 10.18 m "tower" reaching x = -15.21 that the research dossier does not support (the west entrance is a recessed bay with a canopy, not a tower).
- Tools written (all under `audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/tools/`): `inspect_asset.py` (JSON dump of collections, objects, materials, bounds), `cutaways.py` (cheap Cycles cutaways per axis and plan cuts, never saves), `driver.py` (runs several scripts in one Blender session from a JSON spec; fails closed on the first error).

## r01 (built 2026-12-07 19:30Z; iteration renders only, superseded by r02 before review)

Builder: `modular/buildings/build_massing_ralph_bettye_bailey_hall_406c4db_second_pass_r01.py` with parts `modular/buildings/second_pass/build_massing_ralph_bettye_bailey_hall_406c4db_second_pass_{geom,part2,part3}_r01.py` (frozen byte copies of the working builder files). Base asset: the first-pass file, SHA `99e0f25c9028...` (baseline above).

Result (job 1, main queue): official asset SHA-256 `852e1b35d5f06007260f0d6e5bf91577e7bb52d674055ed7e697440f027e9452`, 447,222 bytes, 37 objects (36 meshes + AssetRoot), world bounds x -14.95..14.89, y -21.30..19.245, z 0..10.64. Fresh-open check clean (`r01/fresh_open_r01.json`: root at identity, no libraries, no external images, no objects without material); `r01/inspect_r01.json`. Byte copy `cache/<id>/assets/r01_852e1b35d5f0.blend`. Iteration renders `r01/iter/` (700 px, 8 samples) and matched views `r01/matched/P1, P2, P4, P5, P7`; the 22:10Z server restart cancelled job 1 after 5 of the 11 matched views, and the official 13-view set (job 2) never ran. r01 was never reviewed.

r01 findings from the matched views that drive r02 (modeller checks, not review scores):
- `r01/matched/P4.png` vs photo P4 (native-resolution crop): the north curtain wall has one more transom than r01, level with the watertable cap at about 1.25 (r01 had ANSWER 2's rows only). Sent as RESEARCH REQUEST 4.
- `r01/matched/P1.png`, `P2.png` vs photos P1, P2: the red brick reads pinker and greyer than the photos and the buff slightly bluer. Rough chromaticity from hand-picked sample boxes: render ~(0.38, 0.31, 0.31) against photos (0.47, 0.30, 0.23) and (0.40, 0.32, 0.29). These numbers are rough; r02 is re-measured.
- West site works: r01 had a generic 5-riser stair (0.506 treads), a 0.62 landing and three rails; RESEARCH ANSWER 3 (commit cb7a1581, source D3) gives the real layout (4 treads of 0.362, plaza, bench alcove, two-run ADA ramp, planter curbs and beds, rails).
- Roof: r01 had flat membranes; ANSWER 3 gives the tapered drainage (perimeter 10.19, ridge 10.22, drains 10.03 on MAIN; 7.58 / 7.40 on the high bay).
- Lettering uses Blender's built-in font, narrower and lighter than the photographed bold sans; not changed in r02.
  - Correction (23:35Z): a pixel measurement does not support "lighter". Script `tools/stem_measure.py`; threshold 0.30 grey. Photo P7, at full resolution: the two L stems in HALL are 39.5-40 px wide and 219-220 px tall, a ratio of 0.18. Render `r01/matched/P7.png`: the L, I and H stems of the N-panel BAILEY HALL are 12-15 px wide and 71-74 px tall, a ratio of about 0.18. The stroke weight therefore matches. Only the glyph shapes differ (a different typeface), and the letter boxes come from the dossier. No lettering change is planned.

Planned changes from the baseline (as written before the r01 build):
- Replace the first-pass single mesh (generic shell, unsupported west "tower" to x = -15.21, external brick images) with a second-pass exterior on the GIS FID 411 footprint; create an identity `AssetRoot` that parents every object; keep collection, scene and local origin.
- Keep the first-pass first-floor schematic room zones (faces with `Bailey_Schematic_*` materials inside the ring) as `BALY_Interior_FirstFloorSchematic` with the old custom properties; the old shell faces go. The four missing external images go with the old materials.
- Masses from LiDAR (dossier 2.3): MAIN 2-storey C (roof 10.17, red parapet 10.48, cast-stone coping 10.64), LR1 1-storey (7.53 / 7.84 / 8.00), SE well deck 5.45 with screen walls to 8.00 and two RTUs to 8.33.
- Trim (dossier 3): buff watertable 0-1.15 + cast-stone cap to 1.25; twin cast-stone friezes 9.15-9.36 / 9.56-9.77; buff bays e16 and e21 with buff coping 10.03-10.20; soldier lintels 0.20 and cast-stone sills on punched windows; recessed clear-anodised frames, dark grey-green glazing.
- Openings: N lounge, W lounge, W long wing and SW wing schedules from RESEARCH ANSWER 2 (homography-rectified); N curtain wall 9 columns x 7 rows, z 0.62-8.01, on a cast-stone curb; W storefront (2 glass leaves) on the 0.62 landing; S vestibule glass doors and overhead door in the two S recesses; E e4 windows and two flush metal doors from the P3 plan.
- Details: N logo panel (0.18 cast-stone border, buff field, x 2.69-7.07, z 1.54-8.63); black pin-mounted letters "RALPH & BETTYE" / "BAILEY HALL" on the W entrance wall and the N logo field (Blender's built-in font, fitted to the measured letter boxes); black wedge + white note + white disk sculptures (N field, and a 0.947-scaled copy on the W entrance wall); W canopy (flat top 4.35, segmental soffit 3.80-4.02, 1.25 projection); S canopy (x -3.45..5.55, y to -21.30, 4.74-5.12) on two columns (buff pier + cast-stone cap + white steel post); W steps (5 risers of 0.124, 0.506 treads) + landing 0.62 + three handrails; concrete S apron, recess floors and E door stoops at +0.18.

Estimates (no direct evidence; reviewers should treat these as such):
- E (e4) and SE (e5) faces: no ground photo exists (viewpoint_log missing viewpoint). Window/door positions come from the P3 plan; window heights copy the W punched windows; door heads 2.33.
- S wall above the canopy (F2): no photo; modelled as blank brick. The two S door notches are recessed only below the canopy soffit 4.74 and the wall is flush above.
- 1-storey frieze heights 6.51-6.72 / 6.92-7.13 (+-0.14; dossier 4.4 also lists 6.65 / 7.06).
- S canopy pier colour (dossier "buff/red"): modelled buff with a cast-stone cap.
- Lettering font is not the building's; sculpture outlines are traced from one rectified photo (P7) and copied to the W wall at 0.947 scale.
- S canopy, W steps/landing/handrails, E stoops and the S apron are attached site elements outside the FID 411 ring (they set the new x/y bounds).
- Grade: the model keeps z = 0 at the W sidewalk; the N/E/S grade (+0.15..0.18) is not modelled except as stoops/apron/recess floors.

## r02 (builder frozen 2026-12-07 23:14Z; never built: superseded by r03, then r04, before job A got a Blender slot)

Builder: `modular/buildings/build_massing_ralph_bettye_bailey_hall_406c4db_second_pass_r02.py` with parts `modular/buildings/second_pass/build_massing_ralph_bettye_bailey_hall_406c4db_second_pass_{geom,part2,part3,part4}_r02.py` (byte copies of the working files; their SHA-256 values are checked by the guard step of `jobs/jobA_r01_official.json` before the build). Base asset: the r01 official file, SHA `852e1b35d5f06007260f0d6e5bf91577e7bb52d674055ed7e697440f027e9452` (also guarded). The rebuild is idempotent: `sp_kit.Asset` keeps only AssetRoot and `BALY_Interior_FirstFloorSchematic` (r02 `KEEP_REGEX`), and `carry_interior` keeps the interior carried by r01 unchanged instead of re-extracting it.

Changes from r01 and their evidence:
1. North curtain wall: one more transom at 1.25, level with the watertable cap. Rows now (1.25, 1.68, 3.47, 3.92, 6.03, 6.45, 7.56). Evidence: native-resolution crop of photo P4 compared with `r01/matched/P4.png`. RESEARCH REQUEST 4 asks the research lead to confirm; if the answer differs, r03 follows it.
   - RESEARCH ANSWER 4 (commit 8fa6e488, received 23:30Z) confirms 9 columns x 8 rows. It used the P4 homography and the high-resolution P5. The frame and transom lines are 0.63, 1.24, 1.69, 3.46, 3.91, 6.03, 6.45, 7.56 and 8.01. The frozen r02 values (0.62, 1.25, 1.68, 3.47, 3.92, 6.03, 6.45, 7.56, 8.01) are within 1 cm, inside the dossier's +-0.03 m tolerance. No change is planned.
2. Colours (r01 -> r02): red brick (0.33, 0.105, 0.065) -> (0.37, 0.095, 0.050); its mortar (0.50, 0.49, 0.46) -> (0.47, 0.44, 0.38); buff (0.60, 0.48, 0.31) -> (0.62, 0.50, 0.29); buff mortar (0.62, 0.58, 0.50) -> (0.62, 0.58, 0.48). Evidence: the rough r01 chromaticity check above. Not yet verified: the r02 matched views get measured again against P1 and P2.
3. West site works (new part 4; RESEARCH ANSWER 3, commit cb7a1581, source D3 campus CAD + LiDAR, dossier README section 5.4):
   - outer planter curbs at x -15.80..-15.55: north run y 11.05..18.88 at 0.65; south run y -11.00..1.15 rising 0.46 -> 0.52 (0.46 keeps it above the 0.42 soil); NW return to the building corner; south return.
   - square planter box, y 2.55..4.70, with 0.22 walls.
   - 5-riser stair, x -15.80..-14.35, y 4.95..10.80: rise 0.124, 4 treads of 0.362, between cheek walls.
   - entrance plaza at 0.62 up to the wall, the e16 recess floor, and the paved bench alcove (y 10.80..12.60).
   - 180-degree two-run ADA ramp: run 1 rises 0.01 -> 0.28 from y 1.15 to -2.30; U-turn landing at 0.28; run 2 rises 0.28 -> 0.62 from y -2.30 to 4.70. Divider wall, E-W retaining wall, inner planter curb.
   - planter soil as flat dark mulch (vegetation is out of scope).
   - three white stair handrails at y 5.10 / 7.88 / 10.65: z 0.90 -> 1.52 over x -15.80 -> -14.35, a 0.30 bottom return with a drop, a 0.35 top extension, two posts each.
   - ramp guardrails: top rail 0.90 and mid rail 0.45 above the walking surface, posts at most 1.60 apart, 0.30 extensions onto the landings.
   - Estimates (no direct evidence): stair cheek-wall tops 0.65 (curb height); the filler block between the box and ramp run 2; the drop of the bottom handrail return to 0.75; the south bed edge sloping to grade; 42 mm rails modelled as square sections.
4. Roofs (geom + part 4; ANSWER 3):
   - decks lowered: MAIN 10.17 -> 10.00, high bay 7.53 -> 7.38 (well deck 5.45 unchanged).
   - tapered membrane solids replace the flat 2 cm membranes. MAIN: perimeter 10.19; E-W ridge at y 2.10 from x -6.30 to the east edge at 10.22; north and south catchments, each draining to one drain at 10.03 (fan-triangulated, 26 triangles). High bay: perimeter 7.58, one drain at 7.40 (8 triangles).
   - three drain bodies: a 0.20-radius clamping ring and a two-tier dome. Sizes are estimates.
   - the buff walls e16 / e21 have no parapet, so they are now closed up to the underside of their coping (`BALY_BuffParapetFill`) after the deck dropped.
5. Objects:
   - removed `BALY_StepsLandingAndPaving` and `BALY_Handrails`.
   - `BALY_RoofMembrane` and `BALY_HighBayMembrane` are now the tapered solids.
   - added `BALY_SouthAndEastPaving` (the r01 paving without the west steps and landing), `BALY_BuffParapetFill`, `BALY_RoofDrains`, `BALY_WestStepsRampAndCurbs`, `BALY_WestPlanterBeds` and `BALY_WestHandrailsAndGuardrails`.
   - expected count 41 (to be confirmed by the build summary).
6. Pre-build check, express lane, no save: `tools/probe_r02_part4.py` ran the r02 code paths except the boolean wall build on the r01 cache copy and wrote `r02/probe_r02_part4.json`. Results:
   - the interior keep path was taken: 2610 faces, the four `Bailey_Schematic_*` materials, z 0.08.
   - every new site and roof object is closed: 0 open edges, 0 non-manifold edges, 0 faces under 1e-7 m2.
   - membrane up-facing z: 10.03..10.22 (MAIN) and 7.40..7.58 (high bay).
   - no duplicate material names.
   - bounds without the walls: x -16.121..14.89, y -21.30..19.2453, z 0..10.64.
   - The stair-handrail bottom returns at x -16.121, over the city sidewalk, set the new west bound. They are source-documented attached site works outside the FID 411 ring.
   - A code review before the probe found that the south bed shared its south face with the curb return (coplanar faces, z-fighting risk). The bed was moved 1 cm inside the return before the probe and the freeze.

## r03 (builder frozen 2026-12-08 before 00:20Z; never built: superseded by r04 before job A got a Blender slot)

Builder: `build_massing_ralph_bettye_bailey_hall_406c4db_second_pass_r03.py` + `second_pass/..._{geom,part2,part3,part4}_r03.py` (byte copies of the working files at the freeze). SHA-256: main `b528437f...` (the same main file for every revision; it takes its part suffix from its own filename), geom `fa7a6522...`, part2 `b9ba26b2...`, part3 `6d668282...`, part4 `6b242f08...` (= r02 part4). RESEARCH ANSWER 6 arrived while job A was still queued, so job A was rewritten to build r04 (= r03 + ANSWER 6). The r03 files stay frozen for the record.

Changes from r02 and their evidence:
1. South F2 windows (RESEARCH ANSWER 5, commit 87d9bc46, source D4 = lossless 2023 IGIO PNG, dossier 4.3). The flush F2 wall above the south canopy carries three single office windows S2_W5..S2_W7 at x -2.72..-1.54, 1.34..2.52 and 3.98..5.16 (+-0.15 m). Each is 1.18 x 1.44, 1 column x 2 rows, with a cast-stone sill and a soldier lintel. The stair end x 5.16..7.85 has no window.
   - Geom adds them as `flush` openings on the straight GIS south line (v14-v13-v10-v9-v6-v5, slope 0.0028). The self-check rejects any flush window edge within 0.05 m of a notch corner.
   - Part 2 (`_cut_flush`) cuts the same pockets into the south notch infill with an EXACT boolean. It raises if the opening count is wrong or the infill is unchanged.
2. SW wing south face (e13): the window pairs moved to the lean-corrected D4 positions (-9.68, -8.74), (-8.46, -7.52), (-5.63, -4.69), (-4.38, -3.44). r02 used the P3 ticks. Pair 2 moved about 0.67 m west, so F1 window S_W4 now clears the canopy edge at x -3.45.
3. Red brick and soldier course:
   - linear albedo (0.37, 0.095, 0.050) -> (0.384, 0.144, 0.078); per-brick variation 0.14 -> 0.20; Principled Specular IOR Level 0.5 -> 0.25.
   - Reason: in the official lighting the default specular adds a blue sky sheen to the shaded N and W walls. r01 shaded linear b/g was 0.95-0.97; photos P4/P5/P6/P8 give 0.64-0.88.
   - The albedo is an estimate from a two-material fit of the r01 matched views. The check is the swatch panels: `tools/render_swatches.py` renders them, `tools/swatch_measure.py` measures them.
4. SE well: the two r01 rooftop-unit boxes became one packaged 4-fan air-handling unit (ANSWER 5, dossier README line 76; L4 top 8.33; D4 PNG). It has a south hood and two duct bridges, one west into MAIN and one north into LR1.
   - Paint (0.45, 0.47, 0.46), not metallic. D4 shows the AHU top at 0.60 of the membrane brightness and slightly cool. r02 was 0.40 grey, metallic 0.5.
   - The hood, shroud and duct heights were estimates and went to the research lead as RESEARCH REQUEST 6.
5. Checks (no build):
   - py_compile on all 5 files; name check; duplicate-definition check; geom self-check `openings 43 errors []`.
   - Express-lane probe `tools/probe_r03_parts.py` on the r01 cache copy: `r03/probe_r03.json` on the working files and `r03/probe_r03_frozen.json` on the frozen `_r03` files. Both give identical results:
     - 26 objects, not counting the boolean walls;
     - infill 32 v / 20 f, closed, with 2 pocket backs;
     - AHU 352 v / 200 f, closed;
     - all checks true.
   - Express-lane dry run of the swatch scene (`tools/probe_swatches.py`, no render), output in `cache/<id>/tmp/swatch_dry/swatches.json`. It checked the panel layout and the camera directions.

## r04 (builder frozen 2026-12-08 before 00:25Z; build queued as job A)

Builder: `build_massing_ralph_bettye_bailey_hall_406c4db_second_pass_r04.py` + `second_pass/..._{geom,part2,part3,part4}_r04.py`. SHA-256: main `b528437f8b4217eeec79365fec85d2f2b8f73aed8e3d024830662cae85ebbd53`, geom `fa7a65223394e6263b64f78802a24b81e9a5f9b88fd07b65ceaee50c23baa0c3` (= r03), part2 `0348fd537d343d0ee5acd7b1d457f574b239e40c42c2a9b9d8ad2e49ca7d346b`, part3 `24199ed6c90adafc83b21125742d559d0ff6f8f8fb6ee547ffba9e08d4d3b366`, part4 `6b242f08019c97e542d0a82fe4267f971da44fff959d36fc11b0838317cb8c72` (= r02, r03).

Job A (`jobs/jobA_r01_official.json`) was rewritten atomically at 00:43Z while still queued (position 8). Its steps:
1. guard: official asset == r01 SHA `852e1b35d5f0`, plus the five r04 SHAs above;
2. frozen r04 build;
3. fresh-open check;
4. inspection;
5. official 13-view set;
6. 11 matched views (`r04/cams.json`);
7. cutaways;
8. last, the swatch panels (`jobs/swatches_r04.json` -> `r04/swatches`).

Changes from r03 (RESEARCH ANSWER 6, commit 9305a94b, dossier README 2.3 / 4.4 / 6.7, source `D5_se_well_lidar_ahu_ducts_and_frieze.jpg`):
1. Well deck: white TPO like the MAIN and LR1 roofs. Grey 0.30 -> (0.78, 0.78, 0.76), roughness 0.85. It reads darker in photos only because of shadow and sky occlusion.
2. AHU cabinet: x 9.05-12.65, y -13.85..-8.85, base 5.46 (1 cm into the 5.45 deck). Top 8.28 for the west block (x 9.05-10.40) and 8.33 for the east block (x 10.40-12.65). ANSWER 6 gives a median of 8.31 and an east-half p75 of 8.33.
3. South hood: x 10.00-12.65, from the cabinet face to y -14.95. Its top slopes 8.16 -> 8.10 to the south. The SW L-notch (x 9.05-10.00) is open deck.
4. Fans: 4 at x 9.73, y -9.45 / -10.68 / -11.91 / -13.14, diameter 0.90. Lips rise to 8.34 over the 8.28 fan deck; grilles r 0.39 at 8.335-8.345.
5. Ducts:
   - west: y -12.05..-11.20, top 7.95 (+-0.25 in the answer);
   - north-west branch: y -10.00..-8.90, top 6.57;
   - north: x 10.30-11.45, y -8.87..-5.28 (into LR1), top 8.07.
   - Plenum: x 8.75-10.00, y -8.86..-6.40, top 7.10, stepping down to 6.57.
6. AHU paint: (0.45, 0.47, 0.46) -> (0.49, 0.51, 0.53), roughness 0.5, not metallic. ANSWER 6 measured linear (0.420, 0.435, 0.456), which is 0.64-0.67 of the TPO. The model value is 0.65 x the membrane luminance with the measured blue/red ratio of 1.086.
7. e3 frieze 6.51-6.72 / 6.92-7.13: confirmed by ANSWER 6. These are already the geom `BANDS_1ST` values, so nothing changes.

Estimates, not measured: the duct bottoms 7.10 / 5.97 / 7.07 (ducts drawn 0.85 / 0.60 / 1.00 deep) and the position of the plenum step (y -7.10).

Checks (no build):
- py_compile, name check, duplicate-definition check, and geom `openings 43 errors []` on the `_r04` set.
- Express-lane probe `tools/probe_r03_parts.py ... _r04` -> `r04/probe_r04.json`, PROBE_EXIT 0. `r04/probe_r04_working.json` is the same probe on the working files.
  - 26 objects, not counting the boolean walls; bounds x -16.121..14.89, y -21.30..19.2453, z 0..10.64.
  - AHU 384 v / 224 f (224 expected) with 0 open, 0 non-manifold and 0 tiny faces; bounds (7.83, -14.95, 5.46)..(12.65, -5.28, 8.345).
  - Materials: rtu (0.49, 0.51, 0.53), deck (0.78, 0.78, 0.76), red brick specular 0.25.
  - All checks true.

Matched cameras (`r04/cams.json`; other stations as in r02):
- P1, re-solved:
  - Lens 31.8 mm. EXIF: SM-S901U, 5.4 mm, 23 mm equivalent, DigitalZoomRatio 1.33; 36 mm horizontal fit at 4:3.
  - Solve: 4 coping corners plus the south-face top-edge line, with the lens and the 1.65 m eye height fixed (`cache/<id>/tmp/camsolve2.py`).
  - Result: loc (-46.31, -19.68, 1.65), heading 63.68, pitch 2.92, rms 8.6 px. r02: (-36, -8), 62 deg, 3 deg, 25 mm.
- P7: (4.65, 22.5, 1.60), heading 180, pitch -6, lens 29, from the scale of the BAILEY HALL letters (about 85 percent of the frame width at the top edge). r02: (4.9, 22.5), pitch +6, 26 mm.
- P2, P4 and P5 were checked against the r01 renders (`cache/<id>/tmp/p245_pairs_r01.jpg`). They show the same faces at a similar framing, so they are kept.

New tool `tools/swatch_measure.py` (CPython):
- It reads the swatch renders, undoes sRGB and the sp_render exposure, takes the irradiance from `grey18_s0` and the sky sheen from `black_s05`, and estimates each panel's albedo.
- On synthetic panels it recovered the inputs within 8-bit quantisation (1-3 %).
- `jobs/swatches_r04.json` = the r03 panels with `rtu_r04` in place of `rtu_r03`.
