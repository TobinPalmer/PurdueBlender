# Lambertus Hall r03: independent primary review (session round 1)

- **Asset:** `modular/buildings/lambertus_hall.blend`, SHA-256 `2010f0304f4c65fdfc03112d6064ce3d0b2fa658b8971d220207b4e7d40e51f2` (checked at start and end; `valid: true`). Saved by Blender (5,2,45), not 5.3.
- **Mode:** exterior and interior. All renders are my own, on a cache copy: 13 official views, plus 36 reviewer views (closeups, glazing, interior, matched, cutaways).
- **Result:** exterior **8.65 / 10**, interior **8.10 / 10**. Not accepted (bar 9.5). Failed gates: `reference_coverage` and `no_unresolved_material_discrepancy`.
- **Machine-readable result:** [result.json](result.json) (from [evaluator.py](evaluator.py)).

## What improved since r02 (verified)

- **West L1 storefront mullions** now align 1:1 with the tall-bay fins: 8/7/7 lites (cmp_ext_0007_brick).
- **Spandrels** read as grey glass.
- **Shelf angles** are subtle.
- **North lobby** matches ennead_int0028 closely: maple slat portal and slatted soffit, maple box with HVAC slots, white knee wall and transom bar, 8-lite north glass with no door, three butted slatted benches, white rail.
- **East-notch alcoves** are open to the corridor and wider, with the teal wall, banquette and lounge group mirrored N/S.
- **Window counts** match the evidence schedules on every face ([window_counts.md](window_counts.md)).
- **Roof** matches the 2023 ortho: trunk, four north plenums, screened RTU, SE box.
- **Footprint** unchanged; all technical gates pass.

## Exterior (8.65)

| Criterion | Max | Awarded | Main reasons |
| --- | ---: | ---: | --- |
| Windows and openings | 3.0 | 2.60 | S-notch slabs protrude outside the glass (dark ledges); NW projection meeting room 2 lites vs 3; N/E plan-only |
| Signature architecture | 2.5 | 2.20 | notch ledges break the slot rhythm; letters too pale; NW projection unverified |
| Proportions, massing, roof | 2.0 | 1.85 | N/E datums transferred; minor roof detail |
| Materials and colour | 1.5 | 1.15 | brick mauve-brown instead of warm orange-red 160-M; roof membrane too light; letters |
| Consistency across views | 1.0 | 0.85 | N and S west notches built differently; LED streaks through daylight glass |

**What separates the exterior from 10:**

1. Fix the S-notch slab protrusion and match the N notch: about +0.5 across windows, signature and consistency.
2. Warm the brick to 160-M and darken the membrane and letters: about +0.35.
3. Tame the interior light streaks in daylight views: +0.05.
4. NW projection 3-lite meeting-room window: +0.1.
5. About 0.2 stays unreachable without a ground-level N/E photo (GAP-01).

## Interior (8.10)

| Criterion | Max | Awarded | Main reasons |
| --- | ---: | ---: | --- |
| Floor levels and slabs | 3.0 | 2.60 | S-notch slabs outside the glass; ramp fall and risers not modelled |
| Layout follows evidence | 3.0 | 2.45 | green L2 catwalk not on plan C and not in int0028 (taken from Dudley photos); mid-bay machine floor missing |
| Signature interior spaces | 2.0 | 1.60 | high bay dim and sparse against int0028; alcove chairs, frames and ceiling; L4 lab shelves, columns and floor |
| Materials, ceilings, lighting | 2.0 | 1.45 | interiors dim and grey against bright photos; blocky furniture; black interior frames where the photos show white |

**What separates the interior from 10:**

1. Remove the catwalk; let the strip offices face the bay as on plan C.
2. Make the high bay bright white, with exposed services and a machine-tool floor.
3. Raise the interior brightness overall.
4. Add the dsc6339 lab details: shelves, columns, dark floor.
5. Detail the bsa_n292 alcove: chairs, white frames, ceiling duct.

The basement is excluded from scoring (documented below-grade scope).

## Gates

| Gate | Result | Evidence |
| --- | --- | --- |
| identity | pass | SHA matches; FID 433 only |
| reference_coverage | fail | no ground-level N/E photo (GAP-01) |
| no_unresolved_material_discrepancy | fail | S-notch slabs outside the glass (probe_notch2.json); catwalk contradicts plan C and int0028 |
| reopen | pass | fresh_open_review.json |
| collection | pass | Asset_lambertus_hall + AssetRoot at identity |
| portability | pass | no libraries or external images |
| no_footprint_regression | pass | bounds unchanged; shell within a median 3 mm of the GIS ring |

## Findings (ranked)

See `findings` in [result.json](result.json). Each finding has its required correction. They are ranked high to low:

1. S-notch slabs (high)
2. Catwalk (high)
3. High-bay character and brightness
4. Brick colour
5. Letters
6. Roof membrane
7. Light streaks through glazing
8. Alcove details
9. L4 lab details
10. NW projection lite count

## Evidence

- **Comparisons:** [cmp_ext_0007_brick.jpg](cmp_ext_0007_brick.jpg), [cmp_zoom_ded_west.jpg](cmp_zoom_ded_west.jpg), [cmp_ortho_roof.jpg](cmp_ortho_roof.jpg), [cmp_int0028.jpg](cmp_int0028.jpg), [cmp_bsa_n292.jpg](cmp_bsa_n292.jpg), [cmp_dsc6339.jpg](cmp_dsc6339.jpg).
- **Render sheets:** `renders/` (`off_a`, `off_eye`, `rv_closeups`, `rv_glazing`, `rv_interior`, `rv_matched`, `rv_cutaways`, `notch_crop`, `east_crop`).
- **Probes:** [probe_notch2.json](probe_notch2.json) (vertical ray stacks through the notches), [rv_probe_notch.py](rv_probe_notch.py), [rv_probe_notch2.py](rv_probe_notch2.py), [inspect_full.json](inspect_full.json), [fresh_open_review.json](fresh_open_review.json).
- **Coverage:** [viewpoint_coverage.json](viewpoint_coverage.json). One reviewer camera (`rv_int_highbay_L2_view`) landed behind a solid wall and was not used.
- **Note:** high-bay photos bsa_n248, bsa_n266 and ennead_6866 show Dudley's high bay (interior_layout.md). They were used only as context, not as Lambertus evidence.
