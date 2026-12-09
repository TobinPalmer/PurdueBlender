# Independent Visual Review: Potter Engineering (`potter_engineering`, `r03`)

- **Reviewer:** `rev-w1-b` (independent visual reviewer)
- **Revision / Asset:** `r03` — `modular/buildings/potter_engineering.blend` (real 1.48 MB `.blend`, not LFS pointer)
- **Verified SHA-256:** `0d24efae659cf49a2068bbe862b475338b885b87de06126b770ed5cc8268558a` (matches `status.json`, `r03/fresh_open.json`, `r03/render_meta.json`, and `r03/build_report.json`)
- **Mode:** `exterior_and_interior` (Wave 1)
- **Exterior Score:** **7.80 / 10.0**
- **Interior Score:** **8.85 / 10.0**
- **Acceptance (`10.0/10` threshold):** **NOT ACCEPTED (`accepted: false`)** — failed gate `no_unresolved_material_discrepancy`

## Executive Summary

Revision `r03` establishes an accurate GIS/LiDAR envelope, T-shaped penthouse massing, ortho-matched rooftop exhaust array, precast vertical-fin module counts, east F1 Malott Commons storefronts, and an impressively faithful hand-traced 3-floor interior built directly from the registered 2016 existing-condition CAD plans (with clean floor-level alignment in all 4 vertical sections and zero through-glazing blowout).

However, direct visual inspection against the reference photos reveals several unmistakable exterior and interior defects that prevent acceptance:
- **Spurious ~1.5 m wide cream precast corner wraps** on BOTH the NE (north) and SE (south) faces where every real photograph shows solid red brick extending to the corners (plus spurious F1 return windows and a daylight gap above the SE canopy).
- **Obstructive square concrete columns blocking the open NW loading dock** (real dock canopy is clear-span/cantilevered) AND a **missing overhead roll-up loading door** (`cmp_study_loading_dock.jpg`).
- **Wrong window count/shape on the NW brick wall (`y = 42`)** (3 tiny horizontal slits instead of 2 vertical rectangular windows per floor in `streetview_northwest_loading_2017.png`), **overly narrow precast upper windows** (`0.85 m` vs nearly full bay width in photos), **overly tall razor-thin D-tower slots**, and an **overly tall red-brick skirt on the N-S penthouse strip** (`cmp_ecn_cam18_west_2015.jpg`).
- **Embedded low-poly green lollipop trees and sphere bushes** inside the building asset blocking west F1 windows.
- **Interior partition wall slicing straight through Room 205's preserved lab cabinetry** (`int_room205_vignette_F2.jpg`), shifted Room 141 drone arena cage (`int_room141_pool_arena_F1.jpg`), ~25 unfurnished central F2/F3 rooms, and unmodeled exposed-aggregate D-tower walls / waffle-slab lab ceilings.

## Exterior Rubric Breakdown (7.80 / 10.0)

| Criterion | Max | Awarded | Key Deductions |
| --- | ---: | ---: | --- |
| Windows and openings | 3.0 | 2.15 | `-0.25` F2/F3 precast windows too narrow vs full-bay photo openings; `-0.20` NW brick wall `y=42` models 3 slits instead of 2 vertical windows; `-0.15` missing NW dock overhead roll-up door; `-0.15` overly tall razor-thin D-tower slots & spurious F1 corner-return windows; `-0.10` exterior coverage gaps (west ground photo, east/north penthouse, SW stair 1S05) |
| Signature architecture | 2.5 | 1.60 | `-0.35` spurious ~1.5 m cream precast corner wraps on both NE and SE faces; `-0.25` intermediate concrete columns blocking clear-span NW loading dock & flattened canopy fascia coffers; `-0.20` overly tall red-brick base skirt under N-S penthouse ribbed precast; `-0.10` boxy north red metal enclosure profile & missing SE terrace/ramp transition |
| Proportions, massing and roof | 2.0 | 1.85 | `-0.10` embedded low-poly lollipop trees & sphere bushes violating no-landscaping rule and hiding west F1 windows; `-0.05` slightly thick rooftop exhaust stacks |
| Materials and colour | 1.5 | 1.35 | `-0.10` overly smooth uniform precast concrete & overly dark maroon north metal enclosure; `-0.05` uniform matte grey roof fans and canopy fascias |
| Consistency across views | 1.0 | 0.85 | `-0.15` daylight sky gap above SE canopy (`ent_SE_entrance.jpg`), mis-aimed `cmp_study_ramp.jpg`, and clashing low-poly site foliage across multiple views |
| **Total** | **10.0** | **7.80** | |

