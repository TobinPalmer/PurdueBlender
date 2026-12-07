# PSYC (Psychological Sciences Building) second-pass review r01: primary, exterior-only

| Field | Value |
| --- | --- |
| Building | `psychological_sciences` (GIS FID 239, PSYC, 703 3rd Street) |
| Asset | `modular/buildings/psychological_sciences.blend` |
| SHA-256 | `3e2648a40998623975a577ac57243449a93e7eb2928f2a05831184567c3c3c28` (matches expected; re-checked after the review) |
| Reviewer | Independent second-pass visual review agent (primary), exterior-only mode (AGENT_BRIEF 1.6) |
| **Exterior score** | **6.1 / 10** (unrounded sum from `evaluator.py`; see `result.json`) |
| Threshold | 9.5 (user-approved; see `threshold_approval` in result.json) |
| **Accepted** | **false** (`overall_accepted` = `accepted` = false) |
| Failed gates | `reference_coverage`, `no_unresolved_material_discrepancy` |
| Interior (unscored) | presence **partial** |

## Method
- The cache copy (SHA verified) was rendered with `run_blender.py`, Cycles CPU, giving 40 views (exit 0, `REVIEW_RENDER_OK 40`):
  - 13 official obliques and eye-level views
  - 5 orthos (N, S, E, W, top)
  - 5 matched views at the modeler's estimated cameras, re-used and judged independently
  - 12 close-ups
  - 5 interior cutaways
- The gate data comes from `renders/gate.json` and `inventory.json`.
- References, all re-checked by the reviewer:
  - w004 (2001, N face east part)
  - w001/w022 (1999, N face west end)
  - k7_006 (2003)
  - k7_005 (cartoon, schematic)
  - s7_001 (1995 WSW thumbnail)
  - PSYC-V1 (2014 door lettering, face not registered)
  - the GIS ring for FID 239
  - the LiDAR 2018 DSM grid
- Reviewer Commons geosearch and web searches found no further registered exterior photos.
- Automated checks:
  - `dsm_compare.json/.jpg`: LiDAR vs review ray-cast
  - `window_counts_model_raw.json`: glazing islands per facade and floor
  - `viewpoint_coverage.json`: facade-area coverage

## Gates
| Gate | Result | Evidence |
| --- | --- | --- |
| identity | PASS | GIS FID 239 PSYC; department-captioned photos w001/w004/k7_006/k7_005/s7_001; V1 lettering. |
| reference_coverage | **FAIL** | ~24% of facade area is photo-covered (N face, partly under foliage); 19% only in the s7_001 thumbnail; **57% has no reference** (E, S courtyard, stem, west-wing N). All photos are 1995-2003 low-res; there is no aerial oblique and no face-registered entrance photo. |
| no_unresolved_material_discrepancy | **FAIL** | (1) The NW corner F4 is set back ~1 m behind a recessed brick corner pier, against w001 + k7_006 + LiDAR and the modeler's own D3. (2) The F4 is ~1 m short on its W/E/S edges and the stem east wall is 1.5-2 m short vs LiDAR. (3) Upper-row reveals are shallow and the precast shadow line is missing vs w004/w001. |
| reopen | PASS | Clean open in Blender 5.2.3 LTS; scene `Building_psychological_sciences`; 150 objects. |
| collection | PASS | `Asset_psychological_sciences` is in the scene with no children; EMPTY `AssetRoot` at identity with no parent; nothing outside the root; every object has a material. |
| portability | PASS | No libraries, images or external paths; builtin Bfont only. |
| no_footprint_regression | PASS | `outside_ring_model_cells_gt_1m` = 0. Bounds overshoot the ring by ≤0.2 m (copings). The o_top overlay (`cmp_ORT1.jpg`) follows the ring. |

