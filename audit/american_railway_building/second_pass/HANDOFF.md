# HANDOFF: american_railway_building (Rossen second pass, exterior-only)

## Paused 2026-12-07 15:09Z (coordinator pause for a laptop restart)

- **Where I stopped:** the r02 builder (committed in 1dbdf1e) passed a full dev build, tag `r02c` (cache `dev/r02c/`, complete, not partial): BUILD_OK, fresh-open check clean (311 objects, no libraries, no images, no fonts), lettering in pala.ttf (condense 0.483), dev asset 984,101 bytes. The S05 storefront, frieze, tablet and S03 crops match well.
- **No Blender job, reviewer or timer is running.** The asset on disk is still r01 (`fbd1abc7cfc2...`).
- **Planned small builder tweaks before the final r02 build** (from the r02c crops):
  - brick ramp: lift the two dark unit classes (less purple-black checkering in S05) and lighten the mortar slightly (to ~0.40/0.39/0.37); S03 colour ratios photo/render are 1.10-1.40 (too dark);
  - gooseneck shade: convex dome profile instead of a straight cone;
  - SE soldier lintel reads dark brown: use the ramped brick look for the soldier units;
  - optional thin concrete pad in front of the SE storefront (S05).
- **Re-run first after resume:** apply those tweaks, then `dev_batch.py r02d --out <cache>/dev/r02d/arb_r02d.blend --views spoint02_fit,close_sw_tablet,close_se_arches,close_glazing_se_ground` (or go straight to `dev_batch.py r02f` + `package_rev.py r02 --prev r01`).

Updated: 2026-12-07 ~14:45Z (after the 13:07Z force-cancel and 14:34Z restart). Read `audit/second_pass_rossen_next30/AGENT_BRIEF.md` first.

## State

- **Phase:** fixing (r02 in development).
- **Asset on disk:** still r01. SHA-256 `fbd1abc7cfc26d5d574dfd57b5208c5e0f543494acb6b9e6dbfdff23cf6b135c`.
  - Cache copy: `cache/american_railway_building/assets/r01_fbd1abc7cfc2.blend`.
  - Baseline cache copy: `cache/american_railway_building/assets/r00_baseline_27999a009409.blend` (first pass, graded 8.5).
- **Commits:** f5a1ecd baseline, a289706 research, e35f9ef research checkpoint, 24c294e dev build and tools, 072a734 r01, d51b9c9 review_r01 + status + r02 WIP.
- **Primary review r01** (`review_r01/`, reviewer conversation `7c7f1247-8bdb-4b00-8523-7aa7d4d563e6`):
  - Exterior **8.80**: windows 2.65, signature 1.90, proportions 1.95, materials 1.30, consistency 1.00.
  - Failed gate: `no_unresolved_material_discrepancy` (frieze belts missing; D04 storefront wrong).
  - Interior: partial, not scored (exterior-only mode).
- **interior_status:** provisional `partial`. Re-check with cutaways at the end (`tools/interior_cutaways.py`).

## r02 changes (builder edited; verify with a dev build before packaging)

See `r02/change_log.md` (asset SHA placeholder `ASSET_SHA_PENDING` must be filled in) and `discrepancy_checklist.md` D04 and D16-D22.

- Frieze belts `RAILX_Frieze_Belts` on all four faces: vertical-bond band z 6.68-7.03 (material `brick_v`, rotated brick mapping), shadow strips, stretcher course 7.62-7.69 and a rowlock course from 7.705 (h 0.125).
- SE storefront (D04): `kind="store"` at u 6.62-9.06, mullions 7.44 / 8.35, sidelights with bottom rails, door leaf 7.47-8.32 with a metal pull, soldier lintel 6.40-9.25 at z 2.35.
- Tablet: three stone blocks with recessed joints, z 7.12-7.58, symmetric about W/2; serif lettering (Palatino, converted to mesh, font datablock removed), "1926" on the right date block.
- Corner blocks a 0.33, z 6.675-7.095; keystones 0.11 from intrados to key_top 6.675.
- Date blocks 0.42 x 0.33 at u 1.91 / 6.37, z 5.945-6.275.
- Gooseneck lamps (SW 3.11 / 5.41, SE 6.44 / 9.19), domed shades.
- Mortar size 0.0042, colour (0.36, 0.35, 0.33); dark base strip z 0-0.05.
- Yard fence h 1.95, khaki bronze slats.

## Builder

- `modular/buildings/second_pass/build_american_railway_building_second_pass.py`, frozen per revision as `..._second_pass_rNN.py`. It:
  - starts from the baseline cache copy (SHA check)
  - deletes the 402 first-pass exterior objects and keeps the 291 interior objects
  - removes the foliage library
  - rebuilds the exterior (RAILX_* objects)
  - writes the asset plus a cache copy `assets/rNN_<sha12>.blend`
  - `ARB_OUT` / `ARB_SUMMARY` env overrides send dev builds to the cache (no cache asset copy).
- **Building frame:** origin O = (-0.478138, -0.657878), rot z 39.37 deg.
  - Corners: A = (+L/2, +W/2), B = (+L/2, -W/2), C = (-L/2, -W/2), D = (-L/2, +W/2), with L 15.855, W 8.282.
  - u per face: SE from C, NW from A, SW from D, NE from B.

## Tools

The tools are in `tools/`. Run them from the working copy, starting with `Set-Location <WC>;`.

- `dev_batch.py <tag> [--out <path>] [--views a,b|none] [--scale f]`: build, fresh-open check, S03 matched render, crops and colour check, into `cache/.../dev/<tag>`. With no `--out` it writes the canonical asset and the cache copy.
- `package_rev.py rNN [--prev rMM]`: copies the builder, renders the 13 official views into `rNN/`, matched renders into `cache/.../dev/rNN_final`, comparison JPEGs into `rNN/comparisons/`, and `render_meta.json`.
- `s03_refresh.py rNN`: re-renders S03 only, plus its 4 comparisons.
- `interior_cutaways.py`: end-of-run interior evidence (run through `run_blender.py`).
- Others: `render_matched.py`, `crop_compare.py`, `compare_sheets.py`, `fit_s03.py`, `fit_s03b.py`, `fit_spoint02.py`, `frieze_zoom.py`, `frieze_courses.py`, `frieze_part3.py`.
- Camera fits: `research_s03_fit.json` (v2), `research_spoint02_fit.json` (S05; source px = view px x 1.31).
- Commit: `python audit/second_pass_rossen_next30/tools/git_sync.py --building american_railway_building -m "..."`

## Next steps

1. Check the r02 dev build (`cache/.../dev/r02b`): BUILD_OK, fresh-open check, lettering, S05 storefront and frieze crops, S03 colour ratios.
2. Final r02 build: `dev_batch.py r02f` (no `--out`), then `package_rev.py r02 --prev r01`.
3. Fill in the SHA in `r02/change_log.md`, update status.json (in_review, r02), commit, start a fresh primary review (`review_r02/`).
4. Iterate (r03...) until a primary review reaches 9.5 with every gate passing; then a confirmation review (`review_rNN_confirm/`), then brief 1.2 / 1.3.
5. Finish: restore the best confirmed asset byte-for-byte, interior cutaways, README, TODO_handoff, status.json done fields, DONE message.

## Open findings (from review_r01 and own checks)

- Resolved in r02 (pending review): frieze belts, storefront, tablet joints/lettering, corner blocks, keystones, lamps, date blocks.
- Not fixable without new sources: NW/NE coverage limits, roof estimate, rooftop vent (D21, not modelled).
- The stoop reads thin because the ground is flat at z 0.
