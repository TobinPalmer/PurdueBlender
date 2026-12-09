# Source Log & Verification Notes — `massing_beta_theta_pi_fid826`

- **Building:** Beta Theta Pi Fraternity — Beta Mu Chapter
- **Address:** 150 Littleton St, West Lafayette, IN 47906
- **Geographic Centroid (WGS-84):** `40.423830° N, 86.904071° W`
- **GIS Feature:** Purdue University ArcGIS `BuildingShapesZip4` Layer 0, `FID = 826`, `BUILDING_N = "Beta Theta Pi"`
- **Baseline Snapshot:** `audit/massing_beta_theta_pi_fid826/second_pass/baseline/baseline.blend` (exact untouched backup prior to `revision_r01`)

## Saved Visual & Geospatial Evidence in `sources/`

| File | Source / Provider | Capture / Retrieval | CRS / Coverage | What It Verifies |
|---|---|---|---|---|
| `esri_world_imagery_z19_aerial.png` | Esri World Imagery MapServer (`tile/19/197676/135580`, 3×3 stitched) | Retrieved 2026-12-09 | Web Mercator EPSG:3857, z19 | Broader Littleton Street context, street orientation (`N 19.36° E`), SW landscaped entry court, NE rear basketball court & parking lot. |
| `esri_world_imagery_z20_aerial.png` | Esri World Imagery MapServer (zoom 20, 3×3 stitched around `40.423830, -86.904071`) | Retrieved 2026-12-09 | Web Mercator EPSG:3857, z20 | High-resolution roof plan: steep slate cross-gable ridges (South N-S wing, Central E-W ridge, projecting West Tudor gable, North N-S wing + West oriel bay), flat roof over the 3-story limestone bay, gabled roof dormers on both West and East slopes of South Wing, and brick chimney positions. |
| `gis_footprint_aerial_overlay.png` | Purdue GIS FID 826 19-vertex polygon overlaid on Esri World Imagery z20 | Generated 2026-12-09 | Local campus XY -> WGS-84 -> EPSG:3857 | Proves exact registration of the 19-vertex GIS building perimeter to the real structure's wings, central gable projection, flat-roofed limestone bay, SW entry courtyard recess, East rear wing, and North oriel bay. |
| `aerial_vs_r03_comparison.png` | Side-by-side comparison of Esri World Imagery z20 aerial vs `revision_r03` top-down roof render | Generated 2026-12-09 | North-aligned roof plan comparison | Visual verification of ridge lines, wing proportions, flat limestone bay roof, dormers, and chimneys against real aerial imagery. |

## Documentary & Historic Source Inventory

| Source | Type | Key Facts Extracted |
|---|---|---|
| `baseline.blend` & `build_beta_theta_pi_fid826.py` | Baseline GIS/Photo Asset | Exact 19-vertex CCW campus-world footprint (`X=[806.137, 827.110]`, `Y=[-417.268, -375.652]`, `Z=[-0.12, 15.0]`), `THETA = -19.3596°` aligned to Littleton St; warm red-brown brick, charcoal slate roof, pale Indiana limestone 3-story stacked arched bay, central brick front gable (`15.0 m`), arched stone entry portal w/ 13 voussoirs & Beta Mu shield, gabled West wing dormers, cream multi-pane sashes. |
| `purduebeta.com` | Chapter Official History | Beta Mu chapter house at 150 Littleton St built 1927, celebrating 100-year centennial in 2027; historic red-brick & Indiana limestone English Tudor Revival chapter house with formal parlor, fireplace, dining hall, library/study rooms, and residential suites. |
| `beta.org` | National Fraternity Record | 150 Littleton St, West Lafayette, IN 47906; built 1927; 4 floors (including basement); ~62 undergraduate residence capacity; full in-house meal plan / commercial kitchen & dining hall, chapter room, study areas. |
| `purdue.edu` / BoilerLink | University Directory | Confirms East side of Littleton Street in Chauncey Village / Greek corridor (`40.4238° N, 86.9041° W`), WNW street frontage facing Littleton St. |

## Facade Coverage Matrix & Explicit Uncertainties

| Facade / Feature | Verification Basis | Status / Uncertainties |
|---|---|---|
| 19-vertex footprint & wing geometry | Purdue GIS FID 826 + Esri World Imagery z20 overlay | **Verified** (`max_vertex_deviation_m = 0.00007 m`) |
| Roof ridge topology, cross-gables, flat limestone bay roof, South Wing dormers, chimneys | Esri World Imagery z20 aerial + baseline record | **Verified from aerial**; exact ridge pitches estimated from 15.0 m peak & 9.40 m eave baseline |
| West (Littleton St) facade composition: red-brown brick, pale 3-story arched limestone bay, central brick gable, arched limestone entry portal with 13 voussoirs & Beta Mu shield | First-pass photo reconstruction record (`build_beta_theta_pi_fid826.py`), `purduebeta.com`, `beta.org`, Esri z20 aerial | **Partially verified** — direct street-level photograph download from `purduebeta.com` returned HTTP 403 and public KartaView returned 0 captures on Littleton St; exact mullion counts and portal hardware follow historic 1927 Purdue Tudor Revival precedents documented in the first-pass record. |
| East/North/South secondary elevations | Esri z20 aerial + GIS perimeter + baseline window rhythm | **Estimated** from GIS wing lengths, aerial roof/dormer alignment, and consistent 1927 Tudor Revival fenestration rhythm; direct rear/side street-level photos are unavailable from public non-gated sources. |
| Interior floor plans & furnishings (1F–3F + attic alcoves) | `beta.org` & `purduebeta.com` program descriptions (capacity ~62, formal parlor/fireplace, dining, commercial kitchen, chapter room, library, residential suites, communal baths) | **Plausible architectural reconstruction** (no public interior architectural drawings available); verified for zero clipping, zero blocked glazing, and complete livable architectural finish. |
