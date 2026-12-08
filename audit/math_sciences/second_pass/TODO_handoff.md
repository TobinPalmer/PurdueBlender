# Math Sciences (math_sciences): TODO for Tobin and master integration

Draft written 2026-12-08 01:20Z while r02 waited for a Blender slot. Rewrite the scores, revision and SHA lines at finish.

## Where it lives

- On master. The coordinator pushes the committed work; there is no per-building branch (brief section 3, 2026-12-07 22:32Z).
- Asset: `modular/buildings/math_sciences.blend` (collection `Asset_math_sciences`, scene `Building_math_sciences`, root `AssetRoot_math_sciences` at identity).
- Builder: `modular/buildings/build_math_sciences_second_pass.py` plus `build_math_sciences_sp_{lib,tower,roof,ground,wings}.py`. It rebuilds the final asset from the r00 base (SHA `6b9b873d0f82...`, checked by the builder). Each revision folder `audit/math_sciences/second_pass/rNN/builder_src/` holds the exact builder copy used for that revision.

## Manifest updates

- Object count and bounds: copy them from `audit/math_sciences/second_pass/build_report.json` of the final revision (`object_count_collection`, `bounds_world`, `within_manifest_bounds`).
- accuracy_status: set it from the final review result (accepted or best achievable; see README.md in this folder).
- **E canopy bound (human review).** The real E entrance canopy reaches about x = 19.35 (BOT2022_EXB plan, 2.00 m outer lobe; LiDAR low returns at x 19.20 to 19.64). The manifest bound is x <= 18.58, so the model clips the canopy at x = 18.55. If the manifest bound is widened, set `XO` in `build_math_sciences_sp_ground.py` (east canopy block) to about 19.35 and rebuild. The research lead recommended keeping the clip (gate-safe) rather than requesting a bound change.

## Interior (exterior-only mode, brief 1.6)

- Interior: partial. Not reviewed (exterior-only rule of 2026-12-07). The final summary and cutaway evidence go in `status.json` -> `interior_status` and `audit/math_sciences/second_pass/interior_status/`.
- Kept from earlier passes: the typical floor plates, the F03 library and rooms, the F10 lounge and the at-grade lecture hall 175 set. Glazing-support liners (ceilings, walls, blinds) were added behind the strips.
- Hidden because they caused visible exterior defects (r02): the lecture hall 175 set with its lights (it stood in what is now the open breezeway) and the nine F03 library ceiling point lights `MATH_Lib_Ceiling_*` (700 W each; they made a hot spot through the W strip glazing). The bankers lamps and the F10 lights are kept. Both changes are logged in `change_log.md` and in `build_report.json` -> `hidden`.
- Estimated, not evidence-based: every interior layout except the floor levels.

## Needs human review

- E canopy extent (above).
- Discrepancy checklist rows marked for human review: rows 8, 15 and 23 of `discrepancy_checklist.md`.
- Roof hatch: RA8 found a low tan hatch or curb (about 0.25 m) north of the penthouse at y 8.3 to 11.5. Its x extent is unknown, so it is not modelled.
- W canopy lobe: BOT2022 puts the west canopy edge at about x = -7.55. The model follows the GIS edge (x -7.05 to -7.14). The difference is within the plan registration error.

## File hygiene

- About 179 legacy objects sit in the hidden collection `Reference_Incompatible_Geometry_math_sciences`, plus about 60 legacy objects in the scene outside `Asset_math_sciences`. None of them is in the asset collection, so none is exported, and none is visible in the renders. They were kept so that the r00 base stays byte-traceable. Delete them at master integration if the export pipeline does not need them.
