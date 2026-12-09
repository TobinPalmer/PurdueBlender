# Potter Engineering r04: independent primary review (session round 2)

- Asset: `modular/buildings/potter_engineering.blend`, SHA-256 `6d082f19a8f1907c0590a22f1e930e2c3b3b83f476d01e047a9ac60e6eab809c` (matched at start and end; **valid**). Blender 5.2.3; the file was saved by 5.2.45, not 5.3.
- Mode: exterior and interior. Threshold 9.5 (see `result.json` threshold_approval).
- **Exterior 8.90 / 10. Interior 9.10 / 10. Not accepted.** Gate failed: `no_unresolved_material_discrepancy` (precast window size).
- Starting point: the r03 independent review (ext 7.80 / int 8.85). I checked all of r03's findings in my own renders. Fixed in r04: brick NE/SE corners, dock columns removed, roll-up door added, lean-to lowered, foliage removed, room 205 casework clear of the partition, y=42 wall pairs, penthouse skirt, waffle 337, central furniture. Still open: the precast window proportion (r04 widened the windows but did not correct their height), the slot width and the tower aggregate finish.

My renders (28 views plus the 13 official views) are in the cache folder `cache/potter_engineering/review_r04/renders`. The comparison and contact sheets in this folder are built from them.

## Exterior (8.90)

| Criterion | Max | Awarded | What separates it from full marks |
| --- | ---: | ---: | --- |
| Windows and openings | 3.0 | 2.60 | -0.25: the precast windows are 1.20 x 0.60 m slits, but archives_166 measures about 0.88 x 0.74 m (and the study text gives 5.4 sf). -0.10: the tower slots are 0.30 m wide vs about 0.5 m in the photos. -0.05: the NW and south-projection window positions are estimated (no photo). |
| Signature architecture | 2.5 | 2.20 | -0.15: the egg-crate fins and ledges are shallow compared with the deep shadow cells in DSCF1157 and the terrace photo. -0.10: the SE broad stair with brick cheek walls is a small stoop in the model, and the study_ramp brick ramp is not identifiable. -0.05: the dock bollard layout differs from the photo. |
| Proportions, massing, roof | 2.0 | 1.90 | -0.05: the penthouse N/E faces are covered by LiDAR only. -0.05: small roof vents and parapet steps are simplified. Otherwise the roof matches the 2023 ortho well. |
| Materials and colour | 1.5 | 1.35 | -0.10: the brick has no pale floor-level course lines (cam68), and the precast is uniform and smooth. -0.05: the precast is too cool and grey compared with the warm tan in the photos. |
| Consistency | 1.0 | 0.85 | -0.10: the modeler's matched cameras are unregistered. -0.05: the official roof view crops the building. |

Sheets: [cmp_precast_window_size.jpg](cmp_precast_window_size.jpg), [cmp_archives_166.jpg](cmp_archives_166.jpg), [cmp_dscf1157_east.jpg](cmp_dscf1157_east.jpg), [cmp_se_entry.jpg](cmp_se_entry.jpg), [cmp_cam18_west.jpg](cmp_cam18_west.jpg), [cmp_cam68_ne.jpg](cmp_cam68_ne.jpg), [cmp_nw_loading.jpg](cmp_nw_loading.jpg), [cmp_loading_dock.jpg](cmp_loading_dock.jpg), [cmp_terrace_south.jpg](cmp_terrace_south.jpg), [contact_reviewer.jpg](contact_reviewer.jpg).

### Window count table

