STATUS: DONE_WITH_CONCERNS

Changed:
- research/second_pass/buildings/lawson_hall/research_report.md: initial ranked evidence gap list and discrepancy audit upon joining in Split research mode (brief 1.7 / 1.8)

Verified:
- Read `research/second_pass/buildings/lawson_hall/{README.md,facade_schedule.md,coverage_matrix.md,viewpoint_log.json,discrepancy_checklist.md,sources/source_register.json}`
- Read `audit/lawson_hall/second_pass/{reference_index.json,status.json,HANDOFF.md,change_log.md}` and listed `audit/lawson_hall/second_pass/sources/`
- Read prior review `audit/batch2_lawson/{INDEPENDENT_REVIEW_round8.md,evidence_round8.json,roof_photo_refinement_round8.json}` and in-progress `audit/lawson_hall/second_pass/review_r01/viewpoint_coverage.json` (`result.json` not yet written by reviewer `11ecfda2`)
- Received handover and `RESEARCH REQUEST 1`–`7` from modeler `fb59ef2e-8bc2-491e-aef0-28f4f892c1a6` (last research commit `f3ff326`)

Unverified:
- Gaps 1–8 below remain open pending targeted web, archive, architect/contractor, IndianaMap/aerial, and photo analysis

Skipped (out of scope):
- Interior layout and room fit-out research (`mode: exterior_only`, brief 1.6)
- Asset, builder, render, and `status.json`/`HANDOFF.md` edits (owned by modeler `fb59ef2e`)

Concerns:
- Modeler `RESEARCH REQUEST 1` notes `W18-WEST-LEAD` (Flickr `49472634441`) as uninspected, whereas `README.md:135,139` and `reference_index.json:7` already downloaded and verified that photo is an SE intersection view, not the west face.
- In-progress `review_r01/viewpoint_coverage.json:11,25` identifies an architect portfolio exterior photo (`gibraltar_design.com` `Purdue-Lawson-Computer-Science-3-2.jpg`) not yet in `reference_index.json` that reaches the SW corner and shows 6 L2 brick-face windows on the south elevation versus 7 in `facade_schedule.md:109`.

---

# Lawson Hall (`lawson_hall`, rank 26) — Ranked Exterior Evidence Gap List

Mode: **exterior-only** (brief 1.6), **Split research mode — joining in progress** (brief 1.7).

## Ranked Gaps (Highest Visual / Score Impact First)

