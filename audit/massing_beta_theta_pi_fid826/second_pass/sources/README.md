# Source Log & Verification Notes — `massing_beta_theta_pi_fid826`

- **Building:** Beta Theta Pi Fraternity — Beta Mu Chapter
- **Address:** 150 Littleton St, West Lafayette, IN 47906
- **GIS Feature:** Purdue University ArcGIS `BuildingShapesZip4` Layer 0, `FID = 826`, `BUILDING_N = "Beta Theta Pi"`
- **Baseline Snapshot:** `audit/massing_beta_theta_pi_fid826/second_pass/baseline/baseline.blend` (exact untouched backup prior to `revision_r01`)

## Source Inventory

| Source | Type | Key Facts Extracted |
|---|---|---|
| `baseline.blend` & `build_beta_theta_pi_fid826.py` | Baseline GIS/Photo Asset | Exact 19-vertex CCW campus-world footprint (`X=[806.137, 827.110]`, `Y=[-417.268, -375.652]`, `Z=[-0.12, 15.0]`), `THETA = -19.3596°` aligned to Littleton St; warm red-brown brick, charcoal slate roof, pale Indiana limestone 3-story stacked arched bay, central brick front gable (`15.0 m`), arched stone entry portal w/ 13 voussoirs & Beta Mu shield, gabled West wing dormers, cream multi-pane sashes. |
| `purduebeta.com` | Chapter Official History | Beta Mu chapter house at 150 Littleton St built 1927, celebrating 100-year centennial in 2027; historic brick & limestone chapter house with periodic interior capital renovations (formal parlor, fireplace, dining hall, study rooms, bedrooms). |
| `beta.org` | National Fraternity Record | 150 Littleton St, West Lafayette, IN 47906; built 1927; 4 floors (including basement); ~62 undergraduate residence capacity; full in-house meal plan / commercial kitchen & dining hall, chapter room, study areas. |
| `purdue.edu` / BoilerLink | University Directory | Confirms East side of Littleton Street in Chauncey Village / Greek corridor (`40.4238° N, 86.9041° W`), WNW street frontage facing Littleton St. |

## Geometry & Coordinate Verification
- Exact 19-vertex outer polygon preserved verbatim from `baseline.blend` (`BetaThetaPi_GIS_826_exact_perimeter_walls`), total footprint area `357.93 m²`.
- All exterior walls built along the exact 19 GIS segments (`WALL_T = 0.34 m`) with mitered corners and `Z_BASE = -0.12 m` to `Z_EAVE = 9.40 m`, rising to `Z_PEAK = 15.00 m` at the central West Tudor gable.
- All interior floors (`1F`, `2F`, `3F`) and enclosed attic alcoves are strictly enclosed inside the GIS polygon and roof envelope with zero protruding vertices and zero blocked exterior glazing.
