# Second-Pass Revision `r03` Changelog — Sigma Kappa Sorority (Phi Chapter, 427 N. Russell St., Purdue GIS FID 780)

- **Asset ID:** `massing_house_301840869_1b80ace`
- **Asset Path:** `modular/buildings/massing_house_301840869_1b80ace.blend`
- **Asset SHA-256:** `46fcc39ec040022cb195c00fd02bde3fa839ebd1c019ab95fd190e0d0a9abb6a`
- **Manifest Contract Preserved:** `Building_massing_house_301840869_1b80ace` / `Asset_massing_house_301840869_1b80ace` / `AssetRoot_massing_house_301840869_1b80ace` at `(0, 0, 0)`, exact campus world space (`identity`, meters), `60` objects (`6` meshes [`97,172` verts / `86,073` faces], `53` invisible native Cycles `AREA` lights, `1` root empty), `55` materials, `6` packed RGBA textures (`0` unpacked / `0` external / `0` stray / `0` cameras / `0` bad lights).
- **Exact Reopened Technical Audit (`verify_report.json` — polygon/quad 2D-clipped SAT `<= 6.0 mm`, `>= 0.005 m²`, NO cap, incl. intra-object pairs):**
  - **`sat_6mm_diff_count: 0`**
  - **`sat_6mm_same_count: 0`**
  - **`blocked_glazing_count: 0 / 314`**
  - **`bad_visible_lights: 0 / 53`**

## Single Surgical Resolution of `INT-R02-1` (`#462`, `9.80 -> 10.0 / 10.0`)

1. **Zero Dormer Roof Peaks Poking Inside 3F Dormer Dormitory (`int_09_f3_dormer_dormitory.png`, `ext_09_roof_aerial_ortho.png`, `probe_ext_02_north_portico_dormers_close.png`):**
   - Moved the main roof dormer-cutout line (`c_back`) down the slope to `V = 33.55` (North), `V = 26.95` (North-Wing South), and `U = 21.85` (Central East) so the interior sloped ceiling underside (`8.943 / 8.917 / 8.861 m`) meets every flat interior dormer tunnel ceiling flush.
   - Set all gabled dormer pitched roofs (`thick = 0.07 m`, `z_eave = z_top + 0.10`, underside `z_top + 0.03 m >= main ceiling underside`) overlapping the main roof by `15 mm` (`c_back -/+ 0.015`) -> **100% strictly above the interior attic ceiling plane** (zero dark charcoal shingle triangles visible indoors in `int_09`), **100% watertight from outside** (`ext_09`, `probe_ext_02`), and **`0 / 0` polygon SAT**.

2. **Sealed 3F South Shed Dormer Cheek & Under-Eave Corner (`probe_int_04_f3_south_dormer_and_stair.png`, `probe_ext_03_south_stair_bay_shed_dormer.png`):**
   - Extended the South main roof West/East wings (`U = 11.52..13.14` and `U = 22.66..24.58`) `14 cm` cleanly underneath both South shed dormer cheeks (`U = 13.00..13.16` and `U = 22.64..22.80`), stopping `20 mm` behind each cheek's interior `SK_PlasterCream` face (zero dark shingle end-face visible indoors, `0` SAT).
   - Aligned both sloped-top trapezoid South shed dormer cheeks (`z0 = 7.46..10.84 m`) flush along the sloped main roof ceiling and added low under-eave `SK_PlasterCream` corner knee walls (`U = 12.12..13.12` and `22.68..23.97`, `V = 1.57..1.69`, `Z = 7.00..7.58 m`) buried cleanly inside the roof slab thickness — completely eliminating both the bright white triangular corner slit and any hanging fin in `probe_int_04`.