| Facade | Floor | Reference | Model | Match |
| --- | --- | --- | --- | --- |
| North precast | F2/F3 | 18 modules | 18/18 | count yes, size no |
| North brick base | F1 | 1 per brick bay | 1 per bay | yes |
| East precast | F2/F3 | ~30 modules | 30/30 | count yes, size no |
| East F1 Malott | F1 | 3 full-bay storefronts | 3 | yes |
| South precast | F2/F3 | 14 modules | 14/14 | count yes, size no |
| South storefront | F1 | 7 pier bays | 7 | yes |
| West precast | F2/F3 | 14 + 2 strip | 14 + 2 | yes (low-res photo) |
| West brick zone | F1-F3 | 2 triplets/floor | 2 triplets/floor | yes |
| NW wall above dock (y 42) | F2/F3 | 1 pair/floor | 1 pair/floor | yes |
| Tower straight east walls | F2/F3 | 1 slot/floor | 1 slot/floor | count yes, width no |
| Tower curves | all | 0 | 0 | yes |

How I measured the window size: archives_166 is near-frontal to the north face. Its vertical scale (4.27 m floor pitch = about 242 px, so about 57 px/m) predicts a 1.58 m bay against the actual 1.63 m, which confirms the view is not foreshortened. At that scale the F2 window measures 50 x 42 px, about 0.88 x 0.74 m.

## Interior (9.10)

| Criterion | Max | Awarded | What separates it from full marks |
| --- | ---: | ---: | --- |
| Floor levels and slabs | 3.0 | 2.95 | -0.05: the penthouse floor and 4S04 are not verified in a dedicated view. |
| Layout follows evidence | 3.0 | 2.75 | -0.10: F1 area 160 and north rooms are mostly empty. -0.05: the arena position (it agrees with the photo) is not reconciled with interior_layout.md. -0.05: rooms 254/256 have no waffle slab. -0.05: only a patch of room 141 is fitted out. |
| Signature interior spaces | 2.0 | 1.65 | -0.15: the tower "exposed aggregate" renders as multicolour confetti. -0.10: the room 141 carpet is a giant checkerboard and the walls are grey, not beige. -0.10: furniture is slab-built. |
| Materials, ceilings, lighting, glazing | 2.0 | 1.75 | -0.10: the tower stair is near-black. -0.10: room 337 is dark and has tan casework instead of red-orange. -0.05: doors have no vision lites or signs. |

Through-glazing views (rv_glz_east_storefront, rv_glz_north_F2, rv_glz_west_room141) show plausible furnished rooms, with no blown-out light and nothing wrong. Scope exclusions (not deducted): the basement (-4.06), mezzanine M060 (-1.72) and below-grade stair/elevator runs, as documented under "Below grade (not modelled: sp_render ground constraint)".

Sheets: [cmp_room141.jpg](cmp_room141.jpg), [cmp_labs_205_337.jpg](cmp_labs_205_337.jpg), [contact_reviewer_interior.jpg](contact_reviewer_interior.jpg).

## Required corrections, in order of visibility

1. Resize all precast windows to about 0.88-0.90 x 0.72-0.75 m, keeping the heads at the band. Verify with a camera registered to archives_166.
2. Deepen the precast fins and floor ledges (about 0.6-0.7 m) to match the DSCF1157 and terrace shadows.
3. Model the SE broad stair with brick cheek walls, and the study_ramp brick-walled ramp.
4. Replace the tower confetti aggregate with a neutral grey/tan pebble material, and light the tower stairs.
5. Room 141: use small tan parquet carpet and beige walls, and extend the fit-out. Room 337: use red-orange casework and brighten the room.
6. Widen the tower slots to about 0.45-0.5 m. Add pale course bands on the brick and warm the precast tone.
7. Re-register the matched cameras and reframe the official roof view. Re-place the dock bollards.
8. Furnish F1 160 and the north rooms. Add the 254/256 waffle slabs. Add door vision lites and signs. Reconcile the arena coordinates in interior_layout.md.

## Uncertainties

- The window size comes from one near-frontal photo (about 10% accuracy). The study text's 5.4 sf supports a smaller window than modelled.
- The penthouse N/E faces, the south-projection west face and the NW F2/F3 window positions are unphotographed.
- The location of the study_ramp ramp is not confirmed.
- My two dedicated slot cameras missed the slots, so I checked the slots in rv_se_dscf1157 and rv_ne_archives166 instead.
