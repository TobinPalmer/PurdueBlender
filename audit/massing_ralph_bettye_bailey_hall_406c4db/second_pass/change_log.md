# Ralph & Bettye Bailey Hall (BALY): second-pass change log

Building id `massing_ralph_bettye_bailey_hall_406c4db`, rank 44, mode exterior-only (brief 1.6), split research mode (brief 1.7).

## baseline (2026-12-07)

- Asset `modular/buildings/massing_ralph_bettye_bailey_hall_406c4db.blend`, SHA-256 `99e0f25c9028151179f7c28a98f2b358ad65b64c4f4bdbbc81f8658816f23b76`, 247,714 bytes (verified with Python hashlib).
- Exact copy kept at `cache/massing_ralph_bettye_bailey_hall_406c4db/assets/baseline_99e0f25c9028.blend` (same SHA).
- Baseline checks (inspection dump, fresh-open check, cutaways at z 1.2 / 5.5 and the 13-view `sp_render` set) are run by `tools/driver.py` from `baseline_next30/driver_spec.json` in one Blender session. Every step opens the byte-identical **cache copy**, not the official path, so a later r01 save cannot leak into the baseline outputs. Results go to `baseline_next30/` and `interior_status/`. Status: queued (main run_blender queue).
- First-pass content (from its builder `audit/ralph_bettye_bailey_hall/build_bailey_hall_detail.py`, read-only): one mesh "Ralph & Bettye Bailey Hall"; red-brick material with external image textures (must not survive: portability); a flat schematic first-floor plate (Bailey_Schematic_* materials); a 10.18 m "tower" reaching x = -15.21 that the research dossier does not support (the west entrance is a recessed bay with a canopy, not a tower).
- Tools written (all under `audit/massing_ralph_bettye_bailey_hall_406c4db/second_pass/tools/`): `inspect_asset.py` (JSON dump of collections, objects, materials, bounds), `cutaways.py` (cheap Cycles cutaways per axis and plan cuts, never saves), `driver.py` (runs several scripts in one Blender session from a JSON spec; fails closed on the first error).

## r01 (builder written 2026-12-07; build queued, not yet run)

Builder: `modular/buildings/build_massing_ralph_bettye_bailey_hall_406c4db_second_pass_r01.py` with parts `modular/buildings/second_pass/build_massing_ralph_bettye_bailey_hall_406c4db_second_pass_{geom,part2,part3}_r01.py` (frozen byte copies of the working builder files). Built and checked by the combined job spec `baseline_next30/driver_spec.json` (steps 1-7). SHA, object count and bounds are recorded here after the run.

Planned changes from the baseline:
- Replace the first-pass single mesh (generic shell, unsupported west "tower" to x = -15.21, external brick images) with a second-pass exterior on the GIS FID 411 footprint; create an identity `AssetRoot` that parents every object; keep collection, scene and local origin.
- Keep the first-pass first-floor schematic room zones (faces with `Bailey_Schematic_*` materials inside the ring) as `BALY_Interior_FirstFloorSchematic` with the old custom properties; the old shell faces go. The four missing external images go with the old materials.
- Masses from LiDAR (dossier 2.3): MAIN 2-storey C (roof 10.17, red parapet 10.48, cast-stone coping 10.64), LR1 1-storey (7.53 / 7.84 / 8.00), SE well deck 5.45 with screen walls to 8.00 and two RTUs to 8.33.
- Trim (dossier 3): buff watertable 0-1.15 + cast-stone cap to 1.25; twin cast-stone friezes 9.15-9.36 / 9.56-9.77; buff bays e16 and e21 with buff coping 10.03-10.20; soldier lintels 0.20 and cast-stone sills on punched windows; recessed clear-anodised frames, dark grey-green glazing.
- Openings: N lounge, W lounge, W long wing and SW wing schedules from RESEARCH ANSWER 2 (homography-rectified); N curtain wall 9 columns x 7 rows, z 0.62-8.01, on a cast-stone curb; W storefront (2 glass leaves) on the 0.62 landing; S vestibule glass doors and overhead door in the two S recesses; E e4 windows and two flush metal doors from the P3 plan.
- Details: N logo panel (0.18 cast-stone border, buff field, x 2.69-7.07, z 1.54-8.63); black pin-mounted letters "RALPH & BETTYE" / "BAILEY HALL" on the W entrance wall and the N logo field (Blender's built-in font, fitted to the measured letter boxes); black wedge + white note + white disk sculptures (N field, and a 0.947-scaled copy on the W entrance wall); W canopy (flat top 4.35, segmental soffit 3.80-4.02, 1.25 projection); S canopy (x -3.45..5.55, y to -21.30, 4.74-5.12) on two columns (buff pier + cast-stone cap + white steel post); W steps (5 risers of 0.124, 0.506 treads) + landing 0.62 + three handrails; concrete S apron, recess floors and E door stoops at +0.18.

Estimates (no direct evidence; reviewers should treat these as such):
- E (e4) and SE (e5) faces: no ground photo exists (viewpoint_log missing viewpoint). Window/door positions come from the P3 plan; window heights copy the W punched windows; door heads 2.33.
- S wall above the canopy (F2): no photo; modelled as blank brick. The two S door notches are recessed only below the canopy soffit 4.74 and the wall is flush above.
- 1-storey frieze heights 6.51-6.72 / 6.92-7.13 (+-0.14; dossier 4.4 also lists 6.65 / 7.06).
- S canopy pier colour (dossier "buff/red"): modelled buff with a cast-stone cap.
- Lettering font is not the building's; sculpture outlines are traced from one rectified photo (P7) and copied to the W wall at 0.947 scale.
- S canopy, W steps/landing/handrails, E stoops and the S apron are attached site elements outside the FID 411 ring (they set the new x/y bounds).
- Grade: the model keeps z = 0 at the W sidewalk; the N/E/S grade (+0.15..0.18) is not modelled except as stoops/apron/recess floors.