## Criteria (exterior rubric)
| Criterion | Max | Awarded | Deductions (points: reason; evidence → view) |
| --- | ---: | ---: | --- |
| Windows/openings | 3.0 | **1.65** | 1.0: E, S, stem and west-wing elevations are estimates with no reference (coverage) → o_east/o_south/o_west, c_s_face, c_stem_e. 0.25: upper-row frames are thin flush mullions; w004 shows projecting fin-like mullions in deep recesses and w001 strong head shadows → m_w004, m_w001, c_n_oblique. 0.1: on the N face only ~10 F1 openings are visible; the main entrance is hidden (cartoon triple door vs model 4-panel storefront) → o_north, c_main_door. |
| Signature architecture | 2.5 | **1.6** | 0.3: NW corner F4 inset ~1 m with a recessed corner pier; w001/k7_006 show it flush and LiDAR reads 17-18 m at x -14..-12 → m_w001 (F4 edge px 790 vs precast end 825), m_k7006 (1200 vs 1237), c_nw_corner. 0.05: lanterns ~0.3-0.5 m low, straddling the brick top → m_w004. 0.05: V1 entrance lettering absent → c_e_vestibule. 0.5: entrances, vestibules, courtyard face, stem S panel and roof equipment are unverified (coverage). |
| Proportions/massing/roof | 2.0 | **1.35** | 0.3: F4 ~1 m undersized on W/E/S edges and over the stem (95 LiDAR strip cells; the N edge is clean) → o_top, v_roof. 0.15: stem east wall 1.5-2 m west of the LiDAR edge (stem ~11 m wide in LiDAR vs ~9.2 m) → c_stem_e, o_top. 0.1: penthouse ~1 m too far west, stem exhaust unit ~3 m too tall, a small >19 m roof unit near (7, 0) missing → v_roof. 0.1: E/S/stem storey and coping lines are LiDAR-only (coverage). |
| Materials/colour/depth | 1.5 | **0.9** | 0.3: shallow ribbon recess (~0.15-0.25 m) and no precast-over-brick shadow line (w004) → m_w004, c_n_oblique, c_ne_corner. 0.15: one opaque near-black glass on continuous islands → c_n_ribbons, v_eye_north. 0.15: colours rest on low-res old photos; brick slightly pinker/more saturated than w004/V1; E/S/stem materials unverified. |
| Consistency across views | 1.0 | **0.6** | 0.15: matched views only approximate (w004 camera closer, s7_001 weak, NW corner differs from both photos). 0.25: consistency can be verified only on the N face and the west-wing silhouette. |
| **Total** | **10** | **6.1** | |

**What matches the references:**
- the NE brick pier with recessed bands
- tall, narrow, deep-set F1 slots in red-brown brick
- the buff precast spandrel
- two lanterns at the cartoon/w004 positions
- the alternating wide/narrow upper-row pane rhythm at the west end
- the brick F4 penthouse level (the photos override the grey cartoon)
- the 1-storey west wing with its light fascia and the windowless brick masses behind it (s7_001)
- dark bronze storefront frames (V1)
- the footprint follows the GIS ring, and 91% of DSM cells are within 1 m

## Window-count table (details in `window_counts.json`)
| Facade / floor | Reference | Model | Status |
| --- | --- | --- | --- |
| N main F1 | w004: first wider opening + 9-10 slots visible; cartoon ~13 | 12 slots + main storefront (x -8) + 1 NE-mass slot | partly verified |
| N main F2/F3 | w001/k7_006: west end [W][n][W][n][W-corner]; cartoon ~13/row | 1 island 41.08 m/row = 29 panes (15 wide 1.85 m + 14 narrow 0.5 m), sills 6.1/9.6 | rhythm verified at the west end; depth wrong |
| N NE brick mass | cartoon: 2 small windows + door | F1 slot + F2/F3 0.9×1.5 m windows | cartoon-level |
| Lanterns | 2 (w004, cartoon) | 2 | count OK, height low |
| E main F1 / F2 / F3 | none | 8 / 1 ribbon 18.68 m / 1 ribbon 18.68 m | unverified |
| E NE strip F1 | none | 2 | unverified |
| E stem F1 / F2 / F3 | none | 4 slots + vestibule / 3 groups / 3 groups | unverified |
| S courtyard F1 / F2 / F3 | none | 13 / 1 ribbon 38.28 m / 1 ribbon 38.28 m | unverified |
| West wing N / S / W, SW bump W | none / s7_001 (not resolvable) | 8 / 7 / 7 / 2 slots | unverified |
| W stem F1 | none | 3 slots + vestibule | unverified |
| Main block W above wing | s7_001: windowless brick | windowless brick | consistent (low-res) |
| Stem S face | none | windowless precast panel | unverified |

## DSM comparison (LiDAR 2018, 1860 core cells)
- Fit: mean |d| 0.62 m; median 0.36 m; p90 0.96 m; 91.3% of cells within 1 m and 92.6% within 1.5 m.
- Mismatches over 1.5 m: 122 cells where the model is lower and 16 where it is higher.
- Main mismatch zones:
  - F4 S edge: 44 cells
  - F4 E edge: 25
  - F4 W edge: 19
  - F4 over the stem: 7
  - stem east wall: 5
  - penthouse too far west: 8 (model higher)
  - stem exhaust unit too tall: 4 (model higher)
  - x 6..13, y 20..23: 13 cells, possibly tree canopy, so not deducted
- No model cells lie outside the ring.

