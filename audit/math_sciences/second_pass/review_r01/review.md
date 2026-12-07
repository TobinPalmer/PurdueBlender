# Math Sciences (math_sciences) - independent second-pass review r01 (primary, exterior-only)

- Asset: `modular/buildings/math_sciences.blend`, SHA-256 `604fd8fde85ff247fceafd373f29cf74bb493bf40f1da2fca6e84abe5e292a77` (matches the expected SHA at the end of the review)
- Reviewer: Math Sciences Independent Reviewer r01 (Antigravity subagent; independent second-pass visual review agent, primary review, exterior-only mode)
- Reviewed at: 2026-12-07T19:36:46Z; review type: primary; mode: exterior-only (AGENT_BRIEF.md 1.6)
- **Exterior score: 6.5000 / 10 (displayed 6.50)**; acceptance threshold 9.5; **accepted: false**; failed gates: no_unresolved_material_discrepancy
- Interior: not scored (exterior-only mode); presence **partial**; interior accepted: n/a
- Machine-readable result: [result.json](result.json) (built by [evaluator.py](evaluator.py) from [scores_input.json](scores_input.json))

## Verdict

r01 gets the overall mass, the footprint, the brick colour and the opening counts of the upper storeys right. It is far from 9.5 because three defining features contradict the modern photographs (EVENTS for the E face, FLICKR 2009 for the W face): (1) the ground storey is an enclosed dark storefront, but the real tower stands on an open see-through breezeway on square precast columns between a precast south core and a north lobby; (2) the side-zone crown is an open rail exposing a 4 x 30 louvre grid copied from the historic design drawing, but the real crown is a solid light-grey metal screen over a relief cornice band with plain brick above; (3) every strip storey has two equal dark panes, but the real strips alternate a tall dark pane and a light vision pane. Smaller faults: the at-grade lecture hall and a bare lamp seen through the glazing, the north wing frieze and pilasters, the drops and base belt, a cornice gap about 0.6 m too tall, and missing stairs and doors on the S projection and SW block.

## Scores

