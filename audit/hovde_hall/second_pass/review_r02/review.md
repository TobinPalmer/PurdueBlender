# Independent Visual Review: Hovde Hall (`hovde_hall`, `r02`)

- **Reviewer:** `rev-w1-b` (independent visual reviewer)
- **Revision / Asset:** `r02` — `modular/buildings/hovde_hall.blend` (real 2.36 MB `.blend`, not LFS pointer)
- **Verified SHA-256:** `c5a52a8c579ee4dfc521af3eb1cf7c138efaf049ce3c3965a8dc4e1017f420e8` (matches `status.json`, `r02/fresh_open_check.json`, and `r02/views/render_meta.json`)
- **Mode:** `exterior_and_interior` (Wave 1)
- **Exterior Score:** **9.05 / 10.0**
- **Interior Score:** **8.50 / 10.0**
- **Acceptance (`10.0/10` threshold):** **NOT ACCEPTED (`accepted: false`)** — failed gate `no_unresolved_material_discrepancy`

## Executive Summary

Revision `r02` delivers a dramatic exterior leap over `r01` (`6.80 -> 9.05`): every major `r01` facade error was corrected — both end faces now have 6 bays per floor with outer brick bays, a 4-bay limestone frontispiece, 5 colossal pilasters, F01 triangular hoods, and twin G corridor doors with central pier lantern; both NE front pavilions have 3 G windows, F01 hoods, and limestone infill between pilasters; the SW rear central projection has 3 F03 attic windows, red-brown brick spandrels, a stepped full-width pediment, and an oval oculus; the SE rear wing Bay 4 windows and raised Bay 5 Staff Entrance stoop were added; and the `r01` pink-mauve brick/tile bias was eliminated. The 50/50 matched overlays (`overlay_m_rear2019`, `overlay_m_se2017`, `overlay_m_nw2009`) align tightly to Street View photographs.

However, `r02` still falls short of 10.0/10 on both exterior and interior due to concrete, verified discrepancies — most visibly a **floating past-president portrait colliding with and blocking the open glazed entry doorway of HOVD 200 reception** (`i_recep_photo.jpg`), a **solid interior wall blocking the F01 Elliott Hall bridge doorway inside its casing** (`i_bridge_door.jpg`), **emissive ceiling troffer panels blowing out visibly through F03 exterior windows in daylight renders** (`eye_north.png`, `eye_south.png`, `m_herzog01.jpg`), a **0.35 m too-high SE rear stair stoop/landing** (`1.99 m` vs LiDAR `1.64 m`), and **flush rear-bump G windows** contradicting the recessed CAD portal.

## Exterior Rubric Breakdown (9.05 / 10.0)

| Criterion | Max | Awarded | Key Deductions |
| --- | ---: | ---: | --- |
| Windows and openings | 3.0 | 2.60 | `-0.10` flush rear-bump G windows vs 0.71 m recessed CAD portal; `-0.10` SE rear Staff Entrance door/stoop ~0.35 m too high; `-0.10` dark grey portico door frames (photo: bright white) & daylight F03 ceiling panel blowout; `-0.10` residual exterior coverage gaps (portico returns, NW rear G/F01, rear bump G) |
| Signature architecture | 2.5 | 2.25 | `-0.10` spiky flat sunburst portico acroterion vs compact carved palmette; `-0.10` shallow portico centre door overdoor & flat-pad wing segmental hoods; `-0.05` simplified stair-foot plaques/transitions |
| Proportions, massing and roof | 2.0 | 1.95 | `-0.05` rear pediment rake 21.7° vs LiDAR 22.7° & stylized glossy black round roof fans / 3 NW units vs ~4 aerial features |
| Materials and colour | 1.5 | 1.35 | `-0.10` cool olive-putty smooth limestone & slightly dark uniform brick vs warm variegated Herzog 2016 masonry; `-0.05` flat grey exterior glazing allowing F03 light blowout |
| Consistency across views | 1.0 | 0.90 | `-0.10` bright pure-white ceiling troffer rectangles glowing through F03 (and F02/portico) glazing across multiple daylight angles |
| **Total** | **10.0** | **9.05** | |