## Findings and required corrections (priority)
1. **High, NW corner / F4 west edge.** Extend the F4 west wall to the main-block west face (about x -13.1 to -12.5 per LiDAR) so it is flush with the corner, as in w001/k7_006 and D3. Remove the recessed corner pier (x -13.1..-11.4, 13.28 m) or justify it with a photo.
2. **High, F4 footprint.** Re-fit the F4 to the LiDAR 16.5-19 m region (about x -12.5..27.8). Move the S edge ~1 m south, including over the stem, and keep the N edge.
3. **High, unreferenced elevations.** Obtain registered photos of the E face, S courtyard, stem faces and west wing (Purdue archives, Flickr pages, Commons, recent imagery), then re-verify counts and features. Otherwise the coverage gate stays failed.
4. **Medium, stem east wall.** Move it out to the LiDAR edge (x ~-1 to -2, y -21..-8) and resize or re-place the east vestibule.
5. **Medium, upper ribbons.** Deepen the head and sill reveals (~0.4-0.6 m) and model the narrow piers as projecting precast fins on all ribbons.
6. **Medium, precast/brick junction.** Let the precast spandrel project ~0.1-0.2 m (or add a shadow joint) to recreate the dark line in w004.
7. **Low, glazing.** Give the glass reflective, slightly varied tinting. If you make it transmissive, fix the slabs first (item 12).
8. **Low, lanterns.** Raise them so the brackets sit wholly on the precast.
9. **Low, roof.** Move the penthouse ~1 m east (LiDAR >19 m region about x -7.6..-2.1), lower the exhaust unit to ~13 m, and add the small roof unit near (7, 0).
10. **Low, entrance lettering.** Add the "Psychological Sciences Building" lettering with the gold slash (text/curve geometry, no external image) once its door is face-registered.
11. **Low, main north entrance.** Find a photo and match the panel count, canopy and reveal. Until then, record it as an estimate.
12. **Low (unscored interior), slabs.** Align the slabs with the exterior storeys: F2 floor below the 6.1 m sill, F3 below 9.6 m, F4 at the base roof.

## Interior presence (unscored, rule 8)
Presence is **partial**. Reviewed views: `x_sec_north_y10`, `x_sec_west_x10`, `x_plan_z2`, `x_plan_z8`, `x_persp_cut`, `c_n_ribbons` (sheet `interior_cutaways.jpg`).
- **Slabs:** S0-S4 sit at z 0.28 / 3.24 / 6.20 / 9.16 / 12.12, which gives 5 levels inside the 3-storey base. S1 cuts the F1 slots and S2 sits at the F2 sill.
- **Rooms:** each level has one row of 5-7 labelled rooms (reception, participant suite, seminar, offices, behavioural lab, graduate hub, interview/testing, support). They contain desks, chairs, monitors, a counter and observation glazing.
- **Missing:** no stairs, cores or signature space; the F4 appears empty; 7 interior objects are hidden in render.
- **Visibility:** the exterior glass is opaque, so none of this is visible from outside and no exterior points were lost through glazing.

## Uncertainties
- All usable photos are 1995-2003 low-res images, so later alterations cannot be excluded.
- The w004 ground line is hidden by shrubs. The base and spandrel heights were checked only by ratio (photo ~1.2 vs model 1.36) and were not deducted.
- The 13 LiDAR cells at x 6..13, y 20..23 may be trees or a real F4 north projection. Not deducted.
- 1 m LiDAR gridding can shift edges by one cell. The F4 and stem deductions rely on the clean F4 N edge and, for the W edge, on the photos.
- The V1 door's face is unregistered. The matched cameras are the modeler's estimates, and the s7_001 match is weak.
- The automated classifier placed 2 exterior-glass islands more than 1.5 m inside the ring (likely re-entrant faces). No defect was seen in the orthos.

## What separates this from 10
- **Unverified elevations (~2.0 points in total):** 57% of facade area has no reference at all, and the rest of the coverage is low-res. Spread across criteria: windows 1.0, signature 0.5, massing 0.1, materials part of 0.15, consistency 0.25.
- **Fixable modelling discrepancies (~1.9 points):**
  - NW corner/F4 inset: 0.3
  - F4 extents: 0.3
  - stem east wall: 0.15
  - roof items: 0.1
  - reveal/fin depth and the precast shadow line: 0.55
  - glass: 0.15
  - colour: part of 0.15
  - lanterns and lettering: 0.1
  - camera/NW consistency: 0.15
  - entrance/count visibility: 0.1
- Fixing findings 1, 2 and 4-10 could recover roughly 1.5-1.8 points, to about 7.6-7.9.
- Reaching 9.5 also needs registered photographs of the E, S, stem and west-wing faces (finding 3).

## Files
- `result.json`, `evaluator.py` + `review_data.py`, `viewpoint_coverage.json`, `window_counts.json`, `window_counts_model_raw.json`, `dsm_compare.json`
- Sheets:
  - matched comparisons: `cmp_w004.jpg`, `cmp_w001.jpg`, `cmp_k7_006.jpg`, `cmp_s7_001.jpg`, `cmp_k7_005.jpg`, `cmp_V1.jpg`
  - `cmp_ORT1.jpg`, `official_views_contact.jpg`, `ortho_elevations_NS.jpg`, `ortho_elevations_EW.jpg`, `closeups_contact.jpg`, `interior_cutaways.jpg`, `dsm_compare.jpg`
- The renders are in the reviewer cache: `cache/psychological_sciences/review_r01/renders/`.
