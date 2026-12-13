# Zeta Tau Alpha · 118 Waldron Street · second pass r02

Builder assessment only, with a requested 7/10 target on each side. No independent acceptance. [r01](../review_r01/result.json) remains the last independent result. The revised asset is modular/buildings/zeta_tau_alpha.blend. Its collection retains the older ID Asset_massing_zeta_tau_alpha_af8a443.

## Evidence and scope

The [chapter photo](../../../zeta_tau_alpha/official_2022_centennial_house_photo.jpg) supports the brick, shuttered sash, lettering and white portico. The [April street view](../revision_r01/source_street_2026.jpg) shows the broad facade, planting, benches, multi-part ground window and dormered roof. The [r01 review](../review_r01/review.md) describes the public tour at 0–4, 12, 16–32, 36–40, 44–48 and 52–60 seconds. I used those recorded observations, without direct frame matching. The [chapter recruitment page](https://zetataualpha-purdueuniversity.weebly.com/recruitment.html) also mentions laundry and sleeping options.

The room designs are illustrative. The tour notes support a lounge with a fireplace, dining beams, Gold Room, study, bedroom and corridor. Colors, furnishing selections, room adjacency, stair position, residential capacity and floor assignments are estimates. The rear service layout, the dormer count, the connection to the courtyard and the exact roof pitches remain uncertain. The model uses the previous asset's local coordinates and 14 perimeter vertices. No campus placement or master work was performed.

## Reproduction

With Blender 5.3.1 in factory-startup background mode, open the r01 asset from commit e0ee3c3 and run build.py to produce candidate.blend beside the script. The input hash is checked. The builder reuses general geometry and furniture routines from the Kappa Delta r02 builder. Review the resulting file in separate clean processes with render.py and floors.py. The 15 four-sample Cycles views use temporary lighting, a neutral ground and approximate perspectives. The three Workbench sections clip at 2.15 m above each floor. They omit upper stair portions, and roof surfaces can appear outside the inset loft. The model has no external dependencies on those review rigs.

The [reopen probe](probe.json) records Blender 5.3.1, SHA-256 `deca5627e223f77b2dbaab9812bd6dedbd82a886365448a658d1ecdb1c5fbbc4`, 870 objects including 531 in the interior collection, minimum Z 0 m, no mesh validation corrections, no linked libraries, and no unpacked file images. All three sampled portico rays struck glazing without intersecting the brick or plaster layers. This check covers the sampled openings only.

## Solo visual grading

The following estimates use the same weights as r01. These grades assess the modeled interpretation. The evidence cannot establish an as-built floor plan.

| Exterior | Points | Observations |
|---|---:|---|
| Openings | 2.25/3 | Front and portal show recessed three-column sash grids, paired shutters, a wider ground bay and three glazed openings under the portico. The wall jog affects the outer bay spacing. Exact muntin counts and side rhythm remain uncertain. |
| Signature details | 2.1/2.5 | Four columns, capitals, serif ZTA, stepped cornice, white door, divided transom, lantern and benches read in the approach view. Letter weight and doorway proportions are approximate. |
| Form and roof | 1.4/2 | The roof view shows a continuous central hip, wing, return and five dormers. The precise valley layout and dormer count are unconfirmed. |
| Materials and depth | 1.1/1.5 | Variegated masonry, shingle courses, window reveals and trim give relief. Some sill and shutter details remain simplified. |
| Whole building | 0.5/1 | Rear and west views show the jogs and service openings. The unseen elevations rely on repeated bays and lack a verified courtyard treatment. |
| **Exterior** | **7.35/10** | |

| Interior | Points | Observations |
|---|---:|---|
| Plan and rooms | 2.05/3 | Three cuts show distinct enclosed common spaces, residential bays, support rooms and an inset loft. Room dimensions and locations are estimated and support areas are sparse. |
| Circulation | 1.55/2 | Foyer and stair views show aligned casing openings, two return flights per level, rails and cut slabs. No measured circulation plan or clearance certification. |
| Identifiable spaces | 1.65/2 | Lounge, beamed dining hall, study, Gold Room and bedroom have distinct furniture and architectural features. The comparison uses tour notes, without camera registration. |
| Finishes | 1.5/2 | Mantel and log hearth, built-ins, paneling, warm metal, reading lamps and textiles are visible. Repeated furniture, bare walls and generic service fixtures limit fidelity. |
| Coverage | 0.25/1 | Selective tour descriptions and chapter information give limited support for private spaces or later changes. |
| **Interior** | **7.0/10** | |