## Interior Rubric Breakdown (8.50 / 10.0)

| Criterion | Max | Awarded | Key Deductions |
| --- | ---: | ---: | --- |
| Floor levels and slabs | 3.0 | 2.80 | `-0.15` SE secondary stair half-landing at 1.99 m (~0.35 m above LiDAR 1.64 m stoop); `-0.05` missing F02/F03 plan cutaways and vertical section renders in `r02/views/` |
| Layout follows evidence | 3.0 | 2.30 | `-0.35` floating corridor portrait intersecting & blocking the open HOVD 200 glazed doorway (`match_i_recep_photo.jpg`); `-0.25` F01 bridge doorway opens onto a solid blank interior wall (`i_bridge_door.jpg`) & imperial stair blocks direct portico-to-bridge axis; `-0.10` HOVD 200 missing overhead `200 / Office of the President` sign & simplified counter/cove |
| Signature interior spaces | 2.0 | 1.70 | `-0.15` identical faceless paper-cutout portraits in lobby/corridor & blank grey ledge frames + residual modern blotters/mics/screen in Trustees' Room; `-0.10` boxy waiting chairs & simplified reception detail; `-0.05` blocky President's office sofa/chair |
| Materials, ceilings, lighting & glazing | 2.0 | 1.70 | `-0.15` F03 ceiling troffers blowing out through exterior daylight glazing; `-0.10` dark shadow halo around President's office ceiling fixture & unlit black strip at blocked bridge threshold; `-0.05` harsh high-contrast lobby checkerboard floor & reception floor moiré |
| **Total** | **10.0** | **8.50** | *(Level B basement properly excluded per brief 1.5)* |

## Gate Summary

- `identity`: **PASS** (exact SHA match on disk, `status.json`, `fresh_open_check.json`, `render_meta.json`)
- `reference_coverage`: **PASS** (all four facades, roof/LiDAR/GIS, and interior sources documented; residual gaps penalized)
- `no_unresolved_material_discrepancy`: **FAIL** (HOVD 200 doorway portrait collision, blocked F01 bridge doorway interior, exterior F03 daylight troffer blowout, 0.35 m too-high SE rear stoop, flush rear-bump G windows)
- `reopen`: **PASS** (Blender 5.2.3 LTS fresh open verified, 466 objects / 451 meshes)
- `collection`: **PASS** (`Asset_hovde_hall`, `AssetRoot` at identity)
- `portability`: **PASS** (no linked libraries, no external images, no material-less objects)
- `no_footprint_regression`: **PASS** (aligned to Purdue GIS FID 618 and 2018 LiDAR, `z_min = 0.0`)

## Top Required Corrections for `r03`

1. **[High] HOVD 200 reception doorway collision:** Remove/relocate the corridor portrait floating across the glazed entry opening, add the overhead `200 / Office of the President` sign, and refine waiting chairs and ceiling cove to match `oep_aed_hovd_200_2026.jpg`.
2. **[High] F01 Elliott Hall bridge doorway:** Cut the interior plaster wall cleanly through to actual interior double doors with hardware and clean threshold, and improve the portico-to-bridge cross-axis passage.
3. **[High] Daylight F03 ceiling light blowout:** Reduce interior ceiling troffer emission and/or increase daylight glazing sky reflection so glowing white rectangles never punch through exterior windows.
4. **[Medium] SE rear Staff Entrance height:** Lower the exterior stoop landing and interior secondary-stair half-landing from `1.99 m` to `~1.64 m` (matching 2018 LiDAR and 2019 Street View).
5. **[Medium] Rear central bump G storey:** Recess the G wall between corner piers to `v = -10.36` per `purdue_footprint.json`.
6. **[Medium] Portico detail:** Paint portico doors/transoms bright white, deepen the centre door pediment overdoor, and sculpt a compact stepped-plinth anthemion acroterion.
7. **[Low] Finishes & coverage:** Warm limestone with subtle ashlar variation, remove President's office ceiling halo, diversify portraits, and render F02/F03 plan and vertical section cutaways.
