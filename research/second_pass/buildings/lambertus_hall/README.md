# 10. Lambertus Hall exterior research

Research collected **October 29, 2026**, stable ID `lambertus_hall`, asset `modular/buildings/lambertus_hall.blend`, second-pass owner **Rossen**. First-pass grade **8.0/10** and estimated-height history are preserved; they are not new exterior evidence. **Focused research package prepared with major explicit gaps; no model changed or accepted.** The user requested useful depth with bounded time per building, so unresolved views remain documented while the queue advances.

## Identity, era and the connected-building boundary

[Purdue Polytechnic](https://old.polytechnic.purdue.edu/dudley-hall-and-lambertus-hall) / [snapshot](sources/purdue_polytechnic_complex.html) identifies two connected halls in the Gateway Complex, opened to students in spring **2023**, replacing Nuclear Engineering and Michael Golden facilities. [Ennead's architect page](https://ennead.com/work/purdue-university-dudley-and-lambertus-hall/) / [snapshot](sources/ennead_project.html) describes the contemporary brick/curtainwall design and gives a 2022 project year. Keep design/completion/opening milestones separate; the photographs, not the former site buildings, establish the completed exterior.

The [Purdue GIS feature](sources/purdue_footprint.json) is **FID433, LMBS, Lambertus Hall, building1813**, **363 N Grant St.**, EPSG:4326. **LAMB is Lambert Fieldhouse, a different building; Lambertus is LMBS.** Adjacent **FID432, DUDL, building1812** is Dudley Hall, a separate queued asset despite the common address and connected architecture. GIS zero floor/extrusion fields are unfilled inventory attributes, not a zero-height building. The prior asset's 16 m estimated height has not been independently verified by this research.

[Boundary analysis](boundary_analysis.json) / [north-up footprint plan](boundary_plan.png) compares the actual cached source rings in EPSG:26916: Lambertus is the northern north–south bar; Dudley is the southern arm extending east. Their inventory polygons touch with **zero area overlap**. Derived plan areas are approximately **1,701.7 m² Lambertus** and **2,501.2 m² Dudley**. These are ground-plan polygon areas, not gross floor area or certified new measurements. Raw source hash and method are retained. These boundaries do not independently resolve every shared glazing/roof/entry/structure ownership decision. Do not copy the whole complex into both assets.

## Sources, actual inspection and camera coverage

[Acquisition index](sources/reference_download_index.json), [site-data index](sources/site_download_index.json) and [context/rejection records](sources/context_download_index.json) preserve URLs, provider credits, dates and hashes. Camera heights/metric distances are unknown unless explicitly stated. Publication/upload/retrieval dates do not automatically date an exposure.

| ID / local evidence | Position and source era | Observations and limits |
| --- | --- | --- |
| L01 — [Ennead exterior 0007](sources/ennead_exterior_0007.jpg) | Ground-level near/frontal view of the shared west entrance/hinge, with Lambertus-labelled brick at image left; source upload path May 2023, capture date unknown | Pale projecting upper box, narrow vertical glazing bays, recessed lower entry, brick/name lettering and projecting horizontal screen. Tight framing does not cover all Lambertus faces or settle shared-element ownership. |
| L02 — [Purdue dedication-day exterior](sources/purdue_dedication_2023.jpg) | Independent wider ground oblique looking along the west facade toward the shared southwest hinge; source caption identifies dedication day in spring 2023 | Repeated brick/glazing fields, deeper screen return, entrance and terraces. **Purdue University / John O'Malley** credit retained. Context and view inference use the GIS/site plan; no surveyed camera. |
| L03 — [World Imagery overhead](sources/aerial_world_imagery.png) / [export metadata](sources/aerial_export.json) | Orthographic north-up; actual capture date unknown | Constructed L-shaped complex, black/gray flat roof zones, white-roof neighboring Knoy, roof equipment and terraces. Current complex is visibly present, but no exact capture-year claim. |
| C01 — [Northwestern Avenue context, August 2025](sources/maps_northeast_context_2025.png) / [metadata](sources/maps_northeast_context_2025.txt) | Google camera **40.428378, -86.9109188**, pano `G5bZLxps9feaLCr20KxHRA`, looking southwest | Foreground brick mass/trees obstruct a decisive Lambertus face identification; retain only as limited site context, **not** an accepted complete north/east elevation or window-count reference. |
| Rejected 2017 north attempt | [Metadata](sources/maps_north_rejected_2017_preconstruction.txt), Google camera40.427955,-86.912084 | Shows older low brick buildings before the new complex existed; excluded from finished Lambertus coverage. No current facade facts are taken from it. |

Ennead's project credits photographers **Jeff Goldberg/Esto and Aislinn Weidele**; individual-image allocation is unresolved. Retain both credits and original provider rights; no open texture/republication license is inferred. L01 and L02 are distinct camera framings/positions but show the same broad entrance side, not opposite elevations.

Five other downloaded Ennead photographs were inspected and classified as **interiors**: [5729](sources/ennead_5729.jpg), [4872](sources/ennead_4872.jpg), [4994](sources/ennead_4994.jpg), [6919](sources/ennead_6919.jpg), [6866](sources/ennead_6866.jpg). They are not five extra exterior viewpoints. The 5729 interior view can support the exterior screen's stand-off/strip relationship through the window, but its exact wing/face registration is incomplete. Lab cranes, furniture, interior glazing and yellow finishes must not be copied onto the exterior.

## Architect drawings, massing and proposed-versus-real imagery

[BSA's project story](sources/bsa_project_story.pdf), [original PDF](https://www.bsadesign.com/wp-content/uploads/2023/02/03590127.00A-Dudley-Hall-and-Lambertus-Hall-Project-Story.pdf), contains **12 PDF pages**, with a November 2022 project date in its details and a 2022 publication credit. Text was extracted throughout; pages **1, 2, 4 and 5** were rendered and visually inspected. The cover/early exterior scenes are **architectural renderings**, not additional real-camera evidence. Page 4 is a district/predecessor-site diagram; page 5 supplies a north arrow and proposed site/entry/landscape layout. Its role is interpreting orientation and relationships, not proving every rendered fin, window, tree or bench was built.

The connected complex combines plain brick bars, tall glazed lab/commons areas, a pale projecting entrance volume and an extensive reddish horizontal screen. Different parts have different floor/high-bay relationships. A five-story description for the entire complex does not independently establish that all of the Lambertus bar has five identical occupied levels. Site plan and current aerial are useful for registration; a dimensioned as-built floor/elevation set and a reliable current height source remain missing.

## Partial facade/opening and detail schedule

Use **the Lambertus lettering on the brick left of the shared entrance** in L01/L02 as a reproducible anchor. This schedule separates Lambertus's observed west brick/glazing family from the shared hinge whose precise asset ownership is unresolved.

| Zone | Actually observed arrangement | Depth/material and remaining uncertainty |
| --- | --- | --- |
| LM-W / west brick fields | At least three tall glazing assemblies framed/separated by projecting brick zones are visible along the Lambertus-labelled bar in L02; shorter ribbon-like lights occur above | Keep tall lab/commons glazing and short upper strips as distinct families. Perspective/crop and unclear floor breaks prevent a complete per-floor bay/pane count. |
| LM-NAME | Individual **LAMBERTUS HALL** letters on brick beside entrance hinge | Raised/light metal-looking letters, different scale from the shared entry name. Exact font/letter dimensions unmeasured. |
| SH-BOX / upper entrance volume | Pale rectangular projecting cladding wraps a tall glazed field; nine narrow vertical glass columns are visible across the clear L01 front field | Horizontal members and darker interstory/spandrel zones divide glass; don't treat it as nine undivided blue strips. Thin projecting top edge, deep underside and horizontal panel joints matter. Shared-volume ownership is unresolved. |
| SH-ENTRY / lower shared approach | Recessed dark/glazed entry under the projecting upper volume; sign reads **DUDLEY & LAMBERTUS HALLS** | Ground curtainwall, transoms, door groups, ceiling/soffit depth and corner returns differ from upper glazing. People/reflections hide full door-leaf details. |
| SH-SCREEN / hinge return | Closely spaced reddish horizontal strips stand forward of dark curtainwall, turning at a corner with slender vertical supports | L01/L02 show real gaps, stand-off and depth. Exact strip count, spacing, material specification and ownership are unverified. Not a flat striped texture or solid brick wall. |
| LM-N / north end | GIS/roof outline, proposed site plan and limited distant street context | No accepted current close frontal sequence or complete north entrance/window schedule. Do not infer blankness from the obstructed context frame. |
| LM-E / inner/east side | Inventory outline, current overhead and connected-site relationships | Full glass/solid/service-door distribution, vent and loading layout remain unverified. Interior gallery pictures are not a substitute for this elevation. |
| LM-S / attachment | Lambertus touches Dudley's inventory polygon at the southern end; photos show the common hinge nearby | Resolve shared circulation, roof and facade ownership before building both assets. Avoid duplicated shared curtainwall or a seam through one entrance. |
| Roof | Flat gray/black membrane planes, raised enclosures/ducts and parapet edges visible overhead | Exact heights, mechanical types/current arrangement and inner roof junctions not measured. Neighboring pale/white roof belongs to separate context; no generic campus red tile roof. |

## Material and color matching

Compare L01's clearer frontal daylight with L02's warmer wide daylight and the overhead for roof-only context. Brick is warm orange/red-brown with fine light mortar; pale cladding has staggered horizontal joints and edge depth; mullions are dark charcoal, glass is reflective gray/blue and the screen is reddish/terracotta-toned. Ennead describes a terracotta-shaded curtainwall, but that wording does not prove every screen member is fired ceramic rather than metal. Physical product/finish specifications, calibrated color targets and measured roughness are unavailable.

Keep glazing, opaque spandrels, pale cladding, brick/mortar, screen strips, fascia/soffit and roof membrane distinct. Reflected clouds, artificial interior lights and shadows under the cantilever are not base-material colors. Screens must cast their own shadows through visible gaps. The architect's interiors have unrelated finishes and should not drive exterior color matching.

## LiDAR availability and the temporal mismatch

The [state delivery query](sources/lidar_delivery_tiles.json) selects **in2018_30001885_12**, **April 20, 2018**, with [actual COPC metadata](sources/in2018_30001885_12.copc.metadata.json) and [request/availability summary](sources/lidar_crop_summary.json). This predates demolition/construction of the completed 2022/2023 complex. **It is not usable as Lambertus's finished roof/eave/height measurement.** No building-height percentiles or new point crop are claimed. Retaining a metadata lead is different from downloading or inspecting the cloud.

The same source tile's native compound CRS is NAD83(HARN) / Indiana West (ftUS) plus NAVD88 height, Geoid12B (ftUS), with US-survey-foot coordinates; source WKT/metadata and the shared [elevation-data notes](../../shared/lidar/) retain provenance. Any future measured use must verify actual header CRS/units and the building's existence at acquisition. A newer local dataset, dated survey or as-built elevation is required for current geometry. The checked date-index result does not prove that no newer data exists elsewhere.

## Construction brief, coverage gaps and queue handoff

When later authorized to build: preserve stable asset placement; use FID433 for Lambertus and coordinate the FID432/shared boundary separately; establish the actual bar/parapet/high-bay levels from current evidence; lay out distinct tall west glazing and shorter upper strips; fit brick projections and named signage; then resolve the shared pale cantilever, entrance and deep horizontal screen before adding them to either asset. Current finished photographs take priority over BSA's presentation renderings and demolished predecessor images.

Priority follow-ups are real north/east/service views, more positions/heights along the west bar, exact per-floor opening and screen counts, measured roof/level/section dimensions, and shared-hinge ownership. Public architect/institutional sources and two panorama locations were checked in this bounded pass; incomplete coverage is explicit. This package is not demonstrated ready for exact whole-building modeling or independent 9.9 acceptance. **Advance to rank 11, Beering Hall**, carrying these targeted gaps forward rather than spending excessive time on one source.


## Second pass next30 (2026-12-07): evidence and construction schedule

Written by the Rossen second-pass agent for the exterior-and-interior upgrade (brief `audit/second_pass_rossen_next30/AGENT_BRIEF.md`). Where this section and the October partial schedule above disagree, this section wins. Interior detail is in [interior_layout.md](interior_layout.md). Sources are listed in `audit/lambertus_hall/second_pass/reference_index.json`, with downscaled snapshots in `audit/lambertus_hall/second_pass/sources/`. See also [coverage_matrix.md](coverage_matrix.md), [viewpoint_log.json](viewpoint_log.json) and [discrepancy_checklist.md](discrepancy_checklist.md).

**Measured** means taken from the Purdue GIS ring (FID 433) or scaled from the BSA floor-plan graphics (±0.3 m). **Estimated** means taken from photo proportions, shadow length or building-type convention (±0.5 m for levels; more where stated).

### New evidence in this pass

- **BSA floor plans.** The BSA project-story PDF (already in `sources/bsa_project_story.pdf`) embeds coloured plan graphics: image objects 79, 80, 81, 82, 85 and 86 are the basement and levels 1–5. Extracted in the cache; downscaled copies are in the audit `sources/` folder. They scale onto the GIS ring to within about ±0.3 m, and they are the main new evidence for the opening rhythm on every face and for the interior.
- **Aerial.** Esri World Imagery z20 tiles, stitched with the GIS ring overlaid (`aerial20_ring.jpg`). Used for roof equipment, parapet and shadow length.
- **Photos.** 31 public photos and renderings from Ennead (photos credited to Jeff Goldberg/Esto and Aislinn Weidele), BSA LifeStructures, SAFTI First and Brickworks Supply. Photos cover the west face (oblique) and the interior. The Brickworks images are design renderings and count as design intent only.
- **Purdue Building Emergency Plan page (DUDL/LMBS).** Confirms a basement level.
- **Not found.** No public photo of the **north** or **east** face was found, after searching Wikimedia Commons, Flickr, Ennead, BSA, Purdue News and general web search. Those faces are therefore plan-derived: opening positions are measured from the plans, heights are estimated. Brickworks rendering "a" (from the south-east over Dudley) supports the east-face design intent: three stepped brick blocks with grids of punched windows.

### Plan calibration (measured)

Scale: 14.567 px per metre, found by matching the plan wall lengths to the GIS ring. Mapping:

- `local_x = -4.2 + (px - wall_x) / 14.567`
- `local_y = 11.325 - (py - 386.5 - off) / 14.567`

`wall_x` and `off` are per sheet (B 249/+34, C 130/−11, D 142/0, E 528/−33, F 172/−24; A wall 224). Crops are reproducible with `audit/lambertus_hall/second_pass/tools/plan_strip.py`. Wall and notch positions on the plans fall within ±0.3 m of the GIS ring.

### Massing (measured footprint, estimated heights)

- **Footprint.** FID 433 ring: 39 vertices, 1,702 m². A bar about 26 × 68 m, long axis north–south.
  - Each long face is split into three brick segments by two 4.5 m-long notches. West notches are 1.4 m deep; east notches are 1.9 m (north) and 3.1 m (south) deep.
  - A double-height vestibule and meeting-room projection sits at the north-west (x −2.33..8.39, y 32.80..35.70); see the north facade section.
- **South side.** It abuts Dudley Hall's hinge. Dudley's polygon (FID 432) includes a 4.5 m strip at x −2.95..21.12, y −34.1..−38.7, which holds the atrium, the yellow feature stair and the glass bridge. Lambertus therefore has **no exterior south facade**: its south side is a party wall, modelled as plain brick with no Dudley geometry.
- **Levels** (estimated, ±0.5 m):

  | Level | Floor (m) | Basis |
  | --- | --- | --- |
  | Basement | ≈ −4.5 | BEP page and plan A; not modelled (below grade) |
  | L1 | 0 | grade |
  | L2 | 4.4 | west L1 storefront head ≈ 4.1 plus a heavy transom |
  | L3 | 8.4 | transom and spandrel line in the tall bay |
  | L4 | 12.4 | transom and spandrel line in the tall bay |
  | L5 | 16.2 | brick band 15.1–16.7 hides the slab |
  | Roof | 20.3 | top of the L5 ribbon at ≈ 19.2 plus structure |
  | Parapet top | 21.5 | dark metal coping |

- **Height check.** The z20 aerial shadow falls about 7.2 m north of the north wall, which gives 21–23 m for the sun angle. Photo proportions (Ennead 0007, dedication photo) agree with about 21.5 m. The first pass used 16 m, which is too low for 5 storeys.

### West facade (facing the Engineering Mall; photos and plans)

Three brick segments: N (y 13.6..32.8), M (y −10.3..9.1) and S (y −34.2..−14.8).

- **Notches.** Between the segments are 1.4 m-deep notch slots (y 9.1..13.6 and −14.8..−10.3). Each notch back wall is a full-height dark glazed slot.
- **Glazed bays.** Each segment has one tall glazed bay, recessed about 0.5 m behind the brick face (glazing line x ≈ −3.65), with a mid-bay column:

  | Segment | Bay y range (measured) | Width | Lites per row | Mid-bay column y |
  | --- | --- | --- | --- | --- |
  | N | 21.5..32.4 | 10.9 m | 7 | 26.3 |
  | M | −2.4..8.3 | 10.7 m | 7 | 2.3 |
  | S | −26.7..−15.4 | 11.3 m | 8 | −22.2 |

- **Brick piers.** A solid brick pier sits south of each bay and houses a shaft about 1.4 m deep:
  - N: y 13.6..21.5
  - M: y −10.3..−2.4
  - S: y −34.2..−26.7

  The north returns at the bay ends are 0.5–0.75 m.
- **Vertical composition** (estimated heights; the same in all three bays):

  | Band | Height (m) | Description |
  | --- | --- | --- |
  | L1 storefront | 0.45–4.1 | 5 wider lites × 3 rows (2 transoms); heavy transom 4.1–4.4 |
  | Tall bay | 4.4–15.1 | spans L2–L4; dark vertical mullion fins about 0.10 m wide × 0.15 m deep; thin transoms at 6.4, 8.4, 10.4 and 12.4; dark spandrel bands at the 8.4 and 12.4 slab edges |
  | Brick band | 15.1–16.7 | hides the L5 slab |
  | L5 ribbon | 16.7–19.2 | same width and lite count as the bay below |
  | Brick | 19.2–21.5 | up to the parapet, with dark coping |

- **Signage.** Raised metal letters "LAMBERTUS HALL" on the S pier near its south end (next to the hinge): about 0.25–0.3 m tall, about 3.6 m long, centred about 2.4 m above grade (photo estimate 2.0–2.6 m; Ennead 0007).
- **Brick and frames.** Warm red modular brick in running bond with dark flashed units (Glen-Gery 160-M per Brickworks). Frames and fins are dark bronze/black. Interior lights and furniture show faintly through the glass.

### North facade (plan-derived; no photo)

- **NW projection** (x −2.33..8.39, y 32.80..35.70). **Double height:** roof ≈ 8.2 m, parapet ≈ 8.9 m (estimated, ±0.7 m).
  - *Corrected in r01.* The earlier reading (one storey, roof ≈ 5.6 m, with a skylight) was wrong. Plan D (L3) draws the projection's roof, with crickets and two drains; plan C (L2) shows no roof over it. The roof therefore lies between the L2 and L3 plan cut heights.
  - A meeting room at x −2.3..2.5 (plan B: a table for eight).
  - A glass vestibule at x ≈ 2.5..8.4, with two pairs of double doors on the north face (x ≈ 3.1..7.1) and an inner pair in the main north wall.
  - Both north fronts are glazed (thin curtain-wall lines on plan B). The west and east ends are solid (thick walls on plan B).
  - Plan C draws a striped strip at x ≈ 2.3..5.8 inside the projection outline. Its meaning is unclear (skylight, louvres or a slatted ceiling). It is not modelled; the roof is plain membrane.
- **Main north wall above the vestibule** (measured positions):

  | Element | x range | Notes |
  | --- | --- | --- |
  | Brick corner | −4.3..−2.3 | |
  | Glazed band | −2.3..8.3 | 7 lites at about 1.53 m. Treated like the west bays: tall bay L2–L4 plus L5 ribbon (estimate); the L2 lobby void sits behind it |
  | Brick pier | 8.3..12.6 | |
  | Glazed slot | 12.6..15.7 | 2 lites, at the corridor end; L1 door near x 15.4 |
  | Brick NE stair core | 15.8..20.6 | stair inside at x 16.3..20.1, y 26.0..32.2 |

### East facade (plan positions measured; heights estimated)

Punched windows on a regular pier rhythm on every floor. Piers are about 1.0 m; windows are about 1.9–2.1 m wide on a 3.0–3.2 m module.

- **N segment** (x 20.6): windows at y 14.5–16.6, 17.5–19.8, 21.0–22.7 and 23.6–25.6 (4 per floor). The stair core is solid at y 26–30, with a stair window at y 30–31.8.
- **M segment** (x 21.9): 6 windows per floor, centred at about y 7.3, 4.1, 0.85, −2.3, −5.2 and −8.2.
  - At L1 a service/loading room has an east door at about y −3..2.5, under a canopy (x 21.9..24.6, y −3.8..3.3; dashed on plan B, drawn as a roof on plan C).
  - Four bollards stand at x 22.4–23, y −4.5..−6.5.
- **S segment** (x 21.5): 6 windows per floor, between piers at y −15.0, −18.5, −21.6, −24.8, −28.0, −31.2 and −34.
- **Window heights** (estimated):
  - L1: sill 0.75, head 3.6
  - L2–L4: sill at floor + 0.7, head at floor + 3.1
  - L5: about 16.8–19.2 (aligned with the west ribbon)
- **East notches** (1.9 m and 3.1 m deep): modelled as recessed full-height glazed slots like the west (estimate; small rooms sit inside them at L4/L5).

### Roof (aerial z20, corrected for relief displacement)

The aerial leans the roof about 2–3 m east of the footprint (the west-facade brick is visible), so roof-feature x values are corrected by about −3 m.

- Dark membrane with pale cricket and valley lines (diamond pattern).
- A north–south exhaust duct (≈ 0.7 m diameter) on low supports near x ≈ −0.5, running from y ≈ 22 to the south edge.
- A cluster of 4–6 exhaust fans or stacks at about x −1..4, y 21..26.
- A pale-topped rooftop unit about 8 × 5 × 2.4 m at about x 1..10, y −32..−24.
- A small box or penthouse at the south-east corner (x 18..21, y −34..−31).
- Parapet around the perimeter with dark coping.

### Materials and colours

| Element | Evidence | Colour / finish |
| --- | --- | --- |
| Brick | Ennead 0007, dedication photo, Brickworks 160-M | warm red-brown, varied, some dark flashed units; light-grey mortar |
| Mullions, fins, coping | photos | dark bronze/black, low gloss |
| Glass | photos | neutral-grey reflective, showing interiors faintly |
| Roof membrane | aerial | dark grey with pale crickets |
| Canopy, doors | plans | dark metal (estimate) |

### Measured versus estimated

| Item | Status |
| --- | --- |
| Footprint, notches, vestibule outline | measured (GIS) |
| Opening positions and widths on all faces | measured (plans, ±0.3 m) |
| Lite counts in the west bays | measured (plans) and photo-checked (dedication photo, Ennead 0007) |
| Floor levels, sills, heads, transoms | estimated (photo proportions; ±0.5 m) |
| Total height 21.5 m | estimated (shadow and photos; ±1 m) |
| North and east elevations | estimated from plans (no photo) |
| Roof equipment | measured position (aerial, lean-corrected, ±1.5 m); heights estimated |
| South party wall | measured (GIS, FID 432/433) |

### Remaining gaps

- No ground-level exterior photo of the north or east face, and no published architectural elevation/section sheets (see the split-research verification below for measured West brick/ortho vertical anchors and verified North/East per-floor schedules).
- Whether the north 7-lite glazed band (`L3–L5`) and east punched windows (`L1–L5`) match the measured West vertical transom/sill heights exactly remains transferred from the West facade + design rendering `zoom_bwa_lmbs`.

---

## Split-research verification and gap closure (2026-12-07)

Added by the Gemini Pro research lead (brief 1.7) in response to modeler `RESEARCH REQUEST 1..7`. Where numbers below refine estimates above, this section is the authority. All new snapshots are in `audit/lambertus_hall/second_pass/sources/` and indexed in `audit/lambertus_hall/second_pass/reference_index.json`.

### 1. Measured vertical datum: parapet, facade bands and floor levels (REQ 2; ±0.12 m)

Querying USGS 3DEP (`tnmaccess.nationalmap.gov`), IndianaMap (`gisdata.in.gov`) and Indiana GIO (`di-ingov.img.arcgis.com`) confirms **no post-2018 LiDAR/DSM** exists over Purdue (latest LPC/1 m DEM is 2017–2018 `in2018_30001885_12`), and no dimensioned section PDF is publicly posted. Instead, **three independent physical measurements** anchor the vertical datum directly:

1. **GIS horizontal pier width on perspective-rectified `ennead_exterior_0007.jpg`** (`ennead_0007_vertical_scale.jpg`): vertical jamb/corner edges of the S brick pier (`x = 203.0 px` to `482.5 px`, width `279.5 px`) converge by `<0.3%` over 5 storeys. Matching to the measured GIS/plan S-pier width (`y = -34.174..-26.70 m` = `7.474 m`) gives **`37.40 px/m` (`0.02674 m/px`)**.
2. **Glen-Gery 160-M modular brick unit metrology** (`brickworks_160m.jpg`, `ennead_0007_vertical_scale.jpg`): standard US Modular brick (`3 courses = 1 stretcher + joint = 8.00 in = 0.2032 m`) measures `7.60 px` per 3 vertical courses (`2.533 px/course`) and `7.60 px` per horizontal stretcher across the S pier (`top`, `mid` and `bottom` strips agree within `1%`), independently giving **`37.40 ± 0.15 px/m`** and confirming 1:1 square pixels with zero vertical tilt distortion.
3. **Differential solar shadow calibration against 2018 LiDAR-measured Knoy Hall** (`indiana_ortho_2023_lmbs.jpg`): in the official **2023 State of Indiana 6-inch leaf-off orthophoto** (`in2023_30001885_06`, public domain; same aerial flight federated in Esri z20), neighboring Knoy Hall's 2018 LiDAR-measured 4-storey roof (`18.73 m`, `knoy_hall` dossier) casts an `11.5 m` north shadow and its `22.40 m` NW tower casts a `13.8 m` north shadow, establishing **`dy_shadow / height = 0.616 ± 0.015`**. Lambertus's main north wall (`base y = 32.80 m`) casts its true north shadow edge to **`y = 46.0 ± 0.2 m`** (`dy = 13.20 m`; the faint line at `y ≈ 40.3 m` is a walkway joint inside the shadow), giving **`H = 13.20 / 0.616 = 21.43 ± 0.45 m`**.

All three methods converge on **`21.44 ± 0.12 m`** (`r01`'s `21.5 m` parapet and `0 / 4.4 / 8.4 / 12.4 / 16.2 / 20.3 m` slabs are already within `0.06–0.23 m` of measured truth):

| Feature on West S Bay & Pier (`ennead_0007_vertical_scale.jpg`) | Pixel `y` | Measured `z` (m) | Notes & `r01` comparison |
| --- | ---: | ---: | --- |
| Base of brick veneer / L1 FFL datum | 1246.0 | **0.00** | Concrete plaza walk `y = 1250`, recessed entry threshold `y ≈ 1238` |
| L1 storefront sill (top of 10-course brick knee wall) | 1221.0 | **0.67** | `r01` 0.45 m (+0.22 m) |
| L1 storefront lower & upper transoms | 1164.0 / 1141.5 | **2.19 / 2.79** | Creates `1.52 m` bottom lite, **`0.60 m` narrow middle transom band**, `1.31 m` top lite (not 3 equal rows) |
| `LAMBERTUS HALL` raised metal letters | 1157.5..1146.5 | **2.37..2.66** | **`0.294 m` (`11.6 in`) tall**, centred `2.51 m`; `local_y = -34.05..-30.42 m` (`3.63 m` long, `0.12 m` from SW corner) |
| L1 storefront head / heavy L1–L2 fascia | 1092.5..1075.0 | **4.10..4.57** | `0.47 m` dark fascia hides **L2 slab (`≈ 4.35–4.40 m`)** |
| Tall bay L2 vision glass & transom | 1075.0..995.5 | **4.57..6.70** | `2.13 m` clear vision height |
| L3 spandrel band (single undivided grey lite) | 995.5..927.5 | **6.70..8.52** | Brick shelf-angle joint at `y = 946` (`8.02 m`); hides **L3 slab (`≈ 8.2–8.4 m`)**; no mid-spandrel transom |
| Tall bay L3 vision glass | 927.5..843.5 | **8.52..10.76** | `2.24 m` clear vision height |
| L4 spandrel band (single undivided grey lite) | 843.5..758.5 | **10.76..13.03** | Brick shelf-angle joint at `y = 791` (`12.17 m`); hides **L4 slab (`≈ 12.2–12.4 m`)** |
| Tall bay L4 vision glass & head lintel | 758.5..684.5 | **13.03..15.01** | `1.98 m` clear vision height (`r01` 15.1 m) |
| L5 brick spandrel band | 684.5..626.5 | **15.01..16.56** | `1.55 m` (`23` brick courses); hides **L5 slab (`≈ 16.0–16.2 m`)** |
| L5 ribbon window (sill, lower transom, head) | 626.5 / 604.5 / 530.5 | **16.56 / 17.15 / 19.13** | `2.57 m` tall; **includes a lower transom at `17.15 m`** (`0.59 m` bottom lite + `1.98 m` upper lite); shelf-angle `19.18 m` |
| Upper brick parapet & dark metal coping | 530.5..456.0..444.0 | **19.13..21.12..21.44** | `0.32 m` coping cap; **parapet top `21.44 ± 0.12 m`**; main roof membrane `≈ 20.3 m` |

### 2. North and East exterior schedules & new sources (REQ 1)

Exhaustive public search (Wikimedia Commons API, Flickr, Purdue News/Today/Sustainable Ops/Polytechnic/IE/NE, F.A. Wilhelm, Ennead, BSA, Brickworks, SAFTI, ACP Pubs) found a third clear SW/W exterior angle (`purdue_leed_2023_ext.jpg`, Sept 2023), the official **2023 State of Indiana 6-inch leaf-off orthophoto** (`indiana_ortho_2023_lmbs.jpg`), the **Purdue IE Level 1 CAD floor plan** (`purdue_ie_l1_cad_plan.jpg`), and confirmed `bsa_n292.jpg` as an **interior-to-exterior photo looking out of Lambertus's East Notch** at Knoy Hall, while confirming no public ground-level photo of the North or East elevation exists.

Cross-checking BSA Plans B–F (`zoom_north_walls.jpg`, `plan_B_cores_canopy_grid.jpg`, `east_N/S` strips) against `purdue_ie_l1_cad_plan.jpg` and `indiana_ortho_2023_lmbs.jpg` establishes exact per-floor counts:

- **North elevation:**
  - **NW double-height projection** (`x = -2.33..8.39, y = 32.80..35.70 m`): `indiana_ortho_2023_lmbs.jpg` confirms a **single continuous flat dark-membrane roof with perimeter metal coping** across the entire projection (`roof ≈ 8.2–8.4 m`, `parapet ≈ 8.85–9.0 m` aligned with the L3 spandrel; no step between meeting room and vestibule, no exterior skylight; Plan C's stripes at `x = 2.5..8.1 m` are interior ceiling baffles over the double-height vestibule). North face (`y = 35.70`) has a 3-lite L1 meeting-room window (`x ≈ -2.0..2.2`) and full-height vestibule curtainwall (`x ≈ 2.5..8.4`) with two pairs of double doors (`x ≈ 3.1..7.1`); west and east return walls are solid brick.
  - **Main north wall** (`y = 32.80 m`): brick corner `x = -4.33..-2.33`; **7-lite glazed band** `x = -2.33..8.33` on **L3–L5** (`10.66 m` wide, ~`1.52 m`/lite matching West M/N bays); brick pier `x = 8.33..12.60`; **2-lite fixed glazed slot** `x = 12.60..15.75` (mid-mullion `x = 14.15`) on **all 5 levels L1–L5** (**correction to line 161 above:** `purdue_ie_l1_cad_plan.jpg` and Plan B prove there is **no exterior north door** at `x ≈ 15.4` — an interior bench sits against those 2 fixed lites on L1, and the adjacent door at `x ≈ 16.0` is the interior stairwell door); solid brick NE stair core `x = 15.75..20.60`.
- **East elevation:**
  - **N segment** (`x = 20.60, y = 13.6..32.8 m`):
    - **L1:** **4 punched windows** (`y = 14.5..16.6, 17.6..19.7, 20.9..22.8, 23.7..25.6`) + **1 outward-swinging single exterior egress door** from the NE stair core at **`y = 30.80..31.85 m`** (not a window on L1).
    - **L2–L5:** **4 punched windows** (same Y) + **1 punched stair window** (`y = 30.0..31.85 m`) = **5 windows/floor**.
  - **East North Notch** (`y = 9.16..13.67 m`, `FID 433` `v16–v17` back wall **`x = 18.754..18.775 m`**, i.e. `1.92 m` west of East N `x = 20.67` and `3.14 m` west of East M `x = 21.91`) & **East South Notch** (`y = -14.73..-10.20 m`, `FID 433` `v20–v21` back wall **`x = 18.844..18.866 m`**, i.e. `3.14 m` west of East M `x = 21.98` and `2.59 m` west of East S `x = 21.46`): **4-lite full-height curtainwall slots placed directly on the `FID 433` notch back-wall line (`x ≈ 18.76 / 18.85 m`, not recessed an extra 0.5 m west)** between running-bond Glen-Gery 160-M brick returns. Confirmed as-built from inside out by `bsa_n292.jpg` (`8.5` modular stretchers = `1.73 m` exposed exterior brick + `~0.15 m` frame = `1.88 m` return from East N `20.67`, matching `18.76 m` and giving `2.10 m` clear interior alcove width from `x = 16.60`; `Plan C` void lines + `bsa_n292` show L1–L2 is double-height inside both east notches, with single-height alcoves on L3–L5; zero exterior doors).
  - **M segment** (`x = 21.90, y = -10.3..9.1 m`):
    - **L1:** **3 punched windows** (`y ≈ -8.9..-7.1`, `3.2..5.0`, `6.3..8.2 m`), **1 wide flush overhead coiling loading door** (`y = -3.20..+0.30 m`, `3.5 m` wide) and **1 outward-swinging single service door** (`y = +0.65..+1.60 m`, `0.95 m` wide) under a **`2.75 × 6.65 m` flat dark-metal canopy** (`x = 21.90..24.65, y = -3.85..+2.80 m`, ortho shadow height **`z ≈ 4.1–4.4 m`**), plus **4 bollards** (`x = 22.4..23.0, y = -6.65..-4.15 m`). *(On L1, the loading wall/doors replace the central 3 windows of the 6-bay grid.)*
    - **L2–L5:** **6 punched windows/floor** (`centres y ≈ -8.2, -5.2, -2.3, +0.85, +4.1, +7.3 m`).
  - **S segment** (`x = 21.50, y = -34.2..-14.8 m`): **6 punched windows/floor on all 5 levels L1–L5** (`y ≈ -33.3..-31.4, -30.2..-28.3, -27.1..-25.2, -23.9..-22.0, -20.8..-18.9, -17.6..-15.7 m`; zero exterior doors).

### 3. Measured roof equipment positions and heights (REQ 4; ±0.35 m)

Matching all four main parapet edges against the `FID 433` ground ring on `indiana_ortho_2023_lmbs.jpg` (`0.152 m` native pixel) and `tiles20` (`0.114 m/px`) gives an exact main-roof relief displacement of **`(dx_lean, dy_lean) = (+2.50 m, +0.40 m)`** (`+0.117 m E, +0.019 m N` per metre of height `z`). Applying that lean correction and the Knoy-calibrated solar shadow factor (`dy_shadow / h = 0.616` above the `z ≈ 20.30 m` roof membrane):

| Rooftop element | Lean-corrected local `x` (m) | Lean-corrected local `y` (m) | Measured height above roof (m) | Top `z` (m) & basis |
| --- | --- | --- | --- | --- |
| **Main N–S exhaust duct trunk** | `−0.40 .. +0.50` (`Ø/w ≈ 0.85`, centre `+0.05`) | `−30.9 .. +21.4` | **1.6–1.9** | `21.9–22.2` (angled NE branch stub `x +0.5..+2.3, y -3.6..-2.2`; two west hoods `x -3.5..-0.4, y -27.9..-25.6`) |
| **North E–W exhaust branch manifold (4 parallel silver ducts/plenums)** | (1) `−3.7..−0.3`<br>(2) `−3.7..+4.9` (longest)<br>(3) `−3.7..+2.3`<br>(4) `−3.7..0.0` | (1) `24.6..25.2`<br>(2) `22.9..23.7`<br>(3) `21.8..22.4`<br>(4) `20.9..21.5` | **1.9–2.5** | `22.2–22.8` (`dy_shadow = 1.2–1.6 m` on roof; 4 horizontal E–W plenums rather than scattered vertical stacks) |
| **South pale-topped RTU** | **`1.35 .. 10.45`** (`9.1 m` E–W) | **`−33.25 .. −27.65`** (`5.6 m` N–S) | **3.0–3.5** | `23.3–23.8` (**corrects earlier `y = -32..-24`**, which included its `3.5 m` dark north curb/shadow; upper-bounded at `z <= 23.9 m` because unseen over `21.44 m` parapet in `ennead_ext_0007`) |
| **SE corner penthouse / box** | **`17.3 .. 21.5`** (flush with E parapet) | **`−34.2 .. −32.0`** (flush with S party wall) | **≈ 1.8** | `≈ 22.1` (`4.2 × 2.2 m`; `dy_shadow ≈ 1.1 m`) |