### Gap 1 — West long elevation (~62 m, L1–L3), mid-west porch, SW stair & SW vestibule (`RESEARCH REQUEST 1`)
- **Face / feature:** West long face (`x ≈ -13.3`, `Y -19.36..40.6`) and SW block west face (`x ≈ -15.53`, `Y -42.5..-19.36`), including mid-west porch (`Y 2.5..8.0`, `x` to `-18.0`), SW stair (`Y -19.5..-26`), and SW entrance vestibule (`Y -26..-33.5`, `x` to `-17.1`).
- **What is missing or doubtful:** Zero street-level or oblique photos in the dossier. All window counts/widths (19 × PW per floor on L2/L3 at 1.08 m width vs 1.83 m plan mark width; 8 north + 7 south L1 office windows with sill 1.6 / head 3.75), ground-floor doors/louvers/blank bays, whether the mid-west projection is a 1-storey porch (LiDAR 5.3 m) vs any upper projection, 2-pier porch framing, SW stair window (`E`), and SW vestibule door/glazing arrangement are plan/LiDAR estimates (`E`). (`W18-WEST-LEAD` Flickr `49472634441` was already checked in `README.md:139` and shows the SE corner, not west.)
- **Where flagged:** `README.md:42-44,98,171`; `facade_schedule.md:118-126` (`Status: E`); `coverage_matrix.md:24,29`; `discrepancy_checklist.md:10,18,20` (#4, #12, #14); `change_log.md:84`; `review_r01/viewpoint_coverage.json:31,35`; Modeler `RESEARCH REQUEST 1`.
- **Likely score effect:** **High (0.30–0.60 pt + `reference_coverage` gate risk)** across *Windows and openings* (3.0), *Signature architecture* (2.5), and *Consistency across views* (1.0); longest elevation of the building (~31% of perimeter).

### Gap 2 — South brick face L2 window count, SW corner return & L1 storefront mullions (Dossier vs Architect Photo Conflict)
- **Face / feature:** South elevation (`y ≈ -42.5`, `x -15.55..6.19`), specifically L2 punched window run, SW corner brick/belt return, and L1 cast-stone storefront bays (`x -9.85..-1.4`).
- **What is missing or doubtful:** `facade_schedule.md:109` specifies **7 × PW** on South L2 (`x = 2.5 .. -15.0`), marking the westernmost (`x = -15.0`) as `E` because `w23_commons` crops before the SW corner. Architect-of-record Gibraltar Design's portfolio photo (`Purdue-Lawson-Computer-Science-3-2.jpg`, noted in `review_r01/viewpoint_coverage.json:11,25` but absent from `reference_index.json` and `sources/`) shows the full south face to the SW corner and aligns with the L2 plan on **6** L2 windows, not 7. South L1 mullion divisions and stone belt/water-table return to the SW corner also need direct reading from full-face photos.
- **Where flagged:** `facade_schedule.md:109` (`the last is E; it is outside W23 b`); `change_log.md:85`; `review_r01/viewpoint_coverage.json:11,25`.
- **Likely score effect:** **High (0.20–0.45 pt + `no_unresolved_material_discrepancy` gate risk)** in *Windows and openings* (3.0) for a countable opening mismatch on a primary photographed facade.

### Gap 3 — North end elevation (~28 m, L1–L3), north corners, NE stair tower & low north projection (`RESEARCH REQUEST 2`)
- **Face / feature:** North face (`y ≈ 40.6`, `x -13.2..14.8`), NW/NE corners, NE cast-stone stair tower (`x 8.6..14.79`, `Y 35.5..40.55`), north glazed vestibule (`x 4.6..7.8`, `y` to `42.1`), and GIS low projection (`x -3.0..0.96`, `y 40.6..42.27`).
- **What is missing or doubtful:** Zero direct north-face photos; NE stair tower only glimpsed at extreme right edge of `lawson-ext` and `flickr_tim1522`. L1 (5 × PW), L2 (1 corridor window), L3 (office 3183 pair + corridor window), NE stair east-face slot (`E`), whether `x -3.0..0.96` has an exit door/landing/rails (`E`, 0.9 m brick landing after removing first-pass full-height closure), north vestibule glazing details, and corner brick-to-cast-stone transitions are unverified by photography.
- **Where flagged:** `README.md:39-41,97,171`; `facade_schedule.md:57-61,128-136` (`E`); `coverage_matrix.md:22-23,29`; `discrepancy_checklist.md:11-12,20` (#5, #6, #14); `change_log.md:84`; `review_r01/viewpoint_coverage.json:30,32,35`; Modeler `RESEARCH REQUEST 2`.
- **Likely score effect:** **Medium-High (0.20–0.40 pt)** across *Windows and openings* (3.0) and *Signature architecture* (2.5), compounding the unphotographed perimeter share (~45% combined with west).

### Gap 4 — SE main entrance storefront framing/colours, curved fascia/canopy depth & approach stairs/rails/ramp (`RESEARCH REQUEST 3`)
- **Face / feature:** SE ashlar pavilion L1 storefront, L2 8-light band & segmental arch, convex lettered canopy (`R ≈ 7.7`), steps, handrails, planters, and south accessible ramp.
- **What is missing or doubtful:** Exact count/arrangement of door leaves vs sidelights and transoms; frame colour hierarchy (r01 built all-white storefront; modeler WIP reads dark bronze/charcoal storefront frame + transom band with white/anodized door stiles only below door head); exact canopy fascia thickness, projection, soffit colour/downlights, and raised lettering finish; step riser count (6 in r01 vs ~7 in `facade_schedule.md:15,91`), pipe-rail run count/positions, cheek walls/planters, and ramp geometry. Also camera-pose uncertainty in `viewpoint_log.json:6-9`.
- **Where flagged:** `README.md:48,60,100`; `facade_schedule.md:15,72-91`; `discrepancy_checklist.md:7-9` (#1, #2, #3); `viewpoint_log.json:6-10`; `HANDOFF.md:23,28,84`; `INDEPENDENT_REVIEW_round8.md:20`; Modeler `RESEARCH REQUEST 3`.
- **Likely score effect:** **Medium-High (0.20–0.40 pt)** in *Signature architecture* (2.5), *Windows and openings* (3.0), and *Materials and colour* (1.5) across the primary SE matched views.

### Gap 5 — East curved Commons curtain wall, east-north L1 window module & high-level projecting glazed bay (`RESEARCH REQUEST 4`)
- **Face / feature:** East curved Commons curtain wall (`Y -0.73..-19.59`), east-north office wing L1 (`Y -0.73..35.5`), SE brick block east face (`Y -33.9..-19.6`, 3 stone bars), and high-level projecting glazed bay(s).
- **What is missing or doubtful:** Commons curtain-wall vertical bay count and horizontal transom/spandrel count per floor (`facade_schedule.md:65` says ~8 vertical divisions × 5 transom rows; `change_log.md:66-67` built 13 panels with 2 spandrel bands, and modeler flags r01 may have too many transoms), sill/head heights and brick parapet above (`discrepancy_checklist.md:16` #10); East-North L1 wide-window module/mullions (`facade_schedule.md:55`, `discrepancy_checklist.md:19` #13: 8 windows at 4.57 m `E` vs 2.9 m office grid); and reconciling `README.md:58` ("high-level projecting multi-panel glazed bay") with the South L3 8-panel cantilevered bow bay (`facade_schedule.md:102-108`) and checking whether any projecting bay exists on the east face.
- **Where flagged:** `README.md:45-47,58,99,172`; `facade_schedule.md:55,64-69,102-108`; `coverage_matrix.md:18-21,31`; `discrepancy_checklist.md:16,19` (#10, #13); `change_log.md:66-68,85`; Modeler `RESEARCH REQUEST 4`.
- **Likely score effect:** **Medium-High (0.20–0.40 pt)** in *Windows and openings* (3.0) and *Signature architecture* (2.5).

### Gap 6 — Multi-photo exterior material & colour calibration (`RESEARCH REQUEST 5`)
- **Face / feature:** All exterior materials: running-bond brick + mortar, limestone / cast-stone trim / ashlar pavilion / precast rooftop block, metal copings, window/curtain-wall frames, and glazing tint/reflectivity.
- **What is missing or doubtful:** Neutral-daylight cross-comparison separating sky/warm-sun cast from intrinsic colour so brick reads true red-brown rather than mauve (`HANDOFF.md:24,30`), trim distinguishes warm buff limestone/cast stone from paler precast/grey metal coping (`README.md:62-64,105`), and glass balances dark blue-grey/grey-green tint and daytime reflectivity without exposing interior artifacts (`facade_schedule.md:138-148`).
- **Where flagged:** `README.md:62-64,105`; `facade_schedule.md:138-148`; `HANDOFF.md:24,29-30`; Modeler `RESEARCH REQUEST 5`.
- **Likely score effect:** **Medium (0.20–0.35 pt)** in *Materials and colour* (1.5) and *Consistency across views* (1.0).

### Gap 7 — Rooftop precast penthouse/mechanical block, overrun, equipment, copings & L3 Tolopka Terrace junction (`RESEARCH REQUEST 6`)
- **Face / feature:** Main roof deck (`15.1 m`), brick parapets (`15.85 / 16.1–16.2 m`), raised precast rooftop block (`18.62 m`), north overrun (`18.0 m`), rooftop mechanical units/screens/louvers, SE L3 Tolopka Terrace guard/cornice (`~10.0–11.2 m`), Lounge 3114 corner window, and SE stone tower (`17.1 m`).
- **What is missing or doubtful:** No oblique aerial or high-resolution roof photography in the dossier (`Esri` 0.244 m/px export + 2018 LiDAR only). Penthouse wall colour, louvers/doors, cap overhang, enclosed vs open mechanical screen yard, RTU layout inside/beside the raised strip, parapet coping height/projection, and exact terrace guard + Lounge 3114 wall setback (`x ≈ 4.9` vs GIS wedge `6.19`, `discrepancy_checklist.md:17` #11) remain low-confidence or `E`.
- **Where flagged:** `README.md:50,68-72,86,103-104,171`; `facade_schedule.md:18-24,93-99`; `coverage_matrix.md:14,25,30`; `discrepancy_checklist.md:14,17,20` (#8, #11, #14); `change_log.md:86`; `INDEPENDENT_REVIEW_round8.md:19-20`; `review_r01/viewpoint_coverage.json:33`; Modeler `RESEARCH REQUEST 6`.
- **Likely score effect:** **Medium (0.15–0.30 pt)** in *Proportions, massing and roof* (2.0) and *Signature architecture* (2.5).

### Gap 8 — Floor-to-floor datum verification (L1/L2/L3 & GIS 5-level semantics) and perimeter paving/landscaping (`RESEARCH REQUEST 7`)
- **Face / feature:** Story floor levels (`L1 0.90 P/E`, `L2 5.10 E`, `L3 10.00 E`), GIS `NUM_LEVELS=5` reconciliation, and perimeter ground treatment (SE red/grey grid paver fan, steps/planters, south lawn/ramp walk, west service/porch walks, north entrance walk).
- **What is missing or doubtful:** Floor-to-floor heights are inferred from exterior window sill/head bands (`E`) without a building section or stair riser count; GIS `NUM_LEVELS=5` vs published L1–L3 plans (`README.md:52,72,84` — basement `B` + L1–L3 + mechanical penthouse) is undocumented in the dossier; ground paving vs turf boundaries around all four sides are schematic (`README.md:107`).
- **Where flagged:** `README.md:52,72,84,102,107`; `facade_schedule.md:14-17,91`; `discrepancy_checklist.md:15` (#9); `INDEPENDENT_REVIEW_round8.md:19`; Modeler `RESEARCH REQUEST 7`.
- **Likely score effect:** **Low-Medium (0.10–0.20 pt)** in *Proportions, massing and roof* (2.0), *Windows and openings* (slab-to-glazing clearance), and *Consistency across views* (1.0).

---

## Status of `discrepancy_checklist.md` Items (#1–#16)

- **Closed / settled in dossier:** #2 (flat SE storefront, semicircular canopy), #3 (canopy arc beyond GIS ring), #7 (LiDAR shift `dx -2.50, dy -0.50`, IoU 0.959), #9 (interior slabs shifted clear of windows), #15 (Flickr `49472634441` is SE, not west), #16 (`www.cs.purdue.edu` PDF host).
- **Open / estimated (`E`) — tracked in Gaps 1–8 above:** #1 (SE pavilion width vs GIS box 46–49 → Gap 4), #4 (west porch & SW vestibule detail → Gap 1), #5 (GIS north low projection → Gap 3), #6 (north vestibule detail → Gap 3), #8 (rooftop raised block detail → Gap 7), #10 (Commons parapet/curtain top → Gap 5), #11 (L3 Lounge 3114 wall vs wedge 51 → Gap 7), #12 (west PW width 1.08 m vs 1.83 m plan symbol → Gap 1), #13 (east L1 4.57 m module → Gap 5), #14 (no north/west/roof photos → Gaps 1, 3, 7).
