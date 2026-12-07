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

## r02 (builder frozen 2026-12-07 23:14Z; build queued as job A)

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