| Criterion | Max | Awarded | Deductions |
| --- | ---: | ---: | --- |
| Windows and openings | 3.0 | 1.60 | -0.70 Ground storey of both long faces is modelled as a continuous enclosed dark storefront (E: about 21 glazed pane; -0.30 Strip pane pattern: r01 strips show two equal dark panes per storey (about 1.55 m each, white bars at the floo; -0.10 The lecture hall 175 set (tiered blue seating, warm walls, lit) is visible at grade through the W storefront; -0.10 A bare light hot spot shows through the W strip glazing at about y 5.8, z 10.7 (F03, pair at y 4.75); -0.10 Opening positions: the S single-window columns sit at y -23.65, against about -24.47 in the dimensioned F3 pla; -0.05 NW vestibule: r01 has a glazed box; -0.05 Openings on faces with no reference cannot be verified: the E side-zone N end, the north wing N and W faces, t |
| Signature architecture | 2.5 | 1.15 | -0.60 Side-zone crown; -0.40 No breezeway; -0.15 South projection and SW block details are missing; -0.10 North wing; -0.10 Precast drops and base |
| Proportions, massing and roof | 2.0 | 1.60 | -0.15 Crown massing; -0.10 Window grid against the cornice; -0.05 South projection roof: GIO 2023 shows two large white units and a dark west bay; r01 has four boxes.; -0.05 Central roof plant strip: GIO 2023 shows the strip, with a dark box at its north end, reaching about 3 m furth; -0.05 The E canopy is clipped at x 18.55 by the manifest bound |
| Materials and colour | 1.5 | 1.15 | -0.10 The light-grey metal screen material is absent: r01 shows brick, a white rail and dark louvres in that band.; -0.10 North wing frieze: r01 has a dark grey band where the real wing has brick between pale bands.; -0.10 Precast tone: r01 precast renders neutral to cool (sunlit canopy fascia sRGB about 170/173/173, hue about 175 ; -0.05 The ground storey reads as a dark glass band, while the real one reads as pale precast (columns, core and lobb |
| Consistency across views | 1.0 | 1.00 | none |
| **Total** | **10** | **6.50** | unrounded 6.5000 |

Full reasons, the evidence (reference) and the render view for every deduction are in result.json -> criteria.

## Window and opening counts (reference vs model)

| Facade / feature | Floors | Reference | Model | Match | References |
| --- | --- | --- | --- | --- | --- |
| W long face, strip pairs | F02-F09 (8 storeys) | 5 pairs = 10 strips per storey; 2 panes per storey (tall dark + light vision) | 5 pairs = 10 strips per storey; 2 equal dark panes per storey | count yes / pattern no | FLICKR_4062109632, STATS |
| W long face, single-window columns (side-zone ends) | F02-F09 | 2 columns x 8 = 16 | 2 x 8 = 16 | yes | FLICKR_4062109632, STATS |
| E long face, strip pairs | F02-F09 | 5 pairs = 10 strips per storey; 2 panes per storey (tall dark + light vision) | 5 pairs = 10 strips per storey; 2 equal dark panes per storey | count yes / pattern no | PURDUE_EVENTS_EAST, HIST823 |
| E long face, single-window columns | F02-F09 | 2 columns x 8 = 16 | 2 x 8 = 16 | yes (S column position about 0.8 m off the plan) | PURDUE_EVENTS_EAST, BOT2022_EXB |
| Central S face | F02-F10 (9 storeys) | 1 pair per storey = 9 | 1 pair x 9 | yes | HIST823, BRNG_DJI_0529 |
| Central N face | F02-F10 | 1 pair per storey (upper rows seen; lower rows tree-occluded) | 1 pair x 9 | yes (partly verified) | FLICKR_4062109632 |
| Side-zone S ends (W and E) | F02-F09 | 1 column x 8 each | 1 x 8 each | yes | HIST823 (E), STATS (W) |
| Side-zone N ends | F02-F09 | W: 1 column x 8; E: unseen | W 1 x 8; E 1 x 8 | W yes; E not verifiable | FLICKR_4062109632 |
| Central upper walls above the side-zone crown (W and E) | F10 / crown | 0 visible openings (plain brick above the solid screen) | 4 x 30 = 120 louvre squares per long face, exposed through an open rail | no | FLICKR_4062109632, PURDUE_EVENTS_EAST |
| W ground storey | F01 (grade) | open breezeway on square columns between the precast south core and the north lobby; NW precast wall with 1 window and a pier | continuous storefront, about 21 glazed panels in 6.1 m bays, 2 door pairs, glazed NW vestibule | no | FLICKR_4062109632, PURDUE_ALUMNUS_2019, BOT2022_EXB |
| E ground storey | F01 (grade) | precast south core (louvred door), open breezeway, north lobby of recessed precast walls with 2 glass door sets | continuous storefront, about 21 glazed panels, 1 door pair; precast S block with 1 door | no | PURDUE_EVENTS_EAST, RCAC2024_NEWS |
| North wing E face | all | no windows (brick with pilaster recesses) | no windows (plain brick) | yes (openings) | PURDUE_EVENTS_EAST |
| S projection E face | ground + upper | louvred ground door, upper door reached by an external steel stair | 1 ground door, no upper door, no stair | partial | PURDUE_EVENTS_EAST |
| SW block | ground + raised | door in a raised box reached by an exterior stair | no door, no stair | no | BRNG_DJI_0529 |

## Gates

| Gate | Status | Evidence (abridged) |
| --- | --- | --- |
| identity | **pass** | File modular/buildings/math_sciences.blend, SHA 604fd8fde85ff247fceafd373f29cf74bb493bf40f1da2fca6e84abe5e292a77 (expected, re-checked at start and end); collection Asset_math_sciences, scene Building_math_sciences, root AssetRoot_math_sciences; footprint matches the GIS ring of the Mathematical Sciences Building (footprint_loca... |
| reference_coverage | **pass** | Every principal face and the roof are covered by at least one modern reference (FLICKR W and N, EVENTS E and E ground storey, HIST823/STATS S, GIO 2023 roof). Remaining small gaps (E side-zone N end, north wing N/W, SW block S/W, W lobby, penthouse walls) cost 0.05 under windows; see viewpoint_coverage.json. |
| no_unresolved_material_discrepancy | **fail** | Unresolved and contradicted by modern references: (1) ground storey modelled as enclosed storefront, real open breezeway (EVENTS, Alumnus 2019, BOT2022); (2) crown modelled as an open rail exposing a louvre grid, real solid metal screen with no visible louvres (FLICKR 2009, EVENTS); (3) strip pane pattern (FLICKR detail, EVENTS)... |
| reopen | **pass** | Reviewer fresh open (run_blender, Blender 5.2.3, factory startup) of the unsaved cache copy cache/math_sciences/review_r01/math_sciences_r01_copy.blend: copy SHA 604fd8fde85ff247fceafd373f29cf74bb493bf40f1da2fca6e84abe5e292a77 (matches expected); scenes ['Building_math_sciences']; 580 objects in Asset_math_sciences; type counts ... |
| collection | **pass** | Asset_math_sciences present=True; AssetRoot_math_sciences present=True, in collection=True, parent=None, matrix_world identity=True; objects not under the root: 0; collection linked in scene=True. Objects in the scene outside the asset collection (not exported): 60 listed, e.g. ['MATH_Spandrel_West_0', 'MATH_Spandrel_East_0', 'M... |
| portability | **pass** | libraries=[]; linked ids=[]; images=0 (external unpacked=[]); external fonts=[]; sounds=[]; cache files=[]; volumes=[] |
| no_footprint_regression | **pass** | All-object world bounds [-18.815000534057617, -33.995174407958984, -0.005000019446015358]..[18.579999923706055, 33.80500030517578, 40.5] and render-visible bounds [-18.815000534057617, -33.995174407958984, -0.005000019446015358]..[18.579999923706055, 33.80500030517578, 40.5] vs manifest local bounds [[-18.814985275268555, -34.18... |

## Findings and required corrections

| # | Priority | Facade / feature | Problem | Required correction |
| ---: | --- | --- | --- | --- |
| 1 | high | Ground storey, W and E long faces (y about -27..13.4) | Continuous enclosed dark storefront instead of the open breezeway, south core and north lobby | Model the open see-through breezeway (about y -21.46..-4.59) on square precast columns at the module lines with a soffit and downlights; the pale precast south core wall (y -27.05..-21.46, canted corner, louvred door); the north lobby (y -4.59..13.35) as recessed precast walls with two glass door sets on the E (EVENTS); remove the continuous storefront glazing |
| 2 | high | Side-zone crown (W and E, z about 32.7-35.5) | Open rail on posts exposing a 4 x 30 louvre grid; the real crown is a solid light-grey metal screen with raised panels over each strip pair above a precast cornice band | Replace the rail with a solid light-grey metal screen (top about 35.5 m) with raised panels over each pair; remove (or hide behind the screen) the louvre grid so that only plain central brick shows above the screen |
| 3 | high | Window strips, all faces | Two equal dark panes per storey with interior visible | Per storey: a tall dark pane (about 1.8 m) plus a light vision pane (about 1.2 m) level with the light lower part of the single windows, white frames, as in the FLICKR strip detail and EVENTS |
| 4 | high | Interior seen through glazing | At-grade lit lecture hall 175 behind the W storefront; bare light hot spot at F03 (y 5.8, z 10.7) visible through the W strip | Move lecture hall 175 below grade or out of sight (it disappears with the breezeway); shield or dim the F03 lamp so no point source shows through the glazing |
| 5 | medium | North wing | Plain brick with a dark grey band between white bands; no pilasters | Brick frieze between a pale coping and a pale trim band (no dark band); vertical pilaster recesses about 3 m apart on the E face |
| 6 | medium | Precast drops, feet and cornice | Drops end about 0.4 m above the F09 heads; no base belt; cornice relief blocks missing | Extend the drops to about 0.5 m below the top single-window heads; add the precast base belt (about 0.35 m) linking the feet above the canopy; add relief blocks on the cornice band over the pairs |
| 7 | medium | Vertical proportion of the top band | Brick band between the F09 window heads and the cornice band is 1.32 m (real about 0.7-0.8 m) | Lower the cornice band and crown by about 0.6 m relative to the window grid, or raise the window rows (check the storey height: a FLICKR fit hints at about 3.58 m) so that the gap is about 0.2 storey |
| 8 | medium | Opening positions | S single-window columns at y -23.65 (plan about -24.47); pair centres about 0.3 m north of the plan fit | Re-fit the single and pair positions to the BOT2022 F3 plan and check them against the EVENTS matched view |
| 9 | medium | South projection and SW block | Plain boxes; missing the external steel stair, upper door and louvred door (S projection E face) and the exterior stair with raised door box (SW block); S projection roof has four boxes (GIO: two white units and a dark west bay) | Add the steel stair and upper door with the louvred ground door on the S projection E face; add the SW block stair and raised door box; match the roof units to GIO 2023 |
| 10 | low | NW vestibule | Glazed box; real north wall is precast with one window and a pier | Precast north wall with one window and pier; doors on the W behind the pier |
| 11 | low | Central roof plant strip | Strip ends at y 8.0; GIO shows it reaching about y 11-12 with a dark box at its north end | Extend the plant strip and add the dark box at its north end |
| 12 | low | Materials | Precast renders neutral/cool instead of warm buff; screen material missing; dark band on the north wing | Warm the precast slightly (about sRGB 190/183/174 in sun); light blue-grey metal for the crown screen; brick in the north wing frieze |
| 13 | low | E canopy extent | Clipped at x 18.55 by the manifest bound (real about 19.4-19.6) | Ask the master owner (Tobin) for a manifest bounds update, then extend the E canopy (human review) |
| 14 | low | File hygiene | About 179 legacy objects in the hidden collection Reference_Incompatible_Geometry_math_sciences outside the asset collection | Delete them or document them (they are not exported; no visual effect) |

## What separates the score from 10

- **Windows and openings (1.60 / 3.0):** Rebuild the ground storey as the open breezeway with the precast south core and the north lobby (two glass door sets on the E); change every strip storey to a tall dark pane plus a light vision pane; remove the at-grade lecture hall and the F03 lamp hot spot from view; re-fit the S single columns and the pair positions to the F3 plan; give the NW vestibule its precast wall with one window.
- **Signature architecture (1.15 / 2.5):** Replace the open rail and exposed louvre grid with the solid light-grey crown screen (raised panels over each pair) above a relief cornice band; model the breezeway; add the S projection stair and doors and the SW block stair and door box; give the north wing its pilasters and brick frieze; extend the drops and add the base belt.
- **Proportions, massing and roof (1.60 / 2.0):** Side zones must read solid up to about 35.5 m; close the F09-head-to-cornice gap to about 0.7-0.8 m; match the S projection roof units and extend the plant strip with its north box (GIO 2023); the E canopy needs a bounds update.
- **Materials and colour (1.15 / 1.5):** Light blue-grey metal for the crown screen, warm buff precast instead of neutral/cool white, brick (not a dark band) in the north wing frieze, and a pale precast ground storey instead of a dark glass band.
- **Consistency across views (1.00 / 1.0):** See the consistency deductions: interior lighting and artefacts that change between views.

## Interior presence note (unscored, brief 1.6)

- Presence: **partial**. Exterior-only mode: interior not scored. r01 has 9 typical floor plates (MATH_2026_Typical, z 4.42-32.35) plus glazing-support liners (lit ceilings, light walls, blinds), a furnished lecture hall 175 AT GRADE (z 0-4, 96 chairs, 39 desks, blackboards, 14 lights), an F03 library and rooms (z 8.0-11.2, stacks, tables, banker lamps, 13 lights) and an F10 lounge (z 32.4-35.6, 48 chairs, chandeliers, 10 lights). No stairs, lift cores or circulation are modelled, and floors other than F01/F03/F10 are empty plates. Level: partial (floors plus some rooms and signature spaces, not the full 1.5 standard). Interior defects visible through the glazing (lecture hall at grade behind the storefront, bare F03 lamp hot spot) are charged under exterior windows/openings.
- Views looked at: cut_x, cut_y, cut_z1, cut_z2, cu_glaze_strip, cu_w_storefront, ortho_west_low

## Sheets and views

- [cmp_gio2023_roof.jpg](cmp_gio2023_roof.jpg) - reviewer sheet
- [pair_events_east_elevation.jpg](pair_events_east_elevation.jpg) - reviewer sheet
- [pair_events_ground_storey.jpg](pair_events_ground_storey.jpg) - reviewer sheet
- [review_contact_exterior.jpg](review_contact_exterior.jpg) - reviewer sheet
- Reviewer renders (unsaved cache copy of the asset, Cycles CPU via run_blender.py): ortho_west, ortho_east, ortho_west_low, ortho_east_low, ortho_south, ortho_north, roof_ortho, obl_ne, obl_nw, obl_se, obl_sw, eye_se, eye_sw
- Reference coverage and gaps: [viewpoint_coverage.json](viewpoint_coverage.json); fresh open: [reopen_inspection_review.json](reopen_inspection_review.json)

## Uncertainties

- Penthouse wall material and openings: only the GIO 2023 roof and a small DJI 0527 crop show it.
- E canopy depth: the LiDAR low returns reach x about 19.4-19.6, beyond the manifest bound 18.58; the 0.05 deduction stands until the bounds are updated.
- Opening positions rest on a raster fit of the BOT2022 F3 plan (registration about +-0.3 m) and the EVENTS calibration; the 0.10 deduction is moderate-confidence.
- Unseen faces: E side-zone N end, north wing N and W faces, SW block S and W faces at eye level, W north-lobby doors and glazing.
- Louvres may physically exist behind the real crown screen (HIST824 design); only what is visible is scored, and no louvre is visible in FLICKR or EVENTS.
- HIST823 shows a darker historic base; the current open breezeway is taken from EVENTS, Alumnus 2019, BOT2022 and RCAC2024.
- FLICKR calibration hints at a vertical scale about 1.04 (storey about 3.58 m); low confidence, so it is used only for the cornice-gap deduction.
- Strip pane tone could partly be lighting, but FLICKR (2009), EVENTS (modern) and STATS all show the same per-storey dark/light split, so it is treated as a geometry/material fact.
- Interior presence is judged from cutaways and the object list only; it is not scored in exterior-only mode.
- Planned reviewer views not rendered (Blender slot limits): m823, m824, mstats, m_events, m_flickr, cut_x, cut_y, cut_z1, cut_z2, cu_glaze_strip, cu_w_storefront, cu_nw_vestibule, cu_n_neck_wing, cu_sw_block, cu_top_band_w, cu_e_ground, cu_se_corner, cu_w_strips, cu_e_top, cu_s_projection, cu_n_face; the related judgements rest on the other views and on the modeler r01 close-ups.

## Method

- The SHA-256 was checked at the start and again at the end. The asset was copied to the reviewer cache, and only that copy was opened and rendered (never saved).
- References were inspected first-hand. EVENTS, FLICKR, HIST823, HIST824 and STATS were calibrated with the reviewer's own point fits and rendered from the matched cameras. GIO 2023 was warped to the local frame. Brick and precast colours were sampled in sunlit areas of EVENTS and the r01 renders. The modeler's notes were checked against the photographs, not taken on trust.
- Committed sources (audit/.../sources, research/.../sources) appear in the review-folder sheets. The FLICKR photograph (all rights reserved) appears only in cache sheets.
