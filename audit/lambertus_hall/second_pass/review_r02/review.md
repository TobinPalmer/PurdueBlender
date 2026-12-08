# Independent Visual Review — Lambertus Hall (`lambertus_hall`, `r02`)

- **Building:** R10 Lambertus Hall (`lambertus_hall`)
- **Revision:** `r02`
- **Asset:** `modular/buildings/lambertus_hall.blend` (621,941 bytes, real ZSTD Blender 5.2 file)
- **Verified SHA-256:** `74f6708a050bfa32a389f833535ff5321ec76b8c1cc8f14addb7423ab1341334` (exact match to `status.json` and `r02/fresh_open_r02.json`)
- **Mode:** `exterior_and_interior`
- **Reviewer:** `rev-w1-c` (independent visual review)
- **Reviewed at:** `2026-12-08T16:05:00Z`
- **Exterior Score:** **8.30 / 10.0**
- **Interior Score:** **7.90 / 10.0**
- **Accepted (10.0/10 threshold, both exterior & interior + all gates):** **No (`accepted: false`)**

---

## Gate Summary

| Gate | Result | Notes |
| --- | --- | --- |
| `identity` | **pass** | Exact SHA match on real `.blend`; properly models LMBS (FID 433) without Dudley hinge (FID 432). |
| `reference_coverage` | **fail** | No ground-level exterior photos exist for North or East elevations (plan + 2023 ortho only). |
| `no_unresolved_material_discrepancy` | **fail** | West L1 storefront 5-lite vs 7/7/8-lite misalignment; North lobby missing signature wood-slat box/rail/benches; pre-REQ-8 east alcoves; solid catwalk; clipped `int_l1_east_shop` camera. |
| `reopen` | **pass** | `r02/fresh_open_r02.json` confirms clean reopen in Blender 5.2.3 LTS (510 objects / 509 meshes). |
| `collection` | **pass** | `Asset_lambertus_hall` with `AssetRoot` at identity. |
| `portability` | **pass** | 0 linked libraries, 0 external images, procedural materials only, brush scan clean. |
| `no_footprint_regression` | **pass** | GIS FID 433 footprint preserved (`x -4.371..24.65`, `y -34.197..35.736`, `z 0.0..23.8`). |

---

## Exterior Assessment (8.30 / 10.0)

| Criterion | Awarded | Max | Key Drivers |
| --- | ---: | ---: | --- |
| Windows and openings | 2.30 | 3.0 | West L1 storefront 5-lite vs 7/7/8-lite vertical mullion misalignment (-0.30); opaque matte-black L2–L4 spandrels (-0.15); unphotographed N/E elevations (-0.20); narrower east notches & glazing artifact (-0.05). |
| Signature architecture | 2.15 | 2.5 | Overly dark/deep brick shelf-angle grooves (-0.15); minor `LAMBERTUS HALL` sign contrast/shift (-0.05); unphotographed N/E portal & canopy detailing (-0.15). |
| Proportions, wings, roof & silhouette | 1.80 | 2.0 | Simplified south RTU box, missing south exhaust duct offset jog, high-contrast white roof cricket lines (-0.15); estimated NW projection height (-0.05). |
| Materials, color & depth | 1.20 | 1.5 | Brick too charcoal-speckled/brown in shadow vs warm terracotta-red Glen-Gery 160-M (-0.15); matte spandrels & stark white interior light bleed (-0.10); unverified N/E finishes (-0.05). |
| Whole-building consistency | 0.85 | 1.0 | Unverified N/E exterior elevations (-0.10); West L1/L2–L4 mullion mismatch & glazing reflection artifacts (-0.05). |
| **Total** | **8.30** | **10.0** | |

### What works well
- Exact GIS FID 433 stepped three-segment massing and 3-method-verified 21.44 m parapet height.
- Strong West curtain-wall proportions, projecting dark-bronze vertical fins, L5 ribbon windows, and overall silhouette matching `ennead_ext_0007` and `purdue_dedication_2023`.
- Accurate roof mechanical placement (N–S lab exhaust trunk, 4 north branch plenums, south RTU, SE penthouse) against `indiana_ortho_2023_lmbs.jpg`.

### What separates Exterior from 10.0
1. Align West L1 storefront vertical mullions 1-to-1 with the 7/7/8 vertical fins of L2–L4 (`ennead_0007_vertical_scale.jpg`, `purdue_leed_2023_ext.jpg`).
2. Replace matte-black opaque West spandrels with reflective blue-grey spandrel glass, soften brick shelf-angle joints, and shift brick color warmer/redder with less charcoal speckling.
3. Refine south RTU perimeter screen/internal units, add south exhaust duct jog, and mute white roof cricket lines.
4. Obtain ground-level North and East elevation photographs to verify punched window profiles, NW projection, and East canopy details.

---

## Interior Assessment (7.90 / 10.0)

*Scope exclusion:* Basement (`LMBS B257`) is documented in `interior_layout.md` as fully below grade and excluded per brief 1.5 (`sp_render` ground constraint).

| Criterion | Awarded | Max | Key Drivers |
| --- | ---: | ---: | --- |
| Floor levels and slabs | 2.90 | 3.0 | 5 above-grade slabs & double-height voids match exterior spandrels cleanly; minor L2 east-notch wall offset & flat high-bay ceiling (-0.10). |
| Layout follows evidence | 2.55 | 3.0 | Strong BSA Plan B–F alignment across 153 rooms, but North Lobby contradicts `ennead_int0028` / REQ 11 (-0.25), east-notch alcoves predate REQ 8 fixes (-0.10), placeholder high-bay floor blocks + clipped `int_l1_east_shop` + unphotographed L3/L5 rooms (-0.10). |
| Signature interior spaces | 1.15 | 2.0 | Missing North Lobby pale-maple fluted wood-slat wall/box/rail/Nelson benches (-0.35); solid opaque catwalk, flat ceiling & dark corridor frames in Build@Scale high bay (-0.30); dark east-notch alcoves missing linear pendants/ducts (-0.15); heavy dark ceiling drops in L4 teaching lab (-0.05). |
| Materials, ceilings & lighting | 1.30 | 2.0 | Severely dim/underlit interior views (`m_bsa_n292`, `m_ennead_int0028`, `m_ennead_dsc6339`, etc.) (-0.30); black vs clear-anodized interior mullions & overly dark teal paint (-0.25); clipped `int_l1_east_shop`, blind `int_l2_alcove_overlook`, and curved glazing artifacts (-0.15). |
| **Total** | **7.90** | **10.0** | |

### What separates Interior from 10.0
1. Build the North Lobby per `ennead_int0028` and REQ 11 (pale-maple fluted wood-slat wall/soffit, L2 overhanging maple/glass volume, white guardrail, 3 Nelson benches, doorless 8-lite glass partition).
2. Apply REQ 8 East-Notch alcove fixes (open corridor entry, 2.1 m width, solid L2 corridor wall, mirrored south alcove, lifted slate-teal paint, linear LED pendants).
3. Upgrade Build@Scale high-bay authenticity: open metal grating catwalk, exposed concrete/MEP ceiling with pendant dome lights, clear-anodized/white corridor frames, and realistic shop equipment instead of 4 identical yellow-base blocks.
4. Rebalance interior daylight/lighting exposure, fix curved glazing reflection artifacts, and relocate `int_l1_east_shop` out of the storage rack.