## Interior Rubric Breakdown (8.85 / 10.0)

| Criterion | Max | Awarded | Key Deductions |
| --- | ---: | ---: | --- |
| Floor levels and slabs | 3.0 | 2.95 | `-0.05` dark strip at SE tower stair top landing & no dedicated penthouse 4S04 interior render *(Basement `-4.06 m` and Mezzanine M060 `-1.72 m` properly excluded per brief 1.5)* |
| Layout follows evidence | 3.0 | 2.40 | `-0.25` partition wall slicing through Room 205 lab cabinetry (`int_room205_vignette_F2.jpg`); `-0.20` Room 141 drone arena shifted north of the northern west-wall window triplet (contradicting `dronearena.png`); `-0.15` ~25 empty central F2/F3 rooms & minor hand-trace partition residuals |
| Signature interior spaces | 2.0 | 1.65 | `-0.20` blocky L-slab sofas/coffee table in Malott Commons, flat L-slab chairs in K.S. Fu Room 234, rigid steel-cage arena & boxy white pool in Room 141; `-0.10` D-tower stairwell lacks documented exposed-aggregate wall finish; `-0.05` missing documented exposed concrete waffle-slab ceilings in labs 254/256/337 |
| Materials, ceilings, lighting & glazing | 2.0 | 1.85 | `-0.10` underlit SE tower stairwell lower flight & bare corridor walls lacking door hardware/room plaques; `-0.05` west Room 141 glazing view obstructed by exterior bush blobs |
| **Total** | **10.0** | **8.85** | |

## Gate Summary

- `identity`: **PASS** (exact SHA match on disk, `status.json`, `r03/fresh_open.json`, `r03/render_meta.json`, `r03/build_report.json`)
- `reference_coverage`: **PASS** (all four exterior faces, ortho, LiDAR, GIS, registered 2016 CAD plans, and interior photos documented; residual gaps penalized)
- `no_unresolved_material_discrepancy`: **FAIL** (NE/SE precast corner wraps, obstructive NW dock columns + missing roll-up door, NW brick 3-vs-2 windows, narrow precast windows, tall penthouse brick skirt, embedded foliage, Room 205 wall-through-cabinet collision)
- `reopen`: **PASS** (Blender 5.2.3 LTS fresh open verified, 167 objects / 165 meshes)
- `collection`: **PASS** (`Asset_potter_engineering`, `AssetRoot` at identity)
- `portability`: **PASS** (no linked libraries, no external images, no material-less objects)
- `no_footprint_regression`: **PASS** (aligned to Purdue GIS FID 864 and 2018 LiDAR, `z_min = 0.0`)

## Top Required Corrections for `r04`

1. **[High] NE and SE brick corners:** Remove the spurious ~1.5 m cream precast corner wraps on both the north and south faces so solid red brick extends to the corners, remove the spurious F1 return windows, and seal the SE canopy-to-overhang gap.
2. **[High] NW loading dock:** Remove intermediate columns blocking the dock opening, add the large overhead roll-up loading door, add the sloped walkway/railing, and deeply recess the precast fascia panels on the dock, NE, and SE canopies.
3. **[High] Room 205 partition collision:** Realign the Room 205 partition or cabinetry so no wall slices through the red-orange lab cabinets and countertop.
4. **[High] Precast window proportions:** Widen F2/F3 precast windows to span closer to the full clear width between vertical fins (~1.2–1.3 m) with a deeper projecting precast brow/hood.
5. **[Medium] NW brick wall & D-tower slots:** Change `y = 42` F2/F3 openings from 3 slits to 2 vertical rectangular windows per floor; shorten and widen the NE/SE D-tower east-wall window slots.
6. **[Medium] Penthouse & north red enclosure:** Extend the N-S penthouse cream ribbed precast fins downward toward the main roof (reducing the tall brick skirt) and re-profile the north red metal lean-to as a bright red sloped standing-seam enclosure.
7. **[Medium] Remove embedded site foliage:** Delete the west plaza lollipop trees and sphere bushes at the west planter and NE entrance.
8. **[Medium] Interior polish:** Shift Room 141's netted arena to enclose the northern west window triplet with finer dark netting, furnish central F2/F3 rooms, add exposed-aggregate D-tower walls and waffle-slab ceilings in 254/256/337, refine Malott/Fu furniture, and re-aim `match_study_ramp`.
