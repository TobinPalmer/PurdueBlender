# Independent Second-Pass Visual Review — American Railway Building (`american_railway_building`, `r02`)

- **Reviewer:** `rev-w2-a` (Independent visual review agent)
- **Reviewed at:** `2026-12-08T16:15:00Z`
- **Mode:** `exterior_only` (Wave 2 — interior inspected for presence/through-glazing defects only, not scored)
- **Asset path:** `modular/buildings/american_railway_building.blend`
- **Verified SHA-256 on disk:** `d3daff2cde170e842a3b2509231e2f0787f640d3e5be812c22a0643ab7e7051d` (matches `status.json`, `r02/fresh_open_check.json`, `r02/inspection.json`, and `r02/build_summary.json`)
- **Exterior Score:** **9.50 / 10.0** (up from r01 `8.80 / 10.0`)
- **Interior Score:** `null` (`interior_status`: `partial`)
- **Exterior Gates:** **7/7 PASS** (`no_unresolved_material_discrepancy` resolved from r01)
- **Full 10/10 Acceptance (`accepted`):** **`false`** (`exterior_accepted_10: false`; meets the older 9.5/10 exterior-only bar with all exterior gates passing, but exterior is 9.50 < 10.0 and interior remains partial/unupgraded)

## Criterion Breakdown

| Criterion | Max | Awarded | Deducted | Key Observations |
| --- | ---: | ---: | ---: | --- |
| Windows & openings | 3.00 | 2.85 | -0.15 | All counts, arches, and widened 2.44 m SE storefront (single door + two sidelights) match S03/S05/S10 pixel-for-pixel; -0.05 SW upper flanking frosted-mint opacity vs clear/reflective glass in S10/S11; -0.10 coverage limits (NE lower wall, NW bays 1–4 post-2017). |
| Signature architecture | 2.50 | 2.40 | -0.10 | Continuous lower vertical-bond & upper stretcher/rowlock frieze belts, three-stone serif tablet with raised border, twin `1926` date stones, rectangular keystones, resized 0.33 m corner blocks, soldier water table, and NW frieze louver all align cleanly; -0.05 SW barn lamp shade size / flat door surround; -0.05 NE/NW bays 1–4 frieze coverage. |
| Proportions, wings, roof | 2.00 | 1.95 | -0.05 | Exact GIS FID 107 footprint (`15.855 x 8.282 m`), LiDAR coping (`9.66 m`), lowered 1.95 m khaki SE yard gate exposing NE window heads, and 2023-ortho-measured roof vents + drain; -0.05 unphotographed yard equipment / inferred NE-NW fence run / vent heights. |
| Materials & colour | 1.50 | 1.35 | -0.15 | Substantial improvement over r01 (multi-class brick & mid-grey mortar), but masonry still reads slightly warmer/redder and more uniform than S03/S10 dark purple-brown flashed brick (-0.10); limestone trim lacks subtle weathering/joint variation (-0.05). |
| Whole-building consistency | 1.00 | 0.95 | -0.05 | Clean, watertight, consistent across all 13 official views and close-ups with no clipping or glazing bleed; -0.05 minor inferred yard perimeter fence/NE lower wall consistency limit. |
| **Total** | **10.00** | **9.50** | **-0.50** | **All 7 exterior gates PASS.** |

## Resolution of r01 Findings

Every high, medium, and low finding from `review_r01` (8.80/10) was substantively addressed in `r02`:
- **Frieze belts (r01 high/gate):** Added continuously on all four faces (`s03_crop_upper_sw.jpg`, `spoint02_pair.jpg`, `close_cornice_corner`), matching S03 and S05 edge overlays.
- **SE storefront (r01 high/gate):** Rebuilt as 2.44 m storefront with single door (left-stile pull) flanked by two fixed sidelights, lengthened soldier lintel, frame-edge barn lamps, concrete landing pad, and door mat (`spoint02_pair.jpg`, `close_se_door`).
- **Tablet & date blocks (r01 medium):** Rebuilt as three jointed limestone slabs with raised margin, serif Roman capitals, and twin `1926` date blocks centred over the SW upper flanking windows (`s03_crop_upper_sw.jpg`, `proof_sw_tablet_blocks_louver.jpg`).
- **Keystones & corner blocks (r01 medium):** Keystones converted to narrow rectangular blocks meeting the lower frieze belt; corner blocks reduced to 0.33 x 0.42 m (`s03_crop_upper_sw.jpg`, `spoint02_pair.jpg`).
- **Water table, yard fence, roof vents, NW louver (r01 low/new evidence):** Soldier-course water table added around base; khaki SE gate lowered to 1.95 m so NE ground window heads appear as in S05; roof vents and drain matched to `ortho_indiana_2023_3in.jpg`; NW bay 6 frieze louver added per S11 (`eye_west.png`).

## Remaining Findings (to reach 10.0/10)

1. **Brick tone & variegation (medium, -0.10):** Shift brick classes slightly cooler/darker with stronger dark-flashed header contrast to better match S03 and S10.
2. **SW upper flanking glazing (low, -0.05):** Reduce opaque frosted-mint look on the two SW upper rectangular windows to match the clear/dark-reflective appearance in S10/S11.
3. **SW barn lamp scale & limestone weathering (low, -0.10 combined):** Shrink gooseneck lamp domes ~15–20% against the S03 edge overlay and add subtle stone-jointing/weathering to cornice and SW door surround.
4. **Coverage limits (-0.20) & Interior (required for full campus 10/10):** Direct exterior photos of NE and NW bays 1–4 would close remaining exterior coverage deductions; a full evidence-based interior build is required before marking full campus 10/10 (`accepted: true`).

## Interior Presence (`exterior_only`)

- **Level:** `partial` (291 retained first-pass interior objects: remeshed ground/second floor slabs, upper ceiling, 13-tread stair, pendant lighting, and illustrative open-plan office workstations/lounge without enclosed rooms, restrooms, or evidence-based floor plan).
- **Through-glazing check:** No slabs, voids, clipping, or lighting blow-out visible from exterior views.
