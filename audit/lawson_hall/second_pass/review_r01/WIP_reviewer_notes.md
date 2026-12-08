# Reviewer WIP notes (lawson_hall r01 review, paused 2026-12-08 01:23Z on coordinator request)

These are working notes only. `result.json` / `review.md` in this folder are NOT final: they come from a test run of
`evaluator.py` (interior still "PENDING"; review.md has a placeholder intro). No Blender job is running or queued.
Asset SHA re-checked at 01:05Z: official and cache copy = d403c2ca0d69...e23e (unchanged).

## Done since the 22:51Z test run
- Own render job (task-554) produced 16 of 18 views in the cache `own/` before the 00:53Z restart
  (o_roof_top, x_cut_x8, y_cut_m20, z_cut_L2, g_commons, g_storefront, o_north/east/west_elev, c_sw/nw/ne_eye,
  c_tower_terrace, c_north, c_commons, c_base_se_block). Missing c_bow_south and c_west_south are optional and covered by
  o_south_elev, m_lawson_ext_fit, o_west_elev and the official south/southwest/west views, so they will not be re-queued.
- Roof heightmap from 13,300 vertical read-only rays (cache rays3_out.json, v_heightmap.png): the penthouse matches the
  dossier (x -11.5..+2.5 for y -18..+26, L-leg to x -15.5 for y -30..-20, north overrun 18.0, tower top 17.1, main roof 15.08).
  No massing deduction.
- New sheets in this folder: cmp_14_roof_footprint_overlay.jpg, cmp_17_north_slabs_terrace_deck.jpg,
  own_views_sheet.jpg, interior_presence_cutaways.jpg.

## Pending edits to evaluator_data.py (total moves from 7.65 to 7.60)
1. North "plates" are the interior slabs LWSN_R8_Floor_2_GIS_Outline_Slab (z 4.9-5.1) and LWSN_R8_Floor_3_GIS_Outline_Slab
   (z 9.8-10.0). They follow the GIS ring including the north areaway bump, so they stick ~1.7 m out of the north wall
   (y 40.6 -> 42.3, x -3.0..+0.5/+0.96). Split the signature deduction (0.15) into: signature 0.05 for the raised landing,
   steps and rails, and consistency 0.10 for the slabs protruding through the wall (brief rule 7). Correction: trim both slabs
   to the inside face of the north wall.
2. NEW consistency deduction 0.05: the Tolopka Terrace deck renders black in the top view, because LWSN_SP_paving and the
   Floor_3 slab are coplanar at z 10.00 (rays3: first hits alternate between them over x 5..14, y -41.5..-33). The reference
   (IGIO ortho) shows light paving. Correction: raise the paving to ~10.05 or cut the slab out under the terrace.
3. Interior presence: "complete" with caveats (3 slabs, plan-derived partitions on L1-L3, Commons with video wall and tables,
   lecture hall 1142 tiers and seats, SE lobby). Caveats: no Commons double-height void, stairs stop at ~4.2, partitions only
   2.5-2.8 m tall, no L2/L3 furniture, basement not modelled (scope exclusion). No through-glass defect seen
   (g_commons, g_storefront, c_commons).
4. Then: add the new views and sheets to REVIEWED_VIEWS, EVIDENCE and the deduction views; change the footprint gate wording
   to cite cmp_14; add the scene-suns hygiene note; re-run evaluator.py; regenerate review.md with the real intro; re-check
   the SHA; send the one finish message.
