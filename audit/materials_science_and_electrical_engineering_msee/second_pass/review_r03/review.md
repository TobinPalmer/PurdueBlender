# Independent Visual Review — Materials Science and Electrical Engineering (MSEE, `r03`)

- **Building:** R12 Materials Science and Electrical Engineering (`materials_science_and_electrical_engineering_msee`)
- **Revision:** `r03`
- **Asset:** `modular/buildings/materials_science_and_electrical_engineering_msee.blend` (1,794,296 bytes, real `.blend` file)
- **Verified SHA-256:** `647e434bb1de4d32979ff3855f3205c49acc62e0d0743999ec196cd712f92a05` (exact match to `status.json`, `r03/builder_log.json`, and `r03/fresh_open_check.json`)
- **Mode:** `exterior_and_interior`
- **Reviewer:** `rev-w1-c` (independent visual review)
- **Reviewed at:** `2026-12-08T16:15:00Z`
- **Exterior Score:** **8.90 / 10.0** (up from `r01` 8.70)
- **Interior Score:** **7.25 / 10.0** (down from `r01` 8.90 due to new coplanar Brown-wall stripe defect and unrendered `r03` interior/cutaway views)
- **Accepted (10.0/10 threshold, both exterior & interior + all gates):** **No (`accepted: false`)**

---

## Gate Summary

| Gate | Result | Notes |
| --- | --- | --- |
| `identity` | **pass** | Exact SHA match on real `.blend` matching `status.json`, `builder_log.json`, and `fresh_open_check.json`. |
| `reference_coverage` | **fail** | SE lower end wall below/SW of EE skybridge still lacks ground-level photo; NE/NW/interior photo references are cache-only; `r03` extra/cutaway/matched renders are incomplete. |
| `no_unresolved_material_discrepancy` | **fail** | Dark vertical coplanar-wall stripes cut directly across the `"Max W. Brown Atrium"` wall; black ceiling bulkhead seam; low `3.60 m` vs calibrated `5.30 m` Brown wall height; flat-faceted column. |
| `reopen` | **pass** | `r03/fresh_open_check.json` confirms clean reopen in Blender 5.2.3 LTS (690 objects / 689 meshes). |
| `collection` | **pass** | `Asset_materials_science_and_electrical_engineering_msee` with `AssetRoot` at identity. |
| `portability` | **pass** | 0 linked libraries, 0 external images, procedural materials only. |
| `no_footprint_regression` | **pass** | GIS FID 646 exact rectangle (`corner_fit_residual = 0.0055 m`), `z_min = -0.02` (below-grade plinth drop eliminated). |

---

## Exterior Assessment (8.90 / 10.0)

| Criterion | Awarded | Max | Key Drivers |
| --- | ---: | ---: | --- |
| Windows and openings | 2.60 | 3.0 | Strong SW 18-bay + NE portal/15-bay + 8-bay end-wall upgrades; deducted for unphotographed SE lower wall (-0.15), cache-only NE/NW photos + missing `r03` exterior close-ups/matched comparisons (-0.15), slightly heavy 1F lintels, capped 0.34 m bridge-door setback & bright daylight lanterns (-0.10). |
| Signature architecture | 2.25 | 2.5 | Great SW arch/fanlight, cornice modillions, NE 3-part curved portal, and end alcoves; deducted for unverified close-up details & cache-only/missing photos (-0.15), simplified alcove lintel (-0.05), boxy glowing daylight lanterns (-0.05). |
| Proportions, wings, roof & silhouette | 1.90 | 2.0 | Exact GIS footprint, 24° barrel-tile hipped ring, crimson ribbed penthouses, and 23 rooftop units + domed tank; minor PH1 NE extent discrepancy (-0.05) and simplified minor deck units / estimated bow depth (-0.05). |
| Materials, color & depth | 1.30 | 1.5 | Much improved warm red-brown brick, muted tile, crimson penthouses, and reflective glazing; brick reads slightly flat/banded at full elevation distance (-0.10) and tile/stone contrast slightly bright (-0.10). |
| Whole-building consistency | 0.85 | 1.0 | Clean 13-view set with `z_min = -0.02`; no `r03` matched exterior comparisons or glazing close-ups (-0.10) and unphotographed SE lower wall (-0.05). |
| **Total** | **8.90** | **10.0** | |

### What works well
- Major exterior leap over `r01`: rich red-brown brick, white fanlight bars, projecting brick NE 3-part curved entrance portal, 8-bay end walls with recessed alcoves and skybridge portals, crimson ribbed penthouses, 23 rooftop mechanical units + domed tank, and clean grade-level `z_min = -0.02`.

### What separates Exterior from 10.0
1. Render full `r03`/next-rev exterior close-ups (arch, NE portal, end alcoves, glazing) and matched-view comparisons.
2. Obtain ground-level photo confirmation of the lower SE end wall if publicly available.
3. Add subtle multi-tone brick variegation, mute terracotta roof tile slightly toward `DD19`/`esri_aerial_msee_z20.jpg`, tone down daytime lantern glow, and verify PH1 NE extent.

---

## Interior Assessment (7.25 / 10.0)

*Scope exclusion:* Basement (`B`, including B012 lecture hall) and Sub-basement (`SB`) are documented in `interior_layout.md` as fully below grade and excluded per brief 1.5 (`sp_render` ground constraint).

| Criterion | Awarded | Max | Key Drivers |
| --- | ---: | ---: | --- |
| Floor levels and slabs | 2.55 | 3.0 | Zero `r03` cutaways or floor plans rendered to verify rebuilt 2F galleries, 2F/3F jogs, 3F atrium slab, or core stair (-0.30); Brown wall soffit sits too low at 3.60 m vs RA9-calibrated 5.30 m with a visible black bulkhead seam (-0.15). |
| Layout follows evidence | 2.35 | 3.0 | Improved 1F spine alignment (core stair Brown wall, elevator recess, NE-side Starbucks); deducted for unphotographed/unrendered 2F/3F/outer-1F rooms (-0.35), `1S04` guard offset + low Brown wall height + missing NW lobby door/column (-0.20), and bare NE passage wall (-0.10). |
| Signature interior spaces | 1.15 | 2.0 | Glaring dark vertical coplanar-wall stripe slicing directly through `"Max W. Brown Atrium"` + low wall height + faceted beige column (-0.45); Rice Design Studio, 2F galleries, and 3 ring chandeliers completely unrendered in `r03` (-0.35); dim Starbucks interior (-0.05). |
| Materials, ceilings & lighting | 1.20 | 2.0 | Coplanar Z-fighting/dark vertical stripes on the hero Brown wall (-0.35); black ceiling bulkhead gap & faceted spine column (-0.20); dim Starbucks/recess lighting plus unrendered corridors/Rice ceiling/glazing close-ups (-0.25). |
| **Total** | **7.25** | **10.0** | |

### What separates Interior from 10.0
1. Fix the coplanar core cross-wall faces causing dark vertical stripes through `"Max W. Brown Atrium"` (`r04` patch C), close the black ceiling bulkhead gap, and smooth-shade/recolor the spine column.
2. Raise the Brown Atrium feature wall stone band and spine ceiling to the RA9/RQ10 calibrated heights (`4.85–5.30 m`) and shift the `1S04` guard to `|X''| 1.11–1.33 m`.
3. Render the full verification view set (cutaways, floor plans, Rice Design Studio, 2F galleries, ring chandeliers, 2F/3F jogs, corridors, and glazing close-ups) and brighten Starbucks / elevator recess lighting.
