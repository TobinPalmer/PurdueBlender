# Independent Second-Pass Visual Review (`review_r01`) — R188 First Street Towers, West (`massing_first_street_towers_west_fstw_b6c3bbe`)

- **Building:** First Street Towers, West (`FSTW`), 1270 1st Street, West Lafayette, IN (Campus Rank 188)
- **Reviewed Asset:** `modular/buildings/massing_first_street_towers_west_fstw_b6c3bbe.blend` (`revision_r01`)
- **Verified SHA-256:** `14b3a0969aa28dbd0c007a35333b5acfd8e8103864ed1ff01a2d409760a7bff7` (exact match to `revision_r01/metadata.json`)
- **Reviewer:** `verifier-1` (Independent Visual Reviewer #1, Gemini)
- **Scores:** **Exterior `8.6 / 10.0`** · **Interior `6.0 / 10.0`** · **Overall `7.3 / 10.0`**
- **Acceptance Threshold:** `10.0 / 10.0` (both Exterior and Interior) -> **`accepted: false`**

---

## 1. Technical & Contract Gates (Fresh-Open in Blender 5.3.1)

| Gate | Status | Verified Result |
|---|---|---|
| Fresh-open & SHA-256 | **PASS** | `14b3a0969aa28dbd0c007a35333b5acfd8e8103864ed1ff01a2d409760a7bff7` |
| Scene / Collection / Root Contract | **PASS** | Exact `Building_...` / `Asset_...` / `AssetRoot_...`, 0 stray/unparented/cameras/fonts/FSTE leaks, 202/202 invisible AREA lights |
| Portable Dependencies | **PASS** | 14/14 packed RGBA FSTW textures, 0 missing external images, 0 external libraries |
| GIS FID 858 Footprint & Bounds | **PASS** | Asymmetric H-plan matches Esri z19 & manifest (`X=[-1005.02, -967.53]`, `Y=[-316.80, -242.27]`, `Z=[-0.10, 24.00]`) |
| SAT Coplanar Overlaps (4mm & 6mm) | **FAIL** | `4mm`: `16` `diff_mat sameN`, `1,665` `same_obj sameN`; `6mm`: `17` `diff_mat sameN`, `1,665` `same_obj sameN` (`514,714` tris tested) |
| Outward Mesh Normals | **FAIL** | **`3,127` inverted closed mesh shells** (`Courtyards`: 1,020; `ExteriorTrim`: 9; `F1_Furn`: 298; `F2_Furn`: 360; `F3_F6_Furn`: 1,440) |
| Exterior Glazing (3x3 Raycast) | **FAIL** | `2` blocked interior door panes left inside `FSTW_Glazing` (`dxyz=[1.64, -14.65, 1.83]` & `[1.45, -16.50, 1.83]`) |
| Materials & Texturing | **FAIL** | `39 / 81` flat 2-node untextured shaders; only `18 / 81` have bump/normal maps |
| Exterior & Interior Discrepancies | **FAIL** | 9 actionable findings (`R01-F01` through `R01-F09`) |

---

## 2. Rubric Breakdown

### Exterior (`8.6 / 10.0`)
| Criterion | Max | Awarded | Deductions |
|---|---:|---:|---|
| Windows & openings (all elevations) | 3.0 | 2.55 | `-0.30` (`R01-F04`), `-0.15` (`R01-F01`) |
| Signature architecture | 2.5 | 2.25 | `-0.15` (`R01-F03`), `-0.10` (`R01-F04`) |
| Proportions, wings, roof & silhouette | 2.0 | 1.80 | `-0.20` (`R01-F03`) |
| Materials, color & facade depth | 1.5 | 1.15 | `-0.35` (`R01-F02`) |
| Whole-building consistency | 1.0 | 0.85 | `-0.15` (`R01-F01`) |

### Interior (`6.0 / 10.0`)
| Criterion | Max | Awarded | Deductions |
|---|---:|---:|---|
| Architectural layout, circulation & floorplan | 2.5 | 1.55 | `-0.50` (`R01-F05`), `-0.30` (`R01-F06`), `-0.15` (`R01-F09`) |
| Furnishings, fixtures & equipment realism | 2.5 | 1.60 | `-0.40` (`R01-F05`), `-0.20` (`R01-F06`), `-0.30` (`R01-F09`) |
| Materials, lighting, architectural trim & signage | 2.0 | 1.20 | `-0.30` (`R01-F02`), `-0.25` (`R01-F08`), `-0.25` (`R01-F09`) |
| Zero clipping, floating, inverted normals & Z-fighting | 1.5 | 0.55 | `-0.35` (`R01-F01`), `-0.20` (`R01-F05`), `-0.20` (`R01-F07`), `-0.20` (`R01-F08`) |
| Cutaway & room-by-room visual polish | 1.5 | 1.10 | `-0.25` (`R01-F05`), `-0.15` (`R01-F07`) |

---

## 3. Concrete Actionable Findings for `revision_r02`

### `R01-F01` [Critical — Geometry/SAT/Normals/Glazing]
- **3,127 inverted closed mesh components** across 5 objects (`FSTW_Courtyards`: 1,020; `FSTW_ExteriorTrim`: 9; `FSTW_F1_Furnishings`: 298; `FSTW_F2_Furnishings`: 360; `FSTW_F3_F6_Furnishings`: 1,440). Recalculate outward normals on every mesh (`bmesh.ops.recalc_face_normals`).
- **1,682 SAT same-normal coplanar overlaps (`6mm`):** `10` roof slate-vs-brick overlaps at eaves (`z~19.65`), `4` bronze-vs-brass overlaps at lobby desk (`dxyz=[-0.84, 2.28..3.29, 1.14]`), `2` courtyard foliage overlaps, `912` `FSTW_ExteriorTrim:FSTW_Window_CreamAlum` frame overlaps, and `744` chrome/bronze door/hardware overlaps in `FSTW_F1/F2/F3_F6_Structure`. Eliminate all to `0 / 0 / 0` at 4mm & 6mm.
- **2 blocked interior panes in `FSTW_Glazing`:** (`dxyz=[1.64, -14.65, 1.83]` & `[1.45, -16.50, 1.83]`) hit `FSTW_F1_Structure` drywall `0.12 m` away; move interior door glazing out of `FSTW_Glazing` and clear obstruction.

### `R01-F02` [Major — Materials & Brick Calibration]
- **39 flat 2-node untextured shaders** (63/81 materials lack bump/normal relief). Upgrade all opaque shaders (drywall, ceiling grid, concrete, fabrics, linens, metals, porcelain, stall panels, trim) with subtle procedural variation and micro-bump (0 flat 2-node shaders).
- **Brick calibration (`r01_ext_03_east_entry_sign_macro.png` vs `purdue_fst_hero_exterior.jpg`):** Soften thick stark-white mortar to finer warm-gray mortar and brighten/variegate the overly dark maroon brick to authentic russet-red Purdue brick.

### `R01-F03` [Major — Exterior Courtyard Landscape & West Portal Threshold]
- Replace spiky low-poly origami triangle trees (`r01_ext_01`, `ext_01`, `ext_02`) with layered organic foliage canopies.
- Reshape East courtyard walkways (`ext_12`) to match the smooth curved teardrop walkway loop in `esri_z19_fstw_aerial.jpg` (eliminate straight Y-spoke slabs dead-ending abruptly in grass).
- Eliminate the ~25 cm raised white limestone threshold step across the West entry double doors (`r01_ext_02`) for an ADA-flush apron, and add West courtyard hedges/walkway finish matching `esri_z19_fstw_aerial.jpg`.

### `R01-F04` [Moderate — Exterior Faceted Bow, Corner Windows & Gable Slits]
- Refine the Floors 2–6 faceted limestone bow windows (`r01_ext_01`, `r01_ext_03`) from wide squat 2×2 boxes to tall narrow paired vertical ribbon windows with slender spandrels matching `purdue_fst_hero_exterior.jpg`.
- Unify the East courtyard inner-corner window columns (currently tiny squat squares on Floors 2–5 vs full tall window on Floor 6 in `r01_ext_01`).
- Ensure all 8 wing gable slit windows (`r01_ext_04`) have crisp recessed dark glazing instead of solid bright white bars.

### `R01-F05` [Critical — 24 Floating Unenclosed Terminal-Wing Bedrooms (Floors 1–6)]
- Independently confirmed in `r01_int_05_2f_north_open_bedrooms.png` and `cutaway_f1`–`f3`: all 4 corner suites per floor in the North (`dy=+26..+37`) and South (`dy=-37..-26`) terminal wings lack enclosing corridor walls & entry doors AND have beds **floating ~45 cm in mid-air with zero legs and zero headboards**! Enclose all 24 suites with partition walls + cased doors/plaques and ground every bed with legs and headboards.

### `R01-F06` [Critical — Blocked Resident Laundry Door & Blocky Laundry Props]
- Independently confirmed in `r01_int_03_laundry_blocks.png`: a washing machine and cabinet sit directly across the only oak entry door of the 1F Resident Laundry room! Clear >=1.2 m around the doorway swing.
- Replace sharp rectangular block detergent bottles with sculpted tapered jugs (curved shoulders, necks, caps, handles), refine laundry baskets, and add transparent glass washer doors with recessed stainless drums.

### `R01-F07` [Major — Lobby Portal Bronze Frame Protruding Through Curved Arch Drywall]
- Independently confirmed in `r01_int_01_east_portal_arch_ears.png` and `r01_int_02_lobby_sofa_pillows.png`: on BOTH East and West 1F portals, the dark-bronze vertical outer jambs and top header shoot past the curved segmental arch and stick through the flat interior drywall as protruding ears, and a raised step strip crosses the East vestibule floor. Fit frames cleanly inside the arch curve and flush the vestibule threshold.

### `R01-F08` [Major — Fire Stairwell Seam/Railing Collision & Unlit Upper Bedrooms]
- In `int_12_north_fire_stairwell.png`: seal the horizontal gap along the upper landing wall, stop sloped steel handrails cleanly at vertical newel posts (zero overshoot/collision with lower flight), add wall-mounted handrails, and brighten stairwell lighting.
- In `r01_int_06_2f_suite_ensuite.png`: add ceiling light fixtures/illumination to all upper-floor bedrooms (non-hero suites are currently pitch-dark).

### `R01-F09` [Moderate — Baseboards, En-Suite Doors, ADA Restroom Fixtures & Sofa/Pillow Polish]
- Add continuous baseboards across 1F Lobby, Titan Club, Kitchenette, Activity/Computer Room, 2F–6F Bow Living Rooms, Corridors, Study Rooms, and suite en-suite bathroom walls.
- Install hinged doors + levers on all private en-suite bathroom doorways (`int_10`).
- Fix 1F ADA Restroom (`int_08`): seal the dark horizontal gap inside the left recessed vanity sink bowl, add hinges to the stall door, add flanges to grab bars, and add a flush lever to the toilet tank.
- Replace "fried-egg" throw pillows (`r01_int_02`, `int_01`, `int_09`, `int_11`) with smoothly rounded pillows, bevel boxy sofa arms/backs, and furnish the bare 2F–6F south-spine voids (`cutaway_f2`).
